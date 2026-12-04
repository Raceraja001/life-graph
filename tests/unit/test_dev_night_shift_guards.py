"""Night-shift guards (2026-11-29): the unattended duplicate guard and the
source auto-pause.

The 2026-11-29 queue held about 15 duplicates and 61 tasks whose checks failed
twice. Unattended work (night shift, intake, schedules) now skips a copy of a
task still open or that just failed (services/dev/tasks.create_dev_task,
``skip_recent_duplicates``), and a source whose last week was mostly bad
pauses itself (services/dev/automation/breaker.Breaker.auto_pause).
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

import pytest

from life_graph.models.db import AgentTask, Approval
from life_graph.services.dev import suggestions
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.automation import breaker as breaker_mod
from life_graph.services.dev.automation.breaker import (
    Breaker,
    BreakerState,
    assess_window,
    intake_key,
    nightly_key,
    should_auto_pause,
)
from life_graph.services.dev.automation.intake import Intake
from life_graph.services.dev.automation.scheduler import ScheduleError, Scheduler
from life_graph.services.dev.automation.settings import (
    AutomationSettings,
    BreakerSettings,
    IntakeSource,
    ScheduledDevJob,
)
from life_graph.services.dev.automation.status import bad_outcome, settled
from tests.unit.automation_fakes import (
    PROJECT_ID,
    FakeExec,
    FakeGate,
    FakeNotifier,
    FakeTasks,
    MemStore,
    T,
    at,
)
from tests.unit.fakes import FakeSession, session_factory, sql

NOW = at("2026-11-29T10:00")
PROJECT = {"id": str(uuid.uuid4()), "name": "life-graph"}
INSTRUCTION = "Write unit tests for `merchant_from` in life_graph/services/finance/money.py"


# ── Normalising ──────────────────────────────────────────────


class TestNormalise:
    def test_quotes_case_punctuation_and_whitespace_do_not_matter(self):
        a = dev_tasks.normalise_text("Write tests for `merchant_from`  in money.py.")
        assert a == dev_tasks.normalise_text("write TESTS for merchant_from in money.py")
        assert a == "write tests for merchant_from in money.py"

    def test_paths_survive(self):
        assert "life_graph/services/x.py" in dev_tasks.normalise_text(
            "Fix `life_graph/services/x.py`!"
        )

    def test_keys(self):
        assert dev_tasks.normalised_key("") == ""
        assert dev_tasks.normalised_key("Fix X.") == dev_tasks.normalised_key("fix  `x`")
        assert dev_tasks.normalised_key("fix a") != dev_tasks.normalised_key("fix b")

    def test_title_is_the_first_line(self):
        assert dev_tasks.task_title("Fix x\nmore detail") == "Fix x"
        assert dev_tasks.task_title("   ") == "Dev task"


# ── duplicate_reason ─────────────────────────────────────────


def _task(status="queued", *, days_ago=0.0, **props):
    return AgentTask(
        id=uuid.uuid4(),
        tenant_id="raja",
        agent_name="dev_task",
        title=INSTRUCTION,
        instructions=INSTRUCTION,
        task_type="code_change",
        assigned_agent="code-fixer-local",
        project_id=uuid.UUID(PROJECT["id"]),
        status=status,
        created_at=datetime.now(UTC) - timedelta(days=days_ago),
        properties={"kind": "dev_task", "instruction_key": "k", **props},
        status_history=[],
        result={},
    )


class TestDuplicateReason:
    now = datetime.now(UTC)

    @pytest.mark.parametrize(
        ("status", "stage", "words"),
        [
            ("queued", "queued", "still queued"),
            ("running", "running", "still running"),
            ("parked", "parked", "still parked"),
            ("completed", "awaiting_pr", "waiting for its PR approval"),
            ("completed", "awaiting_merge", "waiting for its merge approval"),
            ("completed", "needs_review", "waiting for review"),
        ],
    )
    def test_open_or_waiting_blocks_whatever_its_age(self, status, stage, words):
        task = _task(status, days_ago=30)
        reason = dev_tasks.duplicate_reason(task, stage, self.now)
        assert reason is not None and words in reason and str(task.id)[:8] in reason

    @pytest.mark.parametrize(
        ("status", "stage", "words"),
        [
            ("failed", "failed", "which failed on"),
            ("failed", "dismissed", "failed and was dismissed"),
            ("completed", "pr_rejected", "had its PR rejected"),
            ("completed", "closed", "had its PR closed"),
        ],
    )
    def test_failed_or_rejected_blocks_for_seven_days(self, status, stage, words):
        recent = dev_tasks.duplicate_reason(_task(status, days_ago=6.9), stage, self.now)
        assert recent is not None and words in recent and "within 7 days" in recent
        assert dev_tasks.duplicate_reason(_task(status, days_ago=7.1), stage, self.now) is None

    @pytest.mark.parametrize("stage", ["merged", "no_changes", "completed", "cancelled"])
    def test_done_or_cancelled_work_never_blocks(self, stage):
        status = "cancelled" if stage == "cancelled" else "completed"
        assert dev_tasks.duplicate_reason(_task(status), stage, self.now) is None


# ── create_dev_task ──────────────────────────────────────────


async def test_guarded_create_skips_a_recently_failed_copy():
    failed = _task("failed", days_ago=1)
    # lock, open-copy lookup (none), guard lookup, approvals of the candidates
    session = FakeSession(None, None, [failed], [])

    data = await dev_tasks.create_dev_task(
        session_factory(session),
        "raja",
        instruction=INSTRUCTION + ".",
        project=PROJECT,
        persona_name="code-fixer-local",
        start=False,
        properties={"origin": "nightly"},
        skip_recent_duplicates=True,
    )

    assert data["skipped"] is True and data["duplicate_of"] == str(failed.id)
    assert "which failed on" in data["skip_reason"]
    assert session.added == [] and session.commits == 0
    guard = sql(session.statements[2])
    assert "norm_instruction_key" in guard and "norm_title_key" in guard
    assert dev_tasks.normalised_key(INSTRUCTION) in guard
    assert PROJECT["id"] in guard.replace("'", "")


async def test_guarded_create_skips_a_copy_awaiting_its_pr():
    waiting = _task("completed", days_ago=20)
    pr = Approval(
        id=uuid.uuid4(),
        tenant_id="raja",
        kind="driver_pr",
        status="pending",
        source_ref=str(waiting.id),
        payload={},
    )
    session = FakeSession(None, None, [waiting], [pr])
    data = await dev_tasks.create_dev_task(
        session_factory(session),
        "raja",
        instruction=INSTRUCTION,
        project=PROJECT,
        persona_name="code-fixer-local",
        start=False,
        skip_recent_duplicates=True,
    )
    assert data["skipped"] and "waiting for its PR approval" in data["skip_reason"]


async def test_guarded_create_goes_ahead_past_merged_or_old_failures():
    merged_long_ago = _task("failed", days_ago=10)
    session = FakeSession(None, None, [merged_long_ago], [])
    data = await dev_tasks.create_dev_task(
        session_factory(session),
        "raja",
        instruction=INSTRUCTION,
        project=PROJECT,
        persona_name="code-fixer-local",
        start=False,
        skip_recent_duplicates=True,
    )
    assert "skipped" not in data
    (task,) = session.added
    assert task.properties["norm_instruction_key"] == dev_tasks.normalised_key(INSTRUCTION)
    assert task.properties["norm_title_key"] == dev_tasks.normalised_key(INSTRUCTION)


async def test_owner_started_tasks_are_never_guarded():
    session = FakeSession(None, None)
    data = await dev_tasks.create_dev_task(
        session_factory(session),
        "raja",
        instruction=INSTRUCTION,
        project=PROJECT,
        persona_name="code-fixer-local",
        start=False,
    )
    assert "skipped" not in data and len(session.added) == 1
    # Only the lock and the open-copy lookup ran: no guard query.
    assert len(session.statements) == 2


async def test_an_arena_scope_keeps_no_normalised_keys():
    session = FakeSession(None, None)
    await dev_tasks.create_dev_task(
        session_factory(session),
        "raja",
        instruction=INSTRUCTION,
        project=PROJECT,
        persona_name="code-fixer-local",
        start=False,
        dedupe_scope="arena-1",
    )
    (task,) = session.added
    assert "norm_instruction_key" not in task.properties


# ── Intake and schedules pass the guard only for automatic starts ─────


def _intake_doc(**kw):
    d = AutomationSettings(timezone="UTC", **kw)
    d.intake.sources = [
        IntakeSource(id="s1", kind="github_issues", project_id=PROJECT_ID, enabled=True)
    ]
    return d


def _issues(*numbers):
    return json.dumps(
        [
            {"number": n, "title": f"Issue {n}", "url": f"https://github.com/o/app/issues/{n}"}
            for n in numbers
        ]
    )


class IntakeEnv:
    def __init__(self, doc=None, issues=(1,)):
        self.store = MemStore(doc or _intake_doc())
        self.tasks = FakeTasks()
        self.notifier = FakeNotifier()
        self.exec = FakeExec().on("gh", "issue", "list", stdout=_issues(*issues))

    async def intake(self, now=NOW):
        return Intake(
            tenant_id=T,
            doc=await self.store.get_settings(T),
            store=self.store,
            tasks=self.tasks,
            gate=FakeGate(),
            notifier=self.notifier,
            exec_=self.exec,
            intentions=None,
            now=now,
        )


async def test_intake_skips_a_duplicate_and_records_why():
    env = IntakeEnv(issues=(1, 2))
    env.tasks.duplicate_reason = "duplicate of task 00000000, which failed on 2026-11-28"
    report = await (await env.intake()).poll(force=True)
    assert report.started == 0 and report.skipped == 2
    assert env.tasks.guarded == [True, True]
    items = list(env.store.items.values())
    assert {i.status for i in items} == {"skipped"}
    assert all("which failed on 2026-11-28" in (i.reason or "") for i in items)
    assert all(i.started_at is None and i.task_id is None for i in items)


async def test_intake_owner_start_is_not_guarded():
    env = IntakeEnv()
    env.tasks.duplicate_reason = "duplicate"
    intake = await env.intake()
    await intake.poll(force=True)
    item = next(iter(env.store.items.values()))
    started = await (await env.intake()).start(item.id, by="owner")
    assert started.status == "queued" and env.tasks.guarded[-1] is False


def _job():
    return ScheduledDevJob(
        id="00000000-0000-0000-0000-0000000000a1",
        name="nightly deps",
        enabled=True,
        project_id=PROJECT_ID,
        instruction="Update dependencies within semver; run tests.",
        time="02:00",
    )


async def _scheduler(store, tasks, now):
    return Scheduler(
        tenant_id=T,
        doc=await store.get_settings(T),
        store=store,
        tasks=tasks,
        gate=FakeGate(),
        notifier=FakeNotifier(),
        now=now,
    )


async def test_a_recurring_schedule_run_is_never_skipped_as_a_duplicate():
    """2026-12-04: the nightly health check was skipped two nights as a duplicate
    of its own earlier task still listed as an open PR. A schedule repeats on
    purpose: neither an automatic run nor "Run now" passes the recent-duplicate
    guard, and both say which schedule they run for."""
    doc = AutomationSettings(timezone="UTC")
    doc.schedules = [_job()]
    store, tasks = MemStore(doc), FakeTasks()
    tasks.duplicate_reason = "duplicate of task 00000000, still open as a PR"
    results = await (await _scheduler(store, tasks, at("2026-11-29T02:00"))).tick()
    assert [r["outcome"] for r in results] == ["started"]
    assert results[0]["taskId"] == tasks.created[0]["id"]
    with pytest.raises(ScheduleError):  # the first run's task is still queued
        await (await _scheduler(store, tasks, at("2026-11-30T09:00"))).run_now(_job().id)
    tasks.set(tasks.created[0]["id"], "completed", "pr_open")
    out = await (await _scheduler(store, tasks, at("2026-11-30T09:05"))).run_now(_job().id)
    assert out["taskId"] == tasks.created[1]["id"]
    assert tasks.guarded == [False, False]
    assert tasks.recurring == [_job().id, _job().id]


async def test_a_schedule_run_waits_only_while_its_own_task_is_queued_or_running():
    doc = AutomationSettings(timezone="UTC")
    doc.schedules = [_job()]
    store, tasks = MemStore(doc), FakeTasks()
    await (await _scheduler(store, tasks, at("2026-11-29T02:00"))).tick()
    first = tasks.created[0]["id"]
    tasks.set(first, "running")
    nxt = await (await _scheduler(store, tasks, at("2026-11-30T02:00"))).tick()
    assert [r["outcome"] for r in nxt] == ["skipped_overlap"]
    # Parked (waiting for a plan-limit reset) is not "queued or running".
    tasks.set(first, "parked")
    out = await (await _scheduler(store, tasks, at("2026-11-30T09:00"))).run_now(_job().id)
    assert out["taskId"] == tasks.created[1]["id"]


# ── Auto-pause: the pure rules ───────────────────────────────


def _view(i, status="failed", stage=None, *, hours_ago=1, **extra):
    return {
        "id": f"t{i}",
        "status": status,
        "stage": stage or status,
        "created_at": (NOW - timedelta(hours=hours_ago)).isoformat(),
        **extra,
    }


class TestBadOutcome:
    def test_kinds(self):
        assert bad_outcome(_view(1, "failed")) == "failed"
        assert bad_outcome(_view(1, "failed", "dismissed")) == "dismissed"
        assert bad_outcome(_view(1, "completed", "pr_rejected")) == "rejected"
        assert bad_outcome(_view(1, "completed", "closed")) == "rejected"
        assert bad_outcome(_view(1, "completed", "needs_review")) == "failed"
        assert bad_outcome(_view(1, "completed", "merged")) is None
        assert bad_outcome(_view(1, "completed", "no_changes")) is None
        plan = _view(1, "completed", "needs_review", approvals=[{"kind": "driver_plan"}])
        assert bad_outcome(plan) is None

    def test_settled(self):
        assert settled(_view(1, "failed"))
        assert not settled(_view(1, "queued"))
        assert not settled(_view(1, "running"))
        assert not settled(_view(1, "cancelled"))
        assert not settled(None)


def test_assess_window_counts_settled_tasks_in_the_window_once():
    views = [
        _view(1, "failed"),
        _view(1, "failed"),  # the same task twice
        _view(2, "completed", "merged"),
        _view(3, "queued"),  # not settled
        _view(4, "cancelled"),  # not the source's fault
        _view(5, "failed", hours_ago=24 * 8),  # outside the window
        {"id": "t6", "status": "failed", "stage": "failed"},  # no created_at
    ]
    bad, total, kinds = assess_window(views, NOW - timedelta(days=7))
    assert (bad, total, kinds) == (1, 2, {"failed": 1})


@pytest.mark.parametrize(
    ("bad", "total", "pause"),
    [(9, 9, False), (7, 10, True), (6, 10, False), (14, 20, True), (13, 20, False)],
)
def test_thresholds_are_ten_tasks_and_seventy_percent(bad, total, pause):
    assert should_auto_pause(bad, total) is pause


# ── Auto-pause: the breaker ──────────────────────────────────


def _breaker(store, notifier, *, now=NOW, enabled=True):
    return Breaker(store, notifier, T, BreakerSettings(enabled=enabled), now)


def _bad_week(n_bad=8, n_good=2, *, hours_ago=1):
    views = [_view(i, "failed", hours_ago=hours_ago) for i in range(n_bad)]
    views += [_view(100 + i, "completed", "merged", hours_ago=hours_ago) for i in range(n_good)]
    return views


async def test_a_mostly_bad_week_pauses_the_source_and_sends_one_notice():
    store, notifier = MemStore(), FakeNotifier()
    key = intake_key("s1")
    state = await _breaker(store, notifier).auto_pause(key, "GitHub issues · app", _bad_week())
    assert state is not None and state.tripped and state.auto_paused_at == NOW
    assert state.last_reason.startswith("auto-paused: 8 of its last 10 tasks in 7 days")
    (notice,) = notifier.notices
    assert notice["kind"] == "breaker" and notice["key"] == key and notice["auto_paused"]
    assert "8 of 10 tasks went wrong" in notice["title"]
    assert "resetting the breaker" in notice["body"]
    # Already paused: nothing more.
    assert await _breaker(store, notifier).auto_pause(key, "x", _bad_week()) is None
    assert len(notifier.notices) == 1


async def test_not_enough_tasks_or_not_bad_enough_does_not_pause():
    store, notifier = MemStore(), FakeNotifier()
    b = _breaker(store, notifier)
    assert await b.auto_pause(intake_key("s1"), "x", _bad_week(9, 0)) is None
    assert await b.auto_pause(intake_key("s1"), "x", _bad_week(6, 4)) is None
    assert store.breakers == {} and notifier.notices == []


async def test_a_disabled_breaker_never_auto_pauses():
    store, notifier = MemStore(), FakeNotifier()
    b = _breaker(store, notifier, enabled=False)
    assert await b.auto_pause(intake_key("s1"), "x", _bad_week()) is None
    assert store.breakers == {}


async def test_a_success_does_not_resume_but_the_owner_reset_does():
    store, notifier = MemStore(), FakeNotifier()
    key = nightly_key(PROJECT_ID)
    await _breaker(store, notifier).auto_pause(key, "Night shift · app", _bad_week())
    later = _breaker(store, notifier, now=NOW + timedelta(minutes=5))
    await later.record_success(key, "Night shift · app", "t-new")
    assert await later.is_tripped(key)
    await later.record_failure(key, "Night shift · app", "boom", "t-new2")
    assert (await store.get_breaker(T, key)).last_reason.startswith("auto-paused")

    reset = await later.reset(key)
    assert reset is not None and not reset.tripped and reset.auto_paused_at is None
    assert reset.resumed_at == NOW + timedelta(minutes=5)
    # The same bad week, seen after the reset, does not pause it again...
    after = _breaker(store, notifier, now=NOW + timedelta(hours=1))
    assert await after.auto_pause(key, "Night shift · app", _bad_week()) is None
    assert not await after.is_tripped(key)
    # ...but ten new bad tasks after the reset do.
    fresh = [_view(200 + i, "failed", hours_ago=-1) for i in range(10)]
    assert await after.auto_pause(key, "Night shift · app", fresh) is not None


def test_failures_and_successes_carry_the_pause_fields():
    prev = BreakerState(key="k", label="l", tripped=True, auto_paused_at=NOW, resumed_at=NOW)
    state, tripping = breaker_mod.apply_failure(prev, "k", "l", "boom", 3, NOW, "t1")
    assert state.auto_paused_at == NOW and state.resumed_at == NOW and not tripping
    plain = BreakerState(key="k", label="l", consecutive_failures=2, resumed_at=NOW)
    after = breaker_mod.apply_success(plain, "k", "l", NOW, "t2")
    assert after is not None and after.resumed_at == NOW


# ── Auto-pause in the intake ─────────────────────────────────


async def test_an_intake_source_with_a_bad_week_stops_starting():
    env = IntakeEnv(issues=(1,))
    for i in range(10):
        task_id = f"old{i}"
        env.store.add(
            source_id="s1",
            status="failed",
            task_id=task_id,
            started_at=NOW - timedelta(days=2),
            created_at=NOW - timedelta(days=2),
        )
        env.tasks.set(task_id, "failed", created_at=(NOW - timedelta(days=2)).isoformat())
    report = await (await env.intake()).poll(force=True)
    assert report.started == 0 and env.tasks.created == []
    assert any("breaker tripped: s1" in b for b in report.blocked)
    state = env.store.breakers[(T, intake_key("s1"))]
    assert state.tripped and state.auto_paused_at is not None
    assert [n["kind"] for n in env.notifier.notices] == ["breaker"]


async def test_an_intake_source_with_a_good_week_keeps_starting():
    env = IntakeEnv(issues=(1,))
    for i in range(10):
        env.store.add(
            source_id="s1",
            status="done",
            task_id=f"ok{i}",
            started_at=NOW - timedelta(days=1),
            created_at=NOW - timedelta(days=1),
        )
        env.tasks.set(f"ok{i}", "completed", "merged", created_at=NOW.isoformat())
    report = await (await env.intake()).poll(force=True)
    assert report.started == 1


# ── Auto-pause for the night shift ───────────────────────────


class _Automation:
    def __init__(self, store, notifier, now=NOW):
        self.store = store
        self.notifier = notifier
        self.clock = lambda: now


async def test_nightly_paused_after_a_bad_week(monkeypatch):
    store, notifier = MemStore(), FakeNotifier()
    seen = {}

    async def fake_views(_sf, tenant_id, project_id, since):
        seen["since"] = since
        return _bad_week()

    monkeypatch.setattr(suggestions, "nightly_views", fake_views)
    project = {"id": PROJECT_ID, "name": "app"}
    why = await suggestions.nightly_paused(
        None, T, project, automation=_Automation(store, notifier)
    )
    assert why is not None and why.startswith("auto-paused: 8 of its last 10")
    assert seen["since"] == NOW - timedelta(days=7)
    assert store.breakers[(T, nightly_key(PROJECT_ID))].label == "Night shift · app"


async def test_nightly_not_paused_after_a_good_week(monkeypatch):
    async def fake_views(*_a):
        return _bad_week(2, 8)

    monkeypatch.setattr(suggestions, "nightly_views", fake_views)
    why = await suggestions.nightly_paused(
        None, T, {"id": PROJECT_ID, "name": "app"}, automation=_Automation(MemStore(), None)
    )
    assert why is None


async def test_nightly_pause_check_fails_closed(monkeypatch):
    async def broken(*_a):
        raise RuntimeError("db down")

    monkeypatch.setattr(suggestions, "nightly_views", broken)
    why = await suggestions.nightly_paused(
        None, T, {"id": PROJECT_ID, "name": "app"}, automation=_Automation(MemStore(), None)
    )
    assert why is not None and "db down" in why


async def test_nightly_views_reads_only_this_projects_night_shift_tasks():
    task = _task("failed", origin="nightly")
    session = FakeSession([task], [])
    views = await suggestions.nightly_views(
        session_factory(session), "raja", uuid.UUID(PROJECT["id"]), NOW - timedelta(days=7)
    )
    assert [v["id"] for v in views] == [str(task.id)]
    query = sql(session.statements[0])
    assert "'nightly'" in query and PROJECT["id"] in query.replace("'", "")
