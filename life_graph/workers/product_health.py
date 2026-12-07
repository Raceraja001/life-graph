"""Every 5 minutes: do the live products answer? (services/dev/deploy/health.py)"""

from __future__ import annotations

from life_graph.config import settings
from life_graph.services.dev.deploy import health
from life_graph.storage.database import async_session


async def check_live_products(ctx: dict | None = None) -> dict:
    """Alert once when a live product stops answering, and once when it is back."""
    return await health.check_live(async_session) if settings.product_deploy_enabled else {}
