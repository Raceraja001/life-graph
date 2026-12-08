"""Job queue records, Redis settings and address checks."""

from __future__ import annotations

import uuid

import pytest

from life_graph.config import settings
from life_graph.services import safe_fetch


@pytest.mark.parametrize("addr", ["100.64.0.1", "100.127.255.254", "127.0.0.1", "10.0.0.1"])
def test_internal_addresses_are_not_public(addr):
    assert not safe_fetch._is_public(addr)


@pytest.mark.parametrize("addr", ["93.184.216.34", "64:ff9b::5db8:d822"])
def test_public_addresses_stay_public(addr):
    assert safe_fetch._is_public(addr)


def test_worker_reads_plain_data_only():
    from arq.worker import get_kwargs

    from life_graph.workers.settings import WorkerSettings

    kwargs = get_kwargs(WorkerSettings)
    job = {"t": None, "f": "x", "a": ("id", [1], {"k": None}), "k": {}, "et": 1}
    assert kwargs["job_deserializer"](kwargs["job_serializer"](job))["a"] == [
        "id",
        [1],
        {"k": None},
    ]
    with pytest.raises(ValueError):
        kwargs["job_deserializer"](b"\x00 not a record")


def test_job_codec_arguments_and_results():
    from life_graph.workers import job_codec

    some_id = uuid.uuid4()
    assert job_codec.loads(job_codec.dumps({"a": [some_id]}))["a"] == [str(some_id)]
    with pytest.raises(TypeError):
        job_codec.dumps({"a": [object()]})
    assert "boom" in job_codec.loads(job_codec.dumps({"s": False, "r": ValueError("boom")}))["r"]


async def test_enqueuing_pool_uses_the_worker_codec(monkeypatch):
    from life_graph import runtime
    from life_graph.workers import job_codec

    seen = {}

    async def create_pool(_settings, **kwargs):
        seen.update(kwargs)
        return object()

    monkeypatch.setattr("arq.create_pool", create_pool)
    monkeypatch.setattr(runtime, "_arq_pool", None)
    await runtime.get_arq_pool()
    runtime._arq_pool = None
    assert seen == {"job_serializer": job_codec.dumps, "job_deserializer": job_codec.loads}


def test_redis_login_reaches_the_worker(monkeypatch):
    from life_graph.workers.settings import parse_redis_settings

    monkeypatch.setattr(settings, "redis_url", "redis://:pw@redis.test:6380/2")
    got = parse_redis_settings()
    assert (got.host, got.port, got.database, got.password) == ("redis.test", 6380, 2, "pw")
