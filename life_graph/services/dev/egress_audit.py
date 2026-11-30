"""What a task's egress proxy said, kept after the proxy is gone.

The per-task egress proxy (``services/browser_egress_proxy.py``, started by
``task_runtime``) answers ``403`` when a name does not resolve, resolves to a
non-public address or is off the allowlist, and ``502`` when the pinned
upstream cannot be reached. The claude_code CLI reports either as
``ERR_PROXY_TUNNEL`` ("the proxy refused the tunnel"). The proxy's own log is
the only record of *why*, and it lived in a container that teardown removes.

So before teardown the runtime reads the container's last log lines and this
module turns them into audit records -- ``{at, destination, verdict, reason}``,
nothing else: the proxy never logs request bodies or headers, and an unknown
line is kept only as its level and a clipped, scrubbed message.

It also answers one question for the dispatcher (drivers/run_health.py) and
the outcome log (drivers/climb_audit.py): was this failure the machine's
fault? A driver result carrying ``ERR_PROXY_TUNNEL``, or a proxy denial of a
host that *is* on the allowlist, is ``infra``: the fence did its job on a
destination it should have let through (DNS, the upstream, the network).

Pure functions; no docker here.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from life_graph.drivers.cli_failure import scrub_secrets
from life_graph.services.browser_egress_proxy import parse_origin_rules

#: How many proxy log lines the runtime keeps (``docker logs --tail``).
TAIL_LINES = 50
_REASON_MAX = 200

#: What a CLI prints when the proxy refused its CONNECT (403 or 502).
TUNNEL_MARKERS = ("err_proxy_tunnel", "proxy refused the tunnel")

_STAMP = r"(?P<at>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:,\d+)?)"
_LEVEL = r"(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)"
_PREFIX = re.compile(rf"^{_STAMP}\s+{_LEVEL}\s+\S+\s+(?P<msg>.*)$")
_DENIED = re.compile(
    r"^egress denied tenant=\S+ errand=\S+ (?P<method>[A-Z]+) (?P<dest>\S+): (?P<reason>.*)$"
)
_DENIED_SUMMARY = re.compile(r"^denied egress: (?P<method>[A-Z]+) (?P<dest>\S+): (?P<reason>.*)$")
_UPSTREAM = re.compile(
    r"^egress upstream (?P<dest>\S+) \(pinned (?P<ip>[^)]*)\) unreachable: (?P<reason>.*)$"
)
_CONN_FAILED = re.compile(r"^egress proxy connection failed: (?P<reason>.*)$")
# Lifecycle lines, including the start-up "bound to 0.0.0.0" notice every
# task-runtime proxy logs (it is contained by its bridge): not audit records.
_SERVING = re.compile(r"^browser egress proxy (serving|stopping|is bound to)")


def _clip(text: str) -> str:
    flat = " ".join(scrub_secrets(text or "").split())
    return flat if len(flat) <= _REASON_MAX else flat[: _REASON_MAX - 1] + "…"


def _split_dest(dest: str) -> tuple[str, int]:
    """``host:443`` / ``https://host`` / ``[::1]:443`` -> (host, port)."""
    text = dest.strip()
    scheme_port = 443
    if "://" in text:
        scheme, text = text.split("://", 1)
        scheme_port = 80 if scheme.lower() == "http" else 443
        text = text.split("/", 1)[0]
    if text.startswith("["):
        host, _, rest = text[1:].partition("]")
        port = rest.lstrip(":")
        return host.lower(), int(port) if port.isdigit() else scheme_port
    host, sep, port = text.rpartition(":")
    if sep and port.isdigit():
        return host.lower(), int(port)
    return text.lower(), scheme_port


def _allowlisted(dest: str, rules: Sequence[Any]) -> bool:
    if not rules:
        return False
    host, port = _split_dest(dest)
    return any(r.matches("https", host, port) for r in rules)


def _origins(allowlist: Iterable[str]) -> list[str]:
    out = []
    for entry in allowlist or ():
        entry = str(entry).strip()
        if entry:
            out.append(entry if "://" in entry else f"https://{entry}")
    return out


def parse_log(text: str, allowlist: Iterable[str] = ()) -> dict[str, Any]:
    """Audit records from a proxy's log tail.

    ``{"lines", "records", "denied", "unreachable", "allowlisted_denials"}``:
    ``records`` is in log order, each ``{at, destination, verdict, reason}``
    (verdict ``denied`` | ``upstream_unreachable`` | ``error``, plus
    ``allowlisted: True`` when the destination is on *allowlist*), or
    ``{at, verdict: "log", level, reason}`` for any other WARNING/ERROR line.
    ``allowlisted_denials`` counts denied or unreachable allowlisted hosts --
    the infra signal.
    """
    rules = parse_origin_rules(_origins(allowlist))
    lines = [ln for ln in (text or "").splitlines() if ln.strip()][-TAIL_LINES:]
    records: list[dict[str, Any]] = []
    for raw in lines:
        m = _PREFIX.match(raw.strip())
        at, level, msg = (m["at"], m["level"], m["msg"]) if m else (None, None, raw.strip())
        rec: dict[str, Any] | None = None
        for pattern, verdict in (
            (_DENIED, "denied"),
            (_DENIED_SUMMARY, "denied"),
            (_UPSTREAM, "upstream_unreachable"),
        ):
            hit = pattern.match(msg)
            if hit:
                dest = hit["dest"][:120]
                rec = {"destination": dest, "verdict": verdict, "reason": _clip(hit["reason"])}
                if _allowlisted(dest, rules):
                    rec["allowlisted"] = True
                break
        if rec is None:
            hit = _CONN_FAILED.match(msg)
            if hit:
                rec = {"destination": None, "verdict": "error", "reason": _clip(hit["reason"])}
            elif _SERVING.match(msg) or level not in ("WARNING", "ERROR", "CRITICAL"):
                continue
            else:
                rec = {"verdict": "log", "level": level, "reason": _clip(msg)}
        records.append({"at": at, **rec})
    # The shutdown summary repeats denials already logged; keep one of each.
    seen: set[tuple] = set()
    unique = []
    for r in records:
        key = (r.get("destination"), r["verdict"], r.get("reason"))
        if r["verdict"] == "denied" and key in seen:
            continue
        seen.add(key)
        unique.append(r)
    return {
        "lines": len(lines),
        "records": unique,
        "denied": sum(1 for r in unique if r["verdict"] == "denied"),
        "unreachable": sum(1 for r in unique if r["verdict"] == "upstream_unreachable"),
        "allowlisted_denials": sum(1 for r in unique if r.get("allowlisted")),
    }


def _runtime(metadata: Mapping[str, Any] | None) -> Mapping[str, Any]:
    runtime = (metadata or {}).get("runtime")
    return runtime if isinstance(runtime, Mapping) else {}


def allowlisted_denials(metadata: Mapping[str, Any] | None) -> list[dict[str, Any]]:
    """The allowlisted hosts the proxy refused or could not reach, from a result's metadata."""
    audit = _runtime(metadata).get("egress_audit")
    records = audit.get("records") if isinstance(audit, Mapping) else None
    return [r for r in records or [] if isinstance(r, Mapping) and r.get("allowlisted")]


def tunnel_refused(text: str | None) -> bool:
    """Whether *text* is the CLI saying the proxy refused its tunnel."""
    low = (text or "").lower()
    return any(m in low for m in TUNNEL_MARKERS)


def infra_reason(error: str | None, metadata: Mapping[str, Any] | None = None) -> str | None:
    """Why a failed run is an egress infra failure, or None when it is not one."""
    denials = allowlisted_denials(metadata)
    if denials:
        first = denials[0]
        return _clip(
            f"egress proxy {first.get('verdict')} allowlisted {first.get('destination')}: "
            f"{first.get('reason')}"
        )
    md = metadata or {}
    failure = md.get("failure") if isinstance(md.get("failure"), Mapping) else {}
    for text in (error, failure.get("message") if failure else None):
        if tunnel_refused(text):
            return "ERR_PROXY_TUNNEL: the egress proxy refused the tunnel"
    return None
