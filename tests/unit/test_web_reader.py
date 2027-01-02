"""services/web_reader.py: plain by default, Blood Browser in its box when
switched on, plain again when Blood fails, and the URL check always first."""

from __future__ import annotations

import json

import pytest

from life_graph.config import settings
from life_graph.services import safe_fetch, web_reader
from life_graph.services.safe_fetch import FetchBlockedError

PAGE = "# Title\n\n" + "Real page text from a JavaScript site. " * 5


@pytest.fixture
def calls(monkeypatch, tmp_path):
    seen: dict[str, list] = {"check": [], "blood": [], "plain": []}

    async def check(url):
        seen["check"].append(url)
        if "10.0.0.5" in url:
            raise FetchBlockedError("private")

    async def plain(url):
        seen["plain"].append(url)
        return url + "#final", "plain text", "text/html"

    monkeypatch.setattr(safe_fetch, "check_url", check)
    monkeypatch.setattr(web_reader, "_read_plain", plain)
    monkeypatch.setattr(settings, "fetch_allow_hosts", "searx.lan")
    monkeypatch.setattr(settings, "web_reader_log", str(tmp_path / "reads.jsonl"))
    seen["log"] = tmp_path / "reads.jsonl"
    return seen


def _blood(monkeypatch, calls, result):
    async def blood(url):
        calls["blood"].append(url)
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(web_reader, "_read_blood", blood)


def _log(calls):
    return [json.loads(line) for line in calls["log"].read_text().splitlines()]


async def test_plain_is_the_default(monkeypatch, calls):
    monkeypatch.setattr(settings, "web_reader", "plain")
    _blood(monkeypatch, calls, PAGE)
    page = await web_reader.read("https://example.com/a")
    assert page.reader == "plain" and not page.fell_back
    assert page.url == "https://example.com/a#final"
    assert calls["blood"] == []


async def test_blood_reads_the_page_when_switched_on(monkeypatch, calls):
    monkeypatch.setattr(settings, "web_reader", "blood")
    _blood(monkeypatch, calls, PAGE)
    page = await web_reader.read("https://example.com/a")
    assert page.reader == "blood" and page.text == PAGE
    assert calls["plain"] == []
    (entry,) = _log(calls)
    assert entry["reader"] == "blood" and entry["ok"] and entry["host"] == "example.com"
    assert "url" not in entry  # host only, no full URLs in the trial log


async def test_blood_failure_falls_back_to_plain(monkeypatch, calls):
    monkeypatch.setattr(settings, "web_reader", "blood")
    _blood(monkeypatch, calls, RuntimeError("blood timed out after 45s"))
    page = await web_reader.read("https://example.com/a")
    assert page.reader == "plain" and page.fell_back
    (entry,) = _log(calls)
    assert entry["fell_back"] and "timed out" in entry["blood_error"]


async def test_url_check_runs_before_any_reader(monkeypatch, calls):
    monkeypatch.setattr(settings, "web_reader", "blood")
    _blood(monkeypatch, calls, PAGE)
    with pytest.raises(FetchBlockedError):
        await web_reader.read("http://10.0.0.5/admin")
    assert calls["blood"] == [] and calls["plain"] == []


async def test_allowed_lan_hosts_stay_plain(monkeypatch, calls):
    monkeypatch.setattr(settings, "web_reader", "blood")
    _blood(monkeypatch, calls, PAGE)
    page = await web_reader.read("http://searx.lan/search?q=x")
    assert page.reader == "plain" and calls["blood"] == []


def test_blood_command_is_boxed(monkeypatch):
    monkeypatch.setattr(settings, "web_reader_network", "lg-webreader")
    cmd = web_reader.blood_command("https://example.com/--help")
    assert cmd[:3] == ["docker", "run", "--rm"]
    for flag in ("--read-only", "--cap-drop", "--security-opt", "--memory"):
        assert flag in cmd
    assert cmd[cmd.index("--network") + 1] == "lg-webreader"
    assert cmd[-2:] == ["--", "https://example.com/--help"]  # URL can't become a flag
    assert "-v" not in cmd and "--volume" not in cmd  # none of our folders


async def test_blood_empty_output_is_a_failure(monkeypatch):
    class Proc:
        returncode = 0

        async def communicate(self):
            return b"  \n", b""

    async def spawn(*args, **kw):
        return Proc()

    monkeypatch.setattr(web_reader.asyncio, "create_subprocess_exec", spawn)
    with pytest.raises(RuntimeError, match="no text"):
        await web_reader._read_blood("https://example.com")
