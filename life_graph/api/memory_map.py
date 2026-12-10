"""Memory map API (docs/specs/memory-map.md).

GET  /memory-map                       the map: active memories, things by area, named links
PATCH /memory-map/entities/{id}        the owner moves a thing to an area ("hidden" takes it off)
POST /memory-map/entities/{id}/merge   the owner says this name is the same thing as another
PATCH /memory-map/memories/{id}        the owner corrects a memory (re-embedded, links re-read)
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.runtime import get_embedding_service
from life_graph.services import about_you, memory_map
from life_graph.storage.database import async_session

router = APIRouter(prefix="/memory-map", tags=["memory-map"])


class AreaBody(BaseModel):
    area: str


class MergeBody(BaseModel):
    into: uuid.UUID


class MemoryBody(BaseModel):
    content: str


@router.get("", summary="The Memory map: things by life area, their memories and named links")
async def get_map(tenant_id: str = Depends(get_current_tenant_id)) -> dict[str, Any]:
    async with async_session() as session:
        # The about-you bank is added on first use (services/about_you.py); keys never repeat.
        if await about_you.seed(session, tenant_id):
            await session.commit()
        return success_response(data=await memory_map.load(session, tenant_id))


@router.patch("/entities/{entity_id}", summary="Put a thing in a life area (owner's choice)")
async def set_area(
    entity_id: uuid.UUID, body: AreaBody, tenant_id: str = Depends(get_current_tenant_id)
) -> dict[str, Any]:
    async with async_session() as session:
        try:
            e = await memory_map.set_area(session, tenant_id, entity_id, body.area)
        except LookupError as exc:
            raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
        await session.commit()
        return success_response(data={"id": str(e.id), "area": e.area, "area_via": e.area_via})


@router.post("/entities/{entity_id}/merge", summary="Say two names are the same thing")
async def merge(
    entity_id: uuid.UUID, body: MergeBody, tenant_id: str = Depends(get_current_tenant_id)
) -> dict[str, Any]:
    async with async_session() as session:
        try:
            e = await memory_map.merge(session, tenant_id, entity_id, body.into)
        except LookupError as exc:
            raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
        await session.commit()
        return success_response(data={"id": str(e.id), "into": str(e.canonical_id)})


@router.patch(
    "/memories/{memory_id}", summary="Correct a memory's words (re-embedded, links re-read)"
)
async def edit_memory(
    memory_id: uuid.UUID, body: MemoryBody, tenant_id: str = Depends(get_current_tenant_id)
) -> dict[str, Any]:
    async with async_session() as session:
        try:
            m = await memory_map.edit_memory(
                session, tenant_id, memory_id, body.content, get_embedding_service()
            )
        except LookupError as exc:
            raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
        await session.commit()
        return success_response(data={"id": str(m.id), "content": m.content})
