"""The bot's ready-made answers: plain code over the facts, no model (pure).

race-app docs/specs/PET_BOT.md AC-1 and AC-7. The four questions the chat
offers as buttons are answered here, so they are instant, always agree with
the records, and still work when the local model is off.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any, Literal

from life_graph.services.dev.ask_facts import Fact, clock, when

Ready = Literal["needs", "doing", "failed", "live"]

#: Items shown under one answer; the sentence says how many there are in all.
SHOWN = 5

_READY_WORDS: dict[str, Ready] = {
    "what needs me": "needs",
    "what are my agents doing": "doing",
    "what failed and why": "failed",
    "what went live": "live",
}
#: A request to do something, not a question: "approve it", "can you retry that?"
_ACTION = re.compile(
    r"^(?:ok(?:ay)?|hey|hi|now|please|just|go ahead and|(?:can|could|will|would) you|\s|,)*"
    r"(approve|reject|retry|merge|cancel|dismiss|delete|remove|deploy|release|restart|start|stop"
    r"|fix|build|create|add|change|install|undo|roll back)\b",
    re.IGNORECASE,
)

ANSWERS_ONLY = "I can only answer for now, so I can't do that. You can do it from your Inbox."


def ready_of(question: str) -> Ready | None:
    """The ready-made question this text is, word for word, or None."""
    return _READY_WORDS.get(" ".join(re.sub(r"[^a-z ]", " ", question.lower()).split()))


def asks_for_action(question: str) -> bool:
    return bool(_ACTION.match(question.strip()))


def count(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def item(f: Fact) -> dict[str, Any]:
    return {"kind": f.kind, "title": f.title, "meta": f.meta, "detail": f.detail, "open": f.open}


def _of(facts: list[Fact], kind: str) -> list[Fact]:
    return [f for f in facts if f.kind == kind]


def _needs(facts: list[Fact]) -> tuple[str, list[Fact]]:
    rows = _of(facts, "needs")
    if not rows:
        return "Nothing needs you right now.", []
    return f"{count(len(rows), 'thing needs', 'things need')} you.", rows


def _doing(facts: list[Fact], now: datetime) -> tuple[str, list[Fact]]:
    rows, queued = _of(facts, "running"), _of(facts, "waiting")
    if not rows and not queued:
        return "Nothing is running right now.", []
    said = (
        f"{count(len(rows), 'agent is', 'agents are')} working."
        if rows
        else "Nothing is running yet."
    )
    if queued:
        said += f" {count(len(queued), 'task is', 'tasks are')} waiting to start."
    return said, rows + queued


def _failed(facts: list[Fact]) -> tuple[str, list[Fact]]:
    rows, closed = _of(facts, "failed"), len(_of(facts, "closed"))
    if not rows:
        said = f"{closed} failed and {'was' if closed == 1 else 'were'} closed." if closed else ""
        return f"No open failures in the last 7 days. {said}".strip(), []
    said = f"{count(len(rows), 'task', 'tasks')} failed in the last 7 days."
    if closed:
        said += f" {closed} more {'was' if closed == 1 else 'were'} already closed."
    return f"{said} The newest: {rows[0].detail[0].lower()}{rows[0].detail[1:]}.", rows


def _live(
    facts: list[Fact], update: dict[str, Any] | None, now: datetime, tz: str
) -> tuple[str, list[Fact]]:
    rows = [f for f in _of(facts, "live") if f.at and now - f.at <= timedelta(hours=24)]
    said = []
    at = when((update or {}).get("at"))
    if at and (update or {}).get("result") == "live":
        said.append(f"race-app was last updated {clock(at, now, tz)}, and the update stayed live.")
    elif at:
        said.append(f"race-app's last update was taken back {clock(at, now, tz)}.")
    merged = count(len(rows), "change was", "changes were") if rows else "No changes were"
    said.append(f"{merged} merged by your agents in the last 24 hours.")
    return " ".join(said), rows


def ready_answer(
    ready: Ready, facts: list[Fact], update: dict[str, Any] | None, now: datetime, tz: str
) -> dict[str, Any]:
    """The answer to one of the four ready-made questions."""
    if ready == "needs":
        said, rows = _needs(facts)
    elif ready == "doing":
        said, rows = _doing(facts, now)
    elif ready == "failed":
        said, rows = _failed(facts)
    else:
        said, rows = _live(facts, update, now, tz)
    return {
        "status": "ok",
        "answer": said,
        "items": [item(f) for f in rows[:SHOWN]],
        "more": max(0, len(rows) - SHOWN),
    }
