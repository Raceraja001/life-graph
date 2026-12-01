"""Daily: draft review lessons into projects' AGENTS.md (services/dev/review_lessons.py).

Drafts are ordinary dev tasks that wait for their turn; each lands only by the
owner's own approval. Off with ``LIFE_GRAPH_REVIEW_LESSONS_ENABLED=false``.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any

from life_graph.config import settings
from life_graph.core.tenant import set_tenant_context
from life_graph.runtime import get_project_registry
from life_graph.services.dev import review_lessons
from life_graph.services.dev.tasks import create_dev_task
from life_graph.services.morning_report.service import tenants
from life_graph.storage.database import async_session

logger = logging.getLogger(__name__)


async def draft_review_lessons(ctx: dict | None = None) -> dict[str, Any]:
    """The ARQ cron entry point: one sweep per tenant."""
    if not settings.review_lessons_enabled:
        return {"status": "off"}
    out: dict[str, Any] = {}
    for tenant_id in await tenants(datetime.now(UTC)):
        try:
            set_tenant_context(tenant_id, "system")
            out[tenant_id] = await review_lessons.sweep(
                async_session,
                tenant_id,
                create_task=create_dev_task,
                projects=get_project_registry().get_by_id,
            )
        except Exception as exc:  # noqa: BLE001 — one tenant never stops the rest
            logger.exception("review lessons failed for %s", tenant_id)
            out[tenant_id] = f"error: {str(exc)[:200]}"
    return out
