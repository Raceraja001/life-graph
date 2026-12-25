"""Tell the owner when a coding model stops working, and hold work that needs it.

From 2026-12-06 03:17 UTC every Claude run failed ("Your organization has
disabled Claude subscription access") and the local resident server was gone
too; nobody was told for over a day.

The state of each model is one row of the automation circuit breaker table
(``model:claude_code``, ``model:resident``), so race-app's Inbox and Settings →
Automation show an outage, and the owner can reset it there, with no second
system:

* **Claude** -- one run refused for its login trips it
  (:func:`claude_result`, called after every Claude run). While tripped, no
  Claude run starts: the dispatcher raises
  :class:`~life_graph.drivers.errors.ClaudePausedError` and the task goes back
  to the queue (services/dev/tasks.py). The dev-task runner asks Claude for one
  word every :data:`PROBE_EVERY` (:func:`probe_claude`), in its own process so
  the probe uses the login the runs use; an answer clears it.
* **Resident server** -- checked every 5 minutes (workers/model_health.py);
  :data:`RESIDENT_FAILURES` failed checks in a row (about 10 minutes) trip it.
  llama-swap itself answers ``/models`` while it swaps models, so a swap is
  not a failure.

One alert when a row trips and one when it clears: a life-graph notification
(Web Push and Telegram when set up) and race-app's own push
(``POST /api/system/alert``, the watchdog's route) when ``race_app_alert_url``
is set.

A run on an agent account (services/agent_accounts) is that account's own business:
its refusal pauses nothing here. A run on the default login is guarded whether or
not ``driver_accounts_enabled`` is on. Until 2026-12-25 the switch alone turned the
guard off, so with accounts on and none set up a revoked login failed every task
from 19 to 22 December and nobody was told.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import re
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

import httpx
from sqlalchemy import select

from life_graph.config import settings
from life_graph.core.events import Event, EventType
from life_graph.drivers import claude_code
from life_graph.drivers.cli_failure import RATE_LIMIT_PATTERN, failure_message
from life_graph.drivers.host_exec import host_driver_env, kill_process_group
from life_graph.models.agent_accounts import AgentAccount
from life_graph.models.dev_automation import DevAutomationBreaker
from life_graph.services.dev import sandbox
from life_graph.services.dev.automation.breaker import BreakerState
from life_graph.services.dev.automation.store import SqlStore

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from sqlalchemy import Select

    from life_graph.drivers.base import DriverResult

logger = logging.getLogger(__name__)

KEY_PREFIX = "model:"
CLAUDE_KEY = "model:claude_code"
RESIDENT_KEY = "model:resident"
CLAUDE_DRIVER = "claude_code"

PROBE_EVERY = timedelta(minutes=15)
PROBE_TIMEOUT_SECONDS = 90
#: Failed 5-minute checks in a row before the resident server counts as down.
RESIDENT_FAILURES = 3
#: A longer gap between two failed checks (the machine slept) starts a new count.
RESIDENT_STREAK_GAP = timedelta(minutes=12)
RESIDENT_TIMEOUT_SECONDS = 10

# What the Claude CLI prints when its login is refused. Narrower than
# cli_failure.AUTH_PATTERN, and only looked for at the start of the error: one
# match stops every Claude run, and an agent's own text may mention logins.
_LOGIN_REFUSED = re.compile(
    r"disabled Claude subscription access|does not have access to Claude"
    r"|OAuth (?:token|authentication)\b.{0,60}\b(?:expired|revoked|invalid|not supported)"
    r"|invalid (?:api key|bearer token|authentication credentials)|authentication_error"
    r"|failed to authenticate|not logged in|please run /login",
    re.IGNORECASE,
)
_LOGIN_REFUSED_WITHIN = 300


@dataclass(frozen=True)
class _Texts:
    label: str
    down_title: str
    down_body: str
    up_title: str
    up_body: str


TEXTS = {
    CLAUDE_KEY: _Texts(
        label="Claude coding runs",
        down_title="Claude stopped working: login refused",
        down_body=(
            "Tasks that need Claude wait and start by themselves once it works. Fix, on the home "
            "PC: run `claude setup-token`, then `lg-renew-claude` and paste the token there."
        ),
        up_title="Claude is working again",
        up_body="Waiting coding tasks are starting.",
    ),
    RESIDENT_KEY: _Texts(
        label="Local coding model",
        down_title="Local coding model is down",
        down_body=(
            "No answer for 10 minutes. Local coding, task triage and reviews fail until it is "
            "back. Fix: run {command}"
        ),
        up_title="Local coding model is working again",
        up_body="Local coding, task triage and reviews can run.",
    ),
}


def _down_body(key: str) -> str:
    command = settings.local_resident_start_command or "the resident model server's start script"
    return TEXTS[key].down_body.format(command=command)


# ── State changes (pure) ─────────────────────────────────────


def after_failure(
    prev: BreakerState | None, key: str, reason: str, now: datetime, *, threshold: int
) -> BreakerState:
    """The state after one failure; tripped from *threshold* failures in a row on."""
    count = prev.consecutive_failures if prev else 0
    was_tripped = bool(prev and prev.tripped)
    if (
        not was_tripped
        and prev is not None
        and prev.updated_at is not None
        and now - prev.updated_at > RESIDENT_STREAK_GAP
    ):
        count = 0
    count += 1
    tripped = was_tripped or count >= threshold
    return BreakerState(
        key=key,
        label=TEXTS[key].label,
        tripped=tripped,
        consecutive_failures=count,
        last_reason=reason[:300],
        tripped_at=prev.tripped_at if was_tripped and prev else (now if tripped else None),
        updated_at=now,
        resumed_at=prev.resumed_at if prev else None,
    )


async def _failed(
    sf: Any, tenant_id: str, key: str, reason: str, now: datetime, *, threshold: int
) -> tuple[BreakerState | None, bool]:
    """Record a failure: ``(state, whether this one tripped it)``."""
    made: list[tuple[BreakerState, bool]] = []

    def update(prev: BreakerState | None) -> BreakerState:
        state = after_failure(prev, key, reason, now, threshold=threshold)
        made.append((state, state.tripped and not (prev and prev.tripped)))
        return state

    stored = await SqlStore(sf).update_breaker(tenant_id, key, update)
    # Two first failures at once: the store keeps one, and only that one alerts.
    return stored, bool(made and stored is made[0][0] and made[0][1])


async def _worked(sf: Any, tenant_id: str, key: str, now: datetime) -> bool:
    """Record that the model works; True when that ended an outage."""
    ended = False

    def update(prev: BreakerState | None) -> BreakerState | None:
        nonlocal ended
        if prev is None or not (prev.tripped or prev.consecutive_failures):
            return None
        ended = prev.tripped
        return BreakerState(
            key=key, label=TEXTS[key].label, updated_at=now, resumed_at=prev.resumed_at
        )

    await SqlStore(sf).update_breaker(tenant_id, key, update)
    return ended


def tenants_down(key: str) -> Select[tuple[str]]:
    """The query for the tenants whose *key* is tripped."""
    return select(DevAutomationBreaker.tenant_id).where(
        DevAutomationBreaker.key == key, DevAutomationBreaker.tripped.is_(True)
    )


# ── Alerts ───────────────────────────────────────────────────


async def send_race_app_alert(key: str, title: str, body: str) -> bool:
    """Push through race-app's gateway, as its watchdog does. Never raises."""
    if not settings.race_app_alert_url:
        return False
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            res = await client.post(
                settings.race_app_alert_url,
                headers={"Authorization": f"Bearer {settings.race_app_alert_token}"},
                json={
                    "key": key.replace(":", "-").replace("_", "-"),
                    "title": title[:120],
                    "body": body[:240],
                },
            )
        res.raise_for_status()
        logger.info("race-app alert %r: %s", title, res.text[:200])
        return True
    except Exception as exc:  # noqa: BLE001 — the notification and the Inbox line remain
        logger.warning("race-app alert %r failed: %s", title, type(exc).__name__)
        return False


async def _announce(tenants: list[str], key: str, *, up: bool) -> None:
    """One notification per tenant and one race-app push. Never raises."""
    # Imported here: wiring imports dev.tasks, which imports this module.
    from life_graph.services.dev.automation.wiring import notice_handler

    texts = TEXTS[key]
    title = texts.up_title if up else texts.down_title
    body = texts.up_body if up else _down_body(key)
    logger.warning("Model health: %s", title)
    for tenant_id in tenants:
        # Called directly: the dev-task runner does not subscribe this handler.
        try:
            await notice_handler.on_notice(
                Event(
                    type=EventType.AUTOMATION_NOTICE,
                    payload={
                        "tenant_id": tenant_id,
                        "kind": "model_health",
                        "title": title,
                        "body": body,
                        "key": key,
                        "state": "up" if up else "down",
                    },
                    source="model_health",
                )
            )
        except Exception:  # noqa: BLE001
            logger.warning("Model health notification failed", exc_info=True)
    await send_race_app_alert(key, title, body)


# ── Claude ───────────────────────────────────────────────────


def login_refused(error: str | None) -> bool:
    return bool(_LOGIN_REFUSED.search((error or "")[:_LOGIN_REFUSED_WITHIN]))


async def _uses_accounts(session: Any, tenant_id: str) -> bool:
    """Whether this tenant's Claude runs go to an agent account, not the default login."""
    if not settings.driver_accounts_enabled:
        return False
    found = await session.execute(
        select(AgentAccount.id)
        .where(
            AgentAccount.tenant_id == tenant_id,
            AgentAccount.driver == CLAUDE_DRIVER,
            AgentAccount.enabled.is_(True),
        )
        .limit(1)
    )
    return found.scalar_one_or_none() is not None


async def claude_paused(sf: Any, tenant_id: str) -> bool:
    """Whether new Claude runs of this tenant must wait. An unreadable state is "no"."""
    try:
        async with sf() as session:
            tripped = (
                await session.execute(
                    select(DevAutomationBreaker.tripped).where(
                        DevAutomationBreaker.tenant_id == tenant_id,
                        DevAutomationBreaker.key == CLAUDE_KEY,
                    )
                )
            ).scalar_one_or_none()
            return tripped is True and not await _uses_accounts(session, tenant_id)
    except Exception:  # noqa: BLE001
        logger.warning("Could not read Claude's state", exc_info=True)
        return False


async def claude_result(sf: Any, tenant_id: str, result: DriverResult) -> bool:
    """Learn from a finished Claude run; True when Claude is now paused because of it."""
    if (result.metadata or {}).get("account"):
        return False  # that account's sign-in, not the default login
    now = datetime.now(UTC)
    try:
        if result.success:
            if await _worked(sf, tenant_id, CLAUDE_KEY, now):
                await _announce([tenant_id], CLAUDE_KEY, up=True)
            return False
        if not login_refused(result.error):
            return False
        reason = failure_message(result.error or "") or "login refused"
        state, tripped_now = await _failed(sf, tenant_id, CLAUDE_KEY, reason, now, threshold=1)
        if tripped_now:
            await _announce([tenant_id], CLAUDE_KEY, up=False)
        return state is not None and state.tripped is True
    except Exception:  # noqa: BLE001 — not recorded: the task fails as it did before
        logger.warning("Could not record Claude's state", exc_info=True)
        return False


async def ask_claude() -> tuple[bool, str]:
    """One tiny, tool-free request with the login the runs use: ``(login works, error)``."""
    with tempfile.TemporaryDirectory(prefix="lg_claude_probe_") as tmp:
        extra: dict[str, str] = {}
        if key := claude_code._api_key():
            extra = {"ANTHROPIC_API_KEY": key, "CLAUDE_CONFIG_DIR": tmp}
        elif sandbox.driver_sandbox_enabled() and (token := claude_code._oauth_token()):
            extra = {"CLAUDE_CODE_OAUTH_TOKEN": token, "CLAUDE_CONFIG_DIR": tmp}
        proc = await asyncio.create_subprocess_exec(
            settings.driver_claude_code_bin,
            "-p", "Reply with the word ok.", "--output-format", "json", "--model", "haiku",
            "--permission-mode", claude_code._RESTRICTIVE_PERMISSION_MODE,
            "--disallowedTools", ",".join(claude_code._DENIABLE_CLI_TOOLS),
            cwd=tmp,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=host_driver_env(extra),
            start_new_session=True,
        )  # fmt: skip
        try:
            out, err = await asyncio.wait_for(proc.communicate(), PROBE_TIMEOUT_SECONDS)
        except BaseException:
            await kill_process_group(proc)
            with contextlib.suppress(Exception):
                await proc.wait()
            raise
    try:
        data = json.loads(out)
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    if proc.returncode == 0 and data and not data.get("is_error"):
        return True, ""
    error = str(data.get("result") or err.decode(errors="replace") or f"exit {proc.returncode}")
    # A plan limit is an answer from a login that works.
    return bool(RATE_LIMIT_PATTERN.search(error)) and not login_refused(error), error


async def probe_claude(
    sf: Any,
    *,
    force: bool = False,
    now: datetime | None = None,
    ask: Callable[[], Awaitable[tuple[bool, str]]] = ask_claude,
) -> bool:
    """While Claude is paused, ask it for one word every :data:`PROBE_EVERY` (or now,
    with *force*: the runner just started, maybe with a new token). True when it works
    again. Nothing is asked while Claude is not paused."""
    now = now or datetime.now(UTC)
    async with sf() as session:
        rows = (
            await session.execute(
                select(DevAutomationBreaker.tenant_id, DevAutomationBreaker.updated_at).where(
                    DevAutomationBreaker.key == CLAUDE_KEY, DevAutomationBreaker.tripped.is_(True)
                )
            )
        ).all()
        # Set up an account since: its tasks no longer wait for the default login.
        moved = [t for t, _at in rows if await _uses_accounts(session, t)]
    for tenant_id in moved:
        await _worked(sf, tenant_id, CLAUDE_KEY, now)
    rows = [r for r in rows if r[0] not in moved]
    if moved and not rows:
        return True
    if not rows or not (force or all(now - at >= PROBE_EVERY for _t, at in rows)):
        return False
    tenants = [t for t, _at in rows]
    try:
        works, error = await ask()
    except Exception as exc:  # noqa: BLE001 — could not ask: still paused
        works, error = False, f"the check could not run ({type(exc).__name__})"
    if works:
        ended = [t for t in tenants if await _worked(sf, t, CLAUDE_KEY, now)]
        if ended:
            await _announce(ended, CLAUDE_KEY, up=True)
        return True
    reason = failure_message(error) or "login refused"
    for tenant_id in tenants:

        def still_down(prev: BreakerState | None) -> BreakerState | None:
            if prev is None or not prev.tripped:
                return None  # the owner reset it meanwhile
            return after_failure(prev, CLAUDE_KEY, reason, now, threshold=1)

        await SqlStore(sf).update_breaker(tenant_id, CLAUDE_KEY, still_down)
    return False


# ── The resident server ──────────────────────────────────────


async def resident_answers() -> bool:
    """Whether the resident server lists its models (it does so during a swap)."""
    url = settings.local_resident_api_base.rstrip("/") + "/models"
    try:
        async with httpx.AsyncClient(timeout=RESIDENT_TIMEOUT_SECONDS) as client:
            return (await client.get(url)).status_code < 500
    except httpx.HTTPError:
        return False


async def check_resident(sf: Any, tenants: list[str], *, now: datetime | None = None) -> str:
    """One check of the resident server: ``off`` | ``up`` | ``failing`` | ``down``."""
    if not settings.local_resident_api_base:
        return "off"
    now = now or datetime.now(UTC)
    if await resident_answers():
        ended = [t for t in tenants if await _worked(sf, t, RESIDENT_KEY, now)]
        if ended:
            await _announce(ended, RESIDENT_KEY, up=True)
        return "up"
    down = False
    new: list[str] = []
    reason = (
        f"not answering; fix: run {settings.local_resident_start_command or 'its start script'}"
    )
    for tenant_id in tenants:
        state, tripped_now = await _failed(
            sf, tenant_id, RESIDENT_KEY, reason, now, threshold=RESIDENT_FAILURES
        )
        down = down or bool(state and state.tripped)
        if tripped_now:
            new.append(tenant_id)
    if new:
        await _announce(new, RESIDENT_KEY, up=False)
    return "down" if down else "failing"


# ── The morning report ───────────────────────────────────────


def report_facts(breakers: list[BreakerState]) -> list[dict[str, Any]]:
    """The models that are down now, for the morning report."""
    return [
        {
            "key": b.key,
            "title": TEXTS[b.key].down_title,
            "fix": _down_body(b.key),
            "since": b.tripped_at.isoformat() if b.tripped_at else None,
        }
        for b in breakers
        if b.tripped and b.key in TEXTS
    ]
