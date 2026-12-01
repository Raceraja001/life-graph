"""A task that did not land keeps its final diff for GET .../diff, and a UI
diff ui_geometry checked never auto-merges while that verifier is new.

Race-app task 8bf5d199 (2026-12-01) failed on a verifier bug; its worktree was
removed and /diff served only landed tasks, so its change was lost.
"""

from __future__ import annotations

import subprocess
from datetime import UTC, datetime
from types import SimpleNamespace

from life_graph.config import settings
from life_graph.drivers import dispatcher as dispatcher_mod
from life_graph.drivers.dispatcher import TaskDispatcher, ui_needs_person
from life_graph.services.dev import kept_diff
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.verifiers import VerifierResult
from life_graph.services.notifications.decision_hash import diff_hash
from tests.unit.fakes import FakeSession

DIFF = (
    "diff --git a/web/a.css b/web/a.css\n--- a/web/a.css\n+++ b/web/a.css\n@@ -1 +1 @@\n-a\n+b\n"
    "diff --git a/web/new.tsx b/web/new.tsx\nnew file mode 100644\n"
)


def test_changed_files():
    assert kept_diff.changed_files(DIFF) == ["web/a.css", "web/new.tsx"]


async def test_task_diff_serves_the_kept_diff_when_nothing_landed():
    row = SimpleNamespace(
        data=DIFF.encode(),
        phase="final",
        route="c" * 40,
        sha256="x",
        created_at=datetime(2026, 12, 1, tzinfo=UTC),
    )
    session = FakeSession(None, row)  # no driver_pr approval, then the kept row
    out = await dev_tasks.task_diff(session, "t1", "task-1")
    assert out["landed"] is False and out["branch"] is None
    assert out["diff"] == DIFF and out["files"] == ["web/a.css", "web/new.tsx"]
    assert out["base_commit"] == "c" * 40 and out["diff_hash"] == diff_hash(DIFF)
    assert out["truncated"] is False


async def test_kept_diff_is_capped():
    row = SimpleNamespace(
        data=DIFF.encode(), phase="truncated", route="", sha256="x", created_at=None
    )
    out = await kept_diff.kept(FakeSession(row), "t1", "task-1", max_chars=10)
    assert out["truncated"] is True and len(out["diff"]) == 10 and out["base_commit"] is None


def _repo(tmp_path):
    def git(*a):
        subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    (tmp_path / "a.css").write_text("a\n")
    git("add", ".")
    git("commit", "-qm", "init")
    return tmp_path


async def test_a_failed_task_keeps_its_final_diff(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    (repo / "a.css").write_text("b\n")
    (repo / "new.tsx").write_text("x\n")
    kept = {}

    async def fake_keep(tenant, task, diff, *, base_commit=None):
        kept.update(tenant=tenant, task=task, diff=diff, base=base_commit)
        return True

    monkeypatch.setattr(dispatcher_mod.kept_diff, "keep", fake_keep)
    run = SimpleNamespace(
        worktree=repo, landed_branch=None, tenant_id="t1", task_id="task-1", base_commit=None
    )
    await TaskDispatcher._keep_unlanded_diff(TaskDispatcher, run)
    assert kept["tenant"] == "t1" and kept["task"] == "task-1"
    assert "+b" in kept["diff"] and "new.tsx" in kept["diff"]  # untracked files included
    assert kept["base"] and len(kept["base"]) == 40


async def test_a_landed_or_empty_task_keeps_nothing(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    calls = []

    async def fake_keep(*a, **k):
        calls.append(a)
        return True

    monkeypatch.setattr(dispatcher_mod.kept_diff, "keep", fake_keep)
    landed = SimpleNamespace(
        worktree=repo, landed_branch="lg/task-1", tenant_id="t1", task_id="task-1", base_commit=None
    )
    await TaskDispatcher._keep_unlanded_diff(TaskDispatcher, landed)
    clean = SimpleNamespace(
        worktree=repo, landed_branch=None, tenant_id="t1", task_id="task-1", base_commit=None
    )
    await TaskDispatcher._keep_unlanded_diff(TaskDispatcher, clean)
    gone = SimpleNamespace(
        worktree=None, landed_branch=None, tenant_id="t1", task_id="task-1", base_commit=None
    )
    await TaskDispatcher._keep_unlanded_diff(TaskDispatcher, gone)
    assert calls == []


# ── UI diffs need a person while ui_geometry is new ──


def _r(evidence):
    return VerifierResult(verifier="ui_geometry", passed=True, evidence=evidence)


def test_a_checked_ui_diff_needs_a_person(monkeypatch):
    monkeypatch.setattr(settings, "driver_ui_auto_merge", False)
    assert ui_needs_person(["ui_geometry"], [_r({"compared_with_base": True})]) is True
    # The check skipped: no UI file in the diff.
    assert ui_needs_person(["ui_geometry"], [_r({"skipped": "no UI"})]) is False
    assert ui_needs_person(["tests_pass"], []) is False
    # A resumed landing has only the chain: with_kind_checks added it for a UI diff.
    assert ui_needs_person(["tests_pass", "ui_geometry"]) is True


def test_the_owner_can_let_ui_diffs_auto_merge_again(monkeypatch):
    monkeypatch.setattr(settings, "driver_ui_auto_merge", True)
    assert ui_needs_person(["ui_geometry"], [_r({"compared_with_base": True})]) is False
