"""Company work stays on local models (owner 2026-12-27).

Jarvis's router treats a company prompt like a personal one (local model,
pinned), the chief router classifies it as "company", and erp-pm, a
LOCAL_ONLY_PERSONAS member, is moved off any cloud model.
"""

from __future__ import annotations

import pytest

from life_graph.config import settings
from life_graph.kernel.chief_router import DEFAULT_ROUTING, ChiefRouter
from life_graph.services import lead


@pytest.mark.parametrize(
    "text",
    [
        "what is left in this sprint?",
        "summarise the ERP purchase orders pending approval",
        "how is the client project going",
        "draft the payroll checklist for the office",
        "which employees are on leave next week",
    ],
)
def test_company_prompts_are_local(text: str) -> None:
    assert lead.is_company(text)
    reason = lead.is_personal(text)
    assert reason and "company" in reason


def test_general_prompts_stay_general() -> None:
    assert lead.is_personal("what is the capital of France") is None
    assert not lead.is_company("explain python decorators")


def test_company_prompt_on_cloud_jarvis_runs_local(monkeypatch) -> None:
    monkeypatch.setattr(settings, "lead_local_model", "resident/qwen4")
    persona = {"model": "openrouter/some/model:free", "allowed_tools": ["delegate_to_persona"]}
    r = lead.route(persona, {"message": "status of the ERP inventory module"})
    assert r.kind == "personal"
    assert r.model == "resident/qwen4"
    assert r.pinned and r.pinned[0] == "resident/qwen4"
    assert "delegate_to_persona" in (r.tools or [])


def test_local_only_model(monkeypatch) -> None:
    monkeypatch.setattr(settings, "lead_local_model", "resident/qwen4")
    assert lead.local_only_model("erp-pm", "openrouter/x:free") == "resident/qwen4"
    assert lead.local_only_model("erp-pm", "ollama_chat/qwen3:4b") is None
    assert lead.local_only_model("scout", "openrouter/x:free") is None


def test_erp_pm_seeds_on_the_local_model(monkeypatch) -> None:
    from life_graph.kernel.personas import _seed_model

    monkeypatch.setattr(settings, "lead_local_model", "resident/qwen4")
    monkeypatch.setattr(settings, "agent_llm_model", "openrouter/x:free")
    assert _seed_model({"name": "erp-pm"}) == "resident/qwen4"


def test_chief_router_classifies_company() -> None:
    intent, _ = ChiefRouter._classify_by_regex("update the sprint backlog for our client")
    assert intent == "company"
    assert DEFAULT_ROUTING["company"] == "jarvis"
