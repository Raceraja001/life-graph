"""Agent orchestrator with LLM tool-calling loop.

Manages the iterative cycle of LLM generation → tool execution → result
injection → continued generation, streaming all intermediate steps as
Server-Sent Events.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import logging
from typing import TYPE_CHECKING, Any

from life_graph.agents import text_tool_calls, truncated_tool_call
from life_graph.config import Settings
from life_graph.connectors.locality import audience_for_model
from life_graph.core.personal_run import in_personal_run, personal_run_scope
from life_graph.core.run_taint import returns_outside_content, tool_call_scope
from life_graph.services.lead import PERSONAL_TOOLS
from life_graph.services.llm.claude_cli_reply import run_claude_cli
from life_graph.services.llm.resilient import ResilientLLMExhaustedError
from life_graph.tools.registry import registry

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Awaitable, Callable

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """Orchestrates LLM interactions with tool use in a loop.

    Sends messages to the LLM, detects tool calls, executes them via
    the global tool registry, feeds results back, and continues until
    the LLM produces a final text response or the iteration limit is
    reached.

    Attributes:
        MAX_ITERATIONS: Maximum tool-calling loop iterations to prevent
            infinite loops.
    """

    # Was 5. Observed in production: a single browsing task easily spends
    # one iteration per candidate source (navigate -> read), and a slow or
    # dead site can burn a full 60s bridged-tool timeout for zero progress
    # (see BRIDGED_TOOL_TIMEOUT_SECONDS in mcp_bridge.py) — 5 left no room
    # to recover from one bad navigation plus try 2-3 more sources.
    MAX_ITERATIONS: int = 8
    MAX_RETRIES: int = 2
    RETRY_DELAY_BASE: float = 1.0  # exponential backoff base in seconds
    FALLBACK_MODEL: str = "gemini/gemini-3.5-flash-lite"  # overridden in __init__ from config

    # The user message that opens the closing turn (see ``final_answer``).
    CLOSING_NUDGE: str = (
        "You have no tool calls left in this run. Write your final answer now, using only what you "
        "already have. Follow every instruction the request gave about the form of the reply. If "
        "something could not be found out, say so."
    )

    def __init__(
        self,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        recover_text_tool_calls: bool = False,
    ) -> None:
        settings = Settings()
        # Read a tool call the model wrote as text back into a real call
        # (agents/text_tool_calls.py). Off by default: the local driver turns
        # it on for its coding runs, where a reply such as qwen2.5-coder's
        # fenced JSON call otherwise fails the whole run.
        self.recover_text_tool_calls = recover_text_tool_calls
        # Give a run that would end without an answer (out of rounds, stuck, or
        # silent) one closing turn with tools off. Set by the process manager;
        # off for coding runs and workers, which judge a run by what it did.
        self.final_answer = False
        self.model = model or settings.agent_llm_model
        self.temperature = (
            temperature if temperature is not None else settings.agent_llm_temperature
        )
        self.max_tokens = max_tokens or settings.agent_llm_max_tokens
        self.FALLBACK_MODEL = settings.agent_fallback_model
        # docs/specs/agent-condenser.md: keep long runs inside the context
        # window and notice loops.
        self.condense = settings.agent_condenser_enabled
        self.detect_stuck = settings.agent_stuck_detection
        self.context_tokens = settings.context_tokens_for(self.model)

    async def run(
        self,
        messages: list[dict[str, Any]],
        system_prompt: str | None = None,
        tools: list[dict[str, Any]] | None = None,
        keep_going: Callable[[], str | None | Awaitable[str | None]] | None = None,
        outside_content_seen: bool = False,
    ) -> AsyncGenerator[str, None]:
        """Run the agent loop, streaming SSE events.

        Event types yielded:
            - ``token``      — incremental content token
            - ``tool_call``  — a tool is being invoked
            - ``tool_result``— tool execution result
            - ``done``       — generation complete
            - ``error``      — an error occurred

        Args:
            messages: Conversation history.
            system_prompt: Optional system prompt to prepend.
            tools: Tool definitions (defaults to global registry).
            keep_going: Asked when the model ends a turn without tool calls.
                Text it returns goes back as a user message and the loop
                continues (within MAX_ITERATIONS); ``None`` ends the run.
            outside_content_seen: Start the run tainted (core/run_taint.py):
                a child delegated from a run that had already read outside
                content.

        Yields:
            SSE-formatted event strings.
        """
        # Resolve tools from registry if not provided.
        resolved_tools = tools if tools is not None else registry.get_tools()
        has_tools = bool(resolved_tools)
        # The exact set of tool names advertised to the LLM this run —
        # also the enforcement boundary at execute time (see below), so a
        # persona's allowed_tools filtering can't be bypassed by a model
        # emitting a tool_call for a tool it was never shown.
        allowed_tool_names = {t["function"]["name"] for t in resolved_tools}

        # Build working message list.
        working_messages: list[dict[str, Any]] = []
        if system_prompt:
            working_messages.append(
                {
                    "role": "system",
                    "content": system_prompt,
                }
            )
        working_messages.extend(messages)

        if self.model == "claude-cli":
            try:
                prompt = "\n".join(
                    f"{msg['role']}: {msg.get('content') or ''}" for msg in working_messages
                )
                # claude-cli replies have zero tool access by design (see
                # docs/superpowers/specs/2026-08-08-claude-cli-model-routing-design.md).
                # A persona's system prompt may itself instruct tool use or
                # delegation (e.g. jarvis's whole prompt is delegation
                # instructions) — make the no-tools constraint explicit so
                # the model doesn't hallucinate having delegated or run a
                # tool that never executed.
                prompt += (
                    "\n\n(No tools are available this turn. Answer directly; do not "
                    "claim to have delegated to another persona or run any tool.)"
                )
                result = await run_claude_cli(prompt)
            except Exception as exc:
                # Any unexpected failure here (message flattening or the CLI
                # call itself) falls into the same graceful shape as a
                # run_claude_cli() failure below, matching the existing
                # ResilientLLMExhaustedError failure shape exactly
                # (orchestrator.py:297-304) — "partial_error" with a
                # "message" key, always followed by a terminal "done".
                yield _sse({"type": "partial_error", "message": str(exc), "retryable": True})
                yield _sse({"type": "done", "model": self.model, "tokens": 0})
                return

            if not result.success:
                # Matches the existing ResilientLLMExhaustedError failure shape
                # exactly (orchestrator.py:297-304) — "partial_error" with a
                # "message" key, always followed by a terminal "done".
                yield _sse({"type": "partial_error", "message": result.error, "retryable": True})
                yield _sse({"type": "done", "model": self.model, "tokens": 0})
                return

            yield _sse({"type": "token", "content": result.text})
            yield _sse(
                {
                    "type": "usage",
                    "completion_tokens": len(result.text.split()),
                    "total_tokens": len(result.text.split()),
                }
            )
            yield _sse({"type": "done", "model": self.model, "tokens": len(result.text.split())})
            return

        logger.info(
            "Agent run started: model=%s, tools=%d, messages=%d",
            self.model,
            len(resolved_tools) if resolved_tools else 0,
            len(working_messages),
        )

        total_tokens = 0
        self._retry_count = 0
        truncation_recoveries = 0
        from life_graph.agents import condenser
        from life_graph.agents.stuck import StuckDetector, nudge_text

        detector = StuckDetector() if self.detect_stuck else None
        budget = condenser.budget_for(self.context_tokens, self.max_tokens)
        # Set once a tool has returned someone else's text (core/run_taint.py);
        # the memory and delegation tools read it. A local, so per run; a
        # delegated child of a tainted run starts with it set.
        outside_seen = outside_content_seen
        # Set once a tool has read or changed the owner's own data
        # (services/lead.PERSONAL_TOOLS), or from the start when the run is
        # already personal (kernel/process_manager._run_agent sets the mark).
        # From then on this run's delegations are personal: delegate_to_persona
        # marks the child, which is pinned to local models or refused
        # (core/personal_run.py). The run's own model does not change.
        personal_seen = in_personal_run()

        # Why the closing turn was opened, once it is; ``said`` = any text so far.
        closing: str | None = None
        said = False

        for iteration in range(self.MAX_ITERATIONS + (1 if self.final_answer else 0)):
            if iteration == self.MAX_ITERATIONS and closing is None:
                logger.warning("Agent hit max iterations (%d); closing turn", self.MAX_ITERATIONS)
                closing = "max_iterations"
                working_messages.append({"role": "user", "content": self.CLOSING_NUDGE})
            logger.debug("Agent iteration %d/%d", iteration + 1, self.MAX_ITERATIONS)

            try:
                from life_graph.runtime import get_resilient_llm

                if self.condense and iteration > 0:
                    # Fit the conversation into the window BEFORE sending it:
                    # an over-long prompt loses its beginning (the system
                    # prompt and the task) inside the model server.
                    result_c = await condenser.condense(
                        working_messages,
                        budget=budget,
                        summarise=condenser.summariser_for(
                            get_resilient_llm().acompletion, self.model
                        ),
                        model=self.model,
                    )
                    if result_c.layer is not None:
                        messages_before = len(working_messages)
                        working_messages[:] = result_c.messages
                        yield _sse(
                            {
                                "type": "condensed",
                                "layer": result_c.layer,
                                "before_tokens": result_c.before_tokens,
                                "after_tokens": result_c.after_tokens,
                                "budget": budget,
                                "messages_before": messages_before,
                                "messages_after": len(working_messages),
                            }
                        )

                # Build completion kwargs.
                completion_kwargs: dict[str, Any] = {
                    "temperature": self.temperature,
                    "max_tokens": self.max_tokens,
                    "stream": True,
                }
                if has_tools:
                    completion_kwargs["tools"] = resolved_tools
                    completion_kwargs["tool_choice"] = "none" if closing else "auto"

                response = await get_resilient_llm().acompletion(
                    messages=working_messages,
                    model=self.model,
                    **completion_kwargs,
                )

                # Accumulate content and tool calls from the stream.
                content_parts: list[str] = []
                tool_calls_acc: dict[int, dict[str, Any]] = {}
                # Ollama (through LiteLLM) sends each parallel tool call whole,
                # every one at index 0. Accumulating by index alone glued them
                # into one call with arguments like '{"days": 1}{}', and the
                # next request was rejected for it, failing the whole run. A
                # delta that starts a new call at a used index gets its own slot.
                remap: dict[int, int] = {}

                async for chunk in response:
                    delta = chunk.choices[0].delta if chunk.choices else None
                    if delta is None:
                        continue

                    # Stream content tokens.
                    if delta.content:
                        content_parts.append(delta.content)
                        total_tokens += 1
                        yield _sse(
                            {
                                "type": "token",
                                "content": delta.content,
                            }
                        )

                    # Accumulate tool calls across chunks.
                    if delta.tool_calls:
                        for tc in delta.tool_calls:
                            raw_idx = tc.index if tc.index is not None else 0
                            idx = remap.get(raw_idx, raw_idx)
                            slot = tool_calls_acc.get(idx)
                            starts_new = bool(
                                tc.function
                                and tc.function.name
                                and slot is not None
                                and slot["name"]
                            ) or bool(
                                tc.id and slot is not None and slot["id"] and tc.id != slot["id"]
                            )
                            if starts_new:
                                idx = max(tool_calls_acc) + 1
                                remap[raw_idx] = idx
                            if idx not in tool_calls_acc:
                                tool_calls_acc[idx] = {
                                    "id": tc.id or "",
                                    "name": "",
                                    "arguments": "",
                                }
                            if tc.id:
                                tool_calls_acc[idx]["id"] = tc.id
                            if tc.function:
                                if tc.function.name:
                                    tool_calls_acc[idx]["name"] = tc.function.name
                                if tc.function.arguments:
                                    tool_calls_acc[idx]["arguments"] += tc.function.arguments

                # No structured call, but the reply may be one written out as
                # text. Only the strict shapes in agents/text_tool_calls.py, only
                # tools advertised to this run, arguments valid against their
                # schema; the calls then go through the same allowed-tools gate
                # and execution below as structured ones.
                recovered_prose: str | None = None
                said = said or bool("".join(content_parts).strip())
                if closing:
                    tool_calls_acc.clear()  # a model that calls a tool anyway gets no turn for it
                if (
                    not closing
                    and not tool_calls_acc
                    and has_tools
                    and self.recover_text_tool_calls
                ):
                    recovered = text_tool_calls.recover("".join(content_parts), resolved_tools)
                    if recovered is not None:
                        for i, call in enumerate(recovered.calls):
                            tool_calls_acc[i] = {
                                "id": f"recovered_{iteration}_{i}",
                                "name": call["name"],
                                "arguments": json.dumps(call["arguments"]),
                            }
                        recovered_prose = recovered.prose
                        names = [c["name"] for c in recovered.calls]
                        logger.warning(
                            "Recovered %d text-written tool call(s) (%s) from %s: %s",
                            len(names),
                            recovered.shape,
                            self.model,
                            names,
                        )
                        yield _sse(
                            {
                                "type": "tool_calls_recovered",
                                "count": len(names),
                                "shape": recovered.shape,
                                "names": names,
                            }
                        )

                # If no tool calls, we're done, unless the caller wants another
                # try (a coding run that has not edited anything yet).
                if not tool_calls_acc and keep_going is not None and not closing:
                    nudge = keep_going()
                    if inspect.isawaitable(nudge):
                        nudge = await nudge
                    if nudge:
                        working_messages.append(
                            {"role": "assistant", "content": "".join(content_parts)}
                        )
                        working_messages.append({"role": "user", "content": nudge})
                        yield _sse({"type": "nudge", "message": nudge})
                        continue
                if not tool_calls_acc and self.final_answer and not closing and not said:
                    logger.warning("Agent ended without any text; closing turn")
                    closing = "completed"
                    working_messages.append({"role": "user", "content": self.CLOSING_NUDGE})
                    continue
                if not tool_calls_acc:
                    logger.info(
                        "Agent completed: iterations=%d, tokens=%d",
                        iteration + 1,
                        total_tokens,
                    )
                    # Emit usage data for frontend token display
                    yield _sse(
                        {
                            "type": "usage",
                            "completion_tokens": total_tokens,
                            "total_tokens": total_tokens,
                        }
                    )
                    yield _sse(
                        {
                            "type": "done",
                            "model": self.model,
                            "tokens": total_tokens,
                            "stop_reason": closing or "completed",
                        }
                    )
                    return

                # Build assistant message with tool calls for context.
                assistant_tool_calls = []
                for idx in sorted(tool_calls_acc.keys()):
                    tc_data = tool_calls_acc[idx]
                    assistant_tool_calls.append(
                        {
                            # Blank ids (Ollama) would make every tool result
                            # answer the same call.
                            "id": tc_data["id"] or f"call_{iteration}_{idx}",
                            "type": "function",
                            "function": {
                                "name": tc_data["name"],
                                "arguments": _valid_json_args(tc_data["arguments"]),
                            },
                        }
                    )

                assistant_msg: dict[str, Any] = {
                    "role": "assistant",
                    # A recovered call keeps only the prose around it: the
                    # history then shows the call once, in the proper form.
                    "content": (
                        recovered_prose if recovered_prose is not None else "".join(content_parts)
                    )
                    or None,
                    "tool_calls": assistant_tool_calls,
                }
                working_messages.append(assistant_msg)

                # Execute each tool call.
                stuck = None
                for tc_info in assistant_tool_calls:
                    tool_name = tc_info["function"]["name"]
                    raw_args = tc_info["function"]["arguments"]

                    try:
                        tool_args = json.loads(raw_args) if raw_args else {}
                    except json.JSONDecodeError:
                        tool_args = {}
                        logger.warning(
                            "Failed to parse tool args for %s: %s",
                            tool_name,
                            raw_args[:100],
                        )

                    # Signal tool execution start.
                    yield _sse(
                        {
                            "type": "tool_call",
                            "name": tool_name,
                            "arguments": tool_args,
                            "status": "running",
                        }
                    )

                    # Execute the tool — but only if it's within the set
                    # advertised for this run. This is the actual
                    # enforcement point: filtering what's shown to the
                    # model (above) is advisory only until execution is
                    # gated the same way, otherwise a persona could still
                    # invoke a disallowed tool (e.g. delegate_to_persona)
                    # if the model emits it, such as via prompt injection.
                    if tool_name not in allowed_tool_names:
                        logger.warning(
                            "Blocked disallowed tool call: %s is not in"
                            " the allowed tool set for this run",
                            tool_name,
                        )
                        result = json.dumps(
                            {
                                "error": (f"tool '{tool_name}' is not permitted for this persona"),
                            }
                        )
                    else:
                        try:
                            # Tools that hold personal data (connectors) read
                            # this to decide what the model may see: local
                            # only if this model and every fallback it could
                            # fail over to mid-run are on this machine.
                            with (
                                audience_for_model(self.model),
                                tool_call_scope(outside_seen),
                                personal_run_scope(personal_seen),
                            ):
                                result = await registry.execute(tool_name, tool_args)
                        except KeyError:
                            result = json.dumps(
                                {
                                    "error": f"Unknown tool: {tool_name}",
                                }
                            )
                        # Even a failed call may carry the page or mail it hit.
                        outside_seen = outside_seen or returns_outside_content(tool_name)
                        # Likewise a failed call to a personal tool: it may
                        # have returned part of what it read.
                        personal_seen = personal_seen or tool_name in PERSONAL_TOOLS

                    # Signal tool execution result.
                    yield _sse(
                        {
                            "type": "tool_result",
                            "name": tool_name,
                            "result": result,
                        }
                    )

                    # Append tool result for next LLM iteration. One huge
                    # result (a log, a whole file) keeps its head and tail
                    # rather than filling the window by itself.
                    working_messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc_info["id"],
                            "content": condenser.cap_result(str(result)),
                        }
                    )
                    if detector is not None and stuck is None:
                        stuck = detector.record(tool_name, tool_args, str(result))

                logger.debug(
                    "Tool calls executed: %s",
                    [tc["function"]["name"] for tc in assistant_tool_calls],
                )
                self._retry_count = 0  # reset on success

                if stuck is not None:
                    # Acted on only after every result of this turn is in, so
                    # no message lands between a tool call and its result.
                    if detector.detections == 1:
                        yield _sse(
                            {
                                "type": "stuck",
                                "pattern": stuck.pattern,
                                "tool": stuck.tool,
                                "action": "nudged",
                            }
                        )
                        working_messages.append({"role": "user", "content": nudge_text(stuck)})
                    else:
                        logger.warning(
                            "Agent stuck again (%s on %s); stopping", stuck.pattern, stuck.tool
                        )
                        yield _sse(
                            {
                                "type": "stuck",
                                "pattern": stuck.pattern,
                                "tool": stuck.tool,
                                "action": "stopped",
                            }
                        )
                        if self.final_answer:
                            closing = "stuck"
                            working_messages.append({"role": "user", "content": self.CLOSING_NUDGE})
                            continue
                        yield _sse(
                            {
                                "type": "usage",
                                "completion_tokens": total_tokens,
                                "total_tokens": total_tokens,
                            }
                        )
                        yield _sse(
                            {
                                "type": "done",
                                "model": self.model,
                                "tokens": total_tokens,
                                "stop_reason": "stuck",
                                "warning": f"Stopped: stuck in a loop ({stuck.pattern}).",
                            }
                        )
                        return

            except ResilientLLMExhaustedError as exc:
                # ResilientLLM already tried the caller's model plus the whole
                # configured fallback chain (with cooldown-aware skipping) and
                # every attempt failed — nothing left for the orchestrator to
                # retry or switch to. Surface one clear terminal error.
                logger.error("All models exhausted for agent run: %s", exc)
                yield _sse(
                    {
                        "type": "partial_error",
                        "message": "All models are currently unavailable. Please try again shortly.",
                        "retryable": True,
                    }
                )
                yield _sse(
                    {
                        "type": "done",
                        "model": self.model,
                        "tokens": total_tokens,
                        "stop_reason": "error",
                    }
                )
                return

            except Exception as exc:
                if (
                    truncated_tool_call.is_truncated_tool_call(exc)
                    and truncation_recoveries < truncated_tool_call.MAX_RECOVERIES
                ):
                    # The same request would be cut off at the same place:
                    # more output room plus "make smaller edits" instead.
                    truncation_recoveries += 1
                    self.max_tokens = truncated_tool_call.next_max_tokens(self.max_tokens)
                    budget = condenser.budget_for(self.context_tokens, self.max_tokens)
                    working_messages.append({"role": "user", "content": truncated_tool_call.NUDGE})
                    logger.warning(
                        "Tool call cut off (recovery %d/%d, max_tokens now %d): %s",
                        truncation_recoveries,
                        truncated_tool_call.MAX_RECOVERIES,
                        self.max_tokens,
                        str(exc)[:200],
                    )
                    yield _sse(
                        {
                            "type": "status",
                            "message": "Tool call was cut off; retrying in smaller steps...",
                        }
                    )
                    continue

                # Unknown errors — retry once, then fail
                retry_count = self._retry_count
                self._retry_count = retry_count + 1

                if retry_count < 1:  # single retry for unknown errors
                    logger.warning(
                        "Unexpected error, retrying once: %s",
                        exc,
                    )
                    yield _sse(
                        {
                            "type": "status",
                            "message": "Recovering from error...",
                        }
                    )
                    await asyncio.sleep(1.0)
                    continue

                logger.exception("Unrecoverable agent error: %s", exc)
                yield _sse(
                    {
                        "type": "partial_error",
                        "message": f"Internal error: {type(exc).__name__}",
                        "retryable": True,
                    }
                )
                yield _sse(
                    {
                        "type": "done",
                        "model": self.model,
                        "tokens": total_tokens,
                        "stop_reason": "error",
                    }
                )
                return

        # Max iterations reached.
        logger.warning("Agent hit max iterations (%d)", self.MAX_ITERATIONS)
        yield _sse(
            {
                "type": "usage",
                "completion_tokens": total_tokens,
                "total_tokens": total_tokens,
            }
        )
        yield _sse(
            {
                "type": "done",
                "model": self.model,
                "tokens": total_tokens,
                "warning": "Max tool-calling iterations reached.",
                "stop_reason": "max_iterations",
            }
        )


# ── SSE Helpers ─────────────────────────────────────────────


def _sse(data: dict[str, Any]) -> str:
    """Format a dictionary as an SSE data line."""
    return f"data: {json.dumps(data)}\n\n"


def _valid_json_args(raw: str) -> str:
    """Tool-call arguments that a model server will accept back.

    The arguments are echoed to the model in the next request, and Ollama
    rejects the whole request when they are not a JSON object. Keep the first
    complete object of a garbled string ('{"a": 1}{}' → '{"a": 1}'), or send
    an empty object; the tool itself already ran with what could be parsed.
    """
    if not raw:
        return "{}"
    try:
        value = json.loads(raw)
        return raw if isinstance(value, dict) else "{}"
    except json.JSONDecodeError:
        pass
    try:
        value, _end = json.JSONDecoder().raw_decode(raw.lstrip())
    except json.JSONDecodeError:
        return "{}"
    return json.dumps(value) if isinstance(value, dict) else "{}"
