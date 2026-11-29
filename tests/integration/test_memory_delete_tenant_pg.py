"""Deleting a memory stays inside the caller's tenant, against the database.

``PostgresMemoryStore.delete`` (``DELETE /api/v1/memories/{id}``, MCP
``forget``) is a hard delete. A caller in another tenant gets ``False`` and
must leave the memory *and* its ``memory_sessions`` rows alone: before
2026-11-29 the session rows were deleted unscoped, ahead of the tenant check.
"""

from __future__ import annotations

import hashlib
import uuid

import pytest
from sqlalchemy import func, select

from tests.integration.conftest import skip_on_db_error

pytestmark = pytest.mark.asyncio


async def _seed_memory_with_session(tenant: str, content: str) -> uuid.UUID:
    from life_graph.models.db import Memory, MemorySession, Session
    from life_graph.storage.database import async_session

    async with async_session() as s:
        m = Memory(
            content=content,
            tenant_id=tenant,
            content_hash=hashlib.sha256(f"{content}{uuid.uuid4()}".encode()).hexdigest(),
            importance=0.5,
            tags=["test"],
            status="active",
            trust_tier="verified",
            source_type="test",
        )
        sess = Session(tenant_id=tenant)
        s.add_all([m, sess])
        await s.flush()
        s.add(MemorySession(memory_id=m.id, session_id=sess.id))
        await s.commit()
        return m.id


async def _counts(memory_id: uuid.UUID) -> tuple[int, int]:
    from life_graph.models.db import Memory, MemorySession
    from life_graph.storage.database import async_session

    async with async_session() as s:
        n_mem = await s.scalar(select(func.count()).where(Memory.id == memory_id))
        n_ses = await s.scalar(
            select(func.count())
            .select_from(MemorySession)
            .where(MemorySession.memory_id == memory_id)
        )
        return int(n_mem or 0), int(n_ses or 0)


@skip_on_db_error
async def test_delete_from_another_tenant_leaves_memory_and_session_rows():
    from life_graph.core.tenant import tenant_scope
    from life_graph.storage.postgres import PostgresMemoryStore

    run = uuid.uuid4().hex[:8]
    a, b = f"memdel_a_{run}", f"memdel_b_{run}"
    mid = await _seed_memory_with_session(a, f"A fact with a session {run}")
    assert await _counts(mid) == (1, 1)

    store = PostgresMemoryStore()
    with tenant_scope(b):
        assert await store.delete(mid) is False
    # Untouched: the memory and its session row both survive.
    assert await _counts(mid) == (1, 1)

    with tenant_scope(a):
        assert await store.delete(mid) is True
    # A hard delete: the row and its session row are gone.
    assert await _counts(mid) == (0, 0)
