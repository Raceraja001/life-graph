"""PostgreSQL implementation of the MemoryStore protocol.

Uses async SQLAlchemy with asyncpg and pgvector for embedding
similarity search via cosine distance (``<=>``)."""

from __future__ import annotations

import hashlib
import logging
import re
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import delete, func, or_, select, tuple_, update
from sqlalchemy.orm import defer

from life_graph.core.embedding_model import current_embedding_model
from life_graph.core.evidence import (
    UNKNOWN_SOURCE,
    evidence_of,
    merge_client_properties,
    normalize_lineage,
)
from life_graph.core.pagination import decode_cursor
from life_graph.core.tenant import get_current_tenant_id
from life_graph.core.trust import TrustTier, coerce_tier
from life_graph.models.db import CaptureEvent, Memory, MemorySession, Session
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from life_graph.models.schemas import MemoryCreate, MemoryUpdate

logger = logging.getLogger(__name__)


def _as_uuid(value: uuid.UUID | str | None) -> uuid.UUID | None:
    """Coerce a capture-event id to UUID, tolerating a string or garbage.

    Callers pass this straight from a JSONB ``properties`` dict, so a
    malformed value must not break an otherwise valid ingest.
    """
    if value is None or isinstance(value, uuid.UUID):
        return value
    try:
        return uuid.UUID(str(value))
    except (ValueError, AttributeError, TypeError):
        logger.debug("Ignoring unparseable capture_event_id %r", value)
        return None


#: Reciprocal rank fusion constant (the usual 60) and the candidates taken from
#: each leg before fusing.
RRF_K = 60
RRF_POOL = 100

# Whether the server's pgvector has iterative index scans (0.8+). None until
# the first vector search asks; one catalog read per process.
_iterative_scan_supported: bool | None = None


def _pgvector_has_iterative_scan(version: str | None) -> bool:
    """True for pgvector 0.8.0 and later (``hnsw.iterative_scan``)."""
    if not version:
        return False
    try:
        major, minor = (int(p) for p in version.split(".")[:2])
    except ValueError:
        return False
    return (major, minor) >= (0, 8)


async def _apply_vector_scan_settings(session, *, ef_search: int | None = None) -> None:
    """Transaction-local HNSW settings for one vector search.

    The tenant and status filters are applied *after* the HNSW index scan
    (audit L4), so once archived or other-tenant rows crowd the nearest
    ``ef_search`` candidates, active matches silently drop out. pgvector 0.8
    can keep scanning until enough rows pass the filter
    (``hnsw.iterative_scan``); ``relaxed_order`` is the cheaper mode, and the
    callers order or rank the returned rows by distance again anyway. Older
    pgvector rejects the setting, so it is only sent when the server has it.
    """
    from sqlalchemy import text

    global _iterative_scan_supported
    if ef_search is not None:
        await session.execute(text(f"SET LOCAL hnsw.ef_search = {int(ef_search)}"))
    if _iterative_scan_supported is None:
        version = await session.scalar(
            text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        )
        _iterative_scan_supported = _pgvector_has_iterative_scan(version)
    if _iterative_scan_supported:
        await session.execute(text("SET LOCAL hnsw.iterative_scan = relaxed_order"))


_WORD = re.compile(r"\w+", re.UNICODE)
_LETTER = re.compile(r"[^\W\d_]", re.UNICODE)
_TAMIL = re.compile(r"[஀-௿]")


def mostly_tamil(text_: str) -> bool:
    """Whether most of the letters in *text_* are Tamil script.

    The keyword leg matches words against memories the extractor writes in
    English, so a Tamil question only matches the English names left in it
    ("life-graph", "Claude") and pulls in whatever mentions them. Measured
    2026-10-29 on 40 Tamil questions: first result right 67.5% with keywords,
    75.0% without; translating the question to English first was worse (50%).
    """
    # Every Tamil-script character counts, vowel signs included: they are
    # combining marks, not letters, and a Tamil word is half made of them.
    tamil = len(_TAMIL.findall(text_ or ""))
    other = sum(1 for ch in _LETTER.findall(text_ or "") if not _TAMIL.match(ch))
    return tamil > other


def _query_words(text_: str) -> list[str]:
    """The distinct words of *text_*, lowercased, in order, at most 32.

    Only word characters, so to_tsquery's operators (& | ! : ( )) cannot be
    smuggled in through a word.
    """
    words: list[str] = []
    for w in _WORD.findall(text_ or ""):
        w = w.lower()
        if w and w not in words:
            words.append(w)
    return words[:32]


def _or_tsquery(text_: str) -> str:
    """A to_tsquery() expression matching ANY word of *text_*: "a | b | c".

    English stop words are dropped by the 'english' configuration itself.
    Empty when there are no words.
    """
    return " | ".join(_query_words(text_))


def _raw_filter_sql(filters: dict | None) -> tuple[str, dict]:
    """The raw-SQL twin of ``PostgresMemoryStore._apply_filters`` (minus status,
    which the caller folds into its ``statuses``): ``(" AND …", params)``.

    hybrid_search, the default search mode, took ``filters`` and never used
    them, so tags, dates, importance and source_type sent to search were
    silently ignored.
    """
    import json

    if not filters:
        return "", {}
    clauses: list[str] = []
    params: dict = {}
    if filters.get("tags"):
        clauses.append("tags && CAST(:f_tags AS varchar[])")
        params["f_tags"] = list(filters["tags"])
    if "properties" in filters:
        clauses.append("properties @> CAST(:f_properties AS jsonb)")
        params["f_properties"] = json.dumps(filters["properties"])
    if "created_after" in filters:
        clauses.append("created_at >= :f_created_after")
        params["f_created_after"] = filters["created_after"]
    if "created_before" in filters:
        clauses.append("created_at <= :f_created_before")
        params["f_created_before"] = filters["created_before"]
    if "min_importance" in filters:
        clauses.append("importance >= :f_min_importance")
        params["f_min_importance"] = filters["min_importance"]
    if "source_type" in filters:
        clauses.append("source_type = :f_source_type")
        params["f_source_type"] = filters["source_type"]
    if filters.get("valid_at") is not None:
        # Still true at that instant: no end date, or one after it. The
        # half-open window of services/memory/retrieval.py is_valid_at.
        clauses.append("(valid_until IS NULL OR valid_until > :f_valid_at)")
        params["f_valid_at"] = filters["valid_at"]
    if filters.get("cold_tier"):
        # services/memory/tiers.py: not what the owner took back (forgot,
        # undid) and not what a bulk clean-up moved out on purpose.
        clauses.append(
            "NOT (COALESCE(properties, '{}'::jsonb) ?| ARRAY['forgotten', 'undone', 'merged_into'])"
            " AND COALESCE(properties->>'archived_by', '') <> ALL(CAST(:f_bulk AS text[]))"
        )
        params["f_bulk"] = list(filters.get("bulk_archives") or ())
    return "".join(f"\n                  AND {c}" for c in clauses), params


#: Trust tier of content other people wrote (core/trust.py). Search and recall
#: leave these rows out unless a caller asks for them by name
#: (``include_hostile=True``): an acting agent must never be handed them, and
#: an approved one is still someone else's words.
HOSTILE_TIER = TrustTier.HOSTILE_POSSIBLE.value


class PostgresMemoryStore:
    """Async PostgreSQL-backed memory store.

    All public methods open their own session via ``async_session()`` so
    they are safe to call from any async context (routes, services, CLI).
    """

    # ── Store ─────────────────────────────────────────────────

    async def store(
        self,
        memory: MemoryCreate,
        *,
        embedding: list[float] | None = None,
        trust_tier: str | None = None,
        status: str = "pending",
        extraction_tier: str | None = None,
        extraction_confidence: float | None = None,
        capture_event_id: uuid.UUID | str | None = None,
        importance_tier: str | None = None,
        valid_until: datetime | None = None,
        valid_from: datetime | None = None,
    ) -> Memory:
        """Persist a new memory from a creation payload.

        ``trust_tier`` is a server-side provenance argument — never part of the
        client payload — so callers cannot self-assert a trusted tier. Defaults
        to 'verified' (system-produced); untrusted origin is passed explicitly.

        ``status`` defaults to ``"pending"`` — every newly stored memory waits
        for user approval before becoming ``"active"``.

        ``extraction_tier`` (regex/spacy/llm/manual), ``extraction_confidence``
        and ``capture_event_id`` are server-side provenance for the same reason.
        Their columns have existed since the early migrations and are read back
        by recall and the capture spine, but nothing ever wrote them: every
        memory claimed unknown provenance, so "which tier produced this, and
        from which capture?" was unanswerable.

        ``importance_tier`` is the tier the ingest scorer computed alongside
        ``importance``. It used to reach only the tags, so every row was stored
        "normal" and the decay sweep's 'critical' exemption never applied
        until the nightly consolidation happened to rescore it (code review,
        2026-10-22). ``None`` keeps the column default.

        ``valid_until``: when the fact stops being true, if the text said so
        ("in Chennai until Friday"); retrieval leaves it out after that.

        ``valid_from``: when the fact started being true, only when the rules
        found it in the fact's own words (services/memory/world_time.py).
        ``None`` keeps the column default, the insert time, which readers read
        as "no world time of its own" (snapshot.world_time_known).
        """
        content_hash = hashlib.sha256(memory.content.strip().lower().encode()).hexdigest()

        # No source is "unknown", not "inferred": that label means a guess
        # (core/evidence.py), and every API write without a source carried it.
        source_type = memory.source_type or UNKNOWN_SOURCE
        tier_value = coerce_tier(trust_tier, default=TrustTier.VERIFIED).value
        properties = dict(memory.properties or {})
        # Said, read, observed or guessed: stamped once, from server-side
        # provenance; a client-sent "evidence" is ignored.
        properties.pop("evidence", None)
        properties["evidence"] = evidence_of(source_type, tier_value, properties)
        lineage = normalize_lineage(
            properties,
            capture_event_id=capture_event_id,
            source_type=source_type,
        )
        if lineage:
            properties["lineage"] = lineage

        row = Memory(
            content=memory.content,
            reasoning=memory.reasoning,
            tags=memory.tags,
            properties=properties,
            importance=memory.importance if memory.importance is not None else 0.5,
            source_type=source_type,
            trust_tier=tier_value,
            content_hash=content_hash,
            tenant_id=get_current_tenant_id(),
            status=status,
            extraction_tier=extraction_tier or None,
            extraction_confidence=extraction_confidence,
            capture_event_id=_as_uuid(capture_event_id),
        )
        if importance_tier:
            row.importance_tier = importance_tier
        if valid_until is not None:
            row.valid_until = valid_until
        if valid_from is not None:
            row.valid_from = valid_from
        if embedding:
            row.embedding = embedding
            row.embedding_model = current_embedding_model()
        async with async_session() as session:
            session.add(row)
            await session.commit()
            await session.refresh(row)

        await self._link_to_source_session(row)

        if status == "pending":
            try:
                from life_graph.core.events import EventType, event_bus

                await event_bus.emit(
                    EventType.MEMORY_PENDING,
                    {
                        "id": str(row.id),
                        "source_type": row.source_type,
                        "preview": row.content[:80],
                        "tenant_id": row.tenant_id,
                    },
                    source="memory_store",
                )
            except Exception:  # pragma: no cover - events must never break writes
                logger.warning("MEMORY_PENDING emit failed", exc_info=True)
        return row

    async def _link_to_source_session(self, row: Memory) -> None:
        """Link a just-stored memory to the session named in its properties.

        ``POST /memories`` passes ``properties`` through as the ingest
        context, and ingest copies the context onto every extracted memory,
        so a caller that puts ``session_id`` there marks the memory as
        created in that session. Nothing read it until 2026-10-22, which is
        part of why ``memory_sessions`` stayed empty.

        Best-effort: an unparseable id, another tenant's session or an ended
        one links nothing, and a failed link never costs the caller the
        memory it just stored.
        """
        raw = (row.properties or {}).get("session_id")
        if raw is None:
            return
        try:
            session_id = uuid.UUID(str(raw))
        except (ValueError, AttributeError, TypeError):
            logger.debug("Ignoring unparseable session_id %r on memory %s", raw, row.id)
            return
        try:
            await self._link_session_memories(session_id, [row.id], role="created")
        except Exception:
            logger.warning(
                "Could not link memory %s to session %s", row.id, session_id, exc_info=True
            )

    # ── Retrieve ──────────────────────────────────────────────

    async def retrieve(self, memory_id: uuid.UUID) -> Memory | None:
        """Fetch a memory by primary key."""
        async with async_session() as session:
            result = await session.execute(
                select(Memory).where(
                    Memory.id == memory_id,
                    Memory.tenant_id == get_current_tenant_id(),
                )
            )
            return result.scalar_one_or_none()

    async def retrieve_many(self, memory_ids: list[uuid.UUID]) -> list[Memory]:
        """Fetch several memories by primary key in one round trip.

        The read half of progressive disclosure: an index-mode caller comes
        back with the handful of ids it actually wants, and expanding them
        one ``retrieve()`` at a time would cost more than never having
        compacted the payload in the first place.

        Tenant-scoped like every other query here — an id is guessable and
        must not be a way across tenants. Unknown or other-tenant ids are
        simply absent from the result; this is a lookup, not an assertion.
        Order is not guaranteed to match *memory_ids*.
        """
        if not memory_ids:
            return []

        async with async_session() as session:
            result = await session.execute(
                select(Memory).where(
                    Memory.id.in_(memory_ids),
                    Memory.tenant_id == get_current_tenant_id(),
                )
            )
            return list(result.scalars().all())

    # ── Update ────────────────────────────────────────────────

    async def update(
        self,
        memory_id: uuid.UUID,
        updates: MemoryUpdate,
        *,
        server_side: bool = False,
    ) -> Memory:
        """Apply a partial update and return the refreshed instance.

        A ``properties`` patch replaces the whole object, so by default the
        server-side provenance keys are taken from the row as it stands and
        not from the patch (``evidence.merge_client_properties``): a caller
        that could stamp ``{"evidence": "said"}`` on a page it posted would
        have it read back as the owner's own word (core/evidence.py).
        ``server_side=True`` is for the paths that *are* the provenance — the
        owner's own approval — and is never reachable from a request body.

        Raises:
            ValueError: If the memory does not exist.
        """
        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            result = await session.execute(
                select(Memory).where(
                    Memory.id == memory_id,
                    Memory.tenant_id == tenant_id,
                )
            )
            row = result.scalar_one_or_none()
            if row is None:
                raise ValueError(f"Memory {memory_id} not found")

            patch = updates.model_dump(exclude_unset=True)
            if "properties" in patch and not server_side:
                patch["properties"] = merge_client_properties(row.properties, patch["properties"])
            for field, value in patch.items():
                setattr(row, field, value)

            row.updated_at = datetime.now(UTC)
            await session.commit()
            await session.refresh(row)
        return row

    # ── Delete ────────────────────────────────────────────────

    async def delete(self, memory_id: uuid.UUID) -> bool:
        """Delete one of the current tenant's memories, with its session rows.

        A hard delete: the row is gone and cannot be unarchived. Its
        ``memory_sessions`` and ``memory_links`` rows go with it (both foreign
        keys cascade). Another tenant's memory is untouched, its session rows
        included, and the call returns ``False`` as for a missing one.

        Returns ``True`` if the memory existed and was deleted.
        """
        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            # Only the session rows of a memory this tenant owns: before
            # 2026-11-29 this ran unscoped, so a caller in another tenant could
            # strip a memory's session rows while the memory itself survived.
            await session.execute(
                delete(MemorySession).where(
                    MemorySession.memory_id.in_(
                        select(Memory.id).where(
                            Memory.id == memory_id,
                            Memory.tenant_id == tenant_id,
                        )
                    ),
                )
            )
            result = await session.execute(
                delete(Memory).where(
                    Memory.id == memory_id,
                    Memory.tenant_id == tenant_id,
                )
            )
            await session.commit()
            return result.rowcount > 0

    # ── Similarity Search ─────────────────────────────────────

    async def search_similar(
        self,
        embedding: list[float],
        limit: int = 10,
        filters: dict | None = None,
        include_embedding: bool = True,
        include_hostile: bool = False,
    ) -> list[Memory]:
        """Find closest memories by cosine distance using pgvector ``<=>``.

        Applies the same optional filters as :meth:`list_memories`.
        Memories with trust tier ``hostile_possible`` are left out unless
        ``include_hostile`` is True (see :data:`HOSTILE_TIER`).

        Args:
            include_embedding: When False, defers loading the ``embedding``
                column onto the returned rows (the cosine-distance ordering
                still happens in SQL either way — this only affects whether
                the vector is also fetched back into Python). Only pass
                False when the caller never reads ``.embedding`` on the
                result — e.g. ContradictionDetector does, so it keeps the
                default.
        """
        stmt = select(Memory).where(
            Memory.embedding.is_not(None),
            Memory.tenant_id == get_current_tenant_id(),
        )
        if not include_embedding:
            stmt = stmt.options(defer(Memory.embedding))
        if not include_hostile:
            stmt = stmt.where(Memory.trust_tier != HOSTILE_TIER)
        stmt = self._apply_filters(stmt, Memory, filters)
        stmt = stmt.order_by(Memory.embedding.cosine_distance(embedding))
        stmt = stmt.limit(limit)

        async with async_session() as session:
            await _apply_vector_scan_settings(session)
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def hybrid_search(
        self,
        embedding: list[float],
        query_text: str,
        limit: int = 10,
        filters: dict | None = None,
        vector_weight: float = 1.0,
        bm25_weight: float = 0.5,
        statuses: tuple[str, ...] = ("active",),
        valid_at: datetime | None = None,
        include_expired: bool = False,
        include_hostile: bool = False,
    ) -> list[tuple[Memory, float]]:
        """Hybrid search combining vector similarity with BM25 keyword matching.

        Fuses two signals into a single score:
        - **Vector** (cosine similarity via pgvector): captures semantic meaning
        - **BM25** (ts_rank via tsvector/GIN): captures exact keyword matches

        This catches cases pure vector search misses — e.g., searching "FastAPI"
        should boost exact string matches, not just semantically similar concepts.

        Args:
            embedding: Query embedding vector.
            query_text: Original query text for BM25 matching.
            limit: Maximum results to return.
            filters: Optional filter criteria (same as search_similar).
            vector_weight: Weight of the meaning (vector) ranking in the fusion.
            bm25_weight: Weight of the keyword ranking. 1.0 / 0.5 measured 2026-10-23 on
                the owner's memories: name-style lookups top-5 77% -> 97%, paraphrased
                questions 99% -> 97% (the relevance judge reorders after).
            statuses: Memory statuses to include. Defaults to active-only for
                automation callers; the dashboard search route widens this to
                include ``"pending"`` so the user can see and approve new memories.
            valid_at: Only facts still true at this instant (``valid_until`` NULL
                or after it). ``None`` means now: every search answers about the
                present unless it says otherwise, so "in Chennai until Friday"
                stops coming back after Friday. Retrieval's ``as_of`` passes
                its own instant; a ``valid_at`` in *filters* wins.
            include_expired: No valid-time condition at all: the cold tier,
                which holds how things were, and an explicit status browse.
            include_hostile: Also return memories with trust tier
                ``hostile_possible`` (text other people wrote). Off by
                default, so nothing that feeds an agent can get them by
                forgetting a check; only the owner's own views (dashboard
                search) and the snapshot's exclusion count ask for them.

        Returns:
            List of (Memory, hybrid_score) tuples, sorted by hybrid_score desc.
        """
        from sqlalchemy import text

        tenant_id = get_current_tenant_id()
        if not include_expired:
            filters = {"valid_at": valid_at or datetime.now(UTC), **(filters or {})}
        if filters and "status" in filters:
            statuses = (filters["status"],)
        if filters and "statuses" in filters:
            statuses = tuple(filters["statuses"])
        extra, extra_params = _raw_filter_sql(filters)
        if not include_hostile:
            # In every CTE that reads memories, so the keyword IDF counts and
            # the vector pool are over the same rows that can be returned.
            extra += "\n                  AND trust_tier <> :hostile_tier"
            extra_params["hostile_tier"] = HOSTILE_TIER

        # Reciprocal rank fusion of the two lists (2026-10-23). The old query
        # added 0.6 x cosine (~0.3-0.8) to 0.4 x ts_rank (~0.01-0.1), so the
        # keyword leg barely moved anything (evals/score-separability.md), and
        # plainto_tsquery required EVERY word of a question to match, so a
        # natural question almost never had keyword hits at all. Now each leg
        # contributes by rank, keywords match ANY content word (_or_tsquery),
        # and the score is normalised to 0-1 (1 = first in both lists) because
        # tri_search adds a fixed graph boost on that scale.
        #
        # The keyword leg ranks by how rare the matched words are (2026-11-25).
        # ts_rank_cd has no idea how common a word is, so with "any word"
        # matching a note that shares two everyday words with the question
        # ("work", "day") outranked the only note with the rare one
        # ("cricket"). Each question word now scores BM25's IDF,
        # ln(1 + (N - df + 0.5) / (df + 0.5)), counted over this tenant's
        # searchable memories (same status and filters); a note scores the sum
        # over the words it contains, ts_rank_cd breaks ties. Measured on the
        # memory lab's tuning split through the production arm
        # (scripts/eval_production_retrieval.py, mean of 4 runs): with bge-m3
        # vectors R@1 0.592 -> 0.624, R@5 0.916 -> 0.934; with the hashing
        # stand-in, whose vectors are word-based too, within one question.
        #
        # Raw SQL for the tsvector column: it is GENERATED, not mapped in the ORM.
        raw_sql = text(f"""
            WITH vector_candidates AS (
                -- Ties broken by content, then id (#458): equal distances or
                -- equal keyword scores were ordered by whatever row order the
                -- plan returned, so the same question could rank differently.
                -- The CTE's own ORDER BY stays distance-only (index scan).
                SELECT id, md5(content) AS h,
                       row_number() OVER (
                           ORDER BY embedding <=> :query_embedding, md5(content), id
                       ) AS rk
                FROM memories
                WHERE embedding IS NOT NULL
                  AND tenant_id = :tenant_id
                  AND status = ANY(:statuses){extra}
                ORDER BY embedding <=> :query_embedding
                LIMIT :pool
            ),
            -- One tsquery per distinct question word; a stop word gives an
            -- empty one (numnode 0) and drops out. MATERIALIZED throughout:
            -- the planner guesses one row for each CTE, and an inlined count
            -- was re-run once per matching memory (500 ms at 5,000 memories).
            query_terms AS MATERIALIZED (
                SELECT DISTINCT to_tsquery('english', w) AS tq
                FROM unnest(CAST(:terms AS text[])) AS w
            ),
            keyword_matches AS MATERIALIZED (
                SELECT id, content_tsv, md5(content) AS h,
                       ts_rank_cd(content_tsv, to_tsquery('english', :tsquery), 32) AS tr
                FROM memories
                WHERE tenant_id = :tenant_id
                  AND status = ANY(:statuses){extra}
                  AND :tsquery <> ''
                  AND content_tsv @@ to_tsquery('english', :tsquery)
            ),
            -- (memory, word) for every question word a matching memory holds.
            -- Every memory holding a word matches the OR query, so counting
            -- these per word is the word's document frequency.
            word_hits AS MATERIALIZED (
                SELECT km.id, km.tr, km.h, qt.tq
                FROM keyword_matches km
                JOIN query_terms qt ON numnode(qt.tq) > 0 AND km.content_tsv @@ qt.tq
            ),
            word_df AS MATERIALIZED (
                SELECT tq, count(*) AS df FROM word_hits GROUP BY tq
            ),
            searchable AS MATERIALIZED (
                SELECT count(*) AS n FROM memories
                WHERE tenant_id = :tenant_id
                  AND status = ANY(:statuses){extra}
            ),
            bm25_matches AS (
                SELECT wh.id, wh.h, row_number() OVER (
                           ORDER BY sum(ln(1 + (s.n - wd.df + 0.5) / (wd.df + 0.5))) DESC,
                                    max(wh.tr) DESC, wh.h, wh.id
                       ) AS rk
                FROM word_hits wh
                JOIN word_df wd ON wd.tq = wh.tq
                CROSS JOIN searchable s
                GROUP BY wh.id, wh.h
                ORDER BY rk
                LIMIT :pool
            )
            SELECT COALESCE(v.id, b.id) AS id,
                   -- Typed explicitly: an untyped parameter next to the integer
                   -- row_number() is inferred as bigint, and 0.6 becomes 0.
                   (COALESCE(CAST(:vw AS float8) / (CAST(:k AS float8) + v.rk), 0)
                    + COALESCE(CAST(:bw AS float8) / (CAST(:k AS float8) + b.rk), 0))
                       / ((CAST(:vw AS float8) + CAST(:bw AS float8)) / (CAST(:k AS float8) + 1))
                       AS hybrid_score
            FROM vector_candidates v
            FULL OUTER JOIN bm25_matches b ON v.id = b.id
            ORDER BY hybrid_score DESC, COALESCE(v.h, b.h), COALESCE(v.id, b.id)
            LIMIT :result_limit
        """)

        tamil = mostly_tamil(query_text)
        async with async_session() as session:
            # HNSW returns at most ef_search rows (pgvector default 40), so the
            # vector pool of 100 asked for above was silently 40.
            await _apply_vector_scan_settings(session, ef_search=RRF_POOL)
            result = await session.execute(
                raw_sql,
                {
                    "query_embedding": str(embedding),
                    # No keyword leg for a Tamil question (mostly_tamil): meaning only.
                    "tsquery": "" if tamil else _or_tsquery(query_text),
                    "terms": [] if tamil else _query_words(query_text),
                    "tenant_id": tenant_id,
                    "vw": float(vector_weight),
                    "bw": float(bm25_weight),
                    "k": RRF_K,
                    "pool": RRF_POOL,
                    "result_limit": limit,
                    "statuses": list(statuses),
                    **extra_params,
                },
            )
            scored_ids = [(row[0], float(row[1])) for row in result.fetchall()]

            if not scored_ids:
                return []

            # Fetch full ORM objects for the scored IDs. Scoring already
            # happened in the raw SQL above; neither caller of hybrid_search
            # (hybrid.py, api/search.py) reads .embedding on the result, so
            # defer it here too.
            id_list = [sid for sid, _ in scored_ids]
            score_map = {sid: score for sid, score in scored_ids}

            # Tenant-scoped again, though the CTEs already are: one forgotten
            # filter in that SQL must not turn into another tenant's rows here.
            orm_result = await session.execute(
                select(Memory)
                .where(Memory.id.in_(id_list), Memory.tenant_id == tenant_id)
                .options(defer(Memory.embedding))
            )
            rows = {r.id: r for r in orm_result.scalars().all()}

            # Return in hybrid_score order with ORM objects
            return [(rows[mid], score_map[mid]) for mid in id_list if mid in rows]

    # ── List ──────────────────────────────────────────────────

    async def list_memories(
        self,
        filters: dict | None = None,
        offset: int = 0,
        limit: int = 20,
        cursor: str | None = None,
        include_embedding: bool = True,
    ) -> tuple[list[Memory], bool]:
        """List memories with optional filtering and cursor-based pagination.

        When *cursor* is provided, keyset pagination is used and *offset*
        is ignored.  The cursor encodes ``(created_at, id)`` for
        deterministic, gap-free paging.

        Args:
            include_embedding: When False, defers loading the ``embedding``
                pgvector column (nothing accesses it after — a plain list
                view was fetching and discarding it on every row). Accessing
                ``.embedding`` on a returned row when this is False triggers
                a lazy per-row load, so only pass False when the caller
                genuinely never reads it.

        Returns:
            A tuple of ``(memories, has_more)``.
        """
        stmt = select(Memory).where(
            Memory.tenant_id == get_current_tenant_id(),
        )
        if not include_embedding:
            stmt = stmt.options(defer(Memory.embedding))
        stmt = self._apply_filters(stmt, Memory, filters)
        stmt = stmt.order_by(Memory.created_at.desc(), Memory.id.desc())

        if cursor:
            cur = decode_cursor(cursor)
            cursor_ts = datetime.fromisoformat(cur["k"])
            cursor_id = uuid.UUID(cur["id"])
            stmt = stmt.where(tuple_(Memory.created_at, Memory.id) < tuple_(cursor_ts, cursor_id))
        else:
            stmt = stmt.offset(offset)

        stmt = stmt.limit(limit + 1)

        async with async_session() as session:
            result = await session.execute(stmt)
            rows = list(result.scalars().all())

        has_more = len(rows) > limit
        if has_more:
            rows = rows[:limit]
        return rows, has_more

    async def list_recall_candidates(
        self,
        filters: dict | None = None,
        limit: int = 50,
        include_hostile: bool = False,
    ) -> list[Memory]:
        """Best candidates for proactive recall, ranked in SQL.

        Memories with trust tier ``hostile_possible`` are left out unless
        ``include_hostile`` is True: recall puts its picks in front of an
        agent, and those must never reach one (core/trust.py).

        Proactive recall used ``list_memories()``, which orders by
        ``created_at DESC``. That made the candidate pool "the newest N
        memories" — on the current database, 61% of one tenant's active
        memories could never be surfaced at all, however important, and
        the Python ranker only ever re-sorted an arbitrary slice. Because
        surfacing is what refreshes ``last_accessed``, memories outside the
        window could never be reinforced either, so they were the ones that
        reached the removal horizon regardless of value.

        The ordering here mirrors ``scoring/ranking.py`` for the five signals
        computable in SQL — importance, impact, trust, recency and frequency,
        0.60 of the total weight. The remaining 0.40 (context similarity, and
        the semantic placeholder) is applied by the ranker over this pool, so
        this is a pre-filter, not the final order. Keep the weights in step
        with the ranker; ``tests/unit/test_recall_candidate_pool.py`` asserts
        they match.
        """
        base_score = (
            0.15 * Memory.importance
            + 0.15 * Memory.impact_score
            + 0.05 * Memory.trust_score
            + 0.15
            * func.exp(
                -0.02
                * func.greatest(
                    func.extract(
                        "epoch",
                        func.now() - func.coalesce(Memory.last_accessed, Memory.created_at),
                    )
                    / 86400.0,
                    0.0,
                )
            )
            + 0.10
            * func.least(
                func.power(func.greatest(Memory.access_count, 1), 0.3) / 10.0,
                1.0,
            )
        )

        stmt = select(Memory).where(Memory.tenant_id == get_current_tenant_id())
        if not include_hostile:
            stmt = stmt.where(Memory.trust_tier != HOSTILE_TIER)
        stmt = self._apply_filters(stmt, Memory, filters)
        # created_at/id break ties so the pool is deterministic across calls.
        stmt = stmt.order_by(base_score.desc(), Memory.created_at.desc(), Memory.id.desc())
        stmt = stmt.limit(limit)

        async with async_session() as session:
            result = await session.execute(stmt)
            return list(result.scalars().all())

    # ── Touch ─────────────────────────────────────────────────

    async def touch(self, memory_id: uuid.UUID) -> None:
        """Increment access_count and set last_accessed = now().

        Reading a memory is not editing it, so ``updated_at`` keeps its value.
        The column's ``onupdate`` would otherwise stamp it, and Stage 2 change
        detection (services/memory/changes.py) would count a used memory as
        edited.
        """
        async with async_session() as session:
            await session.execute(
                update(Memory)
                .where(
                    Memory.id == memory_id,
                    Memory.tenant_id == get_current_tenant_id(),
                )
                .values(
                    access_count=Memory.access_count + 1,
                    last_accessed=datetime.now(UTC),
                    # Access only, not an edit: keep the stamp ``onupdate`` would move.
                    updated_at=Memory.updated_at,
                )
            )
            await session.commit()

    async def touch_many(self, memory_ids: list[uuid.UUID]) -> int:
        """Record an access against several memories in one statement.

        Recall surfaces up to five memories at a time; touching them
        individually would be five round trips for bookkeeping. Like
        :meth:`touch`, it leaves ``updated_at`` alone.

        Returns the number of rows updated.
        """
        if not memory_ids:
            return 0

        async with async_session() as session:
            result = await session.execute(
                update(Memory)
                .where(
                    Memory.id.in_(memory_ids),
                    Memory.tenant_id == get_current_tenant_id(),
                )
                .values(
                    access_count=Memory.access_count + 1,
                    last_accessed=datetime.now(UTC),
                    # Access only, not an edit: keep the stamp ``onupdate`` would move.
                    updated_at=Memory.updated_at,
                )
            )
            await session.commit()
            return result.rowcount or 0

    # ── Private Helpers ───────────────────────────────────────

    @staticmethod
    def _apply_filters(stmt, model, filters: dict | None):
        """Apply optional filter criteria to a ``SELECT`` statement.

        Parameters
        ----------
        stmt : Select
            The base query to augment.
        model : type
            The SQLAlchemy model class (e.g. ``Memory``) whose
            columns should be referenced in the filter clauses.
        filters : dict | None
            Optional mapping of filter keys to values.

        Supported keys
        ──────────────
        - ``status`` (str)            – exact match
        - ``statuses`` (list[str])    – IN-clause (any of the given statuses)
        - ``tags`` (list[str])        – PostgreSQL array overlap (``&&``)
        - ``properties`` (dict)       – JSONB containment (``@>``)
        - ``created_after`` (datetime)
        - ``created_before`` (datetime)
        - ``min_importance`` (float)
        - ``source_type`` (str)       – exact match on source_type column
        - ``valid_at`` (datetime)     – still true then: ``valid_until`` NULL
          or after it (an expired "until Friday" fact is left out)

        Note: ``status`` and ``statuses`` are independent clauses — if both
        keys are present they are ANDed together, not merged.
        """
        if not filters:
            return stmt

        if "status" in filters:
            stmt = stmt.where(model.status == filters["status"])

        if "statuses" in filters:
            stmt = stmt.where(model.status.in_(tuple(filters["statuses"])))

        if "tags" in filters:
            tag_list = filters["tags"]
            if tag_list:
                stmt = stmt.where(model.tags.overlap(tag_list))

        if "properties" in filters:
            stmt = stmt.where(model.properties.contains(filters["properties"]))

        if "created_after" in filters:
            stmt = stmt.where(model.created_at >= filters["created_after"])

        if "created_before" in filters:
            stmt = stmt.where(model.created_at <= filters["created_before"])

        if "min_importance" in filters:
            stmt = stmt.where(model.importance >= filters["min_importance"])

        if "source_type" in filters:
            stmt = stmt.where(model.source_type == filters["source_type"])

        if filters.get("valid_at") is not None:
            stmt = stmt.where(
                or_(model.valid_until.is_(None), model.valid_until > filters["valid_at"])
            )

        return stmt

    # ── Session Lifecycle ─────────────────────────────────────

    async def create_session(self, context: dict | None = None) -> Session:
        """Start a new session and return it."""
        row = Session(
            context=context or {},
            tenant_id=get_current_tenant_id(),
        )
        async with async_session() as session:
            session.add(row)
            await session.commit()
            await session.refresh(row)
        return row

    async def end_session(
        self,
        session_id: uuid.UUID,
        summary: str | None = None,
    ) -> Session | None:
        """End a session: set ended_at and optional summary."""
        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            result = await session.execute(
                select(Session).where(
                    Session.id == session_id,
                    Session.tenant_id == tenant_id,
                )
            )
            row = result.scalar_one_or_none()
            if row is None:
                return None
            row.ended_at = datetime.now(UTC)
            if summary:
                row.summary = summary
            await session.commit()
            await session.refresh(row)
        return row

    async def get_session(self, session_id: uuid.UUID) -> Session | None:
        """Retrieve a session by ID."""
        async with async_session() as session:
            result = await session.execute(
                select(Session).where(
                    Session.id == session_id,
                    Session.tenant_id == get_current_tenant_id(),
                )
            )
            return result.scalar_one_or_none()

    async def list_sessions(
        self,
        limit: int = 10,
        cursor: str | None = None,
    ) -> tuple[list[Session], bool]:
        """List recent sessions ordered by started_at desc with cursor pagination.

        When *cursor* is provided, keyset pagination is used.  The
        cursor encodes ``(started_at, id)`` for deterministic paging.

        Returns:
            A tuple of ``(sessions, has_more)``.
        """
        stmt = (
            select(Session)
            .where(Session.tenant_id == get_current_tenant_id())
            .order_by(Session.started_at.desc(), Session.id.desc())
        )

        if cursor:
            cur = decode_cursor(cursor)
            cursor_ts = datetime.fromisoformat(cur["k"])
            cursor_id = uuid.UUID(cur["id"])
            stmt = stmt.where(tuple_(Session.started_at, Session.id) < tuple_(cursor_ts, cursor_id))

        stmt = stmt.limit(limit + 1)

        async with async_session() as session:
            result = await session.execute(stmt)
            rows = list(result.scalars().all())

        has_more = len(rows) > limit
        if has_more:
            rows = rows[:limit]
        return rows, has_more

    async def update_session_context(
        self,
        session_id: uuid.UUID,
        context: dict,
    ) -> Session | None:
        """Update a session's context (heartbeat)."""
        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            result = await session.execute(
                select(Session).where(
                    Session.id == session_id,
                    Session.tenant_id == tenant_id,
                )
            )
            row = result.scalar_one_or_none()
            if row is None:
                return None
            row.context = context
            await session.commit()
            await session.refresh(row)
        return row

    async def link_memory_to_session(
        self,
        memory_id: uuid.UUID,
        session_id: uuid.UUID,
    ) -> bool:
        """Link a memory *created* in a session (role='created').

        Returns True when a new link was written. See
        :meth:`_link_session_memories` for the tenant and liveness rules.
        """
        return await self._link_session_memories(session_id, [memory_id], role="created") > 0

    async def _link_session_memories(
        self,
        session_id: uuid.UUID,
        memory_ids: list[uuid.UUID],
        *,
        role: str,
    ) -> int:
        """Write ``memory_sessions`` rows for *memory_ids*; return how many are new.

        Neither link writer had a caller before 2026-10-22, so the table was
        empty and both of its readers — micro-consolidation (role-agnostic)
        and ImpactScorer (``role='recalled'``) — always saw nothing.

        ``MemorySession`` has no ``tenant_id`` of its own (both ends carry
        one), so tenancy is enforced here instead: the session and every
        memory must belong to the current tenant, or nothing is linked. A
        link is only written into a session that has not ended — after the
        end, impact scoring and micro-consolidation have already run, so a
        late link would only be counted by nothing.

        ``ON CONFLICT DO NOTHING`` keeps the first role: a memory created in
        a session and then recalled in it stays ``'created'``. The plain
        ``session.add`` this replaced raised IntegrityError on a repeat.
        Counters move by the number of rows actually inserted.
        """
        from sqlalchemy.dialects.postgresql import insert as pg_insert

        unique_ids = list(dict.fromkeys(m for m in memory_ids if m is not None))
        if not unique_ids:
            return 0
        tenant_id = get_current_tenant_id()

        async with async_session() as session:
            live = await session.scalar(
                select(Session.id).where(
                    Session.id == session_id,
                    Session.tenant_id == tenant_id,
                    Session.ended_at.is_(None),
                )
            )
            if live is None:
                return 0

            owned = (
                (
                    await session.execute(
                        select(Memory.id).where(
                            Memory.id.in_(unique_ids),
                            Memory.tenant_id == tenant_id,
                        )
                    )
                )
                .scalars()
                .all()
            )
            if not owned:
                return 0

            result = await session.execute(
                pg_insert(MemorySession)
                .values([{"memory_id": m, "session_id": session_id, "role": role} for m in owned])
                .on_conflict_do_nothing(index_elements=["memory_id", "session_id"])
                .returning(MemorySession.memory_id)
            )
            inserted = len(result.all())

            if inserted:
                counter = (
                    {"memories_created": Session.memories_created + inserted}
                    if role == "created"
                    else {"memories_accessed": Session.memories_accessed + inserted}
                )
                await session.execute(
                    update(Session)
                    .where(Session.id == session_id, Session.tenant_id == tenant_id)
                    .values(**counter)
                )
            await session.commit()
            return inserted

    async def count_session_memories(self, session_id: uuid.UUID) -> int:
        """Count memories linked to a session.

        Filtered on ``MemorySession.tenant_id`` until 2026-10-22, a column
        the association table does not have — the query raised
        AttributeError on every call. Tenancy is checked through the session
        row instead.
        """
        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            result = await session.scalar(
                select(func.count(MemorySession.memory_id))
                .join(Session, Session.id == MemorySession.session_id)
                .where(
                    MemorySession.session_id == session_id,
                    Session.tenant_id == tenant_id,
                )
            )
            return result or 0

    # ── Count ─────────────────────────────────────────────────

    async def count_memories(self, filters: dict | None = None) -> int:
        """Count memories matching the given filters.

        Uses the same filter vocabulary as :meth:`list_memories`.
        """
        async with async_session() as session:
            query = select(func.count(Memory.id)).where(
                Memory.tenant_id == get_current_tenant_id(),
            )
            query = self._apply_filters(query, Memory, filters)
            result = await session.execute(query)
            return result.scalar() or 0

    # ── Decay & Lifecycle ─────────────────────────────────────

    async def decay_sweep(self) -> int:
        """Archive memories whose importance has decayed below threshold.

        Scans all *active* memories for the current tenant and
        archives those whose ``importance`` has fallen to or below
        the configured ``decay_archive_threshold``.

        Returns:
            The number of memories archived.
        """
        from life_graph.config import settings

        threshold = settings.decay_archive_threshold
        async with async_session() as session:
            result = await session.execute(
                update(Memory)
                .where(
                    Memory.tenant_id == get_current_tenant_id(),
                    Memory.status == "active",
                    Memory.importance <= threshold,
                )
                .values(status="archived")
            )
            await session.commit()
            return result.rowcount

    async def unarchive(self, memory_id: uuid.UUID) -> Memory | None:
        """Resurrect an archived memory: set status='active', reset last_accessed."""
        async with async_session() as session:
            query = select(Memory).where(
                Memory.id == memory_id,
                Memory.tenant_id == get_current_tenant_id(),
            )
            result = await session.execute(query)
            memory = result.scalar_one_or_none()
            if not memory:
                return None
            memory.status = "active"
            memory.last_accessed = datetime.now(UTC)
            await session.commit()
            await session.refresh(memory)
            return memory

    # ── Reinforcement (Confidence Decay) ─────────────────────

    async def reinforce(self, memory_id: uuid.UUID) -> Memory:
        """Reinforce a memory — user confirms it is still accurate.

        Resets confidence to 0.9, updates last_reinforced,
        increments reinforced_count, and touches last_accessed.

        Raises:
            ValueError: If the memory does not exist.
        """
        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            result = await session.execute(
                select(Memory).where(
                    Memory.id == memory_id,
                    Memory.tenant_id == tenant_id,
                )
            )
            row = result.scalar_one_or_none()
            if row is None:
                raise ValueError(f"Memory {memory_id} not found")

            now = datetime.now(UTC)
            row.confidence = 0.9
            row.last_reinforced = now
            row.reinforced_count = (row.reinforced_count or 0) + 1
            row.last_accessed = now
            row.access_count = (row.access_count or 0) + 1
            row.updated_at = now

            await session.commit()
            await session.refresh(row)
        return row

    async def deny(
        self,
        memory_id: uuid.UUID,
        replacement_content: str | None = None,
    ) -> tuple[Memory, Memory | None]:
        """Deny a memory — user says it is no longer accurate.

        Marks the memory as 'superseded'. If replacement_content is provided,
        creates a new memory that supersedes the old one.

        Args:
            memory_id: The memory to deny.
            replacement_content: Optional replacement fact.

        Returns:
            Tuple of (denied_memory, new_replacement_memory_or_None).

        Raises:
            ValueError: If the memory does not exist.
        """
        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            result = await session.execute(
                select(Memory).where(
                    Memory.id == memory_id,
                    Memory.tenant_id == tenant_id,
                )
            )
            old = result.scalar_one_or_none()
            if old is None:
                raise ValueError(f"Memory {memory_id} not found")

            now = datetime.now(UTC)
            old.status = "superseded"
            old.valid_until = now
            old.updated_at = now

            replacement = None
            if replacement_content:
                new_id = uuid.uuid4()
                replacement = Memory(
                    id=new_id,
                    content=replacement_content,
                    tenant_id=tenant_id,
                    source_type="reinforcement",
                    importance=old.importance,
                    importance_tier=old.importance_tier,
                    confidence=0.9,
                    trust_score=old.trust_score,
                    tags=old.tags,
                    properties=old.properties or {},
                    supersedes=memory_id,
                    last_reinforced=now,
                    reinforced_count=1,
                    created_at=now,
                    updated_at=now,
                    valid_from=now,
                )
                session.add(replacement)
                # The new row must exist before the old one points at it
                # (memories_superseded_by_fkey): setting superseded_by in the
                # same flush wrote the UPDATE first and the route answered
                # 500. Same transaction, so it still lands all or nothing.
                await session.flush()
                old.superseded_by = new_id

            # When we stopped believing it (retrieval.is_known_at). Set after the
            # replacement copied the old properties, so it does not inherit it.
            old.properties = {**(old.properties or {}), "superseded_at": now.isoformat()}
            await session.commit()
            await session.refresh(old)
            if replacement:
                await session.refresh(replacement)
        return old, replacement

    # ── Deduplication ─────────────────────────────────────────

    async def find_exact_duplicate(self, content_hash: str) -> Memory | None:
        """Find a memory with matching content hash (O(1) via index)."""
        async with async_session() as session:
            query = (
                select(Memory)
                .where(
                    Memory.tenant_id == get_current_tenant_id(),
                    Memory.content_hash == content_hash,
                    Memory.status.in_(("active", "pending")),
                )
                .limit(1)
            )
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def find_similar(
        self,
        embedding: list[float],
        threshold: float = 0.92,
        limit: int = 5,
    ) -> list[tuple[Memory, float]]:
        """Find memories above cosine similarity threshold.

        Uses pgvector's cosine distance operator and converts to
        similarity (``1 - distance``).  Only active and pending memories with
        an embedding are considered. Rejected memories are excluded.

        Returns:
            List of ``(memory, similarity_score)`` tuples ordered
            by descending similarity.
        """
        async with async_session() as session:
            # cosine distance = 1 - cosine_similarity, so similarity = 1 - distance
            distance = Memory.embedding.cosine_distance(embedding)
            query = (
                select(Memory, (1 - distance).label("similarity"))
                .where(
                    Memory.tenant_id == get_current_tenant_id(),
                    Memory.embedding.isnot(None),
                    Memory.status.in_(("active", "pending")),
                    (1 - distance) >= threshold,
                )
                .order_by(distance)
                .limit(limit)
            )
            result = await session.execute(query)
            return [(row[0], float(row[1])) for row in result.fetchall()]

    async def search_capture_events(
        self,
        query_text: str,
        limit: int = 5,
        exclude_surfaces: list[str] | None = None,
    ) -> list[tuple[CaptureEvent, float]]:
        """Full-text search over the raw capture trail.

        Extraction is lossy, and the evidence says so loudly: across several
        2026 studies, retrieving verbatim text beat retrieving LLM-extracted
        facts by 16–22 points, and fine-grained extraction collapsed multi-hop
        accuracy. We keep every original in ``capture_events``, so when the
        facts do not answer a question the sentence that produced them often
        still does.

        Lexical only. The trail has no embedding column, and adding one would
        mean embedding every shell command the system has ever seen; the thing
        it is good at — finding the exact words someone used — is what a
        tsquery does well.

        ``exclude_surfaces`` keeps the mechanical surfaces out. The ones not
        worth extracting are the ones not worth searching for an answer: a
        query about a decision should not return the shell command that was
        running at the time.

        Returns:
            ``(event, rank)`` pairs, best first.
        """
        if not query_text.strip():
            return []

        from sqlalchemy import text

        # ts_rank over an inline to_tsvector: capture_events has no generated
        # tsvector column, unlike memories. At this table's size that is a
        # sequential scan of a few thousand rows and costs single-digit
        # milliseconds; it would want a generated column and a GIN index
        # before the trail grows into the millions.
        raw_sql = text("""
            SELECT id,
                   ts_rank(to_tsvector('english', content),
                           plainto_tsquery('english', :query_text)) AS rank
            FROM capture_events
            WHERE tenant_id = :tenant_id
              AND modality = 'text'
              AND NOT (surface = ANY(:excluded))
              AND to_tsvector('english', content)
                  @@ plainto_tsquery('english', :query_text)
            ORDER BY rank DESC, created_at DESC
            LIMIT :result_limit
        """)

        async with async_session() as session:
            rows = (
                await session.execute(
                    raw_sql,
                    {
                        "query_text": query_text,
                        "tenant_id": get_current_tenant_id(),
                        "excluded": exclude_surfaces or [],
                        "result_limit": limit,
                    },
                )
            ).all()
            if not rows:
                return []

            ranks = {row.id: float(row.rank) for row in rows}
            events = (
                (
                    await session.execute(
                        select(CaptureEvent).where(CaptureEvent.id.in_(list(ranks)))
                    )
                )
                .scalars()
                .all()
            )
            return sorted(
                ((event, ranks[event.id]) for event in events),
                key=lambda pair: pair[1],
                reverse=True,
            )

    async def find_similarity_candidates(
        self,
        embedding: list[float],
        limit: int = 15,
    ) -> list[tuple[Memory, float]]:
        """Single pgvector query serving both dedup near-match and
        contradiction-check candidate lookups.

        MemoryManager._process_fact() used to issue two near-identical
        cosine-distance queries back to back (find_similar for dedup,
        then ContradictionDetector's own search_similar for contradiction
        candidates) for every new, non-exact-duplicate fact. This returns
        one ranked candidate pool (active + pending, no SQL threshold) that
        callers filter locally: dedup wants similarity >= dedup_threshold,
        contradiction-check wants status == "active".

        Returns:
            List of ``(memory, similarity_score)`` tuples ordered by
            descending similarity.
        """
        async with async_session() as session:
            distance = Memory.embedding.cosine_distance(embedding)
            query = (
                select(Memory, (1 - distance).label("similarity"))
                .where(
                    Memory.tenant_id == get_current_tenant_id(),
                    Memory.embedding.isnot(None),
                    Memory.status.in_(("active", "pending")),
                )
                .order_by(distance)
                .limit(limit)
            )
            result = await session.execute(query)
            return [(row[0], float(row[1])) for row in result.fetchall()]

    # ── Impact Scoring (Feature 5) ────────────────────────────

    async def link_recall_to_session(
        self,
        memory_id: uuid.UUID,
        session_id: uuid.UUID,
    ) -> bool:
        """Link a recalled memory to a session with role='recalled'.

        A memory already linked (e.g. created in the same session) keeps its
        existing role. Returns True when a new link was written.
        """
        return await self.link_recalls_to_session([memory_id], session_id) > 0

    async def link_recalls_to_session(
        self,
        memory_ids: list[uuid.UUID],
        session_id: uuid.UUID,
    ) -> int:
        """Batch form of :meth:`link_recall_to_session`: one round trip per recall.

        Returns the number of new links. Tenant and liveness rules are those
        of :meth:`_link_session_memories`.
        """
        return await self._link_session_memories(session_id, memory_ids, role="recalled")

    async def get_recalled_memory_ids(
        self,
        session_id: uuid.UUID,
    ) -> list[uuid.UUID]:
        """Get IDs of all memories recalled (not created) in a session.

        Scoped through the session row (2026-10-22): the association table
        has no tenant of its own, so unscoped this answered for any
        tenant's session id.
        """
        async with async_session() as session:
            stmt = (
                select(MemorySession.memory_id)
                .join(Session, Session.id == MemorySession.session_id)
                .where(
                    MemorySession.session_id == session_id,
                    MemorySession.role == "recalled",
                    Session.tenant_id == get_current_tenant_id(),
                )
            )
            result = await session.execute(stmt)
            return [row[0] for row in result.all()]
