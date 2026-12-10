"""Still true? Once a week the owner confirms facts that can change (docs/specs/memory-map.md).

Plan: docs/plans/2026-12-10-memory-map-next.md, part 1. The owner chose 5 questions a week,
Sunday 07:00, and asking again 6 months after a "yes".

* :func:`classify` (hourly, after the map's enrichment) asks the local model once per memory
  whether its fact can change (a job, an address, a loan, a school class) or is fixed (a
  birthplace, a name), and keeps the answer in ``properties.map_changes``.
* :func:`pick` (weekly) tops the open "still true?" questions up to 5. They are interview
  questions (origin ``still_true``), so the brief, the phone and the map all show them.
* :func:`apply` reads the answer: "yes" marks the memory checked; "ended" (or "no", optionally
  with a month) ends it on the owner's word; anything else is the new fact, captured as a memory,
  and the old one ends today.
"""

from __future__ import annotations

import json
import logging
import re
import uuid
from datetime import UTC, date, datetime, time, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.models.db import InterviewQuestion, Memory

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

ORIGIN = "still_true"
PER_WEEK = 5
#: A memory is first asked about this long after it was saved.
FIRST_AFTER = timedelta(days=30)
#: After "yes", ask again after this long.
AGAIN_AFTER = timedelta(days=182)
#: A question left unanswered is not asked again about the same memory for this long.
UNANSWERED_PAUSE = timedelta(days=60)
QUESTION_TTL = timedelta(days=7)

CHANGES_KEY = "map_changes"  # True / False, from the local model
CHECKED_KEY = "map_checked"  # "YYYY-MM-DD": the owner said it is still true
ASKED_KEY = "map_check_asked"  # "YYYY-MM-DD": last asked
OWNER_UNTIL_KEY = "owner_until"  # "YYYY-MM-DD": the owner said it ended
WHEN_KEY = "map_when"  # the timeline's dates (services/memory_map.py)

_YES = {"yes", "y", "yes.", "still true", "yes still true", "true", "correct", "same"}
_ENDED = re.compile(
    r"(?:no|ended|it ended|not anymore|no longer|not now)[.!]?"
    r"(?:\s+(?:in|on|since)?\s*(\d{4}(?:-\d{1,2}(?:-\d{1,2})?)?))?"
)

_CHANGES_PROMPT = (
    "Each numbered line is one memory about the owner. Say which describe something that can "
    "change over time: a job or employer, where someone lives or studies, a school class, a loan "
    "or bill, an illness or medicine, a device or plan the owner uses, a habit, a project's state. "
    "NOT: births, names, where someone is from, past events that are over, dated one-time plans, "
    'general knowledge. Reply ONLY JSON: {"changes": [line numbers]} (may be empty).'
)


def _today() -> date:
    return datetime.now(UTC).date()


def _parse_day(text: str | None) -> date | None:
    if not text:
        return None
    m = re.fullmatch(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", text.strip())
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2) or 1), int(m.group(3) or 1))
    except ValueError:
        return None


def read_answer(answer: str) -> tuple[str, date | None, str]:
    """("yes" | "ended" | "changed", end day for "ended", the new fact for "changed")."""
    text = re.sub(r"\s+", " ", (answer or "").strip())
    low = text.lower()
    if low in _YES:
        return "yes", None, ""
    m = _ENDED.fullmatch(low)
    if m:
        return "ended", _parse_day(m.group(1)), ""
    return "changed", None, text


async def classify(session: AsyncSession, tenant_id: str, lm: Any, *, batch: int = 20) -> int:
    """Mark active memories not read yet as changeable or fixed (local model). Returns marked."""
    mems = list(
        await session.scalars(
            select(Memory)
            .where(
                Memory.tenant_id == tenant_id,
                Memory.status == "active",
                ~Memory.properties.has_key(CHANGES_KEY),
            )
            .order_by(Memory.created_at.desc())
            .limit(batch)
        )
    )
    if not mems:
        return 0
    lines = "\n".join(f"{i}. {m.content[:300]}" for i, m in enumerate(mems, 1))
    reply = await lm.chat_local_only(
        messages=[
            {"role": "system", "content": _CHANGES_PROMPT},
            {"role": "user", "content": lines},
        ],
        max_tokens=200,
    )
    if not reply:  # model away: try next hour
        return 0
    found = re.search(r"\{.*\}", reply, re.S)
    try:
        got = json.loads(found.group(0)) if found else {}
    except ValueError:
        got = {}
    if not isinstance(got, dict) or not isinstance(got.get("changes"), list):
        return 0
    picked = {n for n in got["changes"] if isinstance(n, int)}
    for i, m in enumerate(mems, 1):
        m.properties = {**(m.properties or {}), CHANGES_KEY: i in picked}
    return len(mems)


def _is_plan(props: dict[str, Any], today: date) -> bool:
    start = _parse_day(((props.get(WHEN_KEY) or {}).get("from")) or "")
    return start is not None and start > today


def _due(m: Memory, today: date) -> bool:
    props = m.properties or {}
    if props.get(CHANGES_KEY) is not True or props.get(OWNER_UNTIL_KEY) or m.valid_until:
        return False
    if _is_plan(props, today):
        return False
    saved = m.created_at.date() if m.created_at else today
    if today - saved < FIRST_AFTER:
        return False
    checked = _parse_day(props.get(CHECKED_KEY))
    if checked and today - checked < AGAIN_AFTER:
        return False
    asked = _parse_day(props.get(ASKED_KEY))
    return not (asked and today - asked < UNANSWERED_PAUSE)


async def pick(session: AsyncSession, tenant_id: str, *, per_week: int = PER_WEEK) -> int:
    """Top the open still-true questions up to *per_week*, oldest facts first. Returns added."""
    today = _today()
    open_qs = list(
        await session.scalars(
            select(InterviewQuestion).where(
                InterviewQuestion.tenant_id == tenant_id,
                InterviewQuestion.origin == ORIGIN,
                InterviewQuestion.status.in_(["pending", "asked"]),
            )
        )
    )
    need = per_week - len(open_qs)
    if need <= 0:
        return 0
    open_ids = {(q.origin_ref or {}).get("memory_id") for q in open_qs}
    mems = await session.scalars(
        select(Memory)
        .where(
            Memory.tenant_id == tenant_id,
            Memory.status == "active",
            Memory.properties[CHANGES_KEY].as_boolean().is_(True),
        )
        .order_by(Memory.created_at.asc())
    )
    added = 0
    for m in mems:
        if added >= need:
            break
        if str(m.id) in open_ids or not _due(m, today):
            continue
        session.add(
            InterviewQuestion(
                id=uuid.uuid4(),
                tenant_id=tenant_id,
                question=f"Still true? “{m.content[:240]}”",
                origin=ORIGIN,
                origin_ref={"memory_id": str(m.id)},
                priority=0.4,
                status="pending",
                expires_at=datetime.now(UTC) + QUESTION_TTL,
            )
        )
        m.properties = {**(m.properties or {}), ASKED_KEY: today.isoformat()}
        added += 1
    return added


def capture_text(old: str, new: str) -> str:
    """What is captured for a "changed" answer, so extraction knows what it replaces."""
    return f"Update to an earlier fact (“{old}”). Now: {new}"


async def apply(session: AsyncSession, tenant_id: str, q: InterviewQuestion, answer: str) -> str:
    """Act on the owner's answer. Returns the text to capture as a memory, or "" for none."""
    kind, end, new = read_answer(answer)
    mid = (q.origin_ref or {}).get("memory_id")
    mem = None
    if mid:
        mem = await session.scalar(
            select(Memory).where(Memory.tenant_id == tenant_id, Memory.id == uuid.UUID(mid))
        )
    if mem is None:  # memory gone: keep a changed fact anyway
        return new
    today = _today()
    props = dict(mem.properties or {})
    if kind == "yes":
        props[CHECKED_KEY] = today.isoformat()
        mem.properties = props
        return ""
    end = end or today
    props[OWNER_UNTIL_KEY] = end.isoformat()
    mem.properties = props
    # The owner's word, so recall may use it too (unlike the model's timeline guess).
    mem.valid_until = datetime.combine(end, time(0), tzinfo=UTC)
    return capture_text(mem.content, new) if kind == "changed" else ""
