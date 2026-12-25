"""Questions API -- what agents are asking the owner, answerable from the phone.

``GET /questions`` lists dev-task questions (the triage gate's included),
permission requests and approvals waiting for a reject reason, in one shape;
``POST /questions/{id}/answer`` answers one. See services/dev/questions.py
and race-app docs/research/2026-11-30-feature-scan (item 3).

Who answered comes from the caller (api/approval_identity.py), never the
body; ``decided_by`` / ``X-Decided-By: delegate`` marks an agent acting under
the owner's delegation. Every decision goes through the existing path for
its kind: a task resumes via park / steering / continue (a triage question's
drop option dismisses it via ``POST /kernel/drivers/tasks/{id}/dismiss``'s
service, noted "dropped from triage question"), a permission via the
autonomy queue's resolve, a reject via ``POST /approvals/{id}/reject``.
Nothing here grants anything beyond the one request: no "allow for session",
no command-prefix rules.
"""

from __future__ import annotations

from typing import Any, Literal, NoReturn

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from life_graph.api.approval_identity import decided_by, owner_only, require_owner, resolver
from life_graph.api.approvals import ResolveBody, _decide
from life_graph.api.responses import success_response
from life_graph.autonomy.approvals.router import resolve_approval
from life_graph.autonomy.approvals.schemas import ResolveRequest
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.dev import questions as svc
from life_graph.storage.database import async_session

router = APIRouter(prefix="/questions", tags=["questions"])


class AnswerBody(BaseModel):
    """An answer: an option, free text, or a denial with its reason."""

    model_config = {"extra": "forbid"}

    option: str | None = Field(None, max_length=64)
    text: str | None = Field(None, max_length=svc.MAX_TEXT_CHARS)
    deny: bool = False
    reason: str | None = Field(None, max_length=2000)
    # The decision hash the card showed (``decision_hash``); a reject is
    # refused (409 stale_diff) when the approval changed since.
    expected_hash: str | None = Field(None, max_length=64)
    decided_by: Literal["owner", "delegate"] | None = None


@router.get("", summary="Questions and permission requests waiting on the owner")
async def list_questions() -> dict[str, Any]:
    async with async_session() as session:
        items = await svc.list_questions(session, get_current_tenant_id())
    return success_response(data={"items": items, "count": len(items)})


def _raise(exc: svc.QuestionError) -> NoReturn:
    raise HTTPException(status_code=exc.http_status, detail=f"{exc.code}: {exc}") from exc


@router.post("/{question_id}/answer", summary="Answer a question or permission request")
async def answer_question(question_id: str, body: AnswerBody, request: Request) -> dict[str, Any]:
    """``task:<id>`` resumes the task with the answer (a triage question's drop
    option dismisses it instead); ``failed:<id>`` tries a failed change again
    (``retry``, or just text) or drops it (``drop``); ``permission:<id>``
    allows once or denies (reason required); ``approval:<id>`` rejects with the
    reason (option ``reject`` or ``deny``) or keeps it pending (``keep``)."""
    kind, _, ref = question_id.partition(":")
    if not ref:
        raise HTTPException(status_code=404, detail="not_found: No such question")
    tenant_id = get_current_tenant_id()
    who = decided_by(request, body.decided_by)
    try:
        if kind == "task":
            data = await _answer_task(ref, body, request, tenant_id, who)
        elif kind == "failed":
            data = await _answer_failed(ref, body, request, tenant_id, who)
        elif kind == "permission":
            data = await _answer_permission(ref, body, request)
        elif kind == "approval":
            data = await _answer_reason(ref, body, request, tenant_id)
        else:
            raise HTTPException(status_code=404, detail="not_found: No such question")
    except svc.QuestionError as exc:
        _raise(exc)
    return success_response(data={"id": question_id, **data})


async def _answer_task(
    ref: str, body: AnswerBody, request: Request, tenant_id: str, who: str
) -> dict[str, Any]:
    owner_only(request, "Answering a dev task's question")
    if body.deny:
        raise svc.QuestionError("deny_not_offered", "Answer the question, or write why not", 422)
    result = await svc.answer_task_question(
        async_session, tenant_id, ref,
        option=body.option, text=body.text, by=resolver(request), decided_by=who,
    )  # fmt: skip
    return {**result, "approval_id": None}


async def _answer_failed(
    ref: str, body: AnswerBody, request: Request, tenant_id: str, who: str
) -> dict[str, Any]:
    owner_only(request, "Deciding a failed change")
    if body.deny:
        raise svc.QuestionError("deny_not_offered", "Pick an option instead", 422)
    result = await svc.answer_failed_change(
        async_session, tenant_id, ref,
        option=body.option, text=body.text, by=resolver(request), decided_by=who,
    )  # fmt: skip
    return {**result, "approval_id": None}


def _reason(body: AnswerBody) -> str:
    reason = (body.reason or body.text or "").strip()
    if not reason:
        raise svc.QuestionError("reason_required", "Say why", 422)
    return reason


async def _answer_permission(ref: str, body: AnswerBody, request: Request) -> dict[str, Any]:
    if body.deny:
        note, decision, outcome = _reason(body)[:500], "reject", "denied"
    elif body.option == "allow_once":
        note, decision, outcome = None, "approve", "allowed"
    else:
        raise svc.QuestionError("bad_option", "That option is not offered", 422)
    await resolve_approval(ref, ResolveRequest(decision=decision, note=note), request)
    return {"outcome": outcome, "task_id": None, "approval_id": ref}


async def _answer_reason(
    ref: str, body: AnswerBody, request: Request, tenant_id: str
) -> dict[str, Any]:
    if body.option == "keep" and not body.deny:
        require_owner(request)
        await svc.keep_pending(async_session, tenant_id, ref)
        return {"outcome": "kept", "task_id": None, "approval_id": ref}
    if body.option not in (None, "reject") and not body.deny:
        raise svc.QuestionError("bad_option", "That option is not offered", 422)
    resolve = ResolveBody(
        note=_reason(body), expected_hash=body.expected_hash, decided_by=body.decided_by
    )
    async with async_session() as session:
        response = await _decide(ref, "reject", request, resolve, tenant_id, session)
    task_id = ((response.get("data") or {}).get("payload") or {}).get("task_id")
    return {"outcome": "rejected", "task_id": task_id, "approval_id": ref}
