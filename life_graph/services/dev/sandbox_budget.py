"""How much of the host the verifier and sandbox containers may take (2026-12-01).

On 2026-12-01 the 1-minute load reached 33 on a 16-core host and prod's
``/health`` stopped answering: two tasks verified at once, each verifier
chain started all its checks together (``VerifierChain.run_chain``), and every
check container could use 4 CPUs while pytest-xdist's ``-n auto`` inside it
saw all 16 host cores. Three limits stop that:

* **CPU budget** -- verifier and sandbox containers together get at most
  :func:`cpu_budget` CPUs (``verifier_cpu_budget``; 0 = half the host's
  cores). Each check container gets ``budget / verifier_max_parallel``
  (:func:`container_cpus`), never more than ``verifier_sandbox_cpus``.
* **Host-wide slots** -- at most ``verifier_max_parallel`` check containers
  run at once (:func:`verify_slot`). The slots are ``flock`` locks on files,
  so the dev runner, the worker and the API share them; a lock dies with its
  process, so a crash never leaks a slot.
* **Lower weight** -- the containers run with ``--cpu-shares``
  ``verifier_sandbox_cpu_shares`` (256, docker's default is 1024) and
  docker-compose gives Postgres and Redis 2048, so under contention the data
  stores, and the API answering through them, win.

pytest-xdist's ``-n auto`` reads ``PYTEST_XDIST_AUTO_NUM_WORKERS``
(:func:`xdist_env`), so a project whose own ``addopts`` say ``-n auto`` starts
as many workers as its container has CPUs, not the host's core count.
"""

from __future__ import annotations

import asyncio
import contextlib
import fcntl
import logging
import math
import os
import time
from pathlib import Path
from typing import TYPE_CHECKING

from life_graph.config import settings

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

logger = logging.getLogger(__name__)

#: How often a check waiting for a slot looks again.
SLOT_POLL_SECONDS = 1.0


def host_cpus() -> int:
    """The CPUs this process may run on (the affinity mask, else the core count)."""
    try:
        return max(1, len(os.sched_getaffinity(0)))
    except (AttributeError, OSError):
        return max(1, os.cpu_count() or 1)


def cpu_budget() -> float:
    """CPUs the verifier and sandbox containers may take together."""
    configured = float(settings.verifier_cpu_budget or 0)
    if configured > 0:
        return min(configured, float(host_cpus()))
    return max(1.0, host_cpus() / 2)


def max_parallel() -> int:
    """How many check containers may run at once, host-wide."""
    return max(1, int(settings.verifier_max_parallel))


def _fmt(cpus: float) -> str:
    return f"{cpus:.2f}".rstrip("0").rstrip(".")


def container_cpus(configured: str | None = None) -> str:
    """``--cpus`` for one check container: its share of the budget, at most *configured*."""
    share = cpu_budget() / max_parallel()
    raw = configured if configured is not None else settings.verifier_sandbox_cpus
    try:
        ceiling = float(raw)
    except (TypeError, ValueError):
        ceiling = share
    if ceiling <= share and raw is not None:
        return str(raw)  # within its share: the configured value, as written
    return _fmt(max(0.5, share))


def xdist_workers(cpus: str) -> int:
    """pytest-xdist workers for a container with *cpus* CPUs (at least 1)."""
    try:
        return max(1, math.floor(float(cpus)))
    except (TypeError, ValueError):
        return 1


def xdist_env(cpus: str) -> list[str]:
    """``docker run`` arguments that make ``pytest -n auto`` use *cpus* workers."""
    return ["-e", f"PYTEST_XDIST_AUTO_NUM_WORKERS={xdist_workers(cpus)}"]


def cpu_share_args() -> list[str]:
    """``--cpu-shares`` for a verifier or sandbox container."""
    return ["--cpu-shares", str(int(settings.verifier_sandbox_cpu_shares))]


def slots_dir() -> Path:
    raw = settings.verifier_sandbox_cache_dir or "~/.cache/life-graph/verifier-envs"
    return Path(raw).expanduser().parent / "verify-slots"


def _try_lock(path: Path) -> int | None:
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return fd


@contextlib.asynccontextmanager
async def verify_slot(label: str = "check") -> AsyncIterator[int]:
    """Hold one of the host-wide check slots for the duration of the block.

    Waits (polling every :data:`SLOT_POLL_SECONDS`) while all
    :func:`max_parallel` slots are held. Yields the slot number.
    """
    root = slots_dir()
    root.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    warned = False
    while True:
        for slot in range(max_parallel()):
            fd = _try_lock(root / f"slot-{slot}.lock")
            if fd is None:
                continue
            waited = time.monotonic() - started
            if waited >= 5:
                logger.info("Verifier slot %d for %s after %.0fs", slot, label, waited)
            try:
                yield slot
            finally:
                with contextlib.suppress(OSError):
                    fcntl.flock(fd, fcntl.LOCK_UN)
                os.close(fd)
            return
        if not warned and time.monotonic() - started > 60:
            logger.info("Verifier %s still waiting for one of %d slots", label, max_parallel())
            warned = True
        await asyncio.sleep(SLOT_POLL_SECONDS)
