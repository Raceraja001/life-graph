"""The relevance judge keeps only memories that help answer — or none (services/memory/retrieval.py)."""

from __future__ import annotations

import json
import uuid
from types import SimpleNamespace

import pytest

from life_graph.services.memory.retrieval import judge, retrieve


@pytest.fixture(autouse=True)
def _no_entity_index(monkeypatch):
    """No database here: the question names no known entity."""
    from life_graph.core.tenant import tenant_scope
    from life_graph.services import entities

    async def none(tenant_id, text_):
        return []

    monkeypatch.setattr(entities, "known_in_text", none)
    # Scoped, not set: a tenant left behind leaks into every later test.
    with tenant_scope("t1"):
        yield


class _Client:
    def __init__(self, reply):
        self.reply, self.calls = reply, []

    # Only the local-only method exists: a cloud call would fail the test.
    async def chat_local_only(self, messages, **kw):
        self.calls.append((messages, kw))
        return self.reply


def _wire(monkeypatch, reply, hits=(), embedding=(0.1,)):
    import life_graph.api.dependencies as deps

    client = _Client(reply)

    class _Manager:
        async def generate_embedding(self, text):
            return list(embedding) if embedding else None

    class _Store:
        async def hybrid_search(self, **kw):
            assert kw["statuses"] == ("active",)
            return list(hits)

    monkeypatch.setattr(deps, "get_lm_client", lambda: client)
    monkeypatch.setattr(deps, "get_memory_manager", lambda: _Manager())
    monkeypatch.setattr(deps, "get_store", lambda: _Store())
    return client


def _mem(text):
    return SimpleNamespace(id=uuid.uuid4(), content=text, created_at=None)


@pytest.mark.parametrize(
    ("reply", "expected"),
    [
        ('{"relevant": [2, 1]}', [1, 0]),
        ('{"relevant": []}', []),
        ('{"relevant": [9, 2, 2, "x"]}', [1]),  # out of range, repeats, junk dropped
        ("not json", None),
        ("{}", None),
    ],
)
async def test_judge_reads_the_models_answer(monkeypatch, reply, expected):
    _wire(monkeypatch, reply)
    assert await judge("q?", ["a", "b"]) == expected


async def test_retrieve_keeps_what_the_judge_picked_in_its_order(monkeypatch):
    a, b, c = _mem("insurance renews in March"), _mem("frontend port"), _mem("short answers")
    client = _wire(
        monkeypatch, json.dumps({"relevant": [3, 1]}), hits=[(a, 0.9), (b, 0.8), (c, 0.7)]
    )
    assert await retrieve("When does my insurance renew?") == [c, a]
    user = client.calls[0][0][1]["content"]
    assert "Question: When does my insurance renew?" in user and "2. frontend port" in user


async def test_retrieve_can_find_nothing(monkeypatch):
    _wire(monkeypatch, '{"relevant": []}', hits=[(_mem("frontend port"), 0.5)])
    assert await retrieve("What is my blood group?") == []


async def test_a_judge_outage_falls_back_to_the_search_order(monkeypatch):
    a, b = _mem("x"), _mem("y")
    _wire(monkeypatch, "", hits=[(a, 0.9), (b, 0.8)])
    assert await retrieve("q", limit=1) == [a]


async def test_no_embedding_is_not_nothing_found(monkeypatch):
    _wire(monkeypatch, "{}", embedding=None)
    assert await retrieve("q") is None


async def test_a_named_entity_adds_its_memories_to_the_judges_candidates(monkeypatch):
    from life_graph.services import entities

    searched = _mem("frontend port is 3006")
    linked = _mem("Murugan runs the grocery shop")
    eid = uuid.uuid4()

    async def known(tenant_id, text_):
        return [(eid, "Murugan")] if "murugan" in text_.lower() else []

    async def memories_for(tenant_id, ids, limit=20):
        assert ids == [eid]
        return [linked, searched]  # one already found by search: not listed twice

    monkeypatch.setattr(entities, "known_in_text", known)
    monkeypatch.setattr(entities, "memories_for", memories_for)
    client = _wire(monkeypatch, '{"relevant": [2]}', hits=[(searched, 0.9)])
    assert await retrieve("What does Murugan do?") == [linked]
    listing = client.calls[0][0][1]["content"]
    assert "1. frontend port is 3006" in listing and "2. Murugan runs the grocery shop" in listing


@pytest.mark.parametrize(
    ("question", "about"),
    [
        ("tell me everything you know about Dify", True),
        ("what do you know about Murugan?", True),
        ("remind me about the school app", True),
        ("what is Scout?", True),
        ("who is Priya", True),
        ("which port does the frontend run on?", False),
        ("when does my car insurance renew?", False),
    ],
)
def test_about_questions(question, about):
    from life_graph.services.memory.retrieval import ABOUT

    assert bool(ABOUT.search(question)) is about


async def test_an_about_question_gets_the_entitys_memories_unjudged(monkeypatch):
    from life_graph.services import entities

    decision = _mem("Life Graph does NOT use n8n or Dify.")
    eid = uuid.uuid4()

    async def known(tenant_id, text_):
        return [(eid, "Dify")]

    async def memories_for(tenant_id, ids, limit=20):
        return [decision]

    monkeypatch.setattr(entities, "known_in_text", known)
    monkeypatch.setattr(entities, "memories_for", memories_for)
    client = _wire(monkeypatch, '{"relevant": []}', hits=[])
    assert await retrieve("tell me everything you know about Dify") == [decision]
    assert client.calls == []  # the judge was not asked


# --- Stage 1: the optional local cross-encoder reranker (memory_reranker_url) ---


def _rerank(monkeypatch, ranked):
    import life_graph.services.memory.retrieval as r

    async def fake(question, contents, url):
        return ranked

    monkeypatch.setattr(r, "_rerank_candidates", fake)


async def test_without_a_reranker_the_judge_decides_alone(monkeypatch):
    client = _wire(monkeypatch, '{"relevant": [2]}')
    assert await judge("q?", ["a", "b"]) == [1]
    assert len(client.calls) == 1


def _listing(client) -> str:
    return client.calls[0][0][-1]["content"]


async def test_the_reranker_only_orders_and_the_judge_sees_every_candidate(monkeypatch):
    client = _wire(monkeypatch, '{"relevant": [1, 3]}')
    _rerank(monkeypatch, [(2, 0.9), (0, 0.2), (1, 0.01)])
    # The judge saw c, a, b (reranked order) and picked 1 and 3: c and b.
    assert await judge("q?", ["a", "b", "c"]) == [2, 1]
    listing = _listing(client)
    assert "1. c" in listing and "2. a" in listing and "3. b" in listing


async def test_strong_scores_no_longer_skip_the_judge(monkeypatch):
    """Before D42 a score >= accept returned those items unjudged and dropped the rest."""
    client = _wire(monkeypatch, '{"relevant": [2]}')
    _rerank(monkeypatch, [(0, 0.99), (1, 0.0001)])
    assert await judge("q?", ["strong", "the real answer"]) == [1]
    assert len(client.calls) == 1


async def test_scores_all_near_zero_still_reach_the_judge(monkeypatch):
    """Before D42 a best score under reject returned [] with no judge: the
    reranker scores first-person questions against the owner's facts near zero."""
    client = _wire(monkeypatch, '{"relevant": [1]}')
    _rerank(monkeypatch, [(0, 0.0001), (1, 0.00001)])
    assert await judge("How do I take my coffee?", ["I take my coffee black", "x"]) == [0]
    assert len(client.calls) == 1


async def test_no_candidate_is_cut_by_a_top_k(monkeypatch):
    from life_graph.config import settings

    monkeypatch.setattr(settings, "memory_reranker_top_k", 2, raising=False)
    client = _wire(monkeypatch, '{"relevant": [4]}')
    _rerank(monkeypatch, [(3, 0.01), (1, 0.005), (0, 0.001)])
    # Order d, b, a, then c (left out by the reranker, kept last); the judge picks 4 = c.
    assert await judge("q?", ["a", "b", "c", "d"]) == [2]
    listing = _listing(client)
    assert "1. d" in listing and "2. b" in listing and "3. a" in listing and "4. c" in listing


def test_reranked_order_keeps_every_index_once():
    from life_graph.services.memory.retrieval import reranked_order

    assert reranked_order([(2, 0.5), (0, 0.5), (9, 1.0), (2, 0.1)], 4) == [0, 2, 1, 3]
    assert reranked_order([], 3) == [0, 1, 2]


async def test_an_unset_or_unreachable_reranker_url_returns_none(monkeypatch):
    from life_graph.services.memory.retrieval import _rerank_candidates

    assert await _rerank_candidates("q", ["a"], "") is None
    assert await _rerank_candidates("q", ["a"], "http://127.0.0.1:9/rerank") is None
