"""Websites made by the site flow (services/dev/site), for race-app's site screen.

Choosing a design is the ``site_design`` approval (``POST /approvals/{id}/approve`` with the
note "Design B", or ``/reject`` with what should change), which only the owner can decide.
"""

from __future__ import annotations

import uuid
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select

from life_graph.api.approval_identity import owner_only, resolver
from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.db import SiteFlow
from life_graph.services.design.new_app import NewAppError
from life_graph.services.dev import ui_artifacts
from life_graph.services.dev.site import create, flow
from life_graph.storage.database import async_session

router = APIRouter(prefix="/sites", tags=["sites"])

# A design runs its own script, in a sandbox with nothing to reach.
_HTML_CSP = (
    "sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline' data:; "
    "style-src 'unsafe-inline' data:; img-src data: blob:; font-src data:"
)


class StartSite(BaseModel):
    """One sentence is enough."""

    sentence: str = Field(..., min_length=10, max_length=2000)
    name: str | None = Field(None, max_length=60, description="The project's name")
    cap_usd: float | None = Field(None, ge=1, le=500, description="Pause and ask at this cost")


class SiteAction(BaseModel):
    cap_usd: float | None = Field(None, ge=1, le=500, description="A new cost limit")


@router.get("", summary="Websites, newest first")
async def list_sites() -> dict[str, Any]:
    async with async_session() as session:
        rows = await session.execute(
            select(SiteFlow)
            .where(SiteFlow.tenant_id == get_current_tenant_id())
            .order_by(SiteFlow.created_at.desc())
            .limit(50)
        )
        return success_response(
            data=[await flow.view(session, s, full=False) for s in rows.scalars()]
        )


@router.post(
    "", status_code=status.HTTP_202_ACCEPTED, summary="Make a website from a sentence (owner only)"
)
async def start_site(body: StartSite, request: Request) -> dict[str, Any]:
    """Creates a private repository, then works up to three designs and asks the owner."""
    owner_only(request, "Starting a website")
    tenant_id = get_current_tenant_id()
    sentence = " ".join(body.sentence.split())
    name = (body.name or "").strip() or create.default_name(sentence)
    try:
        project, notes = await create.create(tenant_id, name, sentence, resolver(request))
    except NewAppError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    data = await flow.start(tenant_id, project, sentence, body.cap_usd)
    return success_response(data={**data, "notes": notes})


@router.get("/{site_id}", summary="One website: step, designs, critic's notes, cost")
async def get_site(site_id: uuid.UUID) -> dict[str, Any]:
    async with async_session() as session:
        site = await flow.get(session, get_current_tenant_id(), site_id)
        if site is None:
            raise HTTPException(status_code=404, detail="No such website")
        return success_response(data=await flow.view(session, site))


@router.post("/{site_id}/{action}", summary="Pause a website, or let it go on (owner only)")
async def act_on_site(
    site_id: uuid.UUID, action: Literal["pause", "continue"], body: SiteAction, request: Request
) -> dict[str, Any]:
    owner_only(request, "Pausing or continuing a website")
    try:
        state = await flow.act(get_current_tenant_id(), site_id, action, body.cap_usd)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="No such website") from exc
    except flow.SiteStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return success_response(data={"id": str(site_id), "status": state})


@router.get(
    "/{site_id}/files/{file_id}", summary="A screenshot or live preview", response_class=Response
)
async def get_site_file(site_id: uuid.UUID, file_id: str) -> Response:
    async with async_session() as session:
        row = await ui_artifacts.get(session, get_current_tenant_id(), str(site_id), file_id)
    if row is None or row.kind not in ("site_shot", "site_html"):
        raise HTTPException(status_code=404, detail="No such file")
    headers = {"Cache-Control": "private, max-age=3600", "ETag": f'"{row.sha256}"',
               "X-Content-Type-Options": "nosniff"}  # fmt: skip
    if row.kind == "site_html":
        headers["Content-Security-Policy"] = _HTML_CSP
    return Response(content=row.data, media_type=row.content_type, headers=headers)
