"""Hourly: areas for new things and named links from new memories (services/memory_map.py)."""

from __future__ import annotations

from sqlalchemy import select

from life_graph.models.assistant import Entity
from life_graph.runtime import get_lm_client
from life_graph.services import memory_map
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
            await session.commit()
    return out
