"""Release rows, the ``product_release`` approval, and the owner's actions.

Preview: ``queued`` -> ``building`` -> ``ready`` | ``failed`` -> ``removed``.

Production: ``queued`` -> ``building`` (built and tried out on its own) -> ``pending`` (the
owner's tap) -> ``approved`` -> ``deploying`` -> ``live`` -> ``previous``. Or it ends as
``failed``, ``declined``, ``superseded`` (a newer commit was proposed first) or
``rolled_back``. Going back is a new row running an earlier row's image.

Only the owner approves, declines, rolls back or retries a production release
(services/approvals.OWNER_ONLY_KINDS, api/product_releases.py).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select

from life_graph.config import settings
from life_graph.models.db import Approval, ProductRelease
from life_graph.services.dev.deploy import router

if TYPE_CHECKING:
    from collections.abc import Iterable

    from sqlalchemy.ext.asyncio import AsyncSession

KIND = "product_release"
SOURCE = "product_deploy"
PREVIEW, PRODUCTION = "preview", "production"
#: Still moving: the page polls, and nothing else is started for the product.
BUSY = ("queued", "building", "approved", "deploying")
RETRYABLE = ("failed", "declined", "rolled_back")
DATA_NOTE = (
    "A later release changed the database, and that cannot be undone here. Going back runs the "
    "old version on today's data: nothing is deleted, but the old version may not work with it. "
    "If its check fails, the current version stays live."
)


class ReleaseStateError(Exception):
    """The request does not fit the release's state (HTTP 409)."""


async def lock(session: AsyncSession, project_id: uuid.UUID) -> None:
    """One release decision per product at a time, until the transaction ends."""
    key = func.hashtextextended(f"{SOURCE}:{project_id}", 0)
    await session.execute(select(func.pg_advisory_xact_lock(key)))


async def rows(
    session: AsyncSession,
    tenant_id: str,
    project_id: uuid.UUID,
    *,
    kind: str | None = None,
    statuses: Iterable[str] | None = None,
    limit: int | None = None,
) -> list[ProductRelease]:
    """A product's releases, newest first."""
    q = select(ProductRelease).where(
        ProductRelease.tenant_id == tenant_id, ProductRelease.project_id == project_id
    )
    if kind:
        q = q.where(ProductRelease.kind == kind)
    if statuses is not None:
        q = q.where(ProductRelease.status.in_(list(statuses)))
    q = q.order_by(ProductRelease.created_at.desc()).limit(limit)
    return list((await session.execute(q)).scalars().all())


def rollback_target(production: list[ProductRelease]) -> ProductRelease | None:
    """The newest earlier version that worked and whose image is kept."""
    live = next((r for r in production if r.status == "live"), None)
    if live is None:
        return None
    old = [r for r in production
           if r.status == "previous" and r.image and r.live_at and r.commit != live.commit]  # fmt: skip
    return max(old, key=lambda r: r.live_at, default=None)


def data_changed_since(production: list[ProductRelease], target: ProductRelease) -> bool:
    """Did any release after *target* went live migrate the database?"""
    return any(
        r.live_at and target.live_at and r.live_at > target.live_at and r.details.get("migrated")
        for r in production
    )


async def supersede(session: AsyncSession, row: ProductRelease, why: str) -> bool:
    """Close a proposal nobody decided (uncommitted). False when the owner just decided it.

    Locks the approval before the release, as the owner's decision does.
    """
    now = datetime.now(UTC)
    if row.approval_id:
        appr = await session.get(Approval, row.approval_id, with_for_update=True)
        if appr is not None:
            if appr.status != "pending":
                return False
            appr.status, appr.resolved_at = "rejected", now
            appr.resolved_by, appr.resolution_note = "auto: superseded", why
    row.status, row.reason, row.ended_at = "superseded", why, now
    return True


async def file_approval(
    session: AsyncSession, row: ProductRelease, project_name: str, *, first: bool, migrates: bool
) -> Approval:
    """Ask the owner to release *row* (uncommitted)."""
    lines = [f"{row.title} ({row.commit[:7]})", "Built and checked. It goes live when you tap."]
    if first:
        lines.append("This is the first production release.")
    if migrates:
        lines.append(
            "It changes the database. The data is backed up first, and restored if the release "
            "fails. The product pauses for a moment."
        )
    appr = Approval(
        tenant_id=row.tenant_id,
        kind=KIND,
        title=f"Release {project_name} to production",
        detail="\n".join(lines),
        source=SOURCE,
        source_ref=str(row.id),
        payload={
            "release_id": str(row.id), "project_id": str(row.project_id),
            "project_name": project_name, "commit": row.commit, "subject": row.title,
            "first": first, "migrates": migrates, "owner_only": True,
        },
    )  # fmt: skip
    session.add(appr)
    await session.flush()
    row.status, row.approval_id = "pending", appr.id
    return appr


async def apply_decision(
    session: AsyncSession, tenant_id: str, appr: Approval, approve: bool
) -> None:
    """The owner's decision, in its transaction: the runner does the work."""
    row = await session.get(ProductRelease, uuid.UUID(str(appr.source_ref)), with_for_update=True)
    if row is None or row.tenant_id != tenant_id or row.status != "pending":
        raise ReleaseStateError("This release is no longer waiting for a decision.")
    if approve:
        row.status = "approved"
        row.details = {**row.details, "approved_at": datetime.now(UTC).isoformat()}
    else:
        row.status, row.ended_at = "declined", datetime.now(UTC)
        row.reason = appr.resolution_note or "Not released."


def _again(row: ProductRelease, **changes: Any) -> ProductRelease:
    """A fresh queued row for the same commit."""
    keep = ("tenant_id", "project_id", "kind", "commit", "ref", "title", "pr_number")
    return ProductRelease(**{"status": "queued", "details": {},
                             **{k: getattr(row, k) for k in keep}, **changes})  # fmt: skip


async def act(
    session: AsyncSession,
    tenant_id: str,
    project_id: uuid.UUID,
    release_id: uuid.UUID,
    action: str,
    *,
    confirm_data: bool = False,
) -> ProductRelease:
    """``rollback`` to, ``retry`` or ``remove`` a release (the caller commits).

    Raises LookupError, or :class:`ReleaseStateError` when the state does not allow it.
    """
    await lock(session, project_id)
    row = await session.get(ProductRelease, release_id, with_for_update=True)
    if row is None or row.tenant_id != tenant_id or row.project_id != project_id:
        raise LookupError(str(release_id))
    if action == "remove":
        if row.kind != PREVIEW or row.status not in ("ready", "failed", "queued"):
            raise ReleaseStateError("Only a preview can be removed.")
        # The runner takes the container away; "removed" rows get no route.
        row.status, row.reason, row.ended_at = "removed", "Removed by you.", datetime.now(UTC)
        return row
    production = await rows(session, tenant_id, project_id, kind=PRODUCTION)
    if action == "retry" and row.kind == PREVIEW:
        same = await rows(session, tenant_id, project_id, kind=PREVIEW)
        if row.status not in ("failed", "removed") or any(
            r.ref == row.ref and r.status in (*BUSY, "ready") for r in same
        ):
            raise ReleaseStateError("This preview is already running or being built.")
        if row.details.get("closed"):
            raise ReleaseStateError("Its branch was merged or closed.")
        new = _again(row)
    elif any(r.status in BUSY for r in production):
        raise ReleaseStateError("Another release of this product is in progress.")
    elif action == "retry":
        if row.status not in RETRYABLE or row.details.get("rollback_of"):
            raise ReleaseStateError("This release cannot be proposed again.")
        for other in production:
            if other.status == "pending" and not await supersede(
                session, other, "You proposed another version."
            ):
                raise ReleaseStateError("Another release of this product is in progress.")
        new = _again(row)
    else:
        target = rollback_target(production)
        if target is None or target.id != row.id:
            raise ReleaseStateError("Only the previous working version can be restored.")
        if data_changed_since(production, target) and not confirm_data:
            raise ReleaseStateError(DATA_NOTE)
        new = _again(
            row, status="approved", image=row.image,
            details={"rollback_of": str(row.id), "contract": row.details.get("contract")},
        )  # fmt: skip
    session.add(new)
    await session.flush()
    return new


def _view(row: ProductRelease) -> dict[str, Any]:
    iso = {k: getattr(row, k).isoformat() if getattr(row, k) else None
           for k in ("created_at", "live_at", "ended_at")}  # fmt: skip
    served = row.status in ("live", "ready")
    return {
        "id": str(row.id), "kind": row.kind, "status": row.status, "commit": row.commit[:12],
        "ref": row.ref, "title": row.title, "pr_number": row.pr_number, "reason": row.reason,
        "url": router.url(row.port) if served else None,
        "approval_id": str(row.approval_id) if row.status == "pending" else None,
        "migrates": bool(row.details.get("migrates")),
        "can_retry": not row.details.get("rollback_of") and not row.details.get("closed")
        and row.status in (RETRYABLE if row.kind == PRODUCTION else ("failed", "removed")),
        "is_rollback": bool(row.details.get("rollback_of")),
        "down_since": (row.details.get("health") or {}).get("down_since"),
        **iso,
    }  # fmt: skip


async def view(session: AsyncSession, tenant_id: str, project: dict[str, Any]) -> dict[str, Any]:
    """The product page's Releases section."""
    pid = uuid.UUID(str(project["id"]))
    on = bool((project.get("scan_metadata") or {}).get("product_deploy"))
    production = await rows(session, tenant_id, pid, kind=PRODUCTION, limit=200)
    previews = await rows(session, tenant_id, pid, kind=PREVIEW, limit=30)
    target = rollback_target(production)
    newest: dict[str, uuid.UUID] = {}
    for r in previews:
        newest.setdefault(r.ref, r.id)
    # The newest per branch, and an older one that still runs because the newest failed.
    shown = [r for r in previews if newest[r.ref] == r.id or r.status == "ready"]
    return {
        "enabled": on and settings.product_deploy_enabled,
        "production": [_view(r) for r in production if r.status != "superseded"][:20],
        "previews": [_view(r) for r in shown][:10],
        "rollback": {
            "id": str(target.id), "title": target.title, "commit": target.commit[:12],
            "data_note": DATA_NOTE if data_changed_since(production, target) else None,
        }
        if target
        else None,
    }  # fmt: skip
