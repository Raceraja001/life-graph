"""Web Push delivery via VAPID (pywebpush)."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import TYPE_CHECKING

from pywebpush import WebPushException, webpush
from sqlalchemy import delete, select

from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.db import PushSubscription

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

logger = logging.getLogger(__name__)

_MAX_BODY = 200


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

    async def send_to_tenant(self, tenant_id: str, title: str, body: str, url: str = "/m") -> int:
        payload = json.dumps({"title": title, "body": body[:_MAX_BODY], "url": url})

        async def same(_row: PushSubscription) -> str:
            return payload

        return await self.send_each(tenant_id, same)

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
