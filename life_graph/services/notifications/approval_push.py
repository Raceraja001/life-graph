"""An approval's Web Push with one-tap Approve / Reject buttons.

race-app docs/research/2026-11-30-feature-scan, item 2. The plain
``{title, body, url}`` push (services/notifications/webpush.py) becomes, for a
pending approval, a payload per device that also carries:

* ``kind: "approval"``, ``approvalId``, ``taskId`` and ``diffHash`` -- what
  the owner is being asked to decide (services/notifications/decision_hash.py);
* ``actions``: Approve and "Reject…" (Reject never rejects silently: the
  phone marks the approval as waiting for a reason and opens the app to ask);
* ``actionTokens``: one single-use token per button, minted for that device's
  subscription (services/notifications/action_tokens.py).

Sent with ``Urgency: high`` and a TTL equal to the tokens' lifetime, so a
push delivered after its buttons expired is dropped by the push service.
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from life_graph.config import settings
from life_graph.models.db import Approval
from life_graph.services.notifications import action_tokens
from life_graph.services.notifications.decision_hash import decision_hash

if TYPE_CHECKING:
    from life_graph.services.notifications.webpush import PushService

logger = logging.getLogger(__name__)

MOBILE_APPROVALS_URL = "/m/approvals"
_MAX_BODY = 200
ACTIONS = [
    {"action": "approve", "title": "Approve"},
    {"action": "reject", "title": "Reject…"},
]


def build_payload(
    *,
    title: str,
    body: str,
    approval_id: str,
    task_id: str | None,
    diff_hash: str,
    tokens: dict[str, str],
) -> dict[str, Any]:
    """The push payload for one device (see the module doc)."""
    return {
        "title": title,
        "body": body[:_MAX_BODY],
        "url": MOBILE_APPROVALS_URL,
        "kind": "approval",
        "approvalId": approval_id,
        "taskId": task_id,
        "diffHash": diff_hash,
        "actions": [dict(a) for a in ACTIONS],
        "actionTokens": dict(tokens),
    }


def token_ttl() -> timedelta:
    return timedelta(minutes=max(1, int(settings.push_action_token_minutes)))


async def push_approval(
    push: PushService,
    session_factory: Any,
    tenant_id: str,
    approval_id: str,
    title: str,
    body: str,
    *,
    now: datetime | None = None,
) -> int | None:
    """Push *approval_id* with buttons; devices reached, or None when it cannot.

    None (the caller sends the plain notice instead) when the approval is not
    this tenant's, or is no longer pending.
    """
    try:
        pk = uuid.UUID(str(approval_id))
    except ValueError:
        return None
    async with session_factory() as session:
        appr = await session.get(Approval, pk)
        if appr is None or appr.tenant_id != tenant_id or appr.status != "pending":
            return None
        current = await decision_hash(appr)
        raw_task = (appr.payload or {}).get("task_id")
    task_id = str(raw_task) if raw_task else None
    ttl = token_ttl()
    minted_at = now or datetime.now(UTC)

    async def payload_for(row: Any) -> str:
        async with session_factory() as session:
            tokens = {
                decision: action_tokens.mint(
                    session,
                    tenant_id=tenant_id,
                    approval_id=pk,
                    task_id=task_id,
                    diff_hash=current,
                    decision=decision,
                    now=minted_at,
                    ttl=ttl,
                    subscription_id=getattr(row, "id", None),
                )
                for decision in action_tokens.DECISIONS
            }
            await session.commit()
        return json.dumps(
            build_payload(
                title=title,
                body=body,
                approval_id=str(pk),
                task_id=task_id,
                diff_hash=current,
                tokens=tokens,
            )
        )

    return await push.send_each(
        tenant_id, payload_for, ttl=int(ttl.total_seconds()), urgency="high"
    )
