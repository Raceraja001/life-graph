"""The clash fix against a real database (docs/specs/pr-conflict-fix.md): a finished
task without a kept worktree is found, queued, claimed as unattended work, and put
back when its fix fails. Git and GitHub are stand-ins; the rows are real."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select, update

import life_graph.drivers.dispatcher as disp
from life_graph.config import settings
from life_graph.drivers.dispatcher import TaskDispatcher
from life_graph.models.db import AgentTask, Approval, Project, PrWatch
from life_graph.services.approvals import ApprovalService
from life_graph.services.dev import conflict_fix, conflict_rows, outcomes, pr_watch
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.pr_agent_review import PRAgentReviewer
from life_graph.services.dev.second_opinion import ReviewVerdict
from life_graph.services.dev.verifiers import VerifierResult
from life_graph.storage.database import async_session
from tests.integration.conftest import skip_on_db_error
from tests.unit.test_pr_conflict_fix import Agent, both_add_tests, git, keep_both

HEAD, BASE = "a" * 40, "b" * 40


def _finished(tenant: str, project: str, minutes: int = 0) -> tuple[AgentTask, list[Approval]]:
    task_id = uuid.uuid4()
    url = f"https://github.com/raja/app/pull/{3 + minutes}"
    payload = {"pr_url": url, "branch": f"lg/task-{str(task_id)[:8]}", "head_commit": HEAD,
               "base_branch": "main", "repo_path": "/x", "task_id": str(task_id)}  # fmt: skip
    task = AgentTask(
        id=task_id, tenant_id=tenant, agent_name="dev", task_name="t", title="t", status="completed",
        instructions="Add renewals", assigned_agent="nobody-local", task_type="code_change",
        properties={"kind": "dev_task", "project_name": project, "run_mode": "queue",
                    "start_now": True, "interactive": True},
        result={"success": True, "output": "did it"}, completed_at=datetime.now(UTC),
        status_history=[],
    )  # fmt: skip
    old = datetime.now(UTC) - timedelta(hours=1)
    return task, [
        Approval(tenant_id=tenant, kind="driver_pr", title="Open PR", status="approved",
                 source="driver", source_ref=str(task_id), payload=payload, created_at=old),
        Approval(tenant_id=tenant, kind="driver_merge", title="Merge PR #3", status="pending",
                 source="driver_merge", source_ref=str(task_id), payload=dict(payload),
                 created_at=old + timedelta(minutes=1)),
    ]  # fmt: skip


class _Gh:
    async def pr_view(self, *_a):
        return {"state": "OPEN", "mergeable": "CONFLICTING", "headRefOid": HEAD}

    async def inline_comments(self, *_a):
        return []


@pytest.mark.asyncio
@skip_on_db_error
async def test_found_queued_and_put_back(monkeypatch):
    tenant = f"clash_{uuid.uuid4().hex[:8]}"
    monkeypatch.setattr(settings, "driver_conflict_fix_enabled", True)
    monkeypatch.setattr(settings, "driver_pr_feedback_enabled", False)
    told: list[str] = []

    async def base(_payload):
        return BASE

    async def notify(_row, reason):
        told.append(reason)

    async def quiet(*_a, **_k):
        return None

    async def open_gate(*_a, **_k):
        return []

    monkeypatch.setattr(conflict_fix, "newest_base", base)
    monkeypatch.setattr(conflict_fix, "notify_runner", quiet)
    monkeypatch.setattr(pr_watch, "_notify_needs_you", notify)

    mine, approvals = _finished(tenant, "sdlc-check")
    other, other_approvals = _finished(tenant, "life-graph", minutes=5)
    async with async_session() as s:
        s.add_all([mine, other])
        await s.flush()
        s.add_all([*approvals, *other_approvals])
        await s.commit()
    task_id = mine.id

    async def poll():
        return await pr_watch.poll(
            async_session, force=True, tenant_id=tenant, gh=_Gh(), gate=open_gate
        )

    out = await poll()
    assert out["discovered"] == 1 and out["outcomes"] == {"fixing": 1}  # only sdlc-check

    async with async_session() as s:
        task = await s.get(AgentTask, task_id)
        assert task.status == "queued" and task.properties["conflict_request"]["head"] == HEAD
        assert task.properties["interactive"] is False and "start_now" not in task.properties
        merge = (await s.execute(select(Approval).where(
            Approval.source_ref == str(task_id), Approval.kind == "driver_merge",
        ))).scalar_one()  # fmt: skip
        assert merge.payload["clash"]["state"] == "fixing" and merge.status == "pending"
        listed = await dev_tasks.get_dev_task(s, tenant, str(task_id))
        assert listed["stage"] == "awaiting_merge"
    assert (await poll())["outcomes"] == {"in_flight": 1}

    failed = {"metadata": {"conflict": {"outcome": "failed", "reason": "a test was lost"}}}
    await conflict_rows.finish(async_session, task_id, "x", failed)
    assert (await poll())["outcomes"] == {"fixing": 1}
    # A restart in the middle: the fix again, never the task from the start.
    async with async_session() as s:
        task = await s.get(AgentTask, task_id)
        assert conflict_rows.recover(task)
        await s.commit()
    await conflict_rows.finish(async_session, task_id, "x", failed)
    assert (await poll())["outcomes"] == {"needs_you": 1}
    assert len(told) == 1 and "a test was lost" in told[0]

    async with async_session() as s:
        task = await s.get(AgentTask, task_id)
        assert task.status == "completed" and task.result["output"] == "did it"
        assert task.properties["interactive"] is True and task.properties["start_now"] is True
        assert "conflict_request" not in task.properties
        watch = (await s.execute(select(PrWatch).where(PrWatch.task_id == task_id))).scalar_one()
        assert watch.state == "needs_you" and watch.notified_at is not None


@pytest.mark.asyncio
@skip_on_db_error
@pytest.mark.parametrize("free", [True, False])
async def test_newer_code_brings_new_tries_to_a_hands_free_pull_request(monkeypatch, free):
    tenant = f"clash_{uuid.uuid4().hex[:8]}"
    project_id = uuid.uuid4()
    monkeypatch.setattr(settings, "driver_conflict_fix_enabled", True)
    monkeypatch.setattr(settings, "driver_pr_feedback_enabled", False)
    monkeypatch.setattr(settings, "driver_hands_free_projects", str(project_id) if free else "")
    told: list[str] = []
    now = {"base": BASE}

    async def base(_payload):
        return now["base"]

    async def notify(_row, reason):
        told.append(reason)

    async def quiet(*_a, **_k):
        return None

    async def open_gate(*_a, **_k):
        return []

    monkeypatch.setattr(conflict_fix, "newest_base", base)
    monkeypatch.setattr(conflict_fix, "notify_runner", quiet)
    monkeypatch.setattr(pr_watch, "_notify_needs_you", notify)
    task, approvals = _finished(tenant, "sdlc-check")
    task.project_id = project_id
    async with async_session() as s:
        s.add(Project(id=project_id, tenant_id=tenant, name="sdlc-check", path="/x"))
        await s.flush()
        s.add(task)
        await s.flush()
        s.add_all(approvals)
        await s.commit()
    failed = {"metadata": {"conflict": {"outcome": "failed", "reason": "tests_pass"}}}

    async def poll():
        out = await pr_watch.poll(
            async_session, force=True, tenant_id=tenant, gh=_Gh(), gate=open_gate
        )
        return out["outcomes"]

    async def run_out_of_tries():
        for _ in range(settings.driver_conflict_fix_max_tries):
            assert await poll() == {"fixing": 1}
            await conflict_rows.finish(async_session, task.id, "x", failed)
        assert await poll() == {"needs_you": 1}

    await run_out_of_tries()
    assert await poll() == {}  # the same code: nothing new to try
    for commit in "cde":
        now["base"] = commit * 40
        if not free:
            assert await poll() == {}
            return
        await run_out_of_tries()
    now["base"] = "f" * 40
    assert await poll() == {}  # three new starts, then it stays with the owner
    assert len(told) == 1


@pytest.mark.asyncio
@skip_on_db_error
@pytest.mark.parametrize("ending", ["approved", "declined", "merged on GitHub"])
async def test_the_whole_run_from_the_runner_to_the_update_approval(monkeypatch, tmp_path, ending):
    """Only the agent, the checks and the reviewer are stand-ins; git and rows are real."""
    tenant = f"clash_{uuid.uuid4().hex[:8]}"
    repo = both_add_tests(tmp_path)
    task, approvals = _finished(tenant, "sdlc-check")
    repo_id = uuid.uuid4()
    branch = f"lg/task-{str(task.id)[:8]}"
    git(repo.work, "branch", branch, repo.head)
    task.project_id = repo_id
    for a in approvals:
        a.payload = {**a.payload, "branch": branch, "head_commit": repo.head,
                     "repo_path": str(repo.work), "project_id": str(repo_id)}  # fmt: skip
    agent = Agent(lambda w: keep_both(w / "tests/test_desk.py"))

    async def pick(*_a, **_k):
        return agent

    async def chain(names, *_a):
        return [VerifierResult(n, True, {}) for n in names]

    async def quiet(*_a, **_k):
        return None

    async def reviewed(*_a, **_k):
        return ReviewVerdict.approve()

    monkeypatch.setattr(TaskDispatcher, "_select_driver", pick)
    monkeypatch.setattr(TaskDispatcher, "_draft_pr_description", quiet)
    monkeypatch.setattr(disp.verifier_chain, "run_chain", chain)
    monkeypatch.setattr(PRAgentReviewer, "review", reviewed)
    monkeypatch.setattr(conflict_fix, "notify_runner", quiet)

    async with async_session() as s:
        s.add(Project(id=repo_id, tenant_id=tenant, name="sdlc-check", path=str(repo.work),
                      scan_metadata={"base_branch": "main", "pr_mode": "github"}))  # fmt: skip
        await s.flush()
        s.add(task)
        await s.flush()
        s.add_all(approvals)
        await s.commit()
        assert await conflict_fix.request_fix(s, task, approvals[0].payload, 1) is None
        task.status = "running"
        await s.commit()
    await dev_tasks.run_claimed(async_session, task)

    async with async_session() as s:
        row = await s.get(AgentTask, task.id)
        assert row.properties["conflict_fix"]["outcome"] == "fixed", row.properties["conflict_fix"]
        assert row.status == "completed" and "conflict_request" not in row.properties
        assert row.result["metadata"]["landed_branch"] == branch
        found = {(a.kind, a.status): a for a in (await s.execute(
            select(Approval).where(Approval.source_ref == str(task.id)))).scalars()}  # fmt: skip
        assert set(found) == {("driver_pr", "approved"), ("driver_merge", "rejected"),
                              ("driver_pr", "pending")}  # fmt: skip
        update = found["driver_pr", "pending"]
        assert update.title.startswith("Update PR #3: Add renewals")
        assert update.payload["head_commit"] == git(repo.work, "rev-parse", branch)
        assert update.payload["base_commit"] == repo.base
        assert update.payload["change"]["files"] == ["renew.py", "tests/test_desk.py"]
        assert update.payload["continuation"]["kind"] == "conflict_fix"
        stage = (await dev_tasks.get_dev_task(s, tenant, str(task.id)))["stage"]
        assert stage == "awaiting_pr"
    assert git(repo.origin, "branch", "--list", branch) == ""  # nothing pushed

    if ending == "declined":
        async with async_session() as s:
            update = await s.get(Approval, update.id)
            update.status = "rejected"
            done = await outcomes.DevOutcomeRecorder.handle(s, str(update.id))
            assert done == "update_declined"
            await s.commit()
            stage = (await dev_tasks.get_dev_task(s, tenant, str(task.id)))["stage"]
            assert stage == "pr_open"
        assert git(repo.work, "rev-parse", branch) == repo.head  # nothing of the fix is left
        return
    if ending == "merged on GitHub":

        async def merged(*_args):
            return 0, '{"state": "MERGED"}'

        monkeypatch.setattr("life_graph.services.dev.outcomes._gh", merged)
        async with async_session() as s:
            await outcomes.sync_pr(s, await s.get(Approval, approvals[0].id), "owner")
            await s.commit()
            moot = await s.get(Approval, update.id)
            assert (moot.status, moot.resolved_by) == ("rejected", "github")
            stage = (await dev_tasks.get_dev_task(s, tenant, str(task.id)))["stage"]
            assert stage == "merged"
        return

    # The owner approves: the same PR is updated, and a second merge approval follows.
    async def opened(payload):
        assert payload["head_commit"] == git(repo.work, "rev-parse", branch)
        return {"pr_url": approvals[0].payload["pr_url"], "existing": True}

    monkeypatch.setattr("life_graph.services.dev.github_pr.open_pull_request", opened)
    async with async_session() as s:
        update = await s.get(Approval, update.id)
        await ApprovalService(s)._apply_driver_pr(update, True)
        update.status = "approved"
        await s.commit()
        merge = (await s.execute(select(Approval).where(
            Approval.source_ref == str(task.id), Approval.kind == "driver_merge",
            Approval.status == "pending"))).scalar_one()  # fmt: skip
        assert merge.payload["head_commit"] == update.payload["head_commit"]
        assert "clash" not in merge.payload
        stage = (await dev_tasks.get_dev_task(s, tenant, str(task.id)))["stage"]
        assert stage == "awaiting_merge"

    async def gh(*_args):
        return 0, '{"state": "OPEN"}'

    monkeypatch.setattr("life_graph.services.dev.outcomes._gh", gh)

    # Merged: the PR counts once, though two approvals pushed to it.
    from sqlalchemy import func

    from life_graph.autonomy.models import TrustScore

    async with async_session() as s:
        merge = await s.get(Approval, merge.id)
        merge.status = "approved"
        assert await outcomes.DevOutcomeRecorder.handle(s, str(merge.id)) == "merged"
        rows = (await s.scalars(select(Approval).where(
            Approval.source_ref == str(task.id), Approval.kind == "driver_pr")
            .order_by(Approval.created_at))).all()  # fmt: skip
        assert [r.payload["outcome"] for r in rows] == ["merged", "merged"]
        for r in rows:
            assert not await outcomes.record_outcome(s, r, "merged", source="github")
        old = await outcomes.sync_pr(s, rows[0], "owner")
        assert old == {"skipped": "updated since"}  # so its comments are read once too
        score = await s.scalar(select(func.sum(TrustScore.total_successes)).where(
            TrustScore.tenant_id == tenant, TrustScore.agent_id == rows[1].payload["driver"],
            TrustScore.action_type == outcomes.ACTION_TYPE))  # fmt: skip
        assert score == 1
        await s.commit()
        assert (await dev_tasks.get_dev_task(s, tenant, str(task.id)))["stage"] == "merged"


@pytest.mark.asyncio
@skip_on_db_error
@pytest.mark.parametrize("case", ["lands", "reviewer objects", "was held", "watch stopped",
                                  "reviewer away", "newer code", "objected before",
                                  "panel objects", "cut short", "owner rejects", "owner taps"])  # fmt: skip
async def test_a_hands_free_project_updates_and_merges_by_itself(monkeypatch, tmp_path, case):
    """docs/specs/hands-free-projects.md: no approval by a person, no earned trust."""
    tenant = f"clash_{uuid.uuid4().hex[:8]}"
    repo = both_add_tests(tmp_path)
    task, approvals = _finished(tenant, "sdlc-check")
    repo_id = uuid.uuid4()
    branch = f"lg/task-{str(task.id)[:8]}"
    git(repo.work, "branch", branch, repo.head)
    task.project_id = repo_id
    for a in approvals:
        a.payload = {**a.payload, "branch": branch, "head_commit": repo.head,
                     "repo_path": str(repo.work), "project_id": str(repo_id),
                     "auto_merge": case != "was held"}  # fmt: skip
        if case == "objected before":
            a.payload = {**a.payload, "change": {"second_opinion": "second opinion: too risky"}}
    agent = Agent(lambda w: keep_both(w / "tests/test_desk.py"))
    calls: list[str] = []

    async def pick(*_a, **_k):
        return agent

    async def chain(names, *_a):
        return [VerifierResult(n, True, {}) for n in names]

    async def quiet(*_a, **_k):
        return None

    async def reviewed(*_a, **_k):
        return ReviewVerdict.approve()

    async def second(*_a):
        if case in ("owner rejects", "owner taps"):  # while the reviewer reads
            async with async_session() as s:
                mine = (await s.execute(select(Approval).where(
                    Approval.source_ref == str(task.id), Approval.kind == "driver_pr",
                    Approval.status == "pending"))).scalar_one()  # fmt: skip
                if case == "owner rejects":
                    mine.status = "rejected"
                else:
                    mine.payload = {**mine.payload, "execution": {"state": "started", "by": "me"}}
                await s.commit()
        return {
            "reviewer objects": (False, "second opinion: wrong"),
            "reviewer away": (False, "second-opinion review unavailable (Timeout)"),
        }.get(case, (True, "second opinion: ok"))

    async def moved(_payload):
        return case == "newer code"

    async def opened(payload):
        assert payload["head_commit"] == git(repo.work, "rev-parse", branch)
        calls.append("push")
        return {"pr_url": approvals[0].payload["pr_url"], "existing": True}

    async def merged(payload, **_k):
        assert payload["head_commit"] == git(repo.work, "rev-parse", branch)
        calls.append("merge")
        return {"merged": True, "merge_commit": "c" * 40, "checks": 0}

    monkeypatch.setattr(TaskDispatcher, "_select_driver", pick)
    monkeypatch.setattr(TaskDispatcher, "_draft_pr_description", quiet)
    monkeypatch.setattr(disp.verifier_chain, "run_chain", chain)
    monkeypatch.setattr(PRAgentReviewer, "review", reviewed)
    monkeypatch.setattr(conflict_fix, "notify_runner", quiet)
    monkeypatch.setattr("life_graph.services.dev.change_policy.second_opinion", second)
    monkeypatch.setattr("life_graph.services.dev.github_pr.open_pull_request", opened)
    monkeypatch.setattr("life_graph.services.dev.github_pr.merge_pull_request", merged)
    monkeypatch.setattr("life_graph.services.dev.github_pr.base_moved", moved)

    async def panel(_self, run):
        run.hold_auto = run.hold_auto or case == "panel objects"

    monkeypatch.setattr(TaskDispatcher, "_record_risk_report", panel)
    land_alone = TaskDispatcher.land_alone

    async def crash(*_a):
        raise RuntimeError("restarted")

    if case == "cut short":
        monkeypatch.setattr(TaskDispatcher, "land_alone", crash)
    monkeypatch.setattr(settings, "driver_hands_free_projects", str(repo_id))

    async with async_session() as s:
        s.add(Project(id=repo_id, tenant_id=tenant, name="sdlc-check", path=str(repo.work),
                      scan_metadata={"base_branch": "main", "pr_mode": "github", "required_checks":
                                     ["tests_pass", "diff_coverage", "change_explained"]}))  # fmt: skip
        await s.flush()
        s.add(task)
        await s.flush()
        s.add_all(approvals)
        await s.commit()
        if case == "watch stopped":
            s.add(PrWatch(id=uuid.uuid4(), tenant_id=tenant, task_id=task.id, state="stopped",
                          pr_url=approvals[0].payload["pr_url"], rounds=0, seen=[], properties={},
                          since=datetime.now(UTC)))  # fmt: skip
        assert await conflict_fix.request_fix(s, task, approvals[0].payload, 1) is None
        task.status = "running"
        await s.commit()
    await dev_tasks.run_claimed(async_session, task)

    if case == "cut short":  # the 15-minute job finishes it, once it is not a run in progress
        assert calls == []
        monkeypatch.setattr(TaskDispatcher, "land_alone", land_alone)
        dispatcher = TaskDispatcher(session_factory=async_session, event_bus=None)
        await dispatcher.retry_alone(async_session)
        assert calls == []
        async with async_session() as s:
            await s.execute(
                update(Approval)
                .where(Approval.source_ref == str(task.id), Approval.status == "pending")
                .values(updated_at=datetime.now(UTC) - timedelta(hours=1))
            )
            await s.commit()
        await dispatcher.retry_alone(async_session)

    async with async_session() as s:
        row = await s.get(AgentTask, task.id)
        assert row.status == "completed" and row.properties["conflict_fix"]["outcome"] == "fixed"
        rows = (await s.scalars(select(Approval).where(Approval.source_ref == str(task.id))
                                .order_by(Approval.created_at))).all()  # fmt: skip
        newest = {a.source: a for a in rows}
        note = (newest["driver:2"].payload.get("autonomy") or {}).get("policy_note") or ""
        if case == "newer code":  # updated, but not merged on code it was not checked with
            assert calls == ["push"] and newest["driver_merge:2"].status == "pending"
            assert "newer code" in newest["driver_merge:2"].payload["autonomy"]["policy_note"]
            return
        if case not in ("lands", "cut short"):
            stays = "rejected" if case == "owner rejects" else "pending"
            assert calls == [] and newest["driver:2"].status == stays
            if case == "owner taps":
                assert newest["driver:2"].payload["execution"]["by"] == "me"
            why = {"reviewer objects": "wrong", "reviewer away": "could not run"}.get(case, "")
            assert why in note
            return
        assert newest["driver:2"].payload["execution"]["state"] == "done"
        assert "execution" not in newest["driver_merge:2"].payload
        assert calls == ["push", "merge"], newest["driver:2"].payload.get("autonomy")
        assert not [a for a in rows if a.status == "pending"]
        for source in ("driver:2", "driver_merge:2"):
            assert newest[source].status == "approved"
            assert newest[source].resolved_by == "auto: trusted driver"
            assert "hands-free project" in newest[source].resolution_note


@pytest.mark.asyncio
@skip_on_db_error
async def test_stopping_the_watch_stops_a_waiting_fix(monkeypatch):
    tenant = f"clash_{uuid.uuid4().hex[:8]}"
    task, approvals = _finished(tenant, "sdlc-check")
    async with async_session() as s:
        s.add(task)
        await s.flush()
        s.add_all(approvals)
        s.add(PrWatch(tenant_id=tenant, task_id=task.id, pr_url=approvals[0].payload["pr_url"],
                      state="feeding_back", since=datetime.now(UTC)))  # fmt: skip
        assert await conflict_fix.request_fix(s, task, approvals[0].payload, 1) is None
        conflict_fix.show_on_merge(approvals, "fixing")
        await s.commit()
    assert (await pr_watch.stop_watch(async_session, tenant, str(task.id)))["state"] == "stopped"
    async with async_session() as s:
        row = await s.get(AgentTask, task.id)
        assert row.status == "completed" and "conflict_request" not in row.properties
        for a in approvals:
            assert "clash" not in (await s.get(Approval, a.id)).payload


@pytest.mark.asyncio
@skip_on_db_error
@pytest.mark.parametrize("why, state", [
    ("resume_unsupported: this agent cannot resume", "watching"), ("Stopped by the owner.", "stopped"),
])  # fmt: skip
async def test_a_watch_life_graph_gave_up_on_starts_again_once(monkeypatch, why, state):
    monkeypatch.setattr(settings, "driver_conflict_fix_enabled", True)
    tenant = f"clash_{uuid.uuid4().hex[:8]}"
    task, approvals = _finished(tenant, "sdlc-check")
    async with async_session() as s:
        s.add(task)
        await s.flush()
        s.add_all(approvals)
        row = PrWatch(tenant_id=tenant, task_id=task.id, pr_url=approvals[0].payload["pr_url"],
                      state="stopped", last_error=why, since=datetime.now(UTC))  # fmt: skip
        s.add(row)
        await s.commit()
        await pr_watch.discover(s, now=datetime.now(UTC), tenant_id=tenant)
        assert row.state == state
        row.state, row.last_error = "stopped", why
        await pr_watch.discover(s, now=datetime.now(UTC), tenant_id=tenant)
        assert row.state == "stopped"  # not a second time
        await s.commit()
