"""The owner's decision on a ``ui_mockup`` approval (services/approvals.py ``_apply``).

Runs inside the approval's own transaction, on the task row it names:

* approve -> ``ui_mockup.state = approved`` and the parked task goes back on the queue
  (front of it); its next run builds from the approved mockup (drivers/mockup_step.py);
* first reject (a reason is required: services/approvals.REASON_REQUIRED_KINDS) ->
  ``revise`` with the reason; the task is queued again and makes one new mockup;
* a reject after that revision -> ``dismissed``: the task leaves the park and ends
  ``cancelled`` with ``properties.dismissed`` (its stage reads "dismissed"), and the
  outcome log records the owner's dismissal.

Only the owner reaches this (services/approvals.OWNER_ONLY_KINDS refuses delegates first).
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.models.db import AgentTask
from life_graph.services.dev import outcome_log, task_events, ui_mockup

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from life_graph.models.db import Approval

logger = logging.getLogger(__name__)


def reason_of(note: str | None) -> str:
    """The person's own words in a resolution note, without the client's claimed-name line."""
    lines = [ln for ln in (note or "").splitlines() if not ln.startswith("(client said: ")]
    return "\n".join(lines).strip()[:1000]


async def apply_decision(
    session: AsyncSession, tenant_id: str, appr: Approval, approve: bool
) -> dict[str, Any] | None:
    """Apply the decision to the task; the new ``ui_mockup`` state, or None (no task)."""
    from life_graph.services.dev import tasks as dev_tasks

    payload = appr.payload or {}
    try:
        pk = uuid.UUID(str(payload.get("task_id")))
    except (TypeError, ValueError):
        return None
    task = (
        await session.execute(
            select(AgentTask)
            .where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id)
            .with_for_update()
        )
    ).scalar_one_or_none()
    if task is None:
        return None
    now = datetime.now(UTC)
    props = dict(task.properties or {})
    state = dict(props.get("ui_mockup") or {})
    if state.get("approval_id") not in (None, str(appr.id)):
        # A newer mockup replaced the one this approval showed: leave the task alone.
        logger.info("ui_mockup %s is not the task's current mockup; task unchanged", appr.id)
        return None
    revision = int(payload.get("revision") or 0)
    reason = reason_of(appr.resolution_note)
    parked = task.status == dev_tasks.PARKED
    if approve:
        state.update({"state": ui_mockup.APPROVED, "approved_at": now.isoformat()})
        note, event = "mockup approved by the owner", "mockup approved: building it"
    elif revision < ui_mockup.MAX_REVISIONS:
        state.update(
            {
                "state": ui_mockup.REVISE,
                "reason": reason,
                "reasons": [*(state.get("reasons") or []), reason],
                "revision": revision + 1,
            }
        )
        note, event = "mockup rejected: making one revision", f"mockup rejected: {reason}"
    else:
        state.update(
            {
                "state": ui_mockup.DISMISSED,
                "reason": reason,
                "reasons": [*(state.get("reasons") or []), reason],
            }
        )
        note, event = "mockup rejected twice: task dismissed", f"mockup rejected again: {reason}"
    state["approval_id"] = str(appr.id)
    props["ui_mockup"] = state
    task.properties = props
    if state["state"] == ui_mockup.DISMISSED:
        record = {"by": appr.resolved_by, "decided_by": "owner", "at": now.isoformat(),
                  "note": f"mockup rejected twice: {reason}"}  # fmt: skip
        props.pop("park", None)
        task.properties = {**props, "dismissed": record}
        if task.status in dev_tasks.OPEN_STATUSES:
            task.status = "cancelled"
            task.completed_at = now
        task.status_history = dev_tasks._history(task, task.status, note)
        await outcome_log.record_decision(
            session, tenant_id, str(task.id), "dismissed", decided_by="owner", note=reason
        )
    elif parked:
        dev_tasks._unpark(task, note, now=now, start_now=True)
    task_events.emit(
        tenant_id, str(task.id), "mockup", event,
        data={"state": state["state"], "revision": state.get("revision", 0)}, source="approvals",
    )  # fmt: skip
    done = f"Task {task.id}: {note}"
    appr.resolution_note = f"{appr.resolution_note} | {done}" if appr.resolution_note else done
    return state
