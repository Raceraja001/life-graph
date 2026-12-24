"""POST /dev/ask against the database: one tenant's records only, and nothing written."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select

from life_graph.main import app
from life_graph.models.db import AgentTask, Approval, VerificationRun
from life_graph.storage.database import async_session
from tests.integration.conftest import skip_on_db_error

MINE, OTHER = f"ask_{uuid.uuid4().hex[:8]}", f"ask_{uuid.uuid4().hex[:8]}"


async def _failed_task(tenant: str, title: str) -> None:
    async with async_session() as s:
        task = AgentTask(
            tenant_id=tenant,
            agent_name="dev_task",
            task_name=title,
            title=title,
            status="failed",
            error="Verification failed",
            completed_at=datetime.now(UTC),
            properties={"kind": "dev_task", "project_name": "demo"},
        )
        s.add(task)
        await s.flush()
        results = [{"verifier": "tests_pass", "passed": False}]
        s.add(VerificationRun(tenant_id=tenant, task_id=task.id, passed=False, results=results))
        opened = {"kind": "driver_pr", "title": f"Open {title}", "source": "test"}
        s.add(Approval(tenant_id=tenant, status="pending", **opened))
        await s.commit()


async def _rows() -> list[int]:
    async with async_session() as s:
        return [
            await s.scalar(select(func.count()).select_from(m).where(m.tenant_id == MINE))
            for m in (AgentTask, Approval, VerificationRun)
        ]


@skip_on_db_error
async def test_it_answers_from_this_tenants_records_and_writes_nothing():
    await _failed_task(MINE, "Mine")
    await _failed_task(OTHER, "Theirs")
    before = await _rows()
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test", headers={"X-Tenant-ID": MINE}
    ) as c:
        failed = await c.post("/api/v1/dev/ask", json={"question": "What failed, and why?"})
        needs = await c.post("/api/v1/dev/ask", json={"question": "What needs me?"})
        shown = {"inbox": [], "running": []}
        empty = await c.post("/api/v1/dev/ask", json={"question": "What needs me?", "app": shown})
        bad = await c.post("/api/v1/dev/ask", json={"question": "x" * 501})
    assert failed.status_code == 200, failed.text
    data = failed.json()["data"]
    assert [i["title"] for i in data["items"]] == ["Mine"]
    assert "the project's tests did not pass" in data["answer"]
    assert [i["title"] for i in needs.json()["data"]["items"]] == ["Open Mine"]
    assert empty.json()["data"]["answer"] == "Nothing needs you right now."
    assert bad.status_code == 422
    assert await _rows() == before
