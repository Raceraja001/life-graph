"""Flaky-CI rerun: known-flaky evidence only, at most 3 per head, every rerun recorded."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

from life_graph.models.db import AgentTask
from life_graph.services.dev import flaky_ci, github_pr, outcome_log, outcomes, pr_watch
from life_graph.services.dev import pr_feedback_signals as sig
from life_graph.services.dev import tasks as dev_tasks
from tests.unit.fakes import FakeSession, session_factory
from tests.unit.test_phase4b_pr_watch import (
    NOW,
    SHA,
    approval,
    cfg,
    check,
    make_task,
    watch,
    world,  # noqa: F401 - fixture
)

# ── Real log snippets ─────────────────────────────────────────

NPM_404 = """\
2026-11-29T03:12:44.1Z npm ERR! code E404
2026-11-29T03:12:44.1Z npm ERR! 404 Not Found - GET https://registry.npmjs.org/@types%2fnode - Not found
2026-11-29T03:12:44.1Z npm ERR! 404
2026-11-29T03:12:44.2Z ##[error]Process completed with exit code 1.
"""
NPM_TIMEOUT = """\
npm error code ETIMEDOUT
npm error errno ETIMEDOUT
npm error network request to https://registry.npmjs.org/typescript failed, reason: connect ETIMEDOUT 104.16.2.35:443
"""
PNPM_404 = " ERR_PNPM_FETCH_404  GET https://registry.npmjs.org/left-pad: Not Found - 404\n"
PG_SHUTDOWN = """\
tests/integration/test_dev_outcomes.py::test_post_merge_ci_failure ERROR
E   sqlalchemy.exc.OperationalError: (psycopg.errors.AdminShutdown) terminating connection due to administrator command
E   server closed the connection unexpectedly
"""
PG_SHUTTING_DOWN = (
    "E   asyncpg.exceptions.CannotConnectNowError: the database system is shutting down\n"
)
TLS = """\
Run docker/login-action@v3
Error: Get "https://ghcr.io/v2/": net/http: TLS handshake timeout
"""
PIP_TLS = (
    "WARNING: Retrying ... after connection broken by 'ReadTimeoutError(\"HTTPSConnectionPool"
    "(host='files.pythonhosted.org', port=443): _ssl.c:989: The handshake operation timed out\")'"
)
GNUTLS = "fatal: unable to access 'https://github.com/x/y/': gnutls_handshake() failed: Error in the pull function.\n"
STALE_LOG = "This check run is stale and will not be completed.\n"

ASSERTION = """\
FAILED tests/unit/test_money.py::test_merchant_from - AssertionError: assert 'ACME' == 'Acme'
E       AssertionError: assert 'ACME' == 'Acme'
==== 1 failed, 812 passed in 41.20s ====
"""
RUFF = "life_graph/services/dev/x.py:12:1: F401 [*] `os` imported but unused\nFound 1 error.\n"
MYPY = 'life_graph/core/x.py:3: error: Incompatible return value type (got "int", expected "str")  [return-value]\n'
APP_404 = """\
FAILED tests/unit/test_api.py::test_get_missing - assert 404 == 200
E   httpx.HTTPStatusError: Client error '404 Not Found' for url 'http://test/api/v1/items/9'
"""
APP_TIMEOUT = (
    "E   TimeoutError: the fake upstream did not answer (ETIMEDOUT in our own retry test)\n"
)


@pytest.mark.parametrize(
    ("log", "pattern"),
    [
        (NPM_404, "npm_registry"),
        (NPM_TIMEOUT, "npm_registry"),
        (PNPM_404, "npm_registry"),
        (PG_SHUTDOWN, "postgres_shutdown"),
        (PG_SHUTTING_DOWN, "postgres_shutdown"),
        (TLS, "runner_network_tls"),
        (PIP_TLS, "runner_network_tls"),
        (GNUTLS, "runner_network_tls"),
        (STALE_LOG, flaky_ci.STALE),
    ],
)
def test_known_flaky_logs_match_with_their_line_as_evidence(log, pattern):
    m = flaky_ci.match_flaky(log)
    assert m is not None and m.pattern == pattern
    assert m.evidence and len(m.evidence) <= flaky_ci.EVIDENCE_CHARS
    assert "\n" not in m.evidence


@pytest.mark.parametrize("log", [ASSERTION, RUFF, MYPY, APP_404, APP_TIMEOUT, "", None])
def test_real_failures_never_match(log):
    assert flaky_ci.match_flaky(log) is None


def test_evidence_is_clipped_and_only_the_tail_is_scanned():
    long_line = "npm ERR! code ETIMEDOUT " + "x" * 2000
    assert len(flaky_ci.match_flaky(long_line).evidence) == flaky_ci.EVIDENCE_CHARS
    buried = PG_SHUTDOWN + "y" * (flaky_ci.LOG_TAIL_BYTES + 10)
    assert flaky_ci.match_flaky(buried) is None


def test_job_ids_and_stale_status_from_the_rollup():
    rollup = [
        {"__typename": "CheckRun", "name": "test", "conclusion": "FAILURE",
         "detailsUrl": "https://github.com/o/r/actions/runs/42/job/7"},
        {"__typename": "CheckRun", "name": "test", "conclusion": "SUCCESS"},
        {"__typename": "CheckRun", "name": "lint", "conclusion": "STALE",
         "detailsUrl": "https://github.com/o/r/actions/runs/43/job/8"},
        {"__typename": "StatusContext", "context": "deploy", "state": "ERROR"},
    ]  # fmt: skip
    jobs = flaky_ci.failed_jobs_from_rollup(rollup)
    assert [(j.name, j.run_id, j.job_id) for j in jobs] == [
        ("test", "42", "7"),
        ("lint", "43", "8"),
    ]
    assert flaky_ci.stale_match(jobs[0]).pattern == flaky_ci.STALE  # failed and succeeded
    assert flaky_ci.stale_match(jobs[1]).pattern == flaky_ci.STALE  # concluded STALE


# ── The per-head limit ────────────────────────────────────────


class FakeCi:
    def __init__(self, logs: dict[str, str | None] | None = None, fail_rerun: bool = False):
        self.logs = logs or {}
        self.reruns: list[str] = []
        self.fail_rerun = fail_rerun

    async def job_log(self, repo, job_id, cwd):
        return self.logs.get(job_id)

    async def rerun_job(self, repo, job_id, cwd):
        if self.fail_rerun:
            raise RuntimeError("HTTP 403")
        self.reruns.append(job_id)


def job(job_id="7", name="CI / test"):
    return flaky_ci.FailedJob(name, job_id=job_id, run_id="42")


async def test_three_reruns_per_head_then_refused_and_reset_on_a_new_head():
    ci = FakeCi({"7": NPM_404})
    state = None
    for n in (1, 2, 3):
        done = await flaky_ci.rerun_flaky([job()], repo="o/r", head_sha=SHA, state=state, ci=ci)
        assert [r["rerun"] for r in done.reruns] == [n]
        state = done.ledger
    entry = state["reruns"][-1]
    assert entry["pattern"] == "npm_registry" and entry["max"] == 3 and entry["job_id"] == "7"
    assert "registry.npmjs.org" in entry["evidence"] and entry["head_sha"] == SHA

    fourth = await flaky_ci.rerun_flaky([job()], repo="o/r", head_sha=SHA, state=state, ci=ci)
    assert fourth.reruns == [] and "limit" in fourth.refused["CI / test"]
    assert ci.reruns == ["7", "7", "7"]

    moved = await flaky_ci.rerun_flaky([job()], repo="o/r", head_sha="d" * 40, state=state, ci=ci)
    assert [r["rerun"] for r in moved.reruns] == [1] and moved.ledger["head_sha"] == "d" * 40


async def test_unknown_failures_are_never_rerun_and_block_the_flaky_one_beside_them():
    ci = FakeCi({"7": NPM_404, "8": ASSERTION})
    done = await flaky_ci.rerun_flaky(
        [job("7"), job("8", "CI / unit")], repo="o/r", head_sha=SHA, state=None, ci=ci
    )
    assert done.reruns == [] and ci.reruns == []
    assert done.refused["CI / unit"].startswith("unknown failure")
    assert "another failed job" in done.refused["CI / test"]
    assert done.ledger["count"] == 0


async def test_no_log_no_job_id_or_a_refused_rerun_is_not_a_rerun():
    assert (await flaky_ci.rerun_flaky([job()], repo="o/r", head_sha=SHA, state=None,
                                       ci=FakeCi({}))).reruns == []  # fmt: skip
    no_id = flaky_ci.FailedJob("deploy", job_id=None)
    out = await flaky_ci.rerun_flaky([no_id], repo="o/r", head_sha=SHA, state=None, ci=FakeCi())
    assert out.refused == {"deploy": "not a GitHub Actions job"}
    bad = await flaky_ci.rerun_flaky(
        [job()], repo="o/r", head_sha=SHA, state=None, ci=FakeCi({"7": TLS}, fail_rerun=True)
    )
    assert bad.reruns == [] and bad.ledger["count"] == 0


async def test_two_flaky_jobs_that_do_not_fit_the_limit_are_both_refused():
    ci = FakeCi({"7": NPM_404, "8": PG_SHUTDOWN})
    state = {"head_sha": SHA, "count": 2, "reruns": []}
    done = await flaky_ci.rerun_flaky(
        [job("7"), job("8", "CI / int")], repo="o/r", head_sha=SHA, state=state, ci=ci
    )
    assert done.reruns == [] and ci.reruns == []


# ── PR watch: a flaky failure is re-run instead of a coding round ──


FLAKY_VIEW = {
    "state": "OPEN",
    "mergeable": "MERGEABLE",
    "headRefOid": SHA,
    "statusCheckRollup": [
        {"__typename": "CheckRun", "name": "test", "workflowName": "CI", "conclusion": "FAILURE",
         "detailsUrl": "https://github.com/o/r/actions/runs/42/job/7"},
    ],
    "reviews": [],
    "comments": [],
}  # fmt: skip


class ViewGh:
    def __init__(self, view):
        self.view = view

    async def pr_view(self, url, cwd):
        return self.view

    async def inline_comments(self, repo, number, cwd):
        return []

    async def failed_log(self, run_id, repo, cwd):
        return "the failed log"


@pytest.fixture
def recorded(monkeypatch):
    events: list = []

    async def not_paused(_t):
        return False

    async def note(_s, tenant_id, task_id, entries):
        events.append(("outcome", task_id, len(entries)))
        return True

    monkeypatch.setattr(flaky_ci, "paused", not_paused)
    monkeypatch.setattr(outcome_log, "note_flaky_reruns", note)
    monkeypatch.setattr(
        dev_tasks.task_events, "emit", lambda *a, **k: events.append(("event", a[2], k["data"]))
    )
    return events


async def run_watch(w, row, task, ci):
    session = FakeSession(row, task, [approval(task)])
    out = await pr_watch.check_one(
        session_factory(session), "t1", row.id, cfg(on_review_comments=False), force=True,
        gh=ViewGh(FLAKY_VIEW), now=NOW, continue_fn=w["cont"], gate=w["gate"], ci=ci,
    )  # fmt: skip
    return out


async def test_pr_watch_reruns_a_flaky_job_instead_of_a_round(world, recorded, tmp_path):  # noqa: F811
    task = make_task(tmp_path)
    row = watch(task, properties={})
    ci = FakeCi({"7": NPM_404})

    out = await run_watch(world, row, task, ci)

    assert out == "rerun" and ci.reruns == ["7"] and world["sent"] == []
    assert row.state == "watching" and row.rounds == 0
    assert f"check:{SHA}:CI / test" not in (row.seen or [])  # looked at again next poll
    assert row.properties["flaky_ci"]["count"] == 1
    [entry] = task.properties["flaky_ci_reruns"]
    assert (
        entry["pattern"] == "npm_registry" and entry["rerun"] == 1 and entry["where"] == "pr_watch"
    )
    assert ("outcome", task.id, 1) in recorded
    assert any(e[0] == "event" and e[1] == "ci_rerun" for e in recorded)


async def test_pr_watch_hands_back_an_unknown_failure(world, recorded, tmp_path):  # noqa: F811
    task = make_task(tmp_path)
    row = watch(task, properties={})
    ci = FakeCi({"7": ASSERTION})

    out = await run_watch(world, row, task, ci)

    assert out == "sent" and ci.reruns == [] and len(world["sent"]) == 1
    assert "flaky_ci_reruns" not in task.properties


async def test_pr_watch_fourth_flaky_failure_on_a_head_is_handed_back(world, recorded, tmp_path):  # noqa: F811
    task = make_task(tmp_path)
    row = watch(task, properties={"flaky_ci": {"head_sha": SHA, "count": 3, "reruns": []}})
    ci = FakeCi({"7": NPM_404})

    out = await run_watch(world, row, task, ci)

    assert out == "sent" and ci.reruns == [] and len(world["sent"]) == 1


async def test_pr_watch_without_a_rerunner_is_unchanged(world, tmp_path):  # noqa: F811
    task = make_task(tmp_path)
    row = watch(task)
    out, _ = await check(world, row, task, [approval(task)])
    assert out == "sent"


async def test_kill_switch_stops_reruns(world, recorded, monkeypatch, tmp_path):  # noqa: F811
    async def stopped(_t):
        return True

    monkeypatch.setattr(flaky_ci, "paused", stopped)
    task = make_task(tmp_path)
    ci = FakeCi({"7": NPM_404})
    out = await run_watch(world, watch(task, properties={}), task, ci)
    assert out == "sent" and ci.reruns == []


# ── Post-merge check and auto-merge ───────────────────────────


def merge_approval(**payload):
    return SimpleNamespace(
        id=uuid.uuid4(), tenant_id="t1",
        payload={"merge_commit": "a" * 40, "task_id": str(uuid.uuid4()),
                 "repo_path": "/repo", "base_branch": "master", **payload},
    )  # fmt: skip


CHECK_RUNS = [
    {"id": 70, "name": "integration", "conclusion": "failure", "status": "completed",
     "app": {"slug": "github-actions"},
     "details_url": "https://github.com/o/r/actions/runs/40/job/70"},
    {"id": 71, "name": "lint", "conclusion": "success", "status": "completed"},
]  # fmt: skip


@pytest.fixture
def post_merge(monkeypatch, recorded):
    calls = {"revert": 0}

    async def status(_p):
        return "failure"

    async def runs(_p):
        return "/repo", CHECK_RUNS

    async def revert(_p):
        calls["revert"] += 1
        return {"pr_url": "https://github.com/o/r/pull/99"}

    class Notif:
        def __init__(self, **_k):
            pass

        async def create(self, *_a, **_k):
            return None

    import life_graph.kernel.notification_engine as ne

    monkeypatch.setattr(github_pr, "commit_ci_status", status)
    monkeypatch.setattr(github_pr, "commit_check_runs", runs)
    monkeypatch.setattr(github_pr, "revert_merge_commit", revert)
    monkeypatch.setattr(ne, "NotificationEngine", Notif)
    return calls


async def test_post_merge_flaky_failure_is_rerun_not_reverted(post_merge, monkeypatch):
    ci = FakeCi({"70": PG_SHUTDOWN})
    monkeypatch.setattr(flaky_ci, "CliCiJobs", lambda: ci)
    appr = merge_approval()

    report = await outcomes.check_post_merge_ci(FakeSession(), appr)

    assert report == {"status": "rerun", "reruns": ["integration"]}
    assert post_merge["revert"] == 0 and ci.reruns == ["70"]
    assert "post_merge_ci" not in appr.payload  # checked again next sync
    assert appr.payload["flaky_ci"]["reruns"][0]["pattern"] == "postgres_shutdown"


async def test_post_merge_unknown_or_fourth_failure_reverts_as_before(post_merge, monkeypatch):
    ci = FakeCi({"70": ASSERTION})
    monkeypatch.setattr(flaky_ci, "CliCiJobs", lambda: ci)
    appr = merge_approval()
    report = await outcomes.check_post_merge_ci(FakeSession(), appr)
    assert report["status"] == "failure" and post_merge["revert"] == 1 and ci.reruns == []

    ci2 = FakeCi({"70": PG_SHUTDOWN})
    monkeypatch.setattr(flaky_ci, "CliCiJobs", lambda: ci2)
    spent = merge_approval(flaky_ci={"head_sha": "a" * 40, "count": 3, "reruns": []})
    report = await outcomes.check_post_merge_ci(FakeSession(), spent)
    assert report["status"] == "failure" and post_merge["revert"] == 2 and ci2.reruns == []
    assert spent.payload["post_merge_ci"] == "failure"


async def test_auto_merge_refused_for_flaky_checks_reruns_them(recorded):
    ci = FakeCi({"7": TLS})
    appr = merge_approval(pr_url="https://github.com/o/r/pull/5", head_commit=SHA)
    err = github_pr.FailingChecksError(
        "PR #5 has failing checks: test",
        failed=["test"],
        rollup=FLAKY_VIEW["statusCheckRollup"],
        head=SHA,
    )
    reruns = await flaky_ci.landing_pass(FakeSession(), appr, err, ci=ci)
    assert [r["where"] for r in reruns] == ["auto_merge"] and ci.reruns == ["7"]
    assert appr.payload["flaky_ci"]["head_sha"] == SHA


def test_the_task_record_shape():
    task = AgentTask(id=uuid.uuid4(), tenant_id="t1", properties={})
    entry = {"check": "CI / test", "pattern": "npm_registry", "rerun": 2, "max": 3,
             "head_sha": SHA}  # fmt: skip
    assert flaky_ci.summary(entry) == f"Re-ran CI job CI / test (npm_registry), 2/3 on {SHA[:12]}"
    assert sig.check_key(SHA, "CI / test") == f"check:{SHA}:CI / test"
    assert task.properties == {}
