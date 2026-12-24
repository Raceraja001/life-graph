"""One job at a time works on the agents' open pull requests.

Merging them (workers/landing.py every minute, ``sync_dev_task_prs`` on the quarter
hour) and watching them (``poll_pr_feedback``) read an approval, spend seconds on
GitHub, and write it back. Side by side they lose each other's notes, and two merge
rounds could each land a change that was never checked with the other's.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from sqlalchemy import text

from life_graph.storage.database import engine

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

LOCK_SQL = "SELECT pg_try_advisory_lock(hashtext('dev_pr_turn'))"
UNLOCK_SQL = "SELECT pg_advisory_unlock(hashtext('dev_pr_turn'))"


@asynccontextmanager
async def pr_turn(wait_seconds: float = 0) -> AsyncIterator[bool]:
    """Yields whether it is this job's turn, after at most *wait_seconds*.

    A session-level lock on its own connection: it ends with the process too.
    """
    async with engine.connect() as raw:
        # No open transaction while the job runs (idle_in_transaction_session_timeout).
        conn = await raw.execution_options(isolation_level="AUTOCOMMIT")
        until = asyncio.get_running_loop().time() + wait_seconds
        while not (mine := bool(await conn.scalar(text(LOCK_SQL)))):
            if asyncio.get_running_loop().time() >= until:
                break
            await asyncio.sleep(1)
        try:
            yield mine
        finally:
            if mine:
                await conn.execute(text(UNLOCK_SQL))
