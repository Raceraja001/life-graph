"""Tool watch: weekly GitHub facts for every tool in the v2 library.

A port of race-app's ``docs/v2/watch.ts`` (docs/specs/research-and-tech-watch.md,
AC-10.18 to AC-10.21). For each library tool with a repository it asks GitHub
for the stars, the last release, the licence and whether the repository is
archived, compares with the facts kept from the last run (``tool_facts``; the
library's own last facts on the first run), and says what changed in plain
words. The Monday brief shows the changes (``brief_lines``).

What is news: a new release, a licence change, a repository archived (or
active again), and a stars trend worth a look (fast growth or a real drop).
A few new stars are not news.

GitHub is asked through the ``gh`` command Life Graph already uses for pull
requests (``driver_gh_bin``), which holds its own login: this code never sees
or logs a token. Without a working ``gh`` it asks the public API without a
login, slowly, and stops at the rate limit, keeping the old facts for the rest.
It only reads public pages; it never installs or runs a tool.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from life_graph.config import settings
from life_graph.services import tool_library
from life_graph.watchers.base import BaseWatcher, Severity
from life_graph.watchers.framework import WatcherFramework
from life_graph.watchers.models import ToolFacts, WatchEvent
from life_graph.watchers.provision import ensure_config

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from life_graph.services.tool_library import Tool

logger = logging.getLogger(__name__)

WATCHER_NAME = "tool_watch"
_GH_TIMEOUT = 30
_CONCURRENCY = 4
_PUBLIC_API = "https://api.github.com"
_PUBLIC_PAUSE = 1.0  # seconds between unauthenticated calls (60 an hour allowed)
# Kind -> order in the brief: the most serious first.
KINDS = {"archived": 0, "licence": 1, "active": 2, "release": 3, "stars_up": 4, "stars_down": 5}
BRIEF_MAX = 12


class RateLimitedError(Exception):
    """GitHub said stop; the rest keep their old facts."""


# ── Asking GitHub ────────────────────────────────────────────


class GitHub:
    """GitHub's REST API, through ``gh`` when it works, else public and slow.

    ``get`` returns the decoded JSON, or None when GitHub has no answer for
    that path (404: no such repository, no release). Any other failure raises,
    so a tool is never reported changed because a call failed."""

    def __init__(self, gh_bin: str | None = None) -> None:
        self.gh_bin = gh_bin
        self.mode: str | None = None  # "gh" | "public", chosen on first use
        self._client: Any = None
        self._lock = asyncio.Lock()
        self.calls = 0

    async def _gh(self, path: str) -> tuple[int, str, str]:
        proc = await asyncio.create_subprocess_exec(
            self.gh_bin or "gh",
            "api",
            path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, "GH_PROMPT_DISABLED": "1", "NO_COLOR": "1"},
        )
        try:
            out, err = await asyncio.wait_for(proc.communicate(), timeout=_GH_TIMEOUT)
        except TimeoutError:
            proc.kill()
            await proc.communicate()
            raise
        return proc.returncode or 0, out.decode(errors="replace"), err.decode(errors="replace")

    async def _choose(self) -> None:
        if self.mode:
            return
        if self.gh_bin:
            try:
                code, _, _ = await self._gh("rate_limit")  # free: does not count
                if code == 0:
                    self.mode = "gh"
                    return
            except (OSError, TimeoutError):
                pass
        logger.info("tool watch: gh is not usable; asking GitHub's public API slowly")
        self.mode = "public"

    async def get(self, path: str) -> Any | None:
        await self._choose()
        self.calls += 1
        if self.mode == "gh":
            code, out, err = await self._gh(path)
            if code == 0:
                return json.loads(out or "null")
            if "HTTP 404" in err:
                return None
            if "rate limit" in err.lower() or "HTTP 403" in err or "HTTP 429" in err:
                raise RateLimitedError(path)
            # First line only: gh prints the request, never the token.
            raise RuntimeError(f"gh api {path}: {err.strip().splitlines()[:1]}")
        return await self._public(path)

    async def _public(self, path: str) -> Any | None:
        import httpx

        async with self._lock:  # one at a time, with a pause: polite without a login
            if self._client is None:
                self._client = httpx.AsyncClient(
                    timeout=20,
                    headers={
                        "Accept": "application/vnd.github+json",
                        "User-Agent": "LifeGraph-ToolWatch/1.0",
                    },
                )
            reply = await self._client.get(f"{_PUBLIC_API}/{path}")
            await asyncio.sleep(_PUBLIC_PAUSE)
        if reply.status_code == 404:
            return None
        if reply.status_code in (403, 429) or reply.headers.get("x-ratelimit-remaining") == "0":
            raise RateLimitedError(path)
        reply.raise_for_status()
        return reply.json()

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()


async def read_facts(github: GitHub, repo: str, today: date) -> dict[str, Any] | None:
    """A repository's facts as race-app's live-facts.json keeps them; None when
    GitHub has no such repository."""
    info = await github.get(f"repos/{repo}")
    if not info:
        return None
    release = await github.get(f"repos/{repo}/releases/latest")
    return {
        "stars": info.get("stargazers_count"),
        "licence": ((info.get("license") or {}).get("spdx_id")) or "none shown",
        "release": (release or {}).get("tag_name"),
        "releaseDate": ((release or {}).get("published_at") or "")[:10] or None,
        "lastChange": (info.get("pushed_at") or "")[:10] or None,
        "archived": bool(info.get("archived")),
        "checked": today.isoformat(),
    }


# ── What changed ─────────────────────────────────────────────


@dataclass(frozen=True)
class Change:
    """One thing worth telling the owner about a tool."""

    tool_id: str
    repo: str
    kind: str
    text: str
    old: Any = None
    new: Any = None

    @property
    def severity(self) -> Severity:
        return Severity.IMPORTANT if self.kind in ("archived", "licence") else Severity.INFO


def _days_between(old: dict[str, Any], new: dict[str, Any]) -> int:
    try:
        return max(
            1, (date.fromisoformat(new["checked"]) - date.fromisoformat(old["checked"])).days
        )
    except (KeyError, TypeError, ValueError):
        return 7


def _n(value: int) -> str:
    return f"{value:,}"


def compare(tool: Tool, old: dict[str, Any] | None, new: dict[str, Any]) -> list[Change]:
    """What changed between two sets of facts, in plain words. Nothing to
    compare with (a tool new to the library) is not news."""
    if not old:
        return []
    name, repo = tool.short_name, tool.repo or ""
    out: list[Change] = []

    def add(kind: str, text: str, before: Any = None, after: Any = None) -> None:
        out.append(Change(tool.id, repo, kind, text, before, after))

    if new.get("archived") and not old.get("archived"):
        add("archived", f"{name} has closed down: its GitHub repository is now archived.")
    elif old.get("archived") and not new.get("archived"):
        add("active", f"{name} is active again: its repository is no longer archived.")
    if old.get("licence") and new.get("licence") and old["licence"] != new["licence"]:
        add(
            "licence",
            f"{name} changed its licence from {old['licence']} to {new['licence']}.",
            old["licence"],
            new["licence"],
        )
    if new.get("release") and new.get("release") != old.get("release"):
        when = f" ({new['releaseDate']})" if new.get("releaseDate") else ""
        add(
            "release",
            f"{name} has a new release: {new['release']}{when}.",
            old.get("release"),
            new["release"],
        )
    before, now = old.get("stars"), new.get("stars")
    if isinstance(before, int) and isinstance(now, int) and before > 0:
        delta, days = now - before, _days_between(old, new)
        span = f"in {days} day{'s' if days != 1 else ''}"
        pct = round(100 * delta / before)
        # Weekly: +10% and at least 500 stars, or 5,000 stars whatever the size,
        # is a tool taking off; a 5% drop of at least 200 is people leaving.
        if delta >= 5000 or (delta >= 500 and delta >= before * 0.10):
            add(
                "stars_up",
                f"{name} is growing fast: {_n(before)} → {_n(now)} stars (+{pct}%) {span}.",
                before,
                now,
            )
        elif delta <= -200 and -delta >= before * 0.05:
            add(
                "stars_down",
                f"{name} is losing stars: {_n(before)} → {_n(now)} ({pct}%) {span}.",
                before,
                now,
            )
    return out


# ── The watcher ──────────────────────────────────────────────


class ToolWatchWatcher(BaseWatcher):
    """Weekly: GitHub release, licence, archived and stars trend for the v2 library's tools."""

    name = WATCHER_NAME
    display_name = "Tool watch (v2 library)"
    default_schedule = "0 21 * * 0"  # Sundays 21:00 UTC, before Monday's brief

    async def execute(self) -> None:

        library = tool_library.load()
        tools = {t.repo: t for t in library.tools if t.repo}
        if not tools:
            self.logger.info("tool watch: the v2 library is empty; nothing to check")
            return
        async with self.session_factory() as session:
            rows = (
                (
                    await session.execute(
                        select(ToolFacts).where(ToolFacts.tenant_id == self.tenant_id)
                    )
                )
                .scalars()
                .all()
            )
        # Kept facts first; the library's own last facts (race-app's
        # live-facts.json) for a tool this watcher has not checked yet.
        before = {repo: t.facts for repo, t in tools.items() if t.facts}
        before.update({r.repo: r.facts for r in rows if r.facts})

        github = GitHub(self.settings.get("gh_bin") or settings.driver_gh_bin)
        today = datetime.now(UTC).date()
        now_facts: dict[str, dict[str, Any]] = {}
        failed: list[str] = []
        limited = asyncio.Event()
        gate = asyncio.Semaphore(_CONCURRENCY)

        async def check(repo: str) -> None:
            async with gate:
                if limited.is_set():
                    failed.append(repo)
                    return
                try:
                    facts = await read_facts(github, repo, today)
                except RateLimitedError:
                    limited.set()
                    failed.append(repo)
                    return
                except Exception as exc:  # noqa: BLE001 - one tool never stops the run
                    self.logger.info("tool watch: no answer for %s (%s)", repo, type(exc).__name__)
                    failed.append(repo)
                    return
                if facts is None:
                    failed.append(repo)  # gone or renamed: keep the old facts
                else:
                    now_facts[repo] = facts

        try:
            await asyncio.gather(*(check(repo) for repo in tools))
        finally:
            await github.close()

        changes = [
            c
            for repo, facts in now_facts.items()
            for c in compare(tools[repo], before.get(repo), facts)
        ]
        changes.sort(key=lambda c: (KINDS.get(c.kind, 9), c.tool_id))
        await self._store(now_facts, tools)
        for c in changes:
            self.emit_event(
                severity=c.severity,
                title=c.text[:300],
                details={
                    "kind": c.kind,
                    "tool": c.tool_id,
                    "repo": c.repo,
                    "old": c.old,
                    "new": c.new,
                    "url": f"https://github.com/{c.repo}",
                },
                summary=c.text,
            )
        summary = (
            f"Tool watch: {len(now_facts)} of {len(tools)} repositories checked, "
            f"{len(changes)} changes"
            + (f", {len(failed)} without an answer" if failed else "")
            + (" (GitHub rate limit reached)" if limited.is_set() else "")
            + f"; via {github.mode or 'nothing'}."
        )
        self.emit_event(
            severity=Severity.INFO,
            title="Tool watch summary",
            details={
                "kind": "summary",
                "checked": len(now_facts),
                "repos": len(tools),
                "changes": len(changes),
                "failed": sorted(failed)[:50],
                "rate_limited": limited.is_set(),
                "mode": github.mode,
                "calls": github.calls,
            },
            summary=summary,
        )
        self.logger.info(summary)

    async def _store(self, facts: dict[str, dict[str, Any]], tools: dict[str, Tool]) -> None:
        if not facts:
            return

        now = datetime.now(UTC)
        async with self.session_factory() as session:
            for repo, f in facts.items():
                stmt = insert(ToolFacts).values(
                    tenant_id=self.tenant_id,
                    repo=repo,
                    tool_id=tools[repo].id,
                    facts=f,
                    checked_at=now,
                )
                await session.execute(
                    stmt.on_conflict_do_update(
                        index_elements=["tenant_id", "repo"],
                        set_={"facts": f, "tool_id": tools[repo].id, "checked_at": now},
                    )
                )
            await session.commit()


# ── Running it, and the brief ────────────────────────────────


async def run_for_tenant(session_factory: Any, tenant_id: str) -> dict[str, Any]:
    """Run the tool watch for one tenant through the watcher lifecycle (run
    record, events, auto-disable after 5 failures), creating its config row
    on first use."""

    async with session_factory() as session:
        await ensure_config(
            session,
            tenant_id,
            WATCHER_NAME,
            ToolWatchWatcher.display_name,
            "Weekly GitHub release, licence, archived and stars trend of the v2 library's tools.",
            schedule=ToolWatchWatcher.default_schedule,
        )
        await session.commit()
    framework = WatcherFramework(session_factory)
    framework.register(ToolWatchWatcher)
    return await framework.run_watcher(tenant_id, WATCHER_NAME)


async def brief_lines(
    session: AsyncSession, tenant_id: str, now: datetime | None = None
) -> list[str]:
    """Monday's "Tools we watch" lines: the changes found in the last 7 days,
    the most serious first (AC-10.21). Nothing changed -> []."""

    now = now or datetime.now(UTC)
    rows = (
        (
            await session.execute(
                select(WatchEvent)
                .where(
                    WatchEvent.tenant_id == tenant_id,
                    WatchEvent.watcher_name == WATCHER_NAME,
                    WatchEvent.created_at >= now - timedelta(days=7),
                )
                .order_by(WatchEvent.created_at)
            )
        )
        .scalars()
        .all()
    )
    changes = [r for r in rows if (r.details or {}).get("kind") in KINDS]
    if not changes:
        return []
    changes.sort(key=lambda r: KINDS[r.details["kind"]])
    lines = ["Tools we watch (GitHub, last 7 days):"]
    lines += [f"  - {r.summary or r.title}" for r in changes[:BRIEF_MAX]]
    if len(changes) > BRIEF_MAX:
        lines.append(f"  - and {len(changes) - BRIEF_MAX} more changes.")
    return lines
