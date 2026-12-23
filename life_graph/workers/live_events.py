"""Send events raised outside the API to the live feed (``/ws``).

The event bus is in-process, and only the API subscribed the WebSocket handler
to it, so nothing the ARQ worker or the dev-task runner did ever reached a
connected client: scheduled jobs, watchers and coding agents looked idle.

- :func:`subscribe_live_events` forwards this process's events through Redis to
  the API's sockets, with the API's own tenant rules (``core/live_channel.py``).
- :func:`with_heartbeat` makes a cron job say that it finished or failed. Most
  jobs emit nothing of their own, so a dead worker looked like a quiet one.

Nothing here may slow down or break the work it reports on: every send has a
short limit and a failure is only logged.
"""

from __future__ import annotations

import asyncio
import dataclasses
import functools
import json
import logging
import time
from typing import TYPE_CHECKING, Any

from arq.worker import Retry

from life_graph.core.events import Event, EventType, event_bus
from life_graph.core.live_channel import event_channel, event_message
from life_graph.storage.redis import get_redis

if TYPE_CHECKING:
    from arq.cron import CronJob

logger = logging.getLogger(__name__)

#: The longest one event may hold up the work that raised it.
SEND_TIMEOUT_SECONDS = 2.0
#: A payload above this is left out (the event still goes): clients cap a message at 1 MB.
MAX_PAYLOAD_BYTES = 200_000
#: A job that runs every minute reports success at most this often. Failures always go.
SUCCESS_EVERY_SECONDS = 240.0
#: arq's job limit when a cron entry sets none (WorkerSettings.job_timeout).
DEFAULT_JOB_TIMEOUT_SECONDS = 600.0

#: Every step of a coding run, with its content: for the trajectory recorder only.
_NEVER_FORWARDED = frozenset({EventType.DRIVER_STEPS})

_last_success: dict[str, float] = {}
_pending: set[asyncio.Task[None]] = set()


def _slim(event: Event) -> Event:
    """*event* itself, or a copy without its payload when that is too large."""
    if len(json.dumps(event.payload, default=str).encode()) <= MAX_PAYLOAD_BYTES:
        return event
    payload: dict[str, Any] = {"payload_omitted": True}
    if event.payload.get("tenant_id"):
        payload["tenant_id"] = event.payload["tenant_id"]
    return dataclasses.replace(event, payload=payload)


async def forward_event(event: Event) -> None:
    """Event-bus handler: publish *event* for the API's sockets."""
    redis = get_redis()
    channel = event_channel(event)
    if redis is None or channel is None or event.type in _NEVER_FORWARDED:
        return
    try:
        message = json.dumps(event_message(_slim(event)), default=str)
        await asyncio.wait_for(redis.publish(channel, message), SEND_TIMEOUT_SECONDS)
    except Exception:  # fail-open: the live feed is a view, never a dependency
        logger.warning("Live feed: could not send %s", event.type.value, exc_info=True)


def subscribe_live_events() -> None:
    """Forward this process's events. Never call it in the API, which does its own."""
    event_bus.subscribe_all(forward_event)


async def _report(job: str, event_type: EventType, seconds: float) -> None:
    """Say how a job ended: its name and duration, nothing of any tenant's."""
    await event_bus.emit(
        event_type, {"job": job, "seconds": round(seconds, 2)}, source=f"worker.{job}"
    )


def with_heartbeat(job: CronJob) -> CronJob:
    """*job*, reporting each success (throttled) and every failure.

    A job that catches its own errors and returns normally counts as finished.
    """
    run = job.coroutine
    name = job.name.removeprefix("cron:").rsplit(".", 1)[-1]
    limit = float(job.timeout_s or DEFAULT_JOB_TIMEOUT_SECONDS)

    @functools.wraps(run)
    async def reported(ctx: dict[Any, Any], *args: Any, **kwargs: Any) -> Any:
        start = time.monotonic()
        try:
            result = await run(ctx, *args, **kwargs)
        except Retry:
            raise
        except asyncio.CancelledError:
            # arq cancels a job that ran out of time, and any job at shutdown.
            # Only the first is a failure. Sent on its own: this task is ending.
            seconds = time.monotonic() - start
            if seconds >= limit - 1:
                task = asyncio.create_task(_report(name, EventType.WORKER_JOB_FAILED, seconds))
                _pending.add(task)
                task.add_done_callback(_pending.discard)
            raise
        except Exception:
            await _report(name, EventType.WORKER_JOB_FAILED, time.monotonic() - start)
            raise
        now = time.monotonic()
        last = _last_success.get(name)
        if last is None or now - last >= SUCCESS_EVERY_SECONDS:
            _last_success[name] = now
            await _report(name, EventType.WORKER_JOB_COMPLETED, now - start)
        return result

    return dataclasses.replace(job, coroutine=reported)
