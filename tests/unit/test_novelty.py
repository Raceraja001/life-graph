"""Learn only what is new: repeated report facts make no new memory (2026-12-26)."""

from __future__ import annotations

from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from life_graph.config import settings
from life_graph.core.memory_manager import MemoryManager
from life_graph.extraction.rules import ExtractedFact
from life_graph.services.memory import novelty

VEC = [0.1] * 8
SAID = "The owner has a project called Pulse with a command line tool."


def _noted(content=SAID, status="pending"):
    return SimpleNamespace(id="old", content=content, status=status, properties={})


@pytest.fixture
def nearest(monkeypatch):
    """The rows the similarity query answers with; ``None`` makes the database fail."""
    answer = SimpleNamespace(rows=[], traces=AsyncMock())

    @asynccontextmanager
    async def _session():
        if answer.rows is None:
            raise ConnectionError("no database")
        result = SimpleNamespace(all=lambda: answer.rows)
        yield SimpleNamespace(execute=AsyncMock(return_value=result))

    monkeypatch.setattr(novelty, "get_current_tenant_id", lambda: "t")
    monkeypatch.setattr(novelty, "async_session", _session)
    monkeypatch.setattr(novelty, "_note_repeat", answer.traces)
    return answer


@pytest.mark.parametrize(
    ("source", "tier", "applies"),
    [
        ("developer_activity", "external", True),
        (" Developer_Activity ", None, True),
        ("developer_activity", "self", False),
        ("capture", "external", False),
        (None, None, False),
    ],
)
def test_only_listed_writers_and_never_the_owner(source, tier, applies):
    assert novelty.applies_to(source, tier) is applies


def test_empty_setting_turns_it_off(monkeypatch):
    monkeypatch.setattr(settings, "novelty_sources", "")
    assert not novelty.applies_to("developer_activity", "external")


@pytest.mark.asyncio
@pytest.mark.parametrize("status", ["active", "pending", "rejected"])
async def test_a_repeat_is_found_and_traced(nearest, status):
    nearest.rows = [(_noted(status=status), 0.83)]
    found = await novelty.find_repeat(SAID, "developer_activity", "external", VEC)
    assert found.id == "old"
    nearest.traces.assert_awaited_once()


@pytest.mark.asyncio
async def test_a_new_fact_is_new(nearest):
    nearest.rows = [(_noted(), 0.787)]
    assert await novelty.find_repeat("x", "developer_activity", "external", VEC) is None
    nearest.traces.assert_not_awaited()


@pytest.mark.asyncio
async def test_the_opposite_is_not_a_repeat(nearest):
    nearest.rows = [(_noted("The owner uses Docker."), 0.95)]
    said = "The owner does not use Docker."
    assert await novelty.find_repeat(said, "developer_activity", "external", VEC) is None


@pytest.mark.asyncio
async def test_a_failed_check_never_loses_a_fact(nearest):
    nearest.rows = None
    assert await novelty.find_repeat(SAID, "developer_activity", "external", VEC) is None


@pytest.mark.asyncio
@pytest.mark.parametrize(("source", "stored_count"), [("developer_activity", 0), ("capture", 1)])
async def test_the_pipeline_stores_no_repeat(nearest, source, stored_count):
    nearest.rows = [(_noted(status="rejected"), 0.9)]
    store = SimpleNamespace(
        find_exact_duplicate=AsyncMock(return_value=None),
        find_similarity_candidates=AsyncMock(return_value=[]),
        store=AsyncMock(return_value=SimpleNamespace(id="new", properties={}, tenant_id="t")),
    )
    mgr = MemoryManager.__new__(MemoryManager)
    mgr._tagger = SimpleNamespace(score=lambda content, context: (0.5, "normal"))
    mgr._contradiction_detector = SimpleNamespace(check_candidates=AsyncMock(return_value=[]))
    mgr._store = store
    fact = ExtractedFact(content=SAID, fact_type="fact", confidence=0.9)
    memory = await mgr._process_fact(
        fact, context=None, source=source, trust_tier="external", embedding=VEC
    )
    assert store.store.await_count == stored_count
    assert memory.id == ("new" if stored_count else "old")
