# Code groups and their borders: Feature Spec

> **Status: Built** (2026-12-09). Step 1 of separating life-graph into five groups (owner's
> decision 2026-12-09). The groups and today's numbers, in plain words:
> [docs/architecture/groups.md](../architecture/groups.md). Step 1 moves no code. Later steps
> (moving hobby's tables, then watch, then factory) get their own specs.

## Requirements

- **AC-1** Every Python module under `life_graph/`, every table the code defines (ORM models
  and migrations, both schemas) and every `APIRouter` has a group in
  `docs/architecture/groups.yaml`: one of `base`, `life`, `factory`, `watch`, `hobby`.
  GIVEN a new module, table or router with no entry, WHEN the unit tests run, THEN
  `test_every_*_has_a_group` fails and names it. *(unit)*
- **AC-2** The rules: base imports no other group; life, watch and hobby never import
  factory; factory and hobby import only base; watch imports base and, read-only, the
  modules under `life_library`. The `wiring` modules (start-up, `runtime.py`, re-exports)
  are base and exempt. *(unit: `test_the_rules_are_the_owners`)*
- **AC-3** A name imported from a wiring module counts as the module it really comes
  from (`models.db` re-exports, `runtime.get_*` providers). A table class counts as its
  table's group, not its file's. *(unit)*
- **AC-4** The ratchet: every crossing that exists today is listed in
  `docs/architecture/border-allowlist.txt` with a one-line reason. GIVEN a new crossing,
  THEN `test_no_new_border_crossing` fails. GIVEN a listed crossing that no longer
  happens, THEN `test_allowlist_only_shrinks` fails until the line is struck off
  (`python scripts/code_groups.py --prune-allowlist`, which never adds lines). *(unit)*
- **AC-5** `python scripts/code_groups.py` prints lines per group, tables per group and
  crossings per pair of groups. *(manual)*

## Design

Static analysis with `ast` (`scripts/code_groups.py`); nothing is imported. Imports
under `if TYPE_CHECKING:` are ignored, as in the import-linter contracts. import-linter
is not used for this check: the map assigns single files, each crossing needs a reason,
and a vanished crossing must be struck off. All of that would need hundreds of generated
`ignore_imports` lines.

## Tasks

- [x] Map: `docs/architecture/groups.yaml`
- [x] Allow-list of today's 149 crossings, with reasons
- [x] `scripts/code_groups.py` and `tests/unit/test_code_groups.py`
- [x] Plain-words doc with lines, tables and live rows per group
