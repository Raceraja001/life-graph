"""When a clash fix runs, and what is written down about it.

docs/specs/pr-conflict-fix.md. services/dev/pr_watch.py finds an open pull
request that clashes with newer code and calls :func:`request_fix`: the task
goes back on the queue, unattended, with ``properties.conflict_request``. The
runner then calls :meth:`TaskDispatcher.conflict_dispatch`, and
services/dev/conflict_rows.py writes down how it ended.
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.config import settings
from life_graph.drivers.branch_merge import SHA_RE, MergeError, fetch_base, undo
from life_graph.models.db import AgentTask, Approval
from life_graph.services.dev import hands_free, task_events
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.github_pr import _BRANCH_RE, _PR_URL_RE
from life_graph.services.dev.github_pr import _git as github_git
from life_graph.services.dev.runner import notify_runner

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

FIXING = "Clashes with newer code. Life Graph is fixing it."
RECHECKING = "Newer code landed. Life Graph checks this again together with it."


def enabled_for(task: AgentTask) -> bool:
    """Whether a clash on this task's pull request is fixed by itself."""
    if not settings.driver_conflict_fix_enabled:
        return False
    if hands_free.on(task.project_id):
        return True  # nothing merges there on code it was not checked with
    names = {
        n.strip().lower() for n in settings.driver_conflict_fix_projects.split(",") if n.strip()
    }
    name = str((task.properties or {}).get("project_name") or "").strip().lower()
    return not names or name in names


async def newest_base(payload: dict[str, Any]) -> str:
    """The newest commit of the pull request's base branch. Raises MergeError."""
    repo, base = payload.get("repo_path"), payload.get("base_branch")
    if not repo or not base:
        raise MergeError("the project's folder or base branch is not known")
    return await fetch_base(repo, base, github_git)


def _was_free(payload: dict[str, Any]) -> bool:
    """Whether this pull request could merge by itself; False: a person was to decide.

    A reviewer who objected to it is not asked again until one says yes.
    """
    said = str((payload.get("change") or {}).get("second_opinion") or "second opinion: ok")
    return bool(payload.get("auto_merge")) and said.startswith("second opinion: ok")


def _request(task: AgentTask, payload: dict[str, Any], attempt: int) -> dict[str, Any]:
    props = task.properties or {}
    kept = props.get("continuation") or {}
    url = str(payload.get("pr_url") or "")
    match = _PR_URL_RE.match(url)
    return {
        "branch": payload["branch"],
        "head": payload["head_commit"],
        "base_branch": payload.get("base_branch"),
        "pr_url": url,
        "pr_number": match.group(1) if match else None,
        "try": attempt,
        "round": int((props.get("conflict_fix") or {}).get("rounds") or 0) + 1,
        "kept_worktree": kept.get("worktree"),
        "auto_merge": _was_free(payload),
        "requested_at": datetime.now(UTC).isoformat(),
        # What finish() puts back.
        "prior": {
            "result": task.result or {},
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "assigned_agent": task.assigned_agent,
            "run_mode": props.get("run_mode"),
            "interactive": props.get("interactive"),
            "start_now": props.get("start_now"),
            "route": props.get("route"),
            "routed_from": props.get("routed_from"),
        },
    }


async def request_fix(
    session: AsyncSession, task: AgentTask, payload: dict[str, Any], attempt: int
) -> str | None:
    """Queue the clash fix of *task* in the caller's transaction; why not, or None."""
    if not (_BRANCH_RE.match(str(payload.get("branch") or ""))
            and SHA_RE.match(str(payload.get("head_commit") or ""))):  # fmt: skip
        return "the task's branch or verified commit is not known"
    locked = (
        await session.execute(
            select(AgentTask)
            .where(AgentTask.id == task.id, AgentTask.tenant_id == task.tenant_id)
            .with_for_update()
        )
    ).scalar_one_or_none()
    if locked is None or locked.status != "completed":
        return "the task is busy"
    props = dict(locked.properties or {})
    props["conflict_request"] = _request(locked, payload, attempt)
    # Unattended: the router, the budget and the kill switch apply (AC-4.3), and
    # it is routed afresh from the persona the task was written for.
    for key in ("start_now", "route", "waiting", "interrupt_requeues", "cloud_requeues",
                "checkpoints", "claude_waits"):  # fmt: skip
        props.pop(key, None)
    if props.get("routed_from"):
        locked.assigned_agent = props.pop("routed_from")
    props.update(interactive=False, run_mode=dev_tasks.QUEUE_MODE)
    locked.properties = props
    locked.status = "queued"
    locked.error = None
    locked.started_at = None
    locked.completed_at = None
    locked.status_history = dev_tasks._history(locked, "queued", "fixing a clash with newer code")
    return None


async def announce(tenant_id: str, task_id: str, attempt: int) -> None:
    """After the commit of :func:`request_fix`: the timeline and the runner."""
    task_events.emit(
        tenant_id, task_id, "status", "queued", data={"conflict_fix": True, "try": attempt},
        source="pr_watch",
    )  # fmt: skip
    await notify_runner()


def show_on_merge(approvals: list[Approval], state: str | None, text: str | None = None) -> None:
    """Say on the pending "Merge PR" approval that it clashes (AC-5.1); None clears it."""
    for appr in approvals:
        if appr.kind != "driver_merge" or appr.status != "pending":
            continue
        payload = {k: v for k, v in (appr.payload or {}).items() if k != "clash"}
        if state is not None:
            payload["clash"] = {"state": state, "text": (text or FIXING)[:400]}
        if payload != (appr.payload or {}):
            appr.payload = payload


async def declined(session: AsyncSession, appr: Approval) -> None:
    """The owner rejected "Update PR #n": nothing of the fix may ride along later.

    The branch and a kept worktree go back to the pull request's own commit. A
    kept worktree that cannot is not continued from any more. Never raises: a
    rejection always goes through.
    """
    payload = appr.payload or {}
    if (payload.get("continuation") or {}).get("kind") != "conflict_fix":
        return
    task = await session.get(AgentTask, uuid.UUID(str(appr.source_ref)))
    if task is not None and task.tenant_id != appr.tenant_id:
        return
    props = dict((task.properties if task is not None else None) or {})
    kept = props.get("continuation")
    moved = isinstance(kept, dict) and bool((props.get("conflict_fix") or {}).get("kept_moved"))
    back = False
    try:
        back = await undo(
            payload["repo_path"], payload["branch"], payload["head_commit"],
            Path(kept["worktree"]) if moved and kept.get("worktree") else None,
        )  # fmt: skip
    except (MergeError, KeyError, OSError) as exc:
        logger.warning("Could not take back the clash fix of %s: %s", payload.get("task_id"), exc)
    if not moved:
        return
    if back:
        kept = {**kept, "base_commit": (props["conflict_fix"]).get("kept_base")}
    else:
        kept = {k: v for k, v in kept.items() if k != "session_id"}
    task.properties = {**props, "continuation": kept}
