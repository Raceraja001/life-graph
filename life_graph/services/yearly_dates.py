"""Dates that come back every year: birthdays, anniversaries (docs/specs/memory-map.md AC-11).

Plan: docs/plans/2026-12-10-memory-map-next.md, part 2. The owner chose: shown on the map
14 days ahead, a phone notification on the day only.

* :func:`read_memories` (hourly, in the map job) asks the local model for yearly dates in
  memories that mention a birthday, anniversary or "born", once per memory, and stores them
  against the person or thing the memory names. A date the owner set is never changed.
* :func:`upcoming` lists the next ones within a window (the map's "coming up").
* :func:`set_by_owner` / :func:`remove` are the owner's corrections on the map.
"""

from __future__ import annotations

import calendar
import json
import logging
import re
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.models.assistant import Entity, MemoryEntity, YearlyDate
from life_graph.models.db import Memory

if TYPE_CHECKING:
    import uuid

    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

KINDS = ("birthday", "anniversary", "other")
#: Shown on the map this many days ahead (owner, 2026-12-10).
AHEAD_DAYS = 14
READ_MARK = "map_yearly_read"
#: Only memories that look like they hold one are sent to the model.
_HINT = re.compile(r"birthday|born|anniversary|b'?day|wedding day|பிறந்த|திருமண நாள்", re.I)

_PROMPT = (
    "Read one memory about the owner and the names linked to it. List dates that come back "
    "every year that the memory states: birthdays, wedding anniversaries, other yearly days "
    "(e.g. a death anniversary). Use ONLY names from the list, exactly as written. "
    "kind = birthday | anniversary | other (then label = 1-4 words). month and day "
    "are numbers; year only when the memory gives it (birth year, wedding year), else null. "
    "Never guess a date. Reply ONLY JSON: "
    '{"dates": [{"name": "...", "kind": "...", "label": null, "month": 3, "day": 12, '
    '"year": null}]} (may be empty).'
)


def _now() -> datetime:
    return datetime.now(UTC)


def valid(month: Any, day: Any, year: Any = None) -> tuple[int, int, int | None] | None:
    """(month, day, year) when they make a real date (29 Feb allowed), else None."""
    try:
        m, d = int(month), int(day)
        y = int(year) if year not in (None, "", "null") else None
    except (TypeError, ValueError):
        return None
    if not 1 <= m <= 12 or not 1 <= d <= calendar.monthrange(2024, m)[1]:
        return None
    if y is not None and not 1900 <= y <= 2100:
        y = None
    return m, d, y


def next_on(month: int, day: int, today: date) -> date:
    """The next time (today included) this month and day comes; 29 Feb → 28 Feb in other years."""
    for year in (today.year, today.year + 1):
        d = day
        if month == 2 and day == 29 and not calendar.isleap(year):
            d = 28
        when = date(year, month, d)
        if when >= today:
            return when
    raise AssertionError("unreachable")  # pragma: no cover


def _row(y: YearlyDate, name: str, today: date) -> dict[str, Any]:
    nxt = next_on(y.month, y.day, today)
    return {
        "id": str(y.id),
        "entity_id": str(y.entity_id),
        "name": name,
        "kind": y.kind,
        "label": y.label,
        "month": y.month,
        "day": y.day,
        "year": y.year,
        "next": nxt.isoformat(),
        "in_days": (nxt - today).days,
        "turns": (nxt.year - y.year) if y.year else None,
        "set_via": y.set_via,
        "memory_id": str(y.memory_id) if y.memory_id else None,
    }


def describe(row: dict[str, Any]) -> str:
    """ "wife's birthday (turns 32)", "wedding anniversary (10 years)", or the label."""
    name = row["name"]
    if row["kind"] == "birthday":
        who = "Your" if name.lower() in {"raja", "you"} else f"{name}'s"
        turns = f" (turns {row['turns']})" if row.get("turns") else ""
        return f"{who} birthday{turns}"
    if row["kind"] == "anniversary":
        years = f" ({row['turns']} years)" if row.get("turns") else ""
        return f"{row.get('label') or 'Anniversary'} — {name}{years}"
    return f"{row.get('label') or 'Yearly day'} — {name}"


async def all_dates(session: AsyncSession, tenant_id: str, today: date) -> list[dict[str, Any]]:
    """Every yearly date, soonest first, with its person or thing's name."""
    rows = (
        await session.execute(
            select(YearlyDate, Entity.name)
            .join(Entity, Entity.id == YearlyDate.entity_id)
            .where(YearlyDate.tenant_id == tenant_id)
        )
    ).all()
    out = [_row(y, name, today) for y, name in rows]
    return sorted(out, key=lambda r: (r["in_days"], r["name"]))


async def upcoming(
    session: AsyncSession, tenant_id: str, today: date, days: int = AHEAD_DAYS
) -> list[dict[str, Any]]:
    """Yearly dates from today to *days* ahead."""
    return [r for r in await all_dates(session, tenant_id, today) if r["in_days"] <= days]


async def read_memories(session: AsyncSession, tenant_id: str, lm: Any, *, batch: int = 20) -> int:
    """Yearly dates from memories not read yet (local model). Returns dates added."""
    mems = list(
        await session.scalars(
            select(Memory)
            .where(
                Memory.tenant_id == tenant_id,
                Memory.status == "active",
                ~Memory.properties.has_key(READ_MARK),
            )
            .order_by(Memory.created_at.desc())
            .limit(batch * 5)
        )
    )
    added = asked = 0
    for mem in mems:
        if not _HINT.search(mem.content or ""):
            mem.properties = {**(mem.properties or {}), READ_MARK: _now().date().isoformat()}
            continue
        if asked >= batch:
            break
        asked += 1
        names = {
            name: eid
            for eid, name in (
                await session.execute(
                    select(Entity.id, Entity.name)
                    .join(MemoryEntity, MemoryEntity.entity_id == Entity.id)
                    .where(MemoryEntity.memory_id == mem.id)
                )
            ).all()
        }
        if names:
            reply = await lm.chat_local_only(
                messages=[
                    {"role": "system", "content": _PROMPT},
                    {
                        "role": "user",
                        "content": f"Memory: {mem.content[:1500]}\nNames: {json.dumps(list(names))}",
                    },
                ],
                max_tokens=300,
            )
            if not reply:  # model away: try next hour
                continue
            added += await _store(session, tenant_id, mem, names, reply)
        mem.properties = {**(mem.properties or {}), READ_MARK: _now().date().isoformat()}
    return added


async def _store(
    session: AsyncSession,
    tenant_id: str,
    mem: Memory,
    names: dict[str, uuid.UUID],
    reply: str,
) -> int:
    found = re.search(r"\{.*\}", reply, re.S)
    try:
        got = json.loads(found.group(0)) if found else {}
    except ValueError:
        return 0
    items = got.get("dates") if isinstance(got, dict) else None
    added = 0
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict) or item.get("name") not in names:
            continue
        kind = item.get("kind") if item.get("kind") in KINDS else None
        ok = valid(item.get("month"), item.get("day"), item.get("year"))
        if not kind or not ok:
            continue
        eid = names[item["name"]]
        existing = list(
            await session.scalars(
                select(YearlyDate).where(
                    YearlyDate.tenant_id == tenant_id,
                    YearlyDate.entity_id == eid,
                    YearlyDate.kind == kind,
                )
            )
        )
        if any(e.set_via == "owner" for e in existing):
            continue  # the owner's date stands
        label = (str(item.get("label") or "").strip()[:80] or None) if kind != "birthday" else None
        same = next((e for e in existing if kind != "other" or e.label == label), None)
        m, d, y = ok
        if same:
            same.month, same.day, same.year = m, d, y or same.year
            same.memory_id, same.updated_at = mem.id, _now()
        else:
            session.add(
                YearlyDate(
                    tenant_id=tenant_id,
                    entity_id=eid,
                    kind=kind,
                    label=label,
                    month=m,
                    day=d,
                    year=y,
                    memory_id=mem.id,
                    set_via="model",
                )
            )
            added += 1
    return added


async def set_by_owner(
    session: AsyncSession,
    tenant_id: str,
    entity_id: uuid.UUID,
    kind: str,
    month: int,
    day: int,
    year: int | None = None,
    label: str | None = None,
) -> YearlyDate:
    """The owner sets (or corrects) a yearly date for one thing; one per kind (and label)."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    ok = valid(month, day, year)
    if not ok:
        raise ValueError("not a real date")
    ent = await session.scalar(
        select(Entity).where(Entity.tenant_id == tenant_id, Entity.id == entity_id)
    )
    if ent is None:
        raise LookupError("no such thing")
    label = (label or "").strip()[:80] or None
    existing = list(
        await session.scalars(
            select(YearlyDate).where(
                YearlyDate.tenant_id == tenant_id,
                YearlyDate.entity_id == entity_id,
                YearlyDate.kind == kind,
            )
        )
    )
    row = next((e for e in existing if kind != "other" or e.label == label), None)
    m, d, y = ok
    if row is None:
        row = YearlyDate(tenant_id=tenant_id, entity_id=entity_id, kind=kind, label=label)
        session.add(row)
    row.month, row.day, row.year, row.label = m, d, y, label
    row.set_via, row.updated_at = "owner", _now()
    return row


async def remove(session: AsyncSession, tenant_id: str, date_id: uuid.UUID) -> bool:
    """Delete one yearly date (the owner said it is wrong). False when not found."""
    row = await session.scalar(
        select(YearlyDate).where(YearlyDate.tenant_id == tenant_id, YearlyDate.id == date_id)
    )
    if row is None:
        return False
    await session.delete(row)
    return True
