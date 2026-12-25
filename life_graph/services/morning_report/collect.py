"""The morning report's facts: read-only queries over the last 24 hours.

Night shift (services/night_shift.py) plus the dismissed count, breakers
(dev automation), each scheduled job that ran (its task's outcome), prod
release tags in the life-graph repo, sandbox image health and whether a new
keep-or-not sample is due. Nothing here writes, draws a sample or answers one.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select

from life_graph.drivers import escalation
from life_graph.models.db import Project
from life_graph.models.dev_automation import DevScheduleRun
from life_graph.models.dev_outcomes import DevOutcomeLog
from life_graph.services import night_shift
from life_graph.services.dev import keep_sample
from life_graph.services.dev.quality import trends
from life_graph.services.dev.tasks import get_dev_task, list_dev_tasks
from life_graph.services.skills import bench

if TYPE_CHECKING:
    from pathlib import Path

    from sqlalchemy.ext.asyncio import AsyncSession

    from life_graph.services.dev.automation.breaker import BreakerState
    from life_graph.services.dev.automation.settings import AutomationSettings
    from life_graph.services.sandbox_images import Runner

logger = logging.getLogger(__name__)

TASK_SCAN = 300


def _when(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


async def night_shift_facts(
    session: AsyncSession, tenant_id: str, since: datetime
) -> tuple[dict[str, int], list[dict[str, str]], dict[str, dict]]:
    """Counts, the failed tasks (``{id, title}``), and the scanned tasks by id."""
    rep = await night_shift.report(session, tenant_id, since)
    tasks = [
        t
        for t in await list_dev_tasks(session, tenant_id, limit=TASK_SCAN)
        if not night_shift.hidden(t)
    ]
    dismissed = 0
    for t in tasks:
        settled = night_shift._settled_at(t)
        if t.get("stage") == night_shift.DISMISSED and settled and settled >= since:
            dismissed += 1
    counts = {
        "merged": len(rep["merged"]),
        "waiting": len(rep["waiting"]),
        "failed_checks": night_shift.failed_checks(rep),
        "failed": len(rep["failed"]),
        "dismissed": dismissed,
        "no_changes": len(rep.get("no_changes") or []),
        "queued": int(rep["queued"]),
    }
    failed = [{"id": f["id"], "title": f["title"]} for f in rep["failed"]]
    return counts, failed, {t["id"]: t for t in tasks}


def question_facts(tasks: dict[str, dict]) -> list[dict[str, str]]:
    """Parked tasks that ask the owner one question (the triage gate), oldest first."""
    out = []
    for t in tasks.values():
        question = t.get("question") or {}
        if t.get("status") == "parked" and question.get("text"):
            out.append(
                {
                    "id": t["id"],
                    "title": night_shift.short_title(t.get("title")),
                    "question": str(question["text"]),
                    "asked_at": str(question.get("asked_at") or ""),
                }
            )
    return sorted(out, key=lambda q: q["asked_at"])


def breaker_facts(breakers: list[BreakerState], since: datetime) -> dict[str, Any]:
    tripped = 0
    for b in breakers:
        at = b.tripped_at or b.auto_paused_at
        if at and at >= since:
            tripped += 1
    return {"tripped": tripped, "open": [b.label or b.key for b in breakers if b.tripped]}


def task_outcome(task: dict | None) -> tuple[str, bool]:
    """(plain-English outcome, whether it is a real failure)."""
    if task is None:
        return "ran, but its task is gone", False
    status, stage = task.get("status"), task.get("stage")
    if stage == night_shift.NO_CHANGES and status == "completed":
        return "completed, no changes needed", False
    if stage == "merged":
        return "made a fix, merged", False
    if stage == night_shift.DISMISSED:
        return "failed (dismissed)", False
    if stage in night_shift.WAITING:
        return "made a change that waits for review", False
    if status == "failed":
        return "failed", True
    if status in ("queued", "running", "pending"):
        return "still running", False
    return f"{status or 'unknown'} ({stage or '-'})", False


async def health_check_facts(
    session: AsyncSession,
    tenant_id: str,
    doc: AutomationSettings,
    tasks: dict[str, dict],
    since: datetime,
) -> list[dict[str, Any]]:
    """Each scheduled job that ran in the window, with its task's outcome."""
    out: list[dict[str, Any]] = []
    for job in doc.schedules:
        ran = _when(job.last_run_at)
        if not ran or ran < since:
            continue
        task = tasks.get(job.last_task_id or "")
        if task is None and job.last_task_id:
            try:
                task = await get_dev_task(session, tenant_id, job.last_task_id)
            except Exception:  # noqa: BLE001 — reported as gone
                task = None
        outcome, bad = task_outcome(task)
        check = await _run_check(session, tenant_id, job.id, job.last_task_id)
        if check:
            status = str(check.get("status") or "")
            detail = str(check.get("detail") or "").strip()
            outcome = f"{outcome}; success check {status}" + (f": {detail}" if detail else "")
            bad = bad or status == "failed"
        out.append(
            {
                "name": job.name,
                "outcome": outcome,
                "bad": bad,
                "task_id": job.last_task_id,
                "ran_at": ran.isoformat(),
                **({"check": check} if check else {}),
            }
        )
    return out


async def _run_check(
    session: AsyncSession, tenant_id: str, job_id: str | None, task_id: str | None
) -> dict | None:
    """The success-check result of the job's run of *task_id* (automation/success_check.py)."""
    if not job_id or not task_id:
        return None
    try:
        job_uuid, task_uuid = uuid.UUID(job_id), uuid.UUID(task_id)
    except ValueError:
        return None
    return (
        await session.execute(
            select(DevScheduleRun.check_result)
            .where(
                DevScheduleRun.tenant_id == tenant_id,
                DevScheduleRun.schedule_id == job_uuid,
                DevScheduleRun.task_id == task_uuid,
                DevScheduleRun.check_result.isnot(None),
            )
            .order_by(DevScheduleRun.created_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()


async def project_paths(session: AsyncSession, tenant_id: str) -> list[str]:
    """The checkouts of the tenant's active projects (for the stale agent-PR sweep)."""
    rows = await session.execute(
        select(Project.path).where(Project.tenant_id == tenant_id, Project.is_active.is_(True))
    )
    return [str(p) for (p,) in rows.all() if p]


async def release_facts(runner: Runner, repo: Path, since: datetime) -> list[dict[str, str]]:
    """``prod-*`` tags created in the window (release_prod tags each release)."""
    res = await runner(
        [
            "git",
            "-C",
            str(repo),
            "for-each-ref",
            "--sort=-creatordate",
            "--format=%(refname:short)%09%(creatordate:iso-strict)%09%(contents:subject)",
            "refs/tags/prod-*",
        ],
        timeout=30,
    )
    if res.returncode != 0:
        logger.warning("morning report: could not list release tags")
        return []
    out: list[dict[str, str]] = []
    for line in res.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        at = _when(parts[1])
        if not at or at < since:
            continue
        label = parts[2] if len(parts) > 2 else ""
        label = label.removeprefix("Released: ").strip()
        out.append({"tag": parts[0], "at": at.isoformat(), "label": label[:200]})
    return out


async def keep_sample_facts(session: AsyncSession, tenant_id: str, now: datetime) -> dict:
    """Is a new keep-or-not sample due (or freshly drawn and unanswered)? Read-only."""
    latest = (
        await session.execute(
            select(func.max(DevOutcomeLog.keep_sampled_at)).where(
                DevOutcomeLog.tenant_id == tenant_id
            )
        )
    ).scalar_one_or_none()
    period = timedelta(days=keep_sample.PERIOD_DAYS)
    if latest is None or now - latest >= period:
        candidates = (
            await session.execute(
                select(func.count(func.distinct(DevOutcomeLog.task_id))).where(
                    DevOutcomeLog.tenant_id == tenant_id,
                    DevOutcomeLog.created_at >= now - period,
                    DevOutcomeLog.outcome.in_(keep_sample.KEEPABLE_OUTCOMES)
                    | (DevOutcomeLog.owner_decision == "merged"),
                    DevOutcomeLog.keep_sampled_at.is_(None),
                    DevOutcomeLog.keep.is_(None),
                )
            )
        ).scalar_one()
        n = min(int(candidates or 0), keep_sample.SAMPLE_SIZE)
        return {"due": n > 0, "unanswered": n}
    unanswered = (
        await session.execute(
            select(func.count()).where(
                DevOutcomeLog.tenant_id == tenant_id,
                DevOutcomeLog.keep_sampled_at == latest,
                DevOutcomeLog.keep.is_(None),
            )
        )
    ).scalar_one()
    fresh = now - latest < timedelta(hours=24)
    return {"due": bool(fresh and unanswered), "unanswered": int(unanswered or 0)}


async def quality_facts(session: AsyncSession, tenant_id: str) -> list[dict[str, Any]]:
    """Projects whose last nightly quality snapshot got worse (services/dev/quality/trends.py)."""
    return await trends.project_regressions(session, tenant_id)


async def skills_facts(session: AsyncSession, tenant_id: str, since: datetime) -> dict:
    """Skill status changes since *since* and the skills waiting for the owner's
    acknowledgement (services/skills/bench.py). Read-only."""
    return {
        "changes": await bench.recent_changes(session, tenant_id, since),
        "acks": await bench.waiting_acks(session, tenant_id),
    }


def local_coding_summary(rows: list[tuple[Any, ...]]) -> dict[str, int]:
    """``(final_driver, outcome, owner_decision, swap_waits)`` rows -> the counts (pure).

    ``landed``: landed or merged, on any rung. ``climbed``: finished on another
    driver than local (Claude). ``landed_locally``: landed without climbing.
    """
    out = {"started": 0, "landed": 0, "landed_locally": 0, "climbed": 0, "swap_waits": 0}
    for final_driver, outcome, decision, waits in rows:
        out["started"] += 1
        landed = outcome == "landed" or decision == "merged"
        climbed = bool(final_driver) and final_driver != "local"
        out["landed"] += int(landed)
        out["climbed"] += int(climbed)
        out["landed_locally"] += int(landed and not climbed)
        out["swap_waits"] += len(waits or [])
    return out


async def local_coding_facts(session: AsyncSession, tenant_id: str, since: datetime) -> dict:
    """Code tasks that started on the local driver since *since*. Read-only."""
    rows = (
        await session.execute(
            select(
                DevOutcomeLog.final_driver,
                DevOutcomeLog.outcome,
                DevOutcomeLog.owner_decision,
                DevOutcomeLog.properties["swap_waits"],
            ).where(
                DevOutcomeLog.tenant_id == tenant_id,
                DevOutcomeLog.created_at >= since,
                DevOutcomeLog.start_driver == "local",
                DevOutcomeLog.task_type.in_(tuple(escalation.CODE_TASK_TYPES)),
            )
        )
    ).all()
    return local_coding_summary([tuple(r) for r in rows])
