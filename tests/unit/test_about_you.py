"""About-you questions: the bank, seeding without repeats, answers kept with their question.

docs/specs/about-you-questions.md.
"""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

from life_graph.services import about_you
from life_graph.services.interview import InterviewService
from life_graph.services.lead import PERSONAL_TOOLS, TEMPORARY_BLOCKED_TOOLS

AREAS = {"about_you", "family", "health", "money", "places", "work", "hobby"}


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows


class FakeSession:
    """Just enough of AsyncSession for seed(): existing refs in, added rows out."""

    def __init__(self, refs):
        self.refs, self.added = refs, []

    async def execute(self, _stmt):
        return _Rows([(r,) for r in self.refs])

    def add(self, row):
        self.added.append(row)


def test_bank_keys_unique_and_areas_known() -> None:
    keys = [q.key for q in about_you.BANK]
    assert len(keys) == len(set(keys))
    assert {q.area for q in about_you.BANK} <= AREAS
    assert "who_is_diya" in about_you.BY_KEY  # owner 2026-12-10: Diya is not their daughter


@pytest.mark.asyncio
async def test_seed_adds_bank_once_with_no_expiry_and_bank_order() -> None:
    s = FakeSession([])
    assert await about_you.seed(s, "raja") == len(about_you.BANK)
    assert all(q.origin == "about_you" and q.expires_at is None for q in s.added)
    pri = [q.priority for q in s.added]
    assert pri == sorted(pri, reverse=True)
    assert max(pri) < 0.5  # below the brief's own questions

    again = FakeSession([q.origin_ref for q in s.added])
    assert await about_you.seed(again, "raja") == 0


@pytest.mark.asyncio
async def test_seed_skips_known_keys() -> None:
    s = FakeSession([])
    await about_you.seed(s, "raja", skip_keys={"wife_name"})
    assert "wife_name" not in {q.origin_ref["key"] for q in s.added}


def test_capture_text_keeps_the_question() -> None:
    text = about_you.capture_text("What is your wife's name?", "Priya")
    assert "What is your wife's name?" in text and "Priya" in text


@pytest.mark.asyncio
async def test_answer_captures_question_with_answer(monkeypatch) -> None:
    seen = {}

    class FakeCapture:
        def __init__(self, *_a, **_k):
            pass

        async def ingest(self, **kw):
            seen.update(kw)
            return SimpleNamespace(id=uuid.uuid4())

    monkeypatch.setattr("life_graph.services.interview.CaptureService", FakeCapture)
    q = SimpleNamespace(
        id=uuid.uuid4(),
        origin="about_you",
        origin_ref={"key": "wife_name"},
        question="What is your wife's name?",
        status="asked",
        answer=None,
        answer_capture_id=None,
    )
    svc = InterviewService(session=SimpleNamespace())

    async def _get(_t, _id):
        return q

    monkeypatch.setattr(svc, "_get", _get)
    await svc.answer("raja", q.id, "Priya")
    assert seen["content"] == about_you.capture_text(q.question, "Priya")
    assert q.status == "answered" and q.answer == "Priya"


def test_tools_are_personal_and_writes_blocked_in_temporary_chat() -> None:
    assert {"about_you_next", "about_you_answer", "about_you_skip"} <= PERSONAL_TOOLS
    assert {"about_you_answer", "about_you_skip"} <= TEMPORARY_BLOCKED_TOOLS
    assert "about_you_next" not in TEMPORARY_BLOCKED_TOOLS


def test_tools_registered_and_jarvis_holds_them() -> None:
    from life_graph.tools.load import register_all

    names = set(register_all())
    assert {"about_you_next", "about_you_answer", "about_you_skip"} <= names
    from pathlib import Path

    persona = Path("life_graph/kernel/builtin_personas/20-jarvis.md").read_text()
    for name in ("about_you_next", "about_you_answer", "about_you_skip"):
        assert f"- {name}\n" in persona


@pytest.mark.parametrize(
    "text",
    [
        "Get to know me: ask me one question about myself.",
        "ask me some questions",
        "Ask me a personal question",
        "what do you want to know about me?",
        "ask me something",
    ],
)
def test_asking_to_be_asked_runs_on_the_local_model(text) -> None:
    from life_graph.services.lead import is_personal

    assert is_personal(text), text


def test_plain_questions_stay_general() -> None:
    from life_graph.services.lead import is_personal

    assert is_personal("ask the model about Python decorators") is None
