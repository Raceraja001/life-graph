"""The Memory map: who and what the owner's memories mention, by life area, and how they link.

docs/specs/memory-map.md. The page (life-graph-ui ``/memories/map``) reads
:func:`load`; the owner moves a thing to another area (:func:`set_area`) or says
two names are one thing (:func:`merge`). :func:`enrich` runs hourly in the
worker: the local model gives new things an area and reads named links out of
new memories. Everything stays on this machine (``chat_local_only``).
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select

from life_graph.connectors import store as connector_store
from life_graph.connectors.bills import bills_due
from life_graph.models.assistant import Entity, EntityRelation, MemoryEntity
from life_graph.models.db import Intention, InterviewQuestion, Memory
from life_graph.services import about_you, still_true, yearly_dates

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

#: Life areas first, then hobby and the factory ones; "hidden" keeps a thing off the map.
AREAS = (
    "about_you",
    "family",
    "health",
    "money",
    "places",
    "work",
    "hobby",
    "projects",
    "tools",
    "hidden",
)
#: The name the owner's own entity has; on the map it is "You".
OWNER_NAMES = frozenset({"raja"})
#: Memories read for links get this property, so each is read once.
READ_MARK = "map_links_read"
#: When a memory's fact happened, started or ended, read by the local model for the timeline
#: ({"from": "YYYY-MM-DD"|None, "until": ...}). Kept apart from valid_from/valid_until, which
#: recall uses: a wrong guess here only moves a tick on the map.
WHEN_KEY = "map_when"
WHEN_MARK = "map_when_read"


def _now() -> datetime:
    return datetime.now(UTC)


async def load(session: AsyncSession, tenant_id: str) -> dict[str, Any]:
    """The whole map for one tenant: active memories, things with their area, named links.

    Mentions go to the canonical entity (merged names count as one); hidden things
    are left out; links whose memory is not active are left out.
    """
    # Active memories, and replaced ones: the timeline shows what was true before.
    mems = (
        await session.execute(
            select(
                Memory.id,
                Memory.content,
                Memory.created_at,
                Memory.tags,
                Memory.status,
                Memory.valid_from,
                Memory.valid_until,
                Memory.superseded_by,
                Memory.properties,
            ).where(Memory.tenant_id == tenant_id, Memory.status.in_(["active", "superseded"]))
        )
    ).all()
    active = {m.id for m in mems}
    saved_at = {m.id: m.created_at for m in mems}
    ents = {
        e.id: e
        for e in (await session.scalars(select(Entity).where(Entity.tenant_id == tenant_id)))
    }

    def root(e: Entity) -> Entity:
        seen = set()
        while e.canonical_id and e.canonical_id in ents and e.id not in seen:
            seen.add(e.id)
            e = ents[e.canonical_id]
        return e

    out: dict[uuid.UUID, dict[str, Any]] = {}
    links = (
        await session.execute(
            select(MemoryEntity.memory_id, MemoryEntity.entity_id).where(
                MemoryEntity.tenant_id == tenant_id
            )
        )
    ).all()
    for mid, eid in links:
        if mid not in active or eid not in ents:
            continue
        e = root(ents[eid])
        if e.area == "hidden":
            continue
        row = out.setdefault(
            e.id,
            {
                "id": str(e.id),
                "name": e.name,
                "area": e.area,
                "area_via": e.area_via,
                # When the area was last set (the "What's new" view shows recent moves).
                "area_at": _day(e.updated_at) if e.area_via else None,
                "owner": e.key in OWNER_NAMES or e.role == "owner",
                "mems": [],
            },
        )
        if str(mid) not in row["mems"]:
            row["mems"].append(str(mid))

    rels = []
    seen_rel = set()
    for r in await session.scalars(
        select(EntityRelation).where(EntityRelation.tenant_id == tenant_id)
    ):
        if r.memory_id not in active or r.subject_id not in ents or r.object_id not in ents:
            continue
        s, o = root(ents[r.subject_id]).id, root(ents[r.object_id]).id
        if s not in out or o not in out or s == o:
            continue
        key = (s, r.relation, o)
        if key in seen_rel:
            continue
        seen_rel.add(key)
        rels.append(
            {
                "s": str(s),
                "rel": r.relation,
                "o": str(o),
                "mem": str(r.memory_id),
                "at": _day(r.created_at),
            }
        )

    # Birthdays and anniversaries, on the canonical thing (AC-11).
    today = _now().date()
    yearly = []
    for row in await yearly_dates.all_dates(session, tenant_id, today):
        eid = uuid.UUID(row["entity_id"])
        if eid in ents:
            row["entity_id"] = str(root(ents[eid]).id)
        yearly.append(row)
    coming = await _coming_up(session, tenant_id, list(out.values()))
    coming += [
        {
            "kind": "date",
            "text": yearly_dates.describe(r),
            "when": r["next"],
            "area": None,
            "things": [r["entity_id"]],
        }
        for r in yearly
        if r["in_days"] <= yearly_dates.AHEAD_DAYS
    ]
    events = await _events(session, tenant_id, list(out.values()))
    coming += [
        {k: e[k] for k in ("kind", "text", "when", "area", "things")}
        for e in events
        if e["when"]
        and e["when"][:10] >= today.isoformat()
        and e["when"][:10] <= (today + timedelta(days=EVENTS_AHEAD)).isoformat()
    ]
    return {
        "questions": await _questions(session, tenant_id),
        "coming_up": coming,
        "events": events,
        "yearly": yearly,
        "memories": [_memory_row(m, saved_at) for m in mems],
        "entities": list(out.values()),
        "relations": rels,
        "areas": list(AREAS),
    }


def _day(value: Any) -> str | None:
    """'2027-05', '2027' or a datetime → 'YYYY-MM-DD'; anything else → None."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    text = str(value).strip()
    m = re.fullmatch(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", text)
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2) or 1), int(m.group(3) or 1)
    if not (1900 <= y <= 2100 and 1 <= mo <= 12 and 1 <= d <= 31):
        return None
    return f"{y:04d}-{mo:02d}-{d:02d}"


def _memory_row(m: Any, saved_at: dict[uuid.UUID, datetime]) -> dict[str, Any]:
    """One memory for the map: its words, when it was saved, and when its fact was true.

    ``from``/``until``: the model's reading (properties.map_when) first, else the memory's
    own valid_from (when it differs from the save day) and valid_until; a replaced memory
    ends when the one that replaced it was saved.
    """
    when = (m.properties or {}).get(WHEN_KEY) or {}
    saved = m.created_at
    start = _day(when.get("from"))
    if start is None and m.valid_from and saved and abs((m.valid_from - saved).days) >= 1:
        start = _day(m.valid_from)
    props = m.properties or {}
    end = _day(props.get(still_true.OWNER_UNTIL_KEY)) or _day(when.get("until"))
    end = end or _day(m.valid_until)
    if end is None and m.status == "superseded":
        end = _day(saved_at.get(m.superseded_by)) or _day(saved)
    return {
        "id": str(m.id),
        "text": m.content,
        "date": saved.date().isoformat() if saved else "",
        "from": start,
        "until": end,
        "status": m.status,
        "tags": list(m.tags or []),
        "checked": props.get(still_true.CHECKED_KEY),
    }


async def _questions(session: AsyncSession, tenant_id: str) -> list[dict[str, Any]]:
    """Open about-you questions with their life area, then the open "still true?" checks."""
    rows = await session.scalars(
        select(InterviewQuestion)
        .where(
            InterviewQuestion.tenant_id == tenant_id,
            InterviewQuestion.origin == about_you.ORIGIN,
            InterviewQuestion.status.in_(["pending", "asked"]),
        )
        .order_by(InterviewQuestion.priority.desc())
    )
    out = [
        {"id": str(q.id), "question": q.question, "area": (q.origin_ref or {}).get("area")}
        for q in rows
    ]
    # "Still true?" checks: the page puts each by its memory's things.
    for q in await session.scalars(
        select(InterviewQuestion)
        .where(
            InterviewQuestion.tenant_id == tenant_id,
            InterviewQuestion.origin == still_true.ORIGIN,
            InterviewQuestion.status.in_(["pending", "asked"]),
        )
        .order_by(InterviewQuestion.created_at)
    ):
        out.append(
            {
                "id": str(q.id),
                "question": q.question,
                "area": None,
                "kind": "still_true",
                "memory_id": (q.origin_ref or {}).get("memory_id"),
            }
        )
    return out


#: Calendar events on the map (AC-12): "coming up" 30 days ahead; the timeline from 180 days back.
EVENTS_AHEAD = 30
EVENTS_BACK = 180


async def _events(
    session: AsyncSession, tenant_id: str, things: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Calendar events (connectors), each tied to the things its title, place or people name.

    The map is the owner's own page on this machine, so titles are shown in full. Events are
    never turned into memories here; the page's "Remember this" captures one on request.
    """
    now = _now()
    try:
        rows = await connector_store.events_between(
            session,
            tenant_id,
            now - timedelta(days=EVENTS_BACK),
            now + timedelta(days=EVENTS_AHEAD),
            limit=300,
        )
    except Exception:  # calendar not connected or unreadable: the map still loads
        logger.warning("memory map: calendar not read", exc_info=True)
        return []
    out = []
    for e in rows:
        title = e.get("title") or "(no title)"
        people = " ".join(
            str(a.get("name") or "") for a in e.get("attendees") or [] if isinstance(a, dict)
        )
        out.append(
            {
                "id": e["id"],
                "kind": "event",
                "text": title + (f" · {e['location']}" if e.get("location") else ""),
                "when": e["starts_at"].isoformat() if e.get("starts_at") else None,
                "area": None,
                "things": _mentions(f"{title} {e.get('location') or ''} {people}", things),
            }
        )
    return out


def _mentions(text: str, things: list[dict[str, Any]]) -> list[str]:
    """Ids of things whose name appears in *text* as a word ("HDFC", "mother")."""
    low = (text or "").lower()
    return [
        t["id"]
        for t in things
        if len(t["name"]) > 2 and re.search(rf"\b{re.escape(t['name'].lower())}\b", low)
    ]


async def _coming_up(
    session: AsyncSession, tenant_id: str, things: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Bills from mail (money) and pending reminders, each tied to the things it names."""
    out: list[dict[str, Any]] = []
    try:
        for row in await bills_due(session, tenant_id, _now().date()):
            bill = row["bill"]
            amount = (
                f" · {bill['amount']:g} {bill.get('currency') or ''}".rstrip()
                if bill.get("amount")
                else ""
            )
            out.append(
                {
                    "kind": "bill",
                    "text": f"{bill['payee']}{amount}",
                    "when": bill["due"],
                    "area": "money",
                    "things": _mentions(bill["payee"], things),
                }
            )
    except Exception:  # mail not connected or unreadable: the map still loads
        logger.warning("memory map: bills not read", exc_info=True)
    rows = await session.scalars(
        select(Intention)
        .where(
            Intention.tenant_id == tenant_id,
            Intention.status == "pending",
            Intention.trigger_type == "time",
        )
        .order_by(Intention.trigger_time)
        .limit(50)
    )
    for i in rows:
        ids = _mentions(i.content, things)
        if i.source_memory:
            ids += [
                t["id"] for t in things if str(i.source_memory) in t["mems"] and t["id"] not in ids
            ]
        out.append(
            {
                "kind": "reminder",
                "text": i.content,
                "when": i.trigger_time.isoformat() if i.trigger_time else None,
                "area": None,
                "things": ids,
            }
        )
    return out


async def _entity(session: AsyncSession, tenant_id: str, entity_id: uuid.UUID) -> Entity:
    e = await session.scalar(
        select(Entity).where(Entity.tenant_id == tenant_id, Entity.id == entity_id)
    )
    if e is None:
        raise LookupError("no such thing")
    return e


async def set_area(
    session: AsyncSession, tenant_id: str, entity_id: uuid.UUID, area: str
) -> Entity:
    """The owner puts a thing in an area ("hidden" takes it off the map). The model never changes it again."""
    if area not in AREAS:
        raise ValueError(f"area must be one of {', '.join(AREAS)}")
    e = await _entity(session, tenant_id, entity_id)
    e.area, e.area_via, e.updated_at = area, "owner", _now()
    return e


async def merge(
    session: AsyncSession, tenant_id: str, entity_id: uuid.UUID, into_id: uuid.UUID
) -> Entity:
    """The owner says *entity_id* is another name for *into_id* (entities.canonical_id)."""
    e = await _entity(session, tenant_id, entity_id)
    target = await _entity(session, tenant_id, into_id)
    seen = {e.id}
    while target.canonical_id:  # merge into the end of the chain, never into a loop
        if target.canonical_id in seen:
            raise ValueError("that would make a loop")
        seen.add(target.id)
        target = await _entity(session, tenant_id, target.canonical_id)
    if target.id == e.id:
        raise ValueError("cannot merge a thing into itself")
    e.canonical_id, e.alias_via = target.id, "approved"
    e.alias_evidence, e.updated_at = "owner, on the Memory map", _now()
    return e


async def edit_memory(
    session: AsyncSession, tenant_id: str, memory_id: uuid.UUID, content: str, embedder: Any
) -> Memory:
    """The owner corrects a memory's words on the map.

    Unlike a plain ``PATCH /memories/{id}``, the search vector is made again from the
    new words (or cleared for the re-embed job when the embedder is away), and the
    memory's named links are dropped and its read mark removed, so the hourly job
    reads the corrected words again.
    """
    text = (content or "").strip()
    if not text:
        raise ValueError("the memory needs some words")
    mem = await session.scalar(
        select(Memory).where(Memory.tenant_id == tenant_id, Memory.id == memory_id)
    )
    if mem is None:
        raise LookupError("no such memory")
    mem.content = text
    mem.content_hash = hashlib.sha256(text.lower().encode()).hexdigest()
    vectors: list[Any] = []
    try:
        vectors = await embedder.embed_batch_async([text])
    except Exception:
        logger.warning(
            "memory map: embedder away; re-embed job will catch %s", memory_id, exc_info=True
        )
    # No vector: left empty for the re-embed job (workers/reembed.py).
    mem.embedding = vectors[0] if vectors and vectors[0] else None
    mem.properties = {
        k: v for k, v in (mem.properties or {}).items() if k not in (READ_MARK, WHEN_KEY, WHEN_MARK)
    }
    mem.updated_at = _now()
    for rel in await session.scalars(
        select(EntityRelation).where(
            EntityRelation.tenant_id == tenant_id, EntityRelation.memory_id == memory_id
        )
    ):
        await session.delete(rel)
    return mem


# ── Hourly enrichment (local model) ──────────────────────────────

_AREA_PROMPT = (
    "Put each name from the owner's personal memory graph into one life area: "
    "about_you (the owner's own traits, languages, habits), family (people in the family and "
    "their things), health, money (banks, loans, bills, vehicles, insurance), places, work "
    "(employer, job, colleagues, work projects), hobby (stories, history, lore, games), "
    "projects (the owner's own apps and repos), tools (software, AI models, devices). "
    'Reply ONLY JSON: {"areas": {"<name>": "<area>"}}.'
)
_LINK_PROMPT = (
    "You read one memory about the owner and the names linked to it. List the direct "
    "relationships between those names that the memory states. Use ONLY names from the list, "
    "exactly as written. relation = 1-4 lowercase words, a verb phrase read as 'subject relation "
    "object' (e.g. 'takes', 'works at', 'is from', 'uses', 'part of'). Skip vague or guessed "
    'links. Reply ONLY JSON: {"links": [["subject", "relation", "object"]]} (max 6, may be empty).'
)


_WHEN_PROMPT = (
    "Read one memory about the owner and give the dates of what it describes, only when the "
    "memory says or clearly implies them; never guess. from = when it happened, began or will "
    'happen (a plan: "will join LKG in May 2027" -> 2027-05; "since 2019" -> 2019; "yesterday" '
    "counts from the saved day). until = only when the memory says it ended or will end; anything "
    "still true or ongoing (skills, years of experience, relations, ages) has until null. A plain "
    "fact with no time in it: both null. Use YYYY-MM-DD, YYYY-MM or YYYY. "
    'Reply ONLY JSON: {"from": "...or null", "until": "...or null"}.'
)


def _json(text: str) -> dict[str, Any]:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        data = json.loads(m.group(0))
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


async def enrich(session: AsyncSession, tenant_id: str, lm: Any, *, batch: int = 20) -> dict:
    """Areas for things that have none, named links for memories not read yet.

    *lm* has ``chat_local_only(messages=..., ...)`` (services/llm/client.py). An area
    the owner chose is never touched. Returns counts.
    """
    areas_set = links_added = read = 0
    # 1. Things with no area that an active memory mentions.
    todo = list(
        await session.scalars(
            select(Entity)
            .join(MemoryEntity, MemoryEntity.entity_id == Entity.id)
            .join(Memory, Memory.id == MemoryEntity.memory_id)
            .where(
                Entity.tenant_id == tenant_id,
                Entity.area.is_(None),
                Entity.canonical_id.is_(None),
                Memory.status == "active",
            )
            .distinct()
            .limit(40)
        )
    )
    todo = [e for e in todo if e.key not in OWNER_NAMES and e.role != "owner"]
    if todo:
        reply = await lm.chat_local_only(
            messages=[
                {"role": "system", "content": _AREA_PROMPT},
                {"role": "user", "content": json.dumps([e.name for e in todo])},
            ],
            max_tokens=1500,
        )
        got = _json(reply).get("areas") or {}
        for e in todo:
            area = got.get(e.name)
            if area in AREAS and area != "hidden":
                e.area, e.area_via, e.updated_at = area, "model", _now()
                areas_set += 1

    # 2. Named links: active memories mentioning 2+ things, not read before.
    mems = list(
        await session.scalars(
            select(Memory)
            .where(
                Memory.tenant_id == tenant_id,
                Memory.status == "active",
                ~Memory.properties.has_key(READ_MARK),
            )
            .order_by(Memory.created_at.desc())
            .limit(batch)
        )
    )
    for mem in mems:
        rows = (
            await session.execute(
                select(Entity.id, Entity.name)
                .join(MemoryEntity, MemoryEntity.entity_id == Entity.id)
                .where(MemoryEntity.memory_id == mem.id)
            )
        ).all()
        names = {name: eid for eid, name in rows}
        if len(names) >= 2:
            reply = await lm.chat_local_only(
                messages=[
                    {"role": "system", "content": _LINK_PROMPT},
                    {
                        "role": "user",
                        "content": f"Memory: {mem.content[:1500]}\nNames: {json.dumps(list(names))}",
                    },
                ],
                max_tokens=400,
            )
            if not reply:  # model away: leave it unread, try next hour
                continue
            for item in _json(reply).get("links") or []:
                if not (isinstance(item, list) and len(item) == 3):
                    continue
                s, rel, o = item
                rel = re.sub(r"\s+", " ", str(rel).strip().lower())[:60]
                if s in names and o in names and s != o and rel:
                    exists = await session.scalar(
                        select(EntityRelation.id).where(
                            EntityRelation.subject_id == names[s],
                            EntityRelation.relation == rel,
                            EntityRelation.object_id == names[o],
                            EntityRelation.memory_id == mem.id,
                        )
                    )
                    if not exists:
                        session.add(
                            EntityRelation(
                                tenant_id=tenant_id,
                                subject_id=names[s],
                                relation=rel,
                                object_id=names[o],
                                memory_id=mem.id,
                            )
                        )
                        links_added += 1
        mem.properties = {**(mem.properties or {}), READ_MARK: _now().date().isoformat()}
        read += 1

    # 3. Dates for the timeline: when each memory's fact happened, started or ended.
    dated = 0
    for mem in await session.scalars(
        select(Memory)
        .where(
            Memory.tenant_id == tenant_id,
            Memory.status == "active",
            ~Memory.properties.has_key(WHEN_MARK),
        )
        .order_by(Memory.created_at.desc())
        .limit(batch)
    ):
        saved = mem.created_at.date().isoformat() if mem.created_at else _now().date().isoformat()
        reply = await lm.chat_local_only(
            messages=[
                {"role": "system", "content": _WHEN_PROMPT},
                {"role": "user", "content": f"Saved on: {saved}\nMemory: {mem.content[:1500]}"},
            ],
            max_tokens=120,
        )
        if not reply:  # model away: try next hour
            continue
        got = _json(reply)
        when = {"from": _day(got.get("from")), "until": _day(got.get("until"))}
        props = {**(mem.properties or {}), WHEN_MARK: _now().date().isoformat()}
        if when["from"] or when["until"]:
            props[WHEN_KEY] = when
            dated += 1
        mem.properties = props
    return {
        "areas_set": areas_set,
        "links_added": links_added,
        "memories_read": read,
        "dates_found": dated,
    }


async def week_counts(session: AsyncSession, tenant_id: str, since: datetime) -> dict[str, int]:
    """What the map learned since *since*: new active memories, named links, areas set."""
    mems = await session.scalar(
        select(func.count()).where(
            Memory.tenant_id == tenant_id,
            Memory.status == "active",
            Memory.created_at >= since,
        )
    )
    links = await session.scalar(
        select(func.count()).where(
            EntityRelation.tenant_id == tenant_id, EntityRelation.created_at >= since
        )
    )
    areas = await session.scalar(
        select(func.count()).where(
            Entity.tenant_id == tenant_id,
            Entity.area_via == "model",
            Entity.updated_at >= since,
        )
    )
    return {"memories": mems or 0, "links": links or 0, "areas": areas or 0}


def week_line(counts: dict[str, int]) -> str | None:
    """The Sunday brief line (counts only: the brief leaves the machine)."""
    if not any(counts.values()):
        return None
    parts = [
        f"{counts['memories']} new memories",
        f"{counts['links']} new links",
        f"{counts['areas']} things given an area",
    ]
    return (
        f"This week the map learned: {', '.join(parts)}. Check them in Life → Memories → Map → New."
    )
