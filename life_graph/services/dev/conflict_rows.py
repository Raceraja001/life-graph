"""What a clash fix leaves on the task's row (docs/specs/pr-conflict-fix.md).

The task was finished before the fix started and its pull request is open, so a
fix that fails must not turn it into a failed task: :func:`close` puts the row
back as it was and records the outcome in ``properties.conflict_fix``, which
services/dev/pr_watch.py reads. ``properties.conflict_request`` stays on the row
until then, so a restart in the middle runs the fix again, never the task from
the start (:func:`recover`). Imported by services/dev/tasks.py, so not the other
way round.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.models.db import AgentTask, Approval
from life_graph.services.dev import task_events
from life_graph.services.llm import compute_router

if TYPE_CHECKING:
    import uuid

    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

QUEUE_MODE = "queue"
INTERRUPTIONS = 1


def pending(task: AgentTask) -> dict[str, Any] | None:
    """The clash fix this row is queued for or running, if any."""
    request = (getattr(task, "properties", None) or {}).get("conflict_request")
    return request if isinstance(request, dict) else None


def history(task: AgentTask, status: str, note: str) -> list:
    """The row's status history with one more entry."""
    entry = {"status": status, "at": datetime.now(UTC).isoformat(), "note": note[:500]}
    return [*(task.status_history or []), entry]


async def clear_note(session: AsyncSession, tenant_id: str, task_id: Any) -> None:
    """Take "Life Graph is fixing it" off the pending merge; the next look writes what is true."""
    rows = await session.scalars(
        select(Approval).where(
            Approval.tenant_id == tenant_id,
            Approval.source_ref == str(task_id),
            Approval.kind == "driver_merge",
            Approval.status == "pending",
        )
    )
    for appr in rows.all():
        if (appr.payload or {}).get("clash"):
            appr.payload = {k: v for k, v in appr.payload.items() if k != "clash"}


def _restore(task: AgentTask, props: dict[str, Any], prior: dict[str, Any]) -> None:
    for key in ("run_mode", "interactive", "start_now", "route", "routed_from"):
        if prior.get(key) is None:
            props.pop(key, None)
        else:
            props[key] = prior[key]
    task.assigned_agent = prior.get("assigned_agent") or task.assigned_agent


def close(task: AgentTask, outcome: dict[str, Any], result: dict[str, Any] | None = None) -> None:
    """End the fix on the row: the task is completed again, *outcome* is recorded.

    With *result* (a fix that landed) that becomes the task's result; without one
    the row gets back exactly what it had (AC-4.4).
    """
    props = dict(task.properties or {})
    request = props.pop("conflict_request", None) or {}
    prior = request.get("prior") or {}
    _restore(task, props, prior)
    for key in ("lease", "waiting", "checkpoints", "resume_action", "checkpoint"):
        props.pop(key, None)
    now = datetime.now(UTC)
    fixed = outcome.get("outcome") == "fixed"
    props["conflict_fix"] = {
        **outcome,
        "try": request.get("try"),
        "rounds": int(request.get("round") or 1),
        "at": now.isoformat(),
    }
    kept = props.get("continuation")
    if isinstance(kept, dict):
        props["conflict_fix"]["kept_base"] = kept.get("base_commit")  # for a declined fix
    if fixed and isinstance(kept, dict):
        if outcome.get("kept_moved"):
            props["continuation"] = {**kept, "base_commit": outcome.get("base")}
        else:
            # At the old commit it would drop the merge when it next lands.
            props["continuation"] = {k: v for k, v in kept.items() if k != "session_id"}
    task.properties = props
    task.status = "completed"
    task.error = None
    task.result = result if result is not None else (prior.get("result") or {})
    before = prior.get("completed_at")
    task.completed_at = now if fixed or not before else datetime.fromisoformat(before)
    note = "clash fixed; waiting for your approval" if fixed else (
        f"clash not fixed: {outcome.get('reason')}"
    )  # fmt: skip
    task.status_history = history(task, "completed", note[:300])


async def finish(
    session_factory: async_sessionmaker[AsyncSession],
    task_pk: uuid.UUID,
    error: str | None,
    result_data: dict[str, Any],
    *,
    models_exhausted: bool = False,
) -> None:
    """The runner's last step for a clash fix (instead of the usual status write)."""
    outcome = dict((result_data.get("metadata") or {}).get("conflict") or {})
    if not outcome:
        outcome = {"outcome": "failed", "reason": (error or "the run failed")[:300]}
    async with session_factory() as session:
        task = await session.get(AgentTask, task_pk, with_for_update=True)
        if task is None or not (task.properties or {}).get("conflict_request"):
            return
        if models_exhausted:
            # No free model answered: that is not a try (nor is a budget refusal).
            outcome["outcome"] = "waiting"
        close(task, outcome, result_data if outcome["outcome"] == "fixed" else None)
        tenant_id = task.tenant_id
        if outcome["outcome"] != "fixed":
            await clear_note(session, tenant_id, task_pk)
        await session.commit()
    if models_exhausted:
        await compute_router.cool_cloud_route()
    task_events.emit(
        tenant_id, str(task_pk), "status", "completed",
        data={"conflict_fix": outcome.get("outcome"), "reason": outcome.get("reason")},
        source="runner",
    )  # fmt: skip
    await task_events.flush()


def cancel(task: AgentTask) -> bool:
    """A cancelled fix leaves the finished task as it was; False when it is no fix."""
    if pending(task) is None:
        return False
    close(task, {"outcome": "cancelled", "reason": "it was stopped"})
    props = dict(task.properties)
    props.pop("cancel_requested_at", None)
    task.properties = props
    return True


def recover(task: AgentTask) -> bool:
    """After a restart: run the fix again, once. False when the row is no fix."""
    request = pending(task)
    if request is None:
        return False
    if (task.properties or {}).get("cancel_requested_at"):
        return cancel(task)
    done = int(request.get("interruptions") or 0)
    if done >= INTERRUPTIONS:
        close(task, {"outcome": "failed", "reason": "Life Graph was restarted during the fix"})
        return True
    props = {k: v for k, v in (task.properties or {}).items()
             if k not in ("checkpoints", "lease", "route")}  # fmt: skip
    if props.get("routed_from"):
        task.assigned_agent = props.pop("routed_from")
    props["conflict_request"] = {**request, "interruptions": done + 1}
    props["run_mode"] = QUEUE_MODE
    task.properties = props
    task.status = "queued"
    task.started_at = None
    task.status_history = history(task, "queued", "clash fix runs again after a restart")
    return True
