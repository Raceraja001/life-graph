"""Every 5 minutes: is the shared local model server answering? (services/dev/model_health.py)"""

from __future__ import annotations

from datetime import UTC, datetime

from life_graph.services.dev import model_health
from life_graph.storage.database import async_session
from life_graph.workers.runtime_health import _alert_tenants


async def check_resident_model(ctx: dict | None = None) -> dict:
    """Check the resident server; tells the runtime-health tenants when it goes down or returns."""
    now = datetime.now(UTC)
    async with async_session() as session:
        # Plus whoever was told it is down, so they also hear that it is back.
        tenants = set(await _alert_tenants(session, now))
        down = await session.execute(model_health.tenants_down(model_health.RESIDENT_KEY))
        tenants |= set(down.scalars())
    return {"status": await model_health.check_resident(async_session, sorted(tenants), now=now)}
