"""At startup and every 15 minutes: are the sandbox images there? (services/sandbox_images.py)

A missing image is rebuilt from the commit its tag names (bounded: one attempt
per image per hour, one rebuild at a time). Rebuilds and failures go out as
automation notices -- notification, Web Push, Telegram -- to the tenants that
get runtime-health alerts.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime

from life_graph.storage.database import async_session

logger = logging.getLogger(__name__)


async def _notify(kind: str, title: str, body: str) -> None:
    from life_graph.services.dev.automation.wiring import EventNotifier
    from life_graph.workers.runtime_health import _alert_tenants

    async with async_session() as session:
        tenants = await _alert_tenants(session, datetime.now(UTC))
    notifier = EventNotifier()
    for tenant in tenants:
        await notifier.publish(tenant, kind=kind, title=title, body=body)


async def check_sandbox_images(ctx: dict | None = None) -> dict:
    """The ARQ cron entry point."""
    from life_graph.config import settings
    from life_graph.services import sandbox_images

    if not settings.sandbox_images_check_enabled:
        return {"status": "off"}
    state = await sandbox_images.ensure(notify=_notify)
    if state["status"] != "healthy":
        logger.warning(
            "sandbox images %s: missing %s", state["status"], ", ".join(state["missing"]) or "-"
        )
    return {"status": state["status"], "missing": state["missing"]}
