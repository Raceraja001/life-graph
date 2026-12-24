"""A removed duplicate that is imported from its other copy is not a deletion (AC-12)."""

from __future__ import annotations

import pytest

from life_graph.services.dev import hands_free

CLIP = [
    "function clip(text: string, max: number): string {",
    '  const flat = text.replace(/\\s+/g, " ").trim();',
    "  if (flat.length <= max) return flat;",
    "  // Never half an emoji.",
    "  let cut = flat.slice(0, max - 1);",
    "  if (/[\\uD800-\\uDBFF]$/.test(cut)) cut = cut.slice(0, -1);",
    "  return `${cut}…`;",
    "}",
]
IMPORT = 'import { type Item, clip } from "./actions.ts";'


def _file(name: str, *lines: str) -> str:
    return "\n".join(
        [
            f"diff --git a/{name} b/{name}",
            f"--- a/{name}",
            f"+++ b/{name}",
            "@@ -1,9 +1,9 @@",
            *lines,
        ]
    )


def _waits(
    body=CLIP, *, kept=None, line=IMPORT, extra=(), to="src/actions.ts", frm="src/messages.ts"
):
    kept = body if kept is None else kept
    diff = "\n".join(
        [
            _file(to, " const a = 1;", *(f"+{x}" for x in ["export " + kept[0], *kept[1:]])),
            _file(frm, f"+{line}", " ", *(f"-{x}" for x in body), *(f"-{x}" for x in extra), " "),
        ]
    )
    return any("nothing in its place" in r for r in hands_free.reasons({}, [to, frm], diff))


def test_a_duplicate_imported_from_its_other_copy_lands():
    assert not _waits()


def test_python_too():
    body = ["def clip(text, limit):", "    cut = text[: limit - 1]", '    return cut + "…"']
    diff = "\n".join(
        [
            _file("src/shared.py", *(f"+{x}" for x in body)),
            _file("src/a.py", "+from src.shared import clip", " ", *(f"-{x}" for x in body), " "),
        ]
    )
    assert hands_free.reasons({}, ["src/shared.py", "src/a.py"], diff) == []


@pytest.mark.parametrize(
    "change",
    [
        {"kept": [*CLIP[:5], *CLIP[6:]]},  # the copy lost a line
        {"line": 'import { clip } from "./other.ts";'},  # taken from somewhere else
        {"line": 'import { other as clip } from "./actions.ts";'},  # another function
        {"line": "// clip lives in actions.ts now"},
        {"extra": ["", "if (!allowed) throw new Error();"]},  # something else went with it
        {"extra": ["function guard() {", "  return true;", "}"]},
        {"to": "src/actions.test.ts"},  # the copy is only in a test
    ],
)
def test_anything_else_still_waits(change):
    assert _waits(**change)


@pytest.mark.parametrize(
    "line",
    [
        "  if (text.length > MAX) return text;",  # MAX may differ in the other file
        "  counter = 1;",
        "  return `${MAX}`;",
        "  return `'${MAX}'`;",
        "  audit(text);",
        "  return this.x;",
    ],
)
def test_a_function_that_leans_on_its_own_file_waits(line):
    assert _waits([CLIP[0], line, "}"])


@pytest.mark.parametrize(
    "line",
    ["    return x // LIMIT", '    return f"{LIMIT}"', "    global seen", "    return LIMIT"],
)
def test_a_python_function_that_leans_on_its_own_file_waits(line):
    body = ["def f(x):", line]
    diff = "\n".join(
        [
            _file("src/shared.py", *(f"+{x}" for x in body)),
            _file("src/a.py", "+from src.shared import f", " ", *(f"-{x}" for x in body), " "),
        ]
    )
    assert any("nothing in its place" in r for r in hands_free.reasons({}, ["src/a.py"], diff))


def test_a_plain_removal_still_waits():
    diff = _file("src/messages.ts", " a", *(f"-{x}" for x in CLIP), " b")
    assert any(
        "nothing in its place" in r for r in hands_free.reasons({}, ["src/messages.ts"], diff)
    )
