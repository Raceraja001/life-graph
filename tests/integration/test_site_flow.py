"""The site flow against real rows and a real git repository; Claude and the browser are faked."""

from __future__ import annotations

import json
import subprocess
import uuid

import pytest
import pytest_asyncio

from life_graph.drivers.base import DriverResult
from life_graph.models.db import AgentTask, Project, SiteFlow
from life_graph.services.approvals import ApprovalActionError, ApprovalService
from life_graph.services.dev.review_lessons import OwnerOnlyApprovalError
from life_graph.services.dev.site import flow, shots, steps
from life_graph.storage.database import async_session
from tests.unit.test_product_spec import answer as spec_answer
from tests.unit.test_product_spec import crit
from tests.unit.test_site_flow_parts import review, site_answer


class FakeClaude:
    """Answers each prompt as the real run would; ``fail`` makes the next run fail."""

    prompts: list = []
    scores: list = []
    fail: DriverResult | None = None

    async def dispatch(self, packet, work, timeout):
        cls = FakeClaude
        cls.prompts.append(packet)
        if cls.fail is not None:
            failed, cls.fail = cls.fail, None
            return failed
        text, out = packet.instruction, ""
        if '"site":' in text:
            spec = json.loads(spec_answer([crit()]).split("```json")[1].split("```")[0])
            two = [{"name": n, "url": f"https://{n}.example/", "why": "w"} for n in ("x", "y")]
            site = json.loads(site_answer(admired=two).split("```json")[1].split("```")[0])
            out = json.dumps({**spec, **site})
        elif text.startswith("Write the words"):
            (work / "content.md").write_text("# Words [[phone]]")
            out = json.dumps({"placeholders": [{"what": "phone", "where": "home"}]})
        elif text.startswith("You are the creative director"):
            one = {"name": "N", "idea": "I", "fonts": [{"family": "F", "use": "all"}],
                   "palette": [{"hex": "#112233", "use": "ink"}]}  # fmt: skip
            out = json.dumps({"directions": [{**one, "id": i} for i in "abc"]})
        elif text.startswith("You are an experienced"):
            assert not (work / "content.md").exists()
            assert packet.allowed_tools == ["file_read"]
            score = cls.scores.pop(0)
            out = json.dumps({"works": {k: review(*v) for k, v in score.items()}})
        else:
            (work / "design").mkdir(exist_ok=True)
            (work / "design" / "index.html").write_text(f"<h1>{len(cls.prompts)}</h1>")
        usage = {"opus": {"inputTokens": 10, "outputTokens": 5}}
        return DriverResult(success=True, output=out, cost_usd=1.0, duration_ms=2000,
                            metadata={"model_usage": usage})  # fmt: skip


GOOD, BAD = (9, True, False), (5, False, True)


@pytest_asyncio.fixture
async def site(tmp_path, monkeypatch):
    tenant, pid = f"site_{uuid.uuid4().hex[:8]}", uuid.uuid4()
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "README.md").write_text("x")
    for args in (["init", "-q", "-b", "main"], ["add", "-A"],
                 ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):  # fmt: skip
        subprocess.run(["git", "-C", str(repo), *args], check=True)
    try:
        async with async_session() as s:
            s.add(Project(id=pid, tenant_id=tenant, name="Site", path=str(repo),
                          scan_metadata={"pr_mode": "local"}))  # fmt: skip
            await s.commit()
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"no database: {exc}")

    async def shoot(pages, out):
        out.mkdir(parents=True, exist_ok=True)
        done = []
        for p in pages:
            for w in shots.WIDTHS:
                name = f"{p['id']}-{w}-1.jpg"
                (out / name).write_bytes(b"jpg")
                done.append({"id": p["id"], "width": w, "shots": [name], "errors": [], "status": 200,
                             "failed": [], "bytes": 1, "facts": {"text": 999}})  # fmt: skip
        return done

    async def no_fonts(_families, dest):
        dest.mkdir(parents=True)
        return []

    async def quiet(*_a, **_k): ...

    FakeClaude.prompts, FakeClaude.scores, FakeClaude.fail = [], [], None
    monkeypatch.setattr(steps, "ClaudeCodeDriver", FakeClaude)
    monkeypatch.setattr(shots, "public_sites", lambda pages, out: shoot(pages, out))
    monkeypatch.setattr(shots, "own_pages", lambda _root, pages, out: shoot(pages, out))
    monkeypatch.setattr(steps.fonts, "add", no_fonts)
    monkeypatch.setattr(steps.critic, "labelled", lambda data, _label: data)
    monkeypatch.setattr(steps.health, "ask_owner", quiet)
    monkeypatch.setattr(steps.health, "announce", quiet)
    project = {"id": str(pid), "name": "Site", "path": str(repo)}
    made = await flow.start(tenant, project, "A website for a school", 40)
    yield tenant, uuid.UUID(made["id"]), project


async def load(tenant, site_id):
    async with async_session() as s:
        return await flow.view(s, await flow.get(s, tenant, site_id))


async def run_one(tenant, site_id):
    """What the runner does with the site's current task."""
    async with async_session() as s:
        task_id = (await flow.get(s, tenant, site_id)).state["task_id"]
        info = (await s.get(AgentTask, uuid.UUID(task_id))).properties["site"]
    result = await steps.run(tenant, task_id, info, 60)
    async with async_session() as s:
        task = await s.get(AgentTask, uuid.UUID(task_id))
        park = (result.metadata or {}).get("park")
        task.status = "completed" if result.success else "parked" if park else "failed"
        task.error = result.error
        await s.commit()
    return task_id, result


async def run_all(tenant, site_id):
    for _ in range(20):
        if (await load(tenant, site_id))["status"] != "working":
            return
        _, result = await run_one(tenant, site_id)
        assert result.success, result.error


async def decide(tenant, approval_id, decision, note, who="owner"):
    async with async_session() as s:
        await ApprovalService(s).resolve(tenant, approval_id, decision, note=note,
                                         resolved_by="owner", decided_by=who)  # fmt: skip
        await s.commit()


@pytest.mark.asyncio
async def test_sentence_to_three_designs_then_the_owner_picks(site):
    tenant, site_id, project = site
    FakeClaude.scores = [{"a": GOOD, "b": BAD, "c": GOOD}, {"a": GOOD, "b": BAD, "c": GOOD}]
    await run_all(tenant, site_id)
    got = await load(tenant, site_id)
    assert got["status"] == "owner"
    ran = [s["step"] for s in got["steps"]]
    # One send-back for the weak design only; the second look goes to the owner as it is.
    assert ran == ["brief", "content", "directions", "design:a", "design:b", "design:c",
                   "critique", "fix:b", "critique"]  # fmt: skip
    assert got["spent_usd"] == 9.0
    assert got["steps"][0]["tokens_in"] == 10
    b = got["designs"][1]
    assert b["review"]["weaknesses"][0]["fix"] == "redraw it"
    assert len(b["shots"]) == 2
    assert b["preview_id"]
    assert len(got["admired"]) == 2
    files = subprocess.run(
        ["git", "-C", project["path"], "ls-tree", "-r", "--name-only", "site-flow"],
        capture_output=True, text=True, check=True,
    ).stdout.split()  # fmt: skip
    assert "designs/round-1/b/index.html" in files
    assert "docs/facts-needed.md" in files

    with pytest.raises(OwnerOnlyApprovalError):
        await decide(tenant, got["approval_id"], "approve", "Design B", who="delegate")
    with pytest.raises(OwnerOnlyApprovalError):
        await decide(tenant, got["approval_id"], "reject", "bolder", who="delegate")
    with pytest.raises(ApprovalActionError):
        await decide(tenant, got["approval_id"], "approve", "all lovely")
    await decide(tenant, got["approval_id"], "approve", "Design B. The map is ours.")
    got = await load(tenant, site_id)
    assert (got["status"], got["picked"]["design"]) == ("picked", "b")
    async with async_session() as s:
        spec = await s.get(AgentTask, uuid.UUID(got["spec_task_id"]))
        assert spec.properties["product_spec"]["state"] == "approved"


@pytest.mark.asyncio
async def test_asking_for_changes_makes_a_new_round(site):
    tenant, site_id, _ = site
    FakeClaude.scores = [dict.fromkeys("abc", GOOD)] * 2
    await run_all(tenant, site_id)
    first = await load(tenant, site_id)
    await decide(tenant, first["approval_id"], "reject", "More colour")
    await run_all(tenant, site_id)
    got = await load(tenant, site_id)
    assert (got["status"], got["round"]) == ("owner", 2)
    assert got["approval_id"] != first["approval_id"]
    asked = [p.instruction for p in FakeClaude.prompts if "creative director" in p.instruction]
    assert "More colour" in asked[-1]


@pytest.mark.asyncio
async def test_a_finished_step_never_runs_twice(site):
    tenant, site_id, _ = site
    task_id, _ = await run_one(tenant, site_id)
    runs = len(FakeClaude.prompts)
    again = await steps.run(tenant, task_id, {"id": str(site_id), "step": "brief"}, 60)
    assert again.success
    assert len(FakeClaude.prompts) == runs
    assert (await load(tenant, site_id))["step"] == "Writing the words"


@pytest.mark.asyncio
async def test_plan_limit_waits_and_a_dead_step_stops_then_continues(site):
    tenant, site_id, _ = site
    FakeClaude.fail = DriverResult(
        success=False, error="limit", metadata={"failure": {"kind": "rate_limited", "message": "limit"}}
    )
    _, result = await run_one(tenant, site_id)
    assert result.metadata["park"]["resume_at"]
    got = await load(tenant, site_id)
    assert (got["status"], got["step"]) == ("working", "Writing the brief")
    assert got["reason"].startswith("Waiting, and goes on by itself")
    for _ in range(steps.RETRIES + 1):
        FakeClaude.fail = DriverResult(success=False, error="network down", cost_usd=0.5)
        await run_one(tenant, site_id)
    got = await load(tenant, site_id)
    assert (got["status"], got["reason"], got["spent_usd"]) == ("stopped", "network down", 1.5)
    assert await flow.act(tenant, site_id, "continue", None) == "working"
    assert (await run_one(tenant, site_id))[1].success


@pytest.mark.asyncio
async def test_cost_cap_pauses_and_asks(site):
    tenant, site_id, _ = site
    async with async_session() as s:
        (await s.get(SiteFlow, site_id)).cap_usd = 1.5
        await s.commit()
    await run_one(tenant, site_id)
    got = await load(tenant, site_id)
    assert (got["status"], got["step"]) == ("paused", "Writing the words")
    assert "cost limit" in got["reason"]
    assert await flow.act(tenant, site_id, "continue", 20) == "working"
    FakeClaude.fail = DriverResult(
        success=False, error="over", cost_usd=19, metadata={"stop": "error_max_budget_usd"}
    )
    await run_one(tenant, site_id)
    assert FakeClaude.prompts[-1].max_cost_usd == 19.0
    assert (await load(tenant, site_id))["status"] == "paused"


@pytest.mark.asyncio
async def test_one_site_at_a_time(site):
    tenant, site_id, project = site
    second = await flow.start(tenant, project, "Another website please", 40)
    assert second["status"] == "waiting"
    assert await flow.act(tenant, site_id, "pause", None) == "paused"
    assert (await load(tenant, second["id"]))["status"] == "working"
