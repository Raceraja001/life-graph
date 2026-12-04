"""Code-quality trends and the weekly audit (services/dev/quality, layers 3 and 4).

Prefix ``/quality``. Read endpoints serve race-app's Quality card: the latest
snapshot per project with what got worse, a project's trend, and the audits.
``POST`` endpoints run a snapshot or queue an audit now (any authenticated
caller: both only measure or read code; an audit is still capped at one per
project per ISO week).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.db import Project, QualityAudit
from life_graph.runtime import get_project_registry
from life_graph.services.dev.quality import audit, trends
from life_graph.storage.database import async_session

router = APIRouter(prefix="/quality", tags=["quality"])


async def _project(tenant_id: str, project_id: str) -> dict[str, Any]:
    try:
        uuid.UUID(project_id)
    except ValueError:
        raise HTTPException(status_code=422, detail="project_id must be a UUID") from None
    project: dict[str, Any] | None = await get_project_registry().get_by_id(tenant_id, project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"project {project_id} not found")
    return project


@router.get("/summary")
async def quality_summary() -> dict[str, Any]:
    """Per active project: the latest snapshot and what got worse since the one before."""
    tenant_id = get_current_tenant_id()
    out = []
    async with async_session() as session:
        projects = (
            (
                await session.execute(
                    select(Project).where(
                        Project.tenant_id == tenant_id, Project.is_active.is_(True)
                    )
                )
            )
            .scalars()
            .all()
        )
        for p in projects:
            snaps = await trends.recent(session, tenant_id, p.id, 2)
            if not snaps:
                continue
            latest = snaps[0]
            out.append(
                {
                    "project_id": str(p.id),
                    "project": p.name,
                    "latest": latest,
                    "worse": trends.regressions(latest, snaps[1] if len(snaps) > 1 else None),
                }
            )
    return success_response(data={"projects": out})


@router.get("/projects/{project_id}/trend")
async def quality_trend(project_id: str, limit: int = Query(30, ge=1, le=365)) -> dict[str, Any]:
    """A project's snapshots, newest first."""
    tenant_id = get_current_tenant_id()
    project = await _project(tenant_id, project_id)
    async with async_session() as session:
        snaps = await trends.recent(session, tenant_id, uuid.UUID(project_id), limit)
    for s in snaps:
        s["project"] = project["name"]
    return success_response(data={"project": project["name"], "snapshots": snaps})


@router.post("/projects/{project_id}/snapshot")
async def quality_snapshot_now(project_id: str) -> dict[str, Any]:
    """Measure the project's base branch now (minutes on a large repo)."""
    tenant_id = get_current_tenant_id()
    project = await _project(tenant_id, project_id)
    try:
        snap = await trends.snapshot_project(async_session, tenant_id, project)
    except Exception as exc:  # noqa: BLE001 -- git, docker or a tool: say which
        raise HTTPException(status_code=503, detail=f"snapshot failed: {exc}"[:500]) from exc
    return success_response(data=snap)


@router.get("/audits")
async def quality_audits(limit: int = Query(20, ge=1, le=200)) -> dict[str, Any]:
    """The weekly audits, newest first, with their ranked findings."""
    tenant_id = get_current_tenant_id()
    async with async_session() as session:
        rows = (
            (
                await session.execute(
                    select(QualityAudit, Project.name)
                    .join(Project, Project.id == QualityAudit.project_id, isouter=True)
                    .where(QualityAudit.tenant_id == tenant_id)
                    .order_by(QualityAudit.created_at.desc())
                    .limit(limit)
                )
            )
            .tuples()
            .all()
        )
    return success_response(data={"audits": [audit.to_dict(a, name) for a, name in rows]})


@router.get("/audits/{audit_id}")
async def quality_audit(audit_id: str) -> dict[str, Any]:
    tenant_id = get_current_tenant_id()
    try:
        aid = uuid.UUID(audit_id)
    except ValueError:
        raise HTTPException(status_code=422, detail="audit_id must be a UUID") from None
    async with async_session() as session:
        row = await session.get(QualityAudit, aid)
        if row is None or row.tenant_id != tenant_id:
            raise HTTPException(status_code=404, detail="audit not found")
        project = await session.get(Project, row.project_id)
    return success_response(data=audit.to_dict(row, project.name if project else None))


@router.post("/projects/{project_id}/audit")
async def quality_audit_now(project_id: str) -> dict[str, Any]:
    """Queue this week's audit of the project now (still one per project per week)."""
    tenant_id = get_current_tenant_id()
    project = await _project(tenant_id, project_id)
    try:
        result = await audit.queue_audit(
            async_session, tenant_id, project, datetime.now(UTC), force=True
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"audit not queued: {exc}"[:500]) from exc
    if result.get("skipped"):
        raise HTTPException(status_code=409, detail=result["skipped"])
    return success_response(data=result)
