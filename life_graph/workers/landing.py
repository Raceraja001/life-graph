"""Merge fresh agent pull requests as soon as GitHub's checks are green.

docs/specs/hands-free-projects.md, AC-14. The 15-minute ``sync_dev_task_prs`` job made
each green pull request wait for the next quarter of an hour, so a queue of small fixes
landed one per quarter. Older pull requests stay with that job.
"""

from __future__ import annotations

from life_graph.services.approvals import retry_auto_merges
from life_graph.services.dev import hands_free
from life_graph.storage.database import async_session
from life_graph.workers.pr_turn import pr_turn

FRESH_DAYS = 1 / 24


async def land_fresh_merges(ctx: dict) -> dict:
    """Every minute, for hands-free projects: the 15-minute job's retry, checks and rules."""
    async with pr_turn() as mine:
        if not mine:
            return {"skipped": "another job is at the pull requests"}
        return await retry_auto_merges(
            async_session, max_age_days=FRESH_DAYS, only_project=hands_free.on
        )
