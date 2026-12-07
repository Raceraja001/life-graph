"""A product's overview for race-app's product page.

Prefix ``/kernel/projects`` (beside api/kernel.py's project registry). ``POST
/{id}/spec`` starts the spec writer (services/dev/product_spec_flow.py); the GET is
read-only: header, spec, mockups, tasks and plans, security gate findings,
prod tags and tasks and cost per model (services/dev/product_overview.py).
Quality trends and audits are on ``/quality/*``.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from life_graph.api.approval_identity import owner_only, resolver
from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.runtime import get_project_registry
from life_graph.services.dev import product_overview, product_spec_flow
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


class SpecRequest(BaseModel):
    """What the spec writer should write."""

    idea: str = Field("", max_length=4000, description="The idea, in the owner's own words")
    retry: bool = Field(False, description="Run the newest failed version again (idea ignored)")
    replace: bool = Field(
        False, description="Drop a spec still waiting for a decision (owner only)"
    )


@router.post(
    "/{project_id}/spec",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Write a product spec from an idea (read-only run; the owner approves it)",
)
async def write_spec(project_id: uuid.UUID, body: SpecRequest, request: Request) -> dict[str, Any]:
    """Queue the run and return its dev task; poll ``GET /{id}/overview`` for ``spec``."""
    if body.replace:
        owner_only(request, "Dropping a spec that waits for a decision")
    if not body.retry and len(body.idea.strip()) < 5:
        raise HTTPException(status_code=422, detail="Describe the idea in a few words.")
    tenant_id = get_current_tenant_id()
    project = await get_project_registry().get_by_id(tenant_id, str(project_id))
    if not project or not project.get("is_active"):
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    try:
        task = await product_spec_flow.start(
            async_session,
            tenant_id,
            project,
            idea=body.idea,
            retry=body.retry,
            replace=body.replace,
            requested_by=resolver(request),
        )
    except product_spec_flow.SpecStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return success_response(data={"task_id": task["id"], "status": task["status"]})
