"""The borders between the five code groups (docs/architecture/groups.md).

Owner's decision 2026-12-09, step 1 of separating life-graph: nothing moves yet,
but every module, table and router has a group, and no new import may cross a
border. Today's crossings are listed in docs/architecture/border-allowlist.txt;
that list may only shrink. Static analysis only (scripts/code_groups.py) —
nothing under life_graph/ is imported.
"""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

import pytest

from scripts import code_groups as cg

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(scope="module")
def gm() -> cg.GroupMap:
    return cg.load_map()


@pytest.fixture(scope="module")
def found(gm: cg.GroupMap) -> list[cg.Crossing]:
    return cg.crossings(gm)[0]


# ── (a) everything has a group ───────────────────────────────────────────────


def test_every_module_has_a_group(gm: cg.GroupMap) -> None:
    missing = cg.unmapped_modules(gm)
    assert not missing, (
        "These modules have no group. Add each to `modules:` in "
        f"docs/architecture/groups.yaml (base, life, factory, watch or hobby): {missing}"
    )


def test_no_map_entry_names_a_missing_module(gm: cg.GroupMap) -> None:
    assert not cg.stale_module_entries(gm), "groups.yaml names modules that no longer exist"


def test_every_table_has_a_group(gm: cg.GroupMap) -> None:
    tables = cg.code_tables()
    assert not sorted(tables - set(gm.tables)), "tables with no group: add them to `tables:`"
    assert not sorted(set(gm.tables) - tables), "`tables:` names tables the code no longer has"


def test_every_router_has_a_group_matching_its_module(gm: cg.GroupMap) -> None:
    routers = cg.code_routers()
    assert not sorted(routers - set(gm.routers)), "routers with no group: add them to `routers:`"
    assert not sorted(set(gm.routers) - routers), "`routers:` names routers that are gone"
    mismatched = {
        r: (g, cg.group_of(r.partition(":")[0], gm))
        for r, g in gm.routers.items()
        if g != cg.group_of(r.partition(":")[0], gm)
    }
    assert not mismatched, f"router group differs from its module's group: {mismatched}"


def test_wiring_modules_are_base(gm: cg.GroupMap) -> None:
    assert {m: cg.group_of(m, gm) for m in gm.wiring if cg.group_of(m, gm) != "base"} == {}


# ── (b) the dependency rules ─────────────────────────────────────────────────


def test_the_rules_are_the_owners(gm: cg.GroupMap) -> None:
    """Base imports no other group; nothing but factory imports factory; hobby only base."""
    assert gm.allowed["base"] == set()
    for group in ("life", "watch", "hobby"):
        assert "factory" not in gm.allowed[group]
    assert gm.allowed["hobby"] == {"base"}
    assert gm.allowed["factory"] == {"base"}
    assert set(gm.allowed) == set(cg.GROUPS)
    assert all(cg.group_of(m, gm) == "life" for m in gm.life_library)


# ── (c) the ratchet ──────────────────────────────────────────────────────────


def test_no_new_border_crossing(found: list[cg.Crossing]) -> None:
    allowed = cg.load_allowlist()
    new = [c.key for c in found if c.key not in allowed]
    assert not new, (
        "New imports across a group border (docs/architecture/groups.md). Use the "
        "other group through base (an event, a shared interface), or move the code "
        "to the right group. Do not add them to border-allowlist.txt:\n  " + "\n  ".join(new)
    )


def test_allowlist_only_shrinks(found: list[cg.Crossing]) -> None:
    keys = {c.key for c in found}
    gone = sorted(k for k in cg.load_allowlist() if k not in keys)
    assert not gone, (
        "These crossings no longer happen — well done. Strike them off "
        "docs/architecture/border-allowlist.txt (python scripts/code_groups.py "
        "--prune-allowlist):\n  " + "\n  ".join(gone)
    )


def test_every_allowlisted_crossing_has_a_reason() -> None:
    assert not [k for k, reason in cg.load_allowlist().items() if not reason]


def test_crossings_per_pair_of_groups(found: list[cg.Crossing]) -> None:
    """The size of the separation work, printed with ``pytest -s``; base -> life and
    base -> factory are expected to be the largest until approvals and the kernel
    stop calling into the groups above them."""
    pairs = Counter(f"{c.importer_group} -> {c.imported_group}" for c in found)
    for pair, n in pairs.most_common():
        print(f"{pair:20} {n}")
    assert sum(pairs.values()) == len(cg.load_allowlist())
    assert not [p for p in pairs if p.startswith("hobby")], "hobby imports only base"


# ── the mechanics ────────────────────────────────────────────────────────────


def test_group_is_the_nearest_entry() -> None:
    gm = cg.GroupMap(
        modules={"a": "base", "a.b": "life", "a.b.c": "factory"},
        tables={},
        routers={},
        external_tables={},
        wiring=set(),
        allowed={},
    )
    assert cg.group_of("a.b.c.d", gm) == "factory"
    assert cg.group_of("a.b.x", gm) == "life"
    assert cg.group_of("a.z", gm) == "base"
    assert cg.group_of("q", gm) is None


def test_imports_resolve_relative_and_skip_type_checking(tmp_path: Path) -> None:
    path = tmp_path / "mod.py"
    path.write_text(
        "from typing import TYPE_CHECKING\n"
        "from .sib import thing\n"
        "from pkg.other import sub\n"
        "if TYPE_CHECKING:\n"
        "    from pkg.hidden import X\n"
        "def f():\n"
        "    import pkg.late\n",
        encoding="utf-8",
    )
    known = {"pkg", "pkg.sib", "pkg.other", "pkg.other.sub", "pkg.hidden", "pkg.late"}
    got = cg.imports_of("pkg.mod", path, known)
    assert set(got) == {"pkg.sib", "pkg.other.sub", "pkg.late"}
