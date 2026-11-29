"""The weekly keep-sample: the owner's "keep or not?" on merged agent work.

Prefix: /kernel/drivers (same tag as api/drivers.py). services/dev/keep_sample.py
draws about 8 merged or landed dev tasks a week, stratified by driver and tier;
the owner answers each with a thumbs up or down. Those answers -- never an
agent's approvals -- are what keep rates and the review panel's agreement are
measured on.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from life_graph.api.approval_identity import decided_by, owner_only
from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.dev import keep_sample as _keep
from life_graph.storage.database import async_session

router = APIRouter(prefix="/kernel/drivers", tags=["drivers"])

DELEGATE_REFUSED = (
    "The keep sample is the owner's own verdict: an agent acting under the owner's "
    "delegation may not answer it."
)


class KeepBody(BaseModel):
    """The owner's answer for one sampled task."""

    model_config = {"extra": "forbid"}

    keep: bool
    note: str | None = Field(None, max_length=1000)


@router.get(
    "/keep-sample",
    summary="This week's keep-or-not sample of merged dev tasks, and keep-rate stats",
)
async def get_keep_sample() -> dict[str, Any]:
    """About 8 dev tasks that landed or merged in the past week, drawn at random
    once every 7 days, stratified by driver and tier: title, project, PR (or
    diff) link, driver, tier, panel verdict and the owner's answer so far. The
    stats are keep rates by driver, tier and source, and how often a panel veto
    matched the owner's thumbs-down -- over the owner's answers only."""
    async with async_session() as session:
        data = await _keep.current(session, get_current_tenant_id())
    return success_response(data=data)


@router.post(
    "/keep-sample/{task_id}",
    summary="Answer keep (thumbs up) or not (thumbs down) for one sampled task (owner)",
)
async def answer_keep_sample(task_id: str, body: KeepBody, request: Request) -> dict[str, Any]:
    """Recorded as an owner decision (``decided_by = owner``). 403 for a
    non-owner or a caller saying ``X-Decided-By: delegate``; 404 when the task
    is not in the current sample; 409 when it was already answered."""
    owner_only(request, "Answering the keep sample")
    if decided_by(request) != "owner":
        raise HTTPException(status_code=403, detail=DELEGATE_REFUSED)
    try:
        task_id = str(uuid.UUID(task_id))
    except ValueError:
        raise HTTPException(status_code=400, detail="task_id must be a UUID") from None
    try:
        async with async_session() as session:
            data = await _keep.decide(
                session, get_current_tenant_id(), task_id, keep=body.keep, note=body.note
            )
    except _keep.KeepSampleError as exc:
        raise HTTPException(status_code=exc.status, detail=str(exc)) from None
    return success_response(data=data)
