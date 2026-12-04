"""Write guard for automated memory writers: a per-source cap, and fold-on-write.

On 2026-11-21 one automated writer (the desktop co-pilot, ``source_type``
"developer_assistance") stored ~200 near-identical notes in two hours, and the
nightly merge-suggestion job then queued 290 merge approvals for them. Nothing
between ``POST /memories`` and the table asked "is this source flooding?".

For every write the owner did not author directly (trust tier other than
``self``), ``screen`` decides one of:

* **fold** — the new text is at least ``write_fold_threshold`` (default
  ``dedup_threshold``) similar to a memory the *same source* wrote in the last
  ``write_fold_window_hours``: that memory is reinforced and a reference to the
  new write is appended to its ``properties.folded``. No new row, so no merge
  suggestion later.
* **hold** — the source is over its cap (``write_cap_per_hour`` /
  ``write_cap_per_day``, per-source ``write_cap_overrides``). The write is
  stored *archived* with ``properties.held`` — kept, out of recall and out of
  the merge scan, and ``POST /memories/{id}/restore`` brings it back. The first
  held write of a source in a day sends one notice; the morning report names
  the source (``held_facts``).
* **allow** — everything else, and anything the guard could not check (it
  fails open: a guard error never loses a write).

Owner-authored writes (tier ``self``) are never screened.
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import text

from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.core.trust import TrustTier
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from sqlalchemy.ext.asyncio import AsyncSession

    from life_graph.models.db import Memory
    from life_graph.models.schemas import MemoryCreate
    from life_graph.storage.postgres import PostgresMemoryStore

logger = logging.getLogger(__name__)

#: References kept in ``properties.folded`` (the count keeps going).
FOLDED_KEEP = 20
NOTICE_KIND = "memory_write_cap"


@dataclass(frozen=True)
class Screen:
    """What to do with one write: ``allow``, ``fold`` (into ``target``) or ``hold``."""

    action: str
    source: str
    tenant_id: str = ""
    reason: str = ""
    target: str | None = None
    similarity: float | None = None
    embedding: list[float] | None = None


def source_key(source_type: str | None) -> str:
    """The cap/fold key for a write: its declared source, normalised."""
    return (source_type or "unknown").strip().lower()[:64] or "unknown"


def is_owner_write(tier: str) -> bool:
    """Owner-authored = the server gave it the ``self`` tier (owner ingress + owner surface)."""
    return tier == TrustTier.SELF.value


def limits_for(source: str) -> tuple[int, int]:
    """``(per_hour, per_day)`` for *source*; 0 means no cap on that window."""
    hour = int(settings.write_cap_per_hour)
    day = int(settings.write_cap_per_day)
    override = settings.write_cap_overrides_map.get(source) or {}
    return int(override.get("hour", hour)), int(override.get("day", day))


def over_cap(in_hour: int, in_day: int, limits: tuple[int, int]) -> str | None:
    """Why one more write would be over the cap, or None."""
    hour, day = limits
    if hour > 0 and in_hour >= hour:
        return f"over {hour}/hour"
    if day > 0 and in_day >= day:
        return f"over {day}/day"
    return None


def fold_threshold() -> float:
    value = settings.write_fold_threshold
    return float(settings.dedup_threshold if value is None else value)


def folded_properties(
    props: dict[str, Any] | None, ref: dict[str, Any], keep: int = FOLDED_KEEP
) -> dict[str, Any]:
    """*props* with *ref* appended to ``folded`` (last *keep*) and ``folded_count`` + 1."""
    out = dict(props or {})
    refs = [*list(out.get("folded") or []), ref][-keep:]
    out["folded"] = refs
    out["folded_count"] = int(out.get("folded_count") or 0) + 1
    return out


def held_properties(
    props: dict[str, Any] | None, source: str, reason: str, now: datetime
) -> dict[str, Any]:
    return {**(props or {}), "held": {"source": source, "reason": reason, "at": now.isoformat()}}


# ── Database reads/writes ─────────────────────────────────────────────────


async def recent_counts(
    session: AsyncSession, tenant_id: str, source: str, now: datetime
) -> tuple[int, int]:
    """Rows *source* stored in the last hour and day (held and owner rows not counted)."""
    row = (
        await session.execute(
            text(
                "SELECT COUNT(*) FILTER (WHERE created_at > :hour_ago), COUNT(*)"
                " FROM memories WHERE tenant_id = :t AND source_type = :s"
                " AND created_at > :day_ago AND trust_tier <> 'self'"
                " AND NOT (COALESCE(properties, '{}'::jsonb) ? 'held')"
            ),
            {
                "t": tenant_id,
                "s": source,
                "hour_ago": now - timedelta(hours=1),
                "day_ago": now - timedelta(days=1),
            },
        )
    ).one()
    return int(row[0] or 0), int(row[1] or 0)


async def nearest_same_source(
    session: AsyncSession,
    tenant_id: str,
    source: str,
    embedding: list[float],
    since: datetime,
) -> tuple[str, float] | None:
    """The closest active/pending memory *source* wrote since *since*, with its similarity."""
    from sqlalchemy import select

    from life_graph.models.db import Memory

    distance = Memory.embedding.cosine_distance(embedding)
    row = (
        await session.execute(
            select(Memory.id, (1 - distance).label("similarity"))
            .where(
                Memory.tenant_id == tenant_id,
                Memory.source_type == source,
                Memory.created_at > since,
                Memory.status.in_(("active", "pending")),
                Memory.embedding.isnot(None),
            )
            .order_by(distance)
            .limit(1)
        )
    ).first()
    return (str(row[0]), float(row[1])) if row else None


async def held_today(session: AsyncSession, tenant_id: str, source: str, now: datetime) -> int:
    row = (
        await session.execute(
            text(
                "SELECT COUNT(*) FROM memories WHERE tenant_id = :t AND created_at > :since"
                " AND properties -> 'held' ->> 'source' = :s"
            ),
            {"t": tenant_id, "s": source, "since": now - timedelta(days=1)},
        )
    ).one()
    return int(row[0] or 0)


async def screen(
    body: MemoryCreate,
    tier: str,
    embed: Callable[[str], Awaitable[list[float] | None]],
    *,
    now: datetime | None = None,
) -> Screen:
    """Decide allow / fold / hold for one ``POST /memories`` write. Fails open."""
    source = source_key(body.source_type)
    if is_owner_write(tier) or not settings.write_guard_enabled:
        return Screen("allow", source)
    now = now or datetime.now(UTC)
    try:
        tenant_id = get_current_tenant_id()
        embedding = await embed(body.content)
        async with async_session() as session:
            if embedding and settings.write_fold_enabled and not body.skip_dedup:
                since = now - timedelta(hours=int(settings.write_fold_window_hours))
                near = await nearest_same_source(session, tenant_id, source, embedding, since)
                if near is not None and near[1] >= fold_threshold():
                    return Screen(
                        "fold",
                        source,
                        tenant_id,
                        target=near[0],
                        similarity=near[1],
                        embedding=embedding,
                    )
            in_hour, in_day = await recent_counts(session, tenant_id, source, now)
        reason = over_cap(in_hour, in_day, limits_for(source))
        if reason:
            return Screen("hold", source, tenant_id, reason=reason, embedding=embedding)
        return Screen("allow", source, tenant_id, embedding=embedding)
    except Exception:  # noqa: BLE001 — a guard failure never loses a write
        logger.warning("write guard: could not screen a %s write", source, exc_info=True)
        return Screen("allow", source)


async def fold(decision: Screen, body: MemoryCreate, store: PostgresMemoryStore) -> Memory | None:
    """Reinforce the target and append a reference to this write; returns the target row."""
    import uuid

    tenant_id = decision.tenant_id
    now = datetime.now(UTC)
    ref = {
        "at": now.isoformat(),
        "content_hash": hashlib.sha256(body.content.strip().lower().encode()).hexdigest(),
        "similarity": round(float(decision.similarity or 0.0), 4),
    }
    async with async_session() as session:
        current = (
            await session.execute(
                text(
                    "SELECT properties FROM memories WHERE id = :id AND tenant_id = :t FOR UPDATE"
                ),
                {"id": decision.target, "t": tenant_id},
            )
        ).first()
        props = folded_properties(current[0] if current else None, ref)
        await session.execute(
            text(
                "UPDATE memories SET properties = CAST(:p AS jsonb),"
                " reinforced_count = reinforced_count + 1, last_reinforced = :now,"
                " last_accessed = :now WHERE id = :id AND tenant_id = :t"
            ),
            {"p": json.dumps(props), "now": now, "id": decision.target, "t": tenant_id},
        )
        await session.commit()
    logger.info(
        "write guard: folded a %s write into %s (%.3f)",
        decision.source,
        decision.target,
        decision.similarity or 0.0,
    )
    return await store.retrieve(uuid.UUID(str(decision.target)))


async def hold(
    decision: Screen,
    body: MemoryCreate,
    store: PostgresMemoryStore,
    tier: str,
) -> Memory:
    """Store the write archived + ``properties.held``; one notice per source per day."""
    tenant_id = decision.tenant_id
    now = datetime.now(UTC)
    first = True
    try:
        async with async_session() as session:
            first = await held_today(session, tenant_id, decision.source, now) == 0
    except Exception:  # noqa: BLE001 — the notice is best-effort
        logger.warning("write guard: could not count held writes", exc_info=True)
    held = body.model_copy(
        update={
            "properties": held_properties(body.properties, decision.source, decision.reason, now)
        }
    )
    row = await store.store(
        held,
        embedding=decision.embedding,
        trust_tier=tier,
        status="archived",
        extraction_tier="manual",
    )
    logger.warning("write guard: held a %s write (%s)", decision.source, decision.reason)
    if first:
        await _notify(tenant_id, decision)
    return row


async def _notify(tenant_id: str, decision: Screen) -> None:
    from life_graph.services.dev.automation.wiring import EventNotifier

    hour, day = limits_for(decision.source)
    await EventNotifier().publish(
        tenant_id,
        kind=NOTICE_KIND,
        title=f"Memory writes from {decision.source} are being held"[:500],
        body=(
            f"{decision.source} went {decision.reason} (cap {hour}/hour, {day}/day). "
            "Further writes are kept archived, not used; the morning report counts them. "
            "Restore any you want from older memories."
        ),
        data={"source": decision.source, "reason": decision.reason},
    )


# ── Morning report ───────────────────────────────────────────────────────


async def held_facts(session: AsyncSession, tenant_id: str, since: datetime) -> list[dict]:
    """``[{source, held, hour, day}]``: writes held by the cap since *since*, most first."""
    rows = (
        await session.execute(
            text(
                "SELECT properties -> 'held' ->> 'source' AS s, COUNT(*) FROM memories"
                " WHERE tenant_id = :t AND created_at >= :since AND properties ? 'held'"
                " GROUP BY 1 ORDER BY 2 DESC"
            ),
            {"t": tenant_id, "since": since},
        )
    ).all()
    out = []
    for source, held in rows:
        hour, day = limits_for(str(source))
        out.append({"source": str(source), "held": int(held), "hour": hour, "day": day})
    return out
