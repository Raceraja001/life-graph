"""Honest routing statistics: every rate with its n, a Wilson interval and
"too few" until it means something (pure; no DB).

race-app docs/research/2026-11-29-router-v2/04-decision.md, "Build now --
measurement only", items 4 and 6, and 02-study-c-analysis.md:

* :func:`rate` -- ``{k, n, rate, low, high, enough, note}``: the Wilson 95%
  score interval, and ``enough`` only from :data:`MIN_N` observations (below
  it the card says "too few labels" / "too few runs" instead of a number).
* :func:`weighted_rate` -- the keep-sample's overall keep rate. The weekly
  draw is stratified by (driver, tier), so a rare stratum is over-sampled;
  each answer is weighted by stratum size / picks in that stratum
  (Horvitz-Thompson), and the interval uses the Kish effective n.
* :func:`measures` -- what the "Model routing" card shows over outcome rows:
  top-tier share, escalation rate, blocked-climb rate, shadow agreement and
  cost per kept change (notional $ and GPU-minutes, kept apart), and
  :func:`local_vs_claude` (local starts against Claude starts).

Standard statistics, our own code. Nothing here routes.
"""

from __future__ import annotations

import math
from typing import Any

#: Below this many observations a rate is shown as "too few".
MIN_N = 20
_Z = 1.959963984540054  # 95%
_TIERS = {"cheap": 0, "balanced": 1, "best": 2}
#: Refusals that are a climb that would have happened (not "nothing above").
_BLOCKING = frozenset({"pinned", "cap", "policy", "unavailable"})


def wilson(p: float, n: float, z: float = _Z) -> tuple[float, float]:
    """The Wilson score interval of proportion *p* over *n* observations."""
    if n <= 0:
        return 0.0, 1.0
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def _pack(k: float, n: int, p: float | None, n_eff: float, labels: bool) -> dict[str, Any]:
    enough = n >= MIN_N
    out: dict[str, Any] = {"k": round(k, 3) if isinstance(k, float) else k, "n": n}
    if p is None:
        out.update(rate=None, low=None, high=None)
    else:
        lo, hi = wilson(p, n_eff)
        out.update(rate=round(p, 3), low=round(lo, 3), high=round(hi, 3))
    out["enough"] = enough
    out["note"] = None if enough else ("too few labels" if labels else "too few runs")
    return out


def rate(k: int, n: int, *, labels: bool = False) -> dict[str, Any]:
    """``k`` of ``n`` as a rate with its Wilson interval (see the module doc)."""
    return _pack(k, n, (k / n) if n else None, float(n), labels)


def weighted_rate(pairs: list[tuple[bool, float]], *, labels: bool = True) -> dict[str, Any]:
    """A Horvitz-Thompson weighted rate over ``(hit, weight)`` pairs.

    ``k`` is the weighted hits scaled back to *n* (so ``k / n == rate``);
    ``n_eff`` is Kish's effective sample size, which the interval uses.
    """
    n = len(pairs)
    total = sum(w for _, w in pairs)
    if not n or total <= 0:
        return {**_pack(0, n, None, 0.0, labels), "n_eff": 0.0, "weighted": True}
    p = sum(w for hit, w in pairs if hit) / total
    n_eff = total * total / sum(w * w for _, w in pairs)
    return {**_pack(p * n, n, p, n_eff, labels), "n_eff": round(n_eff, 1), "weighted": True}


def keep_weight(stratum: Any) -> float:
    """The Horvitz-Thompson weight of a sampled row: stratum size / picks (1 if unknown)."""
    if not isinstance(stratum, dict):
        return 1.0
    try:
        size, picks = float(stratum.get("size") or 0), float(stratum.get("picks") or 0)
    except (TypeError, ValueError):
        return 1.0
    return size / picks if size > 0 and picks > 0 else 1.0


def _blocked_climb(row: dict[str, Any]) -> bool:
    for e in row.get("escalations") or []:
        if not e.get("to") and e.get("block") in _BLOCKING:
            return True
    climb = row.get("climb") or {}
    return bool(climb.get("would_climb") and climb.get("blocked_by") in _BLOCKING)


def _is_local(row: dict[str, Any]) -> bool:
    billing = row.get("billing")
    if billing:
        return billing == "local"
    return (row.get("final") or {}).get("driver") == "local"


def owner_keep_rate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The weighted keep rate over the owner's keep answers among *rows*."""
    return weighted_rate(
        [
            (bool(r["keep"]), float(r.get("keep_weight") or 1.0))
            for r in rows
            if r.get("keep") is not None and r.get("keep_by") == "owner"
        ]
    )


#: Start drivers grouped for the local-versus-Claude split.
_START_GROUPS = {"local": "local", "claude_code": "claude"}


def _landed(row: dict[str, Any]) -> bool:
    return row.get("outcome") == "landed" or row.get("owner_decision") == "merged"


def local_vs_claude(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Runs that started on the local driver against those that started on Claude.

    Per group: success (landed or merged) as a rate with its n, how many of
    the local starts climbed to Claude, average rounds, notional cost,
    minutes, and the swap waits seen (race-app reap48 stage 1, 2026-12-04).
    """
    out: dict[str, Any] = {}
    for group in ("local", "claude"):
        mine = [
            r
            for r in rows
            if _START_GROUPS.get((r.get("start") or {}).get("driver") or "") == group
            and not r.get("undispatched")
        ]
        n = len(mine)
        rounds = [int(r.get("rounds_used") or 0) for r in mine]
        entry: dict[str, Any] = {
            "dispatched": n,
            "success": rate(sum(1 for r in mine if _landed(r)), n),
            "avg_rounds": round(sum(rounds) / n, 2) if n else None,
            "cost_usd": round(sum(float(r.get("cost_usd") or 0.0) for r in mine), 4),
            "minutes": round(sum(float(r.get("duration_ms") or 0) for r in mine) / 60000, 1),
        }
        if group == "local":
            climbed = [
                r for r in mine if ((r.get("final") or {}).get("driver") or "local") != "local"
            ]
            entry["climbed"] = len(climbed)
            entry["climbed_landed"] = sum(1 for r in climbed if _landed(r))
            entry["landed_locally"] = sum(
                1 for r in mine if _landed(r) and (r.get("final") or {}).get("driver") == "local"
            )
            entry["swap_waits"] = sum(len(r.get("swap_waits") or []) for r in mine)
        out[group] = entry
    return out


def measures(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The routing card's numbers over outcome rows (``outcome_log._row_dict``)."""
    ran = [r for r in rows if (r.get("start") or {}).get("driver") and not r.get("undispatched")]
    n = len(ran)
    shadowed = [
        r
        for r in ran
        if (r.get("shadow") or {}).get("tier") in _TIERS
        and (r.get("final") or {}).get("tier") in _TIERS
    ]
    cheaper = sum(1 for r in shadowed if _TIERS[r["shadow"]["tier"]] < _TIERS[r["final"]["tier"]])
    dearer = sum(1 for r in shadowed if _TIERS[r["shadow"]["tier"]] > _TIERS[r["final"]["tier"]])
    keep = owner_keep_rate(rows)
    landed = sum(
        1 for r in ran if r.get("outcome") == "landed" or r.get("owner_decision") == "merged"
    )
    usd = round(sum(float(r.get("cost_usd") or 0.0) for r in ran), 4)
    gpu = round(sum(float(r.get("duration_ms") or 0) for r in ran if _is_local(r)) / 60000, 1)
    kept = landed * keep["rate"] if keep["rate"] is not None else None
    return {
        "min_n": MIN_N,
        "dispatched": n,
        "top_tier_share": rate(
            sum(1 for r in ran if (r.get("final") or {}).get("tier") == "best"), n
        ),
        "escalation_rate": rate(
            sum(1 for r in ran if any(e.get("to") for e in r.get("escalations") or [])), n
        ),
        "blocked_climb_rate": rate(sum(1 for r in ran if _blocked_climb(r)), n),
        "shadow_agreement": {
            **rate(len(shadowed) - cheaper - dearer, len(shadowed)),
            "shadow_cheaper": cheaper,
            "shadow_dearer": dearer,
        },
        "pinned_share": rate(sum(1 for r in ran if r.get("pin_override")), n),
        "reverted": rate(sum(1 for r in ran if r.get("reverted")), landed),
        "keep_rate": keep,
        "local_vs_claude": local_vs_claude(ran),
        "cost_per_kept": {
            "notional_usd": usd,
            "gpu_minutes": gpu,
            "landed": landed,
            "kept_estimate": round(kept, 2) if kept is not None else None,
            "usd": round(usd / kept, 4) if kept else None,
            "gpu_minutes_per_kept": round(gpu / kept, 1) if kept else None,
            "n": keep["n"],
            "enough": keep["enough"],
            "note": keep["note"],
        },
    }
