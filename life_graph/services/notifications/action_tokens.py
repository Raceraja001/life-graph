"""Single-use tokens behind the Approve / Reject buttons of an approval push.

race-app docs/research/2026-11-30-feature-scan, item 2 (ntfy's ``http``
action and race-app's own ``/notify/actions`` token, ported as an idea). A
push for a pending approval carries one token per button. Each token is:

* **bound** to the tenant, the approval, its dev task, the decision hash the
  owner was notified about (services/notifications/decision_hash.py) and the
  one decision its button makes -- an Approve token cannot reject;
* **short-lived** (``push_action_token_minutes``) and **single-use**: the row
  is locked, checked and marked used in one transaction, so a second tap (or
  a replay) is refused;
* **never stored or logged**: only its SHA-256 is kept, it travels in a
  request body (never a URL), and refusals name a reason, never the token;
* **gone with its device**: once the subscription it was sent to is removed
  (the device was signed out), its buttons are refused.

Redeeming it (api/push.py ``POST /push/actions``) decides as ``owner``: the
token was minted only into the owner's own device subscriptions.
"""

from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.models.db import PushActionToken, PushSubscription

if TYPE_CHECKING:
    import uuid

    from sqlalchemy.ext.asyncio import AsyncSession

DECISIONS = ("approve", "reject")
#: Raw tokens are 32 random bytes, url-safe base64 (43 characters).
_TOKEN_BYTES = 32
MAX_TOKEN_CHARS = 200


class TokenRefusedError(Exception):
    """The token cannot be used; ``reason`` is a short code safe to show and log."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def hash_token(raw: str) -> str:
    """SHA-256 hex of a raw token: the only form ever stored."""
    return hashlib.sha256(raw.encode()).hexdigest()


def mint(
    session: AsyncSession,
    *,
    tenant_id: str,
    approval_id: uuid.UUID,
    task_id: str | None,
    diff_hash: str,
    decision: str,
    now: datetime,
    ttl: timedelta,
    subscription_id: uuid.UUID | None = None,
) -> str:
    """Add a token row to *session* and return the raw token (the caller commits)."""
    if decision not in DECISIONS:
        raise ValueError(f"unknown decision {decision!r}")
    raw = secrets.token_urlsafe(_TOKEN_BYTES)
    session.add(
        PushActionToken(
            tenant_id=tenant_id,
            token_hash=hash_token(raw),
            approval_id=approval_id,
            task_id=task_id,
            diff_hash=diff_hash,
            decision=decision,
            subscription_id=subscription_id,
            expires_at=now + ttl,
        )
    )
    return raw


def check(row: Any, *, tenant_id: str, action: str, now: datetime) -> None:
    """Refuse a token row that is not usable for *action* by *tenant_id* now."""
    if row is None:
        raise TokenRefusedError("invalid")
    if row.tenant_id != tenant_id:
        raise TokenRefusedError("invalid")
    if row.used_at is not None:
        raise TokenRefusedError("used")
    expires = row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=UTC)
    if expires <= now:
        raise TokenRefusedError("expired")
    if row.decision != action:
        raise TokenRefusedError("wrong_action")


async def claim(
    session: AsyncSession, raw: str, *, tenant_id: str, action: str, now: datetime
) -> PushActionToken:
    """Lock, check and spend the token (``used_at`` = *now*); the caller commits.

    Raises :class:`TokenRefusedError` (``invalid`` / ``used`` / ``expired`` /
    ``wrong_action`` / ``device_removed``). A malformed token is ``invalid`` without a lookup.
    """
    if not raw or len(raw) > MAX_TOKEN_CHARS or action not in DECISIONS:
        raise TokenRefusedError("invalid")
    row = (
        await session.execute(
            select(PushActionToken)
            .where(PushActionToken.token_hash == hash_token(raw))
            .with_for_update()
        )
    ).scalar_one_or_none()
    check(row, tenant_id=tenant_id, action=action, now=now)
    if row.subscription_id is not None:
        device = await session.execute(
            select(PushSubscription.id).where(PushSubscription.id == row.subscription_id)
        )
        if device.scalar_one_or_none() is None:
            raise TokenRefusedError("device_removed")
    row.used_at = now
    return row


def check_binding(row: Any, appr: Any, current_hash: str) -> None:
    """Refuse when the approval is not the one the token was minted for, or it changed.

    Raises :class:`TokenRefusedError` (``wrong_approval``) or :class:`StaleDiffError`.
    """
    if appr is None or appr.id != row.approval_id or appr.tenant_id != row.tenant_id:
        raise TokenRefusedError("wrong_approval")
    task_id = (appr.payload or {}).get("task_id")
    if (str(task_id) if task_id else None) != row.task_id:
        raise TokenRefusedError("wrong_approval")
    if current_hash != row.diff_hash:
        raise StaleDiffError(row.diff_hash, current_hash)


class StaleDiffError(Exception):
    """What the approval decides changed since the push was sent."""

    def __init__(self, minted: str, current: str) -> None:
        super().__init__("stale_diff")
        self.minted = minted
        self.current = current
