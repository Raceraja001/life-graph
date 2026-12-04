"""A product's overview for race-app's product page.

Prefix ``/kernel/projects`` (beside api/kernel.py's project registry). One
read-only GET: header, spec, mockups, tasks and plans, security gate findings,
prod tags and tasks and cost per model (services/dev/product_overview.py).
Quality trends and audits are on ``/quality/*``.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.runtime import get_project_registry
from life_graph.services.dev import product_overview
from life_graph.storage.database import async_session

router = APIRouter(prefix="/kernel/projects", tags=["kernel"])


@router.get("/{project_id}/overview", summary="One product's page: tasks, spec, security, cost")
async def get_project_overview(
    project_id: uuid.UUID, limit: int = Query(40, ge=1, le=200)
) -> dict[str, Any]:
    tenant_id = get_current_tenant_id()
    project = await get_project_registry().get_by_id(tenant_id, str(project_id))
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    async with async_session() as session:
        data = await product_overview.project_overview(session, tenant_id, project, limit)
    return success_response(data=data)
