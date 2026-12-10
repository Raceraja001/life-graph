"""The configured resident qwen4 is in the local model registry (2026-12-10).

Without it, vram_budget.check refused every personal Jarvis turn ("qwen4:latest is
not in the local model registry").
"""

from __future__ import annotations

from life_graph.services.llm import vram_budget


def test_qwen4_resident_passes_the_budget(monkeypatch) -> None:
    from life_graph.config import settings

    monkeypatch.setattr(settings, "local_resident_model", "qwen4")
    monkeypatch.setattr(settings, "local_resident_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "local_vram_budget_gb", 14.0)
    for name in ("resident/qwen4", "resident/qwen4-think"):
        verdict = vram_budget.check(name, where="test")
        assert verdict.allowed, verdict.reason
