"""Riding out a model swap on the shared resident server (llama-swap).

The resident server (``local_resident_api_base``, llama-swap on :11435) holds
one model at a time. A request for another model it serves (``qwen35-*``)
unloads the resident (reap48) and loads that one, about 80 s each way. During
that window a resident call either waits (llama-swap holds it until the model
is back) or fails: a timeout, a 502/503 "loading model", a refused connection.

* :func:`is_swap_error` -- whether an error looks like that window.
* :func:`note` -- record one swap wait: logged, and appended to the list bound
  with :func:`bind` (the dispatcher binds one per dispatch and writes it to the
  outcome log as ``properties.swap_waits``).

``services/llm/resilient.ResilientLLM._attempt`` uses both: a resident call
that fails like a swap is retried once with ``local_resident_swap_wait_seconds``,
and a resident call slower than ``local_resident_swap_log_seconds`` to its first
byte is recorded as a swap wait even when it succeeded. A retry that fails too
raises as before, so the local run fails and the ladder climbs to Claude.
race-app docs/research/2026-12-04-reap48-local-model-test.md, risk 1.
"""

from __future__ import annotations

import contextvars
import logging
import time
from typing import Any

logger = logging.getLogger(__name__)

#: At most this many waits are kept per dispatch.
MAX_WAITS = 20

_waits: contextvars.ContextVar[list[dict[str, Any]] | None] = contextvars.ContextVar(
    "resident_swap_waits", default=None
)

_SWAP_TEXT = (
    "loading model",
    "model is loading",
    "loading",
    "unavailable",
    "timed out",
    "timeout",
    "connection refused",
    "connection reset",
    "connecterror",
    "remotedisconnected",
    "server disconnected",
    "bad gateway",
)


def is_swap_error(exc: BaseException) -> bool:
    """Whether *exc* looks like the resident server swapping models.

    A timeout, a 502/503/504, or a connection error. A 4xx (a bad request, a
    context overflow) is about the request, not the swap.
    """
    if isinstance(exc, TimeoutError):
        return True
    status = getattr(exc, "status_code", None)
    if isinstance(status, int):
        if status in (502, 503, 504):
            return True
        if 400 <= status < 500:
            return False
    name = type(exc).__name__.lower()
    if "timeout" in name or "connection" in name or "unavailable" in name:
        return True
    text = str(exc).lower()
    return any(t in text for t in _SWAP_TEXT)


def bind(waits: list[dict[str, Any]] | None) -> contextvars.Token:
    """Collect this context's swap waits into *waits* (reset with :func:`unbind`)."""
    return _waits.set(waits)


def unbind(token: contextvars.Token) -> None:
    try:
        _waits.reset(token)
    except ValueError:  # reset from another context: leave it
        _waits.set(None)


def note(
    model: str,
    *,
    waited_s: float,
    outcome: str,
    error: str | None = None,
) -> dict[str, Any]:
    """Record one swap wait on *model*. *outcome*: ``slow`` | ``retried_ok`` | ``failed``."""
    entry: dict[str, Any] = {
        "model": model,
        "waited_s": round(float(waited_s), 1),
        "outcome": outcome,
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    if error:
        entry["error"] = error[:200]
    logger.warning(
        "Resident model swap wait: %s waited %.1fs (%s)%s",
        model,
        waited_s,
        outcome,
        f": {error[:200]}" if error else "",
    )
    waits = _waits.get()
    if waits is not None and len(waits) < MAX_WAITS:
        waits.append(entry)
    return entry
