"""A small Python and TypeScript/JS code graph, so the dev-agent sees a change's reach first.

Before a dispatch, the symbols an instruction names (backticked, snake_case,
CamelCase, Class.method) are looked up in the task's own worktree: where each
is defined, who calls it, and what it calls. That goes into the instruction,
so an agent asked to change ``track_record`` knows the callers that depend
on its return shape before it edits it, instead of finding out from a
failing test (or not at all).

Idea from FORGE's tree-sitter knowledge graph, narrowed to what this
pipeline needs: stdlib only (``ast`` for Python, line regexes for
TypeScript/JS, so that side is approximate), built fresh from the worktree each dispatch rather
than persisted, so it can never be stale. Call resolution is by name, not
scope-aware -- the same documented limitation FORGE accepts. When a name is
ambiguous, every candidate is listed rather than guessing one.
"""

from __future__ import annotations

import ast
import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from life_graph.cold_start.code_analyzer import VENDORED_DIRS

logger = logging.getLogger(__name__)

_MAX_FILES = 3000
_MAX_FILE_BYTES = 400_000
_MAX_SYMBOLS = 6
_MAX_DEFINITIONS_PER_SYMBOL = 3
_MAX_CALLERS = 8
_MAX_CALLEES = 8
_MAX_CONTEXT_CHARS = 5000

_BACKTICK_RE = re.compile(r"`([A-Za-z_][\w.]*)(?:\(\))?`")
_SNAKE_RE = re.compile(r"\b([a-z_][a-z0-9]*_[a-z0-9_]+)\b")
_CAMEL_RE = re.compile(r"\b([A-Z][a-z0-9]+[A-Z][A-Za-z0-9]*)\b")
_DOTTED_RE = re.compile(r"\b([A-Z]\w*\.[a-z_]\w*)\b")
# Words that look like code but are path/extension noise in instructions.
_IGNORE = {"tests", "test", "py", "src"}


@dataclass
class Definition:
    qualname: str
    name: str
    file: str
    line: int
    calls: list[str] = field(default_factory=list)


@dataclass
class CallSite:
    callee: str
    caller: str
    file: str
    line: int


@dataclass
class CodeGraph:
    definitions: dict[str, list[Definition]] = field(default_factory=dict)
    calls: dict[str, list[CallSite]] = field(default_factory=dict)

    def find(self, symbol: str) -> list[Definition]:
        """Definitions matching a simple name or a ``Class.method`` qualname."""
        name = symbol.rsplit(".", 1)[-1]
        candidates = self.definitions.get(name, [])
        if "." in symbol:
            qualified = [d for d in candidates if d.qualname.endswith(symbol)]
            return qualified or candidates
        return candidates


def _callee_name(node: ast.Call) -> str | None:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


class _Visitor(ast.NodeVisitor):
    def __init__(self, graph: CodeGraph, file: str, module: str) -> None:
        self.graph = graph
        self.file = file
        self.stack: list[str] = [module]
        self.current: list[Definition] = []

    def _define(self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) -> None:
        qualname = ".".join([*self.stack, node.name])
        definition = Definition(qualname, node.name, self.file, node.lineno)
        self.graph.definitions.setdefault(node.name, []).append(definition)
        self.stack.append(node.name)
        self.current.append(definition)
        self.generic_visit(node)
        self.current.pop()
        self.stack.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._define(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._define(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._define(node)

    def visit_Call(self, node: ast.Call) -> None:
        name = _callee_name(node)
        if name:
            caller = self.current[-1].qualname if self.current else self.stack[0]
            self.graph.calls.setdefault(name, []).append(
                CallSite(name, caller, self.file, node.lineno)
            )
            if self.current and name not in self.current[-1].calls:
                self.current[-1].calls.append(name)
        self.generic_visit(node)


def _python_files(root: Path) -> list[Path]:
    """Python files under *root*, pruning vendored/dot dirs DURING the walk.

    Filtering after a full ``rglob`` still walks every file in
    ``node_modules`` and ``.venv`` first -- on a DrvFs-mounted checkout that
    alone took most of a minute for a repo with ~700 Python files.
    """
    out: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d
            for d in dirnames
            if d not in VENDORED_DIRS and not d.startswith(".") and not d.endswith(".egg-info")
        )
        out.extend(Path(dirpath) / f for f in sorted(filenames) if f.endswith(".py"))
        if len(out) >= _MAX_FILES:
            logger.info("code graph: stopped at %d files", _MAX_FILES)
            return out[:_MAX_FILES]
    return out


# ── TypeScript / JavaScript (line-based, no parser) ──────────────

_TS_JS_EXTS = (".ts", ".tsx", ".js", ".jsx")
_TS_SKIP_DIRS = VENDORED_DIRS | {"coverage"}
#: Longer lines are minified or generated; skipping them also bounds the regexes.
_MAX_TS_LINE_CHARS = 1000
_TS_DEF_RE = re.compile(
    r"\s*(?:export\s+)?(?:default\s+)?(?:declare\s+)?(?:"
    r"(?:async\s+)?function\b\s*\*?\s*([A-Za-z_$][\w$]*)\s*(?=[<(])"
    r"|(?:abstract\s+)?class\s+([A-Za-z_$][\w$]*)"
    r"|(?:interface|type)\s+([A-Za-z_$][\w$]*)(?=\s*(?:[<={]|extends\b|$))"
    # const name[: Type] = (...) => / x => / function / memo(...) / forwardRef(...);
    # an arrow whose parameters continue on the next line ends in "(", "({" or "([".
    r"|(?:const|let)\s+([A-Za-z_$][\w$]*)\s*(?::(?:[^=]|=>)+)?=\s*(?:async\b\s*)?"
    r"(?:(?:<[^>]*>\s*)?\((?=.*=>|[\s{\[]*$)|[A-Za-z_$][\w$]*\s*=>|function\b"
    r"|(?=(?:React\.)?(?:memo|forwardRef)\b))"
    r")"
)
_TS_CALL_RE = re.compile(r"(?<![\w$])([A-Za-z_$][\w$]*)\s*\(")
#: ``<Button`` renders (calls) a component; ``Array<Button`` is only a type.
_TS_JSX_RE = re.compile(r"(?<![\w$])<([A-Z][\w$]*)")
_TS_KEYWORDS = frozenset(
    [
        "if",
        "for",
        "while",
        "switch",
        "catch",
        "function",
        "return",
        "new",
        "typeof",
        "await",
        "async",
        "import",
        "from",
        "export",
        "super",
        "require",
        "console",
        "Promise",
        "Array",
        "Object",
        "String",
        "Number",
        "Boolean",
        "Map",
        "Set",
        "Error",
    ]
)


def _ts_js_files(root: Path) -> list[Path]:
    """TypeScript/JS sources under *root*, pruned during the walk like :func:`_python_files`."""
    out: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in _TS_SKIP_DIRS and not d.startswith(".")
        )
        for f in sorted(filenames):
            if f.endswith(_TS_JS_EXTS) and not f.endswith((".d.ts", ".min.js")):
                out.append(Path(dirpath) / f)
        if len(out) >= _MAX_FILES:
            logger.info("code graph: stopped at %d TypeScript/JS files", _MAX_FILES)
            return out[:_MAX_FILES]
    return out


def _index_ts_js(graph: CodeGraph, file: str, module: str, text: str) -> None:
    """Definitions and calls by line. Scope comes from indentation: a definition
    ends at the next statement indented no deeper than it. Class methods are not
    definitions of their own; their calls belong to the class."""
    scope: list[tuple[int, Definition]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        code = line.lstrip()
        if not code or len(line) > _MAX_TS_LINE_CHARS or code.startswith(("//", "/*", "*")):
            continue
        indent = len(line) - len(code)
        if code[0] not in "})]>{":  # a closing line still belongs to its definition
            while scope and indent <= scope[-1][0]:
                scope.pop()
        start = 0
        if m := _TS_DEF_RE.match(line):
            name = next(g for g in m.groups() if g)
            parent = scope[-1][1].qualname if scope else module
            definition = Definition(f"{parent}.{name}", name, file, lineno)
            graph.definitions.setdefault(name, []).append(definition)
            scope.append((indent, definition))
            start = m.end()
        current = scope[-1][1] if scope else None
        caller = current.qualname if current else module
        for regex in (_TS_CALL_RE, _TS_JSX_RE):
            for call in regex.finditer(line, start):
                callee = call.group(1)
                if callee in _TS_KEYWORDS:
                    continue
                graph.calls.setdefault(callee, []).append(CallSite(callee, caller, file, lineno))
                if current and callee not in current.calls:
                    current.calls.append(callee)


def build_graph(root: Path) -> CodeGraph:
    """Index Python and TypeScript/JS files under *root* (vendored dirs skipped)."""
    graph = CodeGraph()
    for path in _python_files(root):
        rel = path.relative_to(root)
        try:
            if path.stat().st_size > _MAX_FILE_BYTES:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except (OSError, SyntaxError, ValueError):
            continue
        module = ".".join(rel.with_suffix("").parts)
        _Visitor(graph, rel.as_posix(), module).visit(tree)
    for path in _ts_js_files(root):
        rel = path.relative_to(root)
        try:
            if path.stat().st_size > _MAX_FILE_BYTES:
                continue
            src = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        module = ".".join(rel.with_suffix("").parts)
        _index_ts_js(graph, rel.as_posix(), module, src)
    return graph


def mentioned_symbols(instruction: str) -> list[str]:
    """Code-looking identifiers in an instruction, most explicit first."""
    found: list[str] = []
    for regex in (_BACKTICK_RE, _DOTTED_RE, _CAMEL_RE, _SNAKE_RE):
        for match in regex.finditer(instruction or ""):
            token = match.group(1).strip(".")
            if token and token.lower() not in _IGNORE and token not in found:
                found.append(token)
    return found


def _is_test_file(file: str) -> bool:
    parts = file.split("/")
    name = parts[-1]
    return (
        parts[0] == "tests"
        or "__tests__" in parts
        or name.startswith("test_")
        or name == "conftest.py"
        or ".test." in name
        or ".spec." in name
    )


def _is_python(file: str) -> bool:
    return file.endswith(".py")


def _defined_outside_tests(graph: CodeGraph, name: str, python: bool) -> bool:
    """Whether real code in the same language defines *name*."""
    return any(
        not _is_test_file(d.file) and _is_python(d.file) == python
        for d in graph.definitions.get(name, [])
    )


def _callers(graph: CodeGraph, definitions: list[Definition]) -> list[CallSite]:
    """One row per calling function in the definitions' language(s), real code before tests."""
    own = {d.qualname for d in definitions}
    languages = {_is_python(d.file) for d in definitions}
    seen: set[str] = set()
    rows: list[CallSite] = []
    for site in graph.calls.get(definitions[0].name, []):
        if site.caller in own or site.caller in seen or _is_python(site.file) not in languages:
            continue
        seen.add(site.caller)
        rows.append(site)
    return sorted(rows, key=lambda s: _is_test_file(s.file))


def context_for(graph: CodeGraph, instruction: str) -> str:
    """The definitions, callers and callees of symbols the instruction names."""
    blocks: list[str] = []
    for symbol in mentioned_symbols(instruction):
        definitions = graph.find(symbol)
        if not definitions:
            continue
        lines = [f"### `{symbol}`"]
        if len(definitions) > 1:
            lines.append(
                f"{len(definitions)} definitions share this name (calls resolved by name):"
            )
        for d in definitions[:_MAX_DEFINITIONS_PER_SYMBOL]:
            lines.append(f"- defined: `{d.qualname}` at {d.file}:{d.line}")
            # Only callees defined in real code: a method name that resolves
            # only to a test fake (execute, scalar_one_or_none) is noise.
            python = _is_python(d.file)
            callees = [
                c for c in d.calls if c != d.name and _defined_outside_tests(graph, c, python)
            ]
            if callees:
                lines.append(f"  - calls: {', '.join(f'`{c}`' for c in callees[:_MAX_CALLEES])}")
        callers = _callers(graph, definitions)
        if callers:
            lines.append(f"- called from ({len(callers)}):")
            lines.extend(f"  - `{c.caller}` at {c.file}:{c.line}" for c in callers[:_MAX_CALLERS])
            if len(callers) > _MAX_CALLERS:
                lines.append(f"  - ... and {len(callers) - _MAX_CALLERS} more")
        else:
            lines.append("- no callers found in this project")
        blocks.append("\n".join(lines))
        if len(blocks) >= _MAX_SYMBOLS:
            break
    text = "\n\n".join(blocks)
    return text[:_MAX_CONTEXT_CHARS]
