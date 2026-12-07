"""The owner's actions on a product's releases (services/dev/deploy/flow.py).

``POST /kernel/projects/{id}/releases/{release}/{action}``: ``rollback`` to the previous
working version, ``retry`` a failed, declined or removed one, or ``remove`` a preview. The
list is in ``GET /kernel/projects/{id}/overview`` (``deploy``); approving a release is the
``product_release`` approval. All of it is the owner's: a delegate gets 403.
"""

from __future__ import annotations

import uuid
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field

from life_graph.api.approval_identity import decided_by, owner_only
from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.dev.deploy import flow
from life_graph.storage.database import async_session

router = APIRouter(prefix="/kernel/projects", tags=["kernel"])


class ReleaseAction(BaseModel):
    """What the owner accepted."""

    confirm_data: bool = Field(
        False, description="Go back although a later release changed the database"
    )


@router.post(
    "/{project_id}/releases/{release_id}/{action}",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Roll back, retry or remove a release or preview (owner only)",
)
async def act_on_release(
    project_id: uuid.UUID,
    release_id: uuid.UUID,
    action: Literal["rollback", "retry", "remove"],
    body: ReleaseAction,
    request: Request,
) -> dict[str, Any]:
    """Queue the work for the runner; poll the overview for the result."""
    owner_only(request, "Changing what runs in production")
    if decided_by(request) != "owner":
        raise HTTPException(403, detail="Releases are the owner's alone; a delegate cannot act.")
    async with async_session() as session:
        try:
            row = await flow.act(
                session, get_current_tenant_id(), project_id, release_id, action,
                confirm_data=body.confirm_data,
            )  # fmt: skip
        except LookupError as exc:
            raise HTTPException(404, detail="No such release") from exc
        except flow.ReleaseStateError as exc:
            raise HTTPException(409, detail=str(exc)) from exc
        await session.commit()
    return success_response(data={"id": str(row.id), "status": row.status})
