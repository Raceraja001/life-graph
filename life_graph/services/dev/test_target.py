"""The real code behind a "write tests for X" task (stdlib ``ast``, no model).

On 2026-11-29 the queue held 61 nightly test tasks whose checks failed twice,
most of them tests a local model wrote against functions it never read:
invented names, invented fixtures, imports from modules that do not exist.
For a task that targets a function, class, module or file, this builds what
the agent should have looked at first, from the task's own worktree:

* the target's actual source and signature, and the import line for it;
* the module-level names it uses from its own file -- constants as assigned,
  private helpers' source, public ones' signatures (2026-12-04: triage asked the
  owner for "the definitions of the module-level constants" it was never shown);
* the names of the pytest fixtures the project's ``conftest.py`` files define;
* one existing sibling test file, as a style example.

The dispatcher appends it to the instruction (``drivers/dispatcher.py``, Step
4a) within a character budget; the ladder uses :func:`is_test_task` to start
the task on a stronger local model (``drivers/ladder_steps.py``). Everything
comes from the project's own files, never from memories, so it is the same
for every driver (privacy rules unchanged: claude_code and cloud still get no
memories). Best-effort: anything it cannot find is left out.
"""

from __future__ import annotations

import ast
import logging
import re
from dataclasses import dataclass
from pathlib import Path

from life_graph.services.dev.code_graph import _python_files, build_graph

logger = logging.getLogger(__name__)

#: The whole block never exceeds this many characters (the caller may ask less).
MAX_CONTEXT_CHARS = 6000
_MAX_SOURCE_CHARS = 2500
_MAX_FIXTURE_CHARS = 900
_MAX_SIBLING_CHARS = 1800
_MAX_NEARBY_CHARS = 1800
_MAX_NEARBY_ITEM_CHARS = 600
_MAX_MODULE_SIGNATURES = 25
_MAX_FIXTURES_PER_FILE = 30
_MAX_CONFTESTS = 6
_MAX_FILE_BYTES = 400_000
#: Below this many characters of room the block is not worth adding.
MIN_USEFUL_CHARS = 600

# First line of a test-writing task: "Write unit tests, in a new file ..., for
# `x` in y.py", "Add unit tests for ...", "Add tests for x in y.py",
# "tests for x (services/....py)" (the night-shift report's short title).
_TEST_TASK = re.compile(
    r"^\s*(?:please\s+)?(?:add|write|create|generate)\b[^\n.]{0,60}?\btests?\b"
    r"|^\s*(?:unit\s+|regression\s+)?tests?\s+for\b",
    re.IGNORECASE,
)
_BACKTICK = re.compile(r"`([A-Za-z_][\w.]*)(?:\(\))?`")
# "tests for name", "tests ... for name" (the name before " in "/" (" or the end).
_FOR_NAME = re.compile(r"\btests?\b[^\n`]*?\bfor\s+([A-Za-z_][\w.]*)(?![\w/])", re.IGNORECASE)
_PY_PATH = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)*[\w.-]+\.py)\b")
_NEW_TEST_FILE = re.compile(r"\bnew file\s+`?((?:[\w.-]+/)*test_[\w.-]+\.py)")
_NOT_A_NAME = frozenset({"the", "a", "an", "this", "that", "it", "every", "all", "each", "new"})


@dataclass(frozen=True)
class TestTarget:
    """What a test task is about: a symbol, a file, or both; where its tests go."""

    __test__ = False  # not a pytest class, despite the name

    symbol: str | None
    path: str | None
    test_file: str | None = None


def _first_line(text: str | None) -> str:
    stripped = (text or "").strip()
    return stripped.splitlines()[0] if stripped else ""


def is_test_task(instruction: str | None) -> bool:
    """Whether the instruction asks for tests to be written (its first line)."""
    return bool(_TEST_TASK.search(_first_line(instruction)))


def _is_test_path(path: str) -> bool:
    parts = path.split("/")
    return parts[0] == "tests" or parts[-1].startswith("test_") or parts[-1] == "conftest.py"


def parse_target(instruction: str | None) -> TestTarget | None:
    """The target of a test-writing task, or None when it is not one (or names nothing)."""
    if not is_test_task(instruction):
        return None
    text = instruction or ""
    head = _first_line(text)
    symbol = None
    for m in _BACKTICK.finditer(head):
        token = m.group(1).strip(".")
        if not token.endswith(".py"):
            symbol = token
            break
    if symbol is None:
        m = _FOR_NAME.search(head)
        if m:
            token = m.group(1).strip(".")
            if token.lower() not in _NOT_A_NAME and not token.endswith(".py"):
                symbol = token
    path = next((p for p in _PY_PATH.findall(text) if not _is_test_path(p)), None)
    new_file = _NEW_TEST_FILE.search(text)
    if symbol is None and path is None:
        return None
    return TestTarget(symbol, path, new_file.group(1) if new_file else None)


# ── Finding the code ─────────────────────────────────────────────


def _read(path: Path) -> str | None:
    try:
        if not path.is_file() or path.stat().st_size > _MAX_FILE_BYTES:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _inside(root: Path, path: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except (OSError, ValueError):
        return False
    return True


def resolve_path(root: Path, path: str | None) -> str | None:
    """*path* relative to *root*: as given, or the one file ending with it
    (``services/finance/money.py`` -> ``life_graph/services/finance/money.py``)."""
    if not path:
        return None
    clean = path.strip("`'\"").removeprefix("./")
    direct = root / clean
    if _inside(root, direct) and direct.is_file():
        return clean
    suffix = "/" + clean
    matches = [
        p.relative_to(root).as_posix() for p in _python_files(root) if p.as_posix().endswith(suffix)
    ]
    real = [m for m in matches if not _is_test_path(m)]
    return real[0] if len(real) == 1 else None


def _locate(root: Path, symbol: str) -> str | None:
    """The one non-test Python file defining *symbol*, via the code graph."""
    graph = build_graph(root)
    files = sorted(
        {d.file for d in graph.find(symbol) if d.file.endswith(".py") and not _is_test_path(d.file)}
    )
    return files[0] if len(files) == 1 else None


_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def _child(body: list[ast.stmt], name: str) -> ast.stmt | None:
    return next((n for n in body if isinstance(n, _DEFS) and n.name == name), None)


def find_node(tree: ast.Module, symbol: str) -> tuple[ast.stmt | None, str | None]:
    """The def/class *symbol* names (``name``, ``Class.method``, ``module.name``)
    and the class that holds it when it is a method."""
    parts = symbol.split(".")
    name = parts[-1]
    if len(parts) >= 2:
        owner = _child(tree.body, parts[-2])
        if isinstance(owner, ast.ClassDef):
            method = _child(owner.body, name)
            if method is not None:
                return method, owner.name
    found = _child(tree.body, name)
    if found is not None:
        return found, None
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            method = _child(n.body, name)
            if method is not None:
                return method, n.name
    return None, None


def signature(node: ast.AST) -> str:
    """``async def name(args) -> ret`` / ``class Name(bases)``, without the body."""
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
        prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
        returns = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        return f"{prefix} {node.name}({ast.unparse(node.args)}){returns}"
    if isinstance(node, ast.ClassDef):
        bases = ", ".join(ast.unparse(b) for b in [*node.bases, *node.keywords])
        return f"class {node.name}({bases})" if bases else f"class {node.name}"
    return ""


def _source_of(text: str, node: ast.AST) -> str:
    lines = text.splitlines()
    decorators = getattr(node, "decorator_list", None) or []
    start = min([getattr(node, "lineno", 1), *(d.lineno for d in decorators)])
    end = getattr(node, "end_lineno", None) or start
    return "\n".join(lines[start - 1 : end])


def _top_level_names(tree: ast.Module) -> dict[str, ast.stmt]:
    """Module-level defs, classes and assignments by name (the last one wins)."""
    out: dict[str, ast.stmt] = {}
    for n in tree.body:
        if isinstance(n, _DEFS):
            out[n.name] = n
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for name in ast.walk(t):
                    if isinstance(name, ast.Name):
                        out[name.id] = n
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            out[n.target.id] = n
        elif isinstance(n, ast.ImportFrom):
            for alias in n.names:
                out.setdefault(alias.asname or alias.name, n)
    return out


def used_names(node: ast.AST) -> list[str]:
    """Every bare name *node* reads, in first-use order."""
    seen: dict[str, None] = {}
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            seen.setdefault(n.id, None)
    return list(seen)


def nearby_definitions(
    text: str, tree: ast.Module, node: ast.AST, limit: int = _MAX_NEARBY_CHARS
) -> str:
    """The module-level names *node* uses, as this file defines them.

    A constant or other assignment: its statement. An imported name: its
    ``from ... import`` line (only the names used). A private helper (``_x``):
    its source. A public function or class: its signature (it can be imported
    and read on its own). One level deep, then what those helpers use that is a
    plain assignment (a regex, a table). "" when it uses none or *limit* is too small.
    """
    if limit < 200:
        return ""
    defs = _top_level_names(tree)
    own = getattr(node, "name", None)
    order = [n for n in used_names(node) if n in defs and n != own]
    for name in list(order):
        helper = defs[name]
        private_def = isinstance(helper, ast.FunctionDef | ast.AsyncFunctionDef) and name[0] == "_"
        if private_def or isinstance(helper, ast.Assign | ast.AnnAssign):
            for inner in used_names(helper):
                target = defs.get(inner)
                if (
                    inner not in order
                    and inner != own
                    and isinstance(target, ast.Assign | ast.AnnAssign | ast.ImportFrom)
                ):
                    order.append(inner)
    parts: list[str] = []
    shown: set[int] = set()
    used = 0
    for name in order:
        stmt = defs[name]
        if id(stmt) in shown:
            continue
        shown.add(id(stmt))
        if isinstance(stmt, _DEFS) and not name.startswith("_"):
            piece = signature(stmt)
        elif isinstance(stmt, ast.ImportFrom):
            used_here = [a for a in stmt.names if (a.asname or a.name) in order]
            piece = ast.unparse(
                ast.ImportFrom(module=stmt.module, names=used_here, level=stmt.level)
            )
        else:
            piece = _clip(_source_of(text, stmt), _MAX_NEARBY_ITEM_CHARS)
        if used + len(piece) + 1 > limit:
            parts.append("# ... (more names left out)")
            break
        parts.append(piece)
        used += len(piece) + 1
    return "\n".join(parts)


def _clip(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit("\n", 1)[0]
    return f"{cut}\n# ... (truncated)"


def module_path(rel: str) -> str:
    """``life_graph/services/x.py`` -> ``life_graph.services.x`` (``src/`` dropped)."""
    parts = list(Path(rel).with_suffix("").parts)
    if parts and parts[0] == "src":
        parts = parts[1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _test_dir(root: Path, target: TestTarget) -> str:
    if target.test_file and "/" in target.test_file:
        return target.test_file.rsplit("/", 1)[0]
    for candidate in ("tests/unit", "tests"):
        if (root / candidate).is_dir():
            return candidate
    return "tests"


def fixtures(root: Path, test_dir: str) -> list[tuple[str, list[str]]]:
    """``(conftest path, fixture names)`` for every conftest a test in *test_dir* sees."""
    dirs = [""]
    parts = [p for p in test_dir.split("/") if p]
    dirs += ["/".join(parts[: i + 1]) for i in range(len(parts))]
    out: list[tuple[str, list[str]]] = []
    for d in dirs[: _MAX_CONFTESTS + 1]:
        rel = f"{d}/conftest.py" if d else "conftest.py"
        text = _read(root / rel)
        if text is None:
            continue
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError):
            continue
        names = []
        for n in tree.body:
            if not isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            if any("fixture" in ast.unparse(dec) for dec in n.decorator_list):
                names.append(n.name)
        if names:
            out.append((rel, names[:_MAX_FIXTURES_PER_FILE]))
    return out


def sibling_test(root: Path, test_dir: str, rel: str | None, symbol: str | None) -> str | None:
    """One existing test file to copy the style of: one about the same module
    first, else one importing from the same package, else a mid-sized one."""
    base = root / test_dir
    if not base.is_dir():
        return None
    files = sorted(p for p in base.glob("test_*.py") if p.is_file())
    if not files:
        return None
    stem = Path(rel).stem if rel else (symbol or "").split(".")[-1]
    if stem:
        named = [p for p in files if stem in p.stem]
        if named:
            return named[0].relative_to(root).as_posix()
    if rel:
        package = module_path(rel).rsplit(".", 1)[0]
        for p in files:
            text = _read(p) or ""
            if f"from {package}" in text or f"import {package}" in text:
                return p.relative_to(root).as_posix()
    sized = [p for p in files if 800 <= p.stat().st_size <= 6000]
    pick = sized[0] if sized else files[0]
    return pick.relative_to(root).as_posix()


# ── The block ─────────────────────────────────────────────────────


def _target_lines(
    text: str, tree: ast.Module, node: ast.stmt, owner: str | None, rel: str, budget: int
) -> list[str]:
    """The target's place, import line, signature, source and the names it uses."""
    name = getattr(node, "name", "")
    where = f"{owner}.{name}" if owner else name
    lines = [
        f"Target: `{where}` in {rel} (line {getattr(node, 'lineno', '?')})",
        f"Import it as: from {module_path(rel)} import {owner or name}",
        f"Signature: {signature(node)}",
        "Source (as it is in this worktree):",
        f"```python\n{_clip(_source_of(text, node), min(_MAX_SOURCE_CHARS, budget // 2))}\n```",
    ]
    room = min(_MAX_NEARBY_CHARS, budget - len("\n".join(lines)) - 900)
    nearby = nearby_definitions(text, tree, node, room)
    if nearby:
        lines.append(f"Module-level names it uses, as {rel} defines them:")
        lines.append(f"```python\n{nearby}\n```")
    return lines


def build_context(root: Path, instruction: str, budget: int = MAX_CONTEXT_CHARS) -> str:
    """The test-target block for *instruction* in the worktree *root*; "" when
    it is not a test task, names nothing that exists, or *budget* is too small."""
    budget = min(budget, MAX_CONTEXT_CHARS)
    if budget < MIN_USEFUL_CHARS:
        return ""
    target = parse_target(instruction)
    if target is None:
        return ""
    rel = resolve_path(root, target.path)
    if rel is None and target.symbol:
        rel = _locate(root, target.symbol)
    if rel is None:
        return ""
    text = _read(root / rel)
    if text is None:
        return ""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return ""

    lines: list[str] = []
    module = module_path(rel)
    node, owner = find_node(tree, target.symbol) if target.symbol else (None, None)
    if node is not None:
        lines.extend(_target_lines(text, tree, node, owner, rel, budget))
    else:
        if target.symbol:
            lines.append(f"`{target.symbol}` is not defined at the top of {rel}; check the name.")
        lines.append(f"Target module: {rel} (import from {module})")
        sigs = [
            signature(n)
            for n in tree.body
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
            and not n.name.startswith("_")
        ]
        if sigs:
            lines.append("Its public definitions:")
            lines.extend(f"- {s}" for s in sigs[:_MAX_MODULE_SIGNATURES])

    test_dir = _test_dir(root, target)
    found = fixtures(root, test_dir)
    if found:
        block = ["Existing pytest fixtures (use these; do not invent others):"]
        block += [f"- {path}: {', '.join(names)}" for path, names in found]
        lines.append(_clip("\n".join(block), _MAX_FIXTURE_CHARS))
    else:
        lines.append("No conftest.py fixtures apply here: build what the test needs in the test.")

    head = "\n".join(lines)
    room = budget - len(head) - 200
    sibling = sibling_test(root, test_dir, rel, target.symbol)
    if sibling and room > 400:
        body = _read(root / sibling) or ""
        if body.strip():
            limit = min(_MAX_SIBLING_CHARS, room)
            head += (
                f"\nStyle example (an existing test file, {sibling}):\n"
                f"```python\n{_clip(body, limit)}\n```"
            )
    return head[:budget]
