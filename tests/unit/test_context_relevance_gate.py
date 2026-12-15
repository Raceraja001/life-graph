"""The snapshot's relevance gate: "return nothing when nothing fits" (settings.context_relevance_gate).

No database and no reranker service: retrieval._rerank_candidates is a stand-in
that returns fixed scores, so these tests pin the gate's own rules.
"""

from __future__ import annotations

import asyncio
import json

import pytest

from life_graph.config import settings
from life_graph.services.memory import retrieval, snapshot
from life_graph.services.memory.snapshot import assemble_context
from tests.unit.test_context_snapshot import NOW, _decision, _mem, wired  # noqa: F401 — fixture


@pytest.fixture
def reranker(monkeypatch):
    """A stand-in reranker: ``state["scores"]`` per document, or ``state["fail"]``."""
    state = {"scores": None, "calls": [], "fail": None, "delay": 0.0}

    async def fake_rerank(question, contents, url):
        state["calls"].append((question, list(contents), url))
        if state["delay"]:
            await asyncio.sleep(state["delay"])
        if state["fail"] == "none":
            return None
        if state["fail"] == "raise":
            raise RuntimeError("boom")
        scores = state["scores"] or [0.0] * len(contents)
        ranked = sorted(enumerate(scores), key=lambda p: p[1], reverse=True)
        return [(i, s) for i, s in ranked]

    monkeypatch.setattr(retrieval, "_rerank_candidates", fake_rerank)
    monkeypatch.setattr(settings, "memory_reranker_url", "http://127.0.0.1:1/rerank")
    monkeypatch.setattr(settings, "context_relevance_gate", 0.0)
    monkeypatch.setattr(settings, "context_relevance_gate_timeout_s", 2.0)
    return state


async def test_off_by_default_calls_nothing_and_changes_nothing(wired, reranker):  # noqa: F811
    wired["found"] = [_mem("backups go to the NAS")]
    before = await assemble_context("backups", now=NOW)
    assert reranker["calls"] == []
    assert len(before.items) == 1
    assert snapshot.RELEVANCE_GATE not in dict(before.exclusions)
    assert "relevance_gate" not in dict(before.timings_ms)


async def test_below_the_gate_everything_goes_and_the_snapshot_says_why(wired, reranker):  # noqa: F811
    wired["found"] = [_mem("backups go to the NAS"), _mem("the NAS is in the hall")]
    wired["current_decisions"] = [_decision(status="decided")]
    reranker["scores"] = [0.004, 0.001, 0.0]
    snap = await assemble_context("what is a closure in javascript", now=NOW, relevance_gate=0.01)
    assert snap.items == ()
    assert snap.relations == () and snap.conflicts == ()
    assert snap.insufficient is True
    assert snap.content_chars == 0
    assert dict(snap.exclusions)[snapshot.RELEVANCE_GATE] == 3
    assert snap.explanation == snapshot.RELEVANCE_GATE_EMPTIED
    assert "relevance_gate" in dict(snap.timings_ms)
    # The compact (trace) form records it with no query, score or content.
    compact = json.dumps(snap.compact())
    assert '"relevance_gate": 3' in compact
    assert "closure" not in compact and "NAS" not in compact and "0.004" not in compact


async def test_one_item_at_or_above_the_gate_keeps_the_whole_snapshot(wired, reranker):  # noqa: F811
    wired["found"] = [_mem("backups go to the NAS"), _mem("the NAS is in the hall")]
    reranker["scores"] = [0.0, 0.01]
    snap = await assemble_context("where do backups go", now=NOW, relevance_gate=0.01)
    assert len(snap.items) == 2
    assert snapshot.RELEVANCE_GATE not in dict(snap.exclusions)
    # The reranker saw the snapshot's own query and item texts, once.
    (question, contents, url), = reranker["calls"]
    assert question == "where do backups go"
    assert sorted(contents) == sorted(i.content for i in snap.items)


async def test_the_setting_is_read_when_no_gate_is_passed(wired, reranker, monkeypatch):  # noqa: F811
    wired["found"] = [_mem("backups go to the NAS")]
    reranker["scores"] = [0.0001]
    monkeypatch.setattr(settings, "context_relevance_gate", 0.01)
    assert (await assemble_context("hello", now=NOW)).items == ()
    # An explicit 0 overrides the setting: off.
    assert len((await assemble_context("hello", now=NOW, relevance_gate=0.0)).items) == 1


@pytest.mark.parametrize("fail", ["none", "raise"])
async def test_a_failed_reranker_fails_open(wired, reranker, fail):  # noqa: F811
    wired["found"] = [_mem("backups go to the NAS")]
    reranker["fail"] = fail
    snap = await assemble_context("backups", now=NOW, relevance_gate=0.5)
    assert len(snap.items) == 1
    assert snapshot.RELEVANCE_GATE not in dict(snap.exclusions)
    assert snapshot.RELEVANCE_GATE_UNAVAILABLE in snap.explanation


async def test_a_slow_reranker_fails_open_within_its_time_box(wired, reranker, monkeypatch):  # noqa: F811
    wired["found"] = [_mem("backups go to the NAS")]
    reranker["delay"] = 0.5
    reranker["scores"] = [0.0]
    monkeypatch.setattr(settings, "context_relevance_gate_timeout_s", 0.05)
    snap = await assemble_context("backups", now=NOW, relevance_gate=0.5)
    assert len(snap.items) == 1
    assert snapshot.RELEVANCE_GATE_UNAVAILABLE in snap.explanation


async def test_no_reranker_url_fails_open_without_a_call(wired, reranker, monkeypatch):  # noqa: F811
    wired["found"] = [_mem("backups go to the NAS")]
    monkeypatch.setattr(settings, "memory_reranker_url", "")
    snap = await assemble_context("backups", now=NOW, relevance_gate=0.5)
    assert len(snap.items) == 1
    assert reranker["calls"] == []
    assert snapshot.RELEVANCE_GATE_UNAVAILABLE in snap.explanation


async def test_an_empty_snapshot_is_never_sent_to_the_reranker(wired, reranker):  # noqa: F811
    snap = await assemble_context("anything", now=NOW, relevance_gate=0.5)
    assert snap.items == ()
    assert reranker["calls"] == []
    assert snapshot.RELEVANCE_GATE_UNAVAILABLE not in snap.explanation


def test_the_gate_setting_is_a_probability():
    from pydantic import ValidationError

    from life_graph.config.memory import MemorySettings

    assert MemorySettings().context_relevance_gate == 0.0
    for bad in (-0.1, 1.5):
        with pytest.raises(ValidationError):
            MemorySettings(context_relevance_gate=bad)
    with pytest.raises(ValidationError):
        MemorySettings(context_relevance_gate_timeout_s=0)
