"""What race-app's bot may talk about: facts read from the live records (pure).

race-app docs/specs/PET_BOT.md. The bot answers "what needs me?" and "why did
that fail?" from these facts only, never from memories. A fact is one task or
decision, with a plain reason and what a button should open.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from life_graph.services.dev.automation.status import RUNNING_STATUSES, failure_reason

#: How far back finished and failed work is read.
WINDOW = timedelta(days=7)
#: At most this many facts of one kind reach the model or the owner.
MAX_PER_KIND = 20

#: A failed check in plain words; the rest say "a code check".
CHECK_WORDS = {
    "tests_pass": "the project's tests did not pass",
    "tests_no_new_failures": "the project's tests did not pass",
    "tests_reliable": "its new tests do not give the same result every time",
    "acceptance_tests_pass": "it does not do what the spec asks",
    "tests_catch_mutants": "its new tests would miss a real mistake",
    "diff_coverage": "not enough tests for the new code",
    "change_explained": "the agent did not explain its change",
    "lint_clean_diff": "the code style check",
    "types_clean_diff": "the type check",
    "build_ok_diff": "the app did not build",
    "complexity_ratchet": "the new code is too complicated",
    "diff_within_scope": "it changed files outside its job",
    "size_limits_diff": "a file got too long",
    "no_secrets_in_diff": "it may contain a password or key",
    "no_vulnerable_deps_in_diff": "it uses a package with a known security problem",
    "ui_geometry": "something on the screen overlaps or runs over",
    "check_contrast": "some text is too faint",
    "token_contrast": "some text is too faint",
}


@dataclass(frozen=True)
class Fact:
    """One thing that is true right now, or happened in the last week."""

    kind: str  # needs | running | waiting | failed | closed | live
    title: str
    meta: str  # short: "life-graph, 3 h ago"
    detail: str = ""  # the reason, in words
    at: datetime | None = None
    project: str = ""
    open: dict[str, str] = field(default_factory=dict)  # {"type": "task" | "inbox", "id": ...}


def when(value: Any) -> datetime | None:
    """An ISO text or datetime as an aware datetime, or None."""
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if not isinstance(value, datetime):
        return None
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def ago(at: datetime | None, now: datetime) -> str:
    """ "7 min", "3 h" or "2 days"."""
    if at is None:
        return ""
    minutes = max(0, int((now - at).total_seconds() // 60))
    if minutes < 60:
        return f"{minutes} min"
    if minutes < 48 * 60:
        return f"{minutes // 60} h"
    return f"{minutes // (24 * 60)} days"


def clock(at: datetime, now: datetime, tz: str) -> str:
    """ "at 17:13" today, else "on 23 Dec at 17:13", in the owner's time zone."""
    zone = ZoneInfo(tz)
    local = at.astimezone(zone)
    if local.date() == now.astimezone(zone).date():
        return f"at {local:%H:%M}"
    return f"on {local.day} {local:%b} at {local:%H:%M}"


def short(text: Any, limit: int = 80) -> str:
    """The first line, without markdown marks, cut at a word."""
    lines = str(text or "").strip().splitlines()
    line = " ".join(re.sub(r"[`*_#]+", "", lines[0]).split()) if lines else ""
    if len(line) <= limit:
        return line
    return line[:limit].rsplit(" ", 1)[0].rstrip(" ,;:(-") + "…"


def _checks(names: list[str]) -> str:
    words = [CHECK_WORDS.get(n, "a code check") for n in names]
    return ", ".join(dict.fromkeys(words))


def plain_reason(error: str, failed_checks: list[str]) -> str:
    """Why a task failed, for someone who does not read code."""
    low = error.lower()
    if "second opinion asks a person" in low:
        said = error.split(";", 1)[1].strip() if ";" in error else ""
        return "The reviewer wants a person to look" + (f": {short(said, 160)}" if said else "")
    if "failed to authenticate" in low or "oauth" in low:
        return "The agent's sign-in had expired"
    if "connection is closed" in low or "connection refused" in low or "sqlalche" in low:
        return "Life Graph lost its database connection"
    if "verification failed" in low or "checks failed" in low:
        checks = _checks(failed_checks)
        return "Its checks did not pass" + (f": {checks}" if checks else "")
    return short(error, 160) or "No reason was recorded"


def _failure(view: dict[str, Any]) -> str | None:
    """Why the task failed, or None when it did not.

    ``failure_reason`` also reads "needs review" as failed checks, but a finished
    spec or mockup waiting for the owner is in that stage too: it is in the
    Inbox, and nothing about it failed.
    """
    waits = any(a.get("status") == "pending" for a in view.get("approvals") or [])
    if view.get("status") == "cancelled" or (view.get("status") != "failed" and waits):
        return None
    return failure_reason(view)


def _meta(*parts: str | None) -> str:
    return ", ".join(p for p in parts if p)


def task_facts(
    views: list[dict[str, Any]], failed_checks: dict[str, list[str]], now: datetime
) -> list[Fact]:
    """Facts from Life Graph's own tasks (``services/dev/tasks.serialize`` views)."""
    facts: list[Fact] = []
    for v in views:
        title, project = short(v.get("title")), v.get("project_name")
        target, name = {"type": "task", "id": str(v.get("id"))}, str(project or "")
        started = when(v.get("started_at")) or when(v.get("created_at"))
        ended = when(v.get("completed_at")) or started
        if v.get("status") in RUNNING_STATUSES:
            kind = "running" if v.get("status") == "running" else "waiting"
            facts.append(
                Fact(kind, title, _meta(project, ago(started, now)), "", started, name, target)
            )
            continue
        if ended is None or now - ended > WINDOW:
            continue
        meta = _meta(project, f"{ago(ended, now)} ago")
        reason = _failure(v)
        if v.get("stage") == "merged":
            facts.append(Fact("live", title, meta, "Merged", ended, name, target))
        elif v.get("status") == "failed" and v.get("stage") in ("dismissed", "pr_rejected"):
            detail = "It failed, and was then closed without merging"
            facts.append(Fact("closed", title, meta, detail, ended, name, target))
        elif reason:
            detail = plain_reason(reason, failed_checks.get(str(v.get("id")), []))
            facts.append(Fact("failed", title, meta, detail, ended, name, target))
    return facts


def needs_facts(
    inbox: list[dict[str, Any]] | None,
    approvals: list[dict[str, Any]],
    now: datetime,
) -> list[Fact]:
    """What waits for the owner.

    race-app sends the Inbox it is showing, so the bot and the pet count the
    same things. Without it (another caller), Life Graph's approvals are used.
    Either way the reason a change was held comes from Life Graph.
    """
    held = {str(a["id"]): str(a.get("note") or "") for a in approvals}
    rows = approvals if inbox is None else inbox
    facts = []
    for r in rows:
        rid, at = str(r.get("id") or ""), when(r.get("since"))
        note = held.get(rid.rsplit(":", 1)[-1], "").removeprefix("needs review: ")
        detail = f"Held for you: {note.removeprefix('needs review: ')}" if note else ""
        facts.append(
            Fact(
                "needs",
                short(r.get("title")),
                _meta(short(r.get("label"), 40), ago(at, now)),
                detail,
                at,
                open={"type": "inbox", "id": rid},
            )
        )
    return facts


def app_running(running: list[dict[str, Any]], now: datetime) -> list[Fact]:
    """The agents race-app itself runs, which Life Graph does not see."""
    facts = []
    for r in running:
        at = when(r.get("since"))
        who = _meta(short(r.get("agent"), 40), short(r.get("repo"), 40))
        target = {"type": "app-task", "id": str(r.get("id") or "")}
        facts.append(
            Fact(
                "running",
                short(r.get("title")),
                _meta(who, ago(at, now)),
                "",
                at,
                short(r.get("repo"), 40),
                target,
            )
        )
    return facts


def newest_first(facts: list[Fact]) -> list[Fact]:
    oldest = datetime.min.replace(tzinfo=UTC)
    return sorted(facts, key=lambda f: f.at or oldest, reverse=True)


def trim(facts: list[Fact]) -> list[Fact]:
    """At most :data:`MAX_PER_KIND` of each kind, in the order given."""
    seen: dict[str, int] = {}
    out = []
    for f in facts:
        seen[f.kind] = seen.get(f.kind, 0) + 1
        if seen[f.kind] <= MAX_PER_KIND:
            out.append(f)
    return out
