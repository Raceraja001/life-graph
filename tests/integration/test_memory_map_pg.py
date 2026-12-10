"""Memory map on Postgres (docs/specs/memory-map.md): load, owner edits, hourly enrich."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from life_graph.connectors.models import ConnectorAccount, ConnectorItem
from life_graph.main import app
from life_graph.models.assistant import Entity, EntityRelation, MemoryEntity
from life_graph.models.db import InterviewQuestion, Memory
from life_graph.services import memory_map, still_true, yearly_dates
from life_graph.services.interview import InterviewService
from life_graph.storage.database import async_session
from tests.integration.conftest import skip_on_db_error

pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture
async def world():
    """A tenant with: mother —takes→ medicine, "Amma" merged into mother, a hidden test thing."""
    tenant = f"t_map_{uuid.uuid4().hex[:8]}"
    async with async_session() as s:
        m1 = Memory(
            tenant_id=tenant, content="The owner's mother takes Telmisartan.", status="active"
        )
        m2 = Memory(tenant_id=tenant, content="Amma likes jasmine.", status="active")
        m3 = Memory(tenant_id=tenant, content="Old note.", status="archived")
        s.add_all([m1, m2, m3])
        await s.flush()
        mother = Entity(
            tenant_id=tenant, key="mother", name="mother", area="family", area_via="model"
        )
        med = Entity(tenant_id=tenant, key="telmisartan", name="Telmisartan", area=None)
        amma = Entity(tenant_id=tenant, key="amma", name="Amma")
        junk = Entity(tenant_id=tenant, key="junk", name="junk", area="hidden", area_via="owner")
        s.add_all([mother, med, amma, junk])
        await s.flush()
        amma.canonical_id = mother.id
        for mem, ent in ((m1, mother), (m1, med), (m2, amma), (m3, mother), (m1, junk)):
            s.add(MemoryEntity(memory_id=mem.id, entity_id=ent.id, tenant_id=tenant))
        s.add(
            EntityRelation(
                tenant_id=tenant,
                subject_id=mother.id,
                relation="takes",
                object_id=med.id,
                memory_id=m1.id,
            )
        )
        await s.commit()
        return {"tenant": tenant, "mother": mother.id, "med": med.id, "amma": amma.id, "m1": m1.id}


@skip_on_db_error
async def test_load_merges_names_hides_and_keeps_active_only(world) -> None:
    async with async_session() as s:
        data = await memory_map.load(s, world["tenant"])
    names = {e["name"]: e for e in data["entities"]}
    assert set(names) == {"mother", "Telmisartan"}  # Amma folded into mother, junk hidden
    assert len(names["mother"]["mems"]) == 2  # m1 + Amma's m2; archived m3 left out
    assert [{k: r[k] for k in ("s", "rel", "o", "mem")} for r in data["relations"]] == [
        {"s": str(world["mother"]), "rel": "takes", "o": str(world["med"]), "mem": str(world["m1"])}
    ]


@skip_on_db_error
async def test_api_area_and_merge(world) -> None:
    h = {"X-Tenant-ID": world["tenant"]}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t", headers=h) as c:
        r = await c.get("/api/v1/memory-map")
        assert r.status_code == 200 and len(r.json()["data"]["entities"]) == 2
        r = await c.patch(f"/api/v1/memory-map/entities/{world['med']}", json={"area": "health"})
        assert r.status_code == 200 and r.json()["data"]["area_via"] == "owner"
        r = await c.patch(f"/api/v1/memory-map/entities/{world['med']}", json={"area": "nonsense"})
        assert r.status_code == 422
        # Merging mother into Amma follows Amma's chain to mother itself: refused.
        r = await c.post(
            f"/api/v1/memory-map/entities/{world['mother']}/merge",
            json={"into": str(world["amma"])},
        )
        assert r.status_code == 422


class FakeLM:
    def __init__(self):
        self.calls = 0

    async def chat_local_only(self, messages, **_kw):
        self.calls += 1
        if "life area" in messages[0]["content"]:
            return json.dumps({"areas": {"Telmisartan": "health"}})
        return json.dumps(
            {"links": [["mother", "takes", "Telmisartan"], ["mother", "x", "nobody"]]}
        )


@skip_on_db_error
async def test_enrich_sets_missing_areas_reads_each_memory_once(world) -> None:
    lm = FakeLM()
    async with async_session() as s:
        got = await memory_map.enrich(s, world["tenant"], lm)
        await s.commit()
    assert got["areas_set"] == 1 and got["links_added"] == 0  # the one link exists already
    async with async_session() as s:
        again = await memory_map.enrich(s, world["tenant"], lm)
    assert again == {"areas_set": 0, "links_added": 0, "memories_read": 0, "dates_found": 0}


@skip_on_db_error
async def test_map_carries_area_questions_and_reminders(world) -> None:
    from datetime import UTC, datetime, timedelta

    from life_graph.models.db import Intention
    from life_graph.services import about_you

    async with async_session() as s:
        await about_you.seed(s, world["tenant"])
        s.add(
            Intention(
                tenant_id=world["tenant"],
                content="Check mother's blood pressure",
                trigger_type="time",
                trigger_time=datetime.now(UTC) + timedelta(days=2),
                status="pending",
            )
        )
        await s.commit()
    async with async_session() as s:
        data = await memory_map.load(s, world["tenant"])
    assert len(data["questions"]) == len(about_you.BANK)
    assert {q["area"] for q in data["questions"]} >= {"family", "health", "money"}
    rem = [c for c in data["coming_up"] if c["kind"] == "reminder"]
    assert rem and rem[0]["things"] == [str(world["mother"])]


class FakeEmbedder:
    async def embed_batch_async(self, texts, **_kw):
        return [[0.0] * 1024 for _ in texts]


@skip_on_db_error
async def test_edit_memory_rewords_and_drops_links(world) -> None:
    async with async_session() as s:
        m = await memory_map.edit_memory(
            s,
            world["tenant"],
            world["m1"],
            "The owner's mother takes Telmisartan 40mg.",
            FakeEmbedder(),
        )
        await s.commit()
        assert m.content.endswith("40mg.") and m.embedding is not None
    async with async_session() as s:
        data = await memory_map.load(s, world["tenant"])
    assert data["relations"] == []  # re-read by the hourly job
    with pytest.raises(ValueError):
        async with async_session() as s:
            await memory_map.edit_memory(s, world["tenant"], world["m1"], "  ", FakeEmbedder())


class DatesLM:
    async def chat_local_only(self, messages, **_kw):
        if "until" in messages[0]["content"]:
            return json.dumps({"from": "2027-05", "until": None})
        return "{}"


@skip_on_db_error
async def test_timeline_dates_and_replaced_memories(world) -> None:
    async with async_session() as s:
        got = await memory_map.enrich(s, world["tenant"], DatesLM())
        old = Memory(tenant_id=world["tenant"], content="Old fact.", status="superseded")
        s.add(old)
        await s.flush()
        old.superseded_by = world["m1"]
        s.add(MemoryEntity(memory_id=old.id, entity_id=world["mother"], tenant_id=world["tenant"]))
        await s.commit()
    assert got["dates_found"] == 2  # both active memories
    async with async_session() as s:
        data = await memory_map.load(s, world["tenant"])
    rows = {m["id"]: m for m in data["memories"]}
    assert rows[str(world["m1"])]["from"] == "2027-05-01"
    ended = rows[str(old.id)]
    assert ended["status"] == "superseded" and ended["until"]  # ends when m1 was saved


async def test_day_parses_partial_dates() -> None:
    assert memory_map._day("2027") == "2027-01-01"
    assert memory_map._day("2027-5") == "2027-05-01"
    assert memory_map._day("May 2027") is None
    assert memory_map._day("1800") is None


class _ChangesLM:
    """Says lines 1-6 of 7 can change."""

    async def chat_local_only(self, messages, **kw):
        return json.dumps({"changes": list(range(1, 7))})


@skip_on_db_error
async def test_still_true_pick_and_answers() -> None:
    """AC-9: changeable facts asked weekly; yes / ended / changed act on the memory."""
    tenant = f"t_st_{uuid.uuid4().hex[:8]}"
    old = datetime.now(UTC) - timedelta(days=60)
    async with async_session() as s:
        mems = [
            Memory(tenant_id=tenant, content=f"Fact {i}", status="active", created_at=old)
            for i in range(7)
        ]
        s.add_all(mems)
        await s.flush()
        assert await still_true.classify(s, tenant, _ChangesLM()) == 7
        assert await still_true.pick(s, tenant) == 5
        assert await still_true.pick(s, tenant) == 0  # already 5 open
        await s.commit()

    async with async_session() as s:
        qs = list(
            await s.scalars(select(InterviewQuestion).where(InterviewQuestion.tenant_id == tenant))
        )
        assert len(qs) == 5
        q_yes, q_end, q_new = qs[:3]
        svc = InterviewService(s)
        await svc.answer(tenant, q_yes.id, "yes")
        await svc.answer(tenant, q_end.id, "ended 2026-03")
        await svc.answer(tenant, q_new.id, "Now works at Zoho")
        await s.commit()
        assert q_yes.answer_capture_id is None and q_end.answer_capture_id is None
        assert q_new.answer_capture_id is not None
        refs = [uuid.UUID(q.origin_ref["memory_id"]) for q in (q_yes, q_end, q_new)]

    async with async_session() as s:
        got = {m.id: m for m in await s.scalars(select(Memory).where(Memory.id.in_(refs)))}
        yes, end, new = (got[r] for r in refs)
        assert yes.properties.get("map_checked") and yes.valid_until is None
        assert end.properties["owner_until"] == "2026-03-01" and end.valid_until is not None
        assert new.properties["owner_until"] and new.valid_until is not None
        data = await memory_map.load(s, tenant)
        rows = {r["id"]: r for r in data["memories"]}
        assert rows[str(end.id)]["until"] == "2026-03-01"
        assert rows[str(yes.id)]["checked"]
        assert sum(q.get("kind") == "still_true" for q in data["questions"]) == 2


@skip_on_db_error
async def test_whats_new_dates_and_week_counts(world) -> None:
    """AC-10: links and areas carry the day they were set; the week's counts."""
    async with async_session() as s:
        data = await memory_map.load(s, world["tenant"])
        assert all(r["at"] for r in data["relations"])
        mother = next(e for e in data["entities"] if e["name"] == "mother")
        assert mother["area_at"]
        counts = await memory_map.week_counts(
            s, world["tenant"], datetime.now(UTC) - timedelta(days=7)
        )
    assert counts["memories"] == 2 and counts["links"] == 1


class _DatesLM:
    async def chat_local_only(self, messages, **kw):
        return json.dumps(
            {"dates": [{"name": "mother", "kind": "birthday", "month": 1, "day": 2, "year": 1960}]}
        )


@skip_on_db_error
async def test_yearly_dates_read_set_and_shown(world) -> None:
    """AC-11: read from a memory that mentions a birthday; the owner's date wins; on the map."""
    tenant = world["tenant"]
    async with async_session() as s:
        m = Memory(tenant_id=tenant, content="Amma's birthday is on 2 January.", status="active")
        s.add(m)
        await s.flush()
        s.add(MemoryEntity(memory_id=m.id, entity_id=world["mother"], tenant_id=tenant))
        assert await yearly_dates.read_memories(s, tenant, _DatesLM()) == 1
        assert await yearly_dates.read_memories(s, tenant, _DatesLM()) == 0  # each memory once
        await s.commit()
    h = {"X-Tenant-ID": tenant}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t", headers=h) as c:
        r = await c.put(
            "/api/v1/memory-map/yearly",
            json={"entity_id": str(world["amma"]), "kind": "birthday", "month": 2, "day": 30},
        )
        assert r.status_code == 422
        # Amma is an alias of mother: the owner corrects the birthday on the alias row.
        r = await c.put(
            "/api/v1/memory-map/yearly",
            json={"entity_id": str(world["mother"]), "kind": "birthday", "month": 1, "day": 3},
        )
        assert r.status_code == 200 and r.json()["data"]["set_via"] == "owner"
        data = (await c.get("/api/v1/memory-map")).json()["data"]
        (row,) = data["yearly"]
        assert (row["month"], row["day"], row["set_via"]) == (1, 3, "owner")
        assert row["entity_id"] == str(world["mother"])
        r = await c.delete(f"/api/v1/memory-map/yearly/{row['id']}")
        assert r.status_code == 200
        assert (await c.get("/api/v1/memory-map")).json()["data"]["yearly"] == []


@skip_on_db_error
async def test_calendar_events_on_the_map(world) -> None:
    """AC-12: events in the window, tied to the things they name; upcoming ones in coming up."""
    tenant = world["tenant"]
    now = datetime.now(UTC)
    async with async_session() as s:
        acc = ConnectorAccount(
            tenant_id=tenant,
            connector="calendar",
            account_key="ics",
            display_name="Calendar",
            auth_method="app_password",
        )
        s.add(acc)
        await s.flush()
        for days, title in ((3, "Take mother to the clinic"), (-20, "Dinner"), (90, "Far off")):
            s.add(
                ConnectorItem(
                    tenant_id=tenant,
                    account_id=acc.id,
                    kind="event",
                    external_id=f"e{days}",
                    direction="none",
                    title=title,
                    starts_at=now + timedelta(days=days),
                    trust_tier="owner",
                    occurred_at=now + timedelta(days=days),
                )
            )
        await s.commit()
        data = await memory_map.load(s, tenant)
    titles = {e["text"]: e for e in data["events"]}
    assert set(titles) == {"Take mother to the clinic", "Dinner"}  # 90 days ahead is out
    assert titles["Take mother to the clinic"]["things"] == [str(world["mother"])]
    coming = [c["text"] for c in data["coming_up"] if c["kind"] == "event"]
    assert coming == ["Take mother to the clinic"]
