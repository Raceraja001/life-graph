"""Notify the user when a new approval needs them.

driver_pr, driver_merge, driver_plan and driver_deploy all land in the same
``approvals`` table (see services/approvals.py), but until this, none of them
told anyone they existed — a human only found out by opening the dashboard
or asking. Modelled on push_delivery.py / telegram_delivery.py (which do the
same job for BRIEF_COMPOSED): one handler covering both channels, since an
approval needing someone is exactly the kind of thing that should reach
whichever one they have configured, not just whichever one happened to be
built first.
"""

from __future__ import annotations

import asyncio
import logging

from life_graph.core.events import Event, EventType, event_bus
from life_graph.services.notifications.approval_push import push_approval
from life_graph.storage.database import async_session
from life_graph.watchers.channels.telegram_channel import TelegramChannel

logger = logging.getLogger(__name__)

_MOBILE_APPROVALS_URL = "/m/approvals"
#: Waiting for an approval filed in a not-yet-committed transaction.
_VISIBLE_ATTEMPTS = 3
_VISIBLE_DELAY_S = 2.0


class ApprovalNotificationHandler:
    """Subscribes to APPROVAL_FILED and pushes/Telegrams a summary."""

    def __init__(self, session_factory=None, push=None, channel=None) -> None:  # noqa: ANN001
        self._subscribed = False
        self._pending: set[asyncio.Task] = set()
        self._session_factory = session_factory or async_session
        if push is None:
            from life_graph.services.notifications.webpush import PushService

            push = PushService(self._session_factory)
        self._push = push
        self._channel = channel or TelegramChannel(session_factory=self._session_factory)

    def subscribe(self) -> None:
        if self._subscribed:
            return
        event_bus.subscribe(EventType.APPROVAL_FILED, self._on_approval_filed)
        self._subscribed = True

    async def _on_approval_filed(self, event: Event) -> None:
        data = event.payload
        tenant_id = data.get("tenant_id")
        if not tenant_id:
            return
        title = data.get("title") or "Approval needed"
        # `detail` is deliberately the full approval detail (by this point
        # already the real content — the spec, the deploy command, etc. —
        # not just a description of the step), truncated for a push/chat
        # message rather than a full review surface.
        detail = (data.get("detail") or "")[:500]

        try:
            await self._send_push(tenant_id, data, title, detail)
        except Exception:
            logger.warning("Push delivery of approval notification failed", exc_info=True)

        try:
            await self._channel.send(
                config={},
                tenant_id=tenant_id,
                # Not "info" (that's forced silent) and not "critical" (reserved
                # for actual incidents) -- this needs attention, soon, but isn't
                # an emergency.
                severity="important",
                title=title,
                details=detail,
                watcher_name=None,
            )
        except Exception:
            logger.warning("Telegram delivery of approval notification failed", exc_info=True)

    async def _send_push(self, tenant_id: str, data: dict, title: str, detail: str) -> None:
        """With Approve / Reject buttons when the event names a pending approval
        (services/notifications/approval_push.py); else the plain notice.

        Some producers emit before their transaction commits, so the approval
        may not be readable yet: then a background retry waits for it
        (:meth:`_push_when_visible`) instead of holding up the producer.
        """
        approval_id = data.get("approval_id")
        if approval_id and hasattr(self._push, "send_each"):
            if await self._push_with_buttons(tenant_id, str(approval_id), title, detail):
                return
            task = asyncio.create_task(
                self._push_when_visible(tenant_id, str(approval_id), title, detail)
            )
            self._pending.add(task)
            task.add_done_callback(self._pending.discard)
            return
        await self._push.send_to_tenant(
            tenant_id, title, detail, _MOBILE_APPROVALS_URL, kind="approval"
        )

    async def _push_with_buttons(
        self, tenant_id: str, approval_id: str, title: str, detail: str
    ) -> bool:
        sent = await push_approval(
            self._push, self._session_factory, tenant_id, approval_id, title, detail
        )
        return sent is not None

    async def _push_when_visible(
        self,
        tenant_id: str,
        approval_id: str,
        title: str,
        detail: str,
        *,
        attempts: int = _VISIBLE_ATTEMPTS,
        delay: float = _VISIBLE_DELAY_S,
    ) -> None:
        """Retry the button push a few times, then fall back to the plain notice."""
        try:
            for _ in range(attempts):
                await asyncio.sleep(delay)
                if await self._push_with_buttons(tenant_id, approval_id, title, detail):
                    return
            await self._push.send_to_tenant(
                tenant_id, title, detail, _MOBILE_APPROVALS_URL, kind="approval"
            )
        except Exception:
            logger.warning("Push delivery of approval notification failed", exc_info=True)


approval_notification_handler = ApprovalNotificationHandler()
