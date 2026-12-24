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
    body=CLIP, *, kept=None, line=IMPORT, extra=(), to="src/actions.ts", frm="src/messages.ts",
    above=" ", below=" ", over=" ", under=" ", export="export ",
):  # fmt: skip
    """above/below surround the copy, over/under the removed function."""
    kept = body if kept is None else kept
    copy = [f"+{x}" for x in [export + kept[0], *kept[1:]]]
    gone = [*(f"-{x}" for x in body), *(f"-{x}" for x in extra)]
    diff = "\n".join([_file(to, above, *copy, below), _file(frm, f"+{line}", over, *gone, under)])
    return any("nothing in its place" in r for r in hands_free.reasons({}, [to, frm], diff))


PY = ["def clip(text: str, limit: int) -> str:", "    cut = text[: limit - 1]", "    return cut"]


def _py(body=PY, **kw):
    given = {
        "to": "src/lib/shared.py", "frm": "src/lib/a.py", "export": "",
        "line": "from lib.shared import clip", "below": " LAST = 1", "under": " LAST = 1",
    }  # fmt: skip
    return _waits(body, **{**given, **kw})


def test_a_duplicate_imported_from_its_other_copy_lands():
    assert not _waits()
    assert not _waits(above=" /** Shortens `text`. */", over=" const url = `/x`;")
    assert not _py()


@pytest.mark.parametrize(
    "change",
    [
        {"kept": [*CLIP[:5], *CLIP[6:]]},  # the copy lost a line
        {"line": 'import { clip } from "./other.ts";'},
        {"line": 'import { clip } from "../actions.ts";'},  # same name, other folder
        {"line": 'import { clip } from "src/actions.ts";'},  # cannot tell which file
        {"line": 'import { other as clip } from "./actions.ts";'},
        {"line": 'import { clip as other } from "./actions.ts";'},
        {"line": "// clip lives in actions.ts now"},
        {"to": "web/actions.ts"},
        {"to": "src/actions.test.ts", "line": 'import { clip } from "./actions.test.ts";'},
        {"extra": ["", "if (!allowed) throw new Error();"]},  # something else went with it
        {"extra": ["function guard() {", "  return true;", "}"]},
        {"export": ""},
        {"export": "export default "},
        {"above": " /*", "below": " */"},  # the copy is a comment
        {"below": " function clip(text: string) {"},
        {"body": [f"export {CLIP[0]}", *CLIP[1:]], "export": ""},  # others may import it
        {"body": CLIP[:-1]},  # only the start of it
        {"body": ["function clip(text: string, max: number): string {", "x" * 400, "}"]},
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
        "  return `${text}` + SUFFIX;",
        "  if (!text) { return text; } return LIMIT + `${text}`;",
        "  return [...BLOCKED].includes(text);",
        "  return Math.max(...LIMITS);",
        '  return text + " // " + SUFFIX;',
        '  return /"/.test(text) ? QUOTED : "";',
        "  if (text) { const MAX = 3; } return text.slice(MAX);",
        "  const cut = text.slice(cut2); const cut2 = 1;",
        "  return text / LIMIT / max;",
        "  audit(text);",
        "  return this.x;",
        "  return `",
    ],
)
def test_a_function_that_leans_on_its_own_file_waits(line):
    assert _waits([CLIP[0], line, "}"])


@pytest.mark.parametrize(
    "head",
    [
        "function clip(text: string, max = LIMIT): string {",
        "function clip(text: string, max = Math.min(10, LIMIT)): string {",
        "function clip({ text }: Item): string {",
        "function clip(text: Item): string {",
        "const clip = (text: string) => {",
        "function clip(",
    ],
)
def test_a_signature_it_does_not_fully_understand_waits(head):
    assert _waits([head, "  return text;", "}"])


@pytest.mark.parametrize(
    "lines",
    [
        ["    return text // LIMIT"],
        ['    return f"{LIMIT}"'],
        ['    return text + " # " + SUFFIX'],
        ["    global seen", "    seen = text"],
        ["    return sorted(", "        text,", "        key=key,", "    )"],
        ["    return {", "        LIMIT: text <= 3,", "    }"],
        ["    return [LIMIT for x in text]"],
        ["    return (lambda: LIMIT)()"],
        ["    return ("],
    ],
)
def test_a_python_function_that_leans_on_its_own_file_waits(lines):
    assert _py([PY[0], *lines])


@pytest.mark.parametrize(
    "change",
    [
        {"below": "     return True"},  # the copy goes on
        {"under": "     return True"},  # so did the removed one
        {"below": " "},  # nobody can tell
        {"above": " @cache"},
        {"over": ' @app.get("/x")'},
        {"to": "tools/shared.py"},
        {"line": "from .shared import clip"},
        {"body": ["def clip(text, limit=LIMIT):", *PY[1:]]},
        {"body": ["def clip(text: Item, limit):", *PY[1:]]},
        {"below": " def clip(text):"},
    ],
)
def test_a_python_copy_it_is_not_sure_of_waits(change):
    assert _py(**change)


def test_a_huge_line_is_answered_at_once():
    import time

    start = time.monotonic()
    assert _waits([CLIP[0], "  g(" + "`a`," * 9000 + '"b",' * 9000 + ")", "}"])
    assert time.monotonic() - start < 2


def test_a_plain_removal_still_waits():
    diff = _file("src/messages.ts", " a", *(f"-{x}" for x in CLIP), " b")
    assert any(
        "nothing in its place" in r for r in hands_free.reasons({}, ["src/messages.ts"], diff)
    )
