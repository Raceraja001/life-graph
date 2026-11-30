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
    out = await _answer(monkeypatch, task, api.AnswerBody(option="o1", text="on Safari only"))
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
        ({"option": "o1", "decided_by": "delegate"}, None),
        ({"option": "o1"}, {"X-Decided-By": "delegate"}),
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
