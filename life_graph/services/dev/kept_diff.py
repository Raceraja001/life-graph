"""The final diff of a dev task that did not land, kept for review.

A task's worktree is removed when its dispatch ends, and GET
``/kernel/drivers/tasks/{id}/diff`` used to read only a *landed* change (from
the task's ``driver_pr`` approval). So the change of a task that failed its
checks, or stopped needing review, was gone with the worktree: race-app task
8bf5d199 (2026-12-01) failed on a verifier bug and its diff could not be
recovered. :func:`keep` stores that final diff as the task's artifact
(``dev_task_artifacts``, kind ``diff``; one per task, the latest wins) and
:func:`kept` serves it when there is no landed change.

Tenant-scoped; best-effort: keeping a diff never fails a dispatch.
"""

from __future__ import annotations

import hashlib
import logging
import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import delete, select

from life_graph.models.db import DevTaskArtifact
from life_graph.services.notifications.decision_hash import diff_hash
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

KIND = "diff"
#: Larger diffs are cut (and say so); the landed view caps its text at 200k chars.
MAX_BYTES = 2_000_000


def changed_files(diff_text: str) -> list[str]:
    """The paths a unified git diff touches (``diff --git a/x b/x`` lines)."""
    files = []
    for line in diff_text.splitlines():
        if line.startswith("diff --git a/"):
            end = line.find(" b/", 13)
            if end != -1:
                files.append(line[13:end])
    return files


async def keep(
    tenant_id: str, task_id: str, diff_text: str, *, base_commit: str | None = None
) -> bool:
    """Store *diff_text* as the task's kept diff, replacing an older one.

    Returns whether it was stored. An empty diff stores nothing (and keeps
    what an earlier attempt left).
    """
    if not tenant_id or not task_id or not diff_text.strip():
        return False
    raw = diff_text.encode()
    truncated = len(raw) > MAX_BYTES
    if truncated:
        raw = raw[:MAX_BYTES]
    try:
        async with async_session() as session:
            await session.execute(
                delete(DevTaskArtifact).where(
                    DevTaskArtifact.tenant_id == tenant_id,
                    DevTaskArtifact.task_id == str(task_id),
                    DevTaskArtifact.kind == KIND,
                )
            )
            session.add(
                DevTaskArtifact(
                    id=uuid.uuid4(),
                    tenant_id=tenant_id,
                    task_id=str(task_id),
                    kind=KIND,
                    # phase: whether the text was cut; route: the commit it applies to.
                    phase="truncated" if truncated else "final",
                    route=(base_commit or "")[:100],
                    width=0,
                    scheme="",
                    content_type="text/x-diff",
                    data=raw,
                    size_bytes=len(raw),
                    sha256=hashlib.sha256(diff_text.encode()).hexdigest(),
                )
            )
            await session.commit()
        return True
    except Exception:  # noqa: BLE001 — a review aid, never a reason to fail the task
        logger.warning("Could not keep the final diff of task %s", task_id, exc_info=True)
        return False


async def kept(
    session: AsyncSession, tenant_id: str, task_id: str, *, max_chars: int
) -> dict[str, Any] | None:
    """The kept diff in the shape of the landed view (services/dev/tasks.task_diff),
    with ``landed: False``; None when the task kept none."""
    row = (
        await session.execute(
            select(DevTaskArtifact)
            .where(
                DevTaskArtifact.tenant_id == tenant_id,
                DevTaskArtifact.task_id == str(task_id),
                DevTaskArtifact.kind == KIND,
            )
            .order_by(DevTaskArtifact.created_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if row is None:
        return None
    text = bytes(row.data).decode(errors="replace")
    files = changed_files(text)
    truncated = row.phase == "truncated" or len(text) > max_chars
    return {
        "task_id": task_id,
        "branch": None,
        "base_commit": row.route or None,
        "head_commit": None,
        "files": files,
        "diff": text[:max_chars],
        "truncated": truncated,
        # Of the stored text, as the landed view hashes its full diff.
        "diff_hash": diff_hash(text) if text else None,
        "landed": False,
        "kept_at": row.created_at.isoformat() if row.created_at else None,
    }
