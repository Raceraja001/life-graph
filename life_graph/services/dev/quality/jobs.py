"""Cron entry points for the quality trend (nightly) and the weekly audit (hourly tick).

Both walk every active project with a git repository on this host, across
tenants. One project's failure is logged and recorded in the returned report;
it never stops the others.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select

from life_graph.config import settings
from life_graph.core.tenant import set_tenant_context
from life_graph.kernel.project_registry import ProjectRegistry
from life_graph.models.db import Project
from life_graph.services.dev.quality import audit, trends

logger = logging.getLogger(__name__)


async def active_projects(session_factory, tenant_id: str | None = None) -> list[tuple[str, dict]]:
    """(tenant, registry dict) for every active project whose path is a git repo."""
    async with session_factory() as session:
        query = select(Project).where(Project.is_active.is_(True))
        if tenant_id:
            query = query.where(Project.tenant_id == tenant_id)
        rows = (await session.execute(query)).scalars().all()
        projects = [(p.tenant_id, ProjectRegistry._project_to_dict(p)) for p in rows]
    return [(t, p) for t, p in projects if p.get("path") and (Path(p["path"]) / ".git").exists()]


async def run_trends(session_factory) -> dict[str, Any]:
    """One snapshot per project (services/dev/quality/trends.py)."""
    if not settings.quality_trends_enabled:
        return {"skipped": "quality_trends_enabled is off"}
    report: dict[str, Any] = {}
    for tenant_id, project in await active_projects(session_factory):
        set_tenant_context(tenant_id, "system")
        try:
            snap = await trends.snapshot_project(session_factory, tenant_id, project)
            report[project["name"]] = {"commit": snap["commit"][:10], "errors": snap["errors"]}
        except Exception as exc:  # noqa: BLE001 -- one project never stops the rest
            logger.warning("Quality snapshot of %s failed", project["name"], exc_info=True)
            report[project["name"]] = {"error": str(exc)[:300]}
    return report


async def tick_audits(session_factory, now: datetime | None = None) -> dict[str, Any]:
    """Collect finished audits; when due, queue this week's audit per project."""
    now = now or datetime.now(UTC)
    projects = await active_projects(session_factory)
    by_id = {str(p["id"]): p for _, p in projects}
    report: dict[str, Any] = {"collected": await audit.collect_audits(session_factory, by_id)}
    if not settings.quality_audit_enabled or not audit.due(now):
        return report
    queued = []
    for tenant_id, project in projects:
        set_tenant_context(tenant_id, "system")
        try:
            queued.append(await audit.queue_audit(session_factory, tenant_id, project, now))
        except Exception as exc:  # noqa: BLE001
            logger.warning("Quality audit of %s not queued", project["name"], exc_info=True)
            queued.append({"project": project["name"], "error": str(exc)[:300]})
    report["queued"] = queued
    return report
