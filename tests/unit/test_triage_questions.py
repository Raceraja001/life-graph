"""A task parked by the triage gate, end to end through the questions API.

drivers/triage_step.py parks it with ``properties.question`` (#511);
``GET /questions`` lists it with its options and the triage evidence;
``POST /questions/{id}/answer`` writes ``question.answer`` and resumes it
(services/dev/tasks.py ``resume_parked``), and the next run skips triage.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

import pytest
from starlette.requests import Request

from life_graph.api import questions as api
from life_graph.drivers import triage_step
from life_graph.drivers.triage_step import TriageMixin
from life_graph.services.dev import questions as svc
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev import triage as tri
from tests.unit.fakes import FakeSession

TASK = uuid.UUID("5b0d7a52-0000-4000-8000-0000000000aa")
REPRO = "tests/test_login_redirect.py"
REAL_TRIAGE = True  # tests/unit/conftest.py turns the gate off otherwise


class _Gate(TriageMixin):
    """The dispatch step over an in-memory row."""

    def __init__(self, task):
        self.task = task

    async def _task_properties(self, run):
        return dict(self.task.properties)

    async def _save_triage(self, run, record, question=None):
        props = dict(self.task.properties)
        props["triage"] = record
        if question is not None:
            props["question"] = question
        self.task.properties = props

    @staticmethod
    async def _end_transaction(session):
        return None


def _run(worktree):
    return SimpleNamespace(
        task_id=str(TASK), tenant_id="t1", instruction="Fix: login redirect loops",
        task_type="code_change", continuation_round=0, seed=None, handoff=None,
        worktree=worktree, workdir=worktree,
        packet=SimpleNamespace(instruction="Fix: login redirect loops", project_context={}),
        acceptance_tests=None, verify_chain=["tests_pass"], session=None, triage=None,
        triage_halted=False, result=None,
    )  # fmt: skip


@pytest.fixture
def wired(monkeypatch):
    calls: dict[str, Any] = {"triage": 0, "bus": []}

    async def fake_triage(**_kw):
        calls["triage"] += 1
        return tri.TriageResult(
            verdict=tri.UNREPRODUCIBLE,
            reason=f"{REPRO} passes on the base commit, so the bug did not reproduce",
            kind="bug",
            repro={"path": REPRO, "base": {"returncode": 0, "output": "1 passed"}},
            question=tri.question_for(tri.UNREPRODUCIBLE, {}),
        )

    async def bus(name, payload):
        calls["bus"].append(name)

    async def no_runner():
        return None

    from life_graph.config import settings
    from life_graph.services.dev import runner

    monkeypatch.setattr(triage_step.tri, "triage", fake_triage)
    monkeypatch.setattr(dev_tasks, "_emit_bus", bus)
    monkeypatch.setattr(dev_tasks, "serialize", lambda task, approvals: {"id": str(task.id)})
    monkeypatch.setattr(dev_tasks.task_events, "emit", lambda *a, **k: None)
    monkeypatch.setattr(svc.task_events, "emit", lambda *a, **k: None)
    monkeypatch.setattr(runner, "notify_runner", no_runner)
    monkeypatch.setattr(settings, "api_key", None)
    monkeypatch.setattr(settings, "service_api_keys", "")
    monkeypatch.setattr(settings, "owner_api_keys", "")
    monkeypatch.setattr(api, "get_current_tenant_id", lambda: "t1")
    return calls


async def _parked_by_triage(tmp_path, calls) -> SimpleNamespace:
    task = SimpleNamespace(
        id=TASK, tenant_id="t1", title="Login redirect loops", status="running",
        updated_at=datetime(2026, 11, 30, tzinfo=UTC), completed_at=None, status_history=[],
        properties={"kind": "dev_task", "origin": "intake"},
    )  # fmt: skip
    gate, run = _Gate(task), _run(tmp_path)
    assert await gate._triage_gate(run) is True
    # What tasks._run does with a park result.
    task.status = dev_tasks.final_status(run.result)
    task.properties = {**task.properties, "park": run.result.metadata["park"]}
    assert task.status == dev_tasks.PARKED and calls["triage"] == 1
    return task


def _request(headers: dict[str, str] | None = None) -> Request:
    raw = [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()]
    return Request({"type": "http", "method": "POST", "path": "/", "headers": raw,
                    "query_string": b""})  # fmt: skip


async def _listed(monkeypatch, task) -> list[dict]:
    session = FakeSession([task], [], [])  # tasks, reject reasons, queue entries
    monkeypatch.setattr(api, "async_session", lambda: session)
    return (await api.list_questions())["data"]["items"]


async def _answer(monkeypatch, task, body, headers=None) -> dict:
    monkeypatch.setattr(api, "async_session", lambda: FakeSession(task))
    return await api.answer_question(f"task:{TASK}", body, _request(headers))


@pytest.mark.asyncio
async def test_park_list_answer_resume_then_triage_is_skipped(tmp_path, wired, monkeypatch):
    task = await _parked_by_triage(tmp_path, wired)

    # Listed, with its options and the evidence triage found.
    (item,) = await _listed(monkeypatch, task)
    assert item["id"] == f"task:{TASK}" and item["asked_by"] == "triage"
    assert [o["label"] for o in item["options"]] == ["Run it anyway", "Drop it"]
    evidence = {e["label"]: e["value"] for e in item["evidence"]}
    assert evidence["Triage verdict"] == tri.UNREPRODUCIBLE
    assert evidence["Reproduction test"] == REPRO
    assert evidence["Base commit run"] == "exit 0"
    assert "passes on the base commit" in evidence["Triage reason"]
    assert evidence["Task status"] == dev_tasks.PARKED

    # Answered: question.answer is written and the task resumed.
    out = await _answer(monkeypatch, task, api.AnswerBody(option="run", text="on Safari only"))
    assert out["data"]["outcome"] == "resumed"
    answer = task.properties["question"]["answer"]
    assert (answer["label"], answer["text"], answer["decided_by"]) == (
        "Run it anyway",
        "on Safari only",
        "owner",
    )
    assert task.status == "queued" and "park" not in task.properties
    assert task.properties["question"]["resolved_by"] == "owner"
    assert "TASK_UNPARKED" in wired["bus"]

    # No longer listed.
    assert await _listed(monkeypatch, task) == []

    # The next run skips triage and carries the answer.
    run = _run(tmp_path)
    assert await _Gate(task)._triage_gate(run) is False
    assert wired["triage"] == 1
    assert task.properties["triage"]["verdict"] == tri.WAIVED
    assert task.properties["triage"]["previous"] == tri.UNREPRODUCIBLE
    assert "A: Run it anyway -- on Safari only" in run.packet.instruction
    assert "{" not in run.packet.instruction.split("A: ", 1)[1]  # not a dict dump


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("body", "headers"),
    [
        ({"option": "run", "decided_by": "delegate"}, None),
        ({"option": "run"}, {"X-Decided-By": "delegate"}),
    ],
)
async def test_a_delegate_answer_is_recorded_as_delegate(
    tmp_path, wired, monkeypatch, body, headers
):
    task = await _parked_by_triage(tmp_path, wired)
    out = await _answer(monkeypatch, task, api.AnswerBody(**body), headers)
    assert out["data"]["outcome"] == "resumed"
    assert task.properties["question"]["answer"]["decided_by"] == "delegate"
    assert task.properties["question"]["resolved_by"] == "delegate"


@pytest.mark.asyncio
async def test_resume_now_without_an_answer_drops_the_card(tmp_path, wired, monkeypatch):
    task = await _parked_by_triage(tmp_path, wired)
    out = await dev_tasks.resume_parked(lambda: FakeSession(task), "t1", str(TASK))
    assert out["resumed"] is True
    assert await _listed(monkeypatch, task) == []
    run = _run(tmp_path)
    assert await _Gate(task)._triage_gate(run) is False
    assert wired["triage"] == 1


def test_a_plain_string_answer_still_reads():
    block = tri.answer_block({"text": "Which page?", "answer": "The settings page"})
    assert "A: The settings page" in block
    assert tri.answer_block({"text": "Which?", "answer": {"option": None}}) == ""


# ── "Drop it": the task is dismissed, not resumed ────────────


@pytest.fixture
def dismiss_side_effects(monkeypatch):
    """dismiss_task's writes beyond the row: the outcome log and review notices."""
    seen: dict[str, Any] = {}

    async def record_decision(session, tenant_id, task_id, decision, *, decided_by, note):
        seen["decision"] = (decision, decided_by, note)

    async def close_for_task(*_a, **_k):
        seen["notices_closed"] = True

    monkeypatch.setattr(dev_tasks.outcome_log, "record_decision", record_decision)
    monkeypatch.setattr(dev_tasks.review_notices, "close_for_task", close_for_task)
    return seen


async def _answer_drop(monkeypatch, task, body, headers=None) -> dict:
    # Each session: the task row, then (dismiss_task) its approvals: none.
    monkeypatch.setattr(api, "async_session", lambda: FakeSession(task, []))
    return await api.answer_question(f"task:{TASK}", body, _request(headers))


def test_the_default_triage_options_carry_run_and_drop_ids():
    for verdict in (tri.STALE, tri.ALREADY_FIXED, tri.UNREPRODUCIBLE, tri.UNCLEAR):
        options = svc.normalize_options(tri.question_for(verdict, {})["options"])
        by_id = {o["id"]: o["label"] for o in options}
        assert set(by_id) == {tri.RUN_OPTION, tri.DROP_OPTION}, verdict
        assert by_id[tri.DROP_OPTION] in tri.DROP_LABELS
    # Options the model wrote stay plain strings (positional ids).
    assert tri.question_for(tri.UNCLEAR, {"options": ["Yes", "No"]})["options"] == ["Yes", "No"]


@pytest.mark.asyncio
async def test_drop_dismisses_the_task_with_the_owners_note(
    tmp_path, wired, monkeypatch, dismiss_side_effects
):
    task = await _parked_by_triage(tmp_path, wired)
    out = await _answer_drop(
        monkeypatch, task, api.AnswerBody(option="drop", text="not needed any more")
    )
    assert out["data"]["outcome"] == "dismissed"
    assert task.status == "cancelled" and "park" not in task.properties
    dismissed = task.properties["dismissed"]
    assert dismissed["note"] == "dropped from triage question: not needed any more"
    assert dismissed["decided_by"] == "owner"
    assert dismiss_side_effects["decision"] == (
        "dismissed",
        "owner",
        "dropped from triage question: not needed any more",
    )
    assert dismiss_side_effects["notices_closed"]
    question = task.properties["question"]
    assert question["answer"]["label"] == "Drop it" and question["answer"]["via"] == "dismiss"
    assert question["resolved_by"] == "owner" and question["resolved_at"]
    assert "TASK_UNPARKED" not in wired["bus"]  # never resumed
    assert "steer_messages" not in task.properties
    assert await _listed(monkeypatch, task) == []


@pytest.mark.asyncio
async def test_drop_without_text_is_noted_plainly(
    tmp_path, wired, monkeypatch, dismiss_side_effects
):
    task = await _parked_by_triage(tmp_path, wired)
    out = await _answer_drop(monkeypatch, task, api.AnswerBody(option="drop"))
    assert out["data"]["outcome"] == "dismissed"
    assert task.properties["dismissed"]["note"] == "dropped from triage question"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("body", "headers"),
    [
        ({"option": "drop", "decided_by": "delegate"}, None),
        ({"option": "drop"}, {"X-Decided-By": "delegate"}),
    ],
)
async def test_a_delegate_drop_is_recorded_as_delegate(
    tmp_path, wired, monkeypatch, dismiss_side_effects, body, headers
):
    task = await _parked_by_triage(tmp_path, wired)
    out = await _answer_drop(monkeypatch, task, api.AnswerBody(**body), headers)
    assert out["data"]["outcome"] == "dismissed"
    assert task.properties["dismissed"]["decided_by"] == "delegate"
    assert dismiss_side_effects["decision"][1] == "delegate"
    assert task.properties["question"]["answer"]["decided_by"] == "delegate"
    assert task.properties["question"]["resolved_by"] == "delegate"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("options", "option", "dropped"),
    [
        (["Still wanted - run it", "Drop it"], "o2", True),
        (["It's fixed - drop it", "Still broken - run it"], "o1", True),
        (["It's fixed - drop it", "Still broken - run it"], "o2", False),
        (["Run it anyway", "Drop it"], "o1", False),
    ],
)
async def test_questions_parked_before_option_ids_drop_by_label(
    tmp_path, wired, monkeypatch, dismiss_side_effects, options, option, dropped
):
    task = await _parked_by_triage(tmp_path, wired)
    task.properties = {
        **task.properties,
        "question": {**task.properties["question"], "options": options},
    }
    out = await _answer_drop(monkeypatch, task, api.AnswerBody(option=option))
    if dropped:
        assert out["data"]["outcome"] == "dismissed" and task.status == "cancelled"
    else:
        assert out["data"]["outcome"] == "resumed" and task.status == "queued"
        assert "dismissed" not in task.properties


@pytest.mark.asyncio
async def test_only_triage_questions_drop(tmp_path, wired, monkeypatch, dismiss_side_effects):
    task = await _parked_by_triage(tmp_path, wired)
    question = {**task.properties["question"], "asked_by": "agent", "options": ["Drop it"]}
    task.properties = {**task.properties, "question": question}
    out = await _answer_drop(monkeypatch, task, api.AnswerBody(option="o1"))
    assert out["data"]["outcome"] == "resumed" and "dismissed" not in task.properties


@pytest.mark.asyncio
async def test_a_refused_dismissal_records_nothing(
    tmp_path, wired, monkeypatch, dismiss_side_effects
):
    task = await _parked_by_triage(tmp_path, wired)
    task.status = "running"  # e.g. resumed elsewhere meanwhile
    with pytest.raises(api.HTTPException) as exc:
        await _answer_drop(monkeypatch, task, api.AnswerBody(option="drop"))
    assert exc.value.status_code == 409
    assert "answer" not in task.properties["question"] and "dismissed" not in task.properties
