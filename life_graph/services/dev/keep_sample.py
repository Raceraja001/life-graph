"""The weekly "keep or not?" sample: the owner's own verdict on merged agent work.

Verification says a change was acceptable and an approval says someone let it
through -- but the approvals are mostly made by an agent acting under the
owner's delegation (``decided_by = delegate``), so they cannot tell whether
the work was *worth keeping*. Once every :data:`PERIOD_DAYS` this draws about
:data:`SAMPLE_SIZE` dev tasks that landed or merged in the past week, at
random and stratified by (final driver, final tier) so a rare driver or rung
is not crowded out, and asks the owner: keep it or not?

The answers are the value metric (keep rate by driver, tier and source) and
the review panel's yardstick: did a panel veto predict the owner's
thumbs-down? Only the owner's answers count (``decided_by = owner``); an
agent may not answer the sample (the route refuses a delegate).

State lives on ``dev_outcome_log`` (migration 070): ``keep_sampled_at`` marks
the rows a draw picked (one timestamp per draw), ``keep`` /
``keep_decided_at`` the answer, ``properties.keep`` its note and decider. No
new table. Nothing is backfilled.
"""

from __future__ import annotations

import random
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select, text

from life_graph.models.db import AgentTask, Approval
from life_graph.models.dev_outcomes import DevOutcomeLog
from life_graph.services.dev import routing_stats
from life_graph.services.dev.outcome_log import OWNER

if TYPE_CHECKING:
    from collections.abc import Sequence

    from sqlalchemy.ext.asyncio import AsyncSession

PERIOD_DAYS = 7
SAMPLE_SIZE = 8
STATS_DAYS = 90
#: The outcomes a row must have to be sampled (or an owner_decision of merged).
KEEPABLE_OUTCOMES = ("landed",)
_SKIP_TASK_TYPES = ("plan", "product_spec", "site_step")


class KeepSampleError(Exception):
    """A keep decision that cannot be recorded; ``status`` is the HTTP code."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


def stratified_pick(candidates: Sequence[Any], k: int, rng: random.Random, key: Any) -> list[Any]:
    """Up to *k* of *candidates*, round-robin over the strata ``key(c)`` (pure).

    Strata are visited in a random order and each is shuffled, so every stratum
    gets one pick before any gets a second: a driver or tier that ran twice
    this week is sampled next to the one that ran forty times.
    """
    strata: dict[Any, list[Any]] = {}
    for c in candidates:
        strata.setdefault(key(c), []).append(c)
    groups = list(strata.values())
    for g in groups:
        rng.shuffle(g)
    rng.shuffle(groups)
    picked: list[Any] = []
    while len(picked) < k and any(groups):
        for g in groups:
            if g and len(picked) < k:
                picked.append(g.pop())
    return picked


def _stratum(row: DevOutcomeLog) -> tuple[str, str]:
    return (row.final_driver or "unknown", row.final_tier or "off_ladder")


def _panel_verdict(row: DevOutcomeLog) -> str | None:
    """approve | objection | not_reviewed | skipped, or None (no panel record)."""
    rec = (row.properties or {}).get("review_panel")
    if isinstance(rec, dict) and rec.get("verdict"):
        return str(rec["verdict"])
    for r in row.reviews or []:
        if isinstance(r, dict) and r.get("reviewer") == "panel":
            return str(r.get("panel_verdict") or "") or None
    return None


async def _lock(session: AsyncSession, tenant_id: str) -> None:
    """One draw at a time per tenant (transaction-scoped advisory lock)."""
    await session.execute(
        text("SELECT pg_advisory_xact_lock(hashtext(:k))"), {"k": f"keep-sample:{tenant_id}"}
    )


async def _draw(
    session: AsyncSession, tenant_id: str, now: datetime, rng: random.Random
) -> list[DevOutcomeLog]:
    since = now - timedelta(days=PERIOD_DAYS)
    rows = (
        (
            await session.execute(
                select(DevOutcomeLog)
                .where(
                    DevOutcomeLog.tenant_id == tenant_id,
                    DevOutcomeLog.created_at >= since,
                    DevOutcomeLog.task_type.not_in(_SKIP_TASK_TYPES),
                    DevOutcomeLog.outcome.in_(KEEPABLE_OUTCOMES)
                    | (DevOutcomeLog.owner_decision == "merged"),
                    DevOutcomeLog.keep_sampled_at.is_(None),
                    DevOutcomeLog.keep.is_(None),
                )
                .order_by(DevOutcomeLog.created_at.desc())
            )
        )
        .scalars()
        .all()
    )
    latest: dict[str, DevOutcomeLog] = {}
    for r in rows:  # newest first: one row per task, its latest dispatch
        latest.setdefault(r.task_id, r)
    pool = list(latest.values())
    picked = stratified_pick(pool, SAMPLE_SIZE, rng, _stratum)
    sizes, picks = _counts(pool), _counts(picked)
    for r in picked:
        r.keep_sampled_at = now
        key = _stratum(r)
        # The stratum and its size at draw time: the overall keep rate weights
        # each answer by size / picks (routing_stats.weighted_rate).
        r.properties = {
            **(r.properties or {}),
            "keep_stratum": {"key": "/".join(key), "size": sizes[key], "picks": picks[key]},
        }
    return picked


def _counts(rows: Sequence[DevOutcomeLog]) -> dict[tuple[str, str], int]:
    out: dict[tuple[str, str], int] = {}
    for r in rows:
        out[_stratum(r)] = out.get(_stratum(r), 0) + 1
    return out


async def _context(
    session: AsyncSession, tenant_id: str, task_ids: list[str]
) -> tuple[dict[str, AgentTask], dict[str, str]]:
    """The tasks (title, project, origin) and their PR urls, by task id."""
    uuids = []
    for t in task_ids:
        try:
            uuids.append(uuid.UUID(t))
        except ValueError:
            continue
    tasks: dict[str, AgentTask] = {}
    prs: dict[str, str] = {}
    if not uuids:
        return tasks, prs
    for t in (
        (
            await session.execute(
                select(AgentTask).where(AgentTask.tenant_id == tenant_id, AgentTask.id.in_(uuids))
            )
        )
        .scalars()
        .all()
    ):
        tasks[str(t.id)] = t
    for ref, payload in (
        await session.execute(
            select(Approval.source_ref, Approval.payload).where(
                Approval.tenant_id == tenant_id,
                Approval.kind == "driver_pr",
                Approval.source_ref.in_(task_ids),
            )
        )
    ).all():
        url = (payload or {}).get("pr_url")
        if ref and url:
            prs[str(ref)] = str(url)
    return tasks, prs


def source_of(task: AgentTask | None) -> str:
    """Where the task came from: nightly, schedule, team_worker, ... or manual."""
    return str(((task.properties if task is not None else None) or {}).get("origin") or "manual")


def _title(row: DevOutcomeLog, task: AgentTask | None) -> str:
    if task is not None:
        text_ = task.title or task.instructions or task.description or ""
        line = next((ln.strip() for ln in text_.splitlines() if ln.strip()), "")
        if line:
            return line[:200]
    return f"Dev task {row.task_id[:8]}"


def item(row: DevOutcomeLog, task: AgentTask | None, pr_url: str | None) -> dict[str, Any]:
    """One sampled task as the API returns it."""
    keep = (row.properties or {}).get("keep") or {}
    return {
        "task_id": row.task_id,
        "title": _title(row, task),
        "project": ((task.properties or {}).get("project_name") if task is not None else None),
        "pr_url": pr_url,
        "diff_url": f"/kernel/drivers/tasks/{row.task_id}/diff",
        "driver": row.final_driver,
        "tier": row.final_tier,
        "source": source_of(task),
        "panel_verdict": _panel_verdict(row),
        "outcome": row.outcome,
        "owner_decision": row.owner_decision,
        "decided_by": row.decided_by,
        "keep": row.keep,
        "note": keep.get("note"),
        "decided_at": row.keep_decided_at.isoformat() if row.keep_decided_at else None,
    }


def _rate(kept: int, total: int) -> dict[str, Any]:
    """``{kept, total, rate}`` plus n, the Wilson interval and "too few labels"."""
    return {"kept": kept, "total": total, **routing_stats.rate(kept, total, labels=True)}


def compute_stats(answers: Sequence[tuple[Any, ...]]) -> dict[str, Any]:
    """Keep rates and panel agreement over the owner's answers (pure).

    *answers*: ``(keep, driver, tier, source, panel_verdict[, weight])`` per
    answered row; *weight* is the row's Horvitz-Thompson weight (stratum size /
    picks, 1 when unknown). The overall ``keep_rate`` is weighted (the draw
    over-samples rare strata); the per-group rates are plain (unbiased
    within a stratum, and a tier is one). Every rate carries n, a Wilson 95%
    interval and ``enough`` (routing_stats). Agreement: a panel ``objection``
    (a veto) agrees with a thumbs-down, an ``approve`` with a thumbs-up; a
    panel that did not review has no say.
    """
    groups: dict[str, dict[str, list[int]]] = {"by_driver": {}, "by_tier": {}, "by_source": {}}
    agreement = {"veto_and_down": 0, "veto_and_up": 0, "approve_and_down": 0, "approve_and_up": 0}
    kept_total = 0
    weighted: list[tuple[bool, float]] = []
    for answer in answers:
        keep, driver, tier, source, panel = answer[:5]
        weighted.append((bool(keep), float(answer[5]) if len(answer) > 5 else 1.0))
        kept_total += int(keep)
        for name, value in (
            ("by_driver", driver or "unknown"),
            ("by_tier", tier or "off_ladder"),
            ("by_source", source),
        ):
            cell = groups[name].setdefault(value, [0, 0])
            cell[0] += int(keep)
            cell[1] += 1
        if panel in ("objection", "approve"):
            side = "veto" if panel == "objection" else "approve"
            agreement[f"{side}_and_{'up' if keep else 'down'}"] += 1
    compared = sum(agreement.values())
    agree = agreement["veto_and_down"] + agreement["approve_and_up"]
    return {
        "window_days": STATS_DAYS,
        "decided": len(answers),
        # Weighted by stratum (Horvitz-Thompson): the honest overall rate;
        # ``kept`` / ``total`` stay the raw counts, ``unweighted`` their ratio.
        "keep_rate": {
            "kept": kept_total,
            "total": len(answers),
            **routing_stats.weighted_rate(weighted),
            "unweighted": round(kept_total / len(answers), 3) if answers else None,
        },
        **{
            name: {k: _rate(v[0], v[1]) for k, v in sorted(cells.items())}
            for name, cells in groups.items()
        },
        "panel_agreement": {
            "compared": compared,
            "agree": agree,
            **routing_stats.rate(agree, compared, labels=True),
            "rate": round(agree / compared, 3) if compared else None,
            **agreement,
        },
    }


async def stats(session: AsyncSession, tenant_id: str, now: datetime) -> dict[str, Any]:
    """:func:`compute_stats` over the owner's answers of the last :data:`STATS_DAYS`."""
    rows = (
        (
            await session.execute(
                select(DevOutcomeLog).where(
                    DevOutcomeLog.tenant_id == tenant_id,
                    DevOutcomeLog.keep.is_not(None),
                    DevOutcomeLog.keep_decided_at >= now - timedelta(days=STATS_DAYS),
                )
            )
        )
        .scalars()
        .all()
    )
    owners = [
        r for r in rows if ((r.properties or {}).get("keep") or {}).get("decided_by") == OWNER
    ]
    tasks, _ = await _context(session, tenant_id, [r.task_id for r in owners])
    return compute_stats(
        [
            (
                bool(r.keep),
                r.final_driver,
                r.final_tier,
                source_of(tasks.get(r.task_id)),
                _panel_verdict(r),
                routing_stats.keep_weight((r.properties or {}).get("keep_stratum")),
            )
            for r in owners
        ]
    )


async def current(
    session: AsyncSession,
    tenant_id: str,
    *,
    now: datetime | None = None,
    rng: random.Random | None = None,
) -> dict[str, Any]:
    """This period's sample (drawing a new one when the last is a week old) and the stats.

    Commits when it draws.
    """
    now = now or datetime.now(UTC)
    await _lock(session, tenant_id)
    latest = (
        await session.execute(
            select(func.max(DevOutcomeLog.keep_sampled_at)).where(
                DevOutcomeLog.tenant_id == tenant_id
            )
        )
    ).scalar_one_or_none()
    if latest is None or now - latest >= timedelta(days=PERIOD_DAYS):
        picked = await _draw(session, tenant_id, now, rng or random.SystemRandom())
        if picked:
            latest = now
        await session.commit()
    rows: list[DevOutcomeLog] = []
    if latest is not None:
        rows = list(
            (
                await session.execute(
                    select(DevOutcomeLog)
                    .where(
                        DevOutcomeLog.tenant_id == tenant_id,
                        DevOutcomeLog.keep_sampled_at == latest,
                    )
                    .order_by(DevOutcomeLog.created_at.desc())
                )
            )
            .scalars()
            .all()
        )
    tasks, prs = await _context(session, tenant_id, [r.task_id for r in rows])
    return {
        "period": {
            "drawn_at": latest.isoformat() if latest else None,
            "next_draw_at": (latest + timedelta(days=PERIOD_DAYS)).isoformat() if latest else None,
            "days": PERIOD_DAYS,
        },
        "items": [item(r, tasks.get(r.task_id), prs.get(r.task_id)) for r in rows],
        "stats": await stats(session, tenant_id, now),
    }


async def decide(
    session: AsyncSession,
    tenant_id: str,
    task_id: str,
    *,
    keep: bool,
    note: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """The owner's keep / don't-keep for one task of the current sample.

    Recorded as an owner decision (``decided_by = owner``): ``keep``,
    ``keep_decided_at``, ``properties.keep`` and a ``keep`` / ``discard`` entry
    in ``properties.decisions``. ``owner_decision`` and ``decided_by`` (the
    approve / reject / dismiss) are left as they were. Raises
    :class:`KeepSampleError` 404 (not in the current sample) or 409 (already
    answered). Commits.
    """
    now = now or datetime.now(UTC)
    latest = (
        await session.execute(
            select(func.max(DevOutcomeLog.keep_sampled_at)).where(
                DevOutcomeLog.tenant_id == tenant_id
            )
        )
    ).scalar_one_or_none()
    row = None
    if latest is not None:
        row = (
            await session.execute(
                select(DevOutcomeLog)
                .where(
                    DevOutcomeLog.tenant_id == tenant_id,
                    DevOutcomeLog.task_id == str(task_id),
                    DevOutcomeLog.keep_sampled_at == latest,
                )
                .with_for_update()
            )
        ).scalar_one_or_none()
    if row is None:
        raise KeepSampleError(404, "That task is not in this week's keep sample")
    if row.keep is not None:
        raise KeepSampleError(409, "Already answered")
    record = {"keep": keep, "decided_by": OWNER, "at": now.isoformat()}
    if note and note.strip():
        record["note"] = note.strip()[:1000]
    props = dict(row.properties or {})
    props["keep"] = record
    props["decisions"] = [
        *list(props.get("decisions") or []),
        {"decision": "keep" if keep else "discard", "decided_by": OWNER, "at": now.isoformat()},
    ][-20:]
    row.properties = props
    row.keep = keep
    row.keep_decided_at = now
    await session.commit()
    tasks, prs = await _context(session, tenant_id, [row.task_id])
    return item(row, tasks.get(row.task_id), prs.get(row.task_id))
