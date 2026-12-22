"""The product spec writer runs on Qwen Code when it is enabled, else on Claude Code."""

from __future__ import annotations

from typing import TYPE_CHECKING

from life_graph.config import settings
from life_graph.services.dev import product_spec_flow as flow

if TYPE_CHECKING:
    import pytest


def test_engine_is_qwen_code_when_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "driver_qwen_code_enabled", True)
    assert flow.engine() == ("qwen_code", "code-fixer-qwen")


def test_engine_falls_back_to_claude_code_when_qwen_is_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "driver_qwen_code_enabled", False)
    assert flow.engine() == (flow.DRIVER, flow.PERSONA) == ("claude_code", "code-fixer")
