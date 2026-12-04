"""The 2026-12-04 morning review: five problems, one test group each.

A. A recurring schedule was skipped two nights as a "duplicate" of its own
   earlier task, which a local merge had never closed.
B. Triage asked the owner for code it could have read in the repository.
C. The nightly lint source made tasks for scripts under docs/research.
D. Skills-benchmark runs showed in the owner's waiting lists.
E. A merge waited on "no reviewer looked" although the dispatcher's reviewer had.
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from life_graph.services.dev import triage as tri
from life_graph.services.dev import triage_context as tc
from tests.unit.fakes import FakeSession, session_factory, sql

if TYPE_CHECKING:
    from pathlib import Path

# ── A. Recurring schedules and local merges ──────────────────


async def test_a_recurring_job_checks_only_its_own_queued_or_running_task(monkeypatch):
    from life_graph.services.dev import tasks as dev_tasks

    async def _never(*_a, **_k):
        raise AssertionError("a recurring job never passes the recent-duplicate guard")

    monkeypatch.setattr(dev_tasks, "_recent_duplicate", _never)
    session = FakeSession(None, None)  # advisory lock, no open copy of this schedule
    data = await dev_tasks.create_dev_task(
        session_factory(session),
        "t1",
        instruction="Nightly health check for race-app.",
        project={"id": str(uuid.uuid4()), "name": "race-app"},
        persona_name="code-fixer",
        start=False,
        properties={"origin": "schedule", "automation": {"job_id": "job-1"}},
        skip_recent_duplicates=True,
        recurring_job_id="job-1",
    )
    assert data["status"] == "queued" and "skipped" not in data
    text = sql(session.statements[1])
    assert "'job_id'" in text and "'job-1'" in text
    assert "'parked'" not in text  # a parked copy does not hold the run back
    assert session.commits == 1


async def test_a_local_merge_approval_records_the_merged_outcome(monkeypatch):
    from life_graph.models.db import Approval
    from life_graph.services.dev import outcomes

    seen = []

    async def _record(session, appr, outcome, *, source, note=None, decided_by=None):
        seen.append((outcome, source, decided_by))
        return True

    monkeypatch.setattr(outcomes, "record_outcome", _record)
    appr = Approval(
        id=uuid.uuid4(), tenant_id="t1", kind="driver_pr", title="x", status="approved",
        source="driver", resolved_by="owner",
        payload={
            "task_id": "6ff2f5c3", "decided_by": "delegate",
            "merged_locally": True, "merge_commit": "76d19193" + "0" * 32,
        },
    )  # fmt: skip
    session = FakeSession(objects={(Approval, appr.id): appr})
    assert await outcomes.DevOutcomeRecorder.handle(session, str(appr.id)) == "merged"
    assert seen == [("merged", "local_merge", "delegate")]


async def test_a_github_pr_approval_is_still_only_pr_opened(monkeypatch):
    from life_graph.models.db import Approval
    from life_graph.services.dev import outcome_log, outcomes

    async def _decision(*_a, **_k):
        return True

    monkeypatch.setattr(outcome_log, "record_decision", _decision)
    appr = Approval(
        id=uuid.uuid4(), tenant_id="t1", kind="driver_pr", title="x", status="approved",
        source="driver", resolved_by="owner", payload={"task_id": "x", "pr_url": "https://g/1"},
    )  # fmt: skip
    session = FakeSession(objects={(Approval, appr.id): appr})
    assert await outcomes.DevOutcomeRecorder.handle(session, str(appr.id)) == "pr_opened"


async def test_a_settle_local_merges_closes_the_ones_left_open(monkeypatch):
    from life_graph.models.db import Approval
    from life_graph.services.dev import outcomes

    stuck = Approval(
        id=uuid.uuid4(), tenant_id="t1", kind="driver_pr", title="x", status="approved",
        source="driver", resolved_by="owner",
        payload={"task_id": "a", "merged_locally": True, "merge_commit": "c" * 40},
    )  # fmt: skip
    seen = []

    async def _record(session, appr, outcome, *, source, note=None, decided_by=None):
        seen.append((str(appr.id), outcome, source))
        return True

    monkeypatch.setattr(outcomes, "record_outcome", _record)
    session = FakeSession([stuck.id], objects={(Approval, stuck.id): stuck})
    reports = await outcomes.settle_local_merges(session_factory(session))
    assert seen == [(str(stuck.id), "merged", "local_merge")]
    assert reports == [{"approval": str(stuck.id), "outcome": "merged", "local": True}]
    query = sql(session.statements[0])
    assert "'merged_locally'" in query and "'outcome'" in query


# ── B. Triage reads the code instead of asking for it ────────

_MODULE = """
import re
from typing import Any

_PATH = re.compile(r"[a-z]+\\.tsx")
LIMIT = 3
UNUSED = 1


def _helper(text: str) -> list[str]:
    return _PATH.findall(text)[:LIMIT]


def public(x: int) -> int:
    return x


def find_target(text: str) -> Any:
    if not text:
        return None
    return _helper(text) or public(0)
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "ui.py").write_text(_MODULE)
    (tmp_path / "tests" / "unit").mkdir(parents=True)
    return tmp_path


def test_b_nearby_definitions_show_what_the_target_uses(repo):
    from life_graph.services.dev import test_target

    block = test_target.build_context(
        repo, "Write unit tests, in a new file tests/unit/test_x.py, for `find_target` in pkg/ui.py"
    )
    assert "Module-level names it uses" in block
    assert "def _helper(text: str)" in block and "return _PATH.findall" in block  # private: source
    assert "def public(x: int) -> int" in block and "return x" not in block  # public: signature
    assert "_PATH = re.compile" in block and "LIMIT = 3" in block  # what the helper uses
    assert "from typing import Any" in block
    assert "UNUSED" not in block


@pytest.mark.parametrize(
    "question",
    [
        "Can you provide the full source code for `life_graph/services/dev/ui_target.py` "
        "including the private helpers and regex definitions?",
        "Can you provide the definitions of the module-level constants (STANDING_FOR, KIND_TYPES)?",
        "Please paste the implementation of `_helper`.",
    ],
)
def test_b_questions_that_ask_for_code(question):
    assert tc.asks_for_code(question)


@pytest.mark.parametrize(
    "question",
    [
        "What is the specific race condition involving 'alpha' that needs to be fixed?",
        "Should the dashboard show archived tasks too, or only active ones?",
    ],
)
def test_b_questions_about_intent(question):
    assert not tc.asks_for_code(question)


def test_b_lookup_finds_the_names_a_question_asks_for(repo):
    found = tc.lookup(
        repo,
        "Write unit tests for `find_target` in pkg/ui.py",
        "Can you provide the private helpers (`_helper`) and the regex `_PATH` and LIMIT?",
    )
    assert "def _helper" in found and "_PATH = re.compile" in found and "LIMIT = 3" in found


def test_b_lookup_returns_nothing_for_names_that_do_not_exist(repo):
    assert (
        tc.lookup(repo, "Fix pkg/ui.py", "Can you provide the source of `_missing_helper`?") == ""
    )


def test_b_lookup_gives_a_file_asked_for_by_path(repo):
    found = tc.lookup(repo, "Fix it", "Can you provide the full source code for pkg/ui.py?")
    assert "pkg/ui.py (whole file)" in found and "def find_target" in found


def test_b_task_context_for_a_todo_is_the_lines_around_it(repo):
    out = tc.task_context(repo, "Resolve this TODO comment in pkg/ui.py (around line 10): x")
    assert "pkg/ui.py, lines" in out and "def _helper" in out


def test_b_task_context_skips_a_test_target_the_dispatcher_already_added(repo):
    instruction = (
        "Write unit tests, in a new file tests/unit/test_x.py, for `find_target` in pkg/ui.py"
    )
    assert tc.task_context(repo, instruction, already=f"x\n{tc.TEST_TARGET_MARKER} ---\n") == ""
    assert "def find_target" in tc.task_context(repo, instruction)


def _chat(*replies):
    prompts: list[str] = []

    async def chat(_model, prompt):
        prompts.append(prompt)
        return json.dumps(replies[min(len(prompts) - 1, len(replies) - 1)])

    return chat, prompts


_ASKS = {
    "status": "unclear",
    "reason": "relies on private helpers not shown",
    "question": "Can you provide the full source code of the private helpers `_helper`?",
}
_READY = {"status": "ready", "criteria": ["returns None for empty text", "finds .tsx paths"]}


async def _run_triage(repo, chat, lookup=None, *, bug=False, context=None):
    return await tri.triage(
        instruction="Write unit tests for `find_target` in pkg/ui.py",
        workdir=repo,
        bug=bug,
        test_ctx={},
        model="ollama_chat/qwen3:14b",
        timeout=5,
        chat=chat,
        context=context,
        lookup=lookup,
    )


async def test_b_the_first_prompt_carries_the_code_context(repo):
    chat, prompts = _chat(_READY)
    result = await _run_triage(repo, chat, context="def find_target(text): ...")
    assert result.verdict == tri.READY
    assert "--- CODE" in prompts[0] and "def find_target(text): ..." in prompts[0]
    assert "Never ask the owner" in prompts[0]


async def test_b_a_code_question_gets_the_code_and_one_more_run(repo):
    chat, prompts = _chat(_ASKS, _READY)
    lookup = lambda asked: tc.lookup(repo, "Write unit tests for `find_target` in pkg/ui.py", asked)  # noqa: E731
    result = await _run_triage(repo, chat, lookup)
    assert result.verdict == tri.READY and result.criteria == _READY["criteria"]
    assert result.question is None
    assert len(prompts) == 2 and "def _helper" in prompts[1]
    assert result.code_lookup is not None and result.code_lookup["then"] == tri.READY


async def test_b_a_question_about_intent_still_reaches_the_owner(repo):
    intent = {
        "status": "unclear",
        "reason": "does not say which layout is wanted",
        "question": "Should archived items be listed too?",
    }
    chat, prompts = _chat(intent)
    result = await _run_triage(repo, chat, lambda _a: "def x(): ...")
    assert result.verdict == tri.UNCLEAR and result.question["text"].startswith("Should")
    assert len(prompts) == 1 and result.code_lookup is None


async def test_b_code_that_does_not_exist_leaves_the_question(repo):
    chat, prompts = _chat(_ASKS)
    result = await _run_triage(repo, chat, lambda _a: "")
    assert result.verdict == tri.UNCLEAR and len(prompts) == 1


async def test_b_still_asking_for_code_after_the_lookup_never_parks_on_the_owner(repo):
    chat, prompts = _chat(_ASKS, _ASKS)
    result = await _run_triage(repo, chat, lambda _a: "def _helper(): ...")
    assert len(prompts) == 2
    assert result.verdict == tri.READY and result.criteria == [] and result.question is None
    assert tri.criteria_block([]) == ""


def test_b_retriage_clears_the_verdict_but_keeps_it_on_record():
    from life_graph.models.db import AgentTask
    from life_graph.services.dev import tasks as dev_tasks

    question = {"text": "Can you provide the source?", "asked_by": "triage"}
    task = AgentTask(
        id=uuid.uuid4(), tenant_id="t1", status="parked", status_history=[],
        properties={
            "origin": "nightly",
            "triage": {"verdict": "unclear", "reason": "r"},
            "question": question,
            "park": {"reason": "triage", "awaits_answer": True},
        },
    )  # fmt: skip
    dev_tasks._retriage(task, now=datetime.now(UTC), decided_by="delegate")
    props = task.properties
    assert task.status == "queued" and "park" not in props and "question" not in props
    assert "verdict" not in props["triage"] and "resumed_by_owner" not in props["triage"]
    assert props["triage"]["previous"]["question"] == question
    assert props["triage"]["retriage"]["decided_by"] == "delegate"


# ── C. The lint source skips docs, research and generated folders ──


@pytest.mark.parametrize(
    ("path", "excluded"),
    [
        ("docs/research/2026-12-01-ui-design-capability/02-study-c-raw/run.py", True),
        ("research/notes/x.py", True),
        ("app/generated/models.py", True),
        ("api/client_generated/x.py", True),
        ("life_graph/services/dev/suggestions.py", False),
        ("life_graph/docs_index.py", False),
    ],
)
def test_c_default_exclusions(path, excluded):
    from life_graph.services.dev import suggestions as ds

    assert ds.lint_excluded(path, ds.lint_excludes()) is excluded


def test_c_a_project_adds_its_own(monkeypatch):
    from life_graph.config import settings
    from life_graph.services.dev import suggestions as ds

    monkeypatch.setattr(settings, "nightly_lint_exclude", "docs")
    globs = ds.lint_excludes(["scripts/one_off", "*_pb2.py"])
    assert ds.lint_excluded("scripts/one_off/a.py", globs)
    assert ds.lint_excluded("pkg/msg_pb2.py", globs)
    assert not ds.lint_excluded("research/a.py", globs)  # the setting was narrowed


async def test_c_lint_findings_never_make_a_task_under_docs(tmp_path, monkeypatch):
    from life_graph.config import settings
    from life_graph.services.dev import sandbox
    from life_graph.services.dev import suggestions as ds

    monkeypatch.setattr(settings, "verifier_sandbox", "docker")
    issues = [
        {"filename": "/work/docs/research/x/run.py", "code": "F401", "message": "m",
         "location": {"row": 1}},
        {"filename": "/work/app/a.py", "code": "F841", "message": "m", "location": {"row": 2}},
    ]  # fmt: skip
    argvs = []

    async def fake_run(argv, workdir, **kw):
        argvs.append(argv)
        return sandbox.SandboxResult(1, json.dumps(issues), "")

    monkeypatch.setattr(sandbox, "run", fake_run)
    found = await ds.lint_findings(tmp_path, None, ["legacy"])
    assert [f.title for f in found] == ["Fix ruff F841 in app/a.py"]
    excludes = argvs[0][argvs[0].index("--extend-exclude") + 1].split(",")
    assert {"docs", "research", "legacy", "migrations"} <= set(excludes)
    assert await ds.lint_findings(tmp_path, ["docs"]) == []  # nothing left to scan


# ── D. Skills-benchmark runs are not the owner's work ────────


def _task(i, origin, stage="needs_review", status="failed"):
    return {
        "id": f"t{i}", "title": f"task {i}", "origin": origin, "stage": stage, "status": status,
        "approvals": [], "completed_at": datetime.now(UTC).isoformat(), "pr_url": None,
    }  # fmt: skip


async def test_d_benchmark_runs_are_not_in_the_night_shift(monkeypatch):
    from life_graph.services import night_shift
    from life_graph.services.dev import tasks as dev_tasks

    async def _list(*_a, **_k):
        return [_task(1, "skill_bench"), _task(2, "skill_bench", "queued", "queued"),
                _task(3, "nightly")]  # fmt: skip

    monkeypatch.setattr(dev_tasks, "list_dev_tasks", _list)
    rep = await night_shift.report(FakeSession(), "t1")
    assert [w["id"] for w in rep["waiting"]] == ["t3"]
    assert rep["queued"] == 0


async def test_d_benchmark_runs_are_not_counted_in_the_morning_report(monkeypatch):
    from life_graph.services import night_shift
    from life_graph.services.morning_report import collect

    async def _list(*_a, **_k):
        return [_task(1, "skill_bench"), _task(2, "skill_bench", "dismissed")]

    async def _report(*_a, **_k):
        return {"merged": [], "waiting": [], "failed": [], "no_changes": [], "queued": 0}

    monkeypatch.setattr(collect, "list_dev_tasks", _list)
    monkeypatch.setattr(night_shift, "report", _report)
    counts, _failed, tasks = await collect.night_shift_facts(
        FakeSession(), "t1", datetime(2026, 1, 1, tzinfo=UTC)
    )
    assert counts["dismissed"] == 0 and tasks == {}


async def test_d_graded_runs_close_their_tasks_without_an_outcome_decision(monkeypatch):
    from life_graph.services.dev import tasks as dev_tasks
    from life_graph.services.skills import bench

    open_id, done_id = uuid.uuid4(), uuid.uuid4()
    calls = []

    async def _dismiss(sf, tenant_id, task_id, **kw):
        calls.append((task_id, kw))
        return {"dismissed": True}

    monkeypatch.setattr(dev_tasks, "dismiss_task", _dismiss)
    session = FakeSession(
        [str(open_id), str(done_id), "not-a-uuid"],
        [
            (open_id, "failed", {"origin": "skill_bench"}),
            (done_id, "failed", {"origin": "skill_bench", "dismissed": {"by": "x"}}),
        ],
    )
    closed = await bench.close_graded(session_factory(session), "t1")
    assert closed == [str(open_id)]
    ((task_id, kw),) = calls
    assert kw["log_decision"] is False and kw["decided_by"] == "delegate"
    assert kw["by"] == bench.CLOSED_BY


# ── E. The reviewer that looked is counted ───────────────────


def test_e_the_dispatchers_second_opinion_counts_as_a_reviewer():
    from life_graph.services.dev.autonomy_policy import AutoApprovalConditions, condition_reasons

    cond = AutoApprovalConditions(require_no_reviewer_objection=True)
    change = {"kind": "tests", "files": ["tests/unit/test_x.py"], "lines": 84}
    approved = {
        "autonomy": {"second_opinion": {"reviewer": "second_opinion", "verdict": "approved"}}
    }
    skipped = {"autonomy": {"second_opinion": {"reviewer": "second_opinion", "verdict": "skipped"}}}
    assert condition_reasons(cond, change, approved, "global") == []
    assert any(
        "no reviewer looked" in r for r in condition_reasons(cond, change, skipped, "global")
    )


def _merge_payload(**extra):
    return {
        "verified": True, "repo_path": "/repo", "base_commit": "a" * 40, "head_commit": "b" * 40,
        "instruction": "Write unit tests for sibling_page",
        "change": {"kind": "tests", "files": ["tests/unit/t.py"], "lines": 84, "review_reasons": []},
        "autonomy": {"risk": {"warn": 0, "block": 0, "complete": True}},
        **extra,
    }  # fmt: skip


async def test_e_an_unreviewed_change_is_reviewed_once(monkeypatch):
    from life_graph.services.dev import change_policy
    from tests.unit.fakes import fake_landed_diff

    fake_landed_diff(monkeypatch, "diff --git a/t.py b/t.py\n+def test_x(): ...\n")
    calls = []

    async def _opinion(instruction, diff):
        calls.append(diff)
        return True, "second opinion: ok (tests only)"

    monkeypatch.setattr(change_policy, "second_opinion", _opinion)
    payload = await change_policy.review_if_unreviewed(_merge_payload())
    assert payload["change"]["second_opinion"].startswith("second opinion: ok")
    assert await change_policy.review_if_unreviewed(payload) is None  # once
    assert len(calls) == 1


async def test_e_an_objection_becomes_a_review_reason(monkeypatch):
    from life_graph.services.dev import change_policy
    from tests.unit.fakes import fake_landed_diff

    fake_landed_diff(monkeypatch, "diff --git a/t.py b/t.py\n")

    async def _opinion(instruction, diff):
        return False, "second opinion: weakens a check"

    monkeypatch.setattr(change_policy, "second_opinion", _opinion)
    payload = await change_policy.review_if_unreviewed(_merge_payload())
    assert payload["change"]["review_reasons"] == ["second opinion: weakens a check"]


async def test_e_a_review_that_did_not_run_is_retried_later(monkeypatch):
    from life_graph.services.dev import change_policy
    from tests.unit.fakes import fake_landed_diff

    fake_landed_diff(monkeypatch, "diff --git a/t.py b/t.py\n")

    async def _opinion(instruction, diff):
        return False, "second-opinion review unavailable (TimeoutError)"

    monkeypatch.setattr(change_policy, "second_opinion", _opinion)
    assert await change_policy.review_if_unreviewed(_merge_payload()) is None


async def test_e_no_late_review_when_one_already_looked_or_unverified(monkeypatch):
    from life_graph.services.dev import change_policy

    async def _never(*_a):
        raise AssertionError("not needed")

    monkeypatch.setattr(change_policy, "second_opinion", _never)
    looked = _merge_payload(autonomy={"second_opinion": {"verdict": "approved"}})
    assert await change_policy.review_if_unreviewed(looked) is None
    assert await change_policy.review_if_unreviewed(_merge_payload(verified=False)) is None


async def test_e_the_auto_merge_path_reviews_before_the_gate(monkeypatch):
    from life_graph.services import approvals
    from life_graph.services.dev import change_policy

    seen = {}

    async def _review(payload):
        return {**payload, "change": {**payload["change"], "second_opinion": "second opinion: ok"}}

    async def _gate(session, tenant_id, payload):
        seen["note"] = payload["change"].get("second_opinion")
        return False, "not yet", {}

    monkeypatch.setattr(change_policy, "review_if_unreviewed", _review)
    monkeypatch.setattr(change_policy, "auto_gate", _gate)
    appr = SimpleNamespace(id=uuid.uuid4(), tenant_id="t1", payload=_merge_payload())
    await approvals.ApprovalService(FakeSession()).maybe_auto_merge(appr, "claude_code", None, True)
    assert seen["note"] == "second opinion: ok"
    assert appr.payload["change"]["second_opinion"] == "second opinion: ok"
