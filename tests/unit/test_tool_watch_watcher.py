"""The tool watch without a database or the network (AC-10.18 to AC-10.20):
what counts as a change, how GitHub is asked, and that a failure is not a change."""

from __future__ import annotations

import json
import stat
from datetime import date

import httpx
import pytest

from life_graph.services.tool_library import parse
from life_graph.watchers import tool_watch_watcher as tw

TOOL = parse({"tools": [{"id": "orca", "name": "Orca", "repo": "stablyai/orca"}]}).tools[0]


def facts(**kw):
    base = {
        "stars": 10_000,
        "licence": "MIT",
        "release": "v1.0",
        "releaseDate": "2026-12-01",
        "archived": False,
        "checked": "2026-12-01",
    }
    return {**base, **kw}


def kinds(changes):
    return [c.kind for c in changes]


def test_nothing_to_compare_with_is_not_news():
    assert tw.compare(TOOL, None, facts()) == []
    assert tw.compare(TOOL, facts(), facts(checked="2026-12-08", stars=10_200)) == []


def test_release_licence_and_archived_are_news_in_plain_words():
    new = facts(release="v1.1", releaseDate="2026-12-07", licence="Apache-2.0", archived=True)
    changes = tw.compare(TOOL, facts(), new)
    assert kinds(changes) == ["archived", "licence", "release"]
    assert changes[0].text == "Orca has closed down: its GitHub repository is now archived."
    assert changes[1].text == "Orca changed its licence from MIT to Apache-2.0."
    assert changes[2].text == "Orca has a new release: v1.1 (2026-12-07)."
    assert changes[0].severity == "important" and changes[2].severity == "info"
    back = tw.compare(TOOL, facts(archived=True), facts())
    assert kinds(back) == ["active"]
    # No release any more (or none known) is not a new release.
    assert tw.compare(TOOL, facts(), facts(release=None)) == []


def test_stars_trend_only_when_it_matters():
    week = {"checked": "2026-12-08"}
    up = tw.compare(TOOL, facts(), facts(stars=11_500, **week))
    assert kinds(up) == ["stars_up"]
    assert up[0].text == "Orca is growing fast: 10,000 → 11,500 stars (+15%) in 7 days."
    assert tw.compare(TOOL, facts(), facts(stars=10_900, **week)) == []  # +9%: normal
    big = facts(stars=1_000_000)
    assert kinds(tw.compare(TOOL, big, facts(stars=1_005_000, **week))) == ["stars_up"]
    small = facts(stars=100)
    assert tw.compare(TOOL, small, facts(stars=400, **week)) == []  # under 500 new stars
    down = tw.compare(TOOL, facts(), facts(stars=9_400, **week))
    assert kinds(down) == ["stars_down"] and "(-6%)" in down[0].text


def _fake_gh(tmp_path, replies: dict[str, object]) -> str:
    """A stand-in for the gh command: prints the reply for a path, or a 404."""
    table = tmp_path / "replies.json"
    table.write_text(json.dumps(replies))
    script = tmp_path / "gh"
    script.write_text(
        "#!/usr/bin/env python3\n"
        "import json, sys\n"
        f"r = json.load(open({str(table)!r}))\n"
        "path = sys.argv[2]\n"
        "if path == 'rate_limit': print('{}'); sys.exit(0)\n"
        "if path in r: print(json.dumps(r[path])); sys.exit(0)\n"
        "print('gh: Not Found (HTTP 404)', file=sys.stderr); sys.exit(1)\n"
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return str(script)


@pytest.mark.asyncio
async def test_read_facts_through_gh(tmp_path):
    gh = _fake_gh(
        tmp_path,
        {
            "repos/stablyai/orca": {
                "stargazers_count": 165_000,
                "license": {"spdx_id": "MIT"},
                "pushed_at": "2026-12-08T10:00:00Z",
                "archived": False,
            },
            "repos/stablyai/orca/releases/latest": {
                "tag_name": "v1.4.300",
                "published_at": "2026-12-08T09:00:00Z",
            },
            "repos/someone/no-release": {"stargazers_count": 5, "license": None, "archived": True},
        },
    )
    github = tw.GitHub(gh)
    today = date(2026, 12, 9)
    assert await tw.read_facts(github, "stablyai/orca", today) == {
        "stars": 165_000,
        "licence": "MIT",
        "release": "v1.4.300",
        "releaseDate": "2026-12-08",
        "lastChange": "2026-12-08",
        "archived": False,
        "checked": "2026-12-09",
    }
    assert github.mode == "gh"
    none = await tw.read_facts(github, "someone/no-release", today)
    assert (none["release"], none["licence"], none["archived"]) == (None, "none shown", True)
    assert await tw.read_facts(github, "gone/away", today) is None  # 404: keep old facts


@pytest.mark.asyncio
async def test_without_gh_the_public_api_is_asked_and_a_rate_limit_stops(monkeypatch):
    monkeypatch.setattr(tw, "_PUBLIC_PAUSE", 0)
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        assert "authorization" not in request.headers  # no login without gh
        if request.url.path.endswith("/limited"):
            return httpx.Response(403, headers={"x-ratelimit-remaining": "0"})
        if request.url.path.endswith("/missing"):
            return httpx.Response(404)
        return httpx.Response(200, json={"ok": True})

    github = tw.GitHub("/nonexistent/gh-binary")
    github._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    assert await github.get("repos/a/b") == {"ok": True}
    assert github.mode == "public"
    assert await github.get("repos/a/missing") is None
    with pytest.raises(tw.RateLimitedError):
        await github.get("repos/a/limited")
    await github.close()
    assert seen == ["/repos/a/b", "/repos/a/missing", "/repos/a/limited"]
