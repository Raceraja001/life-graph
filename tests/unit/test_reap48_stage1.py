"""reap48 as the resident and stage 1 of local coding (owner, 2026-12-04).

race-app docs/research/2026-12-04-reap48-local-model-test.md. reap48 is in the
registry (13.5 GB, coding + tools) and fits a 14 GB budget alone; stage 1 lets
only test-writing tasks and small changes start on the local driver; a local
run that fails climbs to Claude; resident calls ride out one llama-swap swap;
the outcome log, the routing card and the morning report count local work.
"""

from __future__ import annotations

import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

import life_graph.drivers.ladder_steps as ls_mod
from life_graph.config import settings
from life_graph.drivers import escalation
from life_graph.drivers.base import ContextPacket, DriverResult
from life_graph.drivers.dispatcher import TaskDispatcher, _DispatchRun
from life_graph.services.dev import routing_stats
from life_graph.services.llm import resident_swap
from life_graph.services.llm import resilient as rl
from life_graph.services.llm import vram_budget as vb
from life_graph.services.morning_report import collect
from life_graph.services.morning_report.compose import _local_coding

REAL_VRAM_BUDGET = True

REAP = "resident/reap48"
OSS = "ollama_chat/gpt-oss:20b"


@pytest.fixture
def reap(monkeypatch):
    """The production shape after 2026-12-04: reap48 resident, a 14 GB budget, stage 1."""
    monkeypatch.setattr(settings, "local_resident_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "local_resident_model", "reap48")
    monkeypatch.setattr(settings, "local_vram_budget_gb", 14.0)
    monkeypatch.setattr(settings, "driver_local_coding_enabled", True)
    monkeypatch.setattr(settings, "driver_local_coding_scope", "stage1")
    monkeypatch.setattr(settings, "driver_local_stage1_max_files", 2)
    monkeypatch.setattr(settings, "driver_local_stage1_max_chars", 600)


# ── Registry and budget ──────────────────────────────────────


def test_reap48_is_known_and_fits_the_14_gb_budget_alone(reap):
    spec = vb.spec_for(REAP)
    assert spec is not None and spec.vram_gb == 13.5
    assert {"coding", "tools"} <= spec.capabilities
    assert vb.check(REAP, where="test").allowed
    # Nothing else local fits beside it: 0.5 GB of room.
    assert not vb.check(OSS, where="test").allowed
    assert not vb.check("ollama_chat/qwen3:14b", where="test").allowed


def test_the_resident_id_uses_the_servers_alias_not_latest(reap):
    assert vb.resident_model_id() == REAP
    model, extra = vb.litellm_target(REAP)
    assert model == "openai/reap48" and extra["api_base"] == "http://127.0.0.1:11435/v1"


def test_reap48_over_a_smaller_budget_is_refused(reap, monkeypatch):
    monkeypatch.setattr(settings, "local_vram_budget_gb", 10.0)
    assert not vb.check(REAP, where="test").allowed


# ── The stage-1 scope (pure) ─────────────────────────────────


def _scope(text, task_type="code", **kw):
    return escalation.stage1_scope(text, task_type, is_test=kw.pop("is_test", False), **kw)


def test_stage1_scope_rules(reap):
    assert _scope("Write tests for app/x.py", is_test=True) == (True, "test-writing task")
    ok, why = _scope("Fix the off-by-one in app/pager.py")
    assert ok and why == "small change (1 file)"
    ok, why = _scope("Rename foo in app/a.py and app/b.py and app/c.py")
    assert not ok and why.startswith("3 files")
    ok, why = _scope("Make the dashboard faster")
    assert not ok and why == "names no file"
    ok, why = _scope("Fix app/x.py " + "because " * 100)
    assert not ok and "chars" in why
    assert _scope("Plan app/x.py", task_type="plan")[0] is False
    ok, why = _scope("Write tests for app/x.py", is_test=True, floor_trigger="protected path: .env")
    assert not ok and why.startswith("protected")


def test_stage1_is_off_unless_local_coding_is_on(reap, monkeypatch):
    assert escalation.stage1_active()
    monkeypatch.setattr(settings, "driver_local_coding_scope", "all")
    assert not escalation.stage1_active()
    monkeypatch.setattr(settings, "driver_local_coding_scope", "stage1")
    monkeypatch.setattr(settings, "driver_local_coding_enabled", False)
    assert not escalation.stage1_active()


# ── The dispatch start and the climb ─────────────────────────


class _D:
    def __init__(self, name, billing):
        self.name, self.billing, self.pin_required = name, billing, False

    async def available(self):
        return True

    def cost_per_task(self):
        return 0.0


class _Registry:
    def __init__(self, *drivers):
        self._d = {d.name: d for d in drivers}

    def get(self, name):
        return self._d.get(name)


def _run(driver, model, *, instruction, task_type="code"):
    task_id = str(uuid.uuid4())
    run = _DispatchRun(
        tenant_id="t1", task_id=task_id, instruction=instruction, task_type=task_type,
        persona_name=None, session=object(), cost_cap_usd=2.0, interactive=False,
        spec_first=False, acceptance_tests=None,
    )  # fmt: skip
    run.packet = ContextPacket(
        task_id=uuid.UUID(task_id), tenant_id="t1", task_type=task_type,
        instruction=instruction, persona_model=model,
    )  # fmt: skip
    run.driver = driver
    run.persona_model = model
    run.result = DriverResult(success=True, output="", cost_usd=0.0)
    return run


@pytest.fixture
def disp(monkeypatch, reap):
    reg = _Registry(_D("local", "local"), _D("claude_code", "subscription"))
    d = TaskDispatcher(session_factory=lambda: None, reviewer=object())
    usage = {"top": (0, 0)}

    async def _usage(_run):
        return usage["top"]

    async def _no(_run):
        return False

    monkeypatch.setattr(ls_mod, "driver_registry", reg)
    monkeypatch.setattr(d, "_top_usage", _usage)
    monkeypatch.setattr(d, "_recent_failure", _no)
    monkeypatch.setattr(settings, "driver_accounts_enabled", False)
    monkeypatch.setattr(settings, "driver_escalation_enabled", True)
    monkeypatch.setattr(settings, "driver_start_floor_enabled", True)
    monkeypatch.setattr(settings, "driver_tests_start_rung", f"local:{REAP}")
    monkeypatch.setattr(settings, "driver_escalation_ladder", f"local:{REAP},claude_code")
    return d, reg, usage


async def test_a_test_task_starts_on_reap48(disp):
    d, reg, _ = disp
    run = _run(reg.get("local"), REAP, instruction="Write unit tests for app/x.py")
    await d._apply_start_floor(run)
    assert (run.start_driver, run.start_model) == ("local", REAP)
    assert run.local_scope == {"stage": "stage1", "local": True, "why": "test-writing task"}
    assert "stage 1: test-writing task" in run.start_reason


async def test_a_big_change_starts_on_claude_even_when_the_cap_is_spent(disp):
    d, reg, usage = disp
    usage["top"] = (9, 10)  # the top-rung cap is used up today
    run = _run(reg.get("local"), REAP, instruction="Refactor app/a.py, app/b.py and app/c.py")
    await d._apply_start_floor(run)
    assert run.start_driver == "claude_code"
    assert run.local_scope["local"] is False
    assert run.start_reason.startswith("stage 1: out of local scope")
    assert not run.reached_top  # a start, not a ladder send: not counted against the cap


async def test_a_local_pin_moves_out_of_scope_work_and_may_climb(disp):
    d, reg, _ = disp
    run = _run(reg.get("local"), REAP, instruction="Fix the bug in app/x.py")
    run.persona = SimpleNamespace(driver="local", properties={})
    await d._apply_start_floor(run)
    assert run.driver.name == "local" and run.pinned and run.pin_allows_escalation
    big = _run(reg.get("local"), REAP, instruction="Make the whole app faster")
    big.persona = SimpleNamespace(driver="local", properties={})
    await d._apply_start_floor(big)
    assert big.driver.name == "claude_code"


async def test_scope_all_keeps_todays_selection(disp, monkeypatch):
    d, reg, _ = disp
    monkeypatch.setattr(settings, "driver_local_coding_scope", "all")
    run = _run(reg.get("local"), REAP, instruction="Make the whole app faster")
    await d._apply_start_floor(run)
    assert run.driver.name == "local" and run.local_scope is None


async def test_a_failed_local_run_climbs_to_claude_and_runs_again(disp, monkeypatch):
    d, reg, usage = disp
    usage["top"] = (9, 10)  # the cap does not hold a stage-1 climb off local
    run = _run(reg.get("local"), REAP, instruction="Write unit tests for app/x.py")
    await d._apply_start_floor(run)
    run.result = DriverResult(
        success=False, error="ran out of tool rounds", metadata={"stop_reason": "max_iterations"}
    )
    claude_result = DriverResult(success=True, output="done", cost_usd=0.4)
    drive = AsyncMock(return_value=(claude_result, 2))
    monkeypatch.setattr(d, "_drive", drive)
    monkeypatch.setattr(d, "_emit_steps", AsyncMock())
    monkeypatch.setattr(d, "_book_spend", AsyncMock())
    assert await d._retry_failed_local(run)
    assert run.driver.name == "claude_code" and run.result is claude_result
    assert run.escalations[-1]["to"] == "claude_code"
    assert run.escalations[-1]["reason"].startswith("local run failed (max_iterations)")
    packet = drive.call_args.args[2]
    assert packet.instruction.startswith("A local model tried this task first")
    assert run.next_attempt == 3
    row = d._outcome_row(run, None)
    assert row["start_driver"] == "local" and row["final_driver"] == "claude_code"
    assert row["rounds_used"] == 1
    assert row["properties"]["local_scope"]["local"] is True


async def test_no_changes_or_a_park_never_climbs(disp, monkeypatch):
    d, reg, _ = disp
    monkeypatch.setattr(d, "_drive", AsyncMock())
    for md in ({"outcome": "no_changes"}, {"park": True}, {"needs_human": True}):
        run = _run(reg.get("local"), REAP, instruction="Write unit tests for app/x.py")
        await d._apply_start_floor(run)
        run.result = DriverResult(success=False, error=None, metadata=md)
        assert not await d._retry_failed_local(run)
        assert run.driver.name == "local"


async def test_outside_stage1_a_failed_local_run_is_left_alone(disp, monkeypatch):
    d, reg, _ = disp
    monkeypatch.setattr(settings, "driver_local_coding_scope", "all")
    run = _run(reg.get("local"), REAP, instruction="Write unit tests for app/x.py")
    run.result = DriverResult(success=False, error="boom")
    assert not await d._retry_failed_local(run)


# ── Swap safety ──────────────────────────────────────────────


class _Health:
    def __init__(self):
        self.failures = 0

    async def in_cooldown(self, model):
        return False

    async def record_success(self, model, latency_ms):
        return None

    async def record_failure(self, *a, **k):
        self.failures += 1
        return self.failures

    async def record_request_error(self, *a, **k):
        return None

    async def set_cooldown(self, *a, **k):
        return None

    async def get(self, model):
        return {}


def _reply():
    msg = SimpleNamespace(content="ok", tool_calls=None)
    return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


def test_swap_errors_are_told_apart():
    assert resident_swap.is_swap_error(TimeoutError())
    assert resident_swap.is_swap_error(_http_error(503, "Loading model"))
    assert resident_swap.is_swap_error(RuntimeError("Connection refused"))
    assert not resident_swap.is_swap_error(_http_error(400, "context too long"))
    assert not resident_swap.is_swap_error(ValueError("bad json"))


def _http_error(status, text):
    exc = RuntimeError(text)
    exc.status_code = status  # type: ignore[attr-defined]
    return exc


async def test_a_resident_call_retries_once_through_a_swap(reap, monkeypatch):
    monkeypatch.setattr(settings, "local_resident_swap_wait_seconds", 240.0)
    call = AsyncMock(side_effect=[_http_error(503, "Loading model"), _reply()])
    monkeypatch.setattr(rl.litellm, "acompletion", call)
    waits: list = []
    token = resident_swap.bind(waits)
    try:
        with rl.only_models([REAP]):
            resp = await rl.ResilientLLM(health=_Health()).acompletion(
                messages=[{"role": "user", "content": "q"}], model=REAP
            )
    finally:
        resident_swap.unbind(token)
    assert resp.choices[0].message.content == "ok"
    assert call.await_count == 2
    assert call.call_args.kwargs["timeout"] == 240.0
    assert [w["outcome"] for w in waits] == ["retried_ok"]
    assert waits[0]["model"] == REAP


async def test_a_second_swap_failure_raises_so_the_run_climbs(reap, monkeypatch):
    call = AsyncMock(side_effect=[TimeoutError(), TimeoutError()])
    monkeypatch.setattr(rl.litellm, "acompletion", call)
    waits: list = []
    token = resident_swap.bind(waits)
    try:
        with rl.only_models([REAP]), pytest.raises(rl.ResilientLLMExhaustedError):
            await rl.ResilientLLM(health=_Health()).acompletion(
                messages=[{"role": "user", "content": "q"}], model=REAP
            )
    finally:
        resident_swap.unbind(token)
    assert call.await_count == 2  # one retry, no more
    assert [w["outcome"] for w in waits] == ["failed"]


async def test_a_bad_request_to_the_resident_is_not_retried(reap, monkeypatch):
    call = AsyncMock(side_effect=_http_error(400, "bad request"))
    monkeypatch.setattr(rl.litellm, "acompletion", call)
    with rl.only_models([REAP]), pytest.raises(rl.ResilientLLMExhaustedError):
        await rl.ResilientLLM(health=_Health()).acompletion(
            messages=[{"role": "user", "content": "q"}], model=REAP
        )
    assert call.await_count == 1


async def test_a_hosted_model_is_never_retried_as_a_swap(reap, monkeypatch):
    call = AsyncMock(side_effect=TimeoutError())
    monkeypatch.setattr(rl.litellm, "acompletion", call)
    with rl.only_models(["gemini/x"]), pytest.raises(rl.ResilientLLMExhaustedError):
        await rl.ResilientLLM(health=_Health()).acompletion(
            messages=[{"role": "user", "content": "q"}], model="gemini/x"
        )
    assert call.await_count == 1


# ── Measuring ────────────────────────────────────────────────


def _row(start, final, outcome, rounds=0, cost=0.0, waits=0):
    return {
        "start": {"driver": start},
        "final": {"driver": final},
        "outcome": outcome,
        "rounds_used": rounds,
        "cost_usd": cost,
        "duration_ms": 60000,
        "swap_waits": [{}] * waits,
    }


def test_the_routing_card_splits_local_and_claude_starts():
    rows = [
        _row("local", "local", "landed", waits=1),
        _row("local", "claude_code", "landed", rounds=1, cost=0.5),
        _row("local", "claude_code", "failed", rounds=1, cost=0.3),
        _row("claude_code", "claude_code", "landed", cost=1.0),
    ]
    split = routing_stats.measures(rows)["local_vs_claude"]
    local, claude = split["local"], split["claude"]
    assert local["dispatched"] == 3 and local["success"]["k"] == 2
    assert local["climbed"] == 2 and local["climbed_landed"] == 1
    assert local["landed_locally"] == 1 and local["swap_waits"] == 1
    assert local["avg_rounds"] == 0.67 and local["cost_usd"] == 0.8
    assert claude["dispatched"] == 1 and claude["success"]["rate"] == 1.0
    assert local["success"]["note"] == "too few runs"


def test_the_morning_report_line_counts_local_work():
    facts = collect.local_coding_summary(
        [
            ("local", "landed", None, [{"outcome": "slow"}]),
            ("claude_code", "landed", None, None),
            ("claude_code", "failed", None, None),
            ("local", "needs_human", "merged", None),
        ]
    )
    assert facts == {
        "started": 4,
        "landed": 3,
        "landed_locally": 2,
        "climbed": 2,
        "swap_waits": 1,
    }
    lines: list[str] = []
    _local_coding(facts, lines)
    assert lines == [
        "Local coding: 4 tasks started locally, 3 landed (2 without Claude), "
        "2 climbed to Claude, 1 swap wait."
    ]
    lines = []
    _local_coding({"started": 0}, lines)
    assert lines == ["Local coding: no task started locally."]
    lines = []
    _local_coding(None, lines)
    assert lines == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("name", "replies", "calls", "answer"),
    [
        ("reap48", [("stop", "ok")], [("openai/reap48", 400)], "ok"),
        ("reap48-think", [("stop", "ok")], [("openai/reap48-think", 16784)], "ok"),
        (  # it looped in its thinking: asked once more without
            "reap48-think",
            [("length", ""), ("stop", "plain")],
            [("openai/reap48-think", 16784), ("openai/reap48", 400)],
            "plain",
        ),
    ],
)
async def test_a_short_limit_leaves_room_for_thinking(
    reap, monkeypatch, name, replies, calls, answer
):
    """Reviewers ask for a short answer; thinking used the whole limit and it came back empty."""
    from types import SimpleNamespace as NS

    from life_graph.services.llm.resilient import ResilientLLM

    seen, left = [], list(replies)

    async def once(self, model, call_model, messages, kwargs, t0):
        seen.append((call_model, kwargs["max_tokens"]))
        finish, content = left.pop(0)
        return NS(choices=[NS(finish_reason=finish, message=NS(content=content))])

    monkeypatch.setattr(ResilientLLM, "_call_once", once)
    resp = await ResilientLLM._attempt_resident(
        object.__new__(ResilientLLM), f"resident/{name}", f"openai/{name}", [], {"max_tokens": 400}, 0
    )
    assert seen == calls and resp.choices[0].message.content == answer
