"""Is removed code still there? A duplicate function replaced by an import of the other copy.

docs/specs/hands-free-projects.md, AC-12. ``hands_free`` sends a change that removes code
with nothing in its place to the owner. That is not needed when the very same function is in
another file of the same change and is now imported from there. Reads only the diff and is
strict on purpose: whatever it does not fully understand counts as gone, so the owner looks.
"""

from __future__ import annotations

import ast
import posixpath
import re
import symtable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from life_graph.services.dev.file_kinds import is_test_path

if TYPE_CHECKING:
    from collections.abc import Iterator

MAX_LINES, MAX_LENGTH = 60, 300
_TS = (".ts", ".tsx")

_TS_HEAD = re.compile(r"function (\w+)\(([^()=]*)\)(?:: [\w\[\] |]+)? \{$")
_TS_TOKEN = re.compile(
    r"""(?P<space>\s+)|(?P<comment>//.*)|(?P<string>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')"""
    r"""|(?P<template>`[^`]*`)|(?P<number>\d[\w.]*)|(?P<name>[A-Za-z_$][\w$]*)"""
    r"""|(?P<other>\.\.\.|=>|[{}()\[\];,.<>=!?:+\-*%&|/])"""
)
_TS_REGEX = re.compile(r"/(?![/*])(?:\\.|\[(?:\\.|[^\]\\])*\]|[^/\\\[])+/[a-z]*")
_TS_WORDS = frozenset(
    [
        "return",
        "if",
        "else",
        "const",
        "let",
        "true",
        "false",
        "null",
        "undefined",
        "string",
        "number",
        "boolean",
        "Math",
        "String",
        "Number",
        "Array",
        "Object",
        "JSON",
    ]
)
_PY_NAMES = frozenset(
    [
        "str",
        "int",
        "float",
        "bool",
        "list",
        "dict",
        "set",
        "tuple",
        "len",
        "min",
        "max",
        "sorted",
        "sum",
        "abs",
        "range",
        "any",
        "all",
        "enumerate",
        "zip",
        "isinstance",
        "ValueError",
        "TypeError",
    ]
)


@dataclass(frozen=True)
class _Hunk:
    file: str
    before: list[str]
    after: list[str]


def _hunks(diff: str) -> list[_Hunk]:
    out: list[_Hunk] = []
    name, inside = "", False
    for line in diff.split("\n"):
        if line.startswith("diff --git "):
            name, inside = line.rpartition(" b/")[2].rstrip('"'), False
        elif line.startswith("@@"):
            inside = True
            out.append(_Hunk(name, [], []))
        elif inside and line[:1] in (" ", "-", "+"):
            if line[0] != "+":
                out[-1].before.append(line[1:])
            if line[0] != "-":
                out[-1].after.append(line[1:])
    return out


def _find(block: list[str], lines: list[str]) -> list[int]:
    size = len(block)
    return [i for i in range(len(lines) - size + 1) if lines[i : i + size] == block]


def _ts_tokens(line: str) -> Iterator[tuple[str, str]]:
    """(kind, text) from left to right; kind "?" for anything not understood."""
    at, last = 0, ""
    while at < len(line):
        if line[at] == "/" and last in ("(", ",", "="):  # a pattern, not a division
            pattern = _TS_REGEX.match(line, at)
            if pattern:
                at, last = pattern.end(), "pattern"
                continue
        found = _TS_TOKEN.match(line, at)
        if not found or (found["other"] == "/" and last not in ("name", "number", ")")):
            yield "?", line[at:]
            return
        at, kind = found.end(), str(found.lastgroup)
        if kind in ("space", "comment"):
            continue
        last = found[0] if kind == "other" else kind
        yield kind, found[0]


def _ts_stands_alone(block: list[str]) -> str | None:
    """The function's name when it uses only its own names. Its locals are declared at its
    top level before their first use, so no name can also mean one outside."""
    head = _TS_HEAD.match(block[0])
    if head is None or block[-1] != "}" or any(x and not x[0].isspace() for x in block[1:-1]):
        return None
    own = {head[1]}
    for parameter in filter(None, (p.strip() for p in head[2].split(","))):
        plain = re.fullmatch(r"(\w+)\??: (?:string|number|boolean)(?:\[\])?", parameter)
        if plain is None:
            return None
        own.add(plain[1])
    depth, before = 1, ""
    for line in block[1:-1]:
        for kind, text in _ts_tokens(line):
            if kind == "?" or text in ("...", "=>"):
                return None
            if kind == "template":
                inner = re.findall(r"\$\{(.*?)\}", text)
                if text.count("${") != len(inner) or not set(inner) <= own:
                    return None
            elif kind == "name" and before in ("const", "let"):
                if depth != 1 or text in own or text in _TS_WORDS:
                    return None
                own.add(text)
            elif kind == "name" and before != "." and text not in own | _TS_WORDS:
                return None
            depth += {"{": 1, "}": -1}.get(text, 0)
            before = text
    return head[1]


def _py_stands_alone(block: list[str]) -> str | None:
    """The function's name when Python itself finds no name in it from outside."""
    source = "\n".join(block)
    try:
        body = ast.parse(source).body
        table = symtable.symtable(source, "<removed>", "exec")
    except (SyntaxError, ValueError, RecursionError):
        return None
    if len(body) != 1 or not isinstance(body[0], ast.FunctionDef) or body[0].decorator_list:
        return None
    if body[0].args.defaults or body[0].args.kw_defaults:
        return None
    name = body[0].name
    outside = {s.get_name() for s in table.get_symbols()}  # the name and its annotations
    todo = list(table.get_children())
    while todo:
        scope = todo.pop()
        outside |= {s.get_name() for s in scope.get_symbols() if s.is_global()}
        todo += scope.get_children()
    return name if outside <= _PY_NAMES | {name} else None


def _sources(name: str, file: str, lines: list[str]) -> set[str]:
    """The files *file* imports *name* from, by full path; an import it cannot place is ""."""
    out: set[str] = set()
    for line in lines:
        if not re.search(rf"\b{re.escape(name)}\b", line) or not re.match(r"import|from", line):
            continue
        ts = re.fullmatch(r"import \{([^{}]*)\} from [\"'](\.\.?/[^\"']+)[\"'];?", line)
        py = re.fullmatch(r"from (\w[\w.]*) import ([\w, ]+)", line)
        names = [n.strip() for n in (ts[1] if ts else py[2] if py else "").split(",")]
        if name not in names:
            out.add("")
        elif ts:
            path = posixpath.normpath(posixpath.join(posixpath.dirname(file), ts[2]))
            out.add(path if path.endswith(_TS) else "")
        elif py:
            root = "src/" if file.startswith("src/") and not py[1].startswith("src.") else ""
            out.add(f"{root}{py[1].replace('.', '/')}.py")
    return out


def _is_live(name: str, block: list[str], lines: list[str], python: bool) -> bool:
    """Whether *lines* hold the whole function once, undecorated and not inside a comment."""
    found = _find(block, lines)
    if len(found) != 1:
        return False
    above, below = lines[: found[0]], lines[found[0] + len(block) :]
    if above and above[-1].lstrip().startswith("@"):
        return False
    if any(re.search(rf"\b(?:def|function|class) {re.escape(name)}\b", x) for x in above + below):
        return False
    if python:
        rest = next((x for x in below if x.strip()), None)
        text = "\n".join(above + below)
        # What follows shows that the function ended; without it nobody can tell.
        return rest is not None and not rest[0].isspace() and not re.search(r"\"\"\"|'''", text)
    return all(
        part.count("/*") == part.count("*/") and part.count("`") % 2 == 0
        for part in ("\n".join(above), "\n".join(below))
    )


def still_there(file: str, removed: list[str], diff: str) -> bool:
    """Whether the code *removed* from *file* (one run of lines) is one whole function whose
    exact copy is in another file of *diff*, and *file* now imports it from there."""
    block = "\n".join(removed).strip("\n").split("\n")
    if len(block) > MAX_LINES or any(len(line) > MAX_LENGTH for line in block):
        return False
    python = file.endswith(".py")
    if not python and not file.endswith(_TS):
        return False
    name = _py_stands_alone(block) if python else _ts_stands_alone(block)
    if name is None:
        return False
    hunks = _hunks(diff)
    here = [h for h in hunks if h.file == file]
    if sum(_is_live(name, block, h.before, python) for h in here) != 1:
        return False
    sources = _sources(name, file, [line for h in here for line in h.after])
    if len(sources) != 1:
        return False
    source = sources.pop()
    if source in ("", file) or is_test_path(source):
        return False
    copy = block if python else [f"export {block[0]}", *block[1:]]
    return any(h.file == source and _is_live(name, copy, h.after, python) for h in hunks)
