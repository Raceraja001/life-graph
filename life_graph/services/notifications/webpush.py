"""Web Push delivery via VAPID (pywebpush).

Every push names its kind (services/notifications/push_policy.py), which sets
its ``Urgency`` and ``TTL``, and is written once to ``push_log``; the payload
carries that row's id as ``seq``. A device that missed pushes (a gap in
``seq``, or it was offline) asks :meth:`PushService.missed` for the ones that
have not expired yet.
"""

from __future__ import annotations

import asyncio
import hmac
import json
import logging
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from pywebpush import WebPushException, webpush
from sqlalchemy import delete, select

from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.db import PushLogEntry, PushSubscription
from life_graph.services.notifications.push_policy import policy

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

logger = logging.getLogger(__name__)

_MAX_BODY = 200
#: At most this many missed pushes come back in one catch-up.
MISSED_LIMIT = 20


class PushService:
    """Persist push subscriptions and deliver Web Push notifications."""

    def __init__(self, session_factory) -> None:
        self._session_factory = session_factory

    async def save_subscription(self, sub: dict, user_agent: str | None = None) -> None:
        tenant_id = get_current_tenant_id()
        endpoint = sub["endpoint"]
        keys = sub.get("keys", sub)
        async with self._session_factory() as session:
            existing = await session.execute(
                select(PushSubscription).where(PushSubscription.endpoint == endpoint)
            )
            row = existing.scalar_one_or_none()
            if row is None:
                session.add(
                    PushSubscription(
                        tenant_id=tenant_id,
                        endpoint=endpoint,
                        p256dh=keys["p256dh"],
                        auth=keys["auth"],
                        user_agent=user_agent,
                    )
                )
            else:
                row.tenant_id = tenant_id
                row.p256dh = keys["p256dh"]
                row.auth = keys["auth"]
                row.user_agent = user_agent
            await session.commit()

    async def delete_subscription(self, endpoint: str) -> None:
        tenant_id = get_current_tenant_id()
        async with self._session_factory() as session:
            await session.execute(
                delete(PushSubscription).where(
                    PushSubscription.endpoint == endpoint,
                    PushSubscription.tenant_id == tenant_id,
                )
            )
            await session.commit()

    async def send_to_tenant(
        self, tenant_id: str, title: str, body: str, url: str = "/m", *, kind: str = "info"
    ) -> int:
        """One notice to every device of the tenant, with *kind*'s urgency and TTL."""
        pol = policy(kind)
        seq = await self.record(tenant_id, kind, title, body, url)
        data: dict = {"title": title, "body": body[:_MAX_BODY], "url": url, "kind": kind}
        if seq is not None:
            data["seq"] = seq
        payload = json.dumps(data)

        async def same(_row: PushSubscription) -> str:
            return payload

        return await self.send_each(tenant_id, same, ttl=pol.ttl_seconds, urgency=pol.urgency)

    async def record(
        self,
        tenant_id: str,
        kind: str,
        title: str,
        body: str,
        url: str,
        *,
        ttl_seconds: int | None = None,
    ) -> int | None:
        """Write one push to ``push_log``; its id (the payload's ``seq``), or None.

        Best-effort: a push still goes out when this fails. Expired rows of the
        tenant are pruned on the way.
        """
        pol = policy(kind)
        now = datetime.now(UTC)
        ttl = ttl_seconds if ttl_seconds is not None else pol.ttl_seconds
        try:
            async with self._session_factory() as session:
                await session.execute(
                    delete(PushLogEntry).where(
                        PushLogEntry.tenant_id == tenant_id, PushLogEntry.expires_at < now
                    )
                )
                row = PushLogEntry(
                    tenant_id=tenant_id,
                    kind=kind if kind in ("approval", "report", "info") else "info",
                    urgency=pol.urgency,
                    title=title[:500],
                    body=body[:_MAX_BODY],
                    url=url[:500],
                    created_at=now,
                    expires_at=now + timedelta(seconds=ttl),
                )
                session.add(row)
                await session.commit()
                return int(row.id)
        except Exception:  # noqa: BLE001 -- catch-up is a nicety; the push still goes out
            logger.warning("Push log write failed", exc_info=True)
            return None

    async def missed(
        self, tenant_id: str, endpoint: str, auth: str, since: int | None
    ) -> dict | None:
        """Unexpired pushes after *since* for the device that proves it is subscribed.

        The device proves it with its subscription's endpoint and ``auth``
        secret (only the browser and this server know it). None when no such
        subscription exists on this tenant. With *since* None (a device that
        has no cursor yet) nothing is replayed: only the latest ``seq``.
        Returns ``{"latest": int, "items": [{seq, kind, title, body, url, at}]}``.
        """
        now = datetime.now(UTC)
        async with self._session_factory() as session:
            sub = (
                await session.execute(
                    select(PushSubscription).where(
                        PushSubscription.endpoint == endpoint,
                        PushSubscription.tenant_id == tenant_id,
                    )
                )
            ).scalar_one_or_none()
            if sub is None or not hmac.compare_digest(sub.auth.encode(), auth.encode()):
                return None
            latest = (
                await session.execute(
                    select(PushLogEntry.id)
                    .where(PushLogEntry.tenant_id == tenant_id)
                    .order_by(PushLogEntry.id.desc())
                    .limit(1)
                )
            ).scalar_one_or_none()
            items: list[dict] = []
            if since is not None:
                rows = (
                    (
                        await session.execute(
                            select(PushLogEntry)
                            .where(
                                PushLogEntry.tenant_id == tenant_id,
                                PushLogEntry.id > since,
                                PushLogEntry.expires_at > now,
                            )
                            .order_by(PushLogEntry.id.desc())
                            .limit(MISSED_LIMIT)
                        )
                    )
                    .scalars()
                    .all()
                )
                items = [
                    {
                        "seq": r.id,
                        "kind": r.kind,
                        "title": r.title,
                        "body": r.body,
                        "url": r.url,
                        "at": r.created_at.isoformat(),
                    }
                    for r in reversed(rows)
                ]
        return {"latest": int(latest or 0), "items": items}

    async def send_each(
        self,
        tenant_id: str,
        payload_for: Callable[[PushSubscription], Awaitable[str | None]],
        *,
        ttl: int | None = None,
        urgency: str | None = None,
    ) -> int:
        """Deliver a payload built per subscription (None skips that device).

        For pushes whose payload differs per device -- an approval's buttons
        carry a token minted for that one subscription
        (services/notifications/approval_push.py). *ttl* (seconds) and
        *urgency* (RFC 8030 ``very-low``..``high``) are passed to the push
        service when given. Returns how many devices it reached.
        """
        if not settings.vapid_private_key:
            logger.warning("VAPID private key unset; skipping push")
            return 0
        extra: dict = {}
        if ttl is not None:
            extra["ttl"] = ttl
        if urgency:
            extra["headers"] = {"Urgency": urgency}
        async with self._session_factory() as session:
            rows = (
                (
                    await session.execute(
                        select(PushSubscription).where(PushSubscription.tenant_id == tenant_id)
                    )
                )
                .scalars()
                .all()
            )
            delivered = 0
            dead: list[str] = []
            for row in rows:
                payload = await payload_for(row)
                if payload is None:
                    continue
                sub_info = {
                    "endpoint": row.endpoint,
                    "keys": {"p256dh": row.p256dh, "auth": row.auth},
                }
                try:
                    await asyncio.to_thread(
                        webpush,
                        sub_info,
                        payload,
                        vapid_private_key=settings.vapid_private_key,
                        vapid_claims={"sub": settings.vapid_subject},
                        **extra,
                    )
                    delivered += 1
                except WebPushException as exc:
                    status = getattr(getattr(exc, "response", None), "status_code", None)
                    if status in (404, 410):
                        dead.append(row.endpoint)
                    else:
                        logger.warning("Web push failed for %s: %s", row.endpoint[:40], status)
                except Exception as exc:  # best-effort: one flaky endpoint never aborts the batch
                    # Transport-level failure (ConnectionError, Timeout, DNS, ...) isn't a
                    # WebPushException — never let one flaky endpoint abort the whole batch.
                    logger.warning(
                        "Web push transport error for %s: %s", row.endpoint[:40], type(exc).__name__
                    )
                    continue
            if dead:
                await session.execute(
                    delete(PushSubscription).where(PushSubscription.endpoint.in_(dead))
                )
                await session.commit()
            return delivered
