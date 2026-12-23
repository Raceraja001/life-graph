"""An agent run ends with an answer, or it is a failure.

2026-12-23: scout spent its 8 rounds searching, wrote nothing, and was saved as completed; so was a run
that could not reach any model. Now such a run gets one closing turn without tools, and one that is still
blank fails, with no retry (its tools may already have acted).
"""

from __future__ import annotations

import json
import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from life_graph.agents.orchestrator import AgentOrchestrator
from life_graph.kernel.process_manager import NoAnswerError, ProcessManager, _require_answer

TOOL = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "d",
        "parameters": {"type": "object", "properties": {}},
    },
}


def _text(content):
    return SimpleNamespace(content=content, tool_calls=None)


def _call(n):
    fn = SimpleNamespace(name="web_search", arguments=json.dumps({"query": f"q{n}"}))
    return SimpleNamespace(
        content=None, tool_calls=[SimpleNamespace(index=0, id=f"c{n}", function=fn)]
    )


async def _run(turn, *, rounds=3, final_answer=True, detect_stuck=False):
    """Run the loop with ``turn(n, kwargs)`` giving the model's n-th reply; (events, calls, tool runs)."""
    orch = AgentOrchestrator(model="test-model")
    orch.MAX_ITERATIONS, orch.condense = rounds, False
    orch.final_answer, orch.detect_stuck = final_answer, detect_stuck
    calls = []

    async def llm(*_a, **kw):
        calls.append({**kw, "messages": list(kw["messages"])})

        async def stream():
            delta = turn(len(calls), kw)
            yield SimpleNamespace(choices=[SimpleNamespace(delta=delta)])

        return stream()

    execute = AsyncMock(return_value="same result")
    with (
        patch("litellm.acompletion", side_effect=llm),
        patch("life_graph.agents.orchestrator.registry.execute", execute),
    ):
        events = [
            json.loads(e.removeprefix("data: ").strip())
            async for e in orch.run([{"role": "user", "content": "find news"}], tools=[TOOL])
        ]
    return events, calls, execute.await_count


def _answer(events):
    return "".join(e["content"] for e in events if e["type"] == "token")


@pytest.mark.asyncio
async def test_out_of_rounds_gets_one_closing_turn_with_tools_off():
    events, calls, ran = await _run(
        lambda n, kw: _text("Found it.") if kw["tool_choice"] == "none" else _call(n)
    )
    assert _answer(events) == "Found it."
    assert (len(calls), ran) == (4, 3)
    assert [c["tool_choice"] for c in calls] == ["auto", "auto", "auto", "none"]
    assert calls[-1]["messages"][-1]["content"] == AgentOrchestrator.CLOSING_NUDGE
    assert events[-1]["type"] == "done" and events[-1]["stop_reason"] == "max_iterations"


@pytest.mark.asyncio
async def test_a_tool_call_in_the_closing_turn_is_not_run():
    events, calls, ran = await _run(lambda n, kw: _call(n))
    assert (len(calls), ran) == (4, 3)
    assert _answer(events) == "" and events[-1]["type"] == "done"


@pytest.mark.asyncio
async def test_a_silent_end_is_asked_once_and_a_normal_answer_is_not():
    events, calls, _ = await _run(lambda n, kw: _text("Here." if n == 2 else ""))
    assert _answer(events) == "Here." and len(calls) == 2
    _, calls, _ = await _run(lambda n, kw: _text(""))
    assert len(calls) == 2  # never a loop
    _, calls, _ = await _run(lambda n, kw: _text("Hello."))
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_a_stuck_run_still_answers():
    def turn(n, kw):
        if kw["tool_choice"] == "none":
            return _text("Could not find it.")
        return _call(0)

    events, _, _ = await _run(turn, rounds=20, detect_stuck=True)
    assert _answer(events) == "Could not find it."
    assert events[-1]["stop_reason"] == "stuck"


@pytest.mark.asyncio
async def test_coding_runs_and_workers_are_unchanged():
    events, calls, _ = await _run(lambda n, kw: _call(n), final_answer=False)
    assert len(calls) == 3 and events[-1]["stop_reason"] == "max_iterations"


def test_a_blank_answer_is_a_failure_with_the_real_reason():
    _require_answer({"response": "[]"}, [])
    with pytest.raises(NoAnswerError, match="without writing an answer"):
        _require_answer({"response": " \n"}, [{"event": {"type": "done"}}])
    with pytest.raises(NoAnswerError, match="models are currently unavailable"):
        _require_answer(
            {"response": ""},
            [
                {
                    "event": {
                        "type": "partial_error",
                        "message": "All models are currently unavailable.",
                    }
                }
            ],
        )


@pytest.mark.asyncio
async def test_a_blank_run_is_saved_as_failed_and_not_retried():
    pm = ProcessManager(MagicMock(), MagicMock())
    pm._mark_running = AsyncMock(return_value=True)
    pm._start_cancel_watch = MagicMock()
    pm._run_agent = AsyncMock(return_value={"response": "", "token_count": 0})
    pm._complete_task, pm._fail_task = AsyncMock(), AsyncMock()
    await pm._execute_task(uuid.uuid4(), "t", "scout", {"message": "x"}, {}, 5)
    pm._complete_task.assert_not_awaited()
    assert pm._fail_task.await_args.kwargs["retry"] is False
