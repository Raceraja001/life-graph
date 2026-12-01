"""No local coding (owner decision 2026-12-01, "option 2").

The shared resident model (qwen2.5-coder:14b) cannot make reliable tool calls,
so with ``driver_local_coding_enabled`` off every code task runs on a coding
CLI (claude_code): selection, the last-resort fallback, a persona pin and a
ladder rung all skip the local driver for code. Non-coding local uses stay on
the resident: PR-Agent's second opinion reaches it through its OpenAI
provider, and a persona run over the VRAM budget uses the resident when it
needs no tools, or is refused ("model over GPU budget").
"""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

import life_graph.drivers.dispatcher as disp_mod
import life_graph.drivers.ladder_steps as ls_mod
from life_graph.config import settings
from life_graph.drivers import escalation
from life_graph.drivers.base import ContextPacket, DriverResult
from life_graph.drivers.dispatcher import TaskDispatcher, _DispatchRun
from life_graph.services.dev.pr_agent_review import _model_target
from life_graph.services.llm import vram_budget as vb

REAL_VRAM_BUDGET = True

RESIDENT = "resident/qwen2.5-coder:14b"
Q14 = "ollama_chat/qwen3:14b"


class _D:
    def __init__(self, name, billing, caps=("code", "code_change")):
        self.name, self.billing, self.pin_required = name, billing, False
        self._caps = list(caps)

    async def available(self):
        return True

    def cost_per_task(self):
        return 0.0 if self.billing == "local" else 0.1

    def capabilities(self):
        return self._caps


class _Registry:
    def __init__(self, *drivers):
        self._d = {d.name: d for d in drivers}

    def get(self, name):
        return self._d.get(name)

    def available_for_task(self, task_type):
        return [d for d in self._d.values() if task_type in d.capabilities()]


@pytest.fixture
def resident(monkeypatch):
    monkeypatch.setattr(settings, "local_resident_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "local_resident_model", "qwen2.5-coder:14b")
    monkeypatch.setattr(settings, "local_vram_budget_gb", 10.0)


@pytest.fixture
def option2(monkeypatch, resident):
    """Prod after the decision: one-rung ladder, no tests rung, local coding off."""
    reg = _Registry(
        _D("local", "local", ("code", "code_change", "research", "general")),
        _D("claude_code", "subscription", ("code", "code_change", "test", "refactor")),
    )
    monkeypatch.setattr(disp_mod, "driver_registry", reg)
    monkeypatch.setattr(ls_mod, "driver_registry", reg)
    monkeypatch.setattr(settings, "driver_local_coding_enabled", False)
    monkeypatch.setattr(settings, "driver_escalation_ladder", "claude_code")
    monkeypatch.setattr(settings, "driver_tests_start_rung", "")
    monkeypatch.setattr(settings, "driver_accounts_enabled", False)
    d = TaskDispatcher(session_factory=lambda: None, reviewer=object())

    async def _trusted(*_a, **_k):
        return {"success_rate": 1.0}

    async def _zero(_run):
        return (0, 0)

    async def _no(_run):
        return False

    monkeypatch.setattr(d, "_get_driver_stats", _trusted)
    monkeypatch.setattr(d, "_top_usage", _zero)
    monkeypatch.setattr(d, "_recent_failure", _no)
    return d, reg


# ── The rule ─────────────────────────────────────────────────


def test_only_code_on_the_local_driver_is_refused(monkeypatch):
    monkeypatch.setattr(settings, "driver_local_coding_enabled", False)
    for task_type in ("code", "code_change", "bugfix", "refactor", "feature", "test", "plan"):
        assert escalation.local_coding_refused("local", task_type), task_type
    assert not escalation.local_coding_refused("local", "research")
    assert not escalation.local_coding_refused("local", "general")
    assert not escalation.local_coding_refused("claude_code", "code")
    monkeypatch.setattr(settings, "driver_local_coding_enabled", True)
    assert not escalation.local_coding_refused("local", "code")


# ── Selection ────────────────────────────────────────────────


async def test_selection_skips_local_for_code(option2):
    d, reg = option2
    assert await d._select_driver("code_change", None, "t1", object()) is reg.get("claude_code")
    # Not code: the local driver is still the cheapest choice.
    assert await d._select_driver("research", None, "t1", object()) is reg.get("local")


async def test_a_local_persona_pin_falls_through_for_code(option2):
    d, reg = option2
    persona = SimpleNamespace(driver="local", properties={})
    chosen = await d._select_driver(
        "code_change", "code-fixer-local", "t1", object(), persona=persona
    )
    assert chosen is reg.get("claude_code")


async def test_the_fallback_uses_the_ladder_not_local(option2):
    """A plan task: no driver lists "plan", so the last resort decides."""
    d, reg = option2
    assert await d._select_driver("plan", None, "t1", object()) is reg.get("claude_code")


async def test_local_coding_on_is_unchanged(option2, monkeypatch):
    d, reg = option2
    monkeypatch.setattr(settings, "driver_local_coding_enabled", True)
    assert await d._select_driver("code_change", None, "t1", object()) is reg.get("local")
    persona = SimpleNamespace(driver="local", properties={})
    assert await d._select_driver("code", "p", "t1", object(), persona=persona) is reg.get("local")


# ── The ladder ───────────────────────────────────────────────


def _run(driver, model, task_type="code"):
    task_id = str(uuid.uuid4())
    run = _DispatchRun(
        tenant_id="t1", task_id=task_id, instruction="fix the bug in app/x.py",
        task_type=task_type, persona_name=None, session=object(), cost_cap_usd=2.0,
        interactive=False, spec_first=False, acceptance_tests=None,
    )  # fmt: skip
    run.packet = ContextPacket(
        task_id=uuid.UUID(task_id), tenant_id="t1", task_type=task_type,
        instruction="fix the bug in app/x.py", persona_model=model,
    )  # fmt: skip
    run.driver = driver
    run.persona_model = model
    run.result = DriverResult(success=True, output="", cost_usd=0.0)
    return run


async def test_a_local_rung_is_refused_for_code(option2):
    d, reg = option2
    run = _run(reg.get("claude_code"), None)
    driver, why = await d._rung_blocker(run, escalation.Rung("local", RESIDENT), is_top=False)
    assert driver is None and "local coding is off" in why


async def test_a_one_rung_ladder_starts_and_stays_on_claude(option2):
    d, reg = option2
    ladder = d._ladder()
    assert [r.label for r in ladder] == ["claude_code"]
    assert escalation.tier_of(0, len(ladder)) == escalation.TIER_BEST
    run = _run(reg.get("claude_code"), Q14)
    await d._apply_start_floor(run)
    assert (run.start_driver, run.start_model) == ("claude_code", None)
    assert d._position(run, ladder) == 0


# ── PR-Agent's second opinion on the resident ────────────────


def test_pr_agent_reaches_the_resident_through_openai(resident):
    args, env = _model_target(RESIDENT)
    assert "--config.model=openai/qwen2.5-coder:14b" in args
    assert any(a.startswith("--config.custom_model_max_tokens=") for a in args)
    assert env == {"OPENAI__API_BASE": "http://127.0.0.1:11435/v1", "OPENAI__KEY": vb._NO_KEY}


def test_pr_agent_other_models_pass_through():
    assert _model_target("ollama_chat/qwen3:14b") == (["--config.model=ollama_chat/qwen3:14b"], {})


# ── Persona runs under the VRAM budget ───────────────────────


def test_a_persona_model_that_fits_is_kept(resident):
    assert vb.persona_run_model("p", "claude-cli", None) == "claude-cli"
    assert vb.persona_run_model("p", RESIDENT, None) == RESIDENT


def test_a_toolless_persona_over_budget_runs_on_the_resident(resident):
    assert vb.persona_run_model("writer", Q14, []) == RESIDENT


@pytest.mark.parametrize("tools", [None, ["recall"]])
def test_a_persona_with_tools_over_budget_is_refused(resident, tools):
    with pytest.raises(vb.OverGpuBudgetError, match="model over GPU budget: helper runs on"):
        vb.persona_run_model("helper", Q14, tools)


def test_no_resident_means_refused(monkeypatch):
    monkeypatch.setattr(settings, "local_resident_api_base", "")
    monkeypatch.setattr(settings, "local_vram_budget_gb", 5.0)
    with pytest.raises(vb.OverGpuBudgetError, match="no resident model"):
        vb.persona_run_model("writer", Q14, [])


async def _kernel_run(model: str, tools: list[str] | None) -> str:
    """One ProcessManager._run_agent with the model call faked; returns the model used."""
    from unittest.mock import patch

    from life_graph.core.task_context import set_task_context
    from life_graph.kernel.process_manager import ProcessManager

    seen: dict = {}

    class _NoTools:
        tool_names: list[str] = []

        def get_tools(self):
            return []

    async def fake_run(self, messages, system_prompt=None, tools=None, **_kw):
        seen["model"] = self.model
        yield 'data: {"type": "token", "content": "ok"}\n\n'
        yield 'data: {"type": "done", "model": "m"}\n\n'

    async def no_memories(*_a, **_k):
        return ""

    root = uuid.uuid4()
    mgr = ProcessManager.__new__(ProcessManager)
    set_task_context(task_id=root, tenant_id="t1", root_task_id=root, depth=0)
    persona = {"allowed_tools": tools, "model": model, "system_prompt": "x"}
    with (
        patch("life_graph.tools.registry.registry", _NoTools()),
        patch("life_graph.agents.orchestrator.AgentOrchestrator.run", fake_run),
        patch("life_graph.services.memory.context.memory_block", no_memories),
    ):
        await mgr._run_agent("t1", "writer", {"message": "hi"}, persona)
    return seen["model"]


async def test_kernel_run_moves_a_toolless_persona_to_the_resident(resident):
    assert await _kernel_run(Q14, []) == RESIDENT


async def test_kernel_run_refuses_a_persona_with_tools_over_budget(resident):
    with pytest.raises(vb.OverGpuBudgetError, match="model over GPU budget"):
        await _kernel_run(Q14, ["recall"])
