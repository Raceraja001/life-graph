"""One landing at a time in a hands-free project (docs/specs/hands-free-projects.md, AC-13).

Every merge makes the project's other open pull requests out of date: each is then
combined with the new code and checked all over again. On 2026-12-24 six small fixes
queued together landed about 15 minutes apart for that reason. So the next new task
waits, for a short while at most, until the change before it has merged.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from sqlalchemy import ColumnElement, or_, select, update

from life_graph.config import settings
from life_graph.models.db import AgentTask, Approval
from life_graph.services.dev import hands_free

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

# Longer than a CI run. A merge still open after this holds nobody up.
MAX_HOLD = timedelta(minutes=15)
REASON = "the change before it is merging first"


def _on_its_way(payload: dict) -> bool:
    """Whether this pending merge can still go through without a person."""
    if payload.get("auto_merge") is not True or not hands_free.on(payload.get("project_id")):
        return False
    note = (payload.get("autonomy") or {}).get("policy_note")
    if note and note != f"needs review: {hands_free.STALE}":
        return False
    return (payload.get("clash") or {}).get("state") != "needs_you"


async def landing_projects(session: AsyncSession) -> list[uuid.UUID]:
    """Hands-free projects, of every tenant, with a change about to merge by itself."""
    if not settings.driver_hands_free_projects.strip():
        return []
    rows = (
        await session.execute(
            select(Approval.payload).where(
                Approval.kind == "driver_merge",
                Approval.status == "pending",
                Approval.created_at >= datetime.now(UTC) - MAX_HOLD,
            )
        )
    ).scalars()
    return sorted({uuid.UUID(str(p["project_id"])) for p in rows.all() if p and _on_its_way(p)})


def may_start(projects: list[uuid.UUID]) -> ColumnElement[bool]:
    """Not a new task of *projects*. Follow-up rounds and rechecks, which finish a
    change that is already open, never wait for it."""
    return or_(
        AgentTask.project_id.is_(None),
        AgentTask.project_id.notin_(projects),
        AgentTask.properties["continuation"].astext.is_not(None),
        AgentTask.properties["conflict_request"].astext.is_not(None),
    )


async def show_wait(session: AsyncSession, projects: list[uuid.UUID]) -> None:
    """Say on the held tasks why they wait, once."""
    waiting = {"waiting": {"reason": REASON, "since": datetime.now(UTC).isoformat()}}
    await session.execute(
        update(AgentTask)
        .where(
            AgentTask.status == "queued",
            AgentTask.properties["kind"].astext == "dev_task",
            AgentTask.properties["waiting"].astext.is_(None),
            ~may_start(projects),
        )
        .values(properties=AgentTask.properties.concat(waiting))
        .execution_options(synchronize_session=False)
    )
