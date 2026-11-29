"""A tool call the model server cut off is retried with more room and a nudge."""

from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import litellm
import pytest

from life_graph.agents import truncated_tool_call
from life_graph.agents.orchestrator import AgentOrchestrator

CUT_OFF = (
    "litellm.BadRequestError: Ollama_chatException - KeyError: 'message', Got unexpected "
    'response from Ollama: {\'error\': \'error parsing tool call: raw=\\\'{"path":"t.py","new":"imp'
    "\\', err=unexpected end of JSON input'}"
)


def _cut_off() -> Exception:
    # What LiteLLM raises for Ollama's rejection (passes through ResilientLLM).
    return litellm.BadRequestError(message=CUT_OFF, model="test-model", llm_provider="ollama_chat")


async def _text(text: str = "done"):
    yield SimpleNamespace(
        choices=[SimpleNamespace(delta=SimpleNamespace(content=text, tool_calls=None))]
    )


async def _collect(agen):
    return [json.loads(e.removeprefix("data: ").strip()) async for e in agen]


def test_detects_only_the_cut_off_tool_call_error():
    assert truncated_tool_call.is_truncated_tool_call(RuntimeError(CUT_OFF))
    assert not truncated_tool_call.is_truncated_tool_call(
        RuntimeError("unexpected end of JSON input")
    )
    assert not truncated_tool_call.is_truncated_tool_call(RuntimeError("connection reset"))


def test_next_max_tokens_doubles_up_to_the_ceiling():
    assert truncated_tool_call.next_max_tokens(4096) == 8192
    assert truncated_tool_call.next_max_tokens(12000) == truncated_tool_call.MAX_TOKENS_CEILING
    assert truncated_tool_call.next_max_tokens(20000) == 20000


@pytest.mark.asyncio
async def test_cut_off_call_is_retried_with_more_room_and_a_nudge():
    orchestrator = AgentOrchestrator(model="test-model", max_tokens=4096)
    acompletion = AsyncMock()
    # The local driver's runs have no fallback chain, so the model server's
    # error reaches the orchestrator as raised (as in the 2026-11-28 log).
    stub = SimpleNamespace(acompletion=acompletion)
    with patch("life_graph.runtime.get_resilient_llm", return_value=stub):
        acompletion.side_effect = [_cut_off(), _text("ok")]
        events = await _collect(orchestrator.run(messages=[{"role": "user", "content": "go"}]))

    assert events[-1]["stop_reason"] != "error"
    second = acompletion.call_args_list[1].kwargs
    assert second["max_tokens"] == 8192
    assert second["messages"][-1] == {"role": "user", "content": truncated_tool_call.NUDGE}


@pytest.mark.asyncio
async def test_recoveries_are_bounded():
    orchestrator = AgentOrchestrator(model="test-model", max_tokens=4096)
    acompletion = AsyncMock()
    # The local driver's runs have no fallback chain, so the model server's
    # error reaches the orchestrator as raised (as in the 2026-11-28 log).
    stub = SimpleNamespace(acompletion=acompletion)
    with patch("life_graph.runtime.get_resilient_llm", return_value=stub):
        acompletion.side_effect = [_cut_off() for _ in range(10)]
        events = await _collect(orchestrator.run(messages=[{"role": "user", "content": "go"}]))

    assert events[-1]["stop_reason"] == "error"
    # two recoveries, then the generic retry once, then give up
    assert acompletion.call_count == truncated_tool_call.MAX_RECOVERIES + 2
