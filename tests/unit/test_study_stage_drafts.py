import uuid
from datetime import date

import pytest

from life_graph.services.study import stage_drafts
from tests.unit.fakes import FakeSession, FakeResult, sql

# Helper to create a uuid string

def make_uuid():
    return uuid.uuid4()


@pytest.mark.asyncio
async def test_stage_drafts_inserts_new_card():
    """When a card does not yet exist, stage_drafts returns its new id."""
    new_id = make_uuid()
    # FakeSession returns the id on the first execute call
    session = FakeSession(FakeResult([new_id]))
    ids = await stage_drafts(
        session=session,
        tenant_id="tenant1",
        cards=[{"front": "What is 2+2?", "back": "4"}],
        deck="math",
        today=date.today(),
        source_kind="memory",
        source_id=None,
    )
    assert ids == [new_id]


@pytest.mark.asyncio
async def test_stage_drafts_skips_existing_card():
    """If a card with the same front already exists, it is skipped."""
    existing_id = make_uuid()
    # First card inserted, second conflicts (return None)
    session = FakeSession(FakeResult([existing_id]), FakeResult([]))
    ids = await stage_drafts(
        session=session,
        tenant_id="tenant1",
        cards=[
            {"front": "Existing card", "back": "Answer"},
            {"front": "Existing card", "back": "Answer"},
        ],
        deck="general",
        today=date.today(),
        source_kind="memory",
        source_id=None,
    )
    assert ids == [existing_id]


@pytest.mark.asyncio
async def test_stage_drafts_sets_source_memory_id_when_memory():
    """Cards sourced from memory should have source_memory_id populated."""
    new_id = make_uuid()
    source_id = make_uuid()
    session = FakeSession(FakeResult([new_id]))
    await stage_drafts(
        session=session,
        tenant_id="tenant1",
        cards=[{"front": "Memory card", "back": "Content"}],
        deck="general",
        today=date.today(),
        source_kind="memory",
        source_id=source_id,
    )
    # The statement should contain the source_memory_id value
    stmt_sql = sql(session.statements[0])
    assert f"{source_id}" in stmt_sql
    assert "source_memory_id" in stmt_sql


@pytest.mark.asyncio
async def test_stage_drafts_defaults_deck_and_due_on():
    """When deck is omitted, it defaults to 'general' and due_on is set to today."""
    new_id = make_uuid()
    session = FakeSession(FakeResult([new_id]))
    today = date(2024, 1, 1)
    await stage_drafts(
        session=session,
        tenant_id="tenant1",
        cards=[{"front": "Card", "back": "Back"}],
        deck="",
        today=today,
        source_kind="memory",
        source_id=None,
    )
    stmt_sql = sql(session.statements[0])
    assert "general" in stmt_sql
    assert f"{today}" in stmt_sql
