"""Style seed -> design kit, through the design-kit Node package (design-kit/ in this repository).

The generator itself is JavaScript because the libraries it rests on are:
material-color-utilities, Adobe Leonardo and Style Dictionary, each an unmodified
npm dependency (design-kit/package.json). It is deterministic -- no model in the
loop -- so the same seed always gives the same files; see design-kit/src/ and its
tests.

Loading those libraries takes seconds on a slow disk, so one ``kit.mjs --serve``
process is kept per event loop and fed one JSON line per request (a lock keeps it
one request at a time). Answers are cached by request. A process that dies or
times out is replaced on the next request.

Raises :class:`SeedError` for a seed the generator refuses (HTTP 400) and
:class:`KitUnavailableError` when Node or the package's ``node_modules`` is
missing (HTTP 503: run ``npm ci --ignore-scripts`` in design-kit/).
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import json
import logging
from collections import OrderedDict
from pathlib import Path
from typing import Any

from life_graph.config import settings
from life_graph.services.design import house_rules

logger = logging.getLogger(__name__)

FEELS = ("balanced", "calm", "vivid", "muted", "playful", "mono")
DENSITIES = ("compact", "comfortable", "spacious")
RADII = ("none", "sm", "md", "lg", "full")
FILES = ("DESIGN.md", "SKILL.md", "tailwind-theme.css", "theme.css", "tokens.json")
_CACHE_SIZE = 32
_MAX_LINE = 4_000_000


class SeedError(ValueError):
    """The generator refused the seed; the message says why."""


class KitUnavailableError(RuntimeError):
    """The generator cannot run here (no Node, or design-kit's node_modules missing)."""


def kit_dir() -> Path:
    if settings.design_kit_dir:
        return Path(settings.design_kit_dir)
    return Path(__file__).resolve().parents[3] / "design-kit"


def availability() -> str:
    """ "" when kits can be generated here, else why not."""
    root = kit_dir()
    if not (root / "bin" / "kit.mjs").is_file():
        return f"the design-kit package is missing ({root})"
    if not (root / "node_modules" / "style-dictionary").is_dir():
        return f"design-kit dependencies are not installed: run `npm ci --ignore-scripts` in {root}"
    return ""


class _Server:
    """One ``kit.mjs --serve`` process."""

    def __init__(self) -> None:
        self.proc: asyncio.subprocess.Process | None = None
        self.lock = asyncio.Lock()

    async def _start(self) -> asyncio.subprocess.Process:
        why = availability()
        if why:
            raise KitUnavailableError(why)
        try:
            return await asyncio.create_subprocess_exec(
                settings.design_kit_node,
                str(kit_dir() / "bin" / "kit.mjs"),
                "--serve",
                cwd=str(kit_dir()),
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
                limit=_MAX_LINE,
            )
        except OSError as exc:
            raise KitUnavailableError(f"node could not start: {exc}") from exc

    async def stop(self) -> None:
        proc, self.proc = self.proc, None
        if proc is not None and proc.returncode is None:
            with contextlib.suppress(ProcessLookupError):
                proc.kill()
            with contextlib.suppress(Exception):
                await proc.wait()

    async def ask(self, payload: dict[str, Any]) -> dict[str, Any]:
        line = (json.dumps(payload) + "\n").encode("utf-8")
        async with self.lock:
            for attempt in (1, 2):
                if self.proc is None or self.proc.returncode is not None:
                    self.proc = await self._start()
                assert self.proc.stdin is not None and self.proc.stdout is not None
                try:
                    self.proc.stdin.write(line)
                    await self.proc.stdin.drain()
                    raw = await asyncio.wait_for(
                        self.proc.stdout.readline(), timeout=settings.design_kit_timeout
                    )
                except (TimeoutError, BrokenPipeError, ConnectionResetError, ValueError) as exc:
                    await self.stop()
                    if attempt == 2:
                        raise KitUnavailableError(f"the generator did not answer: {exc!r}") from exc
                    continue
                if not raw:
                    await self.stop()
                    if attempt == 2:
                        raise KitUnavailableError("the generator exited without an answer")
                    continue
                return json.loads(raw)
        raise KitUnavailableError("unreachable")


_servers: dict[int, _Server] = {}
_cache: OrderedDict[str, dict[str, Any]] = OrderedDict()


def _server() -> _Server:
    loop = asyncio.get_running_loop()
    server = _servers.get(id(loop))
    if server is None:
        _servers.clear()  # a new loop (tests, a restart): older processes die with their pipes
        server = _servers[id(loop)] = _Server()
    return server


async def _ask(payload: dict[str, Any]) -> dict[str, Any]:
    key = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    answer = await _server().ask(payload)
    if not answer.get("ok"):
        if answer.get("kind") == "seed":
            raise SeedError(str(answer.get("error") or "the seed was refused"))
        raise KitUnavailableError(f"the generator failed: {answer.get('error')}")
    _cache[key] = answer
    while len(_cache) > _CACHE_SIZE:
        _cache.popitem(last=False)
    return answer


async def generate(seed: dict[str, Any], *, with_house_rules: bool = True) -> dict[str, Any]:
    """The kit for *seed*: ``{seed, notes, adjustments, contrast, files}``.

    ``files`` maps each of :data:`FILES` to its text. With *with_house_rules*,
    SKILL.md carries the current house rules.
    """
    payload: dict[str, Any] = {"command": "generate", "seed": seed}
    if with_house_rules:
        rules = house_rules.current()
        payload |= {"house_rules": rules.text, "house_rules_version": rules.version}
    return await _ask(payload)


async def normalise(seed: dict[str, Any]) -> dict[str, Any]:
    """``{seed, notes}``: the seed with its defaults filled in and fonts checked."""
    return await _ask({"command": "normalise", "seed": seed})


def lowest_ratio(contrast: dict[str, list[dict[str, Any]]]) -> float | None:
    ratios = [
        p["ratio"] for pairs in contrast.values() for p in pairs if p.get("ratio") is not None
    ]
    return min(ratios) if ratios else None
