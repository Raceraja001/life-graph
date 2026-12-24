"""Ask about your agents: the bot behind race-app's pet (race-app docs/specs/PET_BOT.md).

``POST /dev/ask`` answers from the live task and approval records. It reads
only: nothing is written, no tool is reachable, and the question is not kept.
"""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.dev import ask as dev_ask
from life_graph.storage.database import async_session

router = APIRouter(prefix="/dev", tags=["dev"])


class Turn(BaseModel):
    question: str = Field(..., max_length=500)
    answer: str = Field(..., max_length=1000)


class InboxItem(BaseModel):
    id: str = Field(..., max_length=200)
    title: str = Field(..., max_length=500)
    label: str = Field("", max_length=80)
    since: str | None = Field(None, max_length=40)


class RunningItem(BaseModel):
    id: str = Field(..., max_length=200)
    title: str = Field(..., max_length=500)
    agent: str = Field("", max_length=80)
    repo: str = Field("", max_length=200)
    since: str | None = Field(None, max_length=40)


class AppUpdate(BaseModel):
    result: Literal["live", "taken-back"]
    at: str = Field(..., max_length=40)


class AppView(BaseModel):
    """What race-app is showing, so the bot and the pet agree."""

    inbox: list[InboxItem] | None = Field(None, max_length=200)
    running: list[RunningItem] = Field(default_factory=list, max_length=100)
    update: AppUpdate | None = None


class DevAskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=500)
    history: list[Turn] = Field(default_factory=list, max_length=3)
    app: AppView | None = None


@router.post("/ask", summary="Ask what your agents are doing (reads only)")
async def ask_about_agents(body: DevAskRequest) -> dict[str, Any]:
    async with async_session() as session:
        data = await dev_ask.ask(
            session,
            get_current_tenant_id(),
            body.question,
            history=[t.model_dump() for t in body.history],
            app=body.app.model_dump() if body.app else None,
        )
    return success_response(data=data)
