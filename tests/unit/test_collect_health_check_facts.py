"""Unit tests for health_check_facts in collect.py."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest

from life_graph.services.dev.automation.settings import (
    AutomationSettings,
    ScheduledDevJob,
)
from life_graph.services.morning_report.collect import health_check_facts
from tests.unit.fakes import FakeSession

J1 = str(uuid.uuid4())
J2 = str(uuid.uuid4())
TASK_ID = str(uuid.uuid4())


def _job(
    name: str = "test-job",
    last_run_at: str | None = None,
    last_task_id: str | None = TASK_ID,
    **kw,
) -> ScheduledDevJob:
    kw.setdefault("id", J1)
    return ScheduledDevJob(
        name=name,
        enabled=True,
        project_id="proj-1",
        instruction="do it",
        last_run_at=last_run_at,
        last_task_id=last_task_id,
        **kw,
    )


def _doc(schedules=None) -> AutomationSettings:
    d = AutomationSettings(timezone="UTC")
    if schedules is not None:
        d.schedules = schedules
    return d


NOW = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


@pytest.mark.asyncio
async def test_no_schedules_returns_empty():
    """Empty schedules → empty list."""
    doc = _doc(schedules=[])
    out = await health_check_facts(FakeSession(), "t1", doc, {}, NOW)
    assert out == []


@pytest.mark.asyncio
async def test_job_outside_window_is_skipped():
    """A job whose last_run_at is before *since* is skipped."""
    old = (NOW - timedelta(days=2)).isoformat()
    doc = _doc(schedules=[_job(last_run_at=old)])
    out = await health_check_facts(FakeSession(), "t1", doc, {}, NOW)
    assert out == []


@pytest.mark.asyncio
async def test_job_in_window_with_task_in_dict():
    """Task found in the dict → outcome from task_outcome."""
    run_at = NOW.isoformat()
    task = {"status": "completed", "stage": "no_changes"}
    doc = _doc(schedules=[_job(last_run_at=run_at)])
    out = await health_check_facts(FakeSession(), "t1", doc, {TASK_ID: task}, NOW)
    assert len(out) == 1
    assert out[0]["name"] == "test-job"
    assert out[0]["outcome"] == "completed, no changes needed"
    assert out[0]["bad"] is False
    assert out[0]["task_id"] == TASK_ID
    assert out[0]["ran_at"] == run_at


@pytest.mark.asyncio
async def test_job_in_window_task_not_in_dict_calls_db(monkeypatch):
    """Task not in dict → get_dev_task is called."""
    run_at = NOW.isoformat()
    task = {"status": "completed", "stage": "merged"}
    from life_graph.services.morning_report import collect

    async def fake_get_dev_task(*_a):
        return task

    monkeypatch.setattr(collect, "get_dev_task", fake_get_dev_task)
    session = FakeSession()
    doc = _doc(schedules=[_job(last_run_at=run_at)])
    out = await health_check_facts(session, "t1", doc, {}, NOW)
    assert len(out) == 1
    assert out[0]["outcome"] == "made a fix, merged"


@pytest.mark.asyncio
async def test_job_task_gone_from_db():
    """get_dev_task returns None → 'ran, but its task is gone'."""
    run_at = NOW.isoformat()
    session = FakeSession(None)
    doc = _doc(schedules=[_job(last_run_at=run_at)])
    out = await health_check_facts(session, "t1", doc, {}, NOW)
    assert len(out) == 1
    assert out[0]["outcome"] == "ran, but its task is gone"
    assert out[0]["bad"] is False


@pytest.mark.asyncio
async def test_failed_task_sets_bad_true():
    """A failed task has bad=True."""
    run_at = NOW.isoformat()
    task = {"status": "failed", "stage": None}
    doc = _doc(schedules=[_job(last_run_at=run_at)])
    out = await health_check_facts(FakeSession(), "t1", doc, {TASK_ID: task}, NOW)
    assert out[0]["bad"] is True
    assert out[0]["outcome"] == "failed"


@pytest.mark.asyncio
async def test_success_check_appends_status():
    """A check result appends its status to the outcome."""
    run_at = NOW.isoformat()
    task = {"status": "completed", "stage": None}
    check = {"status": "passed", "detail": "all good"}
    session = FakeSession(check)
    doc = _doc(schedules=[_job(last_run_at=run_at)])
    out = await health_check_facts(session, "t1", doc, {TASK_ID: task}, NOW)
    assert len(out) == 1
    assert "success check passed" in out[0]["outcome"]
    assert out[0]["check"] == check


@pytest.mark.asyncio
async def test_failed_success_check_sets_bad():
    """A failed success check makes bad=True."""
    run_at = NOW.isoformat()
    task = {"status": "completed", "stage": None}
    check = {"status": "failed", "detail": "assertion failed"}
    session = FakeSession(check)
    doc = _doc(schedules=[_job(last_run_at=run_at)])
    out = await health_check_facts(session, "t1", doc, {TASK_ID: task}, NOW)
    assert out[0]["bad"] is True
    assert "success check failed" in out[0]["outcome"]


@pytest.mark.asyncio
async def test_no_last_task_id_skips_check():
    """A job with no last_task_id has no check and task_id=None."""
    run_at = NOW.isoformat()
    task = {"status": "completed", "stage": None}
    session = FakeSession()
    doc = _doc(schedules=[_job(last_run_at=run_at, last_task_id=None)])
    out = await health_check_facts(session, "t1", doc, {TASK_ID: task}, NOW)
    assert len(out) == 1
    assert out[0]["task_id"] is None
    assert "check" not in out[0]


def test_job_days_are_sorted_and_deduped_and_bounds_are_valid():
    assert _job(days=[6, 0, 3, 3]).days == [0, 3, 6]


@pytest.mark.parametrize("bad_days", [[-1], [7], [0, 7], [-1, 3]])
def test_job_days_out_of_range_rejected(bad_days):
    with pytest.raises(ValueError, match="days are 0-6"):
        _job(days=bad_days)


def test_timezone_valid_is_kept():
    assert AutomationSettings(timezone="Asia/Kolkata").timezone == "Asia/Kolkata"


def test_timezone_none_and_empty_become_none():
    assert AutomationSettings(timezone=None).timezone is None
    assert AutomationSettings(timezone="").timezone is None


def test_timezone_unknown_rejected():
    with pytest.raises(ValueError, match="unknown timezone"):
        AutomationSettings(timezone="Not/AZone")


@pytest.mark.asyncio
async def test_multiple_jobs_all_returned():
    """Multiple jobs in the window → multiple results."""
    run_at = NOW.isoformat()
    task2_id = str(uuid.uuid4())
    task1 = {"status": "completed", "stage": None}
    task2 = {"status": "failed", "stage": None}
    jobs = [
        _job(name="job-a", last_run_at=run_at, id=J1),
        _job(name="job-b", last_run_at=run_at, id=J2, last_task_id=task2_id),
    ]
    doc = _doc(schedules=jobs)
    tasks = {TASK_ID: task1, task2_id: task2}
    out = await health_check_facts(FakeSession(), "t1", doc, tasks, NOW)
    assert len(out) == 2
    assert out[0]["name"] == "job-a"
    assert out[0]["outcome"] == "completed (-)"
    assert out[1]["name"] == "job-b"
    assert out[1]["outcome"] == "failed"
    assert out[1]["bad"] is True
