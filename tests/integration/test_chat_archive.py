"""Hidden chats (docs/specs/web-chat-wave1.md AC-W6.2): ``archived`` takes a chat off the
list and out of search, keeps it stored, and ``false`` brings it back."""

from __future__ import annotations

import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from life_graph.models.db import AgentSession
from life_graph.services.lead import LEAD
from life_graph.storage.database import async_session
from tests.integration.conftest import skip_on_db_error

TENANT = f"arch_{uuid.uuid4().hex[:8]}"
HEADERS = {"X-Tenant-ID": TENANT}


@pytest_asyncio.fixture
async def client():
    from life_graph.main import app

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test", headers=HEADERS
    ) as c:
        yield c


async def _chat(text: str) -> str:
    async with async_session() as session:
        row = AgentSession(tenant_id=TENANT, user_message=text, routed_to=LEAD, context={})
        session.add(row)
        await session.commit()
        return str(row.id)


async def _listed(client: AsyncClient) -> list[str]:
    r = await client.get("/api/v1/jarvis/conversations")
    assert r.status_code == 200
    return [c["title"] for c in r.json()["data"]]


@pytest.mark.asyncio
@skip_on_db_error
async def test_a_hidden_chat_leaves_the_list_and_comes_back(client):
    keep = await _chat("keep this one")
    test = await _chat("hi test")
    assert set(await _listed(client)) == {"keep this one", "hi test"}

    r = await client.patch(f"/api/v1/jarvis/conversations/{test}", json={"archived": True})
    assert r.status_code == 200 and r.json()["data"]["archived"] is True
    assert await _listed(client) == ["keep this one"]

    async with async_session() as session:  # still stored
        assert (await session.get(AgentSession, uuid.UUID(test))) is not None

    r = await client.patch(f"/api/v1/jarvis/conversations/{test}", json={"archived": False})
    assert r.status_code == 200
    assert set(await _listed(client)) == {"keep this one", "hi test"}
    assert keep


@pytest.mark.asyncio
@skip_on_db_error
async def test_an_empty_update_is_refused(client):
    chat = await _chat("anything")
    r = await client.patch(f"/api/v1/jarvis/conversations/{chat}", json={})
    assert r.status_code == 422
