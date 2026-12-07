"""Telling the owner: a release to approve, a failed release, a live product that is down.

The worker asks every live product for its health path every 5 minutes, from the port
people use. Two failures in a row alert once; the next good answer says it is back. The
alert path is the one for coding models (services/dev/model_health.py).
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any

import httpx
from sqlalchemy import select

from life_graph.core.events import Event, EventType, event_bus
from life_graph.models.db import Approval, ProductRelease, Project
from life_graph.services.dev import model_health
from life_graph.services.dev.automation.wiring import notice_handler

logger = logging.getLogger(__name__)

FAILURES = 2


async def announce(tenant_id: str, key: str, title: str, body: str) -> None:
    """One notification and one race-app push. Never raises."""
    try:
        await notice_handler.on_notice(
            Event(
                type=EventType.AUTOMATION_NOTICE,
                payload={"tenant_id": tenant_id, "kind": "product_release", "title": title,
                         "body": body[:500], "key": key},
                source="product_deploy",
            )
        )  # fmt: skip
    except Exception:  # noqa: BLE001
        logger.warning("Product release notification failed", exc_info=True)
    await model_health.send_race_app_alert(key, title, body)


async def ask_owner(tenant_id: str, appr: Approval) -> None:
    await event_bus.emit(
        EventType.APPROVAL_FILED,
        {"tenant_id": tenant_id, "approval_id": str(appr.id), "kind": appr.kind,
         "title": appr.title, "detail": appr.detail},
        source="product_deploy",
    )  # fmt: skip


def after(health: dict[str, Any], ok: bool, now: datetime) -> tuple[dict[str, Any], str | None]:
    """The next health state, and ``down`` / ``up`` when the owner should hear about it."""
    if ok:
        return {}, "up" if health.get("down_since") else None
    failures = int(health.get("failures") or 0) + 1
    since = health.get("down_since")
    if since or failures < FAILURES:
        return {"failures": failures, **({"down_since": since} if since else {})}, None
    return {"failures": failures, "down_since": now.isoformat()}, "down"


async def _answers(row: ProductRelease) -> bool:
    path = (row.details.get("contract") or {}).get("health") or "/"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            return (await client.get(f"http://127.0.0.1:{row.port}{path}")).is_success
    except httpx.HTTPError:
        return False


async def check_live(sf: Any, *, now: datetime | None = None) -> dict[str, int]:
    """Check every live product once. A product being released right now is skipped."""
    now = now or datetime.now(UTC)
    out = {"live": 0, "down": 0}
    async with sf() as session:
        busy = select(ProductRelease.project_id).where(ProductRelease.status == "deploying")
        found = await session.execute(
            select(ProductRelease, Project.name)
            .join(Project, Project.id == ProductRelease.project_id)
            .where(ProductRelease.status == "live", ProductRelease.project_id.not_in(busy))
        )
        live = [(r, n) for r, n in found.all()]
    for row, name in live:
        ok = await _answers(row)
        out["live"] += 1
        out["down"] += not ok
        before = row.details.get("health") or {}
        state, say = after(before, ok, now)
        if state != before:
            async with sf() as session:
                stored = await session.get(ProductRelease, row.id, with_for_update=True)
                if stored is None or stored.status != "live":
                    continue
                stored.details = {**stored.details, "health": state}
                await session.commit()
        key = f"product-{row.project_id.hex[:12]}"
        if say == "down":
            await announce(row.tenant_id, key, f"{name} is down",
                           "The live version stopped answering. Open the product page in race-app "
                           "to go back to the previous version.")  # fmt: skip
        elif say == "up":
            await announce(row.tenant_id, key, f"{name} is working again", "It answers again.")
    return out
