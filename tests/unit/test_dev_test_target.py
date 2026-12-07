"""The real code behind a "write tests for X" task (services/dev/test_target.py).

2026-11-29: 61 nightly test tasks failed their checks twice, mostly tests a
local model wrote against functions it never read. A test task now carries the
target's source and signature, the conftest fixture names and one sibling test.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

import pytest

from life_graph.config import settings
from life_graph.drivers import dispatcher as dispatcher_mod
from life_graph.drivers.base import ContextPacket
from life_graph.services.dev import test_target as tt

if TYPE_CHECKING:
    from pathlib import Path

NIGHTLY = (
    "Write unit tests, in a new file tests/unit/test_money_merchant_from.py, for "
    "`merchant_from` in app/finance/money.py, which has none. Read the function first."
)


def _project(root: Path) -> Path:
    (root / "app" / "finance").mkdir(parents=True)
    (root / "app" / "__init__.py").write_text("")
    (root / "app" / "finance" / "__init__.py").write_text("")
    (root / "app" / "finance" / "money.py").write_text(
        '"""Money helpers."""\n\n'
        "import re\n\n\n"
        "def merchant_from(text: str, *, default: str | None = None) -> str | None:\n"
        '    """The merchant named in a bank SMS."""\n'
        '    m = re.search(r"at ([A-Z]+)", text)\n'
        "    return m.group(1) if m else default\n\n\n"
        "class Ledger:\n"
        "    def total(self, rows: list[int]) -> int:\n"
        "        return sum(rows)\n\n\n"
        "def _private():\n"
        "    return 1\n"
    )
    (root / "tests" / "unit").mkdir(parents=True)
    (root / "tests" / "conftest.py").write_text(
        "import pytest\n\n\n@pytest.fixture\ndef tenant():\n    return 't1'\n\n\n"
        "def helper():\n    return 2\n"
    )
    (root / "tests" / "unit" / "conftest.py").write_text(
        "import pytest_asyncio\n\n\n@pytest_asyncio.fixture\nasync def client():\n    yield 1\n"
    )
    (root / "tests" / "unit" / "test_money_parse.py").write_text(
        "from app.finance.money import Ledger\n\n\ndef test_total():\n"
        "    assert Ledger().total([1, 2]) == 3\n"
    )
    (root / "tests" / "unit" / "test_other.py").write_text("def test_x():\n    assert True\n")
    return root


class TestIsTestTask:
    @pytest.mark.parametrize(
        "text",
        [
            NIGHTLY,
            "Add unit tests for the breaker in app/breaker.py",
            "Add tests for merchant_from in app/finance/money.py",
            "tests for merchant_from (services/finance/money.py)",
            "Write tests covering `Ledger.total`",
            "  create regression tests for parse_amount",
        ],
    )
    def test_test_writing_tasks(self, text):
        assert tt.is_test_task(text)

    @pytest.mark.parametrize(
        "text",
        [
            "Fix the failing tests for merchant_from",
            "Make the tests pass",
            "Refactor merchant_from; add a docstring",
            "",
            None,
        ],
    )
    def test_other_tasks(self, text):
        assert not tt.is_test_task(text)

    def test_only_the_first_line_decides(self):
        assert not tt.is_test_task("Fix the parser\nThen add tests for it")


class TestParseTarget:
    def test_nightly_instruction(self):
        target = tt.parse_target(NIGHTLY)
        assert target == tt.TestTarget(
            "merchant_from", "app/finance/money.py", "tests/unit/test_money_merchant_from.py"
        )

    def test_short_title(self):
        target = tt.parse_target("tests for summary_of (services/night_shift.py)")
        assert target is not None
        assert (target.symbol, target.path) == ("summary_of", "services/night_shift.py")

    def test_a_module_only(self):
        target = tt.parse_target("Add unit tests for app/finance/money.py")
        assert target is not None and target.symbol is None
        assert target.path == "app/finance/money.py"

    def test_names_nothing(self):
        assert tt.parse_target("Add unit tests for the breaker") is None
        assert tt.parse_target("Fix merchant_from in app/finance/money.py") is None

    def test_test_files_are_not_the_target(self):
        target = tt.parse_target("Add tests for `x` in tests/unit/test_y.py and app/y.py")
        assert target is not None and target.path == "app/y.py"


class TestBuildContext:
    def test_function_source_signature_fixtures_and_sibling(self, tmp_path):
        root = _project(tmp_path)
        out = tt.build_context(root, NIGHTLY)
        assert "Target: `merchant_from` in app/finance/money.py (line 6)" in out
        assert "Import it as: from app.finance.money import merchant_from" in out
        assert (
            "Signature: def merchant_from(text: str, *, default: str | None=None) -> str | None"
            in out
        )
        assert 'm = re.search(r"at ([A-Z]+)", text)' in out
        assert "- tests/conftest.py: tenant" in out
        assert "helper" not in out  # not a fixture
        assert "- tests/unit/conftest.py: client" in out
        assert "Style example (an existing test file, tests/unit/test_money_parse.py)" in out
        assert "_private" not in out

    def test_short_path_resolves_inside_the_project(self, tmp_path):
        root = _project(tmp_path)
        out = tt.build_context(root, "tests for merchant_from (finance/money.py)")
        assert "Target: `merchant_from` in app/finance/money.py" in out

    def test_symbol_without_path_is_located_by_the_code_graph(self, tmp_path):
        root = _project(tmp_path)
        out = tt.build_context(root, "Add unit tests for `merchant_from`")
        assert "app/finance/money.py" in out and "def merchant_from(" in out

    def test_a_typescript_namesake_does_not_hide_the_python_target(self, tmp_path):
        root = _project(tmp_path)
        (root / "web.ts").write_text("export function merchant_from() {}\n")
        out = tt.build_context(root, "Add unit tests for `merchant_from`")
        assert "app/finance/money.py" in out

    def test_a_method_imports_its_class(self, tmp_path):
        root = _project(tmp_path)
        out = tt.build_context(root, "Add tests for `Ledger.total` in app/finance/money.py")
        assert "Target: `Ledger.total`" in out
        assert "Import it as: from app.finance.money import Ledger" in out
        assert "Signature: def total(self, rows: list[int]) -> int" in out

    def test_a_module_lists_its_public_signatures(self, tmp_path):
        root = _project(tmp_path)
        out = tt.build_context(root, "Add unit tests for app/finance/money.py")
        assert "Target module: app/finance/money.py (import from app.finance.money)" in out
        assert "- def merchant_from(" in out and "- class Ledger" in out
        assert "_private" not in out

    def test_an_unknown_name_says_so(self, tmp_path):
        root = _project(tmp_path)
        out = tt.build_context(root, "Add tests for `nope` in app/finance/money.py")
        assert "`nope` is not defined at the top of app/finance/money.py" in out

    def test_nothing_for_other_tasks_or_missing_files(self, tmp_path):
        root = _project(tmp_path)
        assert tt.build_context(root, "Fix merchant_from in app/finance/money.py") == ""
        assert tt.build_context(root, "Add tests for `x` in app/missing.py") == ""

    def test_a_path_outside_the_worktree_is_never_read(self, tmp_path):
        root = _project(tmp_path / "repo")
        (tmp_path / "secret.py").write_text("def leak():\n    return 'x'\n")
        assert tt.build_context(root, "Add tests for `leak` in ../secret.py") == ""

    def test_the_budget_is_respected(self, tmp_path):
        root = _project(tmp_path)
        big = "\n".join(f"    x{i} = {i}" for i in range(2000))
        (root / "app" / "finance" / "money.py").write_text(
            f"def merchant_from(text):\n{big}\n    return text\n"
        )
        out = tt.build_context(root, NIGHTLY, budget=1500)
        assert 0 < len(out) <= 1500
        assert "# ... (truncated)" in out
        assert tt.build_context(root, NIGHTLY, budget=100) == ""
        assert len(tt.build_context(root, NIGHTLY, budget=10**6)) <= tt.MAX_CONTEXT_CHARS


class TestDispatcherHook:
    async def test_added_for_test_tasks_only(self, tmp_path, monkeypatch):
        root = _project(tmp_path)
        monkeypatch.setattr(settings, "driver_test_context_enabled", True)
        out = await dispatcher_mod._test_target_context(root, NIGHTLY, 6000)
        assert "def merchant_from(" in out
        assert await dispatcher_mod._test_target_context(root, "Fix the bug", 6000) == ""

    async def test_off_switch_and_zero_budget(self, tmp_path, monkeypatch):
        root = _project(tmp_path)
        monkeypatch.setattr(settings, "driver_test_context_enabled", False)
        assert await dispatcher_mod._test_target_context(root, NIGHTLY, 6000) == ""
        monkeypatch.setattr(settings, "driver_test_context_enabled", True)
        assert await dispatcher_mod._test_target_context(root, NIGHTLY, 0) == ""

    async def test_a_failure_never_fails_the_dispatch(self, tmp_path, monkeypatch):
        def boom(*_a, **_k):
            raise RuntimeError("parse error")

        monkeypatch.setattr(tt, "build_context", boom)
        assert await dispatcher_mod._test_target_context(tmp_path, NIGHTLY, 6000) == ""

    def test_budget_is_half_the_packet_minus_the_instruction(self):
        packet = ContextPacket(
            task_id=uuid.uuid4(),
            tenant_id="t1",
            task_type="code_change",
            instruction="x" * 1000,
            max_tokens=6000,
        )
        assert dispatcher_mod._test_context_budget(packet) == 6000 * 4 // 2 - 1000
        packet.instruction = "x" * 20000
        assert dispatcher_mod._test_context_budget(packet) == 0
