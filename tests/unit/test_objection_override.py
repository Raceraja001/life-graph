"""The owner overrules a reviewer's objection (``driver_objection`` approvals).

services/dev/objection_override.py: a task stopped by a second-opinion
objection gets a pending ``driver_objection`` approval. Approving it (owner
only, a delegate gets 403) lands the kept diff through the ``driver_pr`` path
and records the overruling; rejecting it dismisses the task.
"""

from __future__ import annotations

import subprocess
import uuid
from pathlib import Path
from types import SimpleNamespace

import pytest

from life_graph.services import approvals as svc_mod
from life_graph.services.dev import objection_override as oo
from life_graph.services.dev import review_lessons as rl

TASK = str(uuid.uuid4())


def _objection(status="pending", payload=None):
    return SimpleNamespace(
        id=uuid.uuid4(), tenant_id="t", kind=oo.KIND, status=status, source_ref=TASK,
        title="Reviewer objected: fix", resolution_note=None, resolved_by=None,
        resolved_at=None,
        payload=payload if payload is not None else {
            "task_id": TASK, "reviewer": "second opinion", "verdict": "needs_person",
            "objection": "PR-Agent: removed aria-label", "project_id": None,
        },
    )  # fmt: skip


# ── Who may overrule ─────────────────────────────────────────


class _GetSession:
    def __init__(self, appr):
        self.appr = appr

    async def get(self, _model, _pk):
        return self.appr


def _service(monkeypatch, appr):
    service = svc_mod.ApprovalService(_GetSession(appr))

    async def no_claim(_appr):
        return None

    monkeypatch.setattr(service, "_claim", no_claim)
    monkeypatch.setattr(svc_mod, "_check_execution", lambda *a: None)
    return service


async def test_a_delegate_cannot_overrule_an_objection(monkeypatch):
    appr = _objection()
    service = _service(monkeypatch, appr)
    with pytest.raises(rl.OwnerOnlyApprovalError, match="owner"):
        await service.resolve("t", str(appr.id), "approve", decided_by="delegate")
    assert appr.status == "pending" and "decided_by" not in appr.payload


async def test_a_service_key_counts_as_a_delegate(monkeypatch):
    appr = _objection()
    service = _service(monkeypatch, appr)
    with pytest.raises(rl.OwnerOnlyApprovalError):
        await service.resolve("t", str(appr.id), "approve", resolved_by="service-key:abcd1234")


async def test_the_owner_approval_runs_the_claimed_path(monkeypatch):
    appr = _objection()
    service = _service(monkeypatch, appr)
    seen = {}

    async def claimed(tenant_id, a, note, resolved_by):
        seen["by"] = resolved_by
        return {"id": str(a.id)}

    monkeypatch.setattr(service, "_resolve_claimed", claimed)
    await service.resolve("t", str(appr.id), "approve", resolved_by="owner", decided_by="owner")
    assert seen["by"] == "owner" and appr.payload["decided_by"] == "owner"
    assert oo.KIND in svc_mod.DURABLE_CLAIM_KINDS and oo.KIND in svc_mod.IDEMPOTENT_KINDS


def test_the_route_maps_owner_only_to_403():
    import inspect

    from life_graph.api import approvals as api

    source = inspect.getsource(api._resolve)
    assert "OwnerOnlyApprovalError" in source and "status_code=403" in source


# ── Approve: land through driver_pr ──────────────────────────


class _AddSession:
    def __init__(self):
        self.added = []

    def add(self, obj):
        obj.id = uuid.uuid4()
        self.added.append(obj)

    async def flush(self):
        return None


async def test_approve_lands_through_driver_pr_and_records_the_reason(monkeypatch):
    appr = _objection()
    appr.payload["decided_by"] = "owner"
    appr.resolution_note = "the count stays visible text: label in name"
    session = _AddSession()
    service = svc_mod.ApprovalService(session)
    calls = {}

    async def landing(_s, a, *, reason, decided_by):
        calls["reason"], calls["decided_by"] = reason, decided_by
        return {
            "task_id": TASK, "instruction": "Fix ARIA gaps", "branch": "lg/task-abc",
            "project_id": None,
            "overruled_objection": oo.overruled_record(a.payload, reason, decided_by, a.id),
        }  # fmt: skip

    async def local(*_a):
        return True

    async def apply_pr(pr, approve):
        calls["pr_kind"] = pr.kind
        pr.payload = {**pr.payload, "merge_commit": "f" * 40, "merged_locally": True}
        pr.resolution_note += "\nMerged locally into main as ffffffff"

    async def on_task(_s, tenant, task_id, record):
        calls["task"] = (tenant, task_id, record["reason"])

    async def outcome(_s, pr_id):
        calls["outcome"] = pr_id

    monkeypatch.setattr(oo, "prepare_landing", landing)
    monkeypatch.setattr(oo, "record_on_task", on_task)
    monkeypatch.setattr(service, "_is_local", local)
    monkeypatch.setattr(service, "_apply_driver_pr", apply_pr)
    from life_graph.services.dev import outcomes

    monkeypatch.setattr(outcomes.DevOutcomeRecorder, "handle", staticmethod(outcome))

    await service._apply(  # noqa: SLF001
        "t", appr, True, "owner"
    )
    (pr,) = session.added
    assert pr.kind == "driver_pr" and pr.status == "approved" and pr.source_ref == TASK
    assert pr.payload["decided_by"] == "owner" and pr.title.startswith(
        "Merge (objection overruled)"
    )
    assert calls["reason"] == appr.resolution_note.splitlines()[0]
    assert calls["decided_by"] == "owner" and calls["pr_kind"] == "driver_pr"
    assert calls["task"] == ("t", TASK, calls["reason"]) and calls["outcome"] == str(pr.id)
    assert appr.payload["overruled"]["objection"].startswith("PR-Agent")
    assert appr.payload["pr_approval_id"] == str(pr.id)
    assert appr.payload["merge_commit"] == "f" * 40
    assert appr.resolution_note.endswith("Merged locally into main as ffffffff")


async def test_approve_without_a_note_uses_the_default_reason(monkeypatch):
    appr = _objection()
    service = svc_mod.ApprovalService(_AddSession())

    async def landing(_s, a, *, reason, decided_by):
        raise oo.ObjectionLandingError(f"stop: {reason}")

    monkeypatch.setattr(oo, "prepare_landing", landing)
    with pytest.raises(svc_mod.ApprovalActionError, match=oo.DEFAULT_REASON):
        await service._apply("t", appr, True, "owner")  # noqa: SLF001


# ── Reject: dismiss the task ─────────────────────────────────


async def test_reject_dismisses_the_task(monkeypatch):
    from life_graph.services.dev import task_events
    from life_graph.services.dev import tasks as dev_tasks

    appr = _objection(status="rejected")
    appr.payload["decided_by"] = "owner"
    calls, events = {}, []

    async def dismiss(_s, tenant, task_id, *, by, note, decided_by):
        calls.update(tenant=tenant, task=task_id, by=by, note=note, decided_by=decided_by)
        return {"dismissed": True, "dismissal": {"by": by}, "from_stage": "needs_review"}

    monkeypatch.setattr(dev_tasks, "dismiss_in_session", dismiss)
    monkeypatch.setattr(task_events, "emit", lambda *a, **kw: events.append(a))
    await svc_mod.ApprovalService(_AddSession())._apply("t", appr, False, "owner")  # noqa: SLF001
    assert calls == {
        "tenant": "t", "task": TASK, "by": "owner",
        "note": "reviewer objection upheld", "decided_by": "owner",
    }  # fmt: skip
    assert events and events[0][2] == "dismissed"


# ── The card text ────────────────────────────────────────────


def test_detail_names_the_reviewer_the_objection_and_both_choices():
    text = oo.detail_for("second opinion", "needs_person", "PR-Agent: x", local=True)
    assert "asks a person to review" in text and "PR-Agent: x" in text
    assert "owner only" in text and "merge it locally" in text and "Reject to dismiss" in text
    assert "open a pull request" in oo.detail_for("r", "objected", "c", local=False)
    assert oo.title_for("Fix ARIA\nmore") == "Reviewer objected: Fix ARIA"


# ── prepare_landing against a real repository ───────────────


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path):
    repo = tmp_path / "proj"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "T")
    (repo / "a.txt").write_text("one\n")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-q", "-m", "base")
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "a.txt").write_text("one\ntwo\n")
    (repo / "b.txt").write_text("new\n")
    _git(repo, "add", "-A")
    diff = _git(repo, "diff", "--cached") + "\n"
    _git(repo, "reset", "-q", "--hard", "HEAD")
    return SimpleNamespace(path=repo, base=base, diff=diff)


@pytest.fixture
def landing_env(monkeypatch, repo):
    state = {"kept": {"diff": repo.diff, "base_commit": repo.base, "truncated": False}}

    async def kept(_s, _t, _id, *, max_chars):
        return state["kept"]

    async def waits(*_a):
        return None

    from life_graph.tools import _guards

    monkeypatch.setattr(oo.kept_diff, "kept", kept)
    monkeypatch.setattr(oo, "_check_task_waits", waits)
    monkeypatch.setattr(_guards, "resolve_in_roots", lambda p, tool_name: Path(p))
    return state


def _landing_appr(repo):
    return _objection(
        payload={
            "task_id": TASK,
            "repo_path": str(repo.path),
            "base_branch": "main",
            "instruction": "Fix ARIA gaps",
            "summary": "Did it",
            "driver": "claude_code",
            "reviewer": "second opinion",
            "verdict": "needs_person",
            "objection": "PR-Agent: count no longer announced",
            "checks": ["bun test"],
        }  # fmt: skip
    )


async def test_prepare_landing_commits_the_kept_diff_on_its_base(landing_env, repo):
    appr = _landing_appr(repo)
    out = await oo.prepare_landing(None, appr, reason="label in name", decided_by="owner")
    branch = f"lg/task-{TASK[:8]}"
    assert out["branch"] == branch and out["base_commit"] == repo.base
    assert out["base_branch"] == "main" and out["verified"] is True
    assert out["head_commit"] == _git(repo.path, "rev-parse", branch)
    assert _git(repo.path, "diff", repo.base, branch) + "\n" == repo.diff
    assert "overruled by the owner" in out["pr_description"]
    assert "> PR-Agent: count no longer announced" in out["pr_description"]
    assert out["overruled_objection"]["reason"] == "label in name"
    # Nothing else was touched: main is where it was, no worktree is left.
    assert _git(repo.path, "rev-parse", "main") == repo.base
    assert len(_git(repo.path, "worktree", "list").splitlines()) == 1
    # A retry reuses the same commit (idempotent push / merge).
    again = await oo.prepare_landing(None, appr, reason="label in name", decided_by="owner")
    assert again["head_commit"] == out["head_commit"]


async def test_prepare_landing_refuses_without_a_usable_kept_diff(landing_env, repo):
    appr = _landing_appr(repo)
    landing_env["kept"] = None
    with pytest.raises(oo.ObjectionLandingError, match="no diff"):
        await oo.prepare_landing(None, appr, reason="r", decided_by="owner")
    landing_env["kept"] = {"diff": repo.diff, "base_commit": repo.base, "truncated": True}
    with pytest.raises(oo.ObjectionLandingError, match="cut"):
        await oo.prepare_landing(None, appr, reason="r", decided_by="owner")
    landing_env["kept"] = {"diff": "garbage\n", "base_commit": repo.base, "truncated": False}
    with pytest.raises(oo.ObjectionLandingError, match="no longer applies"):
        await oo.prepare_landing(None, appr, reason="r", decided_by="owner")
    assert len(_git(repo.path, "worktree", "list").splitlines()) == 1


# ── The task must still be waiting ───────────────────────────


class _QuerySession:
    def __init__(self, *results):
        self.results = list(results)

    async def execute(self, _stmt):
        value = self.results.pop(0)
        return SimpleNamespace(scalar_one_or_none=lambda: value, first=lambda: value)


async def test_a_task_that_moved_on_is_refused():
    failed = SimpleNamespace(status="failed", properties={})
    await oo._check_task_waits(_QuerySession(failed, None), "t", TASK)  # noqa: SLF001
    for task, pr in (
        (SimpleNamespace(status="queued", properties={}), None),
        (SimpleNamespace(status="failed", properties={"dismissed": {"by": "owner"}}), None),
        (failed, (uuid.uuid4(),)),
        (None, None),
    ):
        with pytest.raises(oo.ObjectionLandingError):
            await oo._check_task_waits(_QuerySession(task, pr), "t", TASK)  # noqa: SLF001


# ── The dispatcher files it ──────────────────────────────────


def _run(**over):
    base = dict(
        handoff=None, continuation_round=0, worktree_origin="/repo", task_id=TASK,
        tenant_id="t", instruction="Fix ARIA gaps", result=SimpleNamespace(output="done"),
        driver=SimpleNamespace(name="claude_code"), project_uuid=None,
        verify_chain=["bun test"], session=object(),
        packet=SimpleNamespace(project_context={"base_branch": "main"}),
    )  # fmt: skip
    base.update(over)
    return SimpleNamespace(**base)


async def test_the_dispatcher_files_an_objection_approval(monkeypatch):
    from life_graph.drivers.dispatch_approvals import ApprovalFilingMixin

    filed, emitted = [], []

    async def file_approval(_session, tenant_id, payload):
        filed.append((tenant_id, payload))
        return SimpleNamespace(id=uuid.uuid4(), title="t", detail="d")

    class Host(ApprovalFilingMixin):
        async def _emit(self, event, data):
            emitted.append(data)

    monkeypatch.setattr(oo, "file_approval", file_approval)
    await Host()._file_objection_approval(_run(), "second opinion", "needs_person", "PR-Agent: x")  # noqa: SLF001
    ((tenant, payload),) = filed
    assert tenant == "t" and payload["objection"] == "PR-Agent: x"
    assert payload["base_branch"] == "main" and payload["verdict"] == "needs_person"
    assert emitted[0]["kind"] == oo.KIND

    for skip in (_run(handoff="branch"), _run(continuation_round=1), _run(worktree_origin=None)):
        await Host()._file_objection_approval(skip, "second opinion", "objected", "c")  # noqa: SLF001
    assert len(filed) == 1
