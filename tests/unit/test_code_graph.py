"""code_graph: definitions, callers and callees of the symbols an
instruction names, from a stdlib-ast index of a real directory tree."""

from __future__ import annotations

import pytest

from life_graph.services.dev.code_graph import build_graph, context_for, mentioned_symbols


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "core.py").write_text(
        "def helper(x):\n"
        "    return normalize(x)\n\n"
        "def normalize(x):\n"
        "    return x\n\n"
        "class Service:\n"
        "    def run(self):\n"
        "        return helper(1)\n",
        encoding="utf-8",
    )
    (tmp_path / "pkg" / "api.py").write_text(
        "from pkg.core import helper\n\n"
        "def handler():\n"
        "    helper(2)\n"
        "    helper(3)\n",
        encoding="utf-8",
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_core.py").write_text(
        "class _Fake:\n"
        "    def execute(self):\n"
        "        pass\n\n"
        "def test_helper():\n"
        "    assert helper(1)\n",
        encoding="utf-8",
    )
    # Must never be indexed.
    (tmp_path / "node_modules" / "lib").mkdir(parents=True)
    (tmp_path / "node_modules" / "lib" / "x.py").write_text("def helper():\n    pass\n")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "y.py").write_text("def helper():\n    pass\n")
    (tmp_path / "pkg" / "broken.py").write_text("def oops(:\n")
    return tmp_path


def test_indexes_definitions_but_skips_vendored_dirs_and_broken_files(repo):
    graph = build_graph(repo)
    files = {d.file for d in graph.definitions["helper"]}
    assert files == {"pkg/core.py"}
    assert "oops" not in graph.definitions
    assert graph.find("Service.run")[0].qualname == "pkg.core.Service.run"


def test_context_lists_definition_callers_and_callees(repo):
    text = context_for(build_graph(repo), "Change `helper` to return a dict")
    assert "`pkg.core.helper` at pkg/core.py:1" in text
    assert "calls: `normalize`" in text
    assert "called from (3):" in text  # Service.run, handler, the test -- each once
    assert text.index("pkg.api.handler") < text.index("tests.test_core.test_helper")


def test_callees_defined_only_in_tests_are_left_out(tmp_path):
    (tmp_path / "svc.py").write_text("def save(db):\n    db.execute()\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_svc.py").write_text(
        "class _Fake:\n    def execute(self):\n        pass\n"
    )
    text = context_for(build_graph(tmp_path), "fix `save`")
    assert "execute" not in text


def test_ambiguous_names_list_every_candidate(tmp_path):
    (tmp_path / "a.py").write_text("def load():\n    pass\n")
    (tmp_path / "b.py").write_text("def load():\n    pass\n")
    text = context_for(build_graph(tmp_path), "speed up `load`")
    assert "2 definitions share this name" in text
    assert "a.load" in text and "b.load" in text


def test_unknown_symbols_give_no_context(repo):
    assert context_for(build_graph(repo), "Rename `does_not_exist`") == ""


def test_mentioned_symbols_finds_code_like_tokens():
    found = mentioned_symbols(
        "In `pkg/core.py`, make `helper()` faster; Service.run and TaskDispatcher "
        "call it, see track_record. Also update tests."
    )
    assert "helper" in found
    assert "Service.run" in found
    assert "TaskDispatcher" in found
    assert "track_record" in found
    assert "tests" not in found


# ── TypeScript / JavaScript ──────────────────────────────────────


def _ts(tmp_path, name, text):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.mark.parametrize(
    "line",
    [
        "export default async function target<T>(x: T) {",
        "function* target() {",
        "export abstract class target {",
        "export interface target extends Base {",
        "type target<T> = T[]",
        "export const target = (x: number): string => {",
        "const target = async (cb: () => void) => cb()",
        "const target: (x: number) => void = x => {}",
        "export const target = ({",
        "const target = <T,>(x: T) => x",
        "const target = async function () {",
        "export const target = React.memo(Inner)",
    ],
)
def test_ts_definition_forms(tmp_path, line):
    _ts(tmp_path, "a.tsx", line + "\n")
    assert [d.line for d in build_graph(tmp_path).definitions["target"]] == [1]


def test_ts_plain_values_are_not_definitions(tmp_path):
    _ts(tmp_path, "a.ts", "const target = 5\nconst other = load(1)\ntype of = 1\n")
    graph = build_graph(tmp_path)
    assert "target" not in graph.definitions and "other" not in graph.definitions


def test_ts_context_lists_callers_callees_and_jsx_use(tmp_path):
    _ts(
        tmp_path,
        "src/card.tsx",
        "export function Card({\n  id,\n}: Props) {\n"
        "  const open = () => track(id)\n"
        "  // track(1) in a comment\n"
        "  return format(id)\n}\n"
        "boot()\n",
    )
    _ts(tmp_path, "src/util.ts", "export const format = (x) => x\nexport const boot = () => 1\n")
    _ts(tmp_path, "src/page.tsx", "type A = List<Card>\nconst Page = () => <Card id={1} />\n")
    _ts(tmp_path, "src/card.test.tsx", "function check() {\n  render(<Card />)\n}\n")
    graph = build_graph(tmp_path)

    card = graph.definitions["Card"][0]
    assert card.calls == ["format"]  # not the nested arrow's call, the comment or module code
    assert [(c.caller, c.line) for c in graph.calls["track"]] == [("src.card.Card.open", 4)]
    assert [c.caller for c in graph.calls["boot"]] == ["src.card"]
    text = context_for(graph, "Change `Card`")
    assert "calls: `format`" in text
    assert "called from (2):" in text
    assert text.index("src.page.Page") < text.index("src.card.test.check")


def test_ts_skips_vendored_generated_and_minified_code(tmp_path):
    for name in ("node_modules/x/i.js", "dist/i.js", "coverage/i.js", "a.min.js", "a.d.ts"):
        _ts(tmp_path, name, "function helper() {}\n")
    _ts(tmp_path, "bundle.js", "function helper(){}" + "a$" * 600 + "\n")
    assert "helper" not in build_graph(tmp_path).definitions


def test_ts_index_is_fast_on_hostile_lines(tmp_path):
    import time

    lines = ["const x: " + "=>" * 480, "a$" * 490, "const x = (" + "=" * 980, " " * 990 + "x"]
    _ts(tmp_path, "a.ts", "\n".join(lines * 100))
    start = time.perf_counter()
    build_graph(tmp_path)
    assert time.perf_counter() - start < 5


def test_names_are_not_matched_across_languages(tmp_path):
    (tmp_path / "svc.py").write_text("def load():\n    return parse()\n")
    _ts(tmp_path, "web.ts", "function parse() {\n  load()\n}\n")
    text = context_for(build_graph(tmp_path), "fix `load`")
    assert "no callers found" in text and "parse" not in text
