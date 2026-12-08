"""How arq jobs and results are stored in Redis: JSON, data only.

Every job here takes plain strings, numbers, lists and dicts, so the queue
needs nothing more than JSON.

The API's pool (``runtime.get_arq_pool``) and the worker (``WorkerSettings``)
must use the same pair. An entry in another format fails to decode; arq logs
it and drops the job.
"""

from __future__ import annotations

import json
import uuid
from datetime import date
from decimal import Decimal
from typing import Any


def _plain(value: object) -> str:
    """Ids, dates and decimals in an event payload, as their text."""
    if isinstance(value, uuid.UUID | date | Decimal):
        return str(value)
    raise TypeError(f"{type(value).__name__} cannot be queued; pass plain data")


def dumps(data: dict[str, Any]) -> bytes:
    """Encode a job strictly; encode a result with ``repr`` for what JSON lacks.

    An argument JSON cannot carry is an error at enqueue time, not a surprise
    in the worker. A result (it has the ``s`` success field) is only ever
    looked at, and a failed job's result is an exception object.
    """
    return json.dumps(data, default=repr if "s" in data else _plain).encode()


def loads(raw: bytes) -> dict[str, Any]:
    """Decode what :func:`dumps` wrote; ``ValueError`` for anything else."""
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("not a job record")
    return data
