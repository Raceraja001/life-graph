"""Egress infra failures: evidence, classification and one delayed retry; rejected
tasks leave the night shift; TODOs quoted in test fixtures are not TODOs.

1. The task runtime keeps its egress proxy's audit (services/dev/egress_audit.py)
   in the runtime metadata before teardown removes the proxy; ``ERR_PROXY_TUNNEL``
   or a denial of an allowlisted host is ``infra`` (climb_audit, failure_causes);
   the dispatcher parks such a run once for ``driver_infra_retry_minutes`` and
   re-runs it on the same driver (drivers/run_health._decide_infra_retry).
2. A task whose PR was already rejected may be dismissed (services/dev/tasks.py),
   without overwriting the outcome row's rejection.
3. The TODO collectors skip matches inside string literals and fixture dirs.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

import life_graph.drivers.review_stages as rs_mod
from life_graph.config import settings
from life_graph.core.budget import BudgetDecision
from life_graph.drivers import climb_audit
from life_graph.drivers.base import ContextPacket, DriverResult
from life_graph.drivers.dispatcher import TaskDispatcher, _DispatchRun
from life_graph.services import night_shift
from life_graph.services.dev import egress_audit, failure_causes, task_events
from life_graph.services.dev import suggestions as ds
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.automation import sources as automation_sources
from life_graph.services.dev.sandbox import SandboxResult

TUNNEL = (
    "API Error: Couldn't connect through your proxy (ERR_PROXY_TUNNEL) -- "
    "the proxy refused the tunnel"
)
PROXY_LOG = "\n".join(
    [
        "2026-11-29 20:30:01,100 INFO life_graph.services.browser_egress_proxy "
        "browser egress proxy serving on 0.0.0.0:3128 (fence: https://api.anthropic.com, ports: 443)",
        "2026-11-29 20:30:05,200 WARNING life_graph.services.browser_egress_proxy "
        "egress denied tenant=- errand=- CONNECT api.anthropic.com:443: "
        "api.anthropic.com does not resolve",
        "2026-11-29 20:30:06,300 WARNING life_graph.services.browser_egress_proxy "
        "egress denied tenant=- errand=- CONNECT evil.example:443: "
        "evil.example is not inside the approved origins",
        "2026-11-29 20:30:07,400 INFO life_graph.services.browser_egress_proxy "
        "egress upstream https://api.anthropic.com (pinned 160.79.104.10) unreachable: TimeoutError",
    ]
)


# ── 1a. Evidence ─────────────────────────────────────────────


def test_parse_log_keeps_destination_verdict_and_reason_only():
    audit = egress_audit.parse_log(PROXY_LOG, ["api.anthropic.com"])
    assert audit["lines"] == 4 and audit["denied"] == 2 and audit["unreachable"] == 1
    first, second, third = audit["records"]
    assert first == {
        "at": "2026-11-29 20:30:05,200",
        "destination": "api.anthropic.com:443",
        "verdict": "denied",
        "reason": "api.anthropic.com does not resolve",
        "allowlisted": True,
    }
    assert second["verdict"] == "denied" and "allowlisted" not in second
    assert third["verdict"] == "upstream_unreachable" and third["allowlisted"] is True
    assert audit["allowlisted_denials"] == 2
    assert set().union(*(r.keys() for r in audit["records"])) <= {
        "at", "destination", "verdict", "reason", "allowlisted",
    }  # fmt: skip


def test_parse_log_keeps_only_the_tail_and_dedupes_the_shutdown_summary():
    many = "\n".join(
        "2026-11-29 20:30:05,200 WARNING x egress denied tenant=- errand=- "
        f"CONNECT h{i}.test:443: h{i}.test does not resolve"
        for i in range(80)
    )
    assert egress_audit.parse_log(many)["lines"] == egress_audit.TAIL_LINES
    summary = (
        "2026-11-29 20:30:05,200 WARNING x egress denied tenant=- errand=- "
        "CONNECT a.test:443: a.test does not resolve\n"
        "2026-11-29 20:31:00,000 INFO x denied egress: CONNECT a.test:443: a.test does not resolve"
    )
    assert egress_audit.parse_log(summary)["denied"] == 1


def test_infra_reason_from_the_error_or_the_audit():
    assert egress_audit.infra_reason(TUNNEL, {}) is not None
    assert egress_audit.infra_reason("tests failed", {}) is None
    md = {"runtime": {"egress_audit": egress_audit.parse_log(PROXY_LOG, ["api.anthropic.com"])}}
    assert "does not resolve" in egress_audit.infra_reason("exit code 1", md)
    # A denial of a host off the allowlist is the fence working, not infra.
    off = {"runtime": {"egress_audit": egress_audit.parse_log(PROXY_LOG, ["other.test"])}}
    assert egress_audit.infra_reason("exit code 1", off) is None


class _Docker:
    def __init__(self, logs: SandboxResult | None = None):
        self.calls: list[list[str]] = []
        self.logs = logs or SandboxResult(0, "", PROXY_LOG)

    async def __call__(self, argv, *, timeout, container=None, env=None, on_stdout_line=None):
        self.calls.append(list(argv))
        if argv[:2] == ["docker", "logs"]:
            return self.logs
        if argv[:3] == ["docker", "network", "inspect"] and "--format" in argv:
            return SandboxResult(0, "true|isolated\n", "")
        if argv[:3] == ["docker", "image", "inspect"]:
            return SandboxResult(0, "sha256:abc\n", "")
        if argv[:2] == ["docker", "run"] and "--detach" not in argv:
            return SandboxResult(1, '{"result": "x", "is_error": true}', "")
        return SandboxResult(0, "", "")


@pytest.fixture
def roots(tmp_path, monkeypatch):
    from life_graph.services.dev import sandbox

    monkeypatch.setattr("tempfile.gettempdir", lambda: str(tmp_path / "tmp"))
    monkeypatch.setattr(settings, "verifier_sandbox_cache_dir", str(tmp_path / "cache" / "envs"))
    worktree = tmp_path / "tmp" / "lg-tenants" / "t1" / "lg_dispatch_x" / "wt_1"
    worktree.mkdir(parents=True)
    creds = sandbox.driver_creds_root() / uuid.uuid4().hex
    creds.mkdir(parents=True)
    return {"worktree": worktree, "creds": creds}


def _req(roots):
    from life_graph.services.dev import task_runtime

    return task_runtime.RuntimeRequest(
        task_id=str(uuid.uuid4()), tenant_id="t1", driver="claude_code",
        image="life-graph-claude-driver:test", command=("/usr/local/bin/claude", "-p", "hi"),
        workspace=roots["worktree"], credentials=roots["creds"],
        egress_allowlist=("api.anthropic.com",), timeout=60,
    )  # fmt: skip


async def test_the_runtime_keeps_the_proxy_audit_before_removing_it(roots):
    from life_graph.services.dev import task_runtime

    docker = _Docker()
    out = await task_runtime.DockerTaskRuntime(docker).run(_req(roots))
    audit = out.metadata["egress_audit"]
    assert audit["allowlisted_denials"] == 2 and audit["captured_at"]
    proxy = out.metadata["proxy"]
    logs = docker.calls.index(["docker", "logs", "--tail", "50", proxy])
    removed = docker.calls.index(["docker", "rm", "-f", proxy])
    assert logs < removed


async def test_a_docker_logs_error_is_recorded_not_raised(roots):
    from life_graph.services.dev import task_runtime

    docker = _Docker(logs=SandboxResult(1, "", "Error: No such container"))
    out = await task_runtime.DockerTaskRuntime(docker).run(_req(roots))
    assert "No such container" in out.metadata["egress_audit"]["error"]
    assert out.metadata["teardown"]["ok"]


# ── 1b. Classification ───────────────────────────────────────


def test_a_tunnel_refusal_is_an_infra_failure():
    assert failure_causes.classify(status="failed", error=TUNNEL)["cause"] == "egress_refused"
    kw = dict(failed_gates=[], inconclusive=False, review_verdict=None)
    assert climb_audit.failure_class(outcome="failed", error=TUNNEL, **kw) == "infra"
    md = {"runtime": {"egress_audit": egress_audit.parse_log(PROXY_LOG, ["api.anthropic.com"])}}
    assert climb_audit.failure_class(outcome="failed", error="exit 1", metadata=md, **kw) == "infra"
    assert climb_audit.failure_class(outcome="failed", error="exit 1", **kw) == "capability"


# ── 1c. One delayed retry, same driver ───────────────────────


class _Driver:
    name = "claude_code"
    supports_resume = False

    def cost_per_task(self) -> float:
        return 0.0


def _run(result: DriverResult) -> _DispatchRun:
    task_id = str(uuid.uuid4())
    run = _DispatchRun(
        tenant_id="t1", task_id=task_id, instruction="health check", task_type="code",
        persona_name=None, session=None, cost_cap_usd=2.0, interactive=False,
        spec_first=False, acceptance_tests=None,
    )  # fmt: skip
    run.packet = ContextPacket(
        task_id=uuid.UUID(task_id), tenant_id="t1", task_type="code", instruction="x"
    )
    run.driver = _Driver()
    run.result = result
    return run


@pytest.fixture
def disp(monkeypatch):
    d = TaskDispatcher(session_factory=lambda: None, reviewer=object())
    rec: dict = {"events": [], "task_events": [], "used": 0}

    async def _emit(event_type, payload):
        rec["events"].append((event_type, payload))

    def _task_event(tenant_id, task_id, kind, content="", *, data=None, source="runner"):
        rec["task_events"].append({"kind": kind, "content": content, "data": data or {}})

    async def _paused(_t):
        return rec.get("paused", False)

    async def _authorize(*_a, **_k):
        if rec.get("budget_denied"):
            return BudgetDecision(False, False, "monthly cap reached", 10.0, 10.0, 0.0)
        return BudgetDecision(True, False, "ok", 0.0, 10.0, 10.0)

    async def _used(_run):
        return rec["used"]

    monkeypatch.setattr(d, "_emit", _emit)
    monkeypatch.setattr(d, "_infra_retries_used", _used)
    monkeypatch.setattr(task_events, "emit", _task_event)
    monkeypatch.setattr(rs_mod, "autonomy_stopped", _paused)
    monkeypatch.setattr(rs_mod.governor, "authorize", _authorize)
    monkeypatch.setattr(settings, "driver_infra_retry_minutes", 30)
    return d, rec


def _rounds(rec):
    return [e for e in rec["task_events"] if e["data"].get("kind") == "infra_retry"]


async def test_an_infra_failure_parks_for_30_minutes_on_the_same_driver(disp):
    d, rec = disp
    run = _run(DriverResult(success=False, error=TUNNEL, metadata={"exit_status": "failed"}))
    before = datetime.now(UTC)
    await d._decide_infra_retry(run)
    park = run.result.metadata["park"]
    assert park["infra"] is True and park["driver"] == "claude_code"
    assert park["failure_class"] == "infra" and "ERR_PROXY_TUNNEL" in park["reason"]
    resume = datetime.fromisoformat(park["resume_at"].replace("Z", "+00:00"))
    assert timedelta(minutes=29) < resume - before < timedelta(minutes=31)
    (round_,) = _rounds(rec)
    assert round_["data"]["reason"] == park["reason"] and round_["data"]["of"] == 1
    assert run.autonomy["run_health"][0]["kind"] == "infra_retry"
    assert dev_tasks.final_status(run.result) == dev_tasks.PARKED


async def test_only_one_infra_retry_per_task(disp):
    d, rec = disp
    rec["used"] = 1
    run = _run(DriverResult(success=False, error=TUNNEL))
    await d._decide_infra_retry(run)
    assert "park" not in (run.result.metadata or {})
    assert _rounds(rec)[0]["data"]["skipped"]


@pytest.mark.parametrize("gate", ["paused", "budget_denied"])
async def test_the_retry_respects_the_kill_switch_and_budget(disp, gate):
    d, rec = disp
    rec[gate] = True
    run = _run(DriverResult(success=False, error=TUNNEL))
    await d._decide_infra_retry(run)
    assert "park" not in (run.result.metadata or {})
    assert _rounds(rec)[0]["data"]["skipped"]


async def test_no_retry_for_other_failures_success_or_when_off(disp, monkeypatch):
    d, rec = disp
    for result in (
        DriverResult(success=False, error="tests failed"),
        DriverResult(success=True, output="ok"),
    ):
        run = _run(result)
        await d._decide_infra_retry(run)
        assert "park" not in (run.result.metadata or {})
    monkeypatch.setattr(settings, "driver_infra_retry_minutes", 0)
    run = _run(DriverResult(success=False, error=TUNNEL))
    await d._decide_infra_retry(run)
    assert "park" not in (run.result.metadata or {}) and _rounds(rec) == []


def test_unparking_an_infra_retry_pins_the_driver_once():
    park = {"resume_at": "2026-11-29T21:00:00Z", "infra": True, "driver": "claude_code"}
    task = SimpleNamespace(
        properties={"park": park, "infra_retries": 1}, status="parked", error="x",
        started_at=None, completed_at=None, status_history=[],
    )  # fmt: skip
    dev_tasks._unpark(task, "infra retry", now=datetime.now(UTC))
    assert task.status == "queued" and task.properties["infra_retry_driver"] == "claude_code"
    assert "park" not in task.properties and task.properties["infra_retries"] == 1
    plain = SimpleNamespace(
        properties={"park": {"resume_at": "x"}}, status="parked", error=None,
        started_at=None, completed_at=None, status_history=[],
    )  # fmt: skip
    dev_tasks._unpark(plain, "plan limit reset", now=datetime.now(UTC))
    assert "infra_retry_driver" not in plain.properties


# ── 2. Rejected tasks can be dismissed ───────────────────────

TASK = str(uuid.uuid4())


def _task(props=None):
    return SimpleNamespace(
        id=uuid.UUID(TASK), status="failed", result={}, properties=props, title="t",
        instructions="t", task_type="code", project_id=None, assigned_agent="code-fixer",
        error="x", created_at=None, started_at=None, completed_at=None,
    )  # fmt: skip


def _rejected():
    return SimpleNamespace(
        id=uuid.uuid4(), kind="driver_pr", status="rejected", title="t", payload={},
        resolution_note=None, resolved_by=None, resolved_at=None,
        created_at=datetime(2026, 11, 29, tzinfo=UTC), source_ref=TASK,
    )  # fmt: skip


class _Result:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value

    def scalars(self):
        return SimpleNamespace(all=lambda: self.value)


class _Session:
    def __init__(self, task, approvals):
        self.results = [task, approvals]
        self.committed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_e):
        return False

    async def execute(self, _stmt):
        return _Result(self.results.pop(0))

    async def commit(self):
        self.committed = True


async def test_a_rejected_task_is_dismissed_and_keeps_its_rejection(monkeypatch):
    logged: list = []
    monkeypatch.setattr(dev_tasks.task_events, "emit", lambda *a, **kw: None)

    async def _record(*a, **kw):
        logged.append((a, kw))
        return True

    monkeypatch.setattr(dev_tasks.outcome_log, "record_decision", _record)
    task = _task()
    assert dev_tasks._stage(task, [_rejected()]) == "pr_rejected"
    session = _Session(task, [_rejected()])
    out = await dev_tasks.dismiss_task(
        lambda: session, "t1", TASK, by="svc", note="auto-triage", decided_by="delegate"
    )
    assert out["dismissed"] is True and session.committed
    assert task.properties["dismissed"]["decided_by"] == "delegate"
    assert dev_tasks._stage(task, [_rejected()]) == dev_tasks.DISMISSED
    assert logged == []  # the outcome row's pr_rejected decision stands


async def test_the_night_shift_drops_a_dismissed_rejected_task(monkeypatch):
    from life_graph.services.dev import tasks as t

    now = datetime.now(UTC).isoformat()
    rows = [{"id": "r", "title": "R", "status": "failed", "stage": t.DISMISSED,
             "approvals": [], "completed_at": now}]  # fmt: skip

    async def _list(_s, _t, limit=300):
        return rows

    monkeypatch.setattr(t, "list_dev_tasks", _list)
    assert (await night_shift.report(object(), "t1"))["failed"] == []


# ── 3. TODOs quoted in fixtures ──────────────────────────────


@pytest.mark.parametrize(
    ("line", "inside"),
    [
        ('      "main:src/a.ts:10:// TODO(race): fix alpha",', True),
        ("grep = 'main:src/a.ts:12:// TODO(race): fix alpha'", True),
        ("const x = `// TODO: a template`", True),
        ('x = "a \\" quote" # TODO(race): real one', False),
        ("// TODO(race): it's a real comment", False),
        ("foo()  # don't forget: TODO(race): real", False),
    ],
)
def test_inside_string(line, inside):
    at = line.find("TODO")
    assert automation_sources.inside_string(line, at) is inside


def test_todo_findings_skip_quoted_todos_and_fixture_dirs(tmp_path):
    src = tmp_path / "reconcile.test.ts"
    src.write_text(
        "const grep = [\n"
        '  "main:src/a.ts:10:// TODO(race): fix alpha",\n'
        "].join('\\n');\n"
        "// TODO: a real comment in a test file\n"
    )
    (tmp_path / "fixtures").mkdir()
    (tmp_path / "fixtures" / "sample.py").write_text("# TODO: fixture text, not work\n")
    found = ds.todo_findings(tmp_path)
    assert [f.instruction.split('"')[1] for f in found] == ["a real comment in a test file"]


def test_git_grep_skips_quoted_todos_and_fixture_paths():
    out = "\n".join(
        [
            'main:src/intake.test.ts:75:      "main:src/a.ts:10:// TODO(race): fix alpha",',
            "main:tests/fixtures/todo.py:1:# TODO(race): fixture",
            "main:app/a.py:10:# TODO(race): handle empty input",
        ]
    )
    found = automation_sources.parse_git_grep(out, "main", "TODO(race)")
    assert [c.title for c in found] == ["handle empty input (app/a.py:10)"]


def test_the_startup_bind_notice_is_not_an_audit_record():
    line = (
        "2026-11-30 05:54:02,739 WARNING x browser egress proxy is bound to 0.0.0.0:8080,"
        " which anything that can reach this interface may use as a relay."
    )
    assert egress_audit.parse_log(line)["records"] == []


def test_the_task_view_shows_the_egress_audit():
    audit = egress_audit.parse_log(PROXY_LOG, ["api.anthropic.com"])
    view = dev_tasks._runtime_view({"runtime": "task", "egress_audit": audit, "secret": "x"})
    assert view == {"runtime": "task", "egress_audit": audit}
