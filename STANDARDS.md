# Life Graph — Code Standards

Every change follows these standards. Agents get this file with every task and reviewers check changes
against it (`life_graph/services/dev/quality/standards.py`); `CLAUDE.md`, `AGENTS.md` and `CHARTER.md` hold
the architecture and the reasons. The quality gates (complexity, duplication, size, security patterns,
secrets, dependencies, the import-linter contracts) enforce part of it: a change may not make a touched file
worse. Change a standard only on purpose, in its own commit.

## Naming

- The package is `life_graph/` (underscore); the repo is `life-graph`. Modules, functions and variables are
  `snake_case`, classes `PascalCase`, constants and settings `UPPER_CASE` / `lower_snake` pydantic fields.
- Names use the domain's words (memory, tenant, persona, driver, verifier, approval, project), the same
  word for the same thing in code, API, events and docs.
- Settings are `LIFE_GRAPH_<NAME>` env vars on a field in the right `life_graph/config/` domain module.
- A verifier, event, job or table name says what it is about (`no_secrets_in_diff`, `quality_snapshots`).

## Structure

- Layers: `api/` (routes only) → `services/` (business logic, one domain package each) → `storage/` /
  `models/`. `core/` never imports `api/`; the import-linter contracts in `pyproject.toml` are enforced.
- New code goes in a domain package (`services/dev/`, `services/memory/`, ...); shared singletons come from
  `life_graph/runtime.py`, never from module-level construction in a route file.
- Cross-cutting behaviour is event-driven: fire an `EventType` and subscribe; don't call into another
  domain's internals.
- Schema-less core: facts live in JSONB `properties` with dynamic tags; no hardcoded type/domain enums.
- A new table: a model in its domain module under `models/`, re-exported from `models/db.py`, one Alembic
  migration (single head), `tenant_id` on the table, and a class in `scripts/move_tenant_data.py`.
- Functions stay under ~100 lines and a cyclomatic complexity of 15; a large file may shrink but never grow.
  Split by responsibility into sibling modules and keep the old import path working.

## Error handling

- Fail closed: a check, gate or tool that could not run is *inconclusive* / *unverified*, never a pass.
- Raise specific exceptions with a message that says what failed and what to do; routes turn them into an
  HTTP status with a plain `detail` (422 names the bad field, 404 the missing thing, 503 the unavailable
  dependency).
- Catch broadly only at a boundary (a cron job, a background task, one item of a batch) and then log with
  `exc_info=True` and a `# noqa: BLE001 -- why` comment. Never `except: pass`.
- Every DB query filters by `tenant_id`; a query that forgets it is a cross-tenant data leak.

## Logging

- `logger = logging.getLogger(__name__)` per module; no `print` in `life_graph/`.
- `info` for state changes worth reading in the morning, `warning` for a degraded path that kept going,
  `error` for something that needs a person. Use `%s` arguments, not f-strings, in log calls.
- Never log secrets, tokens, `.env` values, prompt contents with personal data, or memory text. Evidence
  names the file, line and rule, never the matched value.

## Tests

- Unit tests in `tests/unit/` run without Postgres (pgvector is mocked in `conftest.py`); code that queries
  the DB or calls git uses `tests/unit/fakes.py`. Integration tests in `tests/integration/`.
- API tests use `httpx.AsyncClient` + `ASGITransport` with tenant headers. Defensive: accept 500 when the DB
  is unreachable, never 422 for valid input.
- Each behaviour change ships with a test that fails without it; a fix starts from the failing test.
- Never weaken, skip or delete a test to get a change through (`no_test_weakening` checks this).
- Run `ruff check`, `ruff format --check`, `mypy` and the related pytest suites before opening a PR.

## Comments and documentation

- Module docstrings say what the module is for, where it sits in the system and the decisions behind it
  (with the date or incident: "2026-12-01: load 33 ..."). Public functions and classes get docstrings.
- Comments explain why: the constraint, the incident, the owner's decision. Not what the next line does.
- `docs/STATE.md` is generated (`scripts/gen_state.py`); never hand-edit it. Specs live in `docs/specs/`.

## Security

- Agent-written code runs only in the verifier sandbox; the worktree is the agent's, so settings that
  judge it come from the registry, never from files in the worktree.
- Secrets come from the environment or the vault; never print `.env` values, even in a debug session.
- SQL through SQLAlchemy with bound parameters; subprocesses with argv lists, a timeout and a minimal env.
- New dependencies are pinned in `pyproject.toml`/`uv.lock`, permissively licensed and free of known CVEs.

## Commits

- One focused change per PR, squash-merged; subject `type(scope): what changed` under 72 characters
  (`feat(dev): quality gates in the verifier chain`), body with the why and how it was verified.
- Never commit `.env`, credentials, `logs/`, `.run/` or generated caches; never force-push shared branches.
- Agent-authored commits end with their `Co-Authored-By` line.
