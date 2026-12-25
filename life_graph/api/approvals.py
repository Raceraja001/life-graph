"""Approvals API — the unified human-in-the-loop feed.

`GET /approvals` lists items awaiting a decision (reconciling producers first);
`POST /approvals/{id}/approve|reject` resolves one and runs its side-effect.

Who decided (``resolved_by``) comes from how the server recognised the
caller, never from the request body (api/approval_identity.py, shared with
the autonomy queue). With ``approvals_require_owner`` on, only the owner (an
owner key or a paired phone) may approve or reject, or a caller that an
owner's delegation rule covers for that one approve
(services/approval_delegation.py); whatever the setting, a non-owner caller
may not approve an approval for a dev task it started unless such a rule
says it may.

See docs/specs/approvals-feed.md.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any, Literal

from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from life_graph.api.approval_identity import (
    OWNER_REQUIRED,
    decided_by,
    note_with_claim,
    owner_only,
    refuse_self_approval,
    require_owner,
    resolver,
)
from life_graph.api.auth import ingress_for
from life_graph.api.responses import success_response
from life_graph.config import settings
from life_graph.core.events import EventType, event_bus
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.db import AgentTask, Approval
from life_graph.services import approval_delegation as delegation_rules
from life_graph.services.approvals import (
    ApprovalActionError,
    ApprovalAlreadyResolvedError,
    ApprovalReasonRequiredError,
    ApprovalService,
    ApprovalStaleError,
)
from life_graph.services.dev.review_lessons import OwnerOnlyApprovalError
from life_graph.services.notifications.decision_hash import STALE_DIFF, add_decision_hashes
from life_graph.storage.database import get_session

if TYPE_CHECKING:
    from life_graph.services.approval_delegation import Grant

router = APIRouter(prefix="/approvals", tags=["approvals"])

__all__ = ["OWNER_REQUIRED", "ResolveBody", "resolver", "router"]


class ResolveBody(BaseModel):
    """Optional metadata for an approve/reject."""

    note: str | None = None
    # Kept for old clients. Not trusted: who decided is the server's to say
    # (resolver); a value here is only recorded in the note.
    resolved_by: str | None = None
    # The owner's explicit "run it again" for an item whose earlier attempt
    # failed part-way or never reported back (services/approvals.py
    # _check_execution). Without it such an item answers 409.
    retry: bool = False
    # Who decided: "delegate" when an agent acts under the owner's delegation
    # (it holds the owner's key, so it must say so; X-Decided-By works too).
    # A non-owner credential is always a delegate. See approval_identity.decided_by.
    decided_by: Literal["owner", "delegate"] | None = None
    # The decision hash the client was shown (GET /kernel/drivers/tasks/{id}/diff
    # ``approval.decision_hash``, or a question card's ``decision_hash``).
    # When given, the decision is refused (409 ``stale_diff``) if the
    # approval now means something else. See services/notifications/decision_hash.py.
    expected_hash: str | None = Field(None, max_length=64)


@router.get("", summary="List items awaiting a decision")
async def list_approvals(
    status: str = Query("pending", description="pending | approved | rejected | all"),
    limit: int = Query(100, ge=1, le=500),
    tenant_id: str = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_session),
):
    """Reconcile producers, then return approvals newest-first.

    Pending PR / merge / deploy rows carry ``decision_hash``: send it back as
    ``expected_hash`` so a change made after the list was read is refused.
    """
    service = ApprovalService(session)
    data = await service.list_approvals(tenant_id, status=status, limit=limit)
    await add_decision_hashes(data)
    return success_response(data)


# ── Delegation rules (services/approval_delegation.py) ───────────────────

_DELEGATE = "Delegating approvals"


@router.get("/delegations/me", summary="How the server sees this caller (for naming a delegate)")
async def delegation_whoami(request: Request) -> dict[str, Any]:
    """The caller's label: what a delegation rule's ``delegate`` must be."""
    ingress = ingress_for(request)
    return success_response({"label": resolver(request), "is_owner": ingress.is_owner})


@router.get("/delegations", summary="The owner's approval delegation rules")
async def list_delegations(
    tenant_id: str = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    rules = await delegation_rules.list_rules(session, tenant_id)
    return success_response(
        {
            "rules": rules,
            "delegable_kinds": sorted(delegation_rules.DELEGABLE_KINDS),
            # With this on, only the owner and the owner's rules decide.
            "owner_required": bool(settings.approvals_require_owner),
        }
    )


@router.post("/delegations", summary="Delegate narrow approvals to an agent (owner)")
async def create_delegation(
    body: delegation_rules.RuleIn,
    request: Request,
    tenant_id: str = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    owner_only(request, _DELEGATE)
    try:
        rule = await delegation_rules.create_rule(session, tenant_id, body, resolver(request))
    except delegation_rules.DelegationLimitError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    await session.commit()
    return success_response(rule)


@router.post("/delegations/{rule_id}/revoke", summary="Revoke a delegation rule (owner)")
async def revoke_delegation(
    rule_id: str,
    request: Request,
    tenant_id: str = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    owner_only(request, _DELEGATE)
    rule = await delegation_rules.revoke_rule(session, tenant_id, rule_id, resolver(request))
    if rule is None:
        raise HTTPException(status_code=404, detail="Delegation rule not found")
    await session.commit()
    return success_response(rule)


def _note(body: ResolveBody | None) -> str | None:
    """The body's note, plus whatever name the client claimed (unverified)."""
    if body is None:
        return None
    return note_with_claim(body.note, body.resolved_by)


async def _requested_by(session: AsyncSession, tenant_id: str, approval_id: str) -> str | None:
    """Who asked for the work an approval is about, when that was recorded.

    Dev-task approvals (``driver_plan``, ``driver_pr``, ``driver_merge``,
    deploys) name their task in ``payload.task_id``; ``POST /drivers/tasks``
    stamps the starting caller on the task as ``properties.requested_by``. A
    task fanned out from an approved plan has no stamp of its own and inherits
    its plan's (``properties.plan_task_id``). An ``autonomous_action`` row
    mirrors an autonomy-queue entry (``payload.approval_id``), which records
    its own ``requested_by`` (migration 061) — without this, a caller that
    queued a host command through ``POST /autonomy/auto-actions`` could
    approve it here. None for everything else.
    """
    try:
        appr_id = uuid.UUID(str(approval_id))
    except ValueError:
        return None
    payload = (
        await session.execute(
            select(Approval.payload).where(Approval.id == appr_id, Approval.tenant_id == tenant_id)
        )
    ).scalar_one_or_none()
    # autonomous_action rows (services/autonomous_approvals.py) are the only
    # payloads that carry an auto_action_id next to the queue's approval_id.
    queue_id = (payload or {}).get("approval_id")
    if queue_id and (payload or {}).get("auto_action_id"):
        from life_graph.autonomy.models import ApprovalQueueEntry

        requested = (
            await session.execute(
                select(ApprovalQueueEntry.requested_by).where(
                    ApprovalQueueEntry.id == str(queue_id),
                    ApprovalQueueEntry.tenant_id == tenant_id,
                )
            )
        ).scalar_one_or_none()
        return str(requested) if requested else None
    task_id = (payload or {}).get("task_id")
    for _ in range(2):  # the task itself, then the plan it came from
        try:
            task_uuid = uuid.UUID(str(task_id))
        except (TypeError, ValueError):
            return None
        props = (
            await session.execute(
                select(AgentTask.properties).where(
                    AgentTask.id == task_uuid, AgentTask.tenant_id == tenant_id
                )
            )
        ).scalar_one_or_none() or {}
        if props.get("requested_by"):
            return str(props["requested_by"])
        task_id = props.get("plan_task_id")
    return None


async def _resolve(
    approval_id: str,
    decision: str,
    body: ResolveBody | None,
    tenant_id: str,
    session: AsyncSession,
    resolved_by: str | None = None,
    decider: str | None = None,
    delegation: Grant | None = None,
):
    service = ApprovalService(session)
    note = _note(body)
    retry: dict[str, Any] = {"retry": True} if body is not None and body.retry else {}
    # Only sent when the client sent one, so a caller without it is unchanged.
    stale_check: dict[str, Any] = (
        {"expected_hash": body.expected_hash} if body and body.expected_hash else {}
    )
    # Only with a grant, so every other call is unchanged.
    delegated: dict[str, Any] = {"delegation": delegation} if delegation is not None else {}
    try:
        result = await service.resolve(
            tenant_id, approval_id, decision, note=note, resolved_by=resolved_by,
            decided_by=decider, **retry, **stale_check, **delegated,
        )  # fmt: skip
    except LookupError:
        raise HTTPException(status_code=404, detail="Approval not found") from None
    except OwnerOnlyApprovalError as exc:
        await session.rollback()
        raise HTTPException(status_code=403, detail=str(exc)) from None
    except ApprovalReasonRequiredError as exc:
        await session.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from None
    except ApprovalStaleError:
        await session.rollback()
        raise HTTPException(status_code=409, detail=STALE_DIFF) from None
    except ApprovalAlreadyResolvedError as exc:
        raise HTTPException(status_code=409, detail=f"Approval already {exc}") from None
    except ApprovalActionError as exc:
        # The item stays pending; the failed attempt is on its execution
        # claim (resolve committed that). Drop anything else.
        await session.rollback()
        raise HTTPException(status_code=502, detail=str(exc)) from None

    await session.commit()  # commit before emitting so subscribers see the change
    await event_bus.emit(
        EventType.APPROVAL_RESOLVED,
        {
            "id": result["id"],
            "kind": result["kind"],
            "status": result["status"],
            "tenant_id": tenant_id,
            "decided_by": decider,
            "delegation_rule": delegation.rule_id if delegation else None,
        },
        source="approvals",
    )
    return success_response(result)


async def _decide(
    approval_id: str,
    decision: str,
    request: Request,
    body: ResolveBody | None,
    tenant_id: str,
    session: AsyncSession,
):
    grant = None
    requested: str | None = None
    if decision == "approve":
        requested = await _requested_by(session, tenant_id, approval_id)
        grant = await _delegation(request, session, tenant_id, approval_id, requested)
    if grant is None:
        # An owner's rule that covers this approve is the owner's decision,
        # made in advance (services/approval_delegation.py): it stands in for
        # the owner here. Everything else needs the owner when the setting is on.
        require_owner(request)
        if decision == "approve":
            # Withdrawing one's own request (reject) stays allowed: it can only
            # stop work, never start it.
            refuse_self_approval(request, requested)
    who = decided_by(request, body.decided_by if body is not None else None)
    return await _resolve(
        approval_id, decision, body, tenant_id, session, resolver(request), decider=who,
        delegation=grant,
    )  # fmt: skip


async def _delegation(
    request: Request,
    session: AsyncSession,
    tenant_id: str,
    approval_id: str,
    requested_by: str | None,
) -> Grant | None:
    """The owner's delegation rule covering this approve, for a non-owner caller.

    None for the owner (needs none) and when no rule covers it. When a rule
    for this caller and kind exists but its conditions fail, 403 says which
    ones. Checked whatever ``approvals_require_owner`` says: a rule is the
    owner's own decision, made in advance, so it satisfies that setting too.
    """
    if ingress_for(request).is_owner:
        return None
    service = ApprovalService(session)

    async def facts_for(appr: Approval) -> dict[str, Any]:
        return await service.delegation_facts(tenant_id, appr)

    match = await delegation_rules.grant_for(
        session, tenant_id, approval_id, resolver(request), requested_by, facts_for=facts_for
    )
    if match.grant is None and match.reasons:
        raise HTTPException(status_code=403, detail=match.refusal())
    return match.grant


@router.post("/{approval_id}/approve", summary="Approve an item (runs its side-effect)")
async def approve_approval(
    approval_id: str,
    request: Request,
    body: ResolveBody | None = Body(default=None),
    tenant_id: str = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_session),
):
    return await _decide(approval_id, "approve", request, body, tenant_id, session)


@router.post("/{approval_id}/reject", summary="Reject an item")
async def reject_approval(
    approval_id: str,
    request: Request,
    body: ResolveBody | None = Body(default=None),
    tenant_id: str = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_session),
):
    return await _decide(approval_id, "reject", request, body, tenant_id, session)
