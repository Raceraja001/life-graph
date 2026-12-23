"""The clash fix (docs/specs/pr-conflict-fix.md), on real git repositories.

A bare "origin", the project's checkout and a task branch: the task's work was
pushed as a PR, then another PR reached main. The agent is a stand-in that edits
the files a good or a bad agent would.
"""

from __future__ import annotations

import subprocess
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

import life_graph.drivers.conflict_run as cr
import life_graph.drivers.dispatcher as disp
from life_graph.config import settings
from life_graph.drivers.base import ContextPacket, DriverResult
from life_graph.models.db import AgentTask, Approval, PrWatch
from life_graph.services.dev import conflict_fix, conflict_rows, github_pr, pr_watch, task_events
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.verifiers import VerifierResult
from tests.unit.fakes import FakeSession, session_factory

NOW = datetime(2026, 12, 23, 12, 0, tzinfo=UTC)
PR = "https://github.com/raja/app/pull/3"

DESK = "def lend(book):\n    return book\n"
TESTS = "from desk import lend\n\n\ndef test_lend():\n    assert lend(1) == 1\n"


def git(cwd, *args, ok=True) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null",
         *args], cwd=cwd, capture_output=True, text=True,
    )  # fmt: skip
    assert not ok or done.returncode == 0, done.stderr
    return done.stdout.strip()


class Repo:
    """origin + checkout; ``task`` and ``other`` are the two sides' file changes."""

    def __init__(self, tmp: Path, start: dict, task: dict, other: dict):
        self.task_id = str(uuid.uuid4())
        self.branch = f"lg/task-{self.task_id[:8]}"
        self.origin, self.work = tmp / "origin.git", tmp / "work"
        git(tmp, "init", "-q", "--bare", "-b", "main", str(self.origin))
        git(tmp, "clone", "-q", str(self.origin), str(self.work))
        git(self.work, "checkout", "-q", "-B", "main")
        self.start = self._commit(start, "start")
        git(self.work, "push", "-q", "origin", "main")
        git(self.work, "checkout", "-q", "--detach")
        self.head = self._commit(task, "the task")
        git(self.work, "branch", self.branch)
        git(self.work, "push", "-q", "origin", self.branch)
        git(self.work, "checkout", "-q", "--detach", self.start)
        self.base = self._commit(other, "the other PR")
        git(self.work, "push", "-q", "origin", "HEAD:main")
        git(self.work, "checkout", "-q", "main")  # local main stays behind on purpose

    def _commit(self, files: dict, msg: str) -> str:
        for name, text in files.items():
            path = self.work / name
            if text is None:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text if isinstance(text, bytes) else text.encode())
        git(self.work, "add", "-A")
        git(self.work, "commit", "-q", "-m", msg)
        return git(self.work, "rev-parse", "HEAD")

    def request(self, **kw) -> dict:
        return {"branch": self.branch, "head": self.head, "base_branch": "main", "pr_url": PR,
                "pr_number": "3", "round": 1, "try": 1, **kw}  # fmt: skip

    def tip(self) -> str:
        return git(self.work, "rev-parse", self.branch)

    def show(self, path: str) -> str:
        return git(self.work, "show", f"{self.branch}:{path}")


def both_add_tests(tmp) -> Repo:
    return Repo(
        tmp, {"desk.py": DESK, "tests/test_desk.py": TESTS},
        task={"renew.py": "def renew():\n    return 1\n",
              "tests/test_desk.py": TESTS + "\n\ndef test_renew():\n    assert True\n"},
        other={"tests/test_desk.py": TESTS + "\n\ndef test_fine():\n    assert lend(2) == 2\n"},
    )  # fmt: skip


def keep_both(path: Path) -> None:
    """Resolve a clash the simple right way: both sides, no marker, no old text."""
    out, skip = [], False
    for line in path.read_text().splitlines(keepends=True):
        if line.startswith("|||||||"):
            skip = True
        elif line.startswith("======="):
            skip = False
            out.append("\n\n")
        elif not skip and not line.startswith(("<<<<<<<", ">>>>>>>")):
            out.append(line)
    path.write_text("".join(out))


class Agent:
    name = "qwen_code"
    supports_resume = False  # like the drivers this is for

    def __init__(self, act):
        self.act, self.briefs = act, []

    def cost_per_task(self):
        return 0.0

    async def dispatch(self, packet, workdir, timeout=300):
        self.briefs.append(packet.instruction)
        self.act(Path(workdir))
        return DriverResult(success=True, output="combined both changes")


@pytest.fixture
def run_fix(monkeypatch):
    """``await run_fix(repo, act, checks=...)`` -> result; ``run_fix.seen`` what it did."""
    seen = SimpleNamespace(approval=None, judged=[], said=[], notices=0, agent=None)

    async def _noop(*_a, **_k):
        return None

    async def go(repo: Repo, act=None, checks=None, review=None, **request):
        agent = seen.agent = Agent(act or (lambda w: None))
        d = disp.TaskDispatcher(session_factory=lambda: None, reviewer=object())

        async def prepare(run, **_k):
            run.packet = ContextPacket(
                task_id=uuid.UUID(run.task_id), tenant_id="t1", task_type="code_change",
                instruction=run.instruction, project_context={"path": str(repo.work)},
            )  # fmt: skip
            run.verify_chain = ["tests_pass"]

        async def select(*_a, **_k):
            return agent

        async def chain(names, workdir, ctx):
            seen.said.append(ctx["output"])
            seen.judged.append(git(workdir, "diff", "--cached", "--name-only").split())
            return (checks or (lambda: [VerifierResult("tests_pass", True, {})]))()

        async def reviewed(run):
            if review:
                run.result = DriverResult(
                    success=False, error="dissent", metadata={"second_opinion_concern": review}
                )

        async def file_approval(**kw):
            seen.approval = kw

        async def notice(*_a, **_k):
            seen.notices += 1

        for name in ("_check_wip_limits", "_emit", "_persist_checkpoint", "_apply_start_floor",
                     "_budget_gate", "_log_outcome", "_emit_steps", "_book_spend", "_record_stats",
                     "_record_risk_report", "_record_verification", "_climb", "_end_transaction"):  # fmt: skip
            monkeypatch.setattr(d, name, _noop)
        monkeypatch.setattr(d, "_prepare_packet", prepare)
        monkeypatch.setattr(d, "_select_driver", select)
        monkeypatch.setattr(d, "_second_opinion_review", reviewed)
        monkeypatch.setattr(d, "_create_pr_approval", file_approval)
        monkeypatch.setattr(disp.verifier_chain, "run_chain", chain)
        monkeypatch.setattr(disp, "mechanical_autofix", _autofix)
        monkeypatch.setattr(task_events, "emit", lambda *a, **k: None)
        result = await d.conflict_dispatch(
            tenant_id="t1", task_id=repo.task_id, instruction="Add renewals", project_id=None,
            task_type="code_change", persona_name="code-fixer-local", session=None,
            request=repo.request(**request),
        )  # fmt: skip
        assert git(repo.work, "worktree", "list").count("\n") == 0  # nothing left behind
        assert git(repo.origin, "rev-parse", repo.branch) == repo.head  # nothing pushed
        return result

    go.seen = seen
    return go


async def _autofix(*_a, **_k):
    return {}


def refused(result, repo, text):
    conflict = result.metadata["conflict"]
    assert not result.success and text in conflict["reason"], conflict
    assert repo.tip() == repo.head  # AC-4.4
    return conflict["outcome"]


# ── US-2, US-3: the fix itself ──────────────────────────────────


async def test_both_add_tests_in_one_place(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)

    result = await run_fix(repo, lambda w: keep_both(w / "tests/test_desk.py"))

    assert result.success and result.metadata["conflict"]["outcome"] == "fixed"
    text = repo.show("tests/test_desk.py")
    assert "test_renew" in text and "test_fine" in text and "<<<<" not in text
    assert "renew" in repo.show("renew.py")
    # AC-3.3: a merge commit, the branch first, so the push is a fast-forward.
    assert git(repo.work, "log", "-1", "--format=%P", repo.branch).split() == [repo.head, repo.base]
    # AC-3.1: judged against the newest base: this task's files only.
    assert run_fix.seen.judged == [["renew.py", "tests/test_desk.py"]]
    # AC-2.3
    (brief,) = run_fix.seen.agent.briefs
    assert "- tests/test_desk.py" in brief and "Add renewals" in brief
    assert "Do not run git" in brief and "def test_fine" in brief and "lines " in brief
    # AC-3.4, AC-5.2
    filed = run_fix.seen.approval
    assert filed["auto_open_pr"] is False and filed["auto_merge"] is False
    fix = filed["continuation"]
    assert fix["kind"] == "conflict_fix" and fix["base_commit"] == repo.base
    assert "<<<<<<<" in fix["diff"] and "renew.py" not in fix["diff"]


async def test_the_update_is_pushed_into_the_same_pull_request(tmp_path, run_fix, monkeypatch):
    repo = both_add_tests(tmp_path)
    await run_fix(repo, lambda w: keep_both(w / "tests/test_desk.py"))
    monkeypatch.setattr("life_graph.tools._guards.resolve_in_roots", lambda p, tool_name: Path(p))
    real = github_pr._run

    async def gh(argv, cwd=None):
        return (0, PR, "") if argv[0] == settings.driver_gh_bin else await real(argv, cwd=cwd)

    monkeypatch.setattr(github_pr, "_run", gh)
    out = await github_pr.open_pull_request(
        {"branch": repo.branch, "head_commit": repo.tip(), "base_commit": repo.base,
         "base_branch": "main", "repo_path": str(repo.work)}
    )  # fmt: skip
    assert out == {"pr_url": PR, "existing": True}
    assert git(repo.origin, "rev-parse", repo.branch) == repo.tip()


async def test_no_clash_after_all_runs_only_the_checks(tmp_path, run_fix):
    repo = Repo(tmp_path, {"a.py": "a = 1\n"}, {"b.py": "b = 1\n"}, {"c.py": "c = 1\n"})
    result = await run_fix(repo)
    assert result.success and run_fix.seen.agent.briefs == [] and len(run_fix.seen.judged) == 1
    assert run_fix.seen.approval["continuation"]["files"] == []


async def test_no_clash_but_the_checks_fail_calls_no_agent(tmp_path, run_fix):
    repo = Repo(tmp_path, {"a.py": "a = 1\n"}, {"b.py": "b = 1\n"}, {"c.py": "c = 1\n"})
    result = await run_fix(repo, checks=lambda: [VerifierResult("tests_pass", False, {})])
    assert refused(result, repo, "tests_pass") == "failed"
    assert run_fix.seen.agent.briefs == [] and run_fix.seen.approval is None


async def test_an_agent_that_does_nothing_is_refused(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)
    assert refused(await run_fix(repo), repo, "clash markers are left") == "failed"
    assert run_fix.seen.judged == []


async def test_a_lone_divider_line_is_still_a_marker(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)

    def act(w):
        path = w / "tests/test_desk.py"
        keep_both(path)
        path.write_text(path.read_text() + "=======\n")

    refused(await run_fix(repo, act), repo, "clash markers are left")


async def test_a_file_that_did_not_clash_may_not_change(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)

    def act(w):
        keep_both(w / "tests/test_desk.py")
        (w / "renew.py").write_text("def renew():\n    return 2\n")

    refused(await run_fix(repo, act), repo, "a file that did not clash: renew.py")


async def test_the_tasks_own_tests_may_follow(tmp_path, run_fix):
    repo = Repo(
        tmp_path, {"desk.py": DESK},
        task={"desk.py": DESK.replace("return book", "return [book]"),
              "tests/test_more.py": "from desk import lend\n\n\ndef test_x():\n    assert lend(1)\n"},
        other={"desk.py": DESK.replace("lend(book)", "lend_out(book)").replace("book\n", "book + 0\n")},
    )  # fmt: skip

    def act(w):
        (w / "desk.py").write_text("def lend_out(book):\n    return [book + 0]\n")
        test = w / "tests/test_more.py"
        test.write_text(test.read_text().replace("lend", "lend_out"))

    assert (await run_fix(repo, act)).success


@pytest.mark.parametrize(
    ("drop", "why"),
    [("test_fine", "a test was lost"), ("test_renew", "a test was lost"),
     ("    assert lend(2) == 2", "fewer assertion")],
)  # fmt: skip
async def test_no_test_of_either_side_may_disappear(tmp_path, run_fix, drop, why):
    repo = both_add_tests(tmp_path)

    def act(w):
        path = w / "tests/test_desk.py"
        keep_both(path)
        text = path.read_text()
        path.write_text(text.replace(drop, "    pass" if "assert" in drop else "helper"))

    refused(await run_fix(repo, act), repo, why)


async def test_a_switched_off_test_is_refused(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)

    def act(w):
        path = w / "tests/test_desk.py"
        keep_both(path)
        path.write_text(path.read_text().replace(
            "def test_fine", "@pytest.mark.skip\ndef test_fine"))  # fmt: skip

    refused(await run_fix(repo, act), repo, "switched off")


async def test_a_test_one_side_removed_may_stay_removed(tmp_path, run_fix):
    old = TESTS + "\n\ndef test_old():\n    assert True\n"
    repo = Repo(
        tmp_path, {"tests/test_desk.py": old},
        task={"tests/test_desk.py": old.replace("test_old", "test_new")},
        other={"tests/test_desk.py": TESTS},
    )  # fmt: skip

    def act(w):
        (w / "tests/test_desk.py").write_text(TESTS + "\n\ndef test_new():\n    assert True\n")

    assert (await run_fix(repo, act)).success


@pytest.mark.parametrize(
    ("name", "old", "one", "two", "why"),
    [("uv.lock", "a\n", "b\n", "c\n", "lock file"),
     ("alembic/versions/0001.py", "a = 1\n", "a = 2\n", "a = 3\n", "migration"),
     ("logo.png", b"\0a", b"\0b", b"\0c", "binary")],
)  # fmt: skip
async def test_clashes_no_agent_gets(tmp_path, run_fix, name, old, one, two, why):
    repo = Repo(tmp_path, {name: old}, {name: one}, {name: two})
    assert refused(await run_fix(repo), repo, why) == "person"
    assert run_fix.seen.agent.briefs == []


@pytest.mark.parametrize("keeps", [True, False])
async def test_one_side_removed_the_file_the_other_changed(tmp_path, run_fix, keeps):
    repo = Repo(
        tmp_path, {"old.py": "x = 1\n", "a.py": "a = 1\n"},
        task={"old.py": "x = 2\n", "a.py": "a = 2\n"}, other={"old.py": None},
    )  # fmt: skip
    result = await run_fix(repo, None if keeps else lambda w: (w / "old.py").write_text("\n"))
    assert result.success and "has since removed this file" in run_fix.seen.agent.briefs[0]
    assert ("old.py" in git(repo.work, "ls-tree", "--name-only", repo.branch)) is keeps
    assert run_fix.seen.approval["continuation"]["deleted"] == ["old.py"]


async def test_failing_checks_and_an_objection_land_nothing(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)
    good = lambda w: keep_both(w / "tests/test_desk.py") if "<<<<" in (  # noqa: E731
        w / "tests/test_desk.py").read_text() else None  # fmt: skip
    failing = lambda: [VerifierResult("tests_pass", False, {})]  # noqa: E731
    refused(await run_fix(repo, good, checks=failing), repo, "these checks failed on the newest")
    assert len(run_fix.seen.agent.briefs) == 2  # the usual one bounce
    refused(await run_fix(repo, good, review="drops the fine"), repo, "drops the fine")
    unsure = lambda: [VerifierResult("tests_pass", False, {}, inconclusive=True)]  # noqa: E731
    refused(await run_fix(repo, good, checks=unsure), repo, "could not run: tests_pass")
    assert run_fix.seen.approval is None


async def test_the_checks_still_see_what_the_task_said_about_its_change(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)
    prior = {"result": {"output": "## Understanding\nChange: renew() adds a renewal."}}
    verdicts = [False, True]
    result = await run_fix(
        repo, lambda w: keep_both(w / "tests/test_desk.py") if verdicts[0] is False else None,
        checks=lambda: [VerifierResult("tests_pass", verdicts.pop(0), {})], prior=prior,
    )  # fmt: skip
    assert result.success
    assert [o.startswith("combined both changes") for o in run_fix.seen.said] == [True, True]
    assert all("renew() adds a renewal" in o for o in run_fix.seen.said)


async def test_what_the_bounce_changed_is_looked_at_again(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)
    verdicts = [False, True]

    def act(w):
        path = w / "tests/test_desk.py"
        if "<<<<" in path.read_text():
            keep_both(path)
        else:  # sent back for a failing check: it takes the easy way out
            path.write_text(TESTS + "\n\ndef test_renew():\n    assert True\n")

    checks = lambda: [VerifierResult("tests_pass", verdicts.pop(0), {})]  # noqa: E731
    refused(await run_fix(repo, act, checks=checks), repo, "a test was lost")


async def test_a_kept_worktree_moves_to_the_merge(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)
    kept = tmp_path / "kept"
    git(repo.work, "worktree", "add", "-q", "--detach", str(kept), repo.head)
    from life_graph.drivers import branch_merge as bm

    wt = tmp_path / "wt"
    git(repo.work, "worktree", "add", "-q", "--detach", str(wt), repo.base)
    prep = await bm.prepare(wt, repo.head)
    keep_both(wt / "tests/test_desk.py")
    commit = await bm.land(wt, prep, repo.branch, "m", repo.head)
    assert await bm.advance_kept(kept, prep, commit)
    assert git(kept, "rev-parse", "HEAD") == commit
    assert not await bm.advance_kept(kept, prep, commit)  # stands elsewhere now
    # A restart between the commit and the approval: the fix may run again.
    assert await bm.branch_tip(repo.work, repo.branch, repo.head) == commit
    # The owner declines it: both are as they were.
    assert await bm.undo(repo.work, repo.branch, commit, kept)
    assert repo.tip() == repo.head == git(kept, "rev-parse", "HEAD")


async def test_work_that_was_never_pushed_is_not_dropped(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)
    git(repo.work, "checkout", "-q", "--detach", repo.head)
    mine = repo._commit({"more.py": "x = 1\n"}, "a round that was never pushed")
    git(repo.work, "branch", "-f", repo.branch, mine)
    git(repo.work, "checkout", "-q", "main")
    result = await run_fix(repo, lambda w: keep_both(w / "tests/test_desk.py"))
    assert result.metadata["conflict"]["outcome"] == "person"
    assert "not in the pull request" in result.metadata["conflict"]["reason"]
    assert repo.tip() == mine and not run_fix.seen.agent.briefs


async def test_a_branch_that_moves_during_the_run_is_not_dropped(tmp_path, run_fix):
    repo = both_add_tests(tmp_path)

    def act(w):
        keep_both(w / "tests/test_desk.py")
        git(repo.work, "branch", "-f", repo.branch, repo.start)

    result = await run_fix(repo, act)
    assert "changed while" in result.metadata["conflict"]["reason"]
    assert repo.tip() == repo.start and run_fix.seen.approval is None


@pytest.mark.parametrize("renamer", ["base", "task"])
@pytest.mark.parametrize("drop", ["test_fine", "test_renew", None])
async def test_a_lost_test_is_seen_through_a_rename(tmp_path, run_fix, renamer, drop):
    renew = TESTS + "\n\ndef test_renew():\n    assert True\n"
    fine = TESTS + "\n\ndef test_fine():\n    assert lend(2) == 2\n"
    old, new = "tests/test_desk.py", "tests/test_counter.py"
    repo = Repo(
        tmp_path, {"desk.py": DESK, old: TESTS},
        task={old: None, new: renew} if renamer == "task" else {old: renew},
        other={old: None, new: fine} if renamer == "base" else {old: fine},
    )  # fmt: skip

    def act(w):
        keep_both(w / new)
        text = (w / new).read_text()
        if drop:
            body = {"test_fine": "    assert lend(2) == 2\n", "test_renew": "    assert True\n"}
            text = text.replace(f"def {drop}():\n{body[drop]}", "")
        (w / new).write_text(text)

    result = await run_fix(repo, act)
    if drop:
        refused(result, repo, f"a test was lost in {new}: {drop}")
    else:
        assert result.success, result.error


async def test_the_formatter_keeps_to_the_files_that_clashed(tmp_path):
    from life_graph.services.dev.verifiers import mechanical_autofix

    repo = both_add_tests(tmp_path)
    (repo.work / "desk.py").write_text("x=1\n")
    done = await mechanical_autofix(repo.work, {"autofix_only": ["tests/test_desk.py"]})
    assert done["ran"] is False and (repo.work / "desk.py").read_text() == "x=1\n"


# ── US-1, US-4: the watch ───────────────────────────────────────


def make_task(repo=None, status="completed", **props) -> AgentTask:
    return AgentTask(
        id=uuid.UUID(repo.task_id) if repo else uuid.uuid4(), tenant_id="t1", agent_name="dev",
        status=status, title="x", assigned_agent="code-fixer-local",
        properties={"kind": "dev_task", "project_name": "sdlc-check", "interactive": True,
                    "start_now": True, "run_mode": "queue", **props},
        result={"success": True, "metadata": {"landed_branch": "b"}}, status_history=[],
        completed_at=NOW - timedelta(hours=1),
    )  # fmt: skip


def approvals(task, repo, **merge) -> list[Approval]:
    payload = {"pr_url": PR, "base_branch": "main", "branch": repo.branch,
               "head_commit": repo.head, "repo_path": str(repo.work)}  # fmt: skip
    return [
        Approval(id=uuid.uuid4(), tenant_id="t1", kind="driver_pr", status="approved",
                 source_ref=str(task.id), title="Open PR", payload=payload, created_at=NOW),
        Approval(id=uuid.uuid4(), tenant_id="t1", kind="driver_merge", title="Merge PR #3",
                 source_ref=str(task.id), payload=dict(payload),
                 created_at=NOW + timedelta(minutes=1), **{"status": "pending", **merge}),
    ]  # fmt: skip


def watch(task, **kw) -> PrWatch:
    return PrWatch(**{"id": uuid.uuid4(), "tenant_id": "t1", "task_id": task.id, "pr_url": PR,
                      "state": "watching", "rounds": 0, "seen": [], "since": NOW,
                      "properties": {}, **kw})  # fmt: skip


@pytest.fixture
def poll(monkeypatch):
    told: list = []

    async def _noop(*_a, **_k):
        return None

    async def notify(row, reason):
        told.append(reason)

    async def gate(*_a, **_k):
        return []

    monkeypatch.setattr(settings, "driver_conflict_fix_enabled", True)
    monkeypatch.setattr(dev_tasks, "_emit_bus", _noop)
    monkeypatch.setattr(task_events, "emit", lambda *a, **k: None)
    monkeypatch.setattr(task_events, "flush", _noop)
    monkeypatch.setattr(conflict_fix, "notify_runner", _noop)
    monkeypatch.setattr(pr_watch, "_notify_needs_you", notify)

    async def go(repo, row, task, appr, mergeable="CONFLICTING", head=None, gate=gate, now=NOW):
        class Gh:
            async def pr_view(self, *_a):
                return {"state": "OPEN", "mergeable": mergeable, "headRefOid": head or repo.head}

            async def inline_comments(self, *_a):
                return []

        return await pr_watch.check_one(
            session_factory(FakeSession(row, task, appr, task)), "t1", row.id,
            pr_watch.current_settings(), force=True, gh=Gh(), now=now,
            continue_fn=None, gate=gate,
        )  # fmt: skip

    go.told = told
    return go


async def test_a_clash_starts_a_fix_without_a_kept_worktree(tmp_path, poll):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)
    row, appr = watch(task), approvals(task, repo)

    assert await poll(repo, row, task, appr, mergeable="UNKNOWN") == "quiet"
    assert task.status == "completed"
    assert await poll(repo, row, task, appr) == "fixing"

    request = task.properties["conflict_request"]
    assert request["head"] == repo.head and request["branch"] == repo.branch
    assert task.status == "queued" and row.state == "feeding_back"
    # AC-4.3: unattended, so the router and the budget apply.
    assert task.properties["interactive"] is False and "start_now" not in task.properties
    # AC-5.1
    assert appr[1].payload["clash"] == {"state": "fixing", "text": conflict_fix.FIXING}
    assert await poll(repo, row, task, appr) == "in_flight"


async def test_two_tries_then_one_message(tmp_path, poll):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)
    row, appr = watch(task), approvals(task, repo)
    before = dict(task.properties)
    for _ in range(2):
        assert await poll(repo, row, task, appr) == "fixing"
        conflict_rows.close(task, {"outcome": "failed", "reason": "a test was lost"})
        # AC-4.4: the finished task is as it was.
        assert task.status == "completed" and task.result["success"] is True
        assert {k: task.properties.get(k) for k in before} == before
        assert task.completed_at == NOW - timedelta(hours=1)
    assert await poll(repo, row, task, appr) == "needs_you"
    assert len(poll.told) == 1 and "tried 2 times" in poll.told[0]
    assert "a test was lost" in poll.told[0]
    assert appr[1].payload["clash"]["state"] == "needs_you"


async def test_no_free_model_is_not_a_try_and_a_person_case_is_told_at_once(tmp_path, poll):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)
    row, appr = watch(task), approvals(task, repo)
    assert await poll(repo, row, task, appr) == "fixing"
    conflict_rows.close(task, {"outcome": "waiting", "reason": "no model"})
    assert await poll(repo, row, task, appr) == "blocked"  # not again at once
    assert "tries again later: no model" in appr[1].payload["clash"]["text"]
    assert await poll(repo, row, task, appr, now=NOW + timedelta(minutes=31)) == "fixing"
    conflict_rows.close(task, {"outcome": "person", "reason": "uv.lock is a lock file"})
    assert await poll(repo, row, task, appr) == "needs_you"
    assert "uv.lock is a lock file" in poll.told[0]


async def test_waiting_ends_with_a_message(tmp_path, poll):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)
    row, appr, now, runs = watch(task), approvals(task, repo), NOW, 0
    while (out := await poll(repo, row, task, appr, now=now)) != "needs_you":
        if out == "fixing":
            runs += 1
            conflict_rows.close(task, {"outcome": "waiting", "reason": "the budget is used up"})
        now += timedelta(minutes=30)
    assert runs == 8 and timedelta(hours=20) < now - NOW < timedelta(days=2)
    assert len(poll.told) == 1 and "the budget is used up" in poll.told[0]


async def test_an_update_of_a_settled_pull_request_is_not_pushed(tmp_path, monkeypatch):
    repo = both_add_tests(tmp_path)

    real = github_pr._run

    async def gh(argv, *a, **k):
        if "pr" not in argv:
            return await real(argv, *a, **k)
        assert "create" not in argv
        return 0, "MERGED", ""

    monkeypatch.setattr(github_pr, "_run", gh)
    monkeypatch.setattr("life_graph.tools._guards.resolve_in_roots", lambda p, **_k: Path(p))
    git(repo.work, "branch", "-f", repo.branch, repo.start)
    payload = {"branch": repo.branch, "head_commit": repo.start, "base_commit": repo.start,
               "base_branch": "main", "repo_path": str(repo.work),
               "continuation": {"pr_url": PR}}  # fmt: skip
    with pytest.raises(github_pr.PullRequestError, match="already merged"):
        await github_pr.open_pull_request(payload)
    assert git(repo.origin, "rev-parse", repo.branch) == repo.head


async def test_a_pull_request_somebody_pushed_to_is_left_alone(tmp_path, poll):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)
    assert await poll(repo, watch(task), task, approvals(task, repo), head="f" * 40) == "needs_you"
    assert task.status == "completed" and "Somebody pushed" in poll.told[0]


async def test_a_rejected_update_is_not_tried_again(tmp_path, poll):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)
    appr = approvals(task, repo, status="rejected")
    update = Approval(
        id=uuid.uuid4(), tenant_id="t1", kind="driver_pr", status="pending", title="Update PR #3",
        source_ref=str(task.id), payload={}, created_at=NOW + timedelta(minutes=9),
    )  # fmt: skip
    row = watch(task, state="feeding_back")
    assert dev_tasks._stage(task, [*appr, update]) == "awaiting_pr"
    assert await poll(repo, row, task, [*appr, update]) == "in_flight"
    update.status = "rejected"
    assert await poll(repo, row, task, [*appr, update]) == "needs_you"
    assert "You rejected the fix" in poll.told[0]


async def test_the_gate_holds_a_fix_and_other_projects_are_not_touched(tmp_path, poll):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)

    async def shut(*_a, **_k):
        return ["Autonomy is paused (kill switch)."]

    assert await poll(repo, watch(task), task, approvals(task, repo), gate=shut) == "blocked"
    assert task.status == "completed" and poll.told == []
    other = make_task(repo, project_name="life-graph")
    assert await poll(repo, watch(other), other, approvals(other, repo)) == "quiet"
    assert other.status == "completed"


async def test_every_stop_that_leaves_the_pr_open_tells_the_owner(tmp_path, poll, monkeypatch):
    monkeypatch.setattr(settings, "driver_conflict_fix_enabled", False)
    monkeypatch.setattr(settings, "driver_pr_feedback_enabled", True)
    repo = both_add_tests(tmp_path)
    task = make_task(repo)  # nothing kept: feedback cannot go back
    row = watch(task)
    assert await poll(repo, row, task, approvals(task, repo)) == "stopped"
    assert len(poll.told) == 1 and "its working copy is gone" in poll.told[0]


# ── The row: cancel, restart, finish ────────────────────────────


def queued(repo) -> AgentTask:
    task = make_task(repo, status="running")
    task.properties["conflict_request"] = {
        "round": 1, "try": 1, "prior": {"result": {"old": True}, "completed_at": NOW.isoformat(),
                                        "interactive": True, "run_mode": "queue",
                                        "assigned_agent": "code-fixer-local"},
    }  # fmt: skip
    return task


def test_a_cancelled_fix_leaves_the_finished_task(tmp_path):
    task = queued(both_add_tests(tmp_path))
    assert conflict_rows.cancel(task)
    assert task.status == "completed" and task.result == {"old": True}
    assert not conflict_rows.cancel(task)


def test_a_restart_runs_the_fix_again_once_never_the_task(tmp_path):
    task = queued(both_add_tests(tmp_path))
    assert conflict_rows.recover(task) and task.status == "queued"
    assert conflict_rows.pending(task)["interruptions"] == 1
    assert conflict_rows.recover(task) and task.status == "completed"
    assert task.properties["conflict_fix"]["outcome"] == "failed"


async def test_finish_records_the_result_of_a_fix(tmp_path):
    task = queued(both_add_tests(tmp_path))
    task.properties["continuation"] = {"session_id": "s", "base_commit": "old"}
    data = {"success": True, "metadata": {"conflict": {
        "outcome": "fixed", "base": "new", "kept_moved": False}}}  # fmt: skip

    session = FakeSession(task)

    async def get(*_a, **_k):
        return task

    session.get = get
    await conflict_rows.finish(session_factory(session), task.id, None, data)
    assert task.status == "completed" and task.result == data
    assert "conflict_request" not in task.properties
    assert "session_id" not in task.properties["continuation"]  # would drop the merge
    assert task.properties["conflict_fix"]["outcome"] == "fixed"


# ── What the owner reads ────────────────────────────────────────


async def test_the_update_approval_and_the_merge_it_replaces(tmp_path):
    repo = both_add_tests(tmp_path)
    task = make_task(repo)
    appr = approvals(task, repo)
    d = disp.TaskDispatcher(session_factory=lambda: None, reviewer=object())
    fix = {"kind": "conflict_fix", "round": 1, "pr_url": PR, "pr_number": "3",
           "files": ["tests/test_desk.py"], "deleted": [], "diff": "-<<<<<<< HEAD"}  # fmt: skip
    payload = {"checks": ["tests_pass"]}
    pending, title, detail = await d._continuation_fields(
        FakeSession(appr), "t1", str(task.id), fix, payload, True, "long text", "Open PR"
    )
    assert pending is None and title == "Update PR #3"
    assert "clashed with newer code in tests/test_desk.py" in detail and "long text" not in detail
    assert "-<<<<<<< HEAD" in detail
    assert appr[1].status == "rejected"
    assert appr[1].resolution_note.startswith("Replaced by the clash fix")


async def test_the_brief_is_cut_when_the_clash_is_huge(tmp_path, run_fix):
    big = "".join(f"x{i} = {i}\n" for i in range(4000))
    repo = Repo(
        tmp_path, {"a.py": "x = 0\n"}, {"a.py": big}, {"a.py": big.replace(" = ", " = 1")}
    )  # fmt: skip
    await run_fix(repo)
    (brief,) = run_fix.seen.agent.briefs
    assert "[cut]" in brief and len(brief) < cr.MAX_EXCERPT_CHARS + 4000
