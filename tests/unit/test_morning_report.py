"""The morning report (services/morning_report): words, facts, the daily tick, the API."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from life_graph.config import settings
from life_graph.services.dev.automation.breaker import BreakerState
from life_graph.services.morning_report import collect, service
from life_graph.services.morning_report.compose import compose
from life_graph.services.sandbox_images import RunResult

NOW = datetime(2026, 11, 30, 1, 0, tzinfo=UTC)  # 06:30 Asia/Kolkata


def _facts(**over):
    base = {
        "night_shift": {
            "merged": 2,
            "waiting": 1,
            "failed": 0,
            "dismissed": 1,
            "no_changes": 1,
            "queued": 0,
        },
        "failed_tasks": [],
        "breakers": {"tripped": 0, "open": []},
        "health_checks": [
            {"name": "race-app health check", "outcome": "completed, no changes needed"}
        ],
        "releases": [{"tag": "prod-20261129-1500", "at": "x", "label": "Measurement"}],
        "images": {"status": "healthy", "missing": [], "total": 4},
        "keep_sample": {"due": False, "unanswered": 0},
    }
    base.update(over)
    return base


# ── compose ──


def test_quiet_morning_says_nothing_needs_you():
    out = compose(_facts())
    assert out["needs_you"] == []
    assert out["summary"].startswith("Nothing needs you. Night shift: 2 merged, 1 waiting")
    assert out["lines"] == [
        "Night shift: 2 merged, 1 waiting, 0 failed, 1 dismissed (1 with no changes needed).",
        "Breakers: none tripped.",
        "race-app health check: completed, no changes needed.",
        "Releases: prod-20261129-1500.",
        "Sandbox images: all 4 present.",
    ]


def test_real_problems_and_a_due_keep_sample_need_you():
    out = compose(
        _facts(
            failed_tasks=[{"id": "t-a", "title": "Fix A"}, {"id": "t-b", "title": "Fix B"}],
            breakers={"tripped": 1, "open": ["race-app intentions"]},
            health_checks=[{"name": "race-app health check", "outcome": "failed", "bad": True}],
            releases=[],
            images={"status": "degraded", "missing": ["life-graph-verifier:node22-x"], "total": 4},
            keep_sample={"due": True, "unanswered": 8},
        )
    )
    needs = out["needs_you"]
    assert len(needs) == 5
    assert needs[0] == "2 night-shift tasks failed: Fix A, Fix B."
    assert "race-app intentions" in needs[1]
    assert needs[2] == "race-app health check failed."
    assert "life-graph-verifier:node22-x" in needs[3]
    assert "keep-or-not sample" in needs[4]
    assert out["summary"].startswith("5 things need you.")
    assert "Releases: none." in out["lines"]
    assert "Keep sample: 8 tasks to answer." in out["lines"]
    # The same items, in order, each with where a tap goes.
    items = out["needs_you_items"]
    assert [i["label"] for i in items] == needs
    assert [(i["kind"], i.get("id")) for i in items] == [
        ("night_shift", None),
        ("breaker", None),
        ("check", None),
        ("check", "sandbox-images"),
        ("keep_sample", None),
    ]


def test_need_targets_point_at_the_one_task():
    out = compose(
        _facts(
            failed_tasks=[{"id": "t-a", "title": "Fix A"}],
            health_checks=[
                {
                    "name": "race-app health check",
                    "outcome": "failed",
                    "bad": True,
                    "task_id": "t-hc",
                }
            ],
            external_checks=[
                {"id": "b-visual", "name": "visual", "ok": False, "stale": False, "summary": "x"}
            ],
        )
    )
    assert out["needs_you_items"] == [
        {"kind": "task", "id": "t-a", "label": "1 night-shift task failed: Fix A."},
        {"kind": "task", "id": "t-hc", "label": "race-app health check failed."},
        {"kind": "check", "id": "b-visual", "label": "visual failed: x."},
    ]
    assert compose(_facts())["needs_you_items"] == []


def test_no_health_check_ran():
    assert "Health check: none ran." in compose(_facts(health_checks=[]))["lines"]


# ── facts ──


@pytest.mark.parametrize(
    ("task", "outcome", "bad"),
    [
        ({"status": "completed", "stage": "no_changes"}, "completed, no changes needed", False),
        ({"status": "completed", "stage": "merged"}, "made a fix, merged", False),
        (
            {"status": "completed", "stage": "needs_review"},
            "made a change that waits for review",
            False,
        ),
        ({"status": "failed", "stage": "failed"}, "failed", True),
        ({"status": "failed", "stage": "dismissed"}, "failed (dismissed)", False),
        ({"status": "running", "stage": "running"}, "still running", False),
        (None, "ran, but its task is gone", False),
    ],
)
def test_task_outcome(task, outcome, bad):
    assert collect.task_outcome(task) == (outcome, bad)


def test_breaker_facts_count_trips_in_the_window_and_name_open_ones():
    since = NOW - timedelta(hours=24)
    states = [
        BreakerState(key="a", label="old trip", tripped=True, tripped_at=NOW - timedelta(days=3)),
        BreakerState(key="b", label="new trip", tripped=True, tripped_at=NOW - timedelta(hours=2)),
        BreakerState(key="c", label="fine"),
    ]
    assert collect.breaker_facts(states, since) == {"tripped": 1, "open": ["old trip", "new trip"]}


@pytest.mark.asyncio
async def test_release_facts_keep_tags_from_the_window(tmp_path):
    out = (
        "prod-20261130-0030\t2026-11-30T00:30:00+00:00\tReleased: Sandbox images\n"
        "prod-20261128-1000\t2026-11-28T10:00:00+00:00\tReleased: old\n"
    )

    async def runner(argv, *, timeout, cwd=None):
        assert "refs/tags/prod-*" in argv
        return RunResult(0, out, "")

    rel = await collect.release_facts(runner, tmp_path, NOW - timedelta(hours=24))
    assert rel == [
        {"tag": "prod-20261130-0030", "at": "2026-11-30T00:30:00+00:00", "label": "Sandbox images"}
    ]


# ── the daily tick ──


class _Doc:
    timezone = "Asia/Kolkata"
    schedules: list = []


class _Auto:
    def __init__(self, *_a):
        pass

    async def get_settings(self, tenant_id):
        return _Doc()


class _Session:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def commit(self):
        pass


@pytest.fixture
def tick_env(monkeypatch):
    from life_graph.services.morning_report import store

    made: dict = {"saved": [], "delivered": []}
    done: set = set()
    monkeypatch.setattr(settings, "morning_report_enabled", True)
    monkeypatch.setattr(settings, "morning_report_time", "06:30")
    monkeypatch.setattr(settings, "morning_report_tenants", "owner")
    monkeypatch.setattr(service, "SqlStore", _Auto)
    monkeypatch.setattr(service, "async_session", _Session)

    async def build(tenant_id, *, now, trigger):
        return {
            "date": "2026-11-30",
            "trigger": trigger,
            "summary": "s",
            "lines": [],
            "needs_you": [],
        }

    async def lock(session, tenant_id):
        pass

    async def has_scheduled(session, tenant_id, date):
        return (tenant_id, date) in done

    async def save(session, tenant_id, report, now):
        done.add((tenant_id, report["date"]))
        made["saved"].append(report)
        return {**report, "id": "r1"}

    async def mark_delivered(session, tenant_id, report_id):
        pass

    async def deliver(tenant_id, report):
        made["delivered"].append(report["id"])

    monkeypatch.setattr(service, "build", build)
    monkeypatch.setattr(service, "deliver", deliver)
    monkeypatch.setattr(store, "lock", lock)
    monkeypatch.setattr(store, "has_scheduled", has_scheduled)
    monkeypatch.setattr(store, "save", save)
    monkeypatch.setattr(store, "mark_delivered", mark_delivered)
    return made


@pytest.mark.asyncio
async def test_tick_waits_for_the_owner_local_time(tick_env):
    out = await service.tick(NOW - timedelta(minutes=5))  # 06:25 IST
    assert out == {"owner": "not yet"}
    assert tick_env["saved"] == []


@pytest.mark.asyncio
async def test_tick_sends_once_a_day(tick_env):
    assert await service.tick(NOW) == {"owner": "sent"}
    assert await service.tick(NOW + timedelta(minutes=5)) == {"owner": "done"}
    assert [r["trigger"] for r in tick_env["saved"]] == ["scheduled"]
    assert tick_env["delivered"] == ["r1"]


@pytest.mark.asyncio
async def test_tick_off(tick_env, monkeypatch):
    monkeypatch.setattr(settings, "morning_report_enabled", False)
    assert await service.tick(NOW) == {"status": "off"}


@pytest.mark.asyncio
async def test_deliver_publishes_an_automation_notice(monkeypatch):
    sent = []

    class _Notifier:
        async def publish(self, tenant_id, **kw):
            sent.append((tenant_id, kw))

    monkeypatch.setattr(service, "EventNotifier", _Notifier)
    report = {
        "id": "r1",
        "date": "2026-11-30",
        "summary": "Nothing needs you.",
        "lines": ["Breakers: none tripped."],
        "needs_you": ["x"],
    }
    await service.deliver("owner", report)
    [(tenant, kw)] = sent
    assert tenant == "owner"
    assert kw["kind"] == "morning_report"
    assert kw["title"] == "Morning report: Nothing needs you."
    assert kw["body"] == "Breakers: none tripped.\nNeeds you: x"
    assert kw["data"]["url"] == "/"


# ── API ──


@pytest.mark.asyncio
async def test_api_latest_and_history(monkeypatch):
    import httpx
    from httpx import ASGITransport

    from life_graph.api import morning_report as api
    from life_graph.main import app

    rows = [{"id": "b", "date": "2026-11-30"}, {"id": "a", "date": "2026-11-29"}]

    async def history(session, tenant_id, limit):
        return rows[:limit]

    monkeypatch.setattr(api.store, "history", history)
    monkeypatch.setattr(api, "async_session", _Session)
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    headers = {"X-Tenant-ID": "t1"}
    async with httpx.AsyncClient(transport=transport, base_url="http://t", headers=headers) as c:
        latest = await c.get("/api/v1/kernel/reports/morning?latest=1")
        items = await c.get("/api/v1/kernel/reports/morning?limit=5")
    if latest.status_code in (401, 403):
        pytest.skip("auth required in this environment")
    assert latest.json()["data"] == {"report": rows[0]}
    assert items.json()["data"] == {"items": rows}


# ── external checks (files host jobs drop in a folder) ──


def _write(folder, stem, **body):
    import json

    (folder / f"{stem}.json").write_text(json.dumps(body))


def test_external_checks_read_ok_failed_stale_and_broken(tmp_path):
    from life_graph.services.morning_report import external

    fresh = (NOW - timedelta(minutes=20)).isoformat()
    _write(
        tmp_path,
        "a-smoke",
        name="race-app live smoke",
        ok=True,
        summary="all 12 checks passed",
        finished_at=fresh,
    )
    _write(
        tmp_path,
        "b-visual",
        name="race-app visual check",
        ok=False,
        summary="agents 390px: horizontal overflow 24px",
        finished_at=fresh,
    )
    _write(
        tmp_path,
        "c-old",
        name="old job",
        ok=True,
        summary="fine",
        finished_at=(NOW - timedelta(days=2)).isoformat(),
    )
    (tmp_path / "d-broken.json").write_text("{not json")
    (tmp_path / "ignored.txt").write_text("x")

    out = external.external_check_facts(NOW, tmp_path)
    assert [c["name"] for c in out] == [
        "race-app live smoke",
        "race-app visual check",
        "old job",
        "d-broken",
    ]
    assert [c["id"] for c in out] == ["a-smoke", "b-visual", "c-old", "d-broken"]
    assert [(c["ok"], c["stale"]) for c in out] == [
        (True, False),
        (False, False),
        (False, True),
        (False, False),
    ]
    assert external.external_check_facts(NOW, tmp_path / "missing") == []


def test_external_checks_in_the_words():
    checks = [
        {
            "name": "race-app live smoke",
            "ok": True,
            "stale": False,
            "summary": "all 12 checks passed",
        },
        {
            "name": "race-app visual check",
            "ok": False,
            "stale": False,
            "summary": "1/8 pages failed",
        },
        {"name": "old job", "ok": False, "stale": True, "summary": "fine"},
    ]
    out = compose(_facts(external_checks=checks))
    assert "race-app live smoke: all 12 checks passed." in out["lines"]
    assert "race-app visual check: failed, 1/8 pages failed." in out["lines"]
    assert "old job: no result in the last day." in out["lines"]
    assert out["needs_you"] == [
        "race-app visual check failed: 1/8 pages failed.",
        "old job did not run last night; check its timer.",
    ]
    assert out["summary"].startswith("2 things need you.")
    # No folder, no files: the report reads as before.
    assert compose(_facts())["needs_you"] == []
