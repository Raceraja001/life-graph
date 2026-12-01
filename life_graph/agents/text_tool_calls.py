"""Strict recovery of tool calls a model wrote as text instead of making them.

qwen2.5-coder:14b on Ollama mostly answers a tool turn with the call written
out -- ``{"name": "code_read", "arguments": {...}}``, often inside a
```` ```json ```` fence -- instead of the ``<tool_call>`` block Ollama turns
into a structured call. Measured on 2026-12-01: 0 of 16 coding prompts came
back as a structured call on the stock tag. The local driver then failed the
run (task 1c75a735: "the model wrote tool calls as text instead of making
them").

This module reads such a reply back into calls, deterministically and only in
three exact shapes:

* one or more well-formed ``<tool_call>{json}</tool_call>`` blocks (every
  ``<tool_call>`` tag in the text must belong to one of them);
* exactly one fenced code block (```` ``` ```` or ```` ```json ````) holding a
  single JSON object, around which prose is allowed;
* a reply that is, in its entirety, a single JSON object.

The object must have exactly the keys ``name`` and ``arguments``; ``name``
must be a tool advertised to this run, and ``arguments`` must be an object
that validates against that tool's parameter schema (required keys present,
no unknown keys, JSON types matching). Anything else -- placeholders, two
fenced blocks, a tool the run was not given, a stray tag -- recovers nothing
and the reply stays text, failing exactly as it did before.

Recovered calls are handed back to the orchestrator, which runs them through
the same allowed-tools check and the same execution path as structured calls.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

# More calls than this in one reply is not a model doing a step of work.
MAX_RECOVERED_CALLS = 8

_TAG_OPEN = "<tool_call>"
_TAG_CLOSE = "</tool_call>"
_TAGGED = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)
_FENCE = re.compile(r"```[ \t]*(?:json)?[ \t]*\n(.*?)\n?[ \t]*```", re.S | re.I)
_FENCE_MARK = "```"


@dataclass
class Recovered:
    """Calls read back from a text reply, and the prose around them."""

    calls: list[dict[str, Any]] = field(default_factory=list)  # {"name", "arguments": dict}
    shape: str = ""  # "tagged" | "fenced" | "bare"
    prose: str = ""


def recover(text: str, tools: list[dict[str, Any]]) -> Recovered | None:
    """The tool calls ``text`` writes out, or ``None`` when it is not exactly one
    of the accepted shapes or any call in it fails validation (all or nothing).

    Args:
        text: The model's whole reply for the turn.
        tools: The tool definitions advertised to this run (OpenAI format).
    """
    if not text or not tools:
        return None
    schemas = {
        t["function"]["name"]: t["function"].get("parameters") or {}
        for t in tools
        if isinstance(t, dict) and isinstance(t.get("function"), dict)
    }

    if _TAG_OPEN in text or _TAG_CLOSE in text:
        blocks = list(_TAGGED.finditer(text))
        # Every tag must belong to a well-formed block: no stray or nested tags.
        if (
            not blocks
            or text.count(_TAG_OPEN) != len(blocks)
            or text.count(_TAG_CLOSE) != len(blocks)
            or len(blocks) > MAX_RECOVERED_CALLS
        ):
            return None
        calls = [_call(m.group(1), schemas) for m in blocks]
        prose = _TAGGED.sub("", text)
        shape = "tagged"
    elif _FENCE_MARK in text:
        fences = list(_FENCE.finditer(text))
        # Exactly one fenced block, and no other fence marks left over.
        if len(fences) != 1 or text.count(_FENCE_MARK) != 2:
            return None
        calls = [_call(fences[0].group(1), schemas)]
        prose = _FENCE.sub("", text)
        shape = "fenced"
    else:
        calls = [_call(text, schemas)]
        prose = ""
        shape = "bare"

    if any(c is None for c in calls):
        return None
    return Recovered(calls=[c for c in calls if c is not None], shape=shape, prose=prose.strip())


def _call(raw: str, schemas: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    """One ``{"name", "arguments"}`` object, validated; ``None`` if anything is off."""
    raw = raw.strip()
    if not (raw.startswith("{") and raw.endswith("}")):
        return None
    try:
        obj = json.loads(raw)
    except (json.JSONDecodeError, RecursionError):
        return None
    if not isinstance(obj, dict) or set(obj) != {"name", "arguments"}:
        return None
    name, args = obj["name"], obj["arguments"]
    if not isinstance(name, str) or name not in schemas:
        return None
    if not isinstance(args, dict) or not _valid(args, schemas[name]):
        return None
    return {"name": name, "arguments": args}


_JSON_TYPES: dict[str, tuple[type, ...]] = {
    "string": (str,),
    "integer": (int,),
    "number": (int, float),
    "boolean": (bool,),
    "array": (list,),
    "object": (dict,),
    "null": (type(None),),
}


def _valid(value: Any, schema: dict[str, Any]) -> bool:
    """A strict subset of JSON Schema: type, properties, required, items, enum,
    anyOf/oneOf.

    Unknown keys in an object are refused when the schema lists its
    properties -- a model writing a call by hand is the case where a misspelt
    or invented argument should stop the call, not be dropped.
    """
    if not isinstance(schema, dict):
        return False
    if "enum" in schema and value not in schema["enum"]:
        return False
    if not _type_ok(value, schema.get("type")):
        return False
    if isinstance(value, dict) and not _object_ok(value, schema):
        return False
    items = schema.get("items")
    if (
        isinstance(value, list)
        and isinstance(items, dict)
        and not all(_valid(v, items) for v in value)
    ):
        return False
    for combo in ("anyOf", "oneOf"):
        options = schema.get(combo)
        if options is not None and not (
            isinstance(options, list) and any(_valid(value, o) for o in options)
        ):
            return False
    return True


def _type_ok(value: Any, expected: Any) -> bool:
    if expected is None:
        return True
    types = expected if isinstance(expected, list) else [expected]
    allowed: tuple[type, ...] = ()
    for t in types:
        allowed += _JSON_TYPES.get(t, ())
    if not allowed or not isinstance(value, allowed):
        return False
    # bool is an int in Python; JSON says otherwise.
    return not (isinstance(value, bool) and "boolean" not in types)


def _object_ok(value: dict[str, Any], schema: dict[str, Any]) -> bool:
    if any(k not in value for k in schema.get("required") or []):
        return False
    props = schema.get("properties")
    if not isinstance(props, dict):
        return True
    return all(key in props and _valid(item, props[key]) for key, item in value.items())
