"""Dismissing a failed / needs-review dev task (POST /kernel/drivers/tasks/{id}/dismiss).

A task whose checks failed twice sits in ``needs_review`` with nothing to approve
or cancel; the owner dismisses it, its stage becomes ``dismissed`` and the night
shift's waiting list and the needs-review counts stop showing it.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI

from life_graph.api import drivers as drivers_api
from life_graph.api.middleware import TenantMiddleware
from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services import night_shift
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.automation.status import item_status_for
from life_graph.services.dev.tasks import DISMISSED, _stage, dismiss_task

OWNER_KEY = "owner-key-0123456789"
SERVICE_KEY = "svc-key-9876543210"
TASK = str(uuid.uuid4())
NEEDS_HUMAN = {"metadata": {"needs_human": True}}


def _task(status="failed", result=None, props=None):
    return SimpleNamespace(
        id=uuid.UUID(TASK), status=status, result=result, properties=props,
        title="Fix x", instructions="Fix x", task_type="code", project_id=None,
        assigned_agent="code-fixer", error="Verification failed after bounce",
        created_at=None, started_at=None, completed_at=None,
    )  # fmt: skip


def _approval(status="pending", kind="driver_plan"):
    return SimpleNamespace(
        id=uuid.uuid4(), kind=kind, status=status, title="t", payload={},
        resolution_note=None, resolved_by=None, resolved_at=None,
        created_at=datetime(2026, 11, 28, tzinfo=UTC), source_ref=TASK,
    )  # fmt: skip


# ── The stage ────────────────────────────────────────────────


def test_a_dismissed_task_has_the_dismissed_stage():
    assert _stage(_task(result=NEEDS_HUMAN), []) == "needs_review"
    dismissed = {"dismissed": {"by": "owner", "at": "2026-11-29T00:00:00+00:00", "note": None}}
    assert _stage(_task(result=NEEDS_HUMAN, props=dismissed), []) == DISMISSED
    assert _stage(_task(props=dismissed), []) == DISMISSED
    # A PR or merge approval still decides the stage.
    pr = _approval("approved", "driver_pr")
    assert _stage(_task(result=NEEDS_HUMAN, props=dismissed), [pr]) == "pr_open"


def test_a_dismissed_backlog_item_is_failed_not_running():
    status, reason = item_status_for({"status": "completed", "stage": DISMISSED})
    assert status == "failed" and "dismissed" in (reason or "")


# ── The service ──────────────────────────────────────────────


class _Result:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value

    def scalars(self):
        return SimpleNamespace(all=lambda: self.value)


class _Session:
    def __init__(self, task, approvals):
        self.results = [task, approvals]
        self.committed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_e):
        return False

    async def execute(self, _stmt):
        return _Result(self.results.pop(0))

    async def commit(self):
        self.committed = True


@pytest.fixture
def events(monkeypatch):
    seen: list = []
    monkeypatch.setattr(dev_tasks.task_events, "emit", lambda *a, **kw: seen.append((a, kw)))
    return seen


async def test_dismiss_records_who_when_and_the_note(events):
    task = _task(result=NEEDS_HUMAN, props={"origin": "nightly"})
    session = _Session(task, [])
    out = await dismiss_task(lambda: session, "raja", TASK, by="owner", note="auto-triage")
    assert out is not None and out["dismissed"] is True and out["stage"] == DISMISSED
    record = task.properties["dismissed"]
    assert record["by"] == "owner" and record["note"] == "auto-triage" and record["at"]
    assert task.properties["origin"] == "nightly" and session.committed
    ((args, kw),) = events
    assert args[1] == TASK and args[2] == "dismissed" and kw["data"]["from_stage"] == "needs_review"


async def test_a_plain_failed_task_can_be_dismissed(events):
    out = await dismiss_task(lambda: _Session(_task(), []), "raja", TASK, by="owner")
    assert out["dismissed"] is True and out["dismissal"]["note"] is None


@pytest.mark.parametrize(
    "task",
    [
        _task("running"),
        _task("queued"),
        _task("completed"),  # stage completed
        _task("cancelled"),
        _task(result=NEEDS_HUMAN, props={"dismissed": {"by": "owner"}}),  # already
    ],
)
async def test_anything_else_is_refused(task, events):
    session = _Session(task, [])
    out = await dismiss_task(lambda: session, "raja", TASK, by="owner")
    assert out["dismissed"] is False and out["reason"]
    assert not session.committed and events == []


async def test_a_pending_approval_is_decided_not_dismissed(events):
    session = _Session(_task("completed"), [_approval()])
    out = await dismiss_task(lambda: session, "raja", TASK, by="owner")
    assert out["dismissed"] is False and "approval" in out["reason"]


async def test_no_such_task():
    assert await dismiss_task(lambda: _Session(None, []), "raja", TASK, by="owner") is None


# ── The lists ────────────────────────────────────────────────


async def test_the_night_shift_skips_dismissed_tasks(monkeypatch):
    rows = [
        {"id": "a", "title": "A", "status": "failed", "stage": "needs_review", "approvals": []},
        {"id": "b", "title": "B", "status": "failed", "stage": DISMISSED, "approvals": [],
         "completed_at": datetime.now(UTC).isoformat()},
    ]  # fmt: skip

    async def _list(_session, _tenant, limit=300):
        return rows

    monkeypatch.setattr(dev_tasks, "list_dev_tasks", _list)
    rep = await night_shift.report(object(), "raja")
    assert [w["id"] for w in rep["waiting"]] == ["a"] and rep["failed"] == []
    assert night_shift.DISMISSED == DISMISSED


async def test_needs_review_counts_skip_dismissed_tasks(monkeypatch):
    rows = [
        {"persona": "p", "project_id": None, "project_name": None, "stage": s,
         "duration_ms": None, "cost_usd": None}
        for s in ("needs_review", DISMISSED)
    ]  # fmt: skip

    async def _list(_session, _tenant, limit=2000):
        return rows

    monkeypatch.setattr(dev_tasks, "list_dev_tasks", _list)
    (row,) = await dev_tasks.dev_task_stats(object(), "raja")
    assert row["needs_review"] == 1


# ── The route ────────────────────────────────────────────────


@pytest.fixture(autouse=True)
def keys(monkeypatch):
    monkeypatch.setattr(settings, "api_key", None)
    monkeypatch.setattr(settings, "service_api_keys", f"{SERVICE_KEY},{OWNER_KEY}")
    monkeypatch.setattr(settings, "owner_api_keys", OWNER_KEY)


@pytest_asyncio.fixture
async def client():
    app = FastAPI()
    app.add_middleware(TenantMiddleware)
    app.include_router(drivers_api.router, prefix="/api/v1")
    app.dependency_overrides[get_current_tenant_id] = lambda: "raja"
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def _as(key):
    return {"Authorization": f"Bearer {key}", "X-Tenant-ID": "raja"}


@pytest.fixture
def calls(monkeypatch):
    seen: list = []

    async def _dismiss(_sf, tenant_id, task_id, *, by, note=None, decided_by=None):
        seen.append((tenant_id, task_id, by, note))
        if task_id != TASK:
            return None
        if note == "busy":
            return {"id": task_id, "dismissed": False, "reason": "Dev task is running"}
        return {"id": task_id, "stage": DISMISSED, "dismissed": True}

    monkeypatch.setattr(drivers_api._dev_tasks, "dismiss_task", _dismiss)
    return seen


async def test_route_dismisses_for_the_owner(client, calls):
    r = await client.post(
        f"/api/v1/kernel/drivers/tasks/{TASK}/dismiss", json={"note": "n"}, headers=_as(OWNER_KEY)
    )
    assert r.status_code == 200 and r.json()["data"]["stage"] == DISMISSED
    assert calls == [("raja", TASK, "owner", "n")]


async def test_route_body_is_optional(client, calls):
    r = await client.post(f"/api/v1/kernel/drivers/tasks/{TASK}/dismiss", headers=_as(OWNER_KEY))
    assert r.status_code == 200 and calls[0][3] is None


async def test_route_is_owner_only(client, calls):
    r = await client.post(f"/api/v1/kernel/drivers/tasks/{TASK}/dismiss", headers=_as(SERVICE_KEY))
    assert r.status_code == 403 and calls == []


async def test_route_409_and_404(client, calls):
    url = f"/api/v1/kernel/drivers/tasks/{TASK}/dismiss"
    r = await client.post(url, json={"note": "busy"}, headers=_as(OWNER_KEY))
    assert r.status_code == 409 and "running" in r.json()["detail"]
    r = await client.post(
        f"/api/v1/kernel/drivers/tasks/{uuid.uuid4()}/dismiss", headers=_as(OWNER_KEY)
    )
    assert r.status_code == 404
    r = await client.post("/api/v1/kernel/drivers/tasks/nope/dismiss", headers=_as(OWNER_KEY))
    assert r.status_code == 404
    r = await client.post(url, json={"bogus": 1}, headers=_as(OWNER_KEY))
    assert r.status_code == 422


async def test_a_task_parked_for_a_triage_answer_is_dropped(events, monkeypatch):
    async def record_decision(*_a, **_k):
        return None

    async def close_for_task(*_a, **_k):
        return None

    monkeypatch.setattr(dev_tasks.outcome_log, "record_decision", record_decision)
    monkeypatch.setattr(dev_tasks.review_notices, "close_for_task", close_for_task)
    park = {"reason": "triage", "awaits_answer": True, "resume_at": None}
    task = _task("parked", props={"park": park})
    task.status_history = []
    session = _Session(task, [])
    out = await dismiss_task(lambda: session, "raja", TASK, by="owner", note="dropped")
    assert out["dismissed"] is True and out["stage"] == DISMISSED
    assert task.status == "cancelled" and task.completed_at is not None
    assert "park" not in task.properties and session.committed


async def test_a_rate_limit_park_is_not_dismissable(events):
    park = {"reason": "rate_limit", "resume_at": "2026-12-01T00:00:00+00:00"}
    session = _Session(_task("parked", props={"park": park}), [])
    out = await dismiss_task(lambda: session, "raja", TASK, by="owner")
    assert out["dismissed"] is False and not session.committed


# ── A landed task (verified branch, no PR approval filed) ─────

LANDED = {"metadata": {"landed_branch": "lg/task-x"}}


def test_a_dismissed_landed_task_has_the_dismissed_stage():
    assert _stage(_task("completed", result=LANDED), []) == "landed"
    dismissed = {"dismissed": {"by": "delegate", "at": "2026-12-02T00:00:00+00:00"}}
    assert _stage(_task("completed", result=LANDED, props=dismissed), []) == DISMISSED


async def test_a_landed_task_can_be_dismissed_and_keeps_its_branch(events, monkeypatch):
    decisions: list = []

    async def record_decision(_s, tenant_id, task_id, decision, *, decided_by, note=None):
        decisions.append((tenant_id, task_id, decision, decided_by, note))
        return True

    async def close_for_task(*_a, **_k):
        return None

    monkeypatch.setattr(dev_tasks.outcome_log, "record_decision", record_decision)
    monkeypatch.setattr(dev_tasks.review_notices, "close_for_task", close_for_task)
    task = _task("completed", result=LANDED)
    session = _Session(task, [])
    note = "auto-triage: tests already on race-app main"
    out = await dismiss_task(
        lambda: session, "raja", TASK, by="owner", note=note, decided_by="delegate"
    )
    assert out["dismissed"] is True and out["stage"] == DISMISSED
    assert task.status == "completed" and task.result == LANDED  # nothing reverted
    assert task.properties["dismissed"]["decided_by"] == "delegate" and session.committed
    # The outcome row is kept; only a "dismissed" decision is appended to it.
    assert decisions == [("raja", TASK, "dismissed", "delegate", note)]
    ((_args, kw),) = events
    assert kw["data"]["from_stage"] == "landed"


async def test_a_landed_task_with_a_pending_approval_is_refused(events):
    session = _Session(_task("completed", result=LANDED), [_approval()])
    out = await dismiss_task(lambda: session, "raja", TASK, by="owner")
    assert out["dismissed"] is False and not session.committed


async def test_the_night_shift_drops_a_dismissed_landed_task(monkeypatch):
    rows = [
        {"id": "a", "title": "A", "status": "completed", "stage": "landed", "approvals": []},
        {"id": "b", "title": "B", "status": "completed", "stage": DISMISSED, "approvals": []},
    ]

    async def _list(_session, _tenant, limit=300):
        return rows

    async def _reason(*_a, **_k):
        return "landed without a PR approval"

    monkeypatch.setattr(dev_tasks, "list_dev_tasks", _list)
    monkeypatch.setattr(night_shift, "_waiting_reason", _reason)
    rep = await night_shift.report(object(), "raja")
    assert [w["id"] for w in rep["waiting"]] == ["a"]
