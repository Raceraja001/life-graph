"""The shared resident model and the local VRAM budget (GPU plan, 2026-12-01).

services/llm/vram_budget.py. One 14B coder stays loaded on a shared llama-server
(``resident/<name>``). Every other local pick must fit ``local_vram_budget_gb``
beside it. An unknown model counts as over budget. The gate holds wherever a
model is picked: the ladder, the tests start rung, the dispatch start (persona
model), the local driver, triage, the review panel and the compute router.
"""

from __future__ import annotations

import logging
import uuid
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock

import pytest

import life_graph.drivers.ladder_steps as ls_mod
from life_graph.config import settings
from life_graph.connectors.locality import model_is_local
from life_graph.drivers.base import ContextPacket, DriverResult
from life_graph.drivers.dispatcher import TaskDispatcher, _DispatchRun
from life_graph.drivers.local import LocalDriver
from life_graph.services.dev import review_panel as rp
from life_graph.services.dev import triage as tri
from life_graph.services.llm import resilient as rl
from life_graph.services.llm import vram_budget as vb
from life_graph.services.llm.local_model_registry import select_backend_for_task

# Off the unit-test default (tests/unit/conftest.py opens the budget for older tests).
REAL_VRAM_BUDGET = True

RESIDENT = "resident/qwen2.5-coder:14b"
Q14 = "ollama_chat/qwen3:14b"
OSS = "ollama_chat/gpt-oss:20b"


@pytest.fixture
def resident(monkeypatch):
    """The production shape: qwen2.5-coder:14b resident on :11435, a 10 GB budget."""
    monkeypatch.setattr(settings, "local_resident_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "local_resident_model", "qwen2.5-coder:14b")
    monkeypatch.setattr(settings, "local_vram_budget_gb", 10.0)


@pytest.fixture
def no_resident(monkeypatch):
    monkeypatch.setattr(settings, "local_resident_api_base", "")
    monkeypatch.setattr(settings, "local_vram_budget_gb", 10.0)


# ── The gate ─────────────────────────────────────────────────


def test_hosted_models_are_not_the_budgets_business(resident):
    for model in ("claude-cli", "gemini/gemini-3.6-flash", "openrouter/openai/gpt-oss-20b:free"):
        assert vb.check(model).allowed, model
    assert vb.check(None).allowed


def test_the_resident_fits_and_nothing_else_14b_does(resident):
    ok = vb.check(RESIDENT)
    assert ok.allowed and ok.need_gb == 0.0
    # A second 14B, 20B or 30B in Ollama next to the resident one: refused.
    for model in (Q14, "ollama_chat/qwen2.5-coder:14b", "ollama_chat/qwen2.5-coder-tools:14b", OSS,
                  "ollama_chat/qwen3-coder:30b"):  # fmt: skip
        verdict = vb.check(model)
        assert not verdict.allowed, model
        assert "beside the resident qwen2.5-coder:14b" in verdict.reason


def test_an_unknown_model_is_over_budget(resident, caplog):
    with caplog.at_level(logging.WARNING, logger=vb.__name__):
        verdict = vb.check("ollama_chat/qwen3:8b", where="ladder rung x")
    assert not verdict.allowed
    assert "not in the local model registry" in verdict.reason
    # Every refusal is logged, with the place that asked.
    assert "VRAM budget refused ollama_chat/qwen3:8b for ladder rung x" in caplog.text


def test_without_a_resident_the_budget_is_per_model(no_resident, monkeypatch):
    assert vb.check(Q14).allowed  # 9.8 GB <= 10
    assert not vb.check(OSS).allowed  # 13.5 GB
    assert not vb.check("ollama_chat/qwen3-coder:30b").allowed
    monkeypatch.setattr(settings, "local_vram_budget_gb", 5.0)
    assert not vb.check(Q14).allowed
    assert vb.check("ollama_chat/qwen3:4b").allowed


def test_a_resident_id_must_name_the_resident_model_on_a_configured_server(resident, monkeypatch):
    assert not vb.check("resident/qwen3:14b").allowed
    monkeypatch.setattr(settings, "local_vram_budget_gb", 9.0)
    assert not vb.check(RESIDENT).allowed  # the resident itself is over the budget
    monkeypatch.setattr(settings, "local_vram_budget_gb", 10.0)
    monkeypatch.setattr(settings, "local_resident_api_base", "")
    verdict = vb.check(RESIDENT)
    assert not verdict.allowed and "local_resident_api_base" in verdict.reason


def test_the_think_alias_of_the_resident_is_the_same_loaded_model(resident, monkeypatch):
    """llama-swap serves ``<resident>-think`` from the same weights (thinking mode)."""
    monkeypatch.setattr(settings, "local_resident_model", "reap48")
    monkeypatch.setattr(settings, "local_vram_budget_gb", 14.0)
    assert vb.check("resident/reap48").allowed
    assert vb.check("resident/reap48-think").allowed
    assert not vb.check("resident/reap48-fast").allowed
    assert not vb.check("resident/qwen35-256k").allowed


def test_panel_room_leaves_space_for_the_embedder(resident, monkeypatch):
    assert vb.room_gb() == pytest.approx(0.5)  # 10 - 9.5
    assert vb.panel_room_gb() == pytest.approx(-0.9)  # minus bge-m3 1.4
    monkeypatch.setattr(settings, "local_vram_budget_gb", 15.0)
    assert vb.panel_room_gb() == pytest.approx(4.1)


# ── The shared endpoint ──────────────────────────────────────


def test_a_resident_id_calls_litellms_openai_provider_on_the_shared_server(resident):
    model, extra = vb.litellm_target(RESIDENT)
    assert model == "openai/qwen2.5-coder:14b"
    assert extra["api_base"] == "http://127.0.0.1:11435/v1"
    assert extra["api_key"]
    assert vb.litellm_target(Q14) == (Q14, {})


def test_a_resident_id_is_local_everywhere_locality_is_asked(resident):
    assert model_is_local(RESIDENT)
    assert rp.is_local_model(RESIDENT)
    with rl.local_only(RESIDENT) as model:
        assert model == RESIDENT


class _Health:
    async def in_cooldown(self, model):
        return False

    async def record_success(self, model, latency_ms):
        return None

    async def record_failure(self, *a, **k):
        return None

    async def set_cooldown(self, *a, **k):
        return None

    async def get(self, model):
        return {}


async def test_resilient_llm_sends_a_resident_call_to_the_shared_server(resident, monkeypatch):
    msg = SimpleNamespace(content="ok", tool_calls=None)
    call = AsyncMock(return_value=SimpleNamespace(choices=[SimpleNamespace(message=msg)]))
    monkeypatch.setattr(rl.litellm, "acompletion", call)
    with rl.only_models([RESIDENT]):
        await rl.ResilientLLM(health=_Health()).acompletion(
            messages=[{"role": "user", "content": "q"}], model=RESIDENT, tools=[{"x": 1}]
        )
    kwargs = call.call_args.kwargs
    assert kwargs["model"] == "openai/qwen2.5-coder:14b"
    assert kwargs["api_base"] == "http://127.0.0.1:11435/v1"
    assert kwargs["tools"] == [{"x": 1}]
    # Ollama-only options mean nothing to llama-server.
    assert "keep_alive" not in kwargs and "num_ctx" not in kwargs


# ── The ladder, the tests rung and the dispatch start ────────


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


def _run(driver, model, *, instruction="fix the bug in app/x.py", **kw):
    task_id = str(uuid.uuid4())
    run = _DispatchRun(
        tenant_id="t1", task_id=task_id, instruction=instruction, task_type="code",
        persona_name=None, session=object(), cost_cap_usd=2.0, interactive=False,
        spec_first=False, acceptance_tests=None, **kw,
    )  # fmt: skip
    run.packet = ContextPacket(
        task_id=uuid.UUID(task_id), tenant_id="t1", task_type="code",
        instruction=instruction, persona_model=model,
    )  # fmt: skip
    run.driver = driver
    run.persona_model = model
    run.result = DriverResult(success=True, output="", cost_usd=0.0)
    return run


@pytest.fixture
def disp(monkeypatch, resident):
    reg = _Registry(_D("local", "local"), _D("claude_code", "subscription"))
    d = TaskDispatcher(session_factory=lambda: None, reviewer=object())

    async def _zero(_run):
        return (0, 0)

    async def _no(_run):
        return False

    monkeypatch.setattr(ls_mod, "driver_registry", reg)
    monkeypatch.setattr(d, "_top_usage", _zero)
    monkeypatch.setattr(d, "_recent_failure", _no)
    monkeypatch.setattr(settings, "driver_accounts_enabled", False)
    monkeypatch.setattr(settings, "driver_start_floor_enabled", True)
    monkeypatch.setattr(settings, "driver_tests_start_rung", f"local:{RESIDENT}")
    monkeypatch.setattr(settings, "driver_escalation_ladder", f"local:{RESIDENT},claude_code")
    return d, reg


async def test_a_rung_over_budget_is_blocked(disp, monkeypatch):
    d, reg = disp
    run = _run(reg.get("local"), RESIDENT)
    driver, why = await d._rung_blocker(run, ls_mod.escalation.Rung("local", OSS), is_top=False)
    assert driver is None and why.startswith("vram: ")
    driver, why = await d._rung_blocker(
        run, ls_mod.escalation.Rung("local", RESIDENT), is_top=False
    )
    assert driver is reg.get("local") and why is None


async def test_a_persona_model_over_budget_starts_on_the_resident(disp):
    d, reg = disp
    run = _run(reg.get("local"), Q14)  # e.g. a persona seeded on qwen3:14b
    await d._apply_start_floor(run)
    assert run.driver.name == "local" and run.packet.persona_model == RESIDENT
    assert "refused (vram:" in run.start_reason
    assert (run.start_driver, run.start_model) == ("local", RESIDENT)


async def test_nothing_local_fits_so_the_run_goes_up_to_claude(disp, monkeypatch):
    d, reg = disp
    monkeypatch.setattr(settings, "driver_escalation_ladder", f"local:{OSS},claude_code")
    run = _run(reg.get("local"), OSS)
    await d._apply_start_floor(run)
    assert run.driver.name == "claude_code" and run.reached_top


async def test_a_pinned_local_persona_never_leaves_the_driver(disp, monkeypatch):
    d, reg = disp
    monkeypatch.setattr(settings, "driver_escalation_ladder", f"local:{OSS},claude_code")
    run = _run(reg.get("local"), OSS)
    run.persona = SimpleNamespace(driver="local", properties={})
    await d._apply_start_floor(run)
    assert run.driver.name == "local" and run.packet.persona_model == OSS
    assert "no rung fits" in run.start_reason


async def test_the_tests_rung_is_refused_when_over_budget(disp, monkeypatch):
    d, reg = disp
    monkeypatch.setattr(settings, "driver_tests_start_rung", f"local:{OSS}")
    monkeypatch.setattr(
        settings, "driver_escalation_ladder", f"local:{RESIDENT},local:{OSS},claude_code"
    )
    run = _run(reg.get("local"), RESIDENT, instruction="Add unit tests for app/x.py")
    await d._apply_start_floor(run)
    assert run.packet.persona_model == RESIDENT
    assert "tests start rung not applied" in run.start_reason and "vram" in run.start_reason


async def test_the_local_driver_refuses_an_over_budget_model(resident, tmp_path):
    packet = ContextPacket(
        task_id=uuid.uuid4(), tenant_id="t1", task_type="code", instruction="x",
        persona_model="ollama_chat/qwen3-coder:30b",
    )  # fmt: skip
    result = await LocalDriver().dispatch(packet, tmp_path)
    assert not result.success
    assert result.metadata["stop_reason"] == "vram_budget"
    assert "refused by the local VRAM budget" in (result.error or "")


# ── Triage ───────────────────────────────────────────────────


async def test_triage_refuses_an_over_budget_model_without_loading_it(resident, tmp_path):
    calls: list[str] = []

    async def chat(model, prompt):
        calls.append(model)
        return "{}"

    result = await tri.triage(
        instruction="fix it", workdir=tmp_path, bug=False, test_ctx={}, model=Q14,
        timeout=5, chat=chat,
    )  # fmt: skip
    assert result.verdict == tri.UNVERIFIED and "VRAM budget" in result.reason
    assert calls == []


# ── The review panel ─────────────────────────────────────────


async def test_the_second_panel_member_is_skipped_for_vram(resident):
    seen: list[str] = []

    async def chat(model, prompt):
        seen.append(model)
        return '{"verdict": "approve", "reason": "fine", "score": 8}'

    verdict = await rp.run_panel(
        "do x", "--- a/app/x.py\n+++ b/app/x.py\n@@ -1 +1 @@\n-a\n+b\n",
        models=[RESIDENT, OSS], timeout=5, chat=chat,
    )  # fmt: skip
    assert seen == [RESIDENT]
    assert verdict.verdict == rp.APPROVE and [m.model for m in verdict.members] == [RESIDENT]
    rec = rp.record("shadow", verdict)
    assert rec["second_member_skipped"] == "vram"
    assert rec["skipped_members"][0]["model"] == OSS


async def test_a_small_second_member_runs_when_it_fits(resident, monkeypatch):
    monkeypatch.setattr(settings, "local_vram_budget_gb", 15.0)  # room 4.1 GB
    seen: list[str] = []

    async def chat(model, prompt):
        seen.append(model)
        return '{"verdict": "approve", "reason": "fine", "score": 8}'

    verdict = await rp.run_panel(
        "do x", "--- a/app/x.py\n+++ b/app/x.py\n@@ -1 +1 @@\n-a\n+b\n",
        models=[RESIDENT, "ollama_chat/qwen3:4b"], timeout=5, chat=chat,
    )  # fmt: skip
    assert sorted(seen) == sorted([RESIDENT, "ollama_chat/qwen3:4b"])
    assert "second_member_skipped" not in rp.record("shadow", verdict)


async def test_an_over_budget_first_member_is_refused_not_skipped(resident):
    async def chat(model, prompt):  # pragma: no cover - must not be called
        raise AssertionError(model)

    verdict = await rp.run_panel("do x", "diff", models=[OSS], timeout=5, chat=chat)
    assert verdict.verdict == rp.NOT_REVIEWED
    assert verdict.members[0].reason.startswith("refused: vram")


# ── The compute router ───────────────────────────────────────


def test_the_router_picks_the_resident_for_coding(resident):
    pick = select_backend_for_task(task_kind="code_change", capability="coding")
    assert pick.action == "run_local" and pick.model_id == RESIDENT and pick.backend == "resident"


def test_the_router_refuses_a_second_large_model(resident):
    pick: Any = select_backend_for_task(
        task_kind="personal_memory_extraction", capability="extraction", personal_data=True
    )
    # qwen3:14b / gemma3:12b do not fit beside the resident; qwen3:4b does not either.
    assert pick.action == "reject" and "VRAM budget" in pick.explanation
