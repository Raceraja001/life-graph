"""Close "review task X" notices once task X is settled.

The dispatcher files an autonomy-queue entry (``approval_queue``) asking a
person to review a task when verification failed, could not run, or the
second opinion / a review stage dissented (drivers/dispatch_approvals.py:
``driver_verification_failed``, ``driver_verification_unavailable``,
``driver_second_opinion_dissent``; ``action_command = "review task <id>"``).
Nothing closed them when the task was later decided some other way, so they
piled up: on 2026-11-30, 28 had to be denied by hand.

:func:`sweep` finds pending notices whose task reached a terminal decision --
merged, landed, rejected (PR declined or closed), dismissed, cancelled, or
finished with no changes -- and marks them obsolete through
:meth:`ApprovalService.close_obsolete` (``stale``, ``resolved_by="system"``,
note ``task resolved: <outcome>``). It never approves anything. It runs every
five minutes with the approval-timeout check (workers/tasks.py), right after an
owner dismisses a task, and its first pass after a deploy is the one-off sweep
of notices already stale.
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from sqlalchemy import select

from life_graph.autonomy.models import ApprovalQueueEntry
from life_graph.models.db import AgentTask
from life_graph.runtime import get_approval_service

# A cycle: tasks.py calls close_for_task. Only attributes are read, at call time.
from life_graph.services.dev import tasks as dev_tasks

logger = logging.getLogger(__name__)

REVIEW_ACTIONS = (
    "driver_verification_failed",
    "driver_verification_unavailable",
    "driver_second_opinion_dissent",
)
COMMAND_PREFIX = "review task "
#: Task stage (services/dev/tasks.py ``_stage``) -> the outcome named in the note.
TERMINAL_OUTCOMES = {
    "merged": "merged",
    "landed": "landed",
    "pr_rejected": "rejected",
    "closed": "rejected",
    "dismissed": "dismissed",  # dev_tasks.DISMISSED
    "cancelled": "cancelled",
    "no_changes": "no_changes",  # dev_tasks.NO_CHANGES
}
MAX_SWEEP = 500


def note_for(outcome: str) -> str:
    return f"task resolved: {outcome}"


def task_ref(command: str | None) -> str | None:
    """The task id in ``review task <id>``, or None."""
    text = (command or "").strip()
    if not text.startswith(COMMAND_PREFIX):
        return None
    try:
        return str(uuid.UUID(text[len(COMMAND_PREFIX) :].strip()))
    except ValueError:
        return None


def terminal_outcome(task: Any, approvals: list[Any]) -> str | None:
    """The outcome when *task* is settled, else None (still open or failed)."""
    if task.status == "cancelled":
        # Checked first: a cancelled run can still carry an earlier needs_human,
        # which _stage would report as needs_review.
        return "cancelled"
    return TERMINAL_OUTCOMES.get(dev_tasks._stage(task, approvals))


async def find_obsolete(
    session: Any, *, tenant_id: str | None = None, task_id: str | None = None
) -> list[tuple[str, str, str]]:
    """``(tenant_id, entry_id, note)`` for each pending notice whose task is settled.

    Cross-tenant when *tenant_id* is None (a system cron, like
    ``ApprovalService.expire_stale``); every task lookup is still per tenant.
    """
    query = select(
        ApprovalQueueEntry.id, ApprovalQueueEntry.tenant_id, ApprovalQueueEntry.action_command
    ).where(
        ApprovalQueueEntry.status == "pending",
        ApprovalQueueEntry.action_name.in_(REVIEW_ACTIONS),
    )
    if tenant_id is not None:
        query = query.where(ApprovalQueueEntry.tenant_id == tenant_id)
    if task_id is not None:
        query = query.where(ApprovalQueueEntry.action_command == f"{COMMAND_PREFIX}{task_id}")
    entries = (await session.execute(query.limit(MAX_SWEEP))).all()

    by_tenant: dict[str, list[tuple[str, str]]] = {}
    for entry_id, tid, command in entries:
        ref = task_ref(command)
        if ref:
            by_tenant.setdefault(str(tid), []).append((str(entry_id), ref))

    out: list[tuple[str, str, str]] = []
    for tid, pairs in by_tenant.items():
        refs = sorted({ref for _, ref in pairs})
        tasks = (
            (
                await session.execute(
                    select(AgentTask).where(
                        AgentTask.tenant_id == tid,
                        AgentTask.id.in_([uuid.UUID(r) for r in refs]),
                    )
                )
            )
            .scalars()
            .all()
        )
        approvals = await dev_tasks._approvals_by_task(session, tid, refs)
        outcomes = {str(t.id): terminal_outcome(t, approvals.get(str(t.id), [])) for t in tasks}
        for entry_id, ref in pairs:
            outcome = outcomes.get(ref)
            if outcome:
                out.append((tid, entry_id, note_for(outcome)))
    return out


async def sweep(
    session_factory: Any,
    approval_service: Any,
    *,
    tenant_id: str | None = None,
    task_id: str | None = None,
) -> int:
    """Close the pending review notices of settled tasks. Returns how many."""
    async with session_factory() as session:
        closures = await find_obsolete(session, tenant_id=tenant_id, task_id=task_id)
    if not closures:
        return 0
    count = await approval_service.close_obsolete(closures)
    logger.info("Closed %d review notice(s) of settled tasks", count)
    return count


async def close_for_task(session_factory: Any, tenant_id: str, task_id: str) -> int:
    """:func:`sweep` for one task, best-effort (never fails the caller)."""
    try:
        return await sweep(
            session_factory, get_approval_service(), tenant_id=tenant_id, task_id=task_id
        )
    except Exception:
        logger.warning("Could not close the review notices of task %s", task_id, exc_info=True)
        return 0
