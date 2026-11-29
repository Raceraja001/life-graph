"""Recovering from a tool call the model server cut off mid-arguments.

Seen in production (dev-runner, 2026-11-28): gpt-oss:20b writing a whole test
file as one ``code_edit`` call ran out of output tokens part-way through the
JSON arguments. Ollama then refuses the response itself (``error parsing tool
call: raw='{"path": … ', err=unexpected end of JSON input``), LiteLLM raises a
``BadRequestError``, and the orchestrator's generic "retry once" sent the very
same request again — which was cut off at the same place — so the run failed.
Reasoning models spend part of the output budget thinking, which makes this
more likely the bigger the edit.

The recovery is deterministic: give the next attempt more output room (up to a
ceiling) and tell the model, in one short user message, that its call was cut
off and that it should make smaller edits. Bounded by ``MAX_RECOVERIES`` so a
model that keeps writing huge calls still ends.
"""

from __future__ import annotations

MAX_RECOVERIES = 2
MAX_TOKENS_CEILING = 16384

_MARKERS = ("error parsing tool call", "unexpected end of json input")

NUDGE = (
    "Your last tool call was cut off before its arguments were complete, so it "
    "was not run. Make the same change in smaller steps: write or edit at most "
    "about 60 lines per tool call (create a file with its first part, then add "
    "the rest with further edits), and keep any `old` text short and unique."
)


def is_truncated_tool_call(exc: BaseException) -> bool:
    """Whether *exc* is the model server rejecting a cut-off tool call."""
    text = str(exc).lower()
    return all(marker in text for marker in _MARKERS)


def next_max_tokens(current: int) -> int:
    """Twice the current output budget, never above the ceiling."""
    return max(current, min(current * 2, MAX_TOKENS_CEILING))
