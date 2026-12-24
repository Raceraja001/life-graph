"""Is removed code still there? A duplicate function replaced by an import of the other copy.

docs/specs/hands-free-projects.md, AC-12. ``hands_free`` sends a change that removes code
with nothing in its place to the owner. That is not needed when the very same function is in
another file of the same change and is now imported from there. Reads only the diff and is
strict on purpose: whatever it does not fully understand counts as gone, so the owner looks.
TypeScript only: in Python a decorator, a rebound name or a relative import can change what
the same text does.
"""

from __future__ import annotations

import posixpath
import re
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
# Line ends for JavaScript that a diff does not show as such.
_HIDDEN_BREAKS = re.compile("[\r\u2028\u2029]")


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


def _tokens(line: str) -> Iterator[tuple[str, str]]:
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
        # After "return" a slash starts a pattern, which only the "(,=" case above reads.
        last = found[0] if kind == "other" or found[0] in ("return", "else") else kind
        yield kind, found[0]


def _stands_alone(block: list[str]) -> str | None:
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
        for kind, text in _tokens(line):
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


def _sources(name: str, file: str, lines: list[str]) -> set[str]:
    """The files *file* imports *name* from, by full path; an import it cannot place is ""."""
    out: set[str] = set()
    for line in lines:
        if not line.startswith("import") or not re.search(rf"\b{re.escape(name)}\b", line):
            continue
        found = re.fullmatch(r"import \{([^{}]*)\} from [\"'](\.\.?/[^\"']+)[\"'];?", line)
        if found is None or name not in [n.strip() for n in found[1].split(",")]:
            out.add("")
            continue
        path = posixpath.normpath(posixpath.join(posixpath.dirname(file), found[2]))
        out.add(path if path.endswith(_TS) else "")
    return out


def _is_live(name: str, block: list[str], lines: list[str]) -> bool:
    """Whether *lines* hold the whole function once, not in a comment and not replaced later."""
    found = _find(block, lines)
    if len(found) != 1:
        return False
    above, below = lines[: found[0]], lines[found[0] + len(block) :]
    again = re.compile(rf"\b(?:function|class|const|let|var) {re.escape(name)}\b|"
                       rf"^\s*{re.escape(name)}\s*=(?!=)")  # fmt: skip
    if any(again.search(line) for line in above + below):
        return False
    return all(
        part.count("/*") == part.count("*/") and part.count("`") % 2 == 0
        for part in ("\n".join(above), "\n".join(below))
    )


def _redefines_a_word(lines: list[str]) -> bool:
    """Whether a name every file has, such as Math, is given another meaning here."""
    words = "|".join(sorted(w for w in _TS_WORDS if w[0].isupper()))
    given = re.compile(
        rf"^import\b.*\b(?:{words})\b|\b(?:const|let|var|class|function) (?:{words})\b"
    )
    return any(given.search(line) for line in lines)


def still_there(file: str, removed: list[str], diff: str) -> bool:
    """Whether the code *removed* from *file* (one run of lines) is one whole function whose
    exact copy is in another file of *diff*, and *file* now imports it from there."""
    block = "\n".join(removed).strip("\n").split("\n")
    if not file.endswith(_TS) or len(block) > MAX_LINES:
        return False
    if any(len(line) > MAX_LENGTH or _HIDDEN_BREAKS.search(line) for line in block):
        return False
    name = _stands_alone(block)
    if name is None:
        return False
    hunks = _hunks(diff)
    here = [h for h in hunks if h.file == file]
    if sum(_is_live(name, block, h.before) for h in here) != 1:
        return False
    sources = _sources(name, file, [line for h in here for line in h.after])
    if len(sources) != 1:
        return False
    source = sources.pop()
    if source in ("", file) or is_test_path(source):
        return False
    there = [h for h in hunks if h.file == source]
    if any(_redefines_a_word(h.before + h.after) for h in here + there):
        return False
    copy = [f"export {block[0]}", *block[1:]]
    return any(_is_live(name, copy, h.after) for h in there)
