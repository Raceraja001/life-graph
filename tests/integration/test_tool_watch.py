"""The tool watch against the database (AC-10.18 to AC-10.21): the first run
compares with the library's facts, the next with its own, failures keep the
old facts, the brief and the API show the changes. GitHub is replaced by
``read_facts``; the library by a small one."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from tests.integration.conftest import skip_on_db_error

TENANT = f"toolwatch_{uuid.uuid4().hex[:8]}"


def _library():
    from life_graph.services.tool_library import parse

    old = {
        "stars": 1000,
        "licence": "MIT",
        "release": "v1",
        "releaseDate": "2026-12-01",
        "archived": False,
        "checked": "2026-12-02",
    }
    return parse(
        {
            "tools": [
                {"id": "alpha", "name": "Alpha", "repo": "a/alpha", "facts": old},
                {"id": "beta", "name": "Beta", "repo": "b/beta", "facts": old},
                {"id": "gamma", "name": "Gamma", "repo": "g/gamma", "facts": old},
                {"id": "fresh", "name": "Fresh", "repo": "f/fresh", "facts": None},
                {"id": "closed", "name": "Closed app", "repo": None},
            ]
        }
    )


@pytest_asyncio.fixture
async def client():
    from life_graph.main import app

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test", headers={"X-Tenant-ID": TENANT}
    ) as c:
        yield c


@pytest.mark.asyncio
@skip_on_db_error
async def test_tool_watch_reports_changes_once_and_the_brief_shows_them(monkeypatch, client):
    from life_graph.services import tool_library
    from life_graph.storage.database import async_session
    from life_graph.watchers import tool_watch_watcher as tw

    monkeypatch.setattr(tool_library, "load", _library)
    answers = {
        "a/alpha": {
            "stars": 1000,
            "licence": "MIT",
            "release": "v2",
            "releaseDate": "2026-12-08",
            "archived": False,
            "checked": "2026-12-09",
        },
        "b/beta": {
            "stars": 1000,
            "licence": "AGPL-3.0",
            "release": "v1",
            "releaseDate": "2026-12-01",
            "archived": True,
            "checked": "2026-12-09",
        },
        "f/fresh": {
            "stars": 50,
            "licence": "MIT",
            "release": None,
            "releaseDate": None,
            "archived": False,
            "checked": "2026-12-09",
        },
    }
    asked = []

    async def read_facts(github, repo, today):
        asked.append(repo)
        if repo == "g/gamma":
            raise RuntimeError("no answer")  # a failure is not a change
        return answers[repo]

    monkeypatch.setattr(tw, "read_facts", read_facts)

    first = await tw.run_for_tenant(async_session, TENANT)
    assert first["status"] == "success", first
    assert sorted(asked) == ["a/alpha", "b/beta", "f/fresh", "g/gamma"]  # repositories only

    async with async_session() as s:
        lines = await tw.brief_lines(s, TENANT)
    assert lines == [
        "Tools we watch (GitHub, last 7 days):",
        "  - Beta has closed down: its GitHub repository is now archived.",
        "  - Beta changed its licence from MIT to AGPL-3.0.",
        "  - Alpha has a new release: v2 (2026-12-08).",
    ]

    data = (await client.get("/api/v1/tech-watch/tools")).json()["data"]
    assert data["repos_with_facts"] == 3  # gamma kept nothing new
    assert [c["kind"] for c in data["changes"]] == ["archived", "licence", "release"]
    assert data["changes"][2]["url"] == "https://github.com/a/alpha"
    assert "3 of 4 repositories checked, 3 changes, 1 without an answer" in data["last_run"]

    # The next run compares with what it kept: nothing changed, nothing new.
    second = await tw.run_for_tenant(async_session, TENANT)
    assert second["status"] == "success"
    data = (await client.get("/api/v1/tech-watch/tools")).json()["data"]
    assert len(data["changes"]) == 3  # still only the first run's

    # A week later the brief no longer shows them.
    async with async_session() as s:
        later = await tw.brief_lines(s, TENANT, now=datetime.now(UTC) + timedelta(days=8))
    assert later == []

    from life_graph.core.events import event_bus
    from life_graph.services.brief import BriefComposer

    composed = await BriefComposer(async_session, event_bus)._tech_watch_lines(TENANT)
    assert composed[0] == "Tools we watch (GitHub, last 7 days):"
