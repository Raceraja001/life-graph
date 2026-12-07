"""The spec writer end to end against real rows: write, rewrite once, decide, version."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest
import pytest_asyncio

from tests.integration.conftest import skip_on_db_error
from tests.unit.test_product_spec import answer, crit


@pytest_asyncio.fixture
async def product(tmp_path):
    from life_graph.models.db import Project
    from life_graph.storage.database import async_session

    tenant, pid = f"spec_{uuid.uuid4().hex[:8]}", uuid.uuid4()
    try:
        async with async_session() as s:
            s.add(Project(id=pid, tenant_id=tenant, name="App", path=str(tmp_path),
                          scan_metadata={"sandbox_toolchain": "bun"}))  # fmt: skip
            await s.commit()
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"no database: {exc}")
    return tenant, {"id": str(pid), "name": "App", "path": str(tmp_path), "scan_metadata": {}}


async def _write(tenant, task_id, *outputs):
    """Run step 6 for the task with a driver that answers *outputs* in turn."""
    from life_graph.drivers.base import DriverResult
    from life_graph.drivers.product_spec_step import ProductSpecMixin
    from life_graph.models.db import AgentTask
    from life_graph.storage.database import async_session

    answers = list(outputs)

    class Step(ProductSpecMixin):
        _session_factory = staticmethod(async_session)
        drives = 0

        async def _drive(self, *_a, **_k):
            self.drives += 1
            return DriverResult(success=True, output=answers.pop(0), cost_usd=0.1), 2

        async def _noop(self, *_a, **_k): ...

        _book_spend = _end_transaction = _emit = _noop

    run = SimpleNamespace(
        tenant_id=tenant, task_id=task_id, session=None, driver=None, workdir=None,
        packet=SimpleNamespace(instruction="x"),
        result=DriverResult(success=True, output=answers.pop(0), cost_usd=0.1),
    )  # fmt: skip
    step = Step()
    await step._file_product_spec(run)
    async with async_session() as s:
        task = await s.get(AgentTask, uuid.UUID(task_id))
        task.status = "completed" if run.result.success else "failed"
        task.error = run.result.error
        task.result = {"metadata": run.result.metadata}
        await s.commit()
    return step, run.result


async def _overview(tenant, project):
    from life_graph.services.dev.product_overview import project_overview
    from life_graph.storage.database import async_session

    async with async_session() as s:
        return await project_overview(s, tenant, project)


async def _resolve(tenant, approval_id, decision, note=None, who="owner"):
    from life_graph.services.approvals import ApprovalService
    from life_graph.storage.database import async_session

    async with async_session() as s:
        await ApprovalService(s).resolve(
            tenant, approval_id, decision, note=note, resolved_by=who, decided_by=who
        )
        await s.commit()


@pytest.mark.asyncio
@skip_on_db_error
async def test_spec_lifecycle(product):
    from life_graph.services.approvals import ApprovalReasonRequiredError
    from life_graph.services.dev import product_spec_flow as flow
    from life_graph.services.dev.review_lessons import OwnerOnlyApprovalError
    from life_graph.storage.database import async_session

    tenant, project = product
    first = await flow.start(async_session, tenant, project, idea="share my week")
    with pytest.raises(flow.SpecStateError):
        await flow.start(async_session, tenant, project, idea="something else")
    assert (await _overview(tenant, project))["spec"]["status"] == "writing"

    # A vague criterion costs exactly one rewrite.
    step, result = await _write(
        tenant, first["id"], answer([crit("It is easy")]), answer([crit(), crit("Copies 1 link")])
    )
    assert step.drives == 1 and result.success and result.cost_usd == pytest.approx(0.2)
    data = await _overview(tenant, project)
    spec = data["spec"]
    assert (spec["status"], spec["version"]) == ("pending", 1)
    assert [c["id"] for c in spec["criteria"]] == ["AC-1", "AC-2"]
    assert data["approved_specs"] == [] and data["tasks"]["counts"]["waiting"] == 0

    for decision in ("approve", "reject"):
        with pytest.raises(OwnerOnlyApprovalError):
            await _resolve(tenant, spec["approval_id"], decision, "ok", who="delegate")
    with pytest.raises(ApprovalReasonRequiredError):
        await _resolve(tenant, spec["approval_id"], "reject")
    with pytest.raises(flow.SpecStateError):
        async with async_session() as s:
            await flow.bind_criteria(s, tenant, project["id"], ["AC-1"])

    # Asking for changes writes version 2; a kept criterion keeps its id.
    await _resolve(tenant, spec["approval_id"], "reject", "no links please")
    spec = (await _overview(tenant, project))["spec"]
    assert (spec["status"], spec["version"], spec["feedback"]) == ("writing", 2, "no links please")
    await _write(tenant, spec["task_id"], "not json", "still not json")
    assert (await _overview(tenant, project))["spec"]["status"] == "failed"
    again = await flow.start(async_session, tenant, project, retry=True)
    await _write(tenant, again["id"], answer([crit(ac_id="AC-1"), crit("Shows 0 of 7 days")]))
    spec = (await _overview(tenant, project))["spec"]
    assert spec["version"] == 2 and [c["id"] for c in spec["criteria"]] == ["AC-1", "AC-3"]

    # Approval records the version, drafts the tests and starts nothing.
    await _resolve(tenant, spec["approval_id"], "approve")
    data = await _overview(tenant, project)
    assert data["spec"]["approved_version"] == 2 and data["tasks"]["scanned"] == 3
    assert "bun:test" in data["spec"]["test_outline"][0]["content"]
    async with async_session() as s:
        block, props = await flow.bind_criteria(s, tenant, project["id"], ["ac-3"])
    assert "AC-3: Shows 0 of 7 days" in block and len(props["acceptance_tests"]) == 1

    # A new idea keeps the approved spec visible and never reuses a number.
    new = await flow.start(async_session, tenant, project, idea="dark mode")
    await _write(tenant, new["id"], answer([crit("Shows 1 switch")]))
    data = await _overview(tenant, project)
    assert data["spec"]["criteria"][0]["id"] == "AC-4"
    assert [a["version"] for a in data["approved_specs"]] == [2]

    # Replacing a waiting spec closes its approval.
    with pytest.raises(flow.SpecStateError):
        await flow.start(async_session, tenant, project, idea="other idea")
    await flow.start(async_session, tenant, project, idea="other idea", replace=True)
    from life_graph.services.approvals import ApprovalAlreadyResolvedError

    with pytest.raises(ApprovalAlreadyResolvedError):
        await _resolve(tenant, data["spec"]["approval_id"], "approve")
