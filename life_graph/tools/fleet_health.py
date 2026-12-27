"""fleet_health: read-only health of every machine on the tailnet (ops).

The checks live in services/fleet_health.py. This tool changes nothing: a
fix (stop a process, prune containers or files) is proposed by ops through
the command-propose contract and waits for the owner's approval.
"""

from __future__ import annotations

from typing import Any

from life_graph.services.fleet_health import check_fleet
from life_graph.tools.registry import tool


@tool(
    name="fleet_health",
    description=(
        "Read-only health of the owner's machines: load, RAM, swap, disk and GPU VRAM"
        " for this machine, the Windows host and any configured SSH host (the laptop)."
        " Each host is ok, alert (with the thresholds crossed) or unknown (could not"
        " check: offline or needs an approval). Changes nothing."
    ),
    parameters_schema={"type": "object", "properties": {}},
)
async def fleet_health() -> dict[str, Any]:
    """Check every configured host. Never raises."""
    try:
        return await check_fleet()
    except Exception as exc:  # a health check must never break the agent loop
        return {"overall": "unknown", "hosts": [], "error": str(exc)}
