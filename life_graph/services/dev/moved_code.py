"""Is removed code still there? A duplicate function replaced by an import of the other copy.

docs/specs/hands-free-projects.md, AC-12. ``hands_free`` sends a change that removes code
with nothing in its place to the owner. That is not needed when the very same function is in
another file of the same change and is now imported from there. Reads only the diff, and says
no whenever it cannot tell.
"""

from __future__ import annotations

import re
from pathlib import PurePosixPath

from life_graph.services.dev.file_kinds import is_test_path

_EXPORT = re.compile(r"^export (?:default )?")
_FUNCTION = re.compile(r"^(?:async )?(?:function|def) (\w+)\s*\(")
_STRING = re.compile(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'")
_REGEX = re.compile(r"(?<=[(=,:])\s*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\])*\]|[^/\\\[])+/[a-z]*")
_TEMPLATE_TEXT = re.compile(r"(?<=`)[^`$]*|(?<=\})[^`$]*(?=[`$])")
# Text that can hold names the strings above would hide: f"{X}", `"${X}"`.
_HIDES_NAMES = re.compile(r"\b[rb]?f[rb]?[\"']|`.*[\"'].*`|[\"'].*`", re.IGNORECASE)
_COMMENT = {"py": re.compile(r"(?:^|\s)#.*$"), "ts": re.compile(r"(?:^|\s)//.*$")}
_NAME = re.compile(r"(?<![\w.])[A-Za-z_]\w*")
# A name the code makes itself. In TypeScript a bare ``x = 1`` may set something outside it.
_OWN = {
    "py": re.compile(r"^\s*(\w+)\s*(?::[^=]+)?=(?!=)|\bfor (\w+) in\b"),
    "ts": re.compile(r"\b(?:const|let|var)\s+(\w+)|(?!)(\w+)"),
}
_PARAMETER = re.compile(r"(?:^|,)\s*(\w+)")
_KNOWN = frozenset(
    [
        "async",
        "function",
        "def",
        "return",
        "if",
        "else",
        "elif",
        "for",
        "while",
        "in",
        "of",
        "not",
        "and",
        "or",
        "is",
        "const",
        "let",
        "var",
        "new",
        "typeof",
        "true",
        "false",
        "null",
        "undefined",
        "None",
        "True",
        "False",
        "string",
        "number",
        "boolean",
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
        "Math",
        "String",
        "Number",
        "Array",
        "Object",
        "JSON",
    ]
)


def _new_code(diff: str) -> list[tuple[str, list[str]]]:
    """Each hunk as it reads after the change: (file, lines)."""
    out: list[tuple[str, list[str]]] = []
    name, inside = "", False
    for line in diff.split("\n"):
        if line.startswith("diff --git "):
            name, inside = line.rpartition(" b/")[2].rstrip('"'), False
        elif line.startswith("@@"):
            inside = True
            out.append((name, []))
        elif inside and line[:1] in (" ", "+"):
            out[-1][1].append(line[1:])
    return out


def _imported_from(name: str, line: str) -> str | None:
    """The module this added line imports *name* from, unless it renames anything."""
    if not re.match(r"(?:import|from)\b", line) or re.search(r"\bas\b", line):
        return None
    script = re.match(r"import \{([^}]*)\} from [\"']([^\"']+)[\"']", line)
    python = re.match(r"from ([\w.]+) import ([\w, ]+)$", line)
    if script:
        names, module = script[1], script[2]
    elif python:
        names, module = python[2], python[1].replace(".", "/")
    else:
        return None
    return module if name in [n.strip() for n in names.split(",")] else None


def _stands_alone(block: list[str], language: str) -> bool:
    """Whether the function uses only its own names: a constant of the same name may hold
    something else in the other file."""
    head, _, _ = block[0].partition(")")
    start = _FUNCTION.match(block[0])
    own = set(_PARAMETER.findall(head.partition("(")[2])) | {start[1] if start else ""}
    used: set[str] = set()
    for raw in block:
        code = _COMMENT[language].sub("", _REGEX.sub(" ", raw))
        if _HIDES_NAMES.search(code):
            return False
        line = _TEMPLATE_TEXT.sub("", _STRING.sub(" ", code))
        own.update(n for pair in _OWN[language].findall(line) for n in pair if n)
        used.update(_NAME.findall(line))
    return used <= own | _KNOWN


def still_there(file: str, removed: list[str], diff: str) -> bool:
    """Whether the code *removed* from *file* (one run of lines) is one whole function whose
    exact copy is in another file of *diff*, and *file* now imports it from there."""
    text = "\n".join(removed).strip("\n").split("\n")
    block = [_EXPORT.sub("", line) for line in text]
    start = _FUNCTION.match(block[0])
    if start is None or any(line and not line[0].isspace() for line in block[1:-1]):
        return False  # not a function, or more than one thing
    if block[-1] and not block[-1][0].isspace() and block[-1] != "}":
        return False
    if not _stands_alone(block, "py" if file.endswith(".py") else "ts"):
        return False
    hunks = _new_code(diff)
    modules = {
        PurePosixPath(module)
        for name, lines in hunks
        if name == file
        for module in (_imported_from(start[1], line) for line in lines)
        if module
    }
    if len(modules) != 1:
        return False
    source = modules.pop()
    stem = source.stem if source.suffix in (".ts", ".tsx", ".js") else source.name
    for name, lines in hunks:
        path = PurePosixPath(name)
        if name == file or path.stem != stem or is_test_path(name):
            continue
        if path.suffix != PurePosixPath(file).suffix:
            continue
        code = [_EXPORT.sub("", line) for line in lines]
        size = len(block)
        if any(code[i : i + size] == block for i in range(len(code) - size + 1)):
            return True
    return False
