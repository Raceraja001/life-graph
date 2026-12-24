"""One landing at a time in a hands-free project (services/dev/landing_hold.py)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio

from tests.integration.conftest import skip_on_db_error

TENANT = f"landing_{uuid.uuid4().hex[:8]}"


@pytest_asyncio.fixture
async def rig(monkeypatch, tmp_path):
    from life_graph.api.dependencies import get_persona_service, get_project_registry
    from life_graph.config import settings
    from life_graph.models.db import AgentTask, Approval
    from life_graph.services.dev import tasks as dev_tasks
    from life_graph.storage.database import async_session

    monkeypatch.setattr(settings, "tool_fs_roots", str(tmp_path))
    await get_persona_service().seed_builtins(TENANT)
    proj = await get_project_registry().register(
        TENANT, {"name": f"proj-{uuid.uuid4().hex[:6]}", "path": str(tmp_path)}
    )
    pid = uuid.UUID(proj["id"])
    monkeypatch.setattr(settings, "driver_hands_free_projects", str(pid))

    class Rig:
        project_id = pid

        async def merge(self, *, age: timedelta = timedelta(0), **payload) -> uuid.UUID:
            async with async_session() as s:
                row = Approval(
                    tenant_id=TENANT, kind="driver_merge", title="Merge PR", status="pending",
                    source="driver_merge", source_ref=str(uuid.uuid4()),
                    payload={"project_id": str(pid), "auto_merge": True, **payload},
                    created_at=datetime.now(UTC) - age,
                )  # fmt: skip
                s.add(row)
                await s.commit()
                return row.id

        async def task(self, **props) -> uuid.UUID:
            async with async_session() as s:
                row = AgentTask(
                    tenant_id=TENANT, agent_name=dev_tasks.AGENT_NAME, status="queued",
                    project_id=pid,
                    properties={"kind": dev_tasks.KIND, "run_mode": dev_tasks.QUEUE_MODE,
                                "start_now": True, **props},
                )  # fmt: skip
                s.add(row)
                await s.commit()
                return row.id

        async def claimed(self, task_id: uuid.UUID) -> bool:
            """Whether one pass over the queue starts it."""
            while (task := await dev_tasks.claim_next_queued(async_session)) is not None:
                if task.id == task_id:
                    return True
            return False

        async def read(self, model, row_id):
            async with async_session() as s:
                return await s.get(model, row_id)

        async def settle(self, approval_id: uuid.UUID) -> None:
            async with async_session() as s:
                (await s.get(Approval, approval_id)).status = "approved"
                await s.commit()

    yield Rig()
    async with async_session() as s:
        from sqlalchemy import delete

        await s.execute(delete(AgentTask).where(AgentTask.tenant_id == TENANT))
        await s.execute(delete(Approval).where(Approval.tenant_id == TENANT))
        await s.commit()


@pytest.mark.asyncio
@skip_on_db_error
async def test_a_new_task_waits_for_the_merge_before_it_and_says_so(rig):
    from life_graph.models.db import AgentTask
    from life_graph.services.dev import landing_hold

    merge = await rig.merge()
    task = await rig.task()
    assert not await rig.claimed(task)
    assert (await rig.read(AgentTask, task)).properties["waiting"]["reason"] == landing_hold.REASON
    await rig.settle(merge)
    assert await rig.claimed(task)
    assert "waiting" not in (await rig.read(AgentTask, task)).properties


@pytest.mark.asyncio
@skip_on_db_error
@pytest.mark.parametrize(
    "props", [{"continuation": {"rounds": 0}}, {"conflict_request": {"round": 1}}]
)
async def test_work_on_an_open_change_never_waits(rig, props):
    await rig.merge()
    assert await rig.claimed(await rig.task(**props))


@pytest.mark.asyncio
@skip_on_db_error
@pytest.mark.parametrize(
    ("age", "payload"),
    [
        (timedelta(minutes=16), {}),  # stuck: holds nobody up for long
        (timedelta(0), {"auto_merge": False}),
        (timedelta(0), {"autonomy": {"policy_note": "needs review: deletes a file"}}),
        (timedelta(0), {"clash": {"state": "needs_you"}}),
    ],
)
async def test_a_merge_that_waits_for_a_person_holds_nobody_up(rig, age, payload):
    await rig.merge(age=age, **payload)
    assert await rig.claimed(await rig.task())


@pytest.mark.asyncio
@skip_on_db_error
async def test_a_merge_waiting_for_its_recheck_still_goes_first(rig):
    from life_graph.services.dev import hands_free

    await rig.merge(autonomy={"policy_note": f"needs review: {hands_free.STALE}"})
    assert not await rig.claimed(await rig.task())


@pytest.mark.asyncio
@skip_on_db_error
async def test_other_projects_are_as_before(rig, monkeypatch):
    from life_graph.config import settings

    monkeypatch.setattr(settings, "driver_hands_free_projects", "")
    await rig.merge()
    assert await rig.claimed(await rig.task())


@pytest.mark.asyncio
@skip_on_db_error
async def test_the_pull_request_jobs_take_turns():
    from life_graph.workers.pr_turn import pr_turn

    async with pr_turn() as first:
        assert first
        async with pr_turn() as second:
            assert not second
        async with pr_turn(wait_seconds=1) as third:
            assert not third
    with pytest.raises(RuntimeError):
        async with pr_turn() as after:
            assert after
            raise RuntimeError("the job failed")
    async with pr_turn() as again:
        assert again  # a failed job gives its turn back
