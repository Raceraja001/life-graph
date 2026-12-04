"""Burst guards (2026-11-21: one automated writer stored ~200 notes, then 290 merge approvals).

- a per-source write cap for writes the owner did not author (held, one notice, report line);
- fold-on-write of a near-duplicate from the same source;
- the nightly merge-suggestion job queues at most ``merge_suggest_nightly_max`` pairs.
"""

from __future__ import annotations

import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from life_graph.api.memories import create_memory
from life_graph.config import settings
from life_graph.models.schemas import MemoryCreate
from life_graph.services import merge_suggestions as ms
from life_graph.services.memory import write_guard as wg
from life_graph.services.morning_report.compose import compose
from tests.conftest import fake_request

NOW = datetime(2026, 11, 21, 8, 30, tzinfo=UTC)
VEC = [0.1] * 8


def _body(source: str = "developer_assistance", **kw) -> MemoryCreate:
    return MemoryCreate(content="a co-pilot note about a conflict", source_type=source, **kw)


@pytest.fixture
def fake_db(monkeypatch):
    """``async_session`` that yields a dummy; the guard's queries are patched per test."""
    monkeypatch.setattr(wg, "get_current_tenant_id", lambda: "t")

    @asynccontextmanager
    async def _session():
        yield SimpleNamespace()

    monkeypatch.setattr(wg, "async_session", _session)


# ── pure policy ──


def test_owner_writes_are_never_screened():
    assert wg.is_owner_write("self")
    for tier in ("verified", "external", "hostile_possible"):
        assert not wg.is_owner_write(tier)


def test_source_key_normalises():
    assert wg.source_key(" Developer_Assistance ") == "developer_assistance"
    assert wg.source_key(None) == "unknown"


def test_caps_default_and_per_source_override(monkeypatch):
    monkeypatch.setattr(settings, "write_cap_per_hour", 10)
    monkeypatch.setattr(settings, "write_cap_per_day", 60)
    monkeypatch.setattr(
        settings, "write_cap_overrides", '{"Noisy": {"hour": 2}, "bulk": {"hour": 0, "day": 0}}'
    )
    assert wg.limits_for("developer_assistance") == (10, 60)
    assert wg.limits_for("noisy") == (2, 60)
    assert wg.limits_for("bulk") == (0, 0)
    monkeypatch.setattr(settings, "write_cap_overrides", "not json")
    assert wg.limits_for("noisy") == (10, 60)


def test_over_cap_windows():
    assert wg.over_cap(9, 9, (10, 60)) is None
    assert wg.over_cap(10, 10, (10, 60)) == "over 10/hour"
    assert wg.over_cap(3, 60, (10, 60)) == "over 60/day"
    assert wg.over_cap(500, 5000, (0, 0)) is None


def test_folded_properties_keeps_count_and_last_refs():
    props = {"category": "x"}
    for i in range(25):
        props = wg.folded_properties(props, {"n": i}, keep=20)
    assert props["folded_count"] == 25
    assert [r["n"] for r in props["folded"]] == list(range(5, 25))
    assert props["category"] == "x"


def test_fold_threshold_defaults_to_dedup(monkeypatch):
    monkeypatch.setattr(settings, "write_fold_threshold", None)
    assert wg.fold_threshold() == settings.dedup_threshold
    monkeypatch.setattr(settings, "write_fold_threshold", 0.88)
    assert wg.fold_threshold() == 0.88


# ── screen ──


async def test_screen_owner_skips_everything(fake_db, monkeypatch):
    embed = AsyncMock(return_value=VEC)
    out = await wg.screen(_body("manual"), "self", embed, now=NOW)
    assert out.action == "allow" and embed.await_count == 0


async def test_screen_folds_near_duplicate_from_same_source(fake_db, monkeypatch):
    monkeypatch.setattr(settings, "write_fold_threshold", None)
    near = AsyncMock(return_value=("m1", settings.dedup_threshold + 0.01))
    counts = AsyncMock(return_value=(0, 0))
    monkeypatch.setattr(wg, "nearest_same_source", near)
    monkeypatch.setattr(wg, "recent_counts", counts)
    out = await wg.screen(_body(), "external", AsyncMock(return_value=VEC), now=NOW)
    assert out.action == "fold" and out.target == "m1"
    assert near.await_args.args[2] == "developer_assistance"
    counts.assert_not_awaited()


async def test_screen_below_threshold_is_not_folded(fake_db, monkeypatch):
    monkeypatch.setattr(wg, "nearest_same_source", AsyncMock(return_value=("m1", 0.5)))
    monkeypatch.setattr(wg, "recent_counts", AsyncMock(return_value=(0, 0)))
    out = await wg.screen(_body(), "external", AsyncMock(return_value=VEC), now=NOW)
    assert out.action == "allow" and out.embedding == VEC


async def test_screen_holds_over_cap(fake_db, monkeypatch):
    monkeypatch.setattr(settings, "write_cap_per_hour", 10)
    monkeypatch.setattr(wg, "nearest_same_source", AsyncMock(return_value=None))
    monkeypatch.setattr(wg, "recent_counts", AsyncMock(return_value=(10, 40)))
    out = await wg.screen(_body(), "external", AsyncMock(return_value=VEC), now=NOW)
    assert out.action == "hold" and out.reason == "over 10/hour"


async def test_screen_fails_open(fake_db, monkeypatch):
    monkeypatch.setattr(wg, "nearest_same_source", AsyncMock(side_effect=RuntimeError("db down")))
    out = await wg.screen(_body(), "external", AsyncMock(return_value=VEC), now=NOW)
    assert out.action == "allow"


async def test_screen_off_switch(fake_db, monkeypatch):
    monkeypatch.setattr(settings, "write_guard_enabled", False)
    embed = AsyncMock(return_value=VEC)
    assert (await wg.screen(_body(), "external", embed)).action == "allow"
    assert embed.await_count == 0


# ── hold / notice ──


async def test_hold_stores_archived_and_notifies_once_per_day(fake_db, monkeypatch):
    notify = AsyncMock()
    monkeypatch.setattr(wg, "_notify", notify)
    store = SimpleNamespace(store=AsyncMock(return_value="row"))
    decision = wg.Screen("hold", "developer_assistance", "t", reason="over 10/hour", embedding=VEC)

    monkeypatch.setattr(wg, "held_today", AsyncMock(return_value=0))
    assert await wg.hold(decision, _body(), store, "external") == "row"
    kw = store.store.await_args.kwargs
    held_body = store.store.await_args.args[0]
    assert kw["status"] == "archived" and kw["embedding"] == VEC
    assert held_body.properties["held"]["source"] == "developer_assistance"
    assert notify.await_count == 1

    monkeypatch.setattr(wg, "held_today", AsyncMock(return_value=3))
    await wg.hold(decision, _body(), store, "external")
    assert notify.await_count == 1


# ── the route ──


def _row(content="x", status="pending", props=None):
    return SimpleNamespace(
        id=uuid.uuid4(),
        content=content,
        reasoning=None,
        tags=[],
        properties=props or {},
        importance=0.5,
        confidence=0.5,
        source_type="developer_assistance",
        created_at=NOW,
        status=status,
        access_count=0,
        extraction_tier="manual",
        extraction_confidence=None,
    )


def _fakes():
    manager = SimpleNamespace(
        generate_embedding=AsyncMock(return_value=VEC), ingest=AsyncMock(return_value=[])
    )
    store = SimpleNamespace(
        find_exact_duplicate=AsyncMock(return_value=None),
        store=AsyncMock(side_effect=lambda body, **kw: _row(body.content)),
    )
    return manager, store


async def test_route_fold_returns_existing_without_new_row(monkeypatch):
    target = _row(status="active")
    monkeypatch.setattr(wg, "screen", AsyncMock(return_value=wg.Screen("fold", "s", target="m")))
    monkeypatch.setattr(wg, "fold", AsyncMock(return_value=target))
    manager, store = _fakes()
    res = await create_memory(fake_request(), _body(), manager=manager, store=store)
    assert store.store.await_count == 0 and manager.ingest.await_count == 0
    assert res["data"][0].status == "active"


async def test_route_hold_skips_the_pipeline(monkeypatch):
    held = _row(status="archived", props={"held": {"source": "s"}})
    monkeypatch.setattr(wg, "screen", AsyncMock(return_value=wg.Screen("hold", "s", reason="r")))
    hold = AsyncMock(return_value=held)
    monkeypatch.setattr(wg, "hold", hold)
    manager, store = _fakes()
    res = await create_memory(fake_request(), _body(), manager=manager, store=store)
    assert hold.await_count == 1 and manager.ingest.await_count == 0
    assert res["data"][0].status == "archived"


async def test_route_owner_write_reaches_pipeline(monkeypatch):
    """A paired phone's own note is tier self: screened as allow, stored as before."""
    manager, store = _fakes()
    await create_memory(
        fake_request(device_id="phone-1"), _body("manual"), manager=manager, store=store
    )
    assert manager.ingest.await_count == 1


# ── merge-suggestion nightly cap ──


def test_top_candidates_keeps_closest():
    cands = [(0.86 + i / 1000, f"r{i}") for i in range(40)]
    chosen, left = ms.top_candidates(cands, 25)
    assert len(chosen) == 25 and left == 15
    assert chosen[0][0] == max(c[0] for c in cands)
    assert min(c[0] for c in chosen) > max(c[0] for c in cands if c not in chosen) - 1e-9
    assert ms.top_candidates(cands, 0) == (sorted(cands, reverse=True), 0)


async def test_nightly_scan_queues_at_most_cap_and_notifies_once(monkeypatch):
    monkeypatch.setattr(settings, "merge_suggest_nightly_max", 25)
    monkeypatch.setattr(settings, "merge_review_low", 0.85)
    monkeypatch.setattr(settings, "dedup_threshold", 0.92)
    mems = [
        SimpleNamespace(id=uuid.uuid4(), embedding=[1.0], status="active", content="c")
        for _ in range(60)
    ]
    # Each memory has one distinct neighbour: 30 disjoint pairs above the review line.
    partner = {str(mems[i].id): mems[i + 1] for i in range(0, 60, 2)}
    partner.update({str(mems[i + 1].id): mems[i] for i in range(0, 60, 2)})
    calls = iter(mems)

    async def find_similar(_emb, threshold, limit):
        mem = next(calls)
        return [(partner[str(mem.id)], 0.86 + (hash(mem.id) % 50) / 1000)]

    store = SimpleNamespace(
        list_memories=AsyncMock(return_value=(mems, None)), find_similar=find_similar
    )
    added: list = []
    session = SimpleNamespace(
        execute=AsyncMock(
            return_value=SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: []))
        ),
        add=added.append,
        flush=AsyncMock(),
    )
    notify = AsyncMock()
    monkeypatch.setattr(ms, "_notify_capped", notify)
    queued = await ms.MergeSuggestionService(session, store).scan_and_queue("t")
    assert queued == 25 and len(added) == 25
    notify.assert_awaited_once_with("t", 25, 5)
    sims = sorted((a.payload["similarity"] for a in added), reverse=True)
    assert sims == [a.payload["similarity"] for a in added]


# ── morning report line ──


def test_morning_report_names_the_held_source():
    facts = {
        "night_shift": dict.fromkeys(
            ("merged", "waiting", "failed", "dismissed", "no_changes", "queued"), 0
        ),
        "failed_tasks": [],
        "breakers": {"tripped": 0, "open": []},
        "health_checks": [],
        "releases": [],
        "images": {"status": "healthy", "missing": [], "total": 4},
        "keep_sample": {"due": False, "unanswered": 0},
        "write_caps": [
            {"source": "developer_assistance", "held": 192, "hour": 10, "day": 60},
            {"source": "jarvis", "held": 1, "hour": 10, "day": 60},
        ],
    }
    lines = compose(facts)["lines"]
    assert "Write cap: held 192 memories from developer_assistance (cap 10/hour, 60/day)." in lines
    assert "Write cap: held 1 memory from jarvis (cap 10/hour, 60/day)." in lines
