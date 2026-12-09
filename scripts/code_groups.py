"""The five code groups and the borders between them (docs/architecture/groups.md).

Owner's decision, 2026-12-09, step 1 of separating life-graph: draw the borders
inside the code and stop new code crossing them. Nothing moves yet. This module
reads the map (``docs/architecture/groups.yaml``) and the allow-list of today's
crossings (``docs/architecture/border-allowlist.txt``) and works out, from the
source alone (nothing is imported or run):

- which group every module under ``life_graph/``, every table and every API
  router belongs to, and what has no group;
- every import that crosses a border the rules forbid (a "violation");
- lines of code and tables per group.

``tests/unit/test_code_groups.py`` turns these into the CI checks. Run this
file to see the report, or with ``--prune-allowlist`` to strike off the
allow-list the crossings that no longer happen. Nothing here ever adds a line:
the list may only shrink.

Why AST and not import-linter, which the repo already uses for its layer
contracts: the map assigns single files as well as packages, every crossing
needs a written reason, and a crossing that disappears must be struck off the
list. import-linter would need hundreds of generated ``ignore_imports`` lines in
``pyproject.toml`` and cannot say "this module has no group". Like
import-linter (``exclude_type_checking_imports``), imports under
``if TYPE_CHECKING:`` are not counted: they cost nothing at run time.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "life_graph"
MAP_PATH = REPO_ROOT / "docs" / "architecture" / "groups.yaml"
ALLOW_PATH = REPO_ROOT / "docs" / "architecture" / "border-allowlist.txt"
GROUPS = ("base", "life", "factory", "watch", "hobby")


@dataclass
class GroupMap:
    """The parsed ``groups.yaml``."""

    modules: dict[str, str]
    tables: dict[str, str]
    routers: dict[str, str]
    external_tables: dict[str, str]
    wiring: set[str]
    allowed: dict[str, set[str]]
    life_library: set[str] = field(default_factory=set)
    aliases: dict[str, str] = field(default_factory=dict)
    opaque: set[str] = field(default_factory=set)


def load_map(path: Path = MAP_PATH) -> GroupMap:
    """Read the map and check every group named in it is one of the five."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    gm = GroupMap(
        modules=dict(raw["modules"]),
        tables=dict(raw["tables"]),
        routers=dict(raw["routers"]),
        external_tables=dict(raw.get("external_tables") or {}),
        wiring=set(raw.get("wiring") or []),
        allowed={g: set(v or []) for g, v in raw["may_import"].items()},
        life_library=set(raw.get("life_library") or []),
        aliases=dict(raw.get("aliases") or {}),
        opaque=set(raw.get("opaque_wiring") or []),
    )
    for section in (gm.modules, gm.tables, gm.routers, gm.external_tables):
        bad = {k: v for k, v in section.items() if v not in GROUPS}
        if bad:
            raise ValueError(f"unknown group in {path.name}: {bad}")
    return gm


# ── modules ──────────────────────────────────────────────────────────────────


def module_files() -> dict[str, Path]:
    """Every Python module under ``life_graph/``, dotted name -> file."""
    out: dict[str, Path] = {}
    for path in sorted((REPO_ROOT / PACKAGE).rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        parts = list(path.relative_to(REPO_ROOT).with_suffix("").parts)
        if parts[-1] == "__init__":
            parts = parts[:-1]
        out[".".join(parts)] = path
    return out


def group_of(module: str, gm: GroupMap) -> str | None:
    """The group of a module: its own entry, else its nearest package entry."""
    name = module
    while name:
        if name in gm.modules:
            return gm.modules[name]
        name = name.rpartition(".")[0]
    return None


def _is_type_checking(test: ast.expr) -> bool:
    return (isinstance(test, ast.Name) and test.id == "TYPE_CHECKING") or (
        isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING"
    )


def _import_nodes(tree: ast.AST) -> list[ast.Import | ast.ImportFrom]:
    """All import statements, at any depth, except under ``if TYPE_CHECKING:``."""
    found: list[ast.Import | ast.ImportFrom] = []

    def walk(node: ast.AST) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.If) and _is_type_checking(child.test):
                for sub in child.orelse:
                    walk_one(sub)
                continue
            walk_one(child)

    def walk_one(node: ast.AST) -> None:
        if isinstance(node, ast.Import | ast.ImportFrom):
            found.append(node)
        walk(node)

    walk(tree)
    return found


def _nearest_module(name: str, known: set[str]) -> str | None:
    while name:
        if name in known:
            return name
        name = name.rpartition(".")[0]
    return None


def imports_of(
    module: str, path: Path, known: set[str], rx: Reexports | None = None
) -> dict[str, set[str]]:
    """Modules of ``life_graph`` this module imports, each with the names it uses.

    With ``rx``, a name taken from a wiring module is followed to where it
    really comes from, including ``runtime.get_x`` used as an attribute of an
    imported wiring module.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    is_pkg = path.name == "__init__.py"
    out: dict[str, set[str]] = defaultdict(set)
    module_aliases: dict[str, str] = {}  # local name bound to a whole wiring module

    def add(target: str, name: str) -> None:
        if rx is None:
            out[target].add(name)
            return
        for real in rx.resolve(target, name):
            out[real].add(name)

    for node in _import_nodes(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                target = _nearest_module(alias.name, known)
                if target:
                    out[rx.canonical(target) if rx else target].add(alias.name.rpartition(".")[2])
                    if rx and alias.asname and rx.canonical(target) in rx.gm.wiring:
                        module_aliases[alias.asname] = rx.canonical(target)
            continue
        base = node.module or ""
        if node.level:
            anchor = module.split(".") if is_pkg else module.split(".")[:-1]
            anchor = anchor[: len(anchor) - (node.level - 1)]
            base = ".".join(anchor + ([base] if base else []))
        for alias in node.names:
            full = f"{base}.{alias.name}"
            if full in known:
                canon = rx.canonical(full) if rx else full
                out[canon].add(alias.name)
                if rx and canon in rx.gm.wiring:
                    module_aliases[alias.asname or alias.name] = canon
                continue
            target = _nearest_module(base, known)
            if target:
                add(target, alias.name)
    if module_aliases:
        for attr in ast.walk(tree):
            if (
                isinstance(attr, ast.Attribute)
                and isinstance(attr.value, ast.Name)
                and attr.value.id in module_aliases
            ):
                add(module_aliases[attr.value.id], attr.attr)
    out.pop(module, None)
    return out


def _top_level_imports(module: str, tree: ast.Module, known: set[str]) -> dict[str, str]:
    """Local name -> module, for the top-level ``import``/``from`` lines of a module."""
    out: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for alias in node.names:
                full = f"{node.module}.{alias.name}"
                target = full if full in known else _nearest_module(node.module, known)
                if target:
                    out[alias.asname or alias.name] = target
        elif isinstance(node, ast.Import):
            for alias in node.names:
                target = _nearest_module(alias.name, known)
                if target and alias.asname:
                    out[alias.asname] = target
    return out


class Reexports:
    """What a name imported from a wiring module really is.

    ``models.db`` re-exports every table class, ``runtime`` hands out every
    shared service through ``get_*`` providers, and ``api.dependencies`` is
    ``runtime`` itself. Counting ``from life_graph.models.db import DevTask``
    as an import of base would hide exactly the crossings this check is for,
    so a name taken from a wiring module is followed to the modules it comes
    from: a re-exported name to its source, a provider function to every
    module its body uses.
    """

    def __init__(self, gm: GroupMap, files: dict[str, Path]) -> None:
        self.gm = gm
        self.files = files
        self.known = set(files)
        self._cache: dict[str, tuple[ast.Module, dict[str, str], dict[str, ast.AST]]] = {}

    def canonical(self, module: str) -> str:
        """``api.dependencies`` is ``runtime`` at run time."""
        return self.gm.aliases.get(module, module)

    def _parsed(self, module: str) -> tuple[ast.Module, dict[str, str], dict[str, ast.AST]]:
        if module not in self._cache:
            tree = ast.parse(self.files[module].read_text(encoding="utf-8"))
            defs: dict[str, ast.AST] = {
                n.name: n
                for n in tree.body
                if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
            }
            self._cache[module] = (tree, _top_level_imports(module, tree, self.known), defs)
        return self._cache[module]

    def resolve(
        self, module: str, name: str, seen: frozenset[tuple[str, str]] = frozenset()
    ) -> set[str]:
        """The non-wiring modules behind ``module.name`` (``{module}`` if unknown)."""
        module = self.canonical(module)
        if (
            module not in self.gm.wiring
            or module in self.gm.opaque
            or module not in self.files
            or (module, name) in seen
        ):
            return {module}
        seen = seen | {(module, name)}
        _, imports, defs = self._parsed(module)
        if name in imports:
            target = self.canonical(imports[name])
            if f"{target}" == f"{module}.{name}" or target not in self.gm.wiring:
                return {target}
            return self.resolve(target, name, seen)
        if name in defs:
            out: set[str] = set()
            for node in ast.walk(defs[name]):
                if isinstance(node, ast.Name) and node.id != name:
                    if node.id in imports or node.id in defs:
                        out |= self.resolve(module, node.id, seen)
                elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                    for alias in node.names:
                        full = f"{node.module}.{alias.name}"
                        hit = full if full in self.known else None
                        hit = hit or _nearest_module(node.module, self.known)
                        if hit:
                            out |= self.resolve(hit, alias.name, seen)
            return out or {module}
        return {module}


@dataclass(frozen=True)
class Crossing:
    """One import from a module of one group into a module of another."""

    importer: str
    imported: str
    importer_group: str
    imported_group: str

    @property
    def key(self) -> str:
        """The allow-list key: ``importer -> imported``."""
        return f"{self.importer} -> {self.imported}"


def orm_classes(files: dict[str, Path]) -> dict[tuple[str, str], str]:
    """``(module, ClassName)`` -> table name, for every ORM class with ``__tablename__``."""
    out: dict[tuple[str, str], str] = {}
    for module, path in files.items():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            for stmt in node.body:
                if (
                    isinstance(stmt, ast.Assign)
                    and any(
                        isinstance(t, ast.Name) and t.id == "__tablename__" for t in stmt.targets
                    )
                    and isinstance(stmt.value, ast.Constant)
                ):
                    out[(module, node.name)] = str(stmt.value.value)
    return out


def _allowed(src: str, dst: str, target: str, gm: GroupMap) -> bool:
    if dst == src or dst in gm.allowed.get(src, set()):
        return True
    return src == "watch" and dst == "life" and target in gm.life_library


def crossings(gm: GroupMap) -> tuple[list[Crossing], dict[str, set[str]]]:
    """Every forbidden import between groups, and the names each one uses.

    A table class counts as its table's group, not its file's: several model
    files hold tables of more than one group (``models/agents.py``,
    ``models/assistant.py``), so ``from life_graph.models.db import DevTask``
    is an import of factory wherever the class happens to be written. Such a
    crossing is keyed ``importer -> life_graph.models.agents.DevTask``.
    """
    files = module_files()
    known = set(files)
    rx = Reexports(gm, files)
    tables_of = orm_classes(files)
    found: list[Crossing] = []
    names: dict[str, set[str]] = {}

    def note(module: str, src: str, target: str, dst: str | None, used: set[str]) -> None:
        if dst is None or _allowed(src, dst, target, gm):
            return
        c = Crossing(module, target, src, dst)
        if c.key not in names:
            found.append(c)
            names[c.key] = set()
        names[c.key] |= used

    for module, path in files.items():
        if module in gm.wiring:
            continue
        src = group_of(module, gm)
        if src is None:
            continue
        for target, used in imports_of(module, path, known, rx).items():
            plain = set()
            for name in used:
                table = tables_of.get((target, name))
                if table and table in gm.tables:
                    note(module, src, f"{target}.{name}", gm.tables[table], {name})
                else:
                    plain.add(name)
            if plain:
                note(module, src, target, group_of(target, gm), plain)
    found.sort(key=lambda c: c.key)
    return found, names


def unmapped_modules(gm: GroupMap) -> list[str]:
    """Modules that no entry of the map covers."""
    return [m for m in module_files() if group_of(m, gm) is None]


def stale_module_entries(gm: GroupMap) -> list[str]:
    """Map entries naming a module or package that no longer exists."""
    known = set(module_files())
    return sorted(
        k for k in gm.modules if k not in known and not any(m.startswith(k + ".") for m in known)
    )


# ── tables and routers ───────────────────────────────────────────────────────

_CREATE_TABLE = re.compile(r"""create_table\(\s*["']([A-Za-z0-9_]+)["']""")
_SQL_CREATE = re.compile(
    r"""CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:"?\w+"?\.)?"?([A-Za-z0-9_]+)"?""", re.I
)


def code_tables() -> set[str]:
    """Every table the code defines: ORM ``__tablename__``s and migration creates."""
    found: set[str] = set()
    for path in module_files().values():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "__tablename__" for t in node.targets)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                found.add(node.value.value)
    for path in (REPO_ROOT / "alembic" / "versions").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        found.update(_CREATE_TABLE.findall(text))
        for name in _SQL_CREATE.findall(text):
            if name.lower() not in {"if", "in"}:
                found.add(name)
    return found


def code_routers() -> set[str]:
    """Every ``name = APIRouter(...)`` in the package, as ``module:name``."""
    found: set[str] = set()
    for module, path in module_files().items():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            value = getattr(node, "value", None)
            if not isinstance(node, ast.Assign | ast.AnnAssign) or not isinstance(value, ast.Call):
                continue
            func = value.func
            fname = func.id if isinstance(func, ast.Name) else getattr(func, "attr", "")
            if fname != "APIRouter":
                continue
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name):
                    found.add(f"{module}:{t.id}")
    return found


# ── allow-list ───────────────────────────────────────────────────────────────


def load_allowlist(path: Path = ALLOW_PATH) -> dict[str, str]:
    """``importer -> imported`` -> reason, from the allow-list file."""
    out: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, _, reason = line.partition("  # ")
        out[key.strip()] = reason.strip()
    return out


def write_allowlist(found: list[Crossing], old: dict[str, str]) -> None:
    """Rewrite the allow-list with the crossings in ``found`` that it already lists.

    Only ever removes lines: a crossing that is not in ``old`` is left out, so
    it stays a test failure until the import is taken away.
    """
    found = [c for c in found if c.key in old]
    lines = [
        "# Imports that cross a border between the five code groups TODAY",
        "# (docs/architecture/groups.md). Format: importer -> imported  # reason.",
        "# This list may only shrink: tests/unit/test_code_groups.py fails on a",
        "# crossing that is not here, and on a line here that no longer happens",
        "# (strike it off: python scripts/code_groups.py --prune-allowlist).",
    ]
    by_pair: dict[str, list[Crossing]] = defaultdict(list)
    for c in found:
        by_pair[f"{c.importer_group} -> {c.imported_group}"].append(c)
    for pair in sorted(by_pair):
        lines += ["", f"# ── {pair}: {len(by_pair[pair])} ──"]
        for c in by_pair[pair]:
            lines.append(f"{c.key}  # {old[c.key]}")
    ALLOW_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ── report ───────────────────────────────────────────────────────────────────


def lines_per_group(gm: GroupMap) -> Counter[str]:
    """Physical lines of Python per group."""
    out: Counter[str] = Counter()
    for module, path in module_files().items():
        group = group_of(module, gm) or "(none)"
        out[group] += len(path.read_text(encoding="utf-8").splitlines())
    return out


def main() -> int:
    """Print the report; with ``--prune-allowlist``, strike off crossings that are gone."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prune-allowlist", action="store_true")
    args = parser.parse_args()
    gm = load_map()
    found, names = crossings(gm)
    print("unmapped modules:", unmapped_modules(gm) or "none")
    print("unmapped tables:", sorted(code_tables() - set(gm.tables)) or "none")
    print("unmapped routers:", sorted(code_routers() - set(gm.routers)) or "none")
    print("\nlines per group:")
    for g, n in lines_per_group(gm).most_common():
        print(f"  {g:8} {n:7}")
    print("\ntables per group:", dict(Counter(gm.tables.values())))
    pairs = Counter(f"{c.importer_group} -> {c.imported_group}" for c in found)
    print(f"\ncrossings: {len(found)}")
    for pair, n in pairs.most_common():
        print(f"  {pair:22} {n}")
    targets = Counter((c.imported, c.imported_group) for c in found)
    print("\nmost-imported across a border:")
    for (t, g), n in targets.most_common(15):
        print(f"  {n:4} {t} ({g})")
    importers = Counter((c.importer, c.importer_group) for c in found)
    print("\nmodules with the most crossings out:")
    for (t, g), n in importers.most_common(10):
        print(f"  {n:4} {t} ({g})")
    if args.prune_allowlist:
        write_allowlist(found, load_allowlist())
        print(f"\nwrote {ALLOW_PATH.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
