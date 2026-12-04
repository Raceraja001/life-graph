"""Quality layers 3 and 4 (services/dev/quality): the nightly trend snapshot and
the hourly weekly-audit tick (collect finished audits, queue when due)."""

from __future__ import annotations

from life_graph.services.dev.quality import jobs
from life_graph.storage.database import async_session


async def run_quality_trends(ctx: dict | None = None) -> dict:
    """The ARQ cron entry point: one snapshot per active project."""
    return await jobs.run_trends(async_session)


async def tick_quality_audits(ctx: dict | None = None) -> dict:
    """The ARQ cron entry point: collect finished audits, queue this week's when due."""
    return await jobs.tick_audits(async_session)
