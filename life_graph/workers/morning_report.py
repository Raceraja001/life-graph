"""Every 5 minutes: is a tenant's morning report due? (services/morning_report)."""

from __future__ import annotations

from life_graph.services.morning_report.service import tick


async def send_morning_reports(ctx: dict | None = None) -> dict:
    """The ARQ cron entry point: once a day per tenant, at morning_report_time."""
    return await tick()
