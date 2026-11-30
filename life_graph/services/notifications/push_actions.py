"""Redeem an Approve / Reject tap on an approval push (``POST /push/actions``).

race-app docs/research/2026-11-30-feature-scan, item 2. The order matters:

1. **Spend the token** (services/notifications/action_tokens.py ``claim``):
   checked for tenant, expiry, single use and the button's own decision, and
   committed as used before anything else -- a refused or failed tap never
   leaves a token that works the second time.
2. **Check the binding** under the approval's row lock: the same approval,
   the same dev task, still pending, and the same decision hash it was
   minted with (services/notifications/decision_hash.py). A changed diff is
   refused (:class:`StaleDiffError`) and the owner is sent to the app.
3. **Decide as the owner.** Approve goes through the one approve path
   (services/approvals.py ``ApprovalService.resolve``, with
   ``expected_hash`` re-checked under its lock), recorded as
   ``decided_by=owner``, ``resolved_by=push:<subscription>``. Reject never
   rejects from the lock screen: it marks the approval as waiting for the
   owner's reason (``payload.reject_requested``), which the question cards
   then ask for (services/dev/questions.py, kind ``reason``).
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from life_graph.core.events import EventType, event_bus
from life_graph.models.db import Approval
from life_graph.services.approvals import (
    ApprovalAlreadyResolvedError,
    ApprovalService,
    ApprovalStaleError,
)
from life_graph.services.notifications import action_tokens
from life_graph.services.notifications.action_tokens import StaleDiffError, TokenRefusedError
from life_graph.services.notifications.decision_hash import decision_hash

__all__ = [
    "AlreadyResolvedError",
    "StaleDiffError",
    "TokenRefusedError",
    "perform",
    "question_id_for",
]


class AlreadyResolvedError(Exception):
    """The approval was decided (or is being decided) elsewhere."""


def question_id_for(approval_id: Any) -> str:
    """The question-card id of an approval waiting for a reject reason."""
    return f"approval:{approval_id}"


def _who(row: Any) -> str:
    sub = getattr(row, "subscription_id", None)
    return f"push:{str(sub)[:8]}" if sub else "push"


async def _spend(session_factory: Any, raw: str, tenant_id: str, action: str, now: datetime) -> Any:
    async with session_factory() as session:
        row = await action_tokens.claim(session, raw, tenant_id=tenant_id, action=action, now=now)
        await session.commit()
        return row


async def perform(
    session_factory: Any,
    tenant_id: str,
    raw: str,
    action: str,
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Redeem one tap. Returns ``{ok, decision, title, approval_id, question_id?}``.

    Raises TokenRefusedError (401), StaleDiffError / AlreadyResolvedError
    (409), or ``ApprovalActionError`` (502) from the approve side effect.
    """
    now = now or datetime.now(UTC)
    row = await _spend(session_factory, raw, tenant_id, action, now)
    if action == "reject":
        return await _ask_reason(session_factory, row, now)
    return await _approve(session_factory, row)


async def _locked_approval(session: Any, row: Any) -> Approval:
    appr = await session.get(Approval, row.approval_id, with_for_update=True)
    if appr is None or appr.tenant_id != row.tenant_id:
        raise TokenRefusedError("wrong_approval")
    if appr.status != "pending":
        raise AlreadyResolvedError(appr.status)
    action_tokens.check_binding(row, appr, await decision_hash(appr))
    return appr


async def _ask_reason(session_factory: Any, row: Any, now: datetime) -> dict[str, Any]:
    async with session_factory() as session:
        appr = await _locked_approval(session, row)
        appr.payload = {
            **(appr.payload or {}),
            "reject_requested": {
                "at": now.isoformat(),
                "by": _who(row),
                "decided_by": "owner",
                "decision_hash": row.diff_hash,
            },
        }
        title = appr.title
        await session.commit()
    return {
        "ok": True,
        "decision": "reason_needed",
        "title": title,
        "approval_id": str(row.approval_id),
        "question_id": question_id_for(row.approval_id),
    }


async def _approve(session_factory: Any, row: Any) -> dict[str, Any]:
    async with session_factory() as session:
        await _locked_approval(session, row)
        service = ApprovalService(session)
        try:
            result = await service.resolve(
                row.tenant_id,
                str(row.approval_id),
                "approve",
                note=f"Approved from a push notification (decision {row.diff_hash[:12]})",
                resolved_by=_who(row),
                decided_by="owner",
                expected_hash=row.diff_hash,
            )
        except ApprovalStaleError:
            await session.rollback()
            raise StaleDiffError(row.diff_hash, "") from None
        except ApprovalAlreadyResolvedError as exc:
            await session.rollback()
            raise AlreadyResolvedError(str(exc)) from None
        except Exception:
            await session.rollback()
            raise
        await session.commit()
    await event_bus.emit(
        EventType.APPROVAL_RESOLVED,
        {
            "id": result["id"],
            "kind": result["kind"],
            "status": result["status"],
            "tenant_id": row.tenant_id,
            "decided_by": "owner",
        },
        source="push_action",
    )
    return {
        "ok": True,
        "decision": "approved",
        "title": result.get("title"),
        "approval_id": str(row.approval_id),
    }
