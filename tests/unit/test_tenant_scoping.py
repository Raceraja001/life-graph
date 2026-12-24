"""Queries on tenant-scoped models must filter by tenant.

There is no automatic scoping in this codebase — no ``with_loader_criteria``,
no ``do_orm_execute`` listener. Every query filters by hand, so a forgotten
filter is a silent cross-tenant read, and the endpoint returns 200.

Four such leaks were found in the nightly consolidation pipeline. A scan then
found thirty more across services, the API and the kernel, including:

    IdentityService.get_current_identity()   every tenant's identity memories
    IdentityService.get_timeline()           every tenant's belief history
    IntentionService.list_pending()          every tenant's pending intentions
    IntentionService.expire_overdue()        UPDATE across every tenant
    list_sessions()                          every tenant's sessions
    match_procedures()                       every tenant's procedures

Demonstrated before fixing: tenant A calling get_current_identity() received
tenant B's memories.

The check is deliberately coarse — it asks whether a function that queries a
tenant-scoped model mentions tenancy anywhere at all, which a real filter
always does (directly or via get_current_tenant_id()). It cannot verify the
filter is correct, only that tenancy was considered. Genuinely cross-tenant
code is allowlisted by name below, with a reason, rather than being tolerated
by a check loose enough to miss real leaks.
"""

from __future__ import annotations

import ast
import contextlib
import importlib
import pathlib
import uuid
import warnings
from types import SimpleNamespace

import pytest

import life_graph.models.db
from life_graph.core.tenant import get_scoped, tenant_scope
from life_graph.models.db import Base, Project

_ROOT = pathlib.Path(life_graph.models.db.__file__).resolve().parents[1]

# (module suffix, function name) -> why it is legitimately cross-tenant
_INTENTIONAL_GLOBAL: dict[tuple[str, str], str] = {
    ("services/llm/offers.py", "refresh_adopted"): (
        "the free cloud model list is the instance's, not a tenant's: adopted "
        "models (free public models, no tenant data) from any tenant join it"
    ),
    ("workers/tasks.py", "run_all_consolidations"): "tenant discovery — selects distinct tenant_id",
    (
        "services/dev/deploy/rollout.py",
        "routes",
    ): "the runner serves every tenant's products on one host",
    (
        "services/dev/deploy/rollout.py",
        "free_port",
    ): "the runner serves every tenant's products on one host",
    (
        "services/dev/deploy/rollout.py",
        "_make_room",
    ): "the runner serves every tenant's products on one host",
    (
        "services/dev/deploy/rollout.py",
        "reconnect",
    ): "the runner serves every tenant's products on one host",
    (
        "services/dev/deploy/rollout.py",
        "recover",
    ): "the runner serves every tenant's products on one host",
    (
        "services/dev/deploy/watch.py",
        "clean_removed",
    ): "the runner serves every tenant's products on one host",
    (
        "services/dev/deploy/watch.py",
        "work_one",
    ): "the runner serves every tenant's products on one host",
    ("services/dev/deploy/rollout.py", "save"): "the runner's own row, by primary key",
    ("services/dev/deploy/rollout.py", "go_live"): "the runner's own row, by primary key",
    (
        "services/dev/deploy/flow.py",
        "supersede",
    ): "the approval of a release its caller read under the tenant",
    ("services/dev/tasks.py", "_running_counts"): (
        "the runner's claim-time WIP check: counts running tasks per tenant and "
        "project to decide what may start; returns counts, never task data"
    ),
    ("services/dev/runner.py", "_mark_cancelled"): (
        "the runner writes the final status of a task it is itself running, by the id "
        "it claimed; tenancy was checked when the cancel was requested"
    ),
    ("services/dev/runtime_health.py", "collect"): (
        "deployment-level health of the one dev-task runner (it claims across tenants): "
        "lock holder, lease ages, queue depth and failure counts; returns counts and "
        "issue codes only, never task data"
    ),
    ("kernel/recovery.py", "fail_interrupted_kernel_tasks"): (
        "startup recovery of the one database's abandoned kernel tasks, every "
        "tenant's: fails rows far past their own timeout, returns a count only"
    ),
    ("services/dev/task_runtime.py", "sweep_orphans"): (
        "runner-process cleanup: reads only the ids of running tasks across all "
        "tenants so no tenant's live container is removed; returns no task data"
    ),
    ("workers/tasks.py", "run_all_merge_suggestions"): "tenant discovery",
    ("workers/tasks.py", "run_all_research"): "tenant discovery",
    ("workers/tasks.py", "run_nightly_self_heal"): "tenant discovery",
    ("workers/tasks.py", "run_watchers"): "tenant discovery, then scopes per tenant",
    ("workers/tasks.py", "run_daily_digest"): "tenant discovery",
    ("workers/tasks.py", "run_daily_brief"): "tenant discovery",
    ("workers/tasks.py", "decay_trust_scores"): "tenant discovery",
    ("workers/tasks.py", "failure_pattern_mining"): "tenant discovery",
    ("workers/decay.py", "run_all_decay_sweeps"): "tenant discovery",
    ("workers/cleanup.py", "cleanup_memories_all"): "tenant discovery",
    ("services/observability.py", "system"): (
        "deployment-level queue depth: the dev-task runner is one per database and "
        "claims across tenants, so its queued/running counts are global (counts only)"
    ),
    ("connectors/store.py", "purge_expired"): (
        "nightly retention across every tenant: deletes by age and by disabled account"
    ),
    ("services/dev/tasks.py", "fail_interrupted"): (
        "startup recovery — a restarted API abandons in-process dev tasks of every "
        "tenant; only rows with properties.kind == dev_task are touched"
    ),
    ("services/dev/outcomes.py", "sync_all"): (
        "cron discovery of opened agent PRs across tenants; each approval row "
        "carries its own tenant_id and is processed under it"
    ),
    ("services/dev/outcomes.py", "settle_local_merges"): (
        "same cron as sync_all: approved local-merge PR approvals across tenants; "
        "record_outcome reads each row's own tenant_id"
    ),
    ("services/approvals.py", "retry_auto_merges"): (
        "same cron as sync_all: pending driver_merge approvals across tenants; "
        "maybe_auto_merge reads each row's own tenant_id for the trust record"
    ),
    ("services/dev/tasks.py", "claim_next_queued"): (
        "single queue runner for the process; the claimed row carries its own "
        "tenant_id and the task runs under that tenant's context"
    ),
    ("services/dev/landing_hold.py", "landing_projects"): (
        "read by claim_next_queued, the one queue runner for every tenant; returns "
        "project ids only, and a project belongs to one tenant"
    ),
    ("services/dev/landing_hold.py", "show_wait"): (
        "same claim pass: writes the wait reason on queued tasks of those projects"
    ),
    ("services/dev/suggestions.py", "run_nightly"): (
        "cron discovery of opted-in projects across tenants; each project is "
        "processed under its own tenant context"
    ),
    ("autonomy/approvals/service.py", "check_expirations"): (
        "system cron with no tenant context; sweeps every tenant in one pass"
    ),
    ("autonomy/approvals/service.py", "send_escalations"): (
        "system cron with no tenant context; sweeps every tenant in one pass"
    ),
    ("autonomy/approvals/service.py", "expire_stale"): (
        "system cron with no tenant context; sweeps every tenant in one pass"
    ),
    ("autonomy/approvals/service.py", "reconcile_feed_copies"): (
        "same cron as check_expirations: joins each feed copy to its queue entry on "
        "tenant_id, and closes it under that row's own tenant"
    ),
    # A Telegram update arrives with a chat id and nothing else. These lookups are
    # what *establish* the tenant, so they cannot filter by one — the binding row
    # is the answer, not the query key. The chat id is the scope: a partial unique
    # index guarantees at most one active binding per chat, so this can never
    # return another tenant's row by accident.
    ("services/notifications/telegram_binding.py", "_active_binding_for_chat"): (
        "resolves chat_id -> tenant; filtering by tenant would beg the question"
    ),
    ("services/notifications/telegram_binding.py", "touch"): (
        "keyed by chat_id, which the partial unique index scopes to one tenant"
    ),
    ("services/notifications/telegram_binding.py", "purge_expired_codes"): (
        "housekeeping sweep of expired codes across every tenant, like the crons above"
    ),
    ("self_improving/optimizer_service.py", "_finish"): (
        "run_id is always the row optimize() created for its tenant, never caller input"
    ),
}


@pytest.fixture(scope="module")
def tenanted_models() -> set[str]:
    warnings.filterwarnings("ignore")
    for path in sorted(_ROOT.rglob("*.py")):
        parts = path.relative_to(_ROOT.parent).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        with contextlib.suppress(Exception):
            importlib.import_module(".".join(parts))

    models = {
        mapper.class_.__name__
        for mapper in Base.registry.mappers
        if "tenant_id" in {attr.key for attr in mapper.attrs}
    }
    assert len(models) >= 58, f"only {len(models)} tenant-scoped models seen"
    return models


def _queried_models(fn: ast.AST, tenanted: set[str]) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(fn):
        if not isinstance(node, ast.Call):
            continue
        # session.get(Model, pk) looks up by primary key alone, so it is never scoped.
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and node.args
            and isinstance(node.args[0], ast.Name)
            and node.args[0].id in tenanted
        ):
            found.add(node.args[0].id)
            continue
        if not (isinstance(node.func, ast.Name) and node.func.id in ("select", "update", "delete")):
            continue
        for arg in node.args:
            if isinstance(arg, ast.Name) and arg.id in tenanted:
                found.add(arg.id)
            elif (
                isinstance(arg, ast.Attribute)
                and isinstance(arg.value, ast.Name)
                and arg.value.id in tenanted
            ):
                found.add(arg.value.id)
    return found


@pytest.mark.parametrize(
    "source",
    [
        "async def f(session, pk): return await session.get(Memory, pk)",
        "async def f(self, pk): return await self.session.get(Memory, pk)",
        "async def f(db, pk): return await db.get(Memory, pk)",
    ],
)
def test_primary_key_lookups_count_as_queries(source):
    assert _queried_models(ast.parse(source), {"Memory"}) == {"Memory"}


def test_a_get_on_an_unscoped_model_or_a_dict_is_not_a_query():
    source = "def f(session, d, pk): return session.get(Other, pk), d.get('Memory', pk)"
    assert _queried_models(ast.parse(source), {"Memory"}) == set()


class _FakeSession:
    def __init__(self, record):
        self.record = record
        self.executed = 0

    async def get(self, model, pk):
        return self.record

    async def execute(self, stmt):
        self.executed += 1


class _Untenanted:
    """A model with no tenant_id column."""


class TestGetScoped:
    async def test_returns_the_tenants_own_record(self):
        record = SimpleNamespace(tenant_id="a")
        assert await get_scoped(_FakeSession(record), Project, uuid.uuid4(), "a") is record

    async def test_another_tenants_record_raises(self):
        session = _FakeSession(SimpleNamespace(tenant_id="b"))
        with pytest.raises(LookupError):
            await get_scoped(session, Project, uuid.uuid4(), "a")

    async def test_a_missing_record_is_none(self):
        assert await get_scoped(_FakeSession(None), Project, uuid.uuid4(), "a") is None

    async def test_defaults_to_the_current_tenant(self):
        session = _FakeSession(SimpleNamespace(tenant_id="b"))
        with tenant_scope("b"):
            assert await get_scoped(session, Project, uuid.uuid4()) is session.record
        with tenant_scope("a"), pytest.raises(LookupError):
            await get_scoped(session, Project, uuid.uuid4())

    async def test_an_explicit_tenant_beats_the_current_one(self):
        session = _FakeSession(SimpleNamespace(tenant_id="b"))
        with tenant_scope("a"):
            assert await get_scoped(session, Project, uuid.uuid4(), "b") is session.record

    async def test_no_tenant_anywhere_fails_closed(self):
        session = _FakeSession(SimpleNamespace(tenant_id="b"))
        with pytest.raises(RuntimeError):
            await get_scoped(session, Project, uuid.uuid4())

    async def test_a_model_without_tenancy_is_unchecked(self):
        record = _Untenanted()
        assert await get_scoped(_FakeSession(record), _Untenanted, 1, "a") is record


async def test_another_tenants_project_never_sets_pr_mode():
    from life_graph.services.dev.local_merge import pr_mode

    project = SimpleNamespace(tenant_id="b", scan_metadata={"pr_mode": "local"})
    assert await pr_mode(_FakeSession(project), str(uuid.uuid4()), "b") == "local"
    assert await pr_mode(_FakeSession(project), str(uuid.uuid4()), "a") == "github"


async def test_promotion_ignores_another_tenants_candidate():
    """It must neither activate the foreign prompt nor retire the tenant's live one."""
    from life_graph.services.approvals import ApprovalService

    candidate = SimpleNamespace(tenant_id="b", is_active=False)
    session = _FakeSession(candidate)
    appr = SimpleNamespace(
        source_ref=str(uuid.uuid4()),
        payload={"candidate_version_id": str(uuid.uuid4()), "task_type": "t"},
        resolution_note=None,
    )

    await ApprovalService(session)._apply_promotion("a", appr, True, "owner")

    assert candidate.is_active is False
    assert session.executed == 0


def test_tenant_scoped_queries_consider_tenancy(tenanted_models):
    unscoped: list[str] = []

    for path in sorted(_ROOT.rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError:
            continue

        rel = str(path.relative_to(_ROOT))
        for fn in ast.walk(tree):
            if not isinstance(fn, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            if "tenant" in ast.dump(fn).lower():
                continue

            key = next(
                (k for k in _INTENTIONAL_GLOBAL if rel.endswith(k[0]) and fn.name == k[1]),
                None,
            )
            if key is not None:
                continue

            models = _queried_models(fn, tenanted_models)
            if models:
                unscoped.append(f"{rel}::{fn.name}() queries {sorted(models)}")

    assert not unscoped, (
        "queries on tenant-scoped models with no mention of tenancy:\n  "
        + "\n  ".join(sorted(unscoped))
        + "\n\nAdd the filter, or allowlist it in _INTENTIONAL_GLOBAL with a reason."
    )


def test_allowlist_entries_still_exist(tenanted_models):
    """A stale allowlist silently re-permits an unscoped query."""
    missing: list[str] = []
    for (module_suffix, fn_name), _reason in _INTENTIONAL_GLOBAL.items():
        path = _ROOT / module_suffix
        if not path.exists():
            missing.append(f"{module_suffix} (file gone)")
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {
            n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
        }
        if fn_name not in names:
            missing.append(f"{module_suffix}::{fn_name} (function gone)")

    assert not missing, "allowlist entries that no longer exist:\n  " + "\n  ".join(missing)


def test_no_automatic_tenant_scoping_exists(tenanted_models):
    """Pins the premise: if global scoping is ever added, this check is redundant.

    Manual filtering is only necessary because nothing applies tenancy
    automatically. Someone adding a with_loader_criteria hook should see this
    fail and reconsider the whole approach rather than leaving it in place.
    """
    hooks = []
    for path in sorted(_ROOT.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        for marker in ("with_loader_criteria", "do_orm_execute"):
            if marker in text:
                hooks.append(f"{path.relative_to(_ROOT)}: {marker}")

    assert not hooks, (
        "automatic tenant scoping may now exist:\n  "
        + "\n  ".join(hooks)
        + "\nIf so, the manual filters and this test should be revisited."
    )
