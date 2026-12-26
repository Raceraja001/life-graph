"""Memory manager orchestrating ingestion with contradiction handling (T-027).

Full ingestion pipeline:
  1. Extract facts from text (via ExtractionPipeline)
  2. Score importance for each fact
  3. Generate embeddings (placeholder for sentence-transformers)
  4. Check for contradictions
  5. Handle contradictions: queue a contradiction approval; supersede at
     once only for an already-active memory, else when the owner approves
  6. Store memories
  7. Return stored memories

Also manages supersession chains for belief evolution tracking.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import re
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from life_graph.config import settings
from life_graph.core.evidence import UNKNOWN_SOURCE
from life_graph.core.said_at import said_at
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.db import Memory
from life_graph.models.schemas import MemoryCreate, MemoryUpdate
from life_graph.services.contradiction import (
    differs_by_negation,
    differs_in_detail,
    differs_in_scope,
)
from life_graph.services.memory import supersession, typed_links, world_time

if TYPE_CHECKING:
    from life_graph.extraction.pipeline import ExtractionPipeline
    from life_graph.extraction.rules import ExtractedFact
    from life_graph.scoring.importance import ImportanceTagger
    from life_graph.services.contradiction import Contradiction, ContradictionDetector
    from life_graph.storage.postgres import PostgresMemoryStore

logger = logging.getLogger(__name__)


async def _link_said_together(memories: list[Memory]) -> None:
    """Facts from one message are linked (services/memory/associations.py).

    A repeat of something the owner rejected comes back as that memory; it stays out.
    """
    memories = [m for m in memories if getattr(m, "status", None) != "rejected"]
    tenant = next(
        (t for m in memories if isinstance(t := getattr(m, "tenant_id", None), str)), None
    )
    if tenant and len(memories) > 1:
        from life_graph.services.memory import associations

        await associations.said_together(tenant, [m.id for m in memories])


#: Ids of the memories ``_process_fact`` stored new during one message, while
#: ``_MessageLinks`` collects them (only with ingest_typed_links on). A context
#: variable, so two messages saved at once never share it.
_new_this_message: ContextVar[set[Any] | None] = ContextVar(
    "memory_manager_new_this_message", default=None
)


class _MessageLinks:
    """Typed links between the facts of one message (services/memory/typed_links.py).

    Collects each fact with the memory it became, and which memories this
    message stored new: a fact that matched an existing memory is never linked.
    ``start()`` gives None with ingest_typed_links off, and nothing changes.
    """

    def __init__(self) -> None:
        self.stored: list[tuple[ExtractedFact, Memory]] = []
        self.new_ids: set[Any] = set()
        self._token = _new_this_message.set(self.new_ids)

    @classmethod
    def start(cls) -> _MessageLinks | None:
        return cls() if settings.ingest_typed_links else None

    def saw(self, fact: ExtractedFact, memory: Memory) -> None:
        self.stored.append((fact, memory))

    def stop(self) -> None:
        _new_this_message.reset(self._token)

    async def write(self) -> None:
        """Write the links, as the current tenant. Best-effort, like the said-together links."""
        try:
            tenant_id = get_current_tenant_id()
        except RuntimeError:
            return
        await typed_links.link_message(tenant_id, self.stored, self.new_ids)


class MemoryManager:
    """Orchestrates memory ingestion, contradiction resolution, and supersession.

    This is the primary high-level interface for storing new information.
    It coordinates extraction, scoring, embedding, contradiction detection,
    and persistence into a single ``ingest()`` call.

    Usage::

        manager = MemoryManager(store, extractor, tagger, detector)
        memories = await manager.ingest(
            "I prefer PostgreSQL over MongoDB for everything",
            context={"project": "life_graph"},
        )
    """

    def __init__(
        self,
        store: PostgresMemoryStore,
        extractor: ExtractionPipeline,
        tagger: ImportanceTagger,
        contradiction_detector: ContradictionDetector,
    ) -> None:
        self._store = store
        self._extractor = extractor
        self._tagger = tagger
        self._contradiction_detector = contradiction_detector

    @property
    def store(self) -> PostgresMemoryStore:
        """The underlying memory store — for callers that need a raw-persist
        fallback (e.g. when ``ingest()`` extracts no facts and the caller
        wants to save the original text as-is rather than lose it)."""
        return self._store

    async def ingest(
        self,
        text: str,
        context: dict[str, Any] | None = None,
        source: str | None = None,
        skip_dedup: bool = False,
        trust_tier: str | None = None,
        capture: bool = False,
    ) -> list[Memory]:
        """Full ingestion pipeline for new text.

        Steps:
            1. Extract facts from text
            2. Score importance for each fact
            3. Generate embeddings (placeholder)
            4. Check for contradictions against existing memories
            5. Auto-resolve contradictions where possible
            6. Store new memories
            7. Return list of stored Memory objects

        Args:
            text: Raw input text to process.
            context: Optional context dict (project, module, etc.).
            source: Source identifier (e.g. 'chat', 'git', 'manual').
            capture: True when *text* is a genuine user capture (voice,
                image, document, or manually-typed memory). Passed through
                to the extractor so the LLM can be used as the primary
                extractor instead of the rules/nlp tiers.

        Returns:
            List of stored Memory ORM objects.
        """
        if not text.strip():
            return []

        # Step 1: Extract facts
        extraction_result = await self._extractor.extract(text, capture=capture)
        facts = extraction_result.facts

        if not facts:
            logger.debug("No facts extracted from text: %s", text[:80])
            return []

        logger.info("Extracted %d facts from input text", len(facts))

        from life_graph.config import settings

        # Cheap exact-hash check up front, in parallel — safe because the
        # extraction pipeline already dedups facts against each other within
        # this batch (pipeline.py's _deduplicate), so no two facts here share
        # normalised content. This lets us skip the expensive embedding call
        # entirely for facts that turn out to be exact duplicates of memories
        # we already have.
        exact_matches: list[Memory | None] = [None] * len(facts)
        if settings.dedup_enabled and not skip_dedup:
            content_hashes = [
                hashlib.sha256(fact.content.strip().lower().encode()).hexdigest() for fact in facts
            ]
            exact_matches = list(
                await asyncio.gather(*(self._store.find_exact_duplicate(h) for h in content_hashes))
            )

        # Steps 2-6: Process each non-duplicate fact. Embeddings are independent
        # per fact, so generate them all concurrently up front (this is the
        # expensive network call); dedup/contradiction/store must stay
        # sequential per fact since sibling facts from the same input can be
        # near-duplicates of each other.
        pending = [i for i, m in enumerate(exact_matches) if m is None]
        embeddings: list[list[float] | None] = [None] * len(facts)
        if pending:
            computed = await asyncio.gather(
                *(self._generate_embedding(facts[i].content) for i in pending)
            )
            for i, emb in zip(pending, computed, strict=False):
                embeddings[i] = emb

        stored_memories: list[Memory] = []
        typed = _MessageLinks.start()
        try:
            for fact, embedding, existing in zip(facts, embeddings, exact_matches, strict=False):
                if existing is not None:
                    stored_memories.append(await self._reuse_exact_duplicate(existing))
                    continue
                memory = await self._process_fact(
                    fact, context, source, skip_dedup, trust_tier, embedding=embedding
                )
                if memory:
                    stored_memories.append(memory)
                    if typed:
                        typed.saw(fact, memory)
        finally:
            if typed:
                typed.stop()

        logger.info("Ingested %d memories from %d facts", len(stored_memories), len(facts))
        await _link_said_together(stored_memories)
        if typed:
            await typed.write()
        return stored_memories

    async def store_facts(
        self,
        facts: list[ExtractedFact],
        context: dict[str, Any] | None = None,
        source: str | None = None,
        trust_tier: str | None = None,
    ) -> list[Memory]:
        """Persist already-extracted facts through the store-side path (embed,
        dedup, score, pending) — bypassing the note-tuned extraction tiers.

        Used by transcript distillation and the capture spine, both of which
        extract their own facts.

        Args:
            facts: Already-extracted facts to persist.
            context: Extra properties merged onto every stored memory.
            source: ``source_type`` recorded on every stored memory.
            trust_tier: Provenance of these facts, decided server-side by the
                caller (e.g. ``classify_surface()`` on a capture surface). It is
                recorded on each memory so untrusted content can be fenced or
                withheld from acting agents later. ``None`` leaves the store's
                default ("verified", i.e. system-produced).

        Returns:
            The memories actually stored (duplicates dropped by dedup are not
            included).
        """
        embeddings = await asyncio.gather(
            *(self._generate_embedding(fact.content) for fact in facts)
        )

        stored: list[Memory] = []
        typed = _MessageLinks.start()
        try:
            for fact, embedding in zip(facts, embeddings, strict=False):
                memory = await self._process_fact(
                    fact,
                    context,
                    source,
                    skip_dedup=False,
                    trust_tier=trust_tier,
                    embedding=embedding,
                )
                if memory:
                    stored.append(memory)
                    if typed:
                        typed.saw(fact, memory)
        finally:
            if typed:
                typed.stop()
        await _link_said_together(stored)
        if typed:
            await typed.write()
        return stored

    async def supersede(
        self,
        old_memory_id: str,
        new_memory_id: str,
        reason: str,
        *,
        world_change: bool = False,
    ) -> None:
        """Mark an old memory as superseded by a new one.

        Creates a bidirectional supersession chain:
            - Old memory: status='superseded', superseded_by=new_id, and
              ``properties.superseded_at`` = now (UTC ISO): when we stopped
              believing it, which retrieval's transaction-time check reads
              (services/memory/retrieval.py is_known_at)
            - New memory: supersedes=old_id

        Both memories are preserved in history for audit trail. The writes are
        services/memory/supersession.py ``apply``, in one transaction with both
        rows locked. Any old status is replaced, as before (the targets were
        active when found). Both rows must be this tenant's. ``world_change``
        (only the high tier, flag ``ingest_supersession_tiers``) also ends the
        old fact's world time at the new one's known start (supersession.apply).

        Args:
            old_memory_id: UUID string of the memory being superseded.
            new_memory_id: UUID string of the replacing memory.
            reason: Human-readable reason for the supersession.

        Raises:
            ValueError: If the old memory is not this tenant's (as before).
        """
        from life_graph.storage.database import async_session

        tenant_id = get_current_tenant_id()
        async with async_session() as session:
            old, new = await supersession.load(
                session, tenant_id, old_memory_id, new_memory_id, lock=True
            )
            if old is None:
                raise ValueError(f"Memory {old_memory_id} not found")
            if not supersession.apply(
                tenant_id, old, new, why=reason, old_statuses=None, world_change=world_change
            ):
                logger.warning(
                    "Supersede %s → %s refused: the new memory is not this tenant's",
                    old_memory_id[:8],
                    new_memory_id[:8],
                )
                return
            await supersession.mirror_decisions(session, tenant_id, old, new)
            await session.commit()

        logger.info(
            "Superseded memory %s → %s (reason: %s)",
            old_memory_id[:8],
            new_memory_id[:8],
            reason,
        )

    async def _older_and_newer(
        self, targets: list[tuple[str, str]], said: datetime
    ) -> tuple[list[tuple[str, str]], list[str]]:
        """The supersede *targets* said before *said* (still replaced) and the ids
        of those said after it (kept: a late old value is their history)."""
        older: list[tuple[str, str]] = []
        newer: list[str] = []
        for old_id, reason in targets:
            row = await self._store.retrieve(uuid.UUID(str(old_id)))
            at = getattr(row, "created_at", None)
            if at is not None and at.tzinfo is None:
                at = at.replace(tzinfo=UTC)
            if at is not None and at > said:
                newer.append(str(old_id))
            else:
                older.append((old_id, reason))
        return older, newer

    async def _as_said(self, stored: Memory, said: datetime, *, history_of: str | None) -> None:
        """Date *stored* when it was said; with *history_of*, it is already
        replaced by that newer memory (superseded, as any replaced value is).

        ``valid_from`` moves with ``created_at`` unless the row already has an
        earlier world time of its own (a rule start from
        services/memory/world_time.py, anchored at *said*, so never later).
        A ``valid_from`` at or after *said* is only the arrival time; left there, it would sit later than the recorded
        time and the snapshot would read it as a real world time
        (snapshot.world_time_known). Moved to *said*, it equals the recorded
        time again, which is how "no world time" is spelled.

        With ``ingest_supersession_tiers`` on, a replaced late value also gets
        the newer memory's known world start as its ``valid_until`` (marked
        ``valid_until_by = "supersession"``, so an undo clears it), the same
        rule as supersession.apply: a correction or an unknown start ends
        nothing.
        """
        from sqlalchemy import update

        from life_graph.storage.database import async_session

        values: dict[str, Any] = {"created_at": said, "updated_at": said, "last_accessed": said}
        valid_from = getattr(stored, "valid_from", None)
        if valid_from is not None and valid_from.tzinfo is None:
            valid_from = valid_from.replace(tzinfo=UTC)
        if valid_from is None or valid_from >= said:
            values["valid_from"] = said
        if history_of:
            values |= {
                "status": "superseded",
                "superseded_by": uuid.UUID(history_of),
                # Replaced as of now, like every supersede (retrieval.is_known_at).
                "properties": {
                    **(stored.properties or {}),
                    "superseded_at": datetime.now(UTC).isoformat(),
                },
            }
            if settings.ingest_supersession_tiers:
                newer = await self._store.retrieve(uuid.UUID(history_of))
                end = supersession.world_end(
                    stored, newer, old_valid_from=values.get("valid_from", valid_from)
                )
                if end is not None:
                    values["valid_until"] = end
                    values["properties"] = {
                        **values["properties"],
                        "valid_until_by": supersession.VALID_UNTIL_BY,
                    }
        async with async_session() as session:
            await session.execute(
                update(Memory)
                .where(Memory.id == stored.id)
                .where(Memory.tenant_id == get_current_tenant_id())
                .values(**values)
            )
            await session.commit()
        for key, value in values.items():
            setattr(stored, key, value)

    async def generate_embedding(self, text: str) -> list[float] | None:
        """Public wrapper for embedding generation (used by fallback persistence paths)."""
        return await self._generate_embedding(text)

    # ── Internal Helpers ──────────────────────────────────────

    async def _reuse_exact_duplicate(self, existing: Memory) -> Memory:
        """Touch and return an existing memory found via exact-hash dedup."""
        logger.info("Dedup: exact match found for memory %s", existing.id)
        await self._store.touch(existing.id)
        return existing

    async def _process_fact(
        self,
        fact: ExtractedFact,
        context: dict[str, Any] | None,
        source: str | None,
        skip_dedup: bool = False,
        trust_tier: str | None = None,
        embedding: list[float] | None = None,
    ) -> Memory | None:
        """Process a single extracted fact through scoring, embedding, and storage.

        Args:
            embedding: Precomputed embedding for ``fact.content``, when the
                caller already generated it (e.g. batched across facts in
                ``ingest()``). If not provided, it's generated here.

        Returns:
            Stored Memory object, or None if the fact was a duplicate.
        """
        # Step 2: Score importance
        importance, tier = self._tagger.score(fact.content, context)

        # Step 3: Generate embedding (placeholder), unless already provided
        if embedding is None:
            embedding = await self._generate_embedding(fact.content)

        # Step 3b: Deduplication check
        content_hash = hashlib.sha256(
            fact.content.strip().lower().encode(),
        ).hexdigest()

        from life_graph.config import settings

        if settings.dedup_enabled and not skip_dedup:
            # Exact match (cheap, always runs first)
            existing = await self._store.find_exact_duplicate(content_hash)
            if existing:
                return await self._reuse_exact_duplicate(existing)

        # Shared candidate pool for near-match dedup below and the
        # contradiction check in Step 4 — one pgvector query instead of two
        # (find_similar + ContradictionDetector's own search_similar), since
        # both were querying the same table/tenant/embedding back to back.
        candidates: list[tuple[Memory, float]] = []
        if embedding:
            candidates = await self._store.find_similarity_candidates(embedding)

        # Near-match dedup — only when an embedding produced candidates,
        # i.e. no exact hash match short-circuited above.
        if settings.dedup_enabled and not skip_dedup and candidates:
            # A negation barely moves the embedding, so "I don't use X" can
            # score as a near-duplicate of "I use X" and used to be merged
            # into it, losing the "not" (review 2026-10-22). Such a pair goes
            # to the contradiction check below instead. So does a pair that
            # names different values ("3 May" / "4 May", "Priya" / "Maha"):
            # merging kept one and dropped the other (Stage 0, 2026-11-25).
            # And so does a pair scoped to different projects or modules:
            # both can be true at once (2026-11-25).
            similar = [
                (m, s)
                for m, s in candidates
                if s >= settings.dedup_threshold
                and not differs_by_negation(fact.content, m.content)
                and not differs_in_detail(fact.content, m.content)
                and not differs_in_scope(context, m.properties)
            ][:5]
            if similar:
                existing_memory, score = similar[0]  # highest similarity
                logger.info(
                    "Dedup: near-match (%.2f) found, merging with %s",
                    score,
                    existing_memory.id,
                )

                # Merge: higher importance wins, union tags, merge properties
                merged_importance = max(
                    existing_memory.importance,
                    importance or 0.5,
                )
                merged_tags = list(
                    set(
                        (existing_memory.tags or []) + _infer_tags(fact, tier),
                    )
                )

                new_props: dict[str, Any] = {}
                if context:
                    new_props.update(context)
                new_props["fact_type"] = fact.fact_type
                new_props["extraction_confidence"] = fact.confidence
                if fact.entities:
                    new_props["entities"] = fact.entities
                # The existing memory's own provenance (its capture, source,
                # entities) stays; the new observation only fills keys it does
                # not have. Its words are kept too, so a merge loses no text.
                existing_props = existing_memory.properties or {}
                merged_props = {**new_props, **existing_props}
                observed = list(existing_props.get("merged_observations") or [])
                observed.append(
                    {
                        "content": fact.content,
                        "at": datetime.now(UTC).isoformat(),
                        "similarity": round(float(score), 4),
                        **{
                            k: context[k]
                            for k in ("source", "capture_event_id", "session_id")
                            if context and k in context
                        },
                    }
                )
                merged_props["merged_observations"] = observed[-20:]

                update = MemoryUpdate(
                    importance=merged_importance,
                    tags=merged_tags,
                    properties=merged_props,
                )
                updated = await self._store.update(existing_memory.id, update)
                await self._store.touch(existing_memory.id)
                return updated

        # Step 3c: a report writer's fact must be new, also compared with what
        # the owner already rejected (services/memory/novelty.py).
        if settings.dedup_enabled and not skip_dedup:
            from life_graph.services.memory import novelty  # it needs runtime, which needs us

            repeated = await novelty.find_repeat(fact.content, source, trust_tier, embedding)
            if repeated is not None:
                return repeated

        # Step 4: Check for contradictions, derived from the same candidate
        # pool fetched above (active memories only — candidates also include
        # "pending", which is dedup-only).
        contradictions: list[Contradiction] = []
        # candidates is only ever filled when an embedding exists (above); the
        # `embedding is not None` just carries that to the type checker.
        if candidates and embedding is not None:
            active_candidates = [m for m, _ in candidates if m.status == "active"][:10]
            contradictions = await self._contradiction_detector.check_candidates(
                fact.content,
                active_candidates,
                embedding,
                new_properties=context or {},
            )

        # Step 5: Handle contradictions
        auto_supersede_targets = self._resolve_contradictions(contradictions)

        # Step 5a: a family slot filed under the name the person is known by
        # (services/entities.py, migration 057), so family.maha.birthday
        # replaces family.mahalakshmi.birthday. New names are learned after
        # the memory is stored, and only when it is active (_learn_names).
        await self._file_slot(fact)

        # Step 6: Store the new memory
        properties: dict[str, Any] = {}
        if context:
            properties.update(context)
        properties["fact_type"] = fact.fact_type
        properties["extraction_confidence"] = fact.confidence
        if fact.entities:
            properties["entities"] = fact.entities
        if fact.changes_over_time:
            properties["changes_over_time"] = True
        # Meaning the sentence alone may lose (extraction/rules.py ExtractedFact).
        # Stored only when it differs from the plain reading.
        if fact.subject and fact.subject != "owner":
            properties["subject"] = fact.subject
        if fact.polarity == "negate":
            properties["polarity"] = "negate"
        if fact.certainty == "hedged":
            properties["certainty"] = "hedged"
        if fact.reason:
            properties["reason"] = fact.reason
        if fact.correction:
            properties["correction"] = True
        if fact.slot:
            properties["slot"] = fact.slot
        if fact.trace_id:
            # How the user resolves this memory is the self-improvement label
            # for that extraction call (self_improving/suite_builder.py).
            properties["extraction_trace_id"] = fact.trace_id
            properties["extraction_fact_index"] = fact.trace_index

        # Add contradiction info if any
        if contradictions:
            properties["contradictions"] = [
                {
                    "existing_id": c.existing_memory_id,
                    "conflict_type": c.conflict_type,
                    "resolution": c.resolution,
                    "reason": c.reason,
                }
                for c in contradictions
            ]

        # Only a clash that would retire an active memory: a "scope" one keeps both.
        # The same slot already filled by an active memory (core/slots.py): an
        # exact clash. Your firm statement of a new value is not held back by it —
        # the old value is replaced (undoably) — while any other clash still is.
        same_slot = await self._same_slot_active(fact.slot) if fact.slot else []
        if fact.slot and settings.ingest_supersession_tiers and settings.ingest_slot_pairing:
            # The same attribute filed under another key by the model on another
            # day (money.budget, then work.salary): also a same-slot pair.
            same_slot += supersession.slot_pairs(
                content=fact.content,
                slot=fact.slot,
                subject=fact.subject,
                context=context,
                candidates=candidates,
                taken={old for old, _ in same_slot},
            )
        slot_ids = {old for old, _ in same_slot}
        other_clashes = [t for t in auto_supersede_targets if str(t[0]) not in slot_ids]
        tiers_on = settings.ingest_supersession_tiers
        if tiers_on:
            # ADR §5.2 S2: a detector hit is a change only for the same subject.
            props_of = {str(m.id): getattr(m, "properties", None) for m, _ in candidates}
            other_clashes = [
                t
                for t in other_clashes
                if supersession.same_subject(fact.subject, props_of.get(str(t[0])))
            ]
        auto_supersede_targets = other_clashes + same_slot
        # Said earlier than it arrived (core/said_at.py): what it clashes with
        # may be newer, and an old value never replaces a newer one.
        said = said_at.get()
        newer: list[str] = []
        if said and auto_supersede_targets:
            auto_supersede_targets, newer = await self._older_and_newer(
                auto_supersede_targets, said
            )
            other_clashes = [t for t in other_clashes if t in auto_supersede_targets]
        # When it started being true, from its own words (ADR m8-ingestion
        # §5.1; services/memory/world_time.py). None is unknown: no valid_from
        # is passed, so it stays the recorded time. With ingest_world_time off
        # it is always None.
        started = world_time.for_fact(fact, properties)
        if started is not None:
            world_time.record(properties, started)
        # When it stops being true ("until 20 November", "March varaikum"),
        # from its own words, with ingest_world_end on: the extractor's own
        # valid_until is then kept only when a rule agrees. Off, the
        # extractor's valid_until is stored as before.
        ended = world_time.end_for_fact(fact, properties, started)
        if ended is not None:
            world_time.record_end(properties, ended)
        valid_until = (
            (ended.end if ended is not None else None)
            if world_time.end_enabled()
            else _end_of_day(fact.valid_until)
        )
        kept_because = _auto_approved(fact, trust_tier, contradicts=bool(other_clashes))
        active_now = kept_because is not None
        if kept_because:
            # Which rule let it skip review, so a wrong one can be traced.
            properties["auto_kept"] = kept_because

        memory_create = MemoryCreate(
            content=fact.content,
            reasoning=fact.source_text or None,
            tags=_infer_tags(fact, tier),
            properties=properties,
            importance=importance,
            source_type=source or UNKNOWN_SOURCE,
        )

        stored = await self._store.store(
            memory_create,
            embedding=embedding,
            trust_tier=trust_tier,
            status="active" if active_now else "pending",
            # Provenance: which tier produced this fact, how sure it was, and
            # which capture event it came from (the capture spine puts that id
            # in context/properties).
            extraction_tier=fact.tier or None,
            extraction_confidence=fact.confidence,
            capture_event_id=properties.get("capture_event_id"),
            # The tier scored in Step 2 belongs on the row, not only in the
            # tags: decay exempts importance_tier='critical', and without this
            # every new memory was stored 'normal' (code review, 2026-10-22).
            importance_tier=tier,
            valid_until=valid_until,
            **world_time.store_kwargs(started),
        )
        if (new_this_message := _new_this_message.get()) is not None:
            new_this_message.add(stored.id)  # stored new: may take typed links

        # A late capture is dated when it was said. A rule start is never
        # later than that (it is anchored there), so _as_said keeps it.
        if said:
            await self._as_said(stored, said, history_of=newer[0] if newer else None)

        # Other names for the same person, from an active memory's own words.
        await self._learn_names(fact, trust_tier, stored, active=active_now and not newer)

        # The people, projects and things it mentions (services/entities.py).
        # Best-effort: a failed link never costs the memory.
        if fact.entities:
            try:
                from life_graph.services import entities

                await entities.link(stored.tenant_id, stored.id, fact.entities)
            except Exception:
                logger.warning("Entity linking failed for memory %s", stored.id, exc_info=True)

        # Step 5b: Queue a contradiction approval for each supersede target.
        # Only a memory that is already active (the owner's explicit "remember
        # this") supersedes at once, undoable by rejecting the approval. A
        # pending memory supersedes nothing yet: the supersede is applied when
        # the owner approves the new memory or the approval
        # (ApprovalService.on_memory_approved / _apply_contradiction). Until
        # 2026-10-22 it was applied here for pending memories too, so an
        # unreviewed extraction could retire an active memory, and rejecting
        # the new memory never brought the old one back.
        if tiers_on:
            await self._supersede_by_tier(
                fact,
                trust_tier,
                stored,
                auto_supersede_targets,
                slot_ids=slot_ids,
                active_now=active_now,
                candidates=candidates,
                context=context,
                said=said,
                found={c.existing_memory_id for c in contradictions},
            )
        else:
            for old_id, reason in auto_supersede_targets:
                if active_now:
                    await self.supersede(old_id, str(stored.id), reason)
                await self._queue_contradiction_approval(
                    old_id, str(stored.id), reason, applied=active_now
                )
        if active_now and (fact.slot or auto_supersede_targets):
            # The owner's form changed: rebuild the always-loaded card on next use.
            from life_graph.services import profile_card

            if tenant := getattr(stored, "tenant_id", None):
                profile_card.invalidate(tenant)

        return stored

    async def _supersede_by_tier(
        self,
        fact: ExtractedFact,
        trust_tier: str | None,
        stored: Memory,
        targets: list[tuple[str, str]],
        *,
        slot_ids: set[str],
        active_now: bool,
        candidates: list[tuple[Memory, float]],
        context: dict[str, Any] | None,
        said: datetime | None,
        found: set[str],
    ) -> None:
        """ADR M8 §5.2 confidence tiers (flag ``ingest_supersession_tiers``).

        - High: a same-slot change in the owner's own firm words at confidence
          0.9 or more (supersession.slot_tier). Applied at once, ending the old
          fact's world time on a real world change, with an ``applied: true``
          approval: one tap undoes it.
        - Medium: a detector hit, or a same-slot change that is not high.
          Nothing changes; an ``applied: false`` approval waits for the owner.
        - Low: a possible update (supersession.possible_updates). A review
          item only, at most 5 a day (supersession.file_possible_update).
        - Outside text makes no low item, and never reaches high.
        """
        new_id = str(stored.id)
        for old_id, reason in targets:
            tier = "medium"
            if str(old_id) in slot_ids:
                tier = supersession.slot_tier(
                    new_active=active_now,
                    trust_tier=trust_tier,
                    confidence=fact.confidence,
                    polarity=fact.polarity,
                    certainty=fact.certainty,
                )
            if tier == "high":
                await self.supersede(old_id, new_id, reason, world_change=True)
            await self._queue_contradiction_approval(
                old_id, new_id, reason, applied=tier == "high", confidence=tier
            )
        low = supersession.possible_updates(
            content=fact.content,
            subject=fact.subject,
            changes_over_time=fact.changes_over_time,
            slot=fact.slot,
            trust_tier=trust_tier,
            context=context,
            candidates=candidates,
            taken={str(t[0]) for t in targets} | slot_ids | found,
            low=settings.contradiction_similarity_threshold,
            high=settings.dedup_threshold,
        )
        if said and low:
            # An old value never replaces a newer one, not even as a suggestion.
            low, _ = await self._older_and_newer(low, said)
        for old_id, reason in low:
            await supersession.file_possible_update(get_current_tenant_id(), old_id, new_id, reason)

    async def _queue_contradiction_approval(
        self,
        old_id: str,
        new_id: str,
        reason: str,
        *,
        applied: bool = True,
        confidence: str | None = None,
    ) -> None:
        """Record a supersede as a contradiction approval.

        ``applied`` says whether the supersede already happened (approve
        confirms, reject undoes) or is only suspected (approve applies it,
        reject leaves the old memory as it is). ``confidence`` (the ADR §5.2
        tier, only with ``ingest_supersession_tiers`` on) goes in the payload.

        Additive and non-blocking: any failure here is logged, never raised,
        so contradiction handling can't break ingestion.
        """
        from sqlalchemy import select

        from life_graph.core.tenant import get_current_tenant_id
        from life_graph.models.db import Approval
        from life_graph.storage.database import async_session

        try:
            tenant_id = get_current_tenant_id()
            ref = f"{old_id}|{new_id}"
            async with async_session() as session:
                exists = (
                    await session.execute(
                        select(Approval.id).where(
                            Approval.tenant_id == tenant_id,
                            Approval.source == "judgment",
                            Approval.source_ref == ref,
                        )
                    )
                ).first()
                if exists:
                    return
                session.add(
                    Approval(
                        tenant_id=tenant_id,
                        kind="contradiction",
                        source="judgment",
                        source_ref=ref,
                        title=(
                            "Review a resolved contradiction"
                            if applied
                            else "Review a suspected contradiction"
                        ),
                        detail=reason,
                        payload={
                            "memory_id_old": str(old_id),
                            "memory_id_new": str(new_id),
                            "applied": applied,
                            **({"confidence": confidence} if confidence else {}),
                        },
                    )
                )
                await session.commit()
        except Exception:
            logger.warning(
                "Failed to queue contradiction approval for %s→%s",
                str(old_id)[:8],
                str(new_id)[:8],
                exc_info=True,
            )

    async def _file_slot(self, fact: ExtractedFact) -> None:
        """File *fact*'s family slot under the name its person is known by.
        Best-effort: a failure keeps the slot as extracted."""
        if not fact.slot:
            return
        from life_graph.services import entities

        try:
            fact.slot = await entities.canonical_slot(get_current_tenant_id(), fact.slot)
        except Exception:  # noqa: BLE001
            logger.warning("Filing a slot under the known name failed", exc_info=True)

    async def _learn_names(
        self, fact: ExtractedFact, trust_tier: str | None, stored: Memory, *, active: bool
    ) -> None:
        """Learn aliases and roles from *fact*, once it is stored.

        Only an ACTIVE memory in the owner's own firm words teaches names:
        outside text (MCP/API), hedged or negated facts and memories waiting
        for review teach nothing, so a rejected memory never leaves a link
        behind ("Maha is not my wife" must not link anyone). Only the fact's
        own sentence is read, never its source message: the extractor's
        source_text is the whole message, and "I think Ravi is short for
        Ravindran, not sure. My wife Priya teaches at DAV." stored the firm
        Priya fact but taught the hedged Ravi alias (review of PR #205).

        Best-effort: a failure costs the alias, never the memory."""
        if not (
            active
            and trust_tier == "self"
            and fact.polarity != "negate"
            and fact.certainty != "hedged"
            and fact.content
            and not HEDGED.search(fact.content)
        ):
            return
        from life_graph.services import entities

        try:
            tenant_id = get_current_tenant_id()
            counts = await entities.learn_aliases(tenant_id, fact.content, evidence=fact.content)
            if fact.slot and counts.get("linked"):
                # A name this very fact taught: file its own slot under the known name.
                filed = await entities.canonical_slot(tenant_id, fact.slot)
                if filed != fact.slot:
                    fact.slot = filed
                    props = {**(stored.properties or {}), "slot": filed}
                    await self._store.update(stored.id, MemoryUpdate(properties=props))
                    stored.properties = props
        except Exception:  # noqa: BLE001
            logger.warning("Name learning failed for a fact", exc_info=True)

    async def _same_slot_active(self, slot: str) -> list[tuple[str, str]]:
        """Active memories of this tenant that fill *slot*: (id, reason) to supersede.

        Also a row whose stored slot is an older spelling of the same field
        (``hobbies.cricket_day`` for ``hobbies.cricket.day``, ``family.maha.age``
        for ``family.mahalakshmi.age``): it is read again through today's rules
        (core/slots.py, entities.canonical_slot), so no data migration is needed."""
        from sqlalchemy import or_, select

        from life_graph.core import slots
        from life_graph.services import entities
        from life_graph.storage.database import async_session

        slot_of = Memory.properties["slot"].astext
        topic = slots.topic_of(slot)
        try:
            tenant_id = get_current_tenant_id()
            async with async_session() as session:
                rows = (
                    await session.execute(
                        select(Memory.id, Memory.content, Memory.properties)
                        .where(
                            Memory.tenant_id == tenant_id,
                            Memory.status == "active",
                            or_(slot_of == slot, slot_of.like(f"{topic}.%")),
                        )
                        .limit(300)
                    )
                ).all()
            same = []
            for mid, content, props in rows:
                stored = (props or {}).get("slot")
                if stored != slot:
                    again = slots.normalise(
                        stored,
                        subject=(props or {}).get("subject") or "owner",
                        content=content or "",
                    )
                    if again and topic == "family":
                        again = await entities.canonical_slot(tenant_id, again)
                    if again != slot:
                        continue
                same.append((mid, content))
        except Exception:  # noqa: BLE001 — a failed lookup costs the replacement, never the memory
            logger.warning("Same-slot lookup failed for %s", slot, exc_info=True)
            return []
        return [
            (str(i), f"New value for {slot} (was: {' '.join((c or '').split())[:120]})")
            for i, c in same
        ]

    def _resolve_contradictions(
        self,
        contradictions: list[Contradiction],
    ) -> list[tuple[str, str]]:
        """Determine which contradictions are supersede candidates.

        Returns:
            List of (old_memory_id, reason) tuples for memories to supersede
            (at once or on approval — see _process_fact Step 5b).
        """
        supersede_targets: list[tuple[str, str]] = []

        for contradiction in contradictions:
            if contradiction.resolution == "supersede":
                supersede_targets.append(
                    (
                        contradiction.existing_memory_id,
                        contradiction.reason,
                    )
                )
                logger.info(
                    "Supersede candidate %s: %s",
                    contradiction.existing_memory_id[:8],
                    contradiction.reason,
                )
            elif contradiction.resolution == "scope":
                logger.info(
                    "Scope-based contradiction: both valid — %s",
                    contradiction.reason,
                )

        return supersede_targets

    async def _generate_embedding(self, text: str) -> list[float] | None:
        """Generate an embedding vector for the given text.

        Uses LM Studio (local) when configured, otherwise falls back
        to sentence-transformers.

        Args:
            text: Text to embed.

        Returns:
            Embedding vector or None if generation fails.
        """
        from life_graph.config import settings

        if settings.use_local_llm:
            try:
                from life_graph.services.llm.client import LMStudioClient

                if not hasattr(self, "_lm_client"):
                    self._lm_client = LMStudioClient()

                vector = await self._lm_client.embed(text)
                return vector if vector else None
            except Exception as exc:  # fail-open: no vector; the caller carries on without one
                logger.warning("LM Studio embedding failed: %s", exc)
                return None

        try:
            from sentence_transformers import SentenceTransformer

            from life_graph.config import settings

            # Lazy-load the configured model (cached after first call)
            if not hasattr(self, "_embed_model"):
                self._embed_model = SentenceTransformer(settings.embedding_model)

            encoded: list[float] = self._embed_model.encode(text).tolist()
            return encoded
        except ImportError:
            logger.debug("sentence-transformers not available, skipping embedding")
            return None
        except Exception as exc:  # fail-open: no vector; the caller carries on without one
            logger.warning("Embedding generation failed: %s", exc)
            return None


def _end_of_day(day: str | None) -> datetime | None:
    """End of *day* (YYYY-MM-DD) in the owner's timezone, as an aware datetime, or None.

    A fact "true until Friday" is still true all of Friday.
    """
    if not day:
        return None
    from datetime import date, datetime, time

    from life_graph.connectors.tools import user_tz

    try:
        return datetime.combine(date.fromisoformat(day), time.max, tzinfo=user_tz())
    except ValueError:
        return None


#: How sure the extractor must be that the owner asked to remember it.
AUTO_APPROVE_MIN_CONFIDENCE = 0.8
#: How sure it must be of a firm fact the owner stated without asking.
AUTO_KEEP_MIN_CONFIDENCE = 0.9
#: What the owner states firmly. Not ``intention``: plans change, and those
#: wait for the owner's Keep or Drop in the Memory check (services/memory/check.py).
AUTO_KEEP_TYPES = frozenset({"fact", "preference", "anti_preference", "decision"})
#: Wording of a thought in progress, not a settled fact: "is considering…",
#: "for now". On 2026-10-28 "The owner prefers using existing tools like Dify"
#: came from exploring options, and the owner chose the opposite an hour later.
HEDGED = re.compile(
    r"\b(consider(s|ed|ing)?|explor(e|es|ed|ing)|thinking (about|of)|might|maybe|perhaps|"
    r"possibl[ey]|potential(ly)?|wonder(s|ed|ing)?|whether|not sure|unsure|for now|"
    r"for the time being)\b",
    re.IGNORECASE,
)


def _auto_approved(
    fact: ExtractedFact, trust_tier: str | None, *, contradicts: bool = False
) -> str | None:
    """Why a new memory skips the review queue, or None when it waits for review.

    Only what the owner said in their own words (trust tier ``self``):

    - ``explicit_save``: what they asked to be remembered;
    - ``firm_owner_fact``: a fact, preference or decision they stated plainly,
      with no hedge and no clash with an active memory. A clash is the owner's
      call: keeping the new one would retire the old one.

    Everything else waits for the owner's Keep or Drop. On 2026-10-22 the
    queue jammed at 3,668 when every memory waited; five days after the
    2026-10-23 fresh start only day summaries were active, with lasting facts
    ("prefers local HTML files") left pending.
    """
    if trust_tier != "self":
        return None
    # "Maybe…" is never kept unreviewed, whatever the wording (the HEDGED regex
    # below misses "not sure if" in other words, and Tamil).
    if getattr(fact, "certainty", "firm") == "hedged":
        return None
    if fact.fact_type == "explicit_save" and fact.confidence >= AUTO_APPROVE_MIN_CONFIDENCE:
        return "explicit_save"
    if (
        fact.fact_type in AUTO_KEEP_TYPES
        and fact.confidence >= AUTO_KEEP_MIN_CONFIDENCE
        and not contradicts
        and not HEDGED.search(fact.content)
    ):
        return "firm_owner_fact"
    return None


def _infer_tags(fact: ExtractedFact, importance_tier: str) -> list[str]:
    """Infer tags from fact type, entities, and importance tier.

    Args:
        fact: The extracted fact.
        importance_tier: Computed importance tier label.

    Returns:
        List of tag strings.
    """
    tags: list[str] = []

    # Map fact types to tags
    type_tag_map: dict[str, str] = {
        "preference": "preference",
        "anti_preference": "preference",
        "decision": "decision",
        "lesson": "lesson",
        "tool_usage": "tool",
        "constraint": "constraint",
        "identity": "identity",
        "experience": "experience",
    }

    mapped_tag = type_tag_map.get(fact.fact_type)
    if mapped_tag:
        tags.append(mapped_tag)
    else:
        tags.append(fact.fact_type)

    # Add importance tier as tag
    if importance_tier in ("critical", "high"):
        tags.append(importance_tier)

    return tags
