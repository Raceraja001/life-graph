"""The readiness / bug triage gate (services/dev/triage.py, drivers/triage_step.py)."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import pytest

from life_graph.autonomy import kill_switch
from life_graph.config import settings
from life_graph.drivers import triage_step
from life_graph.drivers.triage_step import TriageMixin, log_record
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev import triage as tri
from life_graph.services.morning_report import collect, compose

if TYPE_CHECKING:
    from pathlib import Path

REAL_TRIAGE = True
MODEL = "ollama_chat/qwen3-coder:30b"

BUGGY = "def add(a, b):\n    return a - b\n"
FIXED = "def add(a, b):\n    return a + b  # fixed\n"
REPRO_TEST = "from calc import add\n\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n"


def _repo(tmp_path: Path, source: str) -> Path:
    """A tiny project: calc.py plus one existing test, like a real worktree at its base."""
    (tmp_path / "calc.py").write_text(source)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_other.py").write_text("def test_ok():\n    assert True\n")
    (tmp_path / "conftest.py").write_text(
        "import sys, pathlib\nsys.path.insert(0, str(pathlib.Path(__file__).parent))\n"
    )
    return tmp_path


async def _pytest(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """The acceptance runner's contract, on the host: (passed, {returncode, stdout})."""
    refs = list(ctx["acceptance_tests"])
    proc = await asyncio.to_thread(
        subprocess.run,
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *refs],
        cwd=workdir,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return proc.returncode == 0, {"returncode": proc.returncode, "stdout": proc.stdout}


def _chat(*replies: Any):
    calls: list[str] = []

    async def chat(model: str, prompt: str) -> str:
        calls.append(prompt)
        reply = replies[min(len(calls), len(replies)) - 1]
        if isinstance(reply, BaseException):
            raise reply
        return reply if isinstance(reply, str) else json.dumps(reply)

    chat.calls = calls  # type: ignore[attr-defined]
    return chat


async def _run(tmp: Path, chat, *, bug: bool = True, run_tests=_pytest) -> tri.TriageResult:
    return await tri.triage(
        instruction="Fix: add() returns the wrong sum",
        workdir=tmp,
        bug=bug,
        test_ctx={},
        model=MODEL,
        timeout=5,
        chat=chat,
        run_tests=run_tests,
    )


# ── Who is triaged ──────────────────────────────────────


@pytest.mark.parametrize(
    ("props", "instruction", "expected"),
    [
        ({"origin": "intake"}, "Add a dark mode toggle", "intake"),
        ({"origin": "nightly"}, "Write unit tests for `f` in a.py", "nightly"),
        ({"origin": "watcher"}, "Fix the crash when the list is empty", "bug"),
        ({"origin": "schedule"}, "Fix the crash when the list is empty", None),
        (
            {"origin": "watcher"},
            "Nightly health check for race-app. Run the tests. If anything fails, fix it.",
            None,
        ),
        ({"origin": "intake", "requested_by": "owner"}, "Fix the bug", None),
        ({"origin": "dashboard", "interactive": True}, "Fix the bug", None),
        ({"interactive": True, "triage_requested": True}, "Add a page", "requested"),
        ({"origin": "plan_approval"}, "Fix the parser error", None),
        ({"origin": "team_worker"}, "Fix the parser error", None),
        ({"origin": "intake", "automation": {"external_key": "ci:1:build"}}, "CI", "intake"),
    ],
)
def test_who_is_triaged(props, instruction, expected):
    assert tri.applies(props, instruction, "code_change") == expected


def test_a_plan_task_is_never_triaged():
    assert tri.applies({"origin": "intake"}, "Fix it", "plan") is None


def test_the_switch_turns_it_off(monkeypatch):
    monkeypatch.setattr(settings, "driver_triage_enabled", False)
    assert tri.applies({"origin": "intake"}, "Fix it", "code_change") is None


def test_bug_tasks_by_title_or_finding():
    assert tri.is_bug_task("Fix failing CI: build", {})
    assert tri.is_bug_task("Something", {"finding_kind": "failing_ci"})
    assert not tri.is_bug_task("Add a settings page\nit should not error", {})


# ── A fake repo where the bug reproduces, and one where it does not ──


async def test_bug_reproduces_on_the_base_and_the_test_stays(tmp_path):
    repo = _repo(tmp_path, BUGGY)
    chat = _chat(
        {"status": "ready", "test_path": "tests/test_repro_add.py", "test_code": REPRO_TEST}
    )
    result = await _run(repo, chat)
    assert result.verdict == tri.REPRODUCED
    assert result.proceeds and not result.parks
    assert result.repro["nodes"] == ["tests/test_repro_add.py::test_add_sums"]
    assert result.repro["base"]["returncode"] == 1
    assert (repo / "tests/test_repro_add.py").read_text() == REPRO_TEST
    # The final diff must make it pass: once the bug is fixed, the bound node passes.
    (repo / "calc.py").write_text(FIXED)
    passed, _ = await _pytest(repo, {"acceptance_tests": result.repro["nodes"]})
    assert passed is True


async def test_bug_that_does_not_reproduce_parks_with_one_question(tmp_path):
    repo = _repo(tmp_path, FIXED)
    chat = _chat(
        {"status": "ready", "test_path": "tests/test_repro_add.py", "test_code": REPRO_TEST}
    )
    result = await _run(repo, chat)
    assert result.verdict == tri.UNREPRODUCIBLE
    assert result.parks
    assert not (repo / "tests/test_repro_add.py").exists()  # nothing left behind
    assert result.question["asked_by"] == "triage"
    assert result.question["text"].count("?") == 1
    assert result.question["options"]


async def test_a_test_that_cannot_import_is_not_a_reproduction(tmp_path):
    repo = _repo(tmp_path, BUGGY)
    broken = "from calc import nothing_here\n\n\ndef test_x():\n    assert nothing_here()\n"
    chat = _chat(
        {"status": "ready", "test_path": "tests/test_repro_a.py", "test_code": broken},
        {"status": "ready", "test_path": "tests/test_repro_b.py", "test_code": broken},
    )
    result = await _run(repo, chat)
    assert result.verdict == tri.UNREPRODUCIBLE
    assert result.attempts == 2
    assert "did not run cleanly" in chat.calls[1]  # the second try was told why
    assert not list((repo / "tests").glob("test_repro_*.py"))


async def test_the_second_attempt_can_repair_the_test(tmp_path):
    repo = _repo(tmp_path, BUGGY)
    chat = _chat(
        "I think the bug is real.",
        {"status": "ready", "test_path": "tests/test_repro_add.py", "test_code": REPRO_TEST},
    )
    result = await _run(repo, chat)
    assert result.verdict == tri.REPRODUCED and result.attempts == 2


@pytest.mark.parametrize(
    "reply",
    [
        {"status": "ready", "test_path": "../evil.py", "test_code": REPRO_TEST},
        {"status": "ready", "test_path": "/tmp/test_x.py", "test_code": REPRO_TEST},
        {"status": "ready", "test_path": "tests/test_other.py", "test_code": REPRO_TEST},
        {"status": "ready", "test_path": "tests/test_n.py", "test_code": "x = 1\n"},
    ],
)
async def test_unusable_test_files_are_refused(tmp_path, reply):
    repo = _repo(tmp_path, BUGGY)
    result = await _run(repo, _chat(reply))
    assert result.verdict == tri.UNREPRODUCIBLE
    assert (repo / "tests/test_other.py").read_text().startswith("def test_ok")


@pytest.mark.parametrize("verdict", ["stale", "already_fixed", "unclear", "unreproducible"])
async def test_the_models_own_verdict_parks(tmp_path, verdict):
    reply = {
        "status": verdict,
        "reason": "add() was removed",
        "question": "Is add() still used anywhere? And another thing?",
        "options": ["Yes", "No"],
    }
    result = await _run(_repo(tmp_path, BUGGY), _chat(reply))
    assert result.verdict == verdict
    assert result.question["text"] == "Is add() still used anywhere?"  # exactly one question
    assert result.question["options"] == ["Yes", "No"]


async def test_criteria_for_a_non_bug_task(tmp_path):
    reply = {"status": "ready", "criteria": ["Shows a toggle", "Remembers it", "shows a toggle"]}
    result = await _run(_repo(tmp_path, FIXED), _chat(reply), bug=False)
    assert result.verdict == tri.READY
    assert result.criteria == ["Shows a toggle", "Remembers it"]
    assert "AC-2: Remembers it" in tri.criteria_block(result.criteria)


async def test_too_few_criteria_twice_is_unclear(tmp_path):
    reply = {"status": "ready", "criteria": ["Works"]}
    result = await _run(_repo(tmp_path, FIXED), _chat(reply, reply), bug=False)
    assert result.verdict == tri.UNCLEAR and result.question["asked_by"] == "triage"


# ── Fail-closed: triage that cannot run is never a pass ──


async def test_a_model_timeout_is_unverified(tmp_path):
    async def slow(model, prompt):
        await asyncio.sleep(10)

    result = await tri.triage(
        instruction="Fix it", workdir=tmp_path, bug=True, test_ctx={}, model=MODEL,
        timeout=0.05, chat=slow, run_tests=_pytest,
    )  # fmt: skip
    assert result.verdict == tri.UNVERIFIED and not result.proceeds


async def test_a_model_that_does_not_load_in_time_is_unverified(tmp_path):
    """Loading has its own limit, apart from the per-call one (night shift 2026-11-30)."""

    async def stuck(model):
        await asyncio.sleep(10)

    chat = _chat({"status": "ready", "criteria": ["Adds", "Subtracts"]})
    result = await tri.triage(
        instruction="Add sub()", workdir=tmp_path, bug=False, test_ctx={}, model=MODEL,
        timeout=5, chat=chat, run_tests=_pytest, load=stuck, load_timeout=0.05,
    )  # fmt: skip
    assert result.verdict == tri.UNVERIFIED and not result.proceeds
    assert "did not load within 0.05s" in result.reason
    assert chat.calls == []  # no prompt is sent to a model that is not loaded


async def test_a_load_error_is_unverified(tmp_path):
    async def broken(model):
        raise ConnectionError("ollama down")

    chat = _chat({"status": "ready", "criteria": ["Adds", "Subtracts"]})
    result = await tri.triage(
        instruction="Add sub()", workdir=tmp_path, bug=False, test_ctx={}, model=MODEL,
        timeout=5, chat=chat, run_tests=_pytest, load=broken, load_timeout=5,
    )  # fmt: skip
    assert result.verdict == tri.UNVERIFIED and "could not be loaded" in result.reason
    assert chat.calls == []


async def test_a_slow_load_does_not_eat_the_call_limit(tmp_path):
    """A load longer than the per-call limit is fine when it fits the load limit."""
    loaded: list[str] = []

    async def slow_load(model):
        await asyncio.sleep(0.3)
        loaded.append(model)

    chat = _chat({"status": "ready", "criteria": ["Adds", "Subtracts"]})
    result = await tri.triage(
        instruction="Add sub()", workdir=tmp_path, bug=False, test_ctx={}, model=MODEL,
        timeout=0.2, chat=chat, run_tests=_pytest, load=slow_load, load_timeout=5,
    )  # fmt: skip
    assert result.verdict == tri.READY and loaded == [MODEL]


async def test_load_local_asks_ollama_with_the_shared_context_size(monkeypatch):
    from life_graph.services.llm import local_runtime

    sent: list[tuple[str, dict]] = []

    class _Resp:
        def raise_for_status(self) -> None:
            return None

    class _Client:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

        async def post(self, url, json):
            sent.append((url, json))
            return _Resp()

    monkeypatch.setattr("httpx.AsyncClient", _Client)
    monkeypatch.setattr(local_runtime, "keep_alive", lambda: "300s")
    await tri.load_local("ollama_chat/qwen3:14b")
    await tri.load_local("lm_studio/other")  # nothing to load outside Ollama
    assert len(sent) == 1
    url, body = sent[0]
    assert url.endswith("/api/generate")
    assert body == {
        "model": "qwen3:14b",
        "keep_alive": "300s",
        "options": {"num_ctx": local_runtime.num_ctx()},
    }


def test_the_default_triage_model_fits_the_gpu():
    """qwen3-coder:30b (18.6 GB) cannot stay loaded on the 16 GB GPU; triage must not use it."""
    from life_graph.config.drivers import DriverSettings

    field = DriverSettings.model_fields
    assert field["driver_triage_model"].default == "ollama_chat/qwen3:14b"
    assert field["driver_triage_load_timeout_seconds"].default > (
        field["driver_triage_timeout_seconds"].default
    )


async def test_a_model_error_is_unverified(tmp_path):
    result = await _run(_repo(tmp_path, BUGGY), _chat(ConnectionError("ollama down")))
    assert result.verdict == tri.UNVERIFIED


async def test_unreadable_replies_are_unverified(tmp_path):
    result = await _run(_repo(tmp_path, BUGGY), _chat("no json", "still none"))
    assert result.verdict == tri.UNVERIFIED


async def test_no_test_runner_is_unverified(tmp_path):
    async def no_runner(workdir, ctx):
        return None, {"note": "pytest is not installed in the project environment"}

    repo = _repo(tmp_path, BUGGY)
    chat = _chat(
        {"status": "ready", "test_path": "tests/test_repro_add.py", "test_code": REPRO_TEST}
    )
    result = await _run(repo, chat, run_tests=no_runner)
    assert result.verdict == tri.UNVERIFIED
    assert not (repo / "tests/test_repro_add.py").exists()


async def test_a_paid_model_is_refused(tmp_path):
    result = await tri.triage(
        instruction="Fix it", workdir=tmp_path, bug=True, test_ctx={},
        model="anthropic/claude-x", timeout=1, chat=_chat("{}"), run_tests=_pytest,
    )  # fmt: skip
    assert result.verdict == tri.UNVERIFIED and "not a local model" in result.reason


def test_parse_reply_reads_fenced_or_bare_json():
    assert tri.parse_reply('```json\n{"status": "ready"}\n```') == {"status": "ready"}
    assert tri.parse_reply('Sure: {"status": "stale"} done') == {"status": "stale"}
    assert tri.parse_reply("nothing") is None


def test_test_nodes_bind_functions_and_class_methods():
    src = "def test_a():\n    pass\n\nclass TestB:\n    def test_c(self):\n        pass\n"
    assert tri.test_nodes("t.py", src) == ["t.py::test_a", "t.py::TestB::test_c"]
    assert tri.test_nodes("t.py", "def (") == []


# ── The dispatch step ─────────────────────────────────────


class _Gate(TriageMixin):
    def __init__(self, props: dict | None):
        self.props = props
        self.saved: list[tuple[dict, dict | None]] = []

    async def _task_properties(self, run):
        return self.props

    async def _save_triage(self, run, record, question=None):
        self.saved.append((record, question))

    @staticmethod
    async def _end_transaction(session):
        return None


def _dispatch_run(worktree: Path | None, instruction: str = "Fix: add() is wrong"):
    return SimpleNamespace(
        task_id="5b0d7a52-0000-4000-8000-000000000001",
        tenant_id="t1",
        instruction=instruction,
        task_type="code_change",
        continuation_round=0,
        seed=None,
        handoff=None,
        worktree=worktree,
        workdir=worktree,
        packet=SimpleNamespace(
            instruction=instruction, project_context={"sandbox_toolchain": "py"}
        ),
        acceptance_tests=None,
        verify_chain=["tests_pass"],
        session=None,
        triage=None,
        triage_halted=False,
        result=None,
    )


@pytest.fixture
def fake_triage(monkeypatch):
    holder: dict[str, Any] = {}

    async def fake(**kwargs):
        holder["kwargs"] = kwargs
        return holder["result"]

    monkeypatch.setattr(triage_step.tri, "triage", fake)
    return holder


async def test_step_reproduced_binds_the_test_as_the_acceptance_check(tmp_path, fake_triage):
    repro = {"path": "tests/test_r.py", "nodes": ["tests/test_r.py::test_x"], "content": "x"}
    fake_triage["result"] = tri.TriageResult(verdict=tri.REPRODUCED, kind="bug", repro=repro)
    gate, run = _Gate({"origin": "intake"}), _dispatch_run(tmp_path)
    assert await gate._triage_gate(run) is False
    assert run.acceptance_tests == ["tests/test_r.py::test_x"]
    assert run.verify_chain == ["tests_pass", "acceptance_tests_pass"]
    assert "REPRODUCTION TEST" in run.packet.instruction
    assert fake_triage["kwargs"]["test_ctx"] == {"sandbox_toolchain": "py"}
    assert gate.saved[0][0]["verdict"] == tri.REPRODUCED and gate.saved[0][1] is None


async def test_step_parks_with_one_question(tmp_path, fake_triage):
    question = tri.question_for(tri.STALE, {"question": "Still wanted?"})
    fake_triage["result"] = tri.TriageResult(verdict=tri.STALE, reason="gone", question=question)
    gate, run = _Gate({"origin": "nightly"}), _dispatch_run(tmp_path)
    assert await gate._triage_gate(run) is True
    assert run.triage_halted and run.result.success is False
    park = run.result.metadata["park"]
    assert park["awaits_answer"] is True and park["resume_at"] is None
    assert park["question"]["asked_by"] == "triage"
    assert gate.saved[0][1]["text"] == "Still wanted?"  # properties.question
    assert dev_tasks.final_status(run.result) == dev_tasks.PARKED


async def test_step_unverified_needs_a_person(tmp_path, fake_triage):
    fake_triage["result"] = tri.TriageResult(verdict=tri.UNVERIFIED, reason="ollama down")
    gate, run = _Gate({"origin": "intake"}), _dispatch_run(tmp_path)
    assert await gate._triage_gate(run) is True
    assert run.result.metadata["needs_human"] is True
    assert "unverified" in run.result.error
    assert dev_tasks.final_status(run.result) == "failed"


async def test_step_kill_switch_means_unverified(tmp_path, fake_triage, monkeypatch):
    async def paused(tenant_id):
        return True

    monkeypatch.setattr(triage_step, "autonomy_stopped", paused)
    gate, run = _Gate({"origin": "intake"}), _dispatch_run(tmp_path)
    assert await gate._triage_gate(run) is True
    assert "kill switch" in run.result.error
    assert "kwargs" not in fake_triage  # the model was never called


async def test_step_no_worktree_means_unverified(fake_triage):
    gate, run = _Gate({"origin": "intake"}), _dispatch_run(None)
    assert await gate._triage_gate(run) is True
    assert run.result.metadata["needs_human"] is True


async def test_step_unreadable_row_fails_closed(tmp_path, fake_triage):
    gate, run = _Gate({"origin": "unknown", "_unreadable": True}), _dispatch_run(tmp_path)
    assert await gate._triage_gate(run) is True
    assert "could not be read" in run.result.error


async def test_step_skips_owner_started_and_non_dev_tasks(tmp_path, fake_triage):
    for props in ({"origin": "intake", "requested_by": "owner"}, None):
        gate, run = _Gate(props), _dispatch_run(tmp_path)
        assert await gate._triage_gate(run) is False
        assert run.triage is None
    assert "kwargs" not in fake_triage


async def test_step_owner_answer_waives_triage(tmp_path, fake_triage):
    props = {
        "origin": "intake",
        "triage": {"verdict": tri.UNCLEAR},
        "question": {"text": "Which page?", "asked_by": "triage", "answer": "The settings page"},
    }
    gate, run = _Gate(props), _dispatch_run(tmp_path)
    assert await gate._triage_gate(run) is False
    assert run.triage["verdict"] == tri.WAIVED
    assert "A: The settings page" in run.packet.instruction
    assert "kwargs" not in fake_triage


async def test_step_rerun_reseeds_the_reproduction(tmp_path, fake_triage):
    repro = {"path": "tests/test_r.py", "nodes": ["tests/test_r.py::test_x"], "content": "y = 1\n"}
    gate = _Gate({"origin": "intake", "triage": {"verdict": tri.REPRODUCED, "repro": repro}})
    run = _dispatch_run(tmp_path)
    assert await gate._triage_gate(run) is False
    assert (tmp_path / "tests/test_r.py").read_text() == "y = 1\n"
    assert run.acceptance_tests == ["tests/test_r.py::test_x"]
    assert "kwargs" not in fake_triage


def test_outcome_log_record_is_compact():
    record = tri.TriageResult(
        verdict=tri.REPRODUCED, model=MODEL, repro={"path": "t.py", "content": "secret source"}
    ).as_dict()
    logged = log_record(record)
    assert logged["verdict"] == tri.REPRODUCED and logged["repro_path"] == "t.py"
    assert "secret source" not in json.dumps(logged)


# ── Parking: only the owner releases it ───────────────────


def _parked(props: dict) -> SimpleNamespace:
    return SimpleNamespace(properties=props, status="parked", status_history=[])


def test_a_triage_park_is_never_due():
    now = datetime.now(UTC)
    task = _parked({"park": {"reason": "triage", "awaits_answer": True, "resume_at": None}})
    assert dev_tasks._park_due(task, now) is False
    assert dev_tasks._park_due(_parked({"park": {"resume_at": None}}), now) is True


def test_owner_resume_marks_triage_waived():
    task = _parked(
        {
            "park": {"reason": "triage", "awaits_answer": True},
            "triage": {"verdict": "unclear"},
            "question": {"text": "Which?", "asked_by": "triage"},
        }
    )
    dev_tasks._unpark(task, "resumed by the owner", now=datetime.now(UTC), start_now=True)
    assert task.status == "queued"
    assert task.properties["triage"]["resumed_by_owner"]
    assert task.properties["question"]["resolved_by"] == "owner"


# ── What the owner sees ──────────────────────────────────


def test_the_morning_report_lists_the_question_as_a_tappable_task():
    tasks = {
        "a1": {
            "id": "a1",
            "status": "parked",
            "title": "Fix the login redirect",
            "question": {"text": "Which login page?", "asked_at": "2026-11-30T01:00:00+00:00"},
        },
        "b2": {"id": "b2", "status": "parked", "title": "Rate limit park", "question": None},
    }
    questions = collect.question_facts(tasks)
    assert [q["id"] for q in questions] == ["a1"]
    needs: list[dict] = []
    compose._questions(questions, needs)
    assert needs == [
        {"kind": "task", "label": "Fix the login redirect asks you: Which login page?", "id": "a1"}
    ]


def test_kill_switch_module_is_the_one_patched():
    # The step reads the kill switch through its own module name (patched above).
    assert triage_step.autonomy_stopped is kill_switch.autonomy_stopped
