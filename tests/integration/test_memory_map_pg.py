"""Memory map on Postgres (docs/specs/memory-map.md): load, owner edits, hourly enrich."""

from __future__ import annotations

import json
import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from life_graph.main import app
from life_graph.models.assistant import Entity, EntityRelation, MemoryEntity
from life_graph.models.db import Memory
from life_graph.services import memory_map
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
    assert data["relations"] == [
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
