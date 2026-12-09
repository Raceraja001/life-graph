"""Who reads the tech watch's pages (AC-10.22, AC-10.23): the local model by
default, one call at a time, and a failed reading is reported, never a reply."""

from __future__ import annotations

import asyncio

import pytest

from life_graph.config import settings
from life_graph.services import web_research, workers


class FakeLocal:
    """Stands in for the local runtime's client (runtime.get_lm_client)."""

    def __init__(self, reply="[]", delay=0.0, error=None):
        self.reply, self.delay, self.error = reply, delay, error
        self.calls: list[dict] = []
        self.active = self.most = 0

    async def chat_local_only(self, messages, model=None, temperature=0.1, max_tokens=1024, **_):
        self.calls.append({"messages": messages, "model": model})
        self.active += 1
        self.most = max(self.most, self.active)
        try:
            await asyncio.sleep(self.delay)
            if self.error:
                raise self.error
            return self.reply
        finally:
            self.active -= 1


@pytest.fixture
def local(monkeypatch):
    from life_graph import runtime

    fake = FakeLocal()
    monkeypatch.setattr(runtime, "get_lm_client", lambda: fake)
    monkeypatch.setattr(settings, "tech_watch_reader", "local")
    monkeypatch.setattr(settings, "tech_watch_local_model", "")
    monkeypatch.setattr(settings, "lm_synthesis_model", "qwen4")

    async def no_cloud(*a, **k):
        raise AssertionError("the local reader must not use the cloud envelope")

    monkeypatch.setattr(workers, "run_worker", no_cloud)
    return fake


@pytest.mark.asyncio
async def test_local_is_the_default_and_uses_the_local_model(local):
    assert type(settings).model_fields["tech_watch_reader"].default == "local"
    local.reply = '[{"title": "x"}]'
    text, error = await web_research.ask_reader(brief="B", inputs="I", tenant_id="t")
    assert (text, error) == ('[{"title": "x"}]', None)
    call = local.calls[0]
    assert call["model"] == "qwen4"  # lm_synthesis_model unless the tech watch names one
    assert call["messages"] == [
        {"role": "system", "content": "B"},
        {"role": "user", "content": "I"},
    ]


@pytest.mark.asyncio
async def test_a_tech_watch_model_setting_wins(local, monkeypatch):
    monkeypatch.setattr(settings, "tech_watch_local_model", "qwen4-high")
    await web_research.ask_reader(brief="B", inputs="I", tenant_id="t")
    assert local.calls[0]["model"] == "qwen4-high"


@pytest.mark.asyncio
async def test_a_failed_reading_is_an_error_not_a_reply(local, monkeypatch):
    local.reply = ""  # chat_local_only's answer when the call failed
    assert (await web_research.ask_reader(brief="B", inputs="I", tenant_id="t"))[1]
    local.reply, local.error = "[]", ConnectionError("down")
    text, error = await web_research.ask_reader(brief="B", inputs="I", tenant_id="t")
    assert text == "" and "ConnectionError" in error
    local.error, local.delay = None, 1.0
    monkeypatch.setattr(settings, "tech_watch_local_timeout_seconds", 0.05)
    text, error = await web_research.ask_reader(brief="B", inputs="I", tenant_id="t")
    assert text == "" and "timed out" in error


@pytest.mark.asyncio
async def test_local_reads_run_one_at_a_time(local):
    local.delay = 0.05
    await asyncio.gather(
        *(web_research.ask_reader(brief="B", inputs=str(i), tenant_id="t") for i in range(4))
    )
    assert len(local.calls) == 4 and local.most == 1


@pytest.mark.asyncio
async def test_cloud_still_uses_the_research_envelope(monkeypatch):
    monkeypatch.setattr(settings, "tech_watch_reader", "cloud")
    seen = {}

    async def run_worker(envelope, *, brief, inputs, tools, tenant_id, reasoning=True):
        seen.update(envelope=envelope, tools=tools)
        return workers.WorkerResult(envelope=envelope, model="m", text="", error="boom")

    monkeypatch.setattr(workers, "run_worker", run_worker)
    text, error = await web_research.ask_reader(brief="B", inputs="I", tenant_id="t")
    assert seen == {"envelope": "research", "tools": ()} and error == "boom"


@pytest.mark.asyncio
async def test_pages_whose_reading_failed_are_not_marked_seen(local, monkeypatch):
    """AC-10.22, without a database: no findings, so nothing is stored."""
    from life_graph.services import web_pages

    ok_a, ok_b, bad_a, bad_b = (f"https://example.com/{n}" for n in ("a", "b", "c", "d"))
    marked: list = []

    async def seen(key):
        return "redis", set()

    async def candidates(queries, *, limit, skip=frozenset(), **_kw):
        return [
            web_pages.Hit(url=u, title=u)
            for u in (ok_a, ok_b, bad_a, bad_b, "https://gone.example")
        ]

    async def read(urls, chars=0):
        return {u: "text" for u in urls if "gone" not in u}  # one page could not be fetched

    async def mark_seen(redis, key, urls, ttl=0):
        marked.extend(urls)

    replies = iter(["[]", ""])  # the second pair's reading fails

    async def chat_local_only(messages, **_):
        return next(replies)

    class FakeSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def commit(self):
            return None

    monkeypatch.setattr(web_pages, "seen", seen)
    monkeypatch.setattr(web_pages, "candidates", candidates)
    monkeypatch.setattr(web_pages, "read", read)
    monkeypatch.setattr(web_pages, "mark_seen", mark_seen)
    monkeypatch.setattr(local, "chat_local_only", chat_local_only)

    out = await web_research.scan_topic(lambda: FakeSession(), "t", "Topic", ["q"])
    assert marked == [ok_a, ok_b]  # the failed pair and the unfetched page are tried again
    assert out == {"searched": 5, "read": 2, "unread": 3, "found": 0, "stored": 0}
