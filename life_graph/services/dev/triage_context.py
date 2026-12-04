"""Repository code for the triage gate: what it reads instead of asking the owner.

2026-12-04 morning review: triage runs on the shared local model as JSON only,
with no tools, and parked four tasks with questions such as "Can you provide the
full source code for life_graph/services/dev/ui_target.py ...?" or "the
definitions of the module-level constants". That is code in the task's own
worktree, not something only the owner knows. Two parts (stdlib ``ast`` and
plain file reads, no model):

* :func:`task_context` -- the code the task is about, put in the first prompt:
  for a "write tests for X" task the test-target block (services/dev/test_target.py,
  with the module-level names X uses) unless the instruction already carries it;
  for a task that points at ``path (around line N)`` (a TODO) those lines; for a
  task naming `symbol` in ``path`` that symbol's source and the names it uses.
* :func:`asks_for_code` / :func:`lookup` -- the guard. When a parking verdict's
  question asks for code, definitions or files, the names and paths it mentions
  are looked up in the worktree; what exists is attached and triage runs once
  more (services/dev/triage.py ``_decide``). Only intent reaches the owner.

Paths resolve inside the worktree only. Best-effort: anything not found is left out.
"""

from __future__ import annotations

import ast
import logging
import re
from typing import TYPE_CHECKING

from life_graph.services.dev import test_target as tt

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)

#: The first prompt's code block, and the guard's attachment, at most this long.
MAX_CONTEXT_CHARS = 5000
MAX_LOOKUP_CHARS = 5000
_EXCERPT_RADIUS = 15
_MAX_FILE_OUTLINE = 40
_MAX_NAMES = 12

#: The marker the dispatcher puts before its test-target block (drivers/dispatcher.py).
TEST_TARGET_MARKER = "--- TEST TARGET"

_AROUND_LINE = re.compile(
    r"(?<![\w/.-])((?:[\w.-]+/)*[\w.-]+\.\w+)\s*\(\s*(?:around\s+)?line\s+(\d+)", re.IGNORECASE
)
_CODE_PATH = re.compile(
    r"(?<![\w/.-])((?:[\w.@-]+/)*[\w.-]+\.(?:py|pyi|ts|tsx|js|jsx|mjs|cjs|go|rs|toml|ya?ml|json))\b"
)
#: A question that asks to be shown code rather than told what is wanted.
_ASKS_CODE = re.compile(
    r"\b(?:source(?:\s+code)?|full\s+(?:file|code|source|content|contents|module)|"
    r"definitions?|defined|implementation|implemented|contents?\s+of|file\s+contents?|"
    r"(?:the\s+)?code\s+(?:of|for)|paste|module[- ]level|constants?|helpers?|"
    r"signatures?|(?:provide|share|show)\s+(?:me\s+)?(?:the\s+)?"
    r"(?:code|file|function|class|module|method|regex|regexes|patterns?))\b",
    re.IGNORECASE,
)
_BACKTICK = re.compile(r"`([^`\n]{1,120})`")
_IDENT = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)?)\b")
_STOP = frozenset(
    {
        "the", "and", "for", "can", "you", "provide", "full", "source", "code", "including",
        "private", "helpers", "regex", "definitions", "module", "level", "constants", "file",
        "content", "contents", "function", "class", "method", "expected", "structure", "used",
        "tests", "test", "objects", "specifically", "should", "what", "which", "where", "this",
        "that", "with", "from", "into", "paste", "describe", "logic", "confirm", "assume",
        "standard", "implementations", "these", "those", "their", "values", "value", "item",
        "items", "None", "True", "False", "self", "cls",
    }
)  # fmt: skip


def _ident_like(token: str) -> bool:
    """A token that looks like a code name rather than an English word."""
    if token in _STOP or len(token) < 3:
        return False
    return (
        "_" in token
        or "." in token
        or token.isupper()
        or bool(re.match(r"[A-Z][a-z0-9]+[A-Z]", token))  # CamelCase
    )


def names_in(text: str) -> list[str]:
    """Code names a question mentions: backticked tokens first, then identifier-like words."""
    out: dict[str, None] = {}
    for m in _BACKTICK.finditer(text or ""):
        token = m.group(1).strip().removesuffix("()")
        if _CODE_PATH.fullmatch(token):
            continue
        for part in re.split(r"[\s,]+", token):
            part = part.strip("().,:;")
            if re.fullmatch(r"[A-Za-z_][\w.]*", part) and part not in _STOP:
                out.setdefault(part, None)
    for m in _IDENT.finditer(_CODE_PATH.sub(" ", text or "")):
        token = m.group(1)
        if _ident_like(token):
            out.setdefault(token, None)
    return list(out)[:_MAX_NAMES]


def paths_in(text: str) -> list[str]:
    return list(dict.fromkeys(m.group(1) for m in _CODE_PATH.finditer(text or "")))


def asks_for_code(text: str | None) -> bool:
    """Whether a triage question/reason asks to be shown code, definitions or files."""
    return bool(_ASKS_CODE.search(text or ""))


def _resolve(root: Path, path: str) -> str | None:
    clean = path.strip("`'\"").removeprefix("./")
    direct = root / clean
    if tt._inside(root, direct) and direct.is_file():
        return clean
    if clean.endswith(".py"):
        return tt.resolve_path(root, clean)
    return None


def _excerpt(root: Path, rel: str, line: int, radius: int = _EXCERPT_RADIUS) -> str:
    text = tt._read(root / rel)
    if text is None:
        return ""
    lines = text.splitlines()
    lo, hi = max(1, line - radius), min(len(lines), line + radius)
    body = "\n".join(f"{n:>5}: {lines[n - 1]}" for n in range(lo, hi + 1))
    return f"{rel}, lines {lo}-{hi}:\n```\n{body}\n```"


def _parsed(root: Path, rel: str) -> tuple[str, ast.Module] | None:
    if not rel.endswith(".py"):
        return None
    text = tt._read(root / rel)
    if text is None:
        return None
    try:
        return text, ast.parse(text)
    except (SyntaxError, ValueError):
        return None


def _symbol_block(root: Path, rel: str, symbol: str, budget: int) -> str:
    """*symbol*'s source in *rel* and the module-level names it uses ("" if absent)."""
    parsed = _parsed(root, rel)
    if parsed is None:
        return ""
    text, tree = parsed
    defs = tt._top_level_names(tree)
    node, owner = tt.find_node(tree, symbol)
    if node is None:
        stmt = defs.get(symbol.split(".")[-1])
        if stmt is None:
            return ""
        return f"{rel}: `{symbol}`\n```python\n{tt._clip(tt._source_of(text, stmt), budget)}\n```"
    where = f"{owner}.{node.name}" if owner else node.name  # type: ignore[attr-defined]
    source = tt._clip(tt._source_of(text, node), max(budget * 2 // 3, 300))
    out = f"{rel}: `{where}` (line {getattr(node, 'lineno', '?')})\n```python\n{source}\n```"
    nearby = tt.nearby_definitions(text, tree, node, budget - len(out) - 80)
    if nearby:
        out += f"\nModule-level names it uses, as {rel} defines them:\n```python\n{nearby}\n```"
    return out


def _outline(root: Path, rel: str, budget: int) -> str:
    """A file the question asked for: whole when it fits, else its top-level outline."""
    text = tt._read(root / rel)
    if text is None:
        return ""
    if len(text) + 40 <= budget:
        return f"{rel} (whole file):\n```\n{text}\n```"
    parsed = _parsed(root, rel)
    if parsed is None:
        return f"{rel} (start of the file):\n```\n{tt._clip(text, budget - 60)}\n```"
    text, tree = parsed
    items = []
    for n in tree.body[: _MAX_FILE_OUTLINE * 2]:
        if isinstance(n, tt._DEFS):
            items.append(tt.signature(n))
        elif isinstance(n, ast.Assign | ast.AnnAssign):
            items.append(tt._clip(tt._source_of(text, n), 300))
    return (
        f"{rel} (outline: its constants and signatures):\n```python\n"
        + tt._clip("\n".join(items[:_MAX_FILE_OUTLINE]), budget - 120)
        + "\n```"
    )


def task_context(
    root: Path, instruction: str, already: str = "", budget: int = MAX_CONTEXT_CHARS
) -> str:
    """The code a task is about, for triage's first prompt ("" when nothing is found).

    *already* is the instruction as the dispatcher built it: a test-target block
    it carries is not repeated.
    """
    try:
        if tt.is_test_task(instruction):
            if TEST_TARGET_MARKER in (already or ""):
                return ""
            return tt.build_context(root, instruction, budget)
        blocks: list[str] = []
        for m in _AROUND_LINE.finditer(instruction or ""):
            rel = _resolve(root, m.group(1))
            if rel:
                blocks.append(_excerpt(root, rel, int(m.group(2))))
            if blocks:
                break
        if not blocks:
            target = _named_target(root, instruction)
            if target:
                blocks.append(_symbol_block(root, target[0], target[1], budget))
        return "\n\n".join(b for b in blocks if b)[:budget]
    except Exception:  # noqa: BLE001 - best-effort: triage runs without it
        logger.warning("triage: could not build the task's code context", exc_info=True)
        return ""


def _named_target(root: Path, instruction: str) -> tuple[str, str] | None:
    first = (instruction or "").strip().splitlines()[0] if (instruction or "").strip() else ""
    rel = next((r for p in paths_in(first) if (r := _resolve(root, p))), None)
    if rel is None:
        return None
    for m in _BACKTICK.finditer(first):
        token = m.group(1).strip().removesuffix("()")
        if re.fullmatch(r"[A-Za-z_][\w.]*", token) and not _CODE_PATH.fullmatch(token):
            return rel, token
    return None


def lookup(root: Path, instruction: str, asked: str, budget: int = MAX_LOOKUP_CHARS) -> str:
    """What the question *asked* for that exists in the worktree, as code blocks.

    Files it names (or, when it names none, the files the instruction names)
    are searched for each code name it mentions; a name defined in none of
    them is located through the code graph. A file asked for by path with no
    name found in it comes whole, or as its outline. "" when nothing exists.
    """
    try:
        return _lookup(root, instruction, asked, budget)
    except Exception:  # noqa: BLE001 - best-effort: the question then stands
        logger.warning("triage: code lookup failed", exc_info=True)
        return ""


def _lookup(root: Path, instruction: str, asked: str, budget: int) -> str:
    asked_files = [r for p in paths_in(asked) if (r := _resolve(root, p))]
    task_files = [r for p in paths_in(instruction) if (r := _resolve(root, p))]
    files = list(dict.fromkeys([*asked_files, *task_files]))
    blocks: list[str] = []
    used = 0
    hit_files: set[str] = set()
    for name in names_in(asked):
        if used >= budget - 200:
            break
        room = min(1800, budget - used)
        block = ""
        for rel in files:
            block = _symbol_block(root, rel, name, room)
            if block:
                hit_files.add(rel)
                break
        if not block and "." not in name:
            located = tt._locate(root, name) if (name.startswith("_") or "_" in name) else None
            if located:
                block = _symbol_block(root, located, name, room)
        if block and block not in blocks:
            blocks.append(block)
            used += len(block) + 2
    for rel in asked_files:
        if rel in hit_files or used >= budget - 200:
            continue
        block = _outline(root, rel, budget - used)
        if block:
            blocks.append(block)
            used += len(block) + 2
    return "\n\n".join(blocks)[:budget]
