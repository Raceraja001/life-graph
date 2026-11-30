"""Outcome coverage, decisions and the keep sample against the real database.

* A dev task that finished without a dispatch writing its outcome row (a team
  worker cancelled before it started) gets exactly one row, once.
* A decision records ``decided_by`` on the task's latest row.
* The weekly keep sample draws landed work, stays the same within the week,
  and an owner answer feeds the stats.
"""

from __future__ import annotations

import random
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from tests.integration.conftest import skip_on_db_error

TENANT = f"measure_{uuid.uuid4().hex[:8]}"


async def _finished_task(status: str, minutes_ago: int = 10, **props):
    from life_graph.models.db import AgentTask
    from life_graph.storage.database import async_session

    done = datetime.now(UTC) - timedelta(minutes=minutes_ago)
    task = AgentTask(
        tenant_id=TENANT, agent_name="dev_task", status=status, task_type="code_change",
        title="Add a test", instructions="Add a test", completed_at=done,
        created_at=done - timedelta(minutes=1),
        status_history=[{"status": status, "note": "cancelled before it started"}],
        properties={"kind": "dev_task", **props},
    )  # fmt: skip
    async with async_session() as s:
        s.add(task)
        await s.commit()
        return str(task.id)


async def _rows(task_id: str):
    from life_graph.models.dev_outcomes import DevOutcomeLog
    from life_graph.storage.database import async_session

    async with async_session() as s:
        return (
            (
                await s.execute(
                    select(DevOutcomeLog).where(
                        DevOutcomeLog.tenant_id == TENANT, DevOutcomeLog.task_id == task_id
                    )
                )
            )
            .scalars()
            .all()
        )


@pytest.mark.asyncio
@skip_on_db_error
async def test_a_cancelled_team_worker_gets_exactly_one_row():
    from life_graph.services.dev import outcome_log
    from life_graph.storage.database import async_session

    cancelled = await _finished_task("cancelled", origin="team_worker", team_role="worker")
    too_old = await _finished_task("cancelled", minutes_ago=60 * 30)  # nothing is backfilled
    await outcome_log.close_gaps(async_session)
    await outcome_log.close_gaps(async_session)  # idempotent

    (row,) = await _rows(cancelled)
    assert row.outcome == "cancelled" and row.start_driver is None
    assert row.properties["undispatched"] is True
    assert await _rows(too_old) == []


@pytest.mark.asyncio
@skip_on_db_error
async def test_decision_and_keep_sample_flow():
    from life_graph.models.dev_outcomes import DevOutcomeLog
    from life_graph.services.dev import keep_sample, outcome_log
    from life_graph.storage.database import async_session

    task_id = await _finished_task("completed", origin="nightly", project_name="race-app")
    assert await outcome_log.write(
        async_session,
        {
            "tenant_id": TENANT, "task_id": task_id, "task_type": "code_change",
            "outcome": "landed", "final_driver": "claude_code", "final_tier": "top",
            "properties": {"review_panel": {"verdict": "objection", "mode": "shadow"}},
        },
    )  # fmt: skip

    async with async_session() as s:
        assert await outcome_log.record_decision(
            s, TENANT, task_id, "merged", decided_by="delegate"
        )
        await s.commit()
    (row,) = await _rows(task_id)
    assert row.decided_by == "delegate" and row.owner_decision == "merged"

    async with async_session() as s:
        first = await keep_sample.current(s, TENANT, rng=random.Random(3))
    async with async_session() as s:
        again = await keep_sample.current(s, TENANT)
    assert [i["task_id"] for i in first["items"]] == [task_id]
    assert again["period"]["drawn_at"] == first["period"]["drawn_at"]
    item = first["items"][0]
    assert item["project"] == "race-app" and item["panel_verdict"] == "objection"

    async with async_session() as s:
        answered = await keep_sample.decide(s, TENANT, task_id, keep=False, note="not needed")
    assert answered["keep"] is False and answered["note"] == "not needed"
    async with async_session() as s:
        with pytest.raises(keep_sample.KeepSampleError) as err:
            await keep_sample.decide(s, TENANT, task_id, keep=True)
    assert err.value.status == 409

    async with async_session() as s:
        stats = (await keep_sample.current(s, TENANT))["stats"]
        sampled = (
            await s.execute(
                select(func.count()).where(
                    DevOutcomeLog.tenant_id == TENANT, DevOutcomeLog.keep_sampled_at.is_not(None)
                )
            )
        ).scalar_one()
    assert sampled == 1
    cell = stats["by_driver"]["claude_code"]
    assert (cell["kept"], cell["total"], cell["rate"], cell["n"]) == (0, 1, 0.0, 1)
    assert cell["note"] == "too few labels"
    # The draw stored the stratum; the overall rate is weighted by it.
    assert stats["keep_rate"]["weighted"] is True and stats["keep_rate"]["rate"] == 0.0
    (drawn,) = await _rows(task_id)
    assert drawn.properties["keep_stratum"]["size"] >= 1
    assert stats["by_source"]["nightly"]["total"] == 1
    assert stats["panel_agreement"]["veto_and_down"] == 1
    (row,) = await _rows(task_id)
    assert row.decided_by == "delegate"  # the keep answer does not rewrite the approval's decider
