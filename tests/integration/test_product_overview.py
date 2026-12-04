"""A product's overview (services/dev/product_overview.py) against real rows:
only the project's tasks, buckets, plans, spec, mockups, security, cost."""

from __future__ import annotations

import uuid

import pytest

from tests.integration.conftest import skip_on_db_error


def _task(tenant, project_id, status="completed", task_type="code_change", props=None, result=None):
    from life_graph.models.db import AgentTask

    return AgentTask(
        id=uuid.uuid4(), tenant_id=tenant, agent_name="dev_task", task_name="t", title="t",
        instructions="do it", task_type=task_type, assigned_agent="code-fixer", status=status,
        result=result, project_id=project_id,
        properties={"kind": "dev_task", "project_name": "p", **(props or {})},
    )  # fmt: skip


@pytest.mark.asyncio
@skip_on_db_error
async def test_overview_covers_only_this_project(tmp_path):
    from life_graph.models.db import Approval, VerificationRun
    from life_graph.services.dev.product_overview import project_overview
    from life_graph.storage.database import async_session

    tenant = f"prod_{uuid.uuid4().hex[:8]}"
    pid, other = uuid.uuid4(), uuid.uuid4()
    spec = "**Requirements:**\nAC-1: works — test: tests/unit/test_x.py::test_works\n"
    plan = _task(tenant, pid, task_type="plan", result={"metadata": {"spec": spec}},
                 props={"conformance": {"criteria": [{"id": "AC-1", "status": "passing"}]}})  # fmt: skip
    appr_id = uuid.uuid4()
    child = _task(
        tenant, pid, result={"cost_usd": 0.4, "metadata": {"driver": "claude_code", "model": "opus",
                                                           "landed_branch": "b"}},
        props={"plan_task_id": str(plan.id), "ui_mockup": {"state": "approved",
                                                            "approval_id": str(appr_id)}},
    )  # fmt: skip
    queued = _task(tenant, pid, status="queued", result={"metadata": {"driver": "local"}})
    foreign = _task(tenant, other, status="running")
    rows = [plan, child, queued, foreign]
    async with async_session() as s:
        s.add_all(rows)
        await s.flush()
        s.add(Approval(id=appr_id, tenant_id=tenant, kind="ui_mockup", status="approved",
                       title="Mockup", source="dev_task", source_ref=str(child.id), payload={}))  # fmt: skip
        s.add(VerificationRun(tenant_id=tenant, task_id=child.id, attempt=1, passed=True,
                              results=[{"verifier": "security_patterns_diff", "passed": True,
                                        "evidence": {"findings": []}}]))  # fmt: skip
        await s.commit()

    project = {"id": str(pid), "name": "p", "path": str(tmp_path), "scan_metadata": {}}
    async with async_session() as s:
        data = await project_overview(s, tenant, project)

    assert data["project"]["name"] == "p" and data["project"]["repo_url"] is None
    assert data["tasks"]["scanned"] == 3
    assert data["tasks"]["counts"]["landed"] == 1 and data["tasks"]["counts"]["open"] == 1
    assert data["tasks"]["counts"]["running"] == 0
    assert data["spec"]["kind"] == "plan"
    assert data["spec"]["criteria"][0]["status"] == "passing"
    [plan_row] = data["plans"]
    assert plan_row["total"] == 1 and plan_row["by_bucket"]["landed"] == 1
    [mockup] = data["mockups"]
    assert mockup["approval_status"] == "approved"
    [sec] = data["security"]
    assert sec["gate"] == "security_patterns_diff" and sec["passed"] is True
    assert data["cost_usd"] == 0.4 and data["releases"] == []
    assert {m["driver"] for m in data["models"]} == {"claude_code", "local"}
