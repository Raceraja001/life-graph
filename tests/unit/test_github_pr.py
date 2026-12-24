"""Approved task branches → pushed branch + pull request.

A local bare repository stands in for GitHub and a stub script stands in for
``gh``, so these exercise the real git plumbing without network access.
"""

from __future__ import annotations

import json
import subprocess
import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from life_graph.services import approvals as approvals_mod
from life_graph.services.dev import github_pr
from life_graph.services.dev.github_pr import PullRequestError, describe_landing, open_pull_request


def git(cwd, *args):
    out = subprocess.run(
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )
    return out.stdout.strip()


@pytest.fixture
def setup(tmp_path, monkeypatch):
    """origin (bare) ← clone with master pushed, plus a landed lg/task branch."""
    from life_graph.config import settings

    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "master", str(origin))
    repo = tmp_path / "root" / "repo"
    repo.parent.mkdir()
    git(tmp_path, "clone", "-q", str(origin), str(repo))
    git(repo, "checkout", "-q", "-b", "master")
    (repo / "f.txt").write_text("base\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "base")
    git(repo, "push", "-q", "origin", "master")

    branch = "lg/task-abcd1234"
    git(repo, "branch", branch)
    wt = tmp_path / "wt"
    git(repo, "worktree", "add", "-q", str(wt), branch)
    (wt / "f.txt").write_text("agent change\n")
    git(wt, "commit", "-qam", "agent change")
    git(repo, "worktree", "remove", "--force", str(wt))

    calls = tmp_path / "gh_calls.jsonl"
    gh = tmp_path / "gh"
    gh.write_text(
        "#!/usr/bin/env python3\n"
        "import json, sys\n"
        f"open({str(calls)!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
        "if sys.argv[1:3] == ['pr', 'view']:\n"
        "    import os\n"
        f"    if not os.path.exists({str(tmp_path / 'pr_exists')!r}): sys.exit(1)\n"
        "    print('https://github.com/me/repo/pull/3'); sys.exit(0)\n"
        "if sys.argv[1:3] == ['pr', 'create']:\n"
        "    print('https://github.com/me/repo/pull/7')\n"
    )
    gh.chmod(0o755)
    monkeypatch.setattr(settings, "driver_gh_bin", str(gh))
    monkeypatch.setattr(settings, "tool_fs_roots", str(tmp_path / "root"))

    return SimpleNamespace(repo=repo, origin=origin, branch=branch, calls=calls, tmp=tmp_path)


async def _payload(s, **overrides):
    info = await describe_landing(s.repo, s.branch)
    return {
        "task_id": str(uuid.uuid4()),
        "driver": "claude_code",
        "instruction": "Fix the thing\nwith details",
        "summary": "Changed f.txt",
        "branch": s.branch,
        "repo_path": str(s.repo),
        "checks": ["tests_pass"],
        **info,
        **overrides,
    }


def _gh_calls(s):
    if not s.calls.exists():
        return []
    return [json.loads(line) for line in s.calls.read_text().splitlines()]


async def test_describe_landing_pins_commits_and_base(setup):
    info = await describe_landing(setup.repo, setup.branch)
    assert info["head_commit"] == git(setup.repo, "rev-parse", setup.branch)
    assert info["base_commit"] == git(setup.repo, "rev-parse", "master")
    assert info["base_branch"] == "master"


async def test_approve_pushes_exact_commit_and_opens_pr(setup):
    payload = await _payload(setup)
    out = await open_pull_request(payload)
    assert out == {"pr_url": "https://github.com/me/repo/pull/7", "existing": False}
    assert git(setup.origin, "rev-parse", setup.branch) == payload["head_commit"]
    create = next(c for c in _gh_calls(setup) if c[:2] == ["pr", "create"])
    assert create[create.index("--base") + 1] == "master"
    assert create[create.index("--head") + 1] == setup.branch
    assert create[create.index("--title") + 1] == "Fix the thing"
    assert "`tests_pass`" in create[create.index("--body") + 1]


async def test_existing_pr_is_returned_not_duplicated(setup):
    (setup.tmp / "pr_exists").write_text("")
    out = await open_pull_request(await _payload(setup))
    assert out["existing"] is True


@pytest.mark.parametrize(
    "instruction, expected",
    [
        ("Fix the thing", "Fix the thing"),
        # A hard [:72] slice would land inside "test_dev_suggestions.py",
        # cutting off mid-word; instead it backs off to the last space.
        (
            "Resolve this TODO comment in tests/unit/test_dev_suggestions.py "
            '(around line 19): "vendored noise here"',
            "Resolve this TODO comment in tests/unit/test_dev_suggestions.py…",
        ),
        # No space to back off to: falls back to the hard cut rather than
        # returning an empty title.
        ("x" * 100, "x" * 71 + "…"),
    ],
)
def test_pr_title_truncates_at_a_word_boundary(instruction, expected):
    assert github_pr._pr_title(instruction) == expected
    assert len(github_pr._pr_title(instruction)) <= 72


async def test_open_pull_request_uses_word_boundary_title(setup):
    payload = await _payload(
        setup,
        instruction=(
            "Resolve this TODO comment in tests/unit/test_dev_suggestions.py "
            '(around line 19): "vendored noise here"\nmore detail'
        ),
    )
    await open_pull_request(payload)
    create = next(c for c in _gh_calls(setup) if c[:2] == ["pr", "create"])
    title = create[create.index("--title") + 1]
    assert title == "Resolve this TODO comment in tests/unit/test_dev_suggestions.py…"
    assert "test_dev_suggestions.py" in title  # not chopped mid-filename


async def test_branch_moved_after_verification_is_not_pushed(setup):
    payload = await _payload(setup)
    wt = setup.tmp / "wt2"
    git(setup.repo, "worktree", "add", "-q", str(wt), setup.branch)
    (wt / "f.txt").write_text("unverified\n")
    git(wt, "commit", "-qam", "sneaky")
    with pytest.raises(PullRequestError, match="moved since it was verified"):
        await open_pull_request(payload)
    assert (
        subprocess.run(
            ["git", "rev-parse", "--verify", "-q", setup.branch], cwd=setup.origin
        ).returncode
        != 0
    )


async def test_unpushed_base_commits_block_the_pr(setup):
    """The PR would otherwise carry the user's own local commits."""
    git(setup.repo, "checkout", "-q", "master")
    (setup.repo / "local.txt").write_text("not pushed\n")
    git(setup.repo, "add", "-A")
    git(setup.repo, "commit", "-qm", "local only")
    git(setup.repo, "branch", "-f", setup.branch, "master")
    wt = setup.tmp / "wt3"
    git(setup.repo, "worktree", "add", "-q", str(wt), setup.branch)
    (wt / "f.txt").write_text("agent\n")
    git(wt, "commit", "-qam", "agent")
    git(setup.repo, "worktree", "remove", "--force", str(wt))

    with pytest.raises(PullRequestError, match="push that branch first"):
        await open_pull_request(await _payload(setup))


@pytest.mark.parametrize(
    "override, match",
    [
        ({"branch": "main"}, "unexpected branch"),
        ({"branch": "lg/task-x; rm -rf /"}, "unexpected branch"),
        ({"head_commit": "HEAD"}, "verified commit ids"),
        ({"base_branch": ""}, "detached HEAD"),
    ],
)
async def test_malformed_payload_refused(setup, override, match):
    with pytest.raises(PullRequestError, match=match):
        await open_pull_request(await _payload(setup, **override))


async def test_repo_outside_roots_refused(setup, tmp_path):
    with pytest.raises(PullRequestError, match="outside the permitted roots"):
        await open_pull_request(await _payload(setup, repo_path=str(tmp_path)))


# ── Approval handler ─────────────────────────────────────────


def _approval(payload):
    from life_graph.models.db import Approval

    return Approval(
        id=uuid.uuid4(),
        tenant_id="t",
        kind="driver_pr",
        title="Open PR",
        status="pending",
        source="driver",
        payload=payload,
    )


class _Session:
    def __init__(self, obj):
        self.obj = obj
        self.added = []

    def add(self, obj):
        self.added.append(obj)

    async def get(self, model, pk):
        return self.obj

    async def refresh(self, _obj, **_kw):
        pass  # resolve() re-reads the row under a lock (FOR UPDATE NOWAIT)

    async def flush(self):
        pass

    async def commit(self):
        pass  # the execution claim is committed before the side effect

    async def rollback(self):
        pass


async def test_failed_pr_raises_so_approval_stays_retryable(monkeypatch):
    async def boom(payload, **_k):
        raise PullRequestError("gh is not installed")

    monkeypatch.setattr(github_pr, "open_pull_request", boom)
    appr = _approval({"branch": "lg/task-1"})
    service = approvals_mod.ApprovalService(_Session(appr))
    with pytest.raises(approvals_mod.ApprovalActionError, match="gh is not installed"):
        await service.resolve("t", str(appr.id), "approve")


async def test_successful_pr_records_url(monkeypatch):
    async def ok(payload):
        return {"pr_url": "https://github.com/me/repo/pull/9", "existing": False}

    monkeypatch.setattr(github_pr, "open_pull_request", ok)
    appr = _approval({"branch": "lg/task-1"})
    result = await approvals_mod.ApprovalService(_Session(appr)).resolve(
        "t", str(appr.id), "approve"
    )
    assert result["status"] == "approved"
    assert appr.payload["pr_url"].endswith("/pull/9")
    assert "pull/9" in appr.resolution_note


async def test_reject_never_pushes(monkeypatch):
    async def must_not_run(payload, **_k):
        raise AssertionError("rejecting must not push")

    monkeypatch.setattr(github_pr, "open_pull_request", must_not_run)
    appr = _approval({"branch": "lg/task-1"})
    result = await approvals_mod.ApprovalService(_Session(appr)).resolve(
        "t", str(appr.id), "reject"
    )
    assert result["status"] == "rejected"


# ── Dispatcher files the approval ────────────────────────────


class _NestedSession:
    def __init__(self):
        self.added = []

    def begin_nested(self):
        session = self

        class _CM:
            async def __aenter__(self):
                return session

            async def __aexit__(self, *exc):
                return False

        return _CM()

    def add(self, obj):
        self.added.append(obj)


async def test_landed_task_files_driver_pr_approval_with_pinned_commits(setup):
    from life_graph.drivers.base import DriverResult
    from life_graph.drivers.dispatcher import TaskDispatcher

    session = _NestedSession()
    dispatcher = TaskDispatcher.__new__(TaskDispatcher)
    await dispatcher._create_pr_approval(
        tenant_id="raja",
        task_id="abcd1234-0000-0000-0000-000000000000",
        driver_name="claude_code",
        instruction="Add a helper\nmore",
        result=DriverResult(success=True, output="did it", cost_usd=0.12),
        branch=setup.branch,
        repo_path=str(setup.repo),
        checks=["build_ok_diff", "lint_clean_diff"],
        project_id=None,
        session=session,
    )
    (appr,) = session.added
    assert (appr.kind, appr.source, appr.tenant_id) == ("driver_pr", "driver", "raja")
    assert appr.title == "Open PR: Add a helper"
    p = appr.payload
    assert p["head_commit"] == git(setup.repo, "rev-parse", setup.branch)
    assert p["base_commit"] == git(setup.repo, "rev-parse", f"{setup.branch}^")
    assert p["base_branch"] == "master"
    # The filed payload is exactly what the approve handler accepts.
    out = await open_pull_request(p)
    assert out["pr_url"].endswith("/pull/7")


async def test_a_local_mode_approval_says_it_merges(setup):
    import uuid
    from types import SimpleNamespace

    from life_graph.drivers.base import DriverResult
    from life_graph.drivers.dispatcher import TaskDispatcher

    class _LocalProjectSession(_NestedSession):
        async def get(self, model, key):
            return SimpleNamespace(tenant_id="raja", scan_metadata={"pr_mode": "local"})

    session = _LocalProjectSession()
    dispatcher = TaskDispatcher.__new__(TaskDispatcher)
    await dispatcher._create_pr_approval(
        tenant_id="raja",
        task_id="abcd1234-0000-0000-0000-000000000000",
        driver_name="opencode",
        instruction="Add a helper",
        result=DriverResult(success=True, output="did it"),
        branch=setup.branch,
        repo_path=str(setup.repo),
        checks=["tests_pass"],
        project_id=str(uuid.uuid4()),
        session=session,
    )
    (appr,) = session.added
    assert appr.title == "Merge: Add a helper"
    assert "Approve to merge it into master locally." in appr.detail
    assert "pull request" not in appr.detail.split("\n\n")[0]


# ── Merge ────────────────────────────────────────────────────


@pytest.fixture(autouse=True)
def _no_mergeability_waits(monkeypatch):
    """Real waits are seconds long; the tests that care patch asyncio.sleep."""
    monkeypatch.setattr(github_pr, "MERGEABLE_WAITS", (0, 0, 0))


@pytest.fixture
def merge_env(tmp_path, monkeypatch):
    """A stub gh whose `pr view` answers from a JSON file the test controls."""
    from life_graph.config import settings

    repo = tmp_path / "root" / "repo"
    repo.mkdir(parents=True)
    state = tmp_path / "pr.json"
    calls = tmp_path / "calls.jsonl"
    gh = tmp_path / "gh"
    gh.write_text(
        "#!/usr/bin/env python3\n"
        "import json, sys\n"
        f"open({str(calls)!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
        f"pr = json.load(open({str(state)!r}))\n"
        "if sys.argv[1:3] == ['pr', 'view']:\n"
        "    print(json.dumps(pr))\n"
        "elif sys.argv[1] == 'api':\n"
        "    if '/actions/runs' in sys.argv[2]:\n"
        "        print(json.dumps({'workflow_runs': pr.get('runs', [])}))\n"
        "    elif pr.get('workflows'):\n"
        "        print(json.dumps([{'name': 'ci.yml'}]))\n"
        "    else:\n"
        "        sys.exit('gh: ' + pr.get('api_error', 'Not Found (HTTP 404)'))\n"
        "elif sys.argv[1:3] == ['pr', 'merge']:\n"
        "    pr.update(state='MERGED', mergeCommit={'oid': 'f' * 40})\n"
        f"    json.dump(pr, open({str(state)!r}, 'w'))\n"
    )
    gh.chmod(0o755)
    monkeypatch.setattr(settings, "driver_gh_bin", str(gh))
    monkeypatch.setattr(settings, "tool_fs_roots", str(tmp_path / "root"))

    head = "a" * 40
    base = {
        "state": "OPEN",
        "title": "Fix it",
        "headRefOid": head,
        "headRefName": "lg/task-936c098e",
        "baseRefName": "feat/x",
        "mergeable": "MERGEABLE",
        "isDraft": False,
        "statusCheckRollup": [],
        "mergeCommit": None,
    }

    def set_pr(**overrides):
        state.write_text(json.dumps({**base, **overrides}))

    def calls_made():
        return [json.loads(x) for x in calls.read_text().splitlines()] if calls.exists() else []

    set_pr()
    payload = {
        "pr_url": "https://github.com/me/repo/pull/27",
        "head_commit": head,
        "branch": "lg/task-936c098e",
        "base_branch": "feat/x",
        "repo_path": str(repo),
        "instruction": "Fix it",
    }
    return SimpleNamespace(set_pr=set_pr, calls=calls_made, payload=payload, head=head)


async def test_merge_squashes_with_head_pinned(merge_env):
    out = await github_pr.merge_pull_request(merge_env.payload)
    assert out["merged"] and not out["already"]
    assert out["merge_commit"] == "f" * 40
    merge = next(c for c in merge_env.calls() if c[:2] == ["pr", "merge"])
    assert "--squash" in merge
    # GitHub itself refuses the merge if the head moved between check and merge.
    assert merge[merge.index("--match-head-commit") + 1] == merge_env.head
    assert merge[merge.index("--subject") + 1] == "Fix it (#27)"


@pytest.mark.parametrize(
    "overrides, match",
    [
        ({"headRefOid": "b" * 40}, "not verified"),
        ({"baseRefName": "master"}, "not the approved"),
        ({"state": "CLOSED"}, "closed, not open"),
        ({"mergeable": "CONFLICTING"}, "merge conflicts"),
        ({"mergeable": "UNKNOWN"}, "still computing"),
        ({"isDraft": True}, "draft"),
        (
            {
                "statusCheckRollup": [
                    {"name": "lint", "status": "COMPLETED", "conclusion": "FAILURE"}
                ]
            },
            "failing checks: lint",
        ),
        (
            {"statusCheckRollup": [{"name": "test", "status": "IN_PROGRESS", "conclusion": ""}]},
            "still running: test",
        ),
        ({"statusCheckRollup": [{"context": "ci/legacy", "state": "PENDING"}]}, "still running"),
    ],
)
async def test_merge_refused_and_nothing_merged(merge_env, overrides, match):
    merge_env.set_pr(**overrides)
    with pytest.raises(PullRequestError, match=match):
        await github_pr.merge_pull_request(merge_env.payload)
    assert not any(c[:2] == ["pr", "merge"] for c in merge_env.calls())


async def test_merge_allowed_when_all_checks_green(merge_env):
    merge_env.set_pr(
        statusCheckRollup=[
            {"name": "lint", "status": "COMPLETED", "conclusion": "SUCCESS"},
            {"name": "sdk", "status": "COMPLETED", "conclusion": "SKIPPED"},
            {"context": "ci/legacy", "state": "SUCCESS"},
        ]
    )
    out = await github_pr.merge_pull_request(merge_env.payload)
    assert out["merged"] and out["checks"] == 3


def _run_of(status="completed", conclusion="success", **over):
    return {"id": 1, "workflow_id": 9, "event": "pull_request", "name": "CI",
            "status": status, "conclusion": conclusion, **over}  # fmt: skip


# Read when pytest collects this file, but used minutes later in a full run: ahead of
# the clock, so it is still inside the 2-minute CHECKS_START wait by then.
JUST_NOW = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
GREEN = [{"name": "changes", "status": "COMPLETED", "conclusion": "SUCCESS"}]


@pytest.mark.parametrize(
    ("overrides", "match"),
    [
        # race-app #40: the PR was two seconds old and listed no check yet.
        ({"workflows": True, "updatedAt": JUST_NOW}, "has not run its checks"),
        ({"workflows": True, "updatedAt": "2026-01-01T00:00:00Z"}, "has not run its checks"),
        # The first job is done; the ones that need it are not listed yet.
        ({"statusCheckRollup": GREEN, "runs": [_run_of("in_progress", None)]}, "running: CI"),
        ({"runs": [_run_of(conclusion="startup_failure")]}, "failing checks: CI"),
        # Another app was quicker than GitHub's own checks.
        ({"workflows": True, "statusCheckRollup": GREEN}, "has not run its checks"),
        ({"api_error": "HTTP 502"}, "could not ask GitHub"),
        ({"api_error": "No commit found for the ref (HTTP 404)"}, "could not ask GitHub"),
    ],
)
async def test_nothing_merges_alone_before_githubs_checks_are_done(merge_env, overrides, match):
    merge_env.set_pr(**overrides)
    with pytest.raises(PullRequestError, match=match):
        await github_pr.merge_pull_request(merge_env.payload, alone=True)
    assert not any(c[:2] == ["pr", "merge"] for c in merge_env.calls())


async def test_a_finished_run_or_a_repository_without_workflows_merges_alone(merge_env):
    replaced = _run_of(conclusion="cancelled")
    merge_env.set_pr(statusCheckRollup=GREEN, runs=[_run_of(id=2), replaced], workflows=True)
    assert (await github_pr.merge_pull_request(merge_env.payload, alone=True))["checks"] == 1
    merge_env.set_pr()
    assert (await github_pr.merge_pull_request(merge_env.payload, alone=True))["merged"]
    # The PR's own repository, not what gh makes of a clone with an "upstream" remote.
    assert all(c[1].startswith("repos/me/repo/") for c in merge_env.calls() if c[0] == "api")


async def test_a_tap_waits_for_the_checks_to_start_but_not_for_ever(merge_env):
    merge_env.set_pr(workflows=True, updatedAt=JUST_NOW)
    with pytest.raises(PullRequestError, match="not started yet"):
        await github_pr.merge_pull_request(merge_env.payload)
    merge_env.set_pr(workflows=True, updatedAt="2026-01-01T00:00:00Z")
    assert (await github_pr.merge_pull_request(merge_env.payload))["merged"]


async def test_already_merged_is_idempotent(merge_env):
    merge_env.set_pr(state="MERGED", mergeCommit={"oid": "c" * 40})
    out = await github_pr.merge_pull_request(merge_env.payload)
    assert out == {"merged": True, "already": True, "merge_commit": "c" * 40}
    assert not any(c[:2] == ["pr", "merge"] for c in merge_env.calls())


async def test_opening_pr_files_a_separate_merge_approval(monkeypatch):
    async def ok(payload):
        return {"pr_url": "https://github.com/me/repo/pull/27", "existing": False}

    monkeypatch.setattr(github_pr, "open_pull_request", ok)
    appr = _approval({"branch": "lg/task-1", "base_branch": "feat/x", "instruction": "Fix it"})
    appr.source_ref = "task-1"
    session = _Session(appr)
    await approvals_mod.ApprovalService(session).resolve("t", str(appr.id), "approve")
    (merge,) = session.added
    assert (merge.kind, merge.source, merge.source_ref, merge.status) == (
        "driver_merge",
        "driver_merge",
        "task-1",
        "pending",
    )
    assert merge.title.startswith("Merge PR #27")
    assert merge.payload["pr_url"].endswith("/pull/27")


async def test_merge_failure_keeps_item_pending(monkeypatch):
    async def boom(payload, **_k):
        raise PullRequestError("PR #27 checks still running: test")

    monkeypatch.setattr(github_pr, "merge_pull_request", boom)
    appr = _approval({})
    appr.kind = "driver_merge"
    with pytest.raises(approvals_mod.ApprovalActionError, match="still running"):
        await approvals_mod.ApprovalService(_Session(appr)).resolve("t", str(appr.id), "approve")


async def test_rejecting_merge_never_merges(monkeypatch):
    async def must_not_run(payload, **_k):
        raise AssertionError("reject must not merge")

    monkeypatch.setattr(github_pr, "merge_pull_request", must_not_run)
    appr = _approval({})
    appr.kind = "driver_merge"
    out = await approvals_mod.ApprovalService(_Session(appr)).resolve("t", str(appr.id), "reject")
    assert out["status"] == "rejected"


@pytest.fixture
def real_merge_env(tmp_path, monkeypatch):
    """Like ``setup``, but the stub ``gh pr merge`` actually lands the task
    branch's commit on origin's master — standing in for GitHub squashing the
    PR server-side — so a test can check whether the local clone notices.
    """
    from life_graph.config import settings

    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "master", str(origin))
    repo = tmp_path / "root" / "repo"
    repo.parent.mkdir()
    git(tmp_path, "clone", "-q", str(origin), str(repo))
    git(repo, "checkout", "-q", "-b", "master")
    (repo / "f.txt").write_text("base\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "base")
    git(repo, "push", "-q", "origin", "master")

    branch = "lg/task-abcd1234"
    git(repo, "branch", branch)
    wt = tmp_path / "wt"
    git(repo, "worktree", "add", "-q", str(wt), branch)
    (wt / "f.txt").write_text("agent change\n")
    git(wt, "commit", "-qam", "agent change")
    head = git(wt, "rev-parse", "HEAD")
    git(repo, "worktree", "remove", "--force", str(wt))

    calls = tmp_path / "gh_calls.jsonl"
    gh = tmp_path / "gh"
    gh.write_text(
        "#!/usr/bin/env python3\n"
        "import json, subprocess, sys\n"
        f"open({str(calls)!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
        "if sys.argv[1:3] == ['pr', 'view']:\n"
        f"    print(json.dumps({{'state': 'OPEN', 'title': 'Fix it', "
        f"'headRefOid': {head!r}, 'headRefName': {branch!r}, "
        f"'baseRefName': 'master', 'mergeable': 'MERGEABLE', 'isDraft': False, "
        f"'statusCheckRollup': [], 'mergeCommit': None}})); sys.exit(0)\n"
        "if sys.argv[1] == 'api':\n"
        "    sys.exit('gh: Not Found (HTTP 404)')\n"
        "if sys.argv[1:3] == ['pr', 'merge']:\n"
        # Land the branch on origin's master directly — standing in for what
        # GitHub does server-side on a real squash merge.
        f"    subprocess.run(['git', '-C', {str(repo)!r}, 'push', '-q', 'origin', "
        f"{branch!r} + ':master'], check=True)\n"
        f"    print(json.dumps({{'mergeCommit': {{'oid': {head!r}}}}})); sys.exit(0)\n"
    )
    gh.chmod(0o755)
    monkeypatch.setattr(settings, "driver_gh_bin", str(gh))
    monkeypatch.setattr(settings, "tool_fs_roots", str(tmp_path / "root"))

    payload = {
        "pr_url": "https://github.com/me/repo/pull/27",
        "head_commit": head,
        "branch": branch,
        "base_branch": "master",
        "repo_path": str(repo),
        "instruction": "Fix it",
    }
    return SimpleNamespace(repo=repo, payload=payload, head=head)


async def test_merge_fast_forwards_local_base_branch(real_merge_env):
    """Regression test: a squash merge only happens on GitHub's servers, so
    without this the local clone every future dispatch worktrees from stays
    stuck on the pre-merge commit — the next task can't see files the PR
    just added, and diffs are computed against stale code."""
    before = git(real_merge_env.repo, "rev-parse", "master")

    out = await github_pr.merge_pull_request(real_merge_env.payload)

    assert out["merged"]
    after = git(real_merge_env.repo, "rev-parse", "master")
    assert after != before
    assert after == real_merge_env.head
    assert (real_merge_env.repo / "f.txt").read_text() == "agent change\n"


# ── Post-merge CI safety net ─────────────────────────────────


@pytest.fixture
def revert_env(tmp_path, monkeypatch):
    """A real origin+clone with a "bad" commit already on master to revert,
    plus a stub gh answering pr view / pr create / api check-runs."""
    from life_graph.config import settings

    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "master", str(origin))
    repo = tmp_path / "root" / "repo"
    repo.parent.mkdir()
    git(tmp_path, "clone", "-q", str(origin), str(repo))
    git(repo, "checkout", "-q", "-b", "master")
    (repo / "f.txt").write_text("base\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "base")
    git(repo, "push", "-q", "origin", "master")

    # The commit that later broke CI on master.
    (repo / "f.txt").write_text("broken\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "the bad change")
    git(repo, "push", "-q", "origin", "master")
    bad_sha = git(repo, "rev-parse", "HEAD")

    calls = tmp_path / "gh_calls.jsonl"
    check_runs_state = tmp_path / "check_runs.json"
    check_runs_state.write_text(json.dumps({"check_runs": []}))
    pr_view_exists = tmp_path / "pr_view_exists"
    gh = tmp_path / "gh"
    gh.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, sys\n"
        f"open({str(calls)!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
        "if sys.argv[1:3] == ['pr', 'view']:\n"
        f"    if os.path.exists({str(pr_view_exists)!r}):\n"
        "        print('https://github.com/me/repo/pull/99'); sys.exit(0)\n"
        "    sys.exit(1)\n"
        "if sys.argv[1:3] == ['pr', 'create']:\n"
        "    print('https://github.com/me/repo/pull/99'); sys.exit(0)\n"
        "if sys.argv[1] == 'api':\n"
        f"    print(open({str(check_runs_state)!r}).read()); sys.exit(0)\n"
    )
    gh.chmod(0o755)
    monkeypatch.setattr(settings, "driver_gh_bin", str(gh))
    monkeypatch.setattr(settings, "tool_fs_roots", str(tmp_path / "root"))

    def calls_made():
        return [json.loads(x) for x in calls.read_text().splitlines()] if calls.exists() else []

    payload = {
        "merge_commit": bad_sha,
        "base_branch": "master",
        "repo_path": str(repo),
        "title": "the bad change",
    }
    return SimpleNamespace(
        repo=repo,
        payload=payload,
        bad_sha=bad_sha,
        set_check_runs=lambda runs: check_runs_state.write_text(json.dumps({"check_runs": runs})),
        mark_pr_exists=lambda: pr_view_exists.write_text(""),
        calls=calls_made,
    )


async def test_revert_merge_commit_reverts_and_opens_pr(revert_env):
    out = await github_pr.revert_merge_commit(revert_env.payload)

    assert out["pr_url"] == "https://github.com/me/repo/pull/99"
    assert out["branch"] == f"lg/revert-{revert_env.bad_sha[:8]}"
    assert out["existing"] is False

    git(revert_env.repo, "fetch", "-q", "origin", out["branch"])
    reverted_content = git(revert_env.repo, "show", f"origin/{out['branch']}:f.txt")
    assert reverted_content == "base"

    create = next(c for c in revert_env.calls() if c[:2] == ["pr", "create"])
    assert "--base" in create and create[create.index("--base") + 1] == "master"
    assert create[create.index("--title") + 1].startswith("Revert:")


async def test_revert_merge_commit_idempotent_when_pr_already_exists(revert_env):
    revert_env.mark_pr_exists()

    out = await github_pr.revert_merge_commit(revert_env.payload)

    assert out == {
        "pr_url": "https://github.com/me/repo/pull/99",
        "branch": f"lg/revert-{revert_env.bad_sha[:8]}",
        "existing": True,
    }
    assert not any(c[:2] == ["pr", "create"] for c in revert_env.calls())


async def test_revert_merge_commit_conflict_raises(revert_env):
    # A later commit that also touches f.txt so the revert of the earlier
    # "bad" commit no longer applies cleanly.
    (revert_env.repo / "f.txt").write_text("changed again\n")
    git(revert_env.repo, "add", "-A")
    git(revert_env.repo, "commit", "-qm", "unrelated later change")
    git(revert_env.repo, "push", "-q", "origin", "master")

    with pytest.raises(PullRequestError, match="conflicted"):
        await github_pr.revert_merge_commit(revert_env.payload)


async def test_revert_merge_commit_rejects_missing_fields(revert_env):
    with pytest.raises(PullRequestError, match="commit sha and a base branch"):
        await github_pr.revert_merge_commit({**revert_env.payload, "merge_commit": "short"})
    with pytest.raises(PullRequestError, match="commit sha and a base branch"):
        await github_pr.revert_merge_commit({**revert_env.payload, "base_branch": ""})


async def test_commit_ci_status_pending_when_no_checks(revert_env):
    assert await github_pr.commit_ci_status(revert_env.payload) == "pending"


async def test_commit_ci_status_pending_while_running(revert_env):
    revert_env.set_check_runs([{"status": "in_progress", "conclusion": None}])
    assert await github_pr.commit_ci_status(revert_env.payload) == "pending"


async def test_commit_ci_status_success_when_all_ok(revert_env):
    revert_env.set_check_runs(
        [
            {"status": "completed", "conclusion": "success"},
            {"status": "completed", "conclusion": "skipped"},
        ]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "success"


async def test_commit_ci_status_failure_on_any_failed_check(revert_env):
    revert_env.set_check_runs(
        [
            {"status": "completed", "conclusion": "success"},
            {"status": "completed", "conclusion": "failure"},
        ]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "failure"


async def test_commit_ci_status_ignores_a_failed_state_doc_job(revert_env):
    # 2026-11-29: state-doc lost a push race to the next merge and the check
    # opened three false reverts (#492-#494).
    revert_env.set_check_runs(
        [
            {"name": "unit-tests", "status": "completed", "conclusion": "success"},
            {"name": "lint", "status": "completed", "conclusion": "success"},
            {"name": "state-doc", "status": "completed", "conclusion": "failure"},
        ]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "success"


async def test_commit_ci_status_does_not_wait_for_state_doc(revert_env):
    revert_env.set_check_runs(
        [
            {"name": "unit-tests", "status": "completed", "conclusion": "success"},
            {"name": "state-doc", "status": "in_progress", "conclusion": None},
        ]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "success"


async def test_commit_ci_status_only_state_doc_is_pending(revert_env):
    revert_env.set_check_runs(
        [{"name": "state-doc", "status": "completed", "conclusion": "failure"}]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "pending"


async def test_commit_ci_status_real_failure_still_counts(revert_env):
    revert_env.set_check_runs(
        [
            {"name": "unit-tests", "status": "completed", "conclusion": "failure"},
            {"name": "state-doc", "status": "completed", "conclusion": "success"},
        ]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "failure"


@pytest.mark.parametrize("conclusion", ["failure", "timed_out", "startup_failure"])
async def test_commit_ci_status_broken_conclusions(revert_env, conclusion):
    revert_env.set_check_runs(
        [
            {"name": "lint", "status": "completed", "conclusion": "success"},
            {"name": "integration-tests", "status": "completed", "conclusion": conclusion},
        ]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "failure"


async def test_commit_ci_status_a_cancelled_job_is_not_a_failure(revert_env):
    revert_env.set_check_runs(
        [
            {"name": "unit-tests", "status": "completed", "conclusion": "success"},
            {"name": "integration-tests", "status": "completed", "conclusion": "cancelled"},
        ]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "success"


async def test_commit_ci_status_all_cancelled_stays_pending(revert_env):
    revert_env.set_check_runs(
        [{"name": "unit-tests", "status": "completed", "conclusion": "cancelled"}]
    )
    assert await github_pr.commit_ci_status(revert_env.payload) == "pending"


class TestIgnoredCheck:
    def test_default_ignores_state_doc(self):
        assert github_pr.ignored_check("state-doc")
        assert github_pr.ignored_check("State-Doc")
        assert github_pr.ignored_check("state-doc (3.12)")

    def test_real_jobs_are_not_ignored(self):
        for name in ("unit-tests", "lint", "integration-tests", "state-docs", "", None):
            assert not github_pr.ignored_check(name)

    def test_the_list_is_configurable(self, monkeypatch):
        from life_graph.config import settings

        monkeypatch.setattr(settings, "post_merge_ci_ignored_checks", "docs, deploy-preview")
        assert github_pr.ignored_check("deploy-preview")
        assert github_pr.ignored_check("docs")
        assert not github_pr.ignored_check("state-doc")
        monkeypatch.setattr(settings, "post_merge_ci_ignored_checks", "")
        assert not github_pr.ignored_check("state-doc")


# ── pr_state ──────────────────────────────────────────────────


@pytest.fixture
def pr_state_env(tmp_path, monkeypatch):
    from life_graph.config import settings

    repo = tmp_path / "root" / "repo"
    repo.mkdir(parents=True)
    state_file = tmp_path / "state.json"
    gh = tmp_path / "gh"
    gh.write_text(f"#!/usr/bin/env python3\nimport sys\nprint(open({str(state_file)!r}).read())\n")
    gh.chmod(0o755)
    monkeypatch.setattr(settings, "driver_gh_bin", str(gh))
    monkeypatch.setattr(settings, "tool_fs_roots", str(tmp_path / "root"))

    def set_state(state):
        state_file.write_text(json.dumps({"state": state}))

    set_state("OPEN")
    payload = {"pr_url": "https://github.com/me/repo/pull/42", "repo_path": str(repo)}
    return SimpleNamespace(set_state=set_state, payload=payload)


async def test_pr_state_reports_open(pr_state_env):
    assert await github_pr.pr_state(pr_state_env.payload) == "OPEN"


async def test_pr_state_reports_merged(pr_state_env):
    pr_state_env.set_state("MERGED")
    assert await github_pr.pr_state(pr_state_env.payload) == "MERGED"


async def test_pr_state_rejects_a_bad_url(pr_state_env):
    with pytest.raises(PullRequestError, match="not a valid PR url"):
        await github_pr.pr_state({**pr_state_env.payload, "pr_url": "not-a-url"})


@pytest.mark.asyncio
async def test_describe_landing_uses_a_pinned_base_branch(tmp_path):
    import subprocess

    from life_graph.services.dev.github_pr import describe_landing

    def git(*args):
        subprocess.run(
            ["git", "-c", "user.email=t@t.com", "-c", "user.name=t", *args],
            cwd=str(tmp_path),
            check=True,
            capture_output=True,
        )

    git("init", "-b", "feature-checkout")
    git("commit", "--allow-empty", "-m", "base")
    git("branch", "lg/task-1")

    pinned = await describe_landing(tmp_path, "lg/task-1", base_branch="main")
    unpinned = await describe_landing(tmp_path, "lg/task-1")

    assert pinned["base_branch"] == "main"
    assert unpinned["base_branch"] == "feature-checkout"


async def test_merge_waits_while_github_works_out_mergeability(merge_env, monkeypatch):
    # Right after another PR merged, GitHub reports UNKNOWN for a few seconds.
    merge_env.set_pr(mergeable="UNKNOWN")
    waits = []

    async def sleep(seconds):
        waits.append(seconds)
        merge_env.set_pr(mergeable="MERGEABLE")  # GitHub has caught up

    monkeypatch.setattr(github_pr.asyncio, "sleep", sleep)
    out = await github_pr.merge_pull_request(merge_env.payload)
    assert out["merged"] and waits == [github_pr.MERGEABLE_WAITS[0]]
    views = [c for c in merge_env.calls() if c[:2] == ["pr", "view"] and "mergeable" in c[-1]]
    assert len(views) == 2


async def test_merge_gives_up_if_mergeability_stays_unknown(merge_env, monkeypatch):
    merge_env.set_pr(mergeable="UNKNOWN")

    async def sleep(_seconds):
        return None

    monkeypatch.setattr(github_pr.asyncio, "sleep", sleep)
    with pytest.raises(PullRequestError, match="still computing"):
        await github_pr.merge_pull_request(merge_env.payload)
    views = [c for c in merge_env.calls() if c[:2] == ["pr", "view"] and "mergeable" in c[-1]]
    assert len(views) == 1 + len(github_pr.MERGEABLE_WAITS)
