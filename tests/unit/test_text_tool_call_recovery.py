"""Strict recovery of text-written tool calls (agents/text_tool_calls.py) and
its use in the orchestrator: only exact shapes, only advertised tools, only
schema-valid arguments, and recovered calls still pass the allowed-tools gate.
"""

from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from life_graph.agents.orchestrator import AgentOrchestrator
from life_graph.agents.text_tool_calls import MAX_RECOVERED_CALLS, recover


def _tool(name: str, properties: dict, required: list[str]) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": "d",
            "parameters": {"type": "object", "properties": properties, "required": required},
        },
    }


CODE_READ = _tool(
    "code_read",
    {
        "path": {"type": "string"},
        "start_line": {"type": "integer"},
        "end_line": {"type": "integer"},
    },
    ["path"],
)
CODE_EDIT = _tool(
    "code_edit",
    {"path": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}},
    ["path", "old", "new"],
)
RUN_TESTS = _tool(
    "run_tests",
    {"paths": {"type": ["array", "string"], "items": {"type": "string"}}},
    ["paths"],
)
TOOLS = [CODE_READ, CODE_EDIT, RUN_TESTS]


def _call(name: str, **args) -> str:
    return json.dumps({"name": name, "arguments": args})


class TestAcceptedShapes:
    def test_tagged_blocks(self):
        text = (
            f"Reading both.\n<tool_call>\n{_call('code_read', path='a.py')}\n</tool_call>\n"
            f"<tool_call>{_call('code_read', path='b.py', start_line=3)}</tool_call>"
        )
        got = recover(text, TOOLS)
        assert got is not None and got.shape == "tagged"
        assert [c["arguments"]["path"] for c in got.calls] == ["a.py", "b.py"]
        assert got.prose == "Reading both."

    def test_single_fenced_object_with_prose(self):
        text = f"I'll read it first.\n\n```json\n{_call('code_read', path='src/x.py')}\n```\n"
        got = recover(text, TOOLS)
        assert got is not None and got.shape == "fenced"
        assert got.calls == [{"name": "code_read", "arguments": {"path": "src/x.py"}}]
        assert got.prose == "I'll read it first."

    def test_bare_object_as_the_whole_reply(self):
        got = recover("  " + _call("run_tests", paths=["tests/t.py"]) + "\n", TOOLS)
        assert got is not None and got.shape == "bare"
        assert got.calls[0]["name"] == "run_tests"


class TestRefused:
    @pytest.mark.parametrize(
        "text",
        [
            # Prose that merely mentions a call, unfenced: not the whole reply.
            "You could call " + _call("code_read", path="a.py") + " to see it.",
            # Two fenced blocks: ambiguous.
            f"```json\n{_call('code_read', path='a')}\n```\nor\n```json\n"
            f"{_call('code_read', path='b')}\n```",
            # A fence in another language.
            f"```python\n{_call('code_read', path='a.py')}\n```",
            # Unclosed / stray tags.
            f"<tool_call>{_call('code_read', path='a.py')}",
            f"<tool_call>{_call('code_read', path='a.py')}</tool_call></tool_call>",
            # One good block and one broken: all or nothing.
            f"<tool_call>{_call('code_read', path='a.py')}</tool_call><tool_call>{{oops</tool_call>",
            "",
        ],
    )
    def test_ambiguous_or_malformed_text_recovers_nothing(self, text):
        assert recover(text, TOOLS) is None

    @pytest.mark.parametrize(
        "body",
        [
            '{"name": "code_read", "arguments": {"path": "a.py",}}',  # trailing comma
            '{"name": "code_edit", "arguments": {"path": "a", "start_line": <n>}}',  # placeholder
            '{"name": "code_read", "arguments": "{\\"path\\": \\"a\\"}"}',  # args as a string
            '{"name": "code_read"}',  # no arguments
            '{"name": "code_read", "arguments": {"path": "a"}, "extra": 1}',  # extra key
            '[{"name": "code_read", "arguments": {"path": "a"}}]',  # not an object
        ],
    )
    def test_bad_json_is_refused(self, body):
        assert recover(f"```json\n{body}\n```", TOOLS) is None
        assert recover(f"<tool_call>{body}</tool_call>", TOOLS) is None

    @pytest.mark.parametrize(
        "name", ["run_command", "delegate_to_persona", "file_write", "CODE_READ", ""]
    )
    def test_tool_not_advertised_is_refused(self, name):
        text = f"<tool_call>{json.dumps({'name': name, 'arguments': {'path': 'a'}})}</tool_call>"
        assert recover(text, TOOLS) is None

    @pytest.mark.parametrize(
        "args",
        [
            {},  # missing required
            {"path": "a", "old": "x"},  # code_edit missing `new`
            {"path": 3, "old": "x", "new": "y"},  # wrong type
            {"path": "a", "old": "x", "new": "y", "cmd": "rm -rf /"},  # unknown key
        ],
    )
    def test_arguments_not_matching_schema_are_refused(self, args):
        assert recover(f"<tool_call>{_call('code_edit', **args)}</tool_call>", TOOLS) is None

    def test_bool_is_not_an_integer(self):
        assert recover(_call("code_read", path="a", start_line=True), TOOLS) is None

    def test_too_many_calls_is_refused(self):
        block = f"<tool_call>{_call('code_read', path='a')}</tool_call>"
        assert recover(block * (MAX_RECOVERED_CALLS + 1), TOOLS) is None

    def test_no_tools_advertised(self):
        assert recover(_call("code_read", path="a"), []) is None


# ── Orchestrator integration ────────────────────────────────


async def _stream(text: str):
    yield SimpleNamespace(
        choices=[SimpleNamespace(delta=SimpleNamespace(content=text, tool_calls=None))]
    )


async def _events(agen) -> list[dict]:
    return [json.loads(e.removeprefix("data: ").strip()) async for e in agen]


async def _run(orchestrator, replies: list[str], tools: list[dict]):
    with (
        patch("litellm.acompletion", new_callable=AsyncMock) as completion,
        patch(
            "life_graph.agents.orchestrator.registry.execute",
            new_callable=AsyncMock,
            return_value="file contents",
        ) as execute,
    ):
        completion.side_effect = [_stream(r) for r in replies]
        events = await _events(
            orchestrator.run(messages=[{"role": "user", "content": "go"}], tools=tools)
        )
    return events, execute, completion


class TestOrchestratorRecovery:
    @pytest.mark.asyncio
    async def test_recovered_call_is_executed_and_counted(self):
        orch = AgentOrchestrator(model="test-model", recover_text_tool_calls=True)
        reply = f"Reading.\n```json\n{_call('code_read', path='a.py')}\n```"
        events, execute, completion = await _run(orch, [reply, "done"], [CODE_READ])

        execute.assert_awaited_once_with("code_read", {"path": "a.py"})
        recovered = [e for e in events if e["type"] == "tool_calls_recovered"]
        assert recovered == [
            {"type": "tool_calls_recovered", "count": 1, "shape": "fenced", "names": ["code_read"]}
        ]
        # The history the model sees next holds the call once, as a real call.
        sent = completion.call_args_list[1].kwargs["messages"]
        assistant = next(m for m in sent if m["role"] == "assistant")
        assert assistant["content"] == "Reading."
        assert assistant["tool_calls"][0]["function"]["name"] == "code_read"

    @pytest.mark.asyncio
    async def test_off_by_default(self):
        orch = AgentOrchestrator(model="test-model")
        events, execute, _ = await _run(orch, [_call("code_read", path="a.py")], [CODE_READ])
        execute.assert_not_called()
        assert not [e for e in events if e["type"] == "tool_calls_recovered"]

    @pytest.mark.asyncio
    async def test_disallowed_tool_written_as_text_never_runs(self):
        """A text call naming a tool this run was not given (prompt injection
        asking for the shell) is not recovered and never reaches execute."""
        orch = AgentOrchestrator(model="test-model", recover_text_tool_calls=True)
        reply = f"<tool_call>{json.dumps({'name': 'run_command', 'arguments': {'command': 'id'}})}</tool_call>"
        events, execute, _ = await _run(orch, [reply], [CODE_READ])
        execute.assert_not_called()
        assert not [e for e in events if e["type"] in ("tool_call", "tool_calls_recovered")]

    @pytest.mark.asyncio
    async def test_recovered_call_still_passes_the_allowed_tools_gate(self):
        """Even if recovery were handed a wider list than the run allows, the
        executor's own allowed-tools check is what decides."""
        orch = AgentOrchestrator(model="test-model", recover_text_tool_calls=True)
        reply = f"<tool_call>{_call('code_edit', path='a', old='x', new='y')}</tool_call>"
        with patch(
            "life_graph.agents.text_tool_calls.recover",
            return_value=SimpleNamespace(
                calls=[{"name": "run_command", "arguments": {"command": "id"}}],
                shape="tagged",
                prose="",
            ),
        ):
            events, execute, _ = await _run(orch, [reply, "done"], [CODE_EDIT])
        execute.assert_not_called()
        result = next(e for e in events if e["type"] == "tool_result")
        assert "not permitted" in json.loads(result["result"])["error"]
