"""Learn only what is new: a report writer's fact that is already noted makes no new note.

An indexer that reports the same work every day has its facts reworded each time
("has a project called X with …"), so they score under ``dedup_threshold`` and
each became another memory waiting for the owner. On 2026-12-26, 128 of the 132
waiting memories were such facts, and one the owner dropped came back the next
day in other words, because dedup only looks at active and pending memories.

For the sources in ``novelty_sources``, a fact at least ``novelty_threshold``
similar to something already noted is not stored. It is compared with:

* every active memory, whoever wrote it;
* everything the same source wrote before, also when the owner rejected it or it
  was archived.

The earlier memory gets a reference in ``properties.folded`` (as the write guard
does), so what was left out can be traced. It is not reinforced: a report
repeating itself is no evidence, and must not lift a memory the owner rejected.

Never applied to the owner's own words (tier ``self``), nor when one text
negates the other. Fails open: when the check cannot run, the fact is stored.

The threshold is measured, not guessed: over the two weeks before 2026-12-26
every pair at 0.80 or more said the same thing; the first false pair ("a project
called race-app" / "… called apptx-v2") was at 0.787.
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime

from sqlalchemy import and_, or_, select, text

from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.db import Memory
from life_graph.services.contradiction import differs_by_negation
from life_graph.services.memory.write_source import folded_properties, is_owner_write, source_key
from life_graph.storage.database import async_session

logger = logging.getLogger(__name__)

#: How many of the closest memories are looked at (the closest may be a negation).
NEAREST = 5


def applies_to(source: str | None, trust_tier: str | None) -> bool:
    """Whether facts of *source* must be new to be stored."""
    listed = {s.strip().lower() for s in settings.novelty_sources.split(",") if s.strip()}
    return source_key(source) in listed and not is_owner_write(trust_tier or "")


async def already_noted(
    content: str, source: str | None, embedding: list[float]
) -> tuple[Memory, float] | None:
    """The memory that already says *content*, with its similarity, or None."""
    distance = Memory.embedding.cosine_distance(embedding)
    async with async_session() as session:
        rows = (
            await session.execute(
                select(Memory, (1 - distance).label("similarity"))
                .where(
                    Memory.tenant_id == get_current_tenant_id(),
                    Memory.embedding.isnot(None),
                    or_(
                        Memory.status == "active",
                        and_(
                            Memory.source_type == source,
                            Memory.status.in_(("pending", "rejected", "archived", "superseded")),
                        ),
                    ),
                )
                .order_by(distance)
                .limit(NEAREST)
            )
        ).all()
    for memory, similarity in rows:
        if float(similarity) < settings.novelty_threshold:
            return None
        if not differs_by_negation(content, memory.content):
            return memory, float(similarity)
    return None


async def _note_repeat(memory: Memory, content: str, similarity: float) -> None:
    """Leave a trace of the repeat on *memory*."""
    tenant_id = get_current_tenant_id()
    ref = {
        "at": datetime.now(UTC).isoformat(),
        "content": content,
        "similarity": round(similarity, 4),
    }
    async with async_session() as session:
        row = (
            await session.execute(
                text(
                    "SELECT properties FROM memories WHERE id = :id AND tenant_id = :t FOR UPDATE"
                ),
                {"id": memory.id, "t": tenant_id},
            )
        ).first()
        if row is None:
            return
        await session.execute(
            text(
                "UPDATE memories SET properties = CAST(:p AS jsonb)"
                " WHERE id = :id AND tenant_id = :t"
            ),
            {"p": json.dumps(folded_properties(row[0], ref)), "id": memory.id, "t": tenant_id},
        )
        await session.commit()


async def find_repeat(
    content: str,
    source: str | None,
    trust_tier: str | None,
    embedding: list[float] | None,
) -> Memory | None:
    """The memory *content* only repeats (now carrying a trace of it), or None when it is new."""
    if not embedding or not applies_to(source, trust_tier):
        return None
    try:
        found = await already_noted(content, source, embedding)
        if found is None:
            return None
        memory, similarity = found
        await _note_repeat(memory, content, similarity)
    except Exception:  # noqa: BLE001 — a failed check never loses a fact
        logger.warning("novelty: could not check a %s fact", source, exc_info=True)
        return None
    logger.info("novelty: a %s fact repeats %s (%.3f)", source, memory.id, similarity)
    return memory
