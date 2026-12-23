"""Events raised in the worker and the dev-task runner reach the API's sockets."""

from __future__ import annotations

import asyncio
import json
from unittest.mock import AsyncMock

import pytest
from arq import cron
from arq.worker import Retry

from life_graph.api import websocket as ws
from life_graph.core.events import Event, EventBus, EventType
from life_graph.workers import live_events as live


@pytest.fixture
def redis(monkeypatch):
    """A Redis that records what is published; no sockets in this process."""
    fake = AsyncMock()
    monkeypatch.setattr(live, "get_redis", lambda: fake)
    return fake


@pytest.fixture
def bus(monkeypatch):
    fresh = EventBus()
    monkeypatch.setattr(live, "event_bus", fresh)
    monkeypatch.setattr(live, "_last_success", {})
    live.subscribe_live_events()
    return fresh


def _sent(redis) -> list[tuple[str, dict]]:
    return [(c.args[0], json.loads(c.args[1])) for c in redis.publish.await_args_list]


def _job(run, **kwargs):
    async def job(ctx):
        return await run()

    return live.with_heartbeat(cron(job, name="cron:life_graph.workers.x.my_job", **kwargs))


async def test_a_coding_agents_event_goes_to_its_tenants_channel(redis, bus):
    await bus.emit(EventType.DRIVER_DISPATCHED, {"tenant_id": "acme"}, source="dispatcher")
    [(channel, message)] = _sent(redis)
    assert channel == "events:acme"
    assert (message["type"], message["source"]) == ("driver:dispatched", "dispatcher")


async def test_without_redis_nothing_is_sent_and_nothing_breaks(bus, monkeypatch):
    monkeypatch.setattr(live, "get_redis", lambda: None)
    await bus.emit(EventType.DRIVER_DISPATCHED, {"tenant_id": "acme"})


async def test_the_steps_of_a_run_are_never_forwarded(redis, bus):
    await bus.emit(EventType.DRIVER_STEPS, {"tenant_id": "acme", "steps": ["secret"]})
    assert _sent(redis) == []


async def test_an_event_without_a_tenant_still_reaches_nobody(redis, bus):
    await bus.emit(EventType.TASK_COMPLETED, {"task_id": "t"})
    assert _sent(redis) == []


async def test_a_huge_payload_is_left_out_but_the_event_goes(redis, bus):
    await bus.emit(EventType.DRIVER_RESULT, {"tenant_id": "acme", "log": "x" * 300_000})
    [(channel, message)] = _sent(redis)
    assert channel == "events:acme"
    assert message["payload"] == {"payload_omitted": True, "tenant_id": "acme"}


async def test_a_slow_or_broken_feed_never_holds_up_the_work(redis, bus, monkeypatch):
    monkeypatch.setattr(live, "SEND_TIMEOUT_SECONDS", 0.01)

    async def slow(*_):
        await asyncio.sleep(30)

    redis.publish.side_effect = slow
    await asyncio.wait_for(bus.emit(EventType.DRIVER_RESULT, {"tenant_id": "acme"}), 1)


async def test_a_job_reports_success_but_not_every_minute(redis, bus):
    job = _job(AsyncMock(return_value={"due": 0}))
    assert await job.coroutine({}) == {"due": 0}
    await job.coroutine({})
    [(channel, message)] = _sent(redis)
    assert channel == "events:*all*"
    assert (message["type"], message["source"]) == ("worker:job:completed", "worker.my_job")
    assert set(message["payload"]) == {"job", "seconds"}


async def test_every_failure_is_reported_without_its_text_and_still_raised(redis, bus):
    job = _job(AsyncMock(side_effect=RuntimeError("private text")))
    for _ in range(2):
        with pytest.raises(RuntimeError):
            await job.coroutine({})
    assert [m["type"] for _, m in _sent(redis)] == ["worker:job:failed"] * 2
    assert "private text" not in str(_sent(redis))


async def test_a_retry_is_not_a_failure(redis, bus):
    with pytest.raises(Retry):
        await _job(AsyncMock(side_effect=Retry())).coroutine({})
    assert _sent(redis) == []


@pytest.mark.parametrize(("limit", "reported"), [(1, ["worker:job:failed"]), (60, [])])
async def test_a_timeout_is_a_failure_but_a_shutdown_is_not(redis, bus, limit, reported):
    async def forever():
        await asyncio.sleep(30)

    task = asyncio.create_task(_job(forever, timeout=limit).coroutine({}))
    await asyncio.sleep(0.05)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    await asyncio.gather(*live._pending)
    assert [m["type"] for _, m in _sent(redis)] == reported


async def test_the_shared_channel_carries_only_the_heartbeat(monkeypatch):
    """Even if something else is published there, no tenant sees another's event."""
    manager = AsyncMock()
    monkeypatch.setattr(ws, "ws_manager", manager)

    def message(kind: str) -> dict:
        data = json.dumps({"type": kind, "payload": {}})
        return {"type": "pmessage", "channel": "events:*all*", "data": data}

    await ws._relay(message("memory:created"))
    manager.broadcast.assert_not_awaited()
    await ws._relay(message("worker:job:failed"))
    manager.broadcast.assert_awaited_once()
    manager.broadcast_to_tenant.assert_not_awaited()


def test_every_cron_job_keeps_its_name_and_schedule():
    from life_graph.workers.settings import WorkerSettings

    assert WorkerSettings.cron_jobs
    for job in WorkerSettings.cron_jobs:
        assert job.coroutine.__name__ == "reported" or hasattr(job.coroutine, "__wrapped__")
        assert job.name.startswith("cron:life_graph.")


async def test_an_event_object_is_not_changed_by_slimming():
    event = Event(type=EventType.DRIVER_RESULT, payload={"log": "x" * 300_000}, source="s")
    live._slim(event)
    assert "log" in event.payload
