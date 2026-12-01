"""A scheduled job's success check (automation/success_check.py): its own definition of done.

A failed check trips the job's breaker at once and shows in the morning report;
an inconclusive one trips nothing. Each run is checked once.
"""

from __future__ import annotations

import pytest

from life_graph.services.dev.automation import success_check
from life_graph.services.dev.automation.breaker import schedule_key
from life_graph.services.dev.automation.scheduler import Scheduler
from life_graph.services.dev.automation.settings import (
    AutomationSettings,
    ScheduledDevJob,
    SuccessCheck,
)
from life_graph.services.morning_report.compose import compose
from tests.unit.automation_fakes import (
    PROJECT_ID,
    FakeGate,
    FakeNotifier,
    FakeTasks,
    MemStore,
    T,
    at,
)

J1 = "00000000-0000-0000-0000-0000000000c1"


class FakeChecker:
    def __init__(self, ok: bool | None, output: str = "") -> None:
        self.ok, self.output = ok, output
        self.calls: list[str] = []

    async def run(self, tenant_id, project, command, timeout):
        self.calls.append(command)
        return self.ok, self.output


def job(check: SuccessCheck | None) -> ScheduledDevJob:
    return ScheduledDevJob(
        id=J1,
        name="race-app health check",
        enabled=True,
        project_id=PROJECT_ID,
        instruction="Run the health check; change nothing unless it fails.",
        time="02:00",
        success_check=check,
    )


class Env:
    def __init__(self, check: SuccessCheck | None, checker: FakeChecker | None = None):
        d = AutomationSettings(timezone="UTC")
        d.schedules = [job(check)]
        self.store = MemStore(d)
        self.tasks = FakeTasks()
        self.notifier = FakeNotifier()
        self.checker = checker

    async def tick(self, now):
        self.store.run_time = now
        sched = Scheduler(
            tenant_id=T,
            doc=await self.store.get_settings(T),
            store=self.store,
            tasks=self.tasks,
            gate=FakeGate(),
            notifier=self.notifier,
            now=now,
            checker=self.checker,
        )
        return await sched.tick()

    async def run_and_finish(self, status: str, stage: str) -> str:
        started = await self.tick(at("2026-11-27T02:00"))
        task_id = started[0]["taskId"]
        self.tasks.set(task_id, status, stage)
        await self.tick(at("2026-11-27T02:05"))
        return task_id

    async def breaker(self):
        return await self.store.get_breaker(T, schedule_key(J1))

    def check(self):
        runs = [r for _, r in self.store.runs if r.task_id]
        return runs[-1].check


def test_a_check_needs_a_command_or_an_expectation():
    with pytest.raises(ValueError):
        SuccessCheck()
    with pytest.raises(ValueError):
        SuccessCheck(expect=["bogus"])
    assert SuccessCheck(expect=["merged", "no_changes"]).expect == ["no_changes", "merged"]
    assert SuccessCheck.model_validate({"command": "test -f ok", "timeout": 60}).timeout == 60


def test_outcome_words():
    assert success_check.outcome_words({"status": "completed", "stage": "no_changes"}) == {
        "completed",
        "no_changes",
    }
    assert "waiting" in success_check.outcome_words({"status": "completed", "stage": "pr_open"})
    assert "merged" in success_check.outcome_words({"status": "completed", "stage": "merged"})
    assert success_check.outcome_words(None) == set()


async def test_expectation_met_records_a_pass_and_trips_nothing():
    env = Env(SuccessCheck(expect=["no_changes"]))
    await env.run_and_finish("completed", "no_changes")
    assert env.check()["status"] == "passed"
    breaker = await env.breaker()
    assert breaker is None or not breaker.tripped


async def test_failed_expectation_trips_the_breaker_at_once():
    env = Env(SuccessCheck(expect=["no_changes"]))
    await env.run_and_finish("completed", "pr_open")
    assert env.check()["status"] == "failed"
    assert "expected no_changes" in env.check()["detail"]
    breaker = await env.breaker()
    assert breaker.tripped and "success check failed" in breaker.last_reason
    assert [n["kind"] for n in env.notifier.notices] == ["breaker"]
    # The next tick neither re-runs the check nor counts the task again.
    await env.tick(at("2026-11-27T02:10"))
    assert len(env.notifier.notices) == 1


async def test_command_runs_once_per_run():
    checker = FakeChecker(False, "tests failed\n2 failed")
    env = Env(SuccessCheck(command="bun run check:size"), checker)
    await env.run_and_finish("completed", "merged")
    await env.tick(at("2026-11-27T02:10"))
    assert checker.calls == ["bun run check:size"]
    assert env.check()["status"] == "failed" and "2 failed" in env.check()["detail"]
    assert (await env.breaker()).tripped


async def test_inconclusive_command_trips_nothing():
    env = Env(SuccessCheck(command="true"), FakeChecker(None, "no sandbox"))
    await env.run_and_finish("completed", "no_changes")
    assert env.check()["status"] == "inconclusive"
    breaker = await env.breaker()
    assert breaker is None or not breaker.tripped


async def test_no_check_until_the_task_finished():
    checker = FakeChecker(True)
    env = Env(SuccessCheck(command="true"), checker)
    started = await env.tick(at("2026-11-27T02:00"))
    env.tasks.set(started[0]["taskId"], "running", "running")
    await env.tick(at("2026-11-27T02:05"))
    assert checker.calls == [] and env.check() is None


def test_morning_report_names_a_failed_check():
    facts = {
        "night_shift": dict.fromkeys(
            ("merged", "waiting", "failed", "dismissed", "no_changes", "queued"), 0
        ),
        "failed_tasks": [],
        "breakers": {"tripped": 1, "open": ["race-app health check"]},
        "health_checks": [
            {
                "name": "race-app health check",
                "outcome": "made a change that waits for review; success check failed: "
                "expected no_changes, the task ended pr_open",
                "bad": True,
                "task_id": "t-1",
            }
        ],
        "releases": [],
        "images": {"status": "healthy", "missing": [], "total": 4},
        "keep_sample": {"due": False},
    }
    out = compose(facts)
    assert any("success check failed" in line for line in out["lines"])
    assert any(
        n["kind"] == "task" and "success check failed" in n["label"] for n in out["needs_you_items"]
    )
