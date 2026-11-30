"""Review-task notices close once their task is settled (services/dev/review_notices.py)."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

from life_graph.autonomy.approvals.service import ApprovalService
from life_graph.services.dev import review_notices as rn
from life_graph.services.dev import tasks as dev_tasks
from tests.unit.fakes import FakeSession, session_factory, sql

T1, T2, T3 = (str(uuid.UUID(int=i)) for i in (1, 2, 3))


def _task(task_id, status="completed", metadata=None, **props):
    return SimpleNamespace(
        id=uuid.UUID(task_id),
        status=status,
        result={"metadata": metadata or {}},
        properties={"kind": "dev_task", **props},
    )


def _approval(kind, status, source_ref, **payload):
    return SimpleNamespace(
        kind=kind, status=status, source_ref=source_ref, payload=payload, created_at=None
    )


@pytest.mark.parametrize(
    ("task", "approvals", "outcome"),
    [
        (_task(T1), [_approval("driver_pr", "approved", T1, outcome="merged")], "merged"),
        (_task(T1), [_approval("driver_merge", "approved", T1)], "merged"),
        (_task(T1, metadata={"landed_branch": "lg/x"}), [], "landed"),
        (_task(T1), [_approval("driver_pr", "rejected", T1)], "rejected"),
        (_task(T1), [_approval("driver_pr", "approved", T1, outcome="closed")], "rejected"),
        (_task(T1, status="failed", dismissed={"by": "owner"}), [], "dismissed"),
        (_task(T1, status="cancelled", metadata={"needs_human": True}), [], "cancelled"),
        (_task(T1, metadata={"outcome": dev_tasks.NO_CHANGES}), [], "no_changes"),
        # Not settled: the notice is still the question.
        (_task(T1, status="failed", metadata={"needs_human": True}), [], None),
        (_task(T1, status="queued"), [], None),
        (_task(T1, status="running"), [], None),
        (_task(T1, status="parked"), [], None),
        (_task(T1), [_approval("driver_pr", "pending", T1)], None),
        (_task(T1), [_approval("driver_pr", "approved", T1)], None),  # PR open
        (_task(T1, status="failed"), [], None),
    ],
)
def test_terminal_outcome(task, approvals, outcome):
    assert rn.terminal_outcome(task, approvals) == outcome


def test_task_ref():
    assert rn.task_ref(f"review task {T1}") == T1
    assert rn.task_ref("review task not-a-uuid") is None
    assert rn.task_ref("rm -rf /") is None
    assert rn.task_ref(None) is None


async def test_find_obsolete_only_settled_tasks_of_the_same_tenant():
    entries = [
        ("e1", "t1", f"review task {T1}"),  # merged
        ("e2", "t1", f"review task {T2}"),  # still failed: kept
        ("e3", "t1", "review task junk"),  # unparseable: kept
        ("e4", "t2", f"review task {T3}"),  # no such task in t2: kept
    ]
    tasks_t1 = [_task(T1), _task(T2, status="failed", metadata={"needs_human": True})]
    approvals_t1 = [_approval("driver_pr", "approved", T1, outcome="merged")]
    session = FakeSession(entries, tasks_t1, approvals_t1, [], [])

    out = await rn.find_obsolete(session)

    assert out == [("t1", "e1", "task resolved: merged")]
    first = sql(session.statements[0])
    assert "status = 'pending'" in first
    for name in rn.REVIEW_ACTIONS:
        assert f"'{name}'" in first
    assert "tenant_id = 't1'" in sql(session.statements[1])
    assert "tenant_id = 't2'" in sql(session.statements[3])


async def test_find_obsolete_for_one_task():
    session = FakeSession([])
    await rn.find_obsolete(session, tenant_id="t1", task_id=T1)
    text = sql(session.statements[0])
    assert "tenant_id = 't1'" in text
    assert f"action_command = 'review task {T1}'" in text


async def test_close_obsolete_marks_stale_by_system_and_never_approves():
    # Feed copies (none), the entries under a row lock, then the writes.
    session = FakeSession([], [("e1", "t1")], None)
    audit = SimpleNamespace(calls=[])

    async def log_approval(**kw):
        audit.calls.append(kw)

    audit.log_approval = log_approval
    service = ApprovalService(session_factory(session), audit_service=audit)

    count = await service.close_obsolete([("t1", "e1", "task resolved: merged")])

    assert count == 1 and session.commits == 1
    _copies, locked, entry_update, action_update, feed_update = session.statements
    assert "FOR UPDATE" in sql(locked)
    text = sql(entry_update)
    assert "'stale'" in text and "'approved'" not in text
    assert "resolved_by='system'" in text.replace(" ", "")
    assert "task resolved: merged" in text
    assert "tenant_id = 't1'" in text
    assert "'skipped'" in sql(action_update)
    feed = sql(feed_update)
    assert "'rejected'" in feed and "'approved'" not in feed
    (logged,) = audit.calls
    assert (logged["decision"], logged["resolved_by"]) == ("stale", "system")
    assert logged["note"] == "task resolved: merged"


async def test_close_obsolete_never_crosses_tenants():
    # Asked for (t1, e1) but the locked row says t2: left alone.
    session = FakeSession([], [("e1", "t2")], None)
    service = ApprovalService(session_factory(session))
    assert await service.close_obsolete([("t1", "e1", "task resolved: merged")]) == 0
    assert len(session.statements) == 2


async def test_close_obsolete_nothing_to_do():
    session = FakeSession()
    assert await ApprovalService(session_factory(session)).close_obsolete([]) == 0
    assert session.statements == []


async def test_sweep_hands_closures_to_the_service():
    entries = [("e1", "t1", f"review task {T1}")]
    session = FakeSession(entries, [_task(T1, status="cancelled")], [])
    seen = []

    class _Svc:
        async def close_obsolete(self, closures):
            seen.extend(closures)
            return len(closures)

    assert await rn.sweep(session_factory(session), _Svc()) == 1
    assert seen == [("t1", "e1", "task resolved: cancelled")]


async def test_sweep_with_nothing_stale_touches_nothing():
    class _Svc:
        async def close_obsolete(self, closures):
            raise AssertionError("not called")

    assert await rn.sweep(session_factory(FakeSession([])), _Svc()) == 0


async def test_dismiss_closes_the_tasks_notices(monkeypatch):
    seen = []

    async def close_for_task(sf, tenant_id, task_id):
        seen.append((tenant_id, task_id))
        return 1

    monkeypatch.setattr(dev_tasks.review_notices, "close_for_task", close_for_task)
    monkeypatch.setattr(dev_tasks.task_events, "emit", lambda *a, **k: None)
    monkeypatch.setattr(dev_tasks, "serialize", lambda task, approvals: {"id": str(task.id)})

    async def no_log(*a, **k):
        return True

    monkeypatch.setattr(dev_tasks.outcome_log, "record_decision", no_log)
    task = _task(T1, status="failed", metadata={"needs_human": True})
    session = FakeSession(task, [])
    out = await dev_tasks.dismiss_task(session_factory(session), "t1", T1, by="owner")
    assert out["dismissed"] is True
    assert seen == [("t1", T1)]
