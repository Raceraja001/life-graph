"""Measurement (2026-11-29): outcome coverage, panel verdicts on the row, who
decided, the weekly keep-sample, and non-local team waves.

A devil's-advocate review found the outcome log measured against data it did
not have: tasks with no row, panel verdicts only on the task, every approval
recorded as the owner's although an agent made it under delegation.
"""

from __future__ import annotations

import random
import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from life_graph.config import settings
from life_graph.models.dev_outcomes import DevOutcomeLog
from life_graph.services.dev import keep_sample, outcome_log, teams
from life_graph.services.dev.team_scope import wave_limits
from tests.unit.fakes import FakeResult, FakeSession

# ── Who decided ──────────────────────────────────────────────


@pytest.mark.parametrize(
    ("label", "who"),
    [
        ("owner", "owner"),
        ("owner:local", "owner"),
        ("telegram", "owner"),
        ("phone:abc123", "owner"),
        ("service-key:1a2b3c4d", "delegate"),
        ("auto: small trusted plan", "delegate"),
        ("system", "delegate"),
        (None, "delegate"),
    ],
)
def test_decided_by_for_resolver_labels(label, who):
    assert outcome_log.decided_by_for(label) == who


def _request(monkeypatch, *, owner: bool, header: str | None = None):
    from life_graph.api import approval_identity

    monkeypatch.setattr(
        approval_identity, "ingress_for", lambda _r: SimpleNamespace(is_owner=owner)
    )
    return SimpleNamespace(headers={"X-Decided-By": header} if header else {})


def test_owner_key_without_a_claim_is_the_owner(monkeypatch):
    from life_graph.api.approval_identity import decided_by

    assert decided_by(_request(monkeypatch, owner=True)) == "owner"


def test_owner_key_saying_delegate_is_a_delegate(monkeypatch):
    from life_graph.api.approval_identity import decided_by

    assert decided_by(_request(monkeypatch, owner=True), "delegate") == "delegate"
    assert decided_by(_request(monkeypatch, owner=True, header="Delegate")) == "delegate"


def test_a_service_key_cannot_claim_to_be_the_owner(monkeypatch):
    from life_graph.api.approval_identity import decided_by

    assert decided_by(_request(monkeypatch, owner=False), "owner") == "delegate"


async def test_approval_resolve_stores_decided_by(monkeypatch):
    from life_graph.models.db import Approval
    from life_graph.services.approvals import ApprovalService

    appr = Approval(
        id=uuid.uuid4(), tenant_id="t1", kind="driver_pr", title="x", status="pending",
        source="dev", payload={"task_id": "abc"},
    )  # fmt: skip
    service = ApprovalService(FakeSession(objects={(Approval, appr.id): appr}))

    async def _nothing(*_a, **_k):
        return None

    monkeypatch.setattr(service, "_claim", _nothing)
    monkeypatch.setattr(service, "_apply", _nothing)
    await service.resolve("t1", str(appr.id), "reject", resolved_by="owner", decided_by="delegate")
    assert appr.payload["decided_by"] == "delegate" and appr.status == "rejected"


async def test_recorder_logs_who_opened_a_pr(monkeypatch):
    from life_graph.models.db import Approval
    from life_graph.services.dev import outcomes

    appr = Approval(
        id=uuid.uuid4(), tenant_id="t1", kind="driver_pr", title="x", status="approved",
        source="dev", resolved_by="owner", payload={"task_id": "task-1", "decided_by": "delegate"},
    )  # fmt: skip
    seen = []

    async def _decision(session, tenant, task_id, decision, *, decided_by, **_k):
        seen.append((tenant, task_id, decision, decided_by))
        return True

    monkeypatch.setattr(outcome_log, "record_decision", _decision)
    session = FakeSession(objects={(Approval, appr.id): appr})
    assert await outcomes.DevOutcomeRecorder.handle(session, str(appr.id)) == "pr_opened"
    assert seen == [("t1", "task-1", "pr_opened", "delegate")]


async def test_a_delegate_merge_is_not_compared_with_the_panel(monkeypatch):
    import life_graph.autonomy.trust.service as trust_mod
    from life_graph.models.db import AgentTask
    from life_graph.services.dev import outcomes

    class _Trust:
        def __init__(self, _s):
            pass

        async def record_success(self, *a):
            return None

    seen = {}

    async def _decision(session, tenant, task_id, decision, *, decided_by, panel=None, note=None):
        seen.update(decided_by=decided_by, panel=panel)
        return True

    monkeypatch.setattr(trust_mod, "TrustScoreService", _Trust)
    monkeypatch.setattr(outcome_log, "record_decision", _decision)
    tid = uuid.uuid4()
    task = SimpleNamespace(properties={"review_panel": {"verdict": "approve", "mode": "shadow"}})
    appr = SimpleNamespace(tenant_id="t1", payload={"task_id": str(tid), "driver": "local"})
    session = FakeSession(objects={(AgentTask, tid): task})
    await outcomes.record_outcome(session, appr, "merged", source="t", decided_by="delegate")
    assert seen["decided_by"] == "delegate"
    assert seen["panel"]["owner_agreement"] is None

    appr.payload.pop("outcome", None)
    await outcomes.record_outcome(session, appr, "merged", source="t", decided_by="owner")
    assert seen["panel"]["owner_agreement"] == "agree"


# ── The panel on the row ─────────────────────────────────────

_PANEL = {
    "mode": "shadow",
    "verdict": "objection",
    "reason": "qwen3-coder:30b: drops the tenant filter",
    "risky": ["protected path"],
    "gated": False,
    "members": [
        {
            "model": "ollama_chat/qwen3-coder:30b",
            "verdict": "objection",
            "reason": "drops the tenant filter",
            "evidence": {"failure": "leaks rows", "affected": "tenants", "file": "a.py", "line": 3},
            "score": 3,
        },
        {"model": "ollama_chat/gpt-oss:20b", "verdict": "approve", "reason": "ok", "score": 8},
    ],
}


def test_panel_review_keeps_every_member():
    entry = outcome_log.panel_review(_PANEL)
    assert entry["reviewer"] == "panel" and entry["verdict"] == "objected"
    assert entry["panel_verdict"] == "objection" and entry["mode"] == "shadow"
    first, second = entry["members"]
    assert first["model"] == "ollama_chat/qwen3-coder:30b" and first["veto"] is True
    assert first["evidence"]["file"] == "a.py" and first["score"] == 3
    assert second["veto"] is False and second["score"] == 8
    assert outcome_log.panel_review(None) is None


def _run(panel):
    return SimpleNamespace(second_opinion=None, review_results=[], panel_record=panel)


def test_a_shadow_panel_is_recorded_but_does_not_set_the_verdict():
    from life_graph.drivers.ladder_steps import _reviews

    reviews, verdict = _reviews(_run(_PANEL))
    assert [r["reviewer"] for r in reviews] == ["panel"] and verdict == "skipped"


def test_an_enforcing_panel_sets_the_verdict():
    from life_graph.drivers.ladder_steps import _reviews

    _reviews_, verdict = _reviews(_run({**_PANEL, "mode": "enforce"}))
    assert verdict == "objected"


async def test_attach_panel_replaces_the_rows_panel_entry():
    row = DevOutcomeLog(
        tenant_id="t1", task_id="x", outcome="landed", properties={},
        reviews=[{"reviewer": "second_opinion", "verdict": "approved"},
                 {"reviewer": "panel", "verdict": "skipped"}],
    )  # fmt: skip
    session = FakeSession(FakeResult([row]))
    assert await outcome_log.attach_panel(lambda: session, "t1", "x", _PANEL)
    assert [r["reviewer"] for r in row.reviews] == ["second_opinion", "panel"]
    assert row.reviews[1]["verdict"] == "objected" and session.commits == 1
    assert row.properties["review_panel"] == _PANEL


# ── Outcome coverage ─────────────────────────────────────────


def _task(status, **kw):
    now = datetime.now(UTC)
    return SimpleNamespace(
        id=uuid.uuid4(), tenant_id="t1", project_id=None, task_type="code_change",
        assigned_agent="code-fixer", instructions="Add a test", description=None,
        status=status, error=kw.get("error"), cancel_reason=None,
        started_at=None, created_at=now - timedelta(seconds=30), completed_at=now,
        status_history=[{"status": status, "note": kw.get("note")}],
        properties=kw.get("properties", {}),
    )  # fmt: skip


def test_a_team_worker_cancelled_before_it_started_gets_a_row():
    task = _task(
        "cancelled", note="cancelled before it started", properties={"origin": "team_worker"}
    )
    row = outcome_log.undispatched_row(task)
    assert row["outcome"] == "cancelled"
    assert "start_driver" not in row  # not counted by the top-rung cap
    assert row["error"] == "cancelled before it started"
    assert row["properties"] == {
        "undispatched": True,
        "status": "cancelled",
        "origin": "team_worker",
    }
    assert row["task_id"] == str(task.id) and row["duration_ms"] >= 0


def test_a_task_stopped_before_dispatch_is_not_a_failure_for_the_floor():
    row = outcome_log.undispatched_row(_task("failed", error="Not run: task 1 ended as failed"))
    assert row["outcome"] == "not_run" and row["outcome"] not in outcome_log.FAILED_OUTCOMES


async def test_close_gaps_writes_one_row_per_unlogged_task(monkeypatch):
    tasks = [_task("cancelled"), _task("failed")]
    written = []

    async def _write(_sf, row):
        written.append(row)
        return True

    monkeypatch.setattr(outcome_log, "write", _write)
    session = FakeSession(FakeResult(tasks))
    assert await outcome_log.close_gaps(lambda: session) == 2
    text = str(session.statements[0].compile(compile_kwargs={"literal_binds": True}))
    # Only tasks without any row, finished in the lookback and settled.
    assert "NOT (EXISTS" in text and "dev_outcome_log" in text and "completed_at" in text
    assert [r["outcome"] for r in written] == ["cancelled", "not_run"]


async def test_close_gaps_never_raises():
    def _broken():
        raise RuntimeError("db down")

    assert await outcome_log.close_gaps(_broken) == 0


# ── The keep sample ──────────────────────────────────────────


def test_stratified_pick_gives_every_stratum_a_turn():
    rows = [("claude_code", "top")] * 20 + [("local", "bottom")] * 2 + [("codex", "middle")]
    picked = keep_sample.stratified_pick(rows, 4, random.Random(1), key=lambda r: r)
    assert len(picked) == 4
    assert {"claude_code", "local", "codex"} <= {p[0] for p in picked}
    assert keep_sample.stratified_pick(rows[:2], 8, random.Random(1), key=lambda r: r) == rows[:2]


def test_compute_stats_rates_and_agreement():
    stats = keep_sample.compute_stats(
        [
            (True, "claude_code", "top", "nightly", "approve"),
            (False, "claude_code", "top", "nightly", "objection"),
            (False, "local", "bottom", "manual", "approve"),
            (True, "local", "bottom", "schedule", None),
        ]
    )
    assert stats["decided"] == 4 and stats["keep_rate"]["rate"] == 0.5
    cell = stats["by_driver"]["claude_code"]
    assert (cell["kept"], cell["total"], cell["rate"], cell["n"]) == (1, 2, 0.5, 2)
    assert cell["enough"] is False and cell["note"] == "too few labels"
    assert 0 < cell["low"] < 0.5 < cell["high"] < 1
    assert stats["by_source"]["schedule"]["rate"] == 1.0
    agreement = stats["panel_agreement"]
    assert agreement["compared"] == 3 and agreement["agree"] == 2
    assert agreement["veto_and_down"] == 1 and agreement["approve_and_down"] == 1


def test_compute_stats_empty():
    stats = keep_sample.compute_stats([])
    assert stats["decided"] == 0 and stats["panel_agreement"]["rate"] is None


def test_item_shape():
    row = DevOutcomeLog(
        tenant_id="t1", task_id="abc", outcome="landed", final_driver="claude_code",
        final_tier="top", properties={"review_panel": {"verdict": "approve"}}, reviews=[],
    )  # fmt: skip
    task = SimpleNamespace(
        title=None,
        instructions="\nFix the flaky test\nmore",
        description=None,
        properties={"project_name": "race-app", "origin": "nightly"},
    )
    item = keep_sample.item(row, task, "https://github.com/o/r/pull/1")
    assert item["title"] == "Fix the flaky test" and item["project"] == "race-app"
    assert item["panel_verdict"] == "approve" and item["source"] == "nightly"
    assert item["diff_url"] == "/kernel/drivers/tasks/abc/diff" and item["keep"] is None


async def test_keep_answer_refuses_a_delegate(monkeypatch):
    from life_graph.api import approval_identity, drivers_keep

    monkeypatch.setattr(approval_identity, "ingress_for", lambda _r: SimpleNamespace(is_owner=True))
    monkeypatch.setattr(drivers_keep, "owner_only", lambda *_a: None)
    request = SimpleNamespace(headers={"X-Decided-By": "delegate"})
    body = drivers_keep.KeepBody(keep=True)
    with pytest.raises(HTTPException) as err:
        await drivers_keep.answer_keep_sample(str(uuid.uuid4()), body, request)
    assert err.value.status_code == 403


def test_keep_routes_are_registered():
    from life_graph.api.drivers_keep import router

    paths = {r.path for r in router.routes}
    assert {"/kernel/drivers/keep-sample", "/kernel/drivers/keep-sample/{task_id}"} <= paths


# ── Team waves ───────────────────────────────────────────────


def test_wave_limits_only_lift_all_nonlocal_waves():
    scopes = [["a.py"], ["b.py"], ["a.py"], ["c.py"]]  # waves: [0, 1, 3], [2]
    assert wave_limits(scopes, [True, True, True, True], 1, 2) == [2, 2, 2, 2]
    assert wave_limits(scopes, [True, False, True, True], 1, 2) == [1, 1, 2, 1]
    assert wave_limits(scopes, [True] * 4, 1, 0) == [1, 1, 1, 1]
    assert wave_limits(scopes, [True] * 4, 3, 2) == [3, 3, 3, 3]


def test_team_mode_turns_on_with_the_nonlocal_setting(monkeypatch):
    items = ["Do a. Files: a.py", "Do b. Files: b.py"]
    monkeypatch.setattr(settings, "driver_team_max_parallel", 1)
    monkeypatch.setattr(settings, "driver_team_nonlocal_max_parallel", 0)
    assert not teams.team_mode(items)
    monkeypatch.setattr(settings, "driver_team_nonlocal_max_parallel", 2)
    assert teams.team_mode(items)
