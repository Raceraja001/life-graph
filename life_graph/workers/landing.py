"""Merge fresh agent pull requests as soon as GitHub's checks are green.

docs/specs/hands-free-projects.md, AC-14. The 15-minute ``sync_dev_task_prs`` job made
each green pull request wait for the next quarter of an hour, so a queue of small fixes
landed one per quarter. Older pull requests stay with that job.
"""

from __future__ import annotations

from life_graph.services.approvals import retry_auto_merges
from life_graph.storage.database import async_session

FRESH_DAYS = 1 / 24


async def land_fresh_merges(ctx: dict) -> dict:
    """Every minute: the same retry, checks and trust rules as the 15-minute job."""
    return await retry_auto_merges(async_session, max_age_days=FRESH_DAYS)
