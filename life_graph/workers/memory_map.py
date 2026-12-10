"""The Memory map's background jobs (services/memory_map.py, services/still_true.py).

Hourly: areas for new things, named links and dates from new memories, which facts can
change, and birthdays / anniversaries. Weekly (Sunday 07:00 IST): the "still true?" questions.
"""

from __future__ import annotations

from sqlalchemy import select

from life_graph.models.assistant import Entity
from life_graph.runtime import get_lm_client
from life_graph.services import memory_map, still_true, yearly_dates
from life_graph.storage.database import async_session


async def enrich_memory_map(ctx: dict | None = None) -> dict:
    """Each tenant with entities, one transaction per tenant; local model only."""
    async with async_session() as session:
        tenants = list(await session.scalars(select(Entity.tenant_id).distinct()))
    out = {}
    lm = get_lm_client()
    for tenant in tenants:
        async with async_session() as session:
            out[tenant] = await memory_map.enrich(session, tenant, lm)
            out[tenant]["changes_marked"] = await still_true.classify(session, tenant, lm)
            out[tenant]["yearly_added"] = await yearly_dates.read_memories(session, tenant, lm)
            await session.commit()
    return out


async def pick_still_true(ctx: dict | None = None) -> dict:
    """Weekly: top each tenant's open "still true?" questions up to 5."""
    async with async_session() as session:
        tenants = list(await session.scalars(select(Entity.tenant_id).distinct()))
    out = {}
    for tenant in tenants:
        async with async_session() as session:
            out[tenant] = await still_true.pick(session, tenant)
            await session.commit()
    return out
