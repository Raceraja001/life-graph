"""Answering questions from the phone (race-app feature scan 2026-11-30, item 3).

One shape for task questions (the triage gate's ``{text, options?, asked_by}``
included), permission requests and reject reasons; answering records the answer
and resumes the task through park / steering / continue.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from life_graph.api import questions as api
from life_graph.services.dev import questions as q

TASK = uuid.uuid4()


def _task(status="parked", question=None, **props):
    return SimpleNamespace(
        id=TASK,
        tenant_id="t1",
        title="Fix login redirect",
        status=status,
        updated_at=datetime(2026, 11, 30, tzinfo=UTC),
        properties={
            "kind": "dev_task",
            "question": question
            if question is not None
            else {
                "text": "Is this still broken on master?",
                "options": ["Yes, still broken", "No, already fixed"],
                "asked_by": "triage",
            },
            **props,
        },
    )


# ── shapes ───────────────────────────────────────────────────


def test_triage_question_becomes_a_card():
    item = q.task_item(_task())
    assert item["id"] == f"task:{TASK}"
    assert item["kind"] == "question"
    assert item["asked_by"] == "triage"
    assert item["options"] == [
        {"id": "o1", "label": "Yes, still broken"},
        {"id": "o2", "label": "No, already fixed"},
    ]
    assert item["allows_text"] is True
    assert item["text_required"] is False
    assert item["deny"] is None
    assert {"label": "Task status", "value": "parked"} in item["evidence"]


def test_question_without_options_needs_text_and_string_questions_work():
    item = q.task_item(_task(question="Which branch should this target?"))
    assert item["text"] == "Which branch should this target?"
    assert item["options"] == []
    assert item["text_required"] is True
    assert item["asked_by"] == "agent"


def test_answered_or_cancelled_questions_are_not_listed():
    answered = _task(question={"text": "x?", "answer": {"text": "y"}})
    assert q.task_item(answered) is None
    assert q.task_item(_task(status="cancelled")) is None
    assert q.task_item(_task(question={"text": ""})) is None


def test_evidence_and_options_normalize():
    assert q.normalize_evidence({"Repro": "fails on base"}) == [
        {"label": "Repro", "value": "fails on base"}
    ]
    assert q.normalize_evidence(["a"]) == [{"label": "Evidence", "value": "a"}]
    assert q.normalize_options([{"id": "close", "label": "Close it"}, {"label": ""}]) == [
        {"id": "close", "label": "Close it"}
    ]


def test_reason_card_for_a_push_reject():
    appr = SimpleNamespace(
        id=uuid.uuid4(),
        kind="driver_pr",
        title="Open PR: fix x",
        status="pending",
        payload={"task_id": str(TASK), "reject_requested": {"at": "t", "decision_hash": "h" * 64}},
    )
    item = q.reason_item(appr)
    assert item["kind"] == "reason"
    assert [o["id"] for o in item["options"]] == ["reject", "keep"]
    assert item["text_required"] is False  # "keep" needs no text; reject's reason is enforced
    assert item["decision_hash"] == "h" * 64
    assert item["task_id"] == str(TASK)
    appr.status = "approved"
    assert q.reason_item(appr) is None


def test_permission_card_offers_only_allow_once_and_deny_with_reason():
    entry = SimpleNamespace(
        id="e1",
        agent_id="driver",
        action_name="run_shell",
        action_command="npm test",
        risk_level="moderate",
        estimated_impact=None,
        trigger_detail="tests needed",
        created_at=datetime(2026, 11, 30, tzinfo=UTC),
    )
    item = q.permission_item(entry)
    assert item["kind"] == "permission"
    assert item["options"] == [{"id": "allow_once", "label": "Allow once"}]
    assert item["deny"] == {"label": "Deny", "reason_required": True}
    assert {"label": "Command", "value": "npm test"} in item["evidence"]
    labels = " ".join(o["label"].lower() for o in item["options"])
    assert "session" not in labels and "always" not in labels


def test_compose_answer():
    text = q.compose_answer("Still broken?", "Yes, still broken", "on Safari only")
    assert "Question: Still broken?" in text
    assert "Answer: Yes, still broken" in text
    assert "Note: on Safari only" in text


# ── answering ────────────────────────────────────────────────


class _Result:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
        return self._value


class FakeSession:
    def __init__(self, task):
        self.task = task
        self.commits = 0

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def execute(self, _stmt):
        return _Result(self.task)

    async def commit(self):
        self.commits += 1


@pytest.fixture
def wired(monkeypatch):
    calls: dict[str, list] = {"resume": [], "continue": [], "events": []}

    async def resume(_sf, tenant_id, task_id):
        calls["resume"].append(task_id)
        return {"resumed": True}

    async def cont(_sf, tenant_id, task_id, feedback, reason=None):
        calls["continue"].append((task_id, feedback, reason))
        return {}

    monkeypatch.setattr(q.dev_tasks, "resume_parked", resume)
    monkeypatch.setattr(q, "continue_task", cont)
    monkeypatch.setattr(q.task_events, "emit", lambda *a, **k: calls["events"].append(a))
    return calls


async def _answer(task, **kw):
    kw.setdefault("option", None)
    kw.setdefault("text", None)
    return await q.answer_task_question(
        lambda: FakeSession(task), "t1", str(task.id), by="owner", decided_by="owner", **kw
    )


@pytest.mark.asyncio
async def test_answer_resumes_a_parked_task_with_the_answer(wired):
    task = _task()
    out = await _answer(task, option="o2", text="fixed by #501")
    assert out == {"outcome": "resumed", "task_id": str(TASK)}
    assert wired["resume"] == [str(TASK)]
    answer = task.properties["question"]["answer"]
    assert (answer["option"], answer["label"], answer["decided_by"]) == (
        "o2",
        "No, already fixed",
        "owner",
    )
    assert task.properties["question"]["asked_by"] == "triage"  # the producer's fields kept
    (msg,) = task.properties["steer_messages"]
    assert "Answer: No, already fixed" in msg["text"] and msg["delivered_at"] is None


@pytest.mark.asyncio
async def test_answer_to_a_running_task_is_a_steering_message(wired):
    task = _task(status="running")
    out = await _answer(task, text="use the v2 endpoint")
    assert out["outcome"] == "message_queued"
    assert wired["resume"] == [] and wired["continue"] == []
    assert "use the v2 endpoint" in task.properties["steer_messages"][0]["text"]


@pytest.mark.asyncio
async def test_answer_to_a_finished_task_continues_it(wired):
    task = _task(status="completed")
    out = await _answer(task, option="o1")
    assert out["outcome"] == "continued"
    ((task_id, feedback, reason),) = wired["continue"]
    assert task_id == str(TASK) and reason == "owner_answer"
    assert "Answer: Yes, still broken" in feedback
    assert task.properties["question"]["answer"]["via"] == "continue"
    assert "steer_messages" not in task.properties


@pytest.mark.asyncio
async def test_refused_continue_records_nothing(wired, monkeypatch):
    from life_graph.services.dev.continuation import ContinueError

    async def refuse(*_a, **_k):
        raise ContinueError("paused", "Autonomy is paused")

    monkeypatch.setattr(q, "continue_task", refuse)
    task = _task(status="failed")
    with pytest.raises(q.QuestionError) as exc:
        await _answer(task, option="o1")
    assert exc.value.code == "paused"
    assert "answer" not in task.properties["question"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("kw", "code", "status"),
    [
        ({"option": "o9"}, "bad_option", 422),
        ({}, "empty", 422),
        ({"text": "   "}, "empty", 422),
    ],
)
async def test_bad_answers_are_refused(wired, kw, code, status):
    task = _task()
    with pytest.raises(q.QuestionError) as exc:
        await _answer(task, **kw)
    assert (exc.value.code, exc.value.http_status) == (code, status)
    assert wired["resume"] == []


@pytest.mark.asyncio
async def test_a_question_is_answered_once(wired):
    task = _task()
    await _answer(task, option="o1")
    task.status = "parked"
    with pytest.raises(q.QuestionError) as exc:
        await _answer(task, option="o2")
    assert exc.value.code == "already_answered"
    assert len(wired["resume"]) == 1


@pytest.mark.asyncio
async def test_secrets_in_free_text_are_redacted(wired):
    task = _task(status="running")
    await _answer(task, text="token ghp_" + "a" * 36)
    assert "ghp_" + "a" * 36 not in task.properties["steer_messages"][0]["text"]


# ── the API's guards ─────────────────────────────────────────


def _request():
    return Request(
        {"type": "http", "method": "POST", "path": "/", "headers": [], "query_string": b""}
    )


@pytest.fixture
def owner(monkeypatch):
    from life_graph.config import settings

    monkeypatch.setattr(settings, "api_key", None)
    monkeypatch.setattr(settings, "service_api_keys", "")
    monkeypatch.setattr(settings, "owner_api_keys", "")
    monkeypatch.setattr(api, "get_current_tenant_id", lambda: "t1")


@pytest.mark.asyncio
async def test_task_questions_offer_no_deny(owner):
    with pytest.raises(HTTPException) as exc:
        await api.answer_question(f"task:{TASK}", api.AnswerBody(deny=True), _request())
    assert exc.value.status_code == 422


@pytest.mark.asyncio
async def test_permission_deny_needs_a_reason(owner):
    with pytest.raises(HTTPException) as exc:
        await api.answer_question("permission:e1", api.AnswerBody(deny=True), _request())
    assert exc.value.status_code == 422
    assert exc.value.detail.startswith("reason_required")


@pytest.mark.asyncio
async def test_permission_allow_is_once_only(owner, monkeypatch):
    seen = []

    async def resolve(approval_id, body, request):
        seen.append((approval_id, body.decision, body.note))
        return {}

    monkeypatch.setattr(api, "resolve_approval", resolve)
    out = await api.answer_question(
        "permission:e1", api.AnswerBody(option="allow_once"), _request()
    )
    assert out["data"]["outcome"] == "allowed"
    assert seen == [("e1", "approve", None)]
    with pytest.raises(HTTPException) as exc:
        await api.answer_question(
            "permission:e1", api.AnswerBody(option="allow_session"), _request()
        )
    assert exc.value.status_code == 422


@pytest.mark.asyncio
async def test_reject_reason_goes_through_the_reject_path_with_the_hash(owner, monkeypatch):
    seen = []

    async def decide(approval_id, decision, request, body, tenant_id, session):
        seen.append((approval_id, decision, body.note, body.expected_hash))
        return {"data": {"payload": {"task_id": str(TASK)}}}

    class _S:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

    monkeypatch.setattr(api, "_decide", decide)
    monkeypatch.setattr(api, "async_session", lambda: _S())
    with pytest.raises(HTTPException):
        await api.answer_question("approval:a1", api.AnswerBody(option="reject"), _request())
    out = await api.answer_question(
        "approval:a1",
        api.AnswerBody(option="reject", text="wrong file", expected_hash="h" * 64),
        _request(),
    )
    assert out["data"]["outcome"] == "rejected"
    assert seen == [("a1", "reject", "wrong file", "h" * 64)]
