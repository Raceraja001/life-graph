"""The owner's card for a change that failed its checks.

The dispatcher files "review task X" in the autonomy queue when an agent gave
up (drivers/dispatch_approvals.py ``driver_verification_failed``). As a
permission card it offered "Allow once", which only closed the notice: nothing
was merged or tried again. Here it is a question about the task instead, with
answers that do something: try again (the task continues in its own session,
with the owner's words as feedback) or drop it (the task is dismissed, which
also closes the notice).

"Try again" is offered only while the agent's session and worktree still
exist; services/dev/continuation.py has the final word.
"""

from __future__ import annotations

import re
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.autonomy.models import ApprovalQueueEntry
from life_graph.models.db import AgentTask
from life_graph.runtime import get_approval_service
from life_graph.services.dev import review_notices, task_events
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.continuation import continue_task
from life_graph.services.night_shift import short_title

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

ACTION = "driver_verification_failed"
RETRY, DROP = "retry", "drop"
RETRY_TEXT = "Your change failed its checks. Find out why, fix it and run them again."
#: Verifier names (drivers/verifiers) in the owner's words; others are shown with spaces.
CHECK_WORDS = {
    "tests_pass": "the tests",
    "diff_coverage": "the check that new code is tested",
    "change_explained": "the check that the change is explained",
    "lint": "the code style check",
    "typecheck": "the type check",
}


def failed_checks(detail: str | None) -> list[str]:
    """The checks named in the notice's "Failures: a, b. Also not run: c"."""
    found = re.search(r"Failures: ([^.]+)", detail or "")
    names = [n.strip() for n in found.group(1).split(",")] if found else []
    return [CHECK_WORDS.get(n, n.replace("_", " ")) for n in names if n]


def can_retry(task: Any) -> bool:
    record = (task.properties or {}).get("continuation")
    if task.status not in ("completed", "failed", "timeout") or not isinstance(record, dict):
        return False
    worktree = record.get("worktree")
    return bool(record.get("session_id") and worktree and Path(str(worktree)).is_dir())


def text_for(entry: Any, *, retry: bool) -> str:
    names = failed_checks(entry.trigger_detail)
    what = " and ".join(names) if names else "its checks"
    text = f"The agent's change did not pass {what}, and it gave up. Nothing was merged."
    if not retry:
        text += " Its workspace is gone, so it can only be dropped or started as a new task."
    return text


def options(*, retry: bool) -> list[dict[str, str]]:
    drop = {"id": DROP, "label": "Drop it"}
    return [{"id": RETRY, "label": "Try again"}, drop] if retry else [drop]


async def tasks_of(session: AsyncSession, tenant_id: str, entries: list[Any]) -> dict[str, Any]:
    """The dev task behind each failed-change notice, by entry id."""
    refs = {
        str(e.id): review_notices.task_ref(e.action_command)
        for e in entries
        if e.action_name == ACTION
    }
    ids = {uuid.UUID(r) for r in refs.values() if r}
    if not ids:
        return {}
    rows = (
        await session.execute(
            select(AgentTask).where(AgentTask.tenant_id == tenant_id, AgentTask.id.in_(ids))
        )
    ).scalars()
    by_id = {str(t.id): t for t in rows}
    return {entry: by_id[ref] for entry, ref in refs.items() if ref in by_id}


def card(entry: Any, task: Any) -> dict[str, Any]:
    """The fields of the card (services/dev/questions.py ``_item``)."""
    retry = can_retry(task)
    return {
        "id": f"failed:{entry.id}",
        "kind": "question",
        "asked_by": None,
        "title": f"Failed its checks: {short_title(task.title)}"[:200],
        "text": text_for(entry, retry=retry),
        "options": options(retry=retry),
        "allows_text": retry,
        "task_id": str(task.id),
        "asked_at": entry.created_at.isoformat() if entry.created_at else None,
    }


class NotPossibleError(Exception):
    """The answer cannot be carried out; the message is for the owner."""


async def answer(
    session_factory: Any,
    tenant_id: str,
    entry_id: str,
    *,
    option: str | None,
    text: str | None,
    by: str,
    decided_by: str,
) -> dict[str, Any]:
    """Try the task again or drop it. Raises ``LookupError`` / :class:`NotPossibleError`,
    or continuation's ``ContinueError``."""
    async with session_factory() as session:
        entry = (
            await session.execute(
                select(ApprovalQueueEntry).where(
                    ApprovalQueueEntry.id == entry_id,
                    ApprovalQueueEntry.tenant_id == tenant_id,
                    ApprovalQueueEntry.action_name == ACTION,
                    ApprovalQueueEntry.status == "pending",
                )
            )
        ).scalar_one_or_none()
        task_id = review_notices.task_ref(entry.action_command) if entry else None
    if task_id is None:
        raise LookupError(entry_id)
    if option == DROP:
        state = await dev_tasks.dismiss_task(
            session_factory, tenant_id, task_id,
            by=by, note=text or "dropped after failing its checks", decided_by=decided_by,
        )  # fmt: skip
        if state is None:
            raise LookupError(task_id)
        if not state.get("dismissed"):
            raise NotPossibleError(str(state.get("reason") or "This task cannot be dropped"))
        return {"outcome": "dismissed", "task_id": task_id}
    await continue_task(
        session_factory, tenant_id, task_id, text or RETRY_TEXT, reason="owner_answer"
    )
    # A new failure files a new notice, so this one is done.
    await get_approval_service().close_obsolete([(tenant_id, entry_id, "task tried again")])
    task_events.emit(
        tenant_id, task_id, "question", "owner asked to try again",
        data={"outcome": "continued", "decided_by": decided_by,
              "at": datetime.now(UTC).isoformat()},
        source="api",
    )  # fmt: skip
    return {"outcome": "continued", "task_id": task_id}
