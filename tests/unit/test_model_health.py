"""Coding-model outages: what counts as one, one alert down and one up, the Claude pause."""

from __future__ import annotations

import json
from datetime import timedelta

import httpx
import pytest

from life_graph.config import settings
from life_graph.drivers.base import DriverResult
from life_graph.drivers.cli_failure import classify_failure
from life_graph.drivers.errors import ClaudePausedError
from life_graph.services.dev import model_health as mh
from life_graph.services.morning_report.compose import _models
from tests.unit.automation_fakes import MemStore, T, at

NOW = at("2026-12-06T03:17")
DISABLED = (
    "Your organization has disabled Claude subscription access for Claude Code · Use an "
    "Anthropic API key instead, or ask your admin to enable access"
)


@pytest.fixture
def world(monkeypatch):
    """In-memory breaker rows; alerts are recorded as (key, up, tenants)."""

    class World:
        store = MemStore()
        sent: list = []

    w = World()
    w.store, w.sent = MemStore(), []

    async def announce(tenants, key, *, up):
        w.sent.append((key, up, tenants))

    monkeypatch.setattr(mh, "SqlStore", lambda _sf: w.store)
    monkeypatch.setattr(mh, "_announce", announce)
    monkeypatch.setattr(settings, "driver_accounts_enabled", False)
    return w


def failed(error):
    return DriverResult(success=False, error=error)


@pytest.mark.parametrize(
    "error",
    [
        DISABLED,
        "OAuth token has expired. Please obtain a new token",
        "Invalid API key · Please run /login",
        'API Error: 401 {"type":"error","error":{"type":"authentication_error"}}',
        "Not logged in",
    ],
)
def test_login_refusals(error):
    assert mh.login_refused(error)


@pytest.mark.parametrize(
    "error",
    [
        None,
        "Claude usage limit reached, resets at 5pm",
        "claude_code timed out after 900s",
        "I changed the authentication middleware and its credentials check; 2 tests fail",
        "x" * 400 + " not logged in",
    ],
)
def test_other_failures_are_not_login_refusals(error):
    assert not mh.login_refused(error)


def test_the_disabled_subscription_error_is_classified_as_auth():
    assert classify_failure(final_error=DISABLED)["kind"] == "auth"


async def test_one_refused_run_alerts_once_and_a_success_says_working_again(world):
    assert await mh.claude_result(None, T, failed("3 tests failed")) is False
    assert world.sent == []
    assert await mh.claude_result(None, T, failed(DISABLED)) is True
    assert await mh.claude_result(None, T, failed(DISABLED)) is True
    assert world.sent == [(mh.CLAUDE_KEY, False, [T])]
    await mh.claude_result(None, T, DriverResult(success=True))
    await mh.claude_result(None, T, DriverResult(success=True))
    assert world.sent[1:] == [(mh.CLAUDE_KEY, True, [T])]


async def test_a_run_on_an_agent_account_changes_nothing_here(world, monkeypatch):
    monkeypatch.setattr(settings, "driver_accounts_enabled", True)
    result = failed(DISABLED)
    result.metadata["account"] = {"id": "a1", "name": "work"}
    assert await mh.claude_result(None, T, result) is False
    assert world.store.breakers == {} and world.sent == []


async def test_accounts_on_but_none_used_still_guards_the_default_login(world, monkeypatch):
    monkeypatch.setattr(settings, "driver_accounts_enabled", True)
    revoked = "Failed to authenticate: OAuth token revoked. Please log in again."
    assert await mh.claude_result(None, T, failed(revoked)) is True
    assert world.sent == [(mh.CLAUDE_KEY, False, [T])]


@pytest.mark.parametrize(
    ("accounts_on", "account", "paused"),
    [(False, None, True), (True, None, True), (True, "a1", False)],
)
async def test_only_a_set_up_account_lifts_the_pause(monkeypatch, accounts_on, account, paused):
    monkeypatch.setattr(settings, "driver_accounts_enabled", accounts_on)
    answers = [True, account]  # the breaker row, then the account lookup

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_a):
            return False

        async def execute(self, _q):
            value = answers.pop(0)

            class Found:
                def scalar_one_or_none(self):
                    return value

            return Found()

    assert await mh.claude_paused(Session, T) is paused


async def test_a_state_that_cannot_be_recorded_does_not_requeue(world, monkeypatch):
    async def broken(*_a):
        raise RuntimeError("db down")

    monkeypatch.setattr(world.store, "update_breaker", broken)
    assert await mh.claude_result(None, T, failed(DISABLED)) is False


class _Rows:
    """A session factory whose one query returns the tripped Claude rows."""

    def __init__(self, store):
        self.store = store

    def __call__(self):
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_a):
        return False

    async def execute(self, _stmt):
        return self

    def all(self):
        return [(t, b.updated_at) for (t, _k), b in self.store.breakers.items() if b.tripped]


async def test_the_probe_runs_only_while_paused_and_every_15_minutes(world):
    asked = []
    answer = [(False, DISABLED)]

    async def ask():
        asked.append(1)
        return answer[0]

    sf = _Rows(world.store)
    assert await mh.probe_claude(sf, force=True, now=NOW, ask=ask) is False
    assert asked == []  # nothing is wrong: Claude is not asked

    await mh._failed(None, T, mh.CLAUDE_KEY, DISABLED, NOW, threshold=1)
    await mh.probe_claude(sf, now=NOW + timedelta(minutes=14), ask=ask)
    assert asked == []
    await mh.probe_claude(sf, now=NOW + timedelta(minutes=15), ask=ask)
    await mh.probe_claude(sf, now=NOW + timedelta(minutes=20), ask=ask)
    assert len(asked) == 1 and world.sent == []
    state = await world.store.get_breaker(T, mh.CLAUDE_KEY)
    assert state.tripped and state.tripped_at == NOW

    answer[0] = (True, "")  # the runner restarted with a new token
    assert await mh.probe_claude(sf, force=True, now=NOW + timedelta(minutes=21), ask=ask)
    assert world.sent == [(mh.CLAUDE_KEY, True, [T])]


async def test_a_probe_that_cannot_run_keeps_the_pause(world):
    async def ask():
        raise FileNotFoundError("claude")

    await mh._failed(None, T, mh.CLAUDE_KEY, DISABLED, NOW, threshold=1)
    assert not await mh.probe_claude(_Rows(world.store), force=True, now=NOW, ask=ask)
    assert (await world.store.get_breaker(T, mh.CLAUDE_KEY)).tripped


@pytest.mark.parametrize(
    ("reply", "code", "works"),
    [
        ({"result": "ok"}, 0, True),
        ({"result": DISABLED, "is_error": True}, 1, False),
        ({"result": "usage limit reached", "is_error": True}, 1, True),
        ({"result": "overheated", "is_error": True}, 1, False),
    ],
)
async def test_ask_claude_uses_the_runs_token(tmp_path, monkeypatch, reply, code, works):
    fake = tmp_path / "claude"
    fake.write_text(
        "#!/usr/bin/env python3\nimport os, sys\n"
        "assert os.environ['CLAUDE_CODE_OAUTH_TOKEN'] == 'fake'\n"
        f"print({json.dumps(reply)!r})\nsys.exit({code})\n"
    )
    fake.chmod(0o755)
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    monkeypatch.setattr(settings, "driver_claude_code_bin", str(fake))
    monkeypatch.setattr(settings, "driver_claude_code_auth", "oauth")
    monkeypatch.setattr(settings, "driver_claude_code_oauth_token", "fake")
    monkeypatch.setattr(settings, "driver_claude_sandbox", "task")
    assert (await mh.ask_claude())[0] is works


async def test_resident_alerts_after_three_failed_checks_and_once_when_back(world, monkeypatch):
    up = [False]

    async def answers():
        return up[0]

    monkeypatch.setattr(settings, "local_resident_api_base", "http://x/v1")
    monkeypatch.setattr(mh, "resident_answers", answers)

    async def check(minute):
        return await mh.check_resident(None, [T], now=NOW + timedelta(minutes=minute))

    assert [await check(0), await check(5)] == ["failing", "failing"]
    up[0] = True
    assert await check(10) == "up"  # a short blip: nobody is told
    assert world.sent == []
    up[0] = False
    assert [await check(m) for m in (15, 20, 25, 30)] == ["failing", "failing", "down", "down"]
    assert world.sent == [(mh.RESIDENT_KEY, False, [T])]
    up[0] = True
    await check(35)
    await check(40)
    assert world.sent[1:] == [(mh.RESIDENT_KEY, True, [T])]


async def test_failures_from_before_a_sleep_do_not_count(world, monkeypatch):
    async def answers():
        return False

    monkeypatch.setattr(settings, "local_resident_api_base", "http://x/v1")
    monkeypatch.setattr(mh, "resident_answers", answers)
    for minute in (0, 5, 300, 305):
        await mh.check_resident(None, [T], now=NOW + timedelta(minutes=minute))
    assert world.sent == []


async def test_alert_goes_to_race_app_within_its_limits(monkeypatch):
    seen = []

    def handler(request):
        seen.append((request.headers["authorization"], json.loads(request.content)))
        return httpx.Response(200, json={"devices": 0, "sent": 0, "held": False})

    real = httpx.AsyncClient
    monkeypatch.setattr(
        mh.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw)
    )
    monkeypatch.setattr(settings, "race_app_alert_url", "http://gw/api/system/alert")
    monkeypatch.setattr(settings, "race_app_alert_token", "tok")
    monkeypatch.setattr(settings, "local_resident_start_command", "/home/owner/models/run.sh")
    for key, text in mh.TEXTS.items():
        body = mh._down_body(key)
        assert len(text.down_title) <= 120 and len(body) <= 240
        assert await mh.send_race_app_alert(key, text.down_title, body)
    assert [s[1]["key"] for s in seen] == ["model-claude-code", "model-resident"]
    assert seen[0][0] == "Bearer tok"
    assert "claude setup-token" in seen[0][1]["body"]
    assert "/home/owner/models/run.sh" in seen[1][1]["body"]


async def test_the_morning_report_names_the_model_and_the_fix(world):
    await mh._failed(None, T, mh.CLAUDE_KEY, DISABLED, NOW, threshold=1)
    lines, needs = [], []
    _models(mh.report_facts(await world.store.list_breakers(T)), lines, needs)
    assert lines == ["Claude stopped working: login refused (since 2026-12-06 03:17 UTC)."]
    assert "claude setup-token" in needs[0]["label"]
    lines, needs = [], []
    _models([], lines, needs)
    assert lines == ["Coding models: working."] and needs == []


async def test_a_claude_call_raises_before_and_after_a_refusal(monkeypatch):
    from types import SimpleNamespace

    from life_graph.drivers.run_health import RunHealthMixin

    calls = []
    paused = [True]

    class Driver:
        name = "claude_code"

        async def dispatch(self, packet, workdir, timeout=0):
            calls.append(1)
            return failed(DISABLED)

    async def is_paused(*_a):
        return paused[0]

    async def result(*_a):
        return True

    monkeypatch.setattr(mh, "claude_paused", is_paused)
    monkeypatch.setattr(mh, "claude_result", result)
    monkeypatch.setattr("life_graph.drivers.dispatcher._driver_timeout", lambda *_a: 1)
    mixin = RunHealthMixin()
    mixin._session_factory = None
    run = SimpleNamespace(tenant_id=T)
    with pytest.raises(ClaudePausedError):
        await mixin._call_driver(run, Driver(), None, None)
    assert calls == []
    paused[0] = False
    with pytest.raises(ClaudePausedError):
        await mixin._call_driver(run, Driver(), None, None)
    assert calls == [1]
