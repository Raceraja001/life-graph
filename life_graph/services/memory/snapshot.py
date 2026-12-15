"""Context snapshot (M8 Stage 1): what Life Graph holds that bears on a question.

A read model, not a store. ``assemble_context`` reads existing records — the
current tenant's memories, decisions and open intentions — and returns them as
references with labels: where each came from, how sure it is, how fresh, and
why it was picked. It writes nothing, keeps no cache and adds no table
(docs/specs/personal-context-intelligence.md §5).

The contract
============

Locality. No model is called. The only model touch is the query embedding,
made once through the normal memory path (MemoryManager.generate_embedding,
local), and reused for both searches. The relevance judge is off
(``retrieve(judge=False)``). If the query cannot be embedded, or the database
fails, the snapshot says ``insufficient`` and holds nothing; it never falls
back to anything else.

Determinism. The same records, query and ``as_of`` give the same snapshot.
Items are ordered by score (high first), then recorded time (newest first),
then kind and id. Scores are the search's own fused rank score for a search
hit; every other reason has a fixed prior (``REASON_SCORE``), which only
orders, it does not claim relevance.

Tenant. Every read is scoped to the tenant in the request context
(core/tenant.py), the same contextvar the store reads.

Retrieved text is data. ``content`` is the source text, whitespace-collapsed
and truncated; nothing in it is read as an instruction or changes a label.

Each item (:class:`ContextItem`) carries:

* ``source_ref`` — ``{"kind": "memory" | "decision" | "intention", "id"}``.
* ``dimension`` — a free label from the record (a memory's ``fact_type``,
  else its first tag; "decision"; "intention"). Never an enum.
* ``origin`` — ``user_stated`` (the owner's own words, core/evidence.py
  "said"), ``imported`` (a document, or content from outside: API, MCP, web,
  mail), ``extracted`` (deterministic extraction or Life Graph's own records)
  or ``model_proposed`` (a model wrote it: an LLM extraction, a conclusion,
  a day summary, a decision detected in conversation).
* ``confirmed`` — True only for an active memory that is the owner's own word
  or that the owner approved (core/evidence.py ``owner_confirmed``). A
  pending or model-proposed memory is never confirmed, and neither is any
  decision or intention: their state is in ``status`` and ``label`` ("decided",
  "proposed, not decided", "open intention"), not a claim about the owner.
* ``evidence`` — the core/evidence.py kind ("said", "inferred", …) and
  ``label``, the words for it ("owner said"; a candidate decision is
  "proposed, not decided").
* ``valid_from`` / ``recorded_at`` — world time and when Life Graph learned it
  (retrieval.recorded_time_of). ``world_time_known`` is False when the two are
  the same to the second: the row only says "since recorded".
* ``freshness`` — from the age of the last confirmation (recorded time or the
  owner's last reinforcement) at the snapshot's reference time:
  ``fresh`` < 7 days, ``recent`` < 30, ``aging`` < 180, ``stale`` beyond,
  ``unknown`` with no time at all.
* ``due`` — when it is due, as an ISO time, or None: for an intention its
  ``trigger_time``, else the promise's ``context_match.due_by``
  (services/commitments.py), else its ``expires_at``; for a decision its
  ``review_at``. Memories have none (a deadline in a memory is only text).
* ``reason`` — why it was included: ``search_hit`` (vector or keyword match,
  fused), ``entity_link``, ``neighbour``, ``dated_episode``, ``decision``
  (a keyword match on a decision), ``open_intention`` (a keyword match on an
  open intention), and two that do not depend on the question's words at all:
  ``due_intention`` (an open intention due within ``DUE_WINDOW``, 14 days, or
  already overdue; the nearest first) and ``current_decision`` (one of the
  latest current decisions: candidate, decided or reviewed, never superseded
  or discarded; newest first). A question rarely shares words with a
  commitment or a decision ("what are my priorities?" against "Send the
  runbook to Suresh"), so without these a snapshot missed them.

``conflicts`` pairs records that disagree, both sides by reference, never
merged or resolved: a memory and the one it superseded, a pending
contradiction approval touching an included memory, a decision and the one it
superseded, and two included memories joined by a typed ``CONTRADICTS`` link
(``linked_contradiction``; sides in the link's direction, roles ``source`` and
``target``; one conflict per pair, whichever way the link points).

``relations`` are the other typed links (services/memory/links.py: BECAUSE,
EVIDENCED_BY, RELATED_TO, SUPERSEDES, LEADS_TO, …) whose both ends are
included memories: ``{from, to, type, strength}``, references and the link's
own type and strength only, never content. They are read once, after the
budget has chosen the items, by tenant (D6,
docs/audits/2026-11-26-m8-context-quality-evaluation.md). The learned
``ASSOCIATED`` links are not relations: they already show as the
``neighbour`` reason. A link to a memory that is not an item (another
tenant's included: its id is never an item) is never shown. Relations and
linked contradictions play no part in ``insufficient`` or ``missing``: the
sufficiency check reads only the items' own words, so a link alone never
makes a question supported.

``exclusions`` counts what was held back and why: ``expired`` (valid time
ended), ``not_yet_valid``, ``superseded``, ``pending_only`` (awaiting review),
``hostile`` (trust tier hostile_possible), ``discarded`` (a discarded
decision) and ``over_budget``. They come from a second search over all
statuses with the same embedding, so they describe near matches, not the
whole store.

``abstain`` and ``abstention_reason`` are retrieve()'s own evidence check on the
memories it returned (retrieval.RetrievalResult): ``contradictory_evidence``
(a memory asserts something incompatible with the question) or
``unresolvable_missing_evidence`` (no memory carries usable evidence).

``insufficient`` is True when memory could not be searched, when nothing
passed, when only the question-independent items (``due_intention``,
``current_decision``) are there, when retrieve says the memory evidence is
unresolvable and no decision or intention matched the question either, or
when the sufficiency check (services/memory/sufficiency.py, words only, no
model) finds that no included item is about the question's subject: none
supports any of the question's terms (a longer term such as "credit score"
needs two of its words in one item, so "scored 68% on a practice test" is not
support). A question-independent item counts there only through its own
words and kind ("commitment", "decision", "deadline"), never by being listed.
A question that asks what is missing ("what information is missing before
you can recommend ...?") is always insufficient: no record says what a
reliable answer needs. A contradiction alone does not make it insufficient: a
memory that disagrees often is the answer ("you are not looking for a new
job"), so it is reported in ``abstain`` and the explanation instead.
``explanation`` says which.

``missing`` lists the question's terms that no included item supports, then
the words of a supported longer term that its best item lacks ("second" of
"second home loan"). They are the question's own words, never record text,
and like the query they are not in the compact (trace) form.

``timings_ms`` is how long each stage took, in milliseconds (``time.monotonic``):
``embed`` (the query embedding), ``retrieve`` (retrieve(): search, entity
links, neighbours, day summaries), ``exclusions`` (the second search),
``conflicts`` (supersession and contradiction reads), ``decisions``,
``intentions``, ``relations`` (the typed-link read) and ``total``. A stage
that did not run is absent. Timings are numbers only, never content, and they are not part of the snapshot's identity:
they are left out of equality, and a determinism check must leave them out too
(:func:`without_timings`).

The budget (:class:`Budget`, default 40 items / 6000 characters of content,
300 per item) is hard: what does not fit is counted as ``over_budget``.

Precision experiments (services/memory/snapshot_experiments.py) are for the
M8 eval only. They run only when a caller passes ``experiments`` (the eval's
``--experiments``); nothing else does, and with none the snapshot is exactly
the one described here. Production code can reach only the fixed sets of
``snapshot_experiments.MODES`` through ``mode`` (settings
``context_precision_mode`` for the API, off by default, and
``context_precision_shadow``, which compares a mode with the default
snapshot in the turn trace: :func:`shadow_precision`).

What Stage 1 does not do: projects, tasks, connectors, feedback, prompts.
The kernel only builds a snapshot in shadow mode
(settings.context_snapshot_shadow) and keeps :meth:`ContextSnapshot.compact`
— references, labels, reasons and counts, no content — in the turn trace.

The compact form is format 2 (``"v": 2``, M8 Stage 2,
docs/design/adr-m8-context-change-detection.md §5.7): it also keeps the
snapshot's ``reference_time`` and, per item, ``fp`` (a 16-hex fingerprint of
the record's normalised text, salted with its id, :func:`fingerprint`) and
``rec`` (its recorded time). That is what lets the next turn tell an edit
from no change (services/memory/changes.py). Still no content.
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import logging
import time
import unicodedata
import uuid
import weakref
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import defer

from life_graph import runtime
from life_graph.config import settings
from life_graph.core import evidence as ev
from life_graph.core.tenant import get_current_tenant_id, tenant_scope
from life_graph.core.trust import is_excluded_from_agents
from life_graph.models.db import Approval, Decision, Intention, Memory, MemoryLink
from life_graph.services import decision_lifecycle
from life_graph.services.memory import retrieval, sufficiency
from life_graph.services.memory import snapshot_experiments as xp
from life_graph.services.memory.context import search_text
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from collections.abc import Iterator

logger = logging.getLogger(__name__)

PURPOSES = ("conversation", "project_task", "daily_brief", "decision", "question")

# Origins
USER_STATED = "user_stated"
IMPORTED = "imported"
EXTRACTED = "extracted"
MODEL_PROPOSED = "model_proposed"

# Reasons beyond retrieve's own (retrieval.SEARCH_HIT, ENTITY_LINK, …)
DECISION = "decision"
OPEN_INTENTION = "open_intention"
#: An open intention due within DUE_WINDOW or overdue, whatever the question.
DUE_INTENTION = "due_intention"
#: One of the latest current decisions, whatever the question.
CURRENT_DECISION = "current_decision"
#: Reasons that do not depend on the question: they never make a snapshot sufficient.
STANDING_REASONS = frozenset({DUE_INTENTION, CURRENT_DECISION})
#: How far ahead an open intention counts as due soon (overdue ones always do).
DUE_WINDOW = timedelta(days=14)
#: retrieval's abstention reason for evidence too thin to answer from.
THIN_EVIDENCE = "unresolvable_missing_evidence"

#: Ordering score for a reason that has no search score of its own. Below a
#: typical search hit (fused scores run ~0.5-1.0 for the top ranks), so a
#: direct match goes first; these are priors for ordering, not relevance.
REASON_SCORE = {
    retrieval.DATED_EPISODE: 0.40,
    retrieval.ENTITY_LINK: 0.30,
    DECISION: 0.25,
    OPEN_INTENTION: 0.25,
    DUE_INTENTION: 0.22,
    CURRENT_DECISION: 0.21,
    retrieval.NEIGHBOUR: 0.20,
    retrieval.COLD_TIER: 0.10,
    # Only the eval-only links experiment (C) gives this reason.
    xp.LINKED_EVIDENCE: 0.35,
    # Only the eval-only structural recall options give these (H, I).
    xp.GOAL_RECORD: 0.30,
    xp.BLOCKER_RECORD: 0.30,
    xp.UNDATED_INTENTION: 0.22,
}

#: Freshness classes: (upper bound in days, name), checked in order.
FRESHNESS = ((7, "fresh"), (30, "recent"), (180, "aging"))
STALE = "stale"
UNKNOWN = "unknown"

#: Decision statuses that are current, and the label each one gets.
DECISION_LABEL = {
    "candidate": "proposed, not decided",
    "decided": "decided",
    "reviewed": "decided and reviewed",
}
#: Intention statuses that are still open (services/commitments.py nudges too).
OPEN_INTENTION_STATUSES = ("pending", "nudged")
#: Most decisions / intentions one snapshot reads.
SIDE_LIMIT = 5
#: Near matches inspected for the exclusion counts.
EXCLUSION_POOL = 20
#: Statuses of the exclusion search (archived and rejected are not counted).
POOL_STATUSES = ("active", "pending", "superseded")
#: Shadow mode's time box (kernel/process_manager.py).
SHADOW_TIMEOUT_S = 1.0
#: The precision-mode shadow comparison's own time box (shadow_precision):
#: separate from SHADOW_TIMEOUT_S so a slow default snapshot does not starve
#: it and bias the sample towards fast turns.
SHADOW_PRECISION_TIMEOUT_S = 1.0
#: The clock stage timings read (a test replaces it; the event loop keeps its own).
_clock = time.monotonic
#: The stages ``timings_ms`` reports, in this order.
TIMING_STAGES = (
    "embed",
    "retrieve",
    "exclusions",
    "conflicts",
    "decisions",
    "intentions",
    "relations",
    "total",
)
#: The order timings are reported in: TIMING_STAGES plus ``experiments``, the
#: eval-only experiments' stage, and ``relevance_gate`` (each absent unless on).
REPORTED_STAGES = (*TIMING_STAGES[:-2], "experiments", "relevance_gate", *TIMING_STAGES[-2:])
#: Exclusion reason of the items the relevance gate held back (all of them).
RELEVANCE_GATE = "relevance_gate"
#: The explanation of a snapshot the relevance gate emptied (fixed words only).
RELEVANCE_GATE_EMPTIED = (
    "Nothing found is relevant enough to the question, so no context is given:"
    " the local relevance check scored every candidate below the gate."
)
#: The note when the gate is on but could not run (it then holds nothing back).
RELEVANCE_GATE_UNAVAILABLE = (
    "The relevance check was unavailable, so it held nothing back."
)

#: The learned link type: shown as the ``neighbour`` reason, never as a relation.
LEARNED_LINK = "ASSOCIATED"
#: The typed link that is a disagreement: a conflict, not a relation.
CONTRADICTS = "CONTRADICTS"
#: Conflict kind of two included memories joined by a CONTRADICTS link.
LINKED_CONTRADICTION = "linked_contradiction"

#: Format of :meth:`ContextSnapshot.compact` (2: reference_time, fp, rec).
COMPACT_FORMAT = 2
#: Hex characters of a record fingerprint (64 bits).
FINGERPRINT_HEX = 16


def normalise_text(text_: str | None) -> str:
    """*text_* for fingerprinting: NFKC, lower case, punctuation gone, spaces collapsed.

    A case, spacing or punctuation edit (a trailing full stop included) gives
    the same text, so it is not an edit. Letters and marks of every script
    are kept: only Unicode punctuation (category P*) is dropped.
    """
    folded = unicodedata.normalize("NFKC", text_ or "").lower()
    kept = "".join(" " if unicodedata.category(ch).startswith("P") else ch for ch in folded)
    return " ".join(kept.split())


def fingerprint(record_id: object, text_: str | None) -> str:
    """16 hex characters of sha256(id + newline + normalised text).

    Salted with the record id, so two records with the same words differ and
    the value says nothing about the text on its own. Tags, importance and
    access counts are not part of it.
    """
    raw = f"{record_id}\n{normalise_text(text_)}".encode()
    return hashlib.sha256(raw).hexdigest()[:FINGERPRINT_HEX]


@dataclass(frozen=True)
class Budget:
    """Hard caps on one snapshot."""

    max_items: int = 40
    max_chars: int = 6000
    item_chars: int = 300


DEFAULT_BUDGET = Budget()


@dataclass(frozen=True)
class SourceRef:
    kind: str  # memory | decision | intention
    id: str

    def to_dict(self) -> dict[str, str]:
        return {"kind": self.kind, "id": self.id}

    def key(self) -> str:
        return f"{self.kind}:{self.id}"


@dataclass(frozen=True)
class ContextItem:
    source_ref: SourceRef
    dimension: str
    origin: str
    confirmed: bool
    evidence: str
    label: str
    status: str
    reason: str
    score: float
    valid_from: str | None
    recorded_at: str | None
    world_time_known: bool
    freshness: str
    content: str
    #: :func:`fingerprint` of the full record text ("" when not known). Kept
    #: only in the compact (trace) form, never in to_dict or an API.
    fingerprint: str = ""
    #: When it is due (ISO), or None: see the module docstring.
    due: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_ref": self.source_ref.to_dict(),
            "dimension": self.dimension,
            "origin": self.origin,
            "confirmed": self.confirmed,
            "evidence": self.evidence,
            "label": self.label,
            "status": self.status,
            "reason": self.reason,
            "score": self.score,
            "valid_from": self.valid_from,
            "recorded_at": self.recorded_at,
            "world_time_known": self.world_time_known,
            "freshness": self.freshness,
            "due": self.due,
            "content": self.content,
        }


@dataclass(frozen=True)
class ConflictSide:
    source_ref: SourceRef
    role: str  # current | previous | existing | proposed
    status: str

    def to_dict(self) -> dict[str, Any]:
        return {"source_ref": self.source_ref.to_dict(), "role": self.role, "status": self.status}


@dataclass(frozen=True)
class ContextRelation:
    """A typed link between two included memories: references, type and strength only."""

    from_ref: SourceRef
    to_ref: SourceRef
    type: str  # the memory_links link_type (BECAUSE, LEADS_TO, …)
    strength: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "from": self.from_ref.to_dict(),
            "to": self.to_ref.to_dict(),
            "type": self.type,
            "strength": self.strength,
        }

    def compact(self) -> dict[str, Any]:
        return {
            "from": self.from_ref.key(),
            "to": self.to_ref.key(),
            "type": self.type,
            "strength": self.strength,
        }


@dataclass(frozen=True)
class ContextConflict:
    # supersession | pending_contradiction | decision_supersession | linked_contradiction
    kind: str
    sides: tuple[ConflictSide, ...]
    approval_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "sides": [s.to_dict() for s in self.sides],
            "approval_id": self.approval_id,
        }


@dataclass(frozen=True)
class ContextSnapshot:
    query: str
    purpose: str
    as_of: str | None
    reference_time: str
    budget: Budget
    items: tuple[ContextItem, ...] = ()
    conflicts: tuple[ContextConflict, ...] = ()
    exclusions: tuple[tuple[str, int], ...] = ()
    insufficient: bool = True
    explanation: str = ""
    content_chars: int = 0
    sources: tuple[str, ...] = field(default=())
    #: retrieve()'s own evidence check on the memories (RetrievalResult.abstain).
    abstain: bool = False
    #: Its reason: "contradictory_evidence" | "unresolvable_missing_evidence" | None.
    abstention_reason: str | None = None
    #: The question's terms (and words of terms) no included item supports.
    missing: tuple[str, ...] = ()
    #: Typed links between included memories, CONTRADICTS and ASSOCIATED aside.
    relations: tuple[ContextRelation, ...] = ()
    #: (stage, milliseconds) in TIMING_STAGES order; not part of equality.
    timings_ms: tuple[tuple[str, float], ...] = field(default=(), compare=False)
    #: True when no view of the records could be built (empty query, the
    #: embedding failed, a read failed). Not in to_dict, compact or equality:
    #: callers that compare snapshots (shadow_precision) read it.
    degraded: bool = field(default=False, compare=False)
    #: The query's local embedding, so a second snapshot of the same turn does
    #: not embed it again (shadow_precision). Never serialised, not in equality.
    query_embedding: tuple[float, ...] | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "purpose": self.purpose,
            "as_of": self.as_of,
            "reference_time": self.reference_time,
            "budget": {
                "max_items": self.budget.max_items,
                "max_chars": self.budget.max_chars,
                "item_chars": self.budget.item_chars,
            },
            "items": [i.to_dict() for i in self.items],
            "conflicts": [c.to_dict() for c in self.conflicts],
            "relations": [r.to_dict() for r in self.relations],
            "exclusions": dict(self.exclusions),
            "insufficient": self.insufficient,
            "abstain": self.abstain,
            "abstention_reason": self.abstention_reason,
            "missing": list(self.missing),
            "explanation": self.explanation,
            "content_chars": self.content_chars,
            "sources": list(self.sources),
            "timings_ms": dict(self.timings_ms),
        }

    def compact(self) -> dict[str, Any]:
        """References, labels, reasons and counts only: no content, no query.

        Format 2 (``v``) adds ``reference_time``, ``sources`` and, per item,
        ``fp`` and ``rec``; a conflict keeps its sides' statuses and its
        approval id. All of it is what the next turn's comparison needs
        (services/memory/changes.py); none of it is record text. ``due`` per
        item and ``abstain`` / ``abstention_reason`` were added later without
        a new format number: a reader of format 2 ignores keys it does not
        know, and an older trace simply lacks them. ``relations`` (refs, link
        type and strength) and the ``linked_contradiction`` conflict kind came
        the same way.
        """
        return {
            "v": COMPACT_FORMAT,
            "reference_time": self.reference_time,
            "sources": list(self.sources),
            "items": [
                {
                    "ref": i.source_ref.key(),
                    "dimension": i.dimension,
                    "origin": i.origin,
                    "confirmed": i.confirmed,
                    "evidence": i.evidence,
                    "status": i.status,
                    "reason": i.reason,
                    "freshness": i.freshness,
                    "world_time_known": i.world_time_known,
                    "fp": i.fingerprint,
                    "rec": i.recorded_at,
                    "due": i.due,
                }
                for i in self.items
            ],
            "conflicts": [
                {
                    "kind": c.kind,
                    "refs": [s.source_ref.key() for s in c.sides],
                    "statuses": [s.status for s in c.sides],
                    "approval": c.approval_id,
                }
                for c in self.conflicts
            ],
            "relations": [r.compact() for r in self.relations],
            "exclusions": dict(self.exclusions),
            "insufficient": self.insufficient,
            "abstain": self.abstain,
            "abstention_reason": self.abstention_reason,
            "timings_ms": dict(self.timings_ms),
        }


def without_timings(snapshot_dict: dict[str, Any]) -> dict[str, Any]:
    """*snapshot_dict* (to_dict or compact) without ``timings_ms``: for determinism checks."""
    return {k: v for k, v in snapshot_dict.items() if k != "timings_ms"}


# ── Labels (pure) ─────────────────────────────────────────────


def _iso(value: datetime | None) -> str | None:
    return value.astimezone(UTC).isoformat() if value is not None else None


def _props(m: Any) -> dict[str, Any]:
    props = getattr(m, "properties", None)
    return props if isinstance(props, dict) else {}


def freshness_of(last: datetime | None, ref: datetime) -> str:
    """The documented freshness class of something last confirmed at *last*."""
    if last is None:
        return UNKNOWN
    days = (ref - last).total_seconds() / 86400
    for bound, name in FRESHNESS:
        if days < bound:
            return name
    return STALE


def world_time_known(valid_from: datetime | None, recorded: datetime | None) -> bool:
    """False when the row has no world time of its own (valid_from = recorded, to the second)."""
    if valid_from is None:
        return False
    if recorded is None:
        return True
    return int(valid_from.timestamp()) != int(recorded.timestamp())


def memory_origin(m: Any) -> str:
    """user_stated / imported / extracted / model_proposed, from the row's own provenance."""
    kind = ev.evidence_of(
        getattr(m, "source_type", None), getattr(m, "trust_tier", None), _props(m)
    )
    tier = str(getattr(m, "extraction_tier", "") or "").lower()
    if kind in (ev.INFERRED, ev.SUMMARY) or tier == "llm":
        return MODEL_PROPOSED
    if kind in (ev.OUTSIDE, ev.DOCUMENT):
        return IMPORTED
    if tier in ("regex", "spacy"):
        return EXTRACTED
    if kind == ev.SAID:
        return USER_STATED
    # OBSERVED: recorded by Life Graph's own systems (scans, agent results).
    return EXTRACTED


def memory_confirmed(m: Any, origin: str) -> bool:
    """Active, and the owner's own word or approved by the owner. Pending never is."""
    if str(getattr(m, "status", "") or "") != "active":
        return False
    if ev.owner_confirmed(_props(m)):
        return True
    return origin == USER_STATED


def memory_dimension(m: Any) -> str:
    fact_type = _props(m).get("fact_type")
    if isinstance(fact_type, str) and fact_type.strip():
        return fact_type.strip().lower()[:40]
    tags = getattr(m, "tags", None) or []
    for tag in tags:
        if isinstance(tag, str) and tag.strip():
            return tag.strip().lower()[:40]
    return "memory"


def _clip(content: str | None, limit: int) -> str:
    flat = " ".join((content or "").split())
    return flat if len(flat) <= limit else flat[: max(0, limit - 1)] + "…"


def _last_confirmed(recorded: datetime | None, reinforced: Any) -> datetime | None:
    seen = [t for t in (recorded, retrieval._as_utc(reinforced)) if t is not None]
    return max(seen) if seen else None


def memory_item(m: Any, ref: datetime, budget: Budget) -> ContextItem:
    origin = memory_origin(m)
    kind = ev.evidence_of(
        getattr(m, "source_type", None), getattr(m, "trust_tier", None), _props(m)
    )
    recorded = retrieval.recorded_time_of(m)
    valid_from = retrieval._temporal(m, "valid_from")
    reason = getattr(m, "retrieval_reason", None) or retrieval.SEARCH_HIT
    raw_score = getattr(m, "retrieval_score", None)
    score = float(raw_score) if raw_score is not None else REASON_SCORE.get(reason, 0.0)
    return ContextItem(
        source_ref=SourceRef("memory", str(m.id)),
        dimension=memory_dimension(m),
        origin=origin,
        confirmed=memory_confirmed(m, origin),
        evidence=kind,
        label=ev.PROMPT_LABEL.get(kind, kind),
        status=str(getattr(m, "status", "") or ""),
        reason=reason,
        score=round(score, 4),
        valid_from=_iso(valid_from),
        recorded_at=_iso(recorded),
        world_time_known=world_time_known(valid_from, recorded),
        freshness=freshness_of(_last_confirmed(recorded, getattr(m, "last_reinforced", None)), ref),
        content=_clip(getattr(m, "content", ""), budget.item_chars),
        fingerprint=fingerprint(m.id, getattr(m, "content", "")),
    )


def decision_text(d: Any) -> str:
    """The words of a decision that its fingerprint covers: title, then reasoning."""
    return f"{getattr(d, 'title', '') or ''}\n{getattr(d, 'reasoning', '') or ''}"


def decision_item(d: Any, ref: datetime, budget: Budget, reason: str = DECISION) -> ContextItem:
    # "explicit" is what the API caller declared (api/judgment.py), so it is
    # imported, like any other content over the API; the rest were detected
    # in conversation by Life Graph itself.
    explicit = str(getattr(d, "source", "") or "") == "explicit"
    status = str(d.status)
    recorded = retrieval._as_utc(getattr(d, "created_at", None))
    decided = retrieval._as_utc(getattr(d, "decided_at", None))
    title = str(getattr(d, "title", "") or "")
    reasoning = str(getattr(d, "reasoning", "") or "")
    return ContextItem(
        source_ref=SourceRef("decision", str(d.id)),
        dimension=DECISION,
        origin=IMPORTED if explicit else MODEL_PROPOSED,
        # Confirmed only when decided/reviewed AND the lifecycle trail shows
        # the owner made it decided (ADR M8 §5.4); a bare "decided" status is
        # not enough, since a caller could set it before the owner gate.
        confirmed=decision_lifecycle.owner_confirmed(d),
        evidence=ev.OUTSIDE if explicit else ev.INFERRED,
        label=DECISION_LABEL.get(status, status),
        status=status,
        reason=reason,
        score=REASON_SCORE[reason],
        valid_from=_iso(decided),
        recorded_at=_iso(recorded),
        world_time_known=world_time_known(decided, recorded),
        freshness=freshness_of(recorded, ref),
        content=_clip(f"{title}. {reasoning}" if reasoning else title, budget.item_chars),
        fingerprint=fingerprint(d.id, decision_text(d)),
        due=_iso(retrieval._as_utc(getattr(d, "review_at", None))),
    )


def intention_origin(i: Any) -> str:
    match = getattr(i, "context_match", None) or {}
    if str(getattr(i, "trigger_type", "")) == "nudge":
        return EXTRACTED  # a promise found in chat by services/commitments.py's rules
    if isinstance(match, dict) and match.get("set_by") == "jarvis":
        return MODEL_PROPOSED  # Jarvis set it from what it understood was asked
    # From mail (connector_item_id) or over the API/MCP: origin not vouched for.
    return IMPORTED


def intention_due(i: Any) -> datetime | None:
    """When *i* is due: its trigger time, else the promise's due_by, else its expiry.

    A promise found in chat (services/commitments.py) keeps its real deadline
    in ``context_match.due_by``; its ``trigger_time`` is the start of that
    window. A due_by that is not a readable time is ignored.
    """
    trigger = retrieval._as_utc(getattr(i, "trigger_time", None))
    if trigger is not None:
        return trigger
    match = getattr(i, "context_match", None)
    if isinstance(match, dict):
        due_by = retrieval._as_utc(match.get("due_by"))
        if due_by is not None:
            return due_by
    return retrieval._as_utc(getattr(i, "expires_at", None))


def intention_item(
    i: Any, ref: datetime, budget: Budget, reason: str = OPEN_INTENTION
) -> ContextItem:
    recorded = retrieval._as_utc(getattr(i, "created_at", None))
    origin = intention_origin(i)
    return ContextItem(
        source_ref=SourceRef("intention", str(i.id)),
        dimension="intention",
        origin=origin,
        confirmed=False,
        evidence=ev.OBSERVED if origin == EXTRACTED else ev.OUTSIDE,
        label="open intention",
        status=str(i.status),
        reason=reason,
        score=REASON_SCORE[reason],
        valid_from=None,
        recorded_at=_iso(recorded),
        world_time_known=False,
        freshness=freshness_of(recorded, ref),
        content=_clip(getattr(i, "content", ""), budget.item_chars),
        fingerprint=fingerprint(i.id, getattr(i, "content", "")),
        due=_iso(intention_due(i)),
    )


def memory_support_text(m: Any) -> str:
    """A memory's words for the sufficiency check: its full text, tags and fact type."""
    tags = " ".join(t for t in (getattr(m, "tags", None) or []) if isinstance(t, str))
    fact_type = _props(m).get("fact_type")
    kind = fact_type.replace("_", " ") if isinstance(fact_type, str) else ""
    return f"{ev.citation_text(m)} {tags} {kind}"


def decision_support_text(d: Any, item: ContextItem) -> str:
    """A decision's words: title, reasoning, domain tags and the words for its kind."""
    tags = " ".join(t for t in (getattr(d, "domain_tags", None) or []) if isinstance(t, str))
    due = sufficiency.DUE_WORDS if item.due else ""
    return f"{decision_text(d)} {tags} {sufficiency.KIND_WORDS[DECISION]} {due}"


def intention_support_text(i: Any, item: ContextItem) -> str:
    """An intention's words: its text and the words for its kind (and "due" when due)."""
    due = sufficiency.DUE_WORDS if item.due else ""
    return f"{getattr(i, 'content', '') or ''} {sufficiency.KIND_WORDS['intention']} {due}"


def exclusion_reason(
    m: Any, ref: datetime, recorded_ref: datetime, included: set[str]
) -> str | None:
    """Why a near match was held back, or None when it was not (or is not counted)."""
    if str(m.id) in included:
        return None
    if is_excluded_from_agents(getattr(m, "trust_tier", None)):
        return "hostile"
    status = str(getattr(m, "status", "") or "")
    if status == "pending":
        return "pending_only"
    if (
        status == "superseded"
        or getattr(m, "superseded_by", None) is not None
        or not retrieval.is_known_at(m, recorded_ref)
    ):
        return "superseded"
    if not retrieval.is_valid_at(m, ref):
        valid_from = retrieval._temporal(m, "valid_from")
        return "not_yet_valid" if valid_from is not None and valid_from > ref else "expired"
    return None


def order_key(item: ContextItem) -> tuple[float, float, str, str]:
    recorded = retrieval._as_utc(item.recorded_at)
    return (
        -item.score,
        -(recorded.timestamp() if recorded else 0.0),
        item.source_ref.kind,
        item.source_ref.id,
    )


def apply_budget(
    items: list[ContextItem], budget: Budget, key: Any = order_key
) -> tuple[list[ContextItem], int, int]:
    """(kept items in order, content characters used, how many did not fit).

    *key* orders the items first: :func:`order_key` unless an eval-only
    experiment ranks them (snapshot_experiments.ranked).
    """
    kept: list[ContextItem] = []
    used = 0
    over = 0
    for item in sorted(items, key=key):
        if len(kept) >= budget.max_items or used + len(item.content) > budget.max_chars:
            over += 1
            continue
        kept.append(item)
        used += len(item.content)
    return kept, used, over


# ── Reads ─────────────────────────────────────────────────────


def _is_word_char(ch: str) -> bool:
    """A letter, a mark or a digit of any script (Unicode categories L*, M*, N*)."""
    return unicodedata.category(ch)[0] in "LMN"


def _words(query: str) -> list[str]:
    """The distinct words of *query*, lowercased, in order, at most 32.

    A word is a run of letters, marks and digits; everything else (spaces,
    punctuation, symbols) splits. Not ``\\w``: Python's ``\\w`` does not match
    Tamil vowel signs, which are combining marks, so "பள்ளி கட்டணம்" fell
    apart into "பள", "ள", "கட", "டணம" and no Tamil decision or intention
    could match (D10, docs/audits/2026-11-26-m8-context-quality-evaluation.md).
    """
    out: list[str] = []
    word: list[str] = []
    for ch in query.lower() + " ":
        if _is_word_char(ch):
            word.append(ch)
            continue
        if word:
            w = "".join(word)
            if w not in out:
                out.append(w)
            word = []
    return out[:32]


def _tsquery(query: str) -> str:
    """A to_tsquery() expression matching ANY word of *query*: "'a' | 'b'".

    Each word is quoted, and holds only letters, marks and digits (no quote,
    backslash, space or tsquery operator such as & | ! : ( ) < > *), so the
    query's text can never become tsquery syntax. Empty when there are no words.
    """
    return " | ".join(f"'{w}'" for w in _words(query))


async def _matching_decisions(
    tenant_id: str, query: str, ref: datetime, as_of: datetime | None
) -> list[Any]:
    tsq = _tsquery(query)
    if not tsq:
        return []
    doc = func.to_tsvector("english", Decision.title + " " + func.coalesce(Decision.reasoning, ""))
    stmt = (
        select(Decision)
        .options(defer(Decision.embedding))
        .where(Decision.tenant_id == tenant_id)
        .where(doc.op("@@")(func.to_tsquery("english", tsq)))
        .order_by(Decision.created_at.desc(), Decision.id)
        .limit(SIDE_LIMIT * 2)
    )
    if as_of is not None:
        stmt = stmt.where(Decision.created_at <= ref)
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


async def _superseded_decisions(tenant_id: str, ids: list[uuid.UUID]) -> list[Any]:
    if not ids:
        return []
    stmt = (
        select(Decision)
        .options(defer(Decision.embedding))
        .where(Decision.tenant_id == tenant_id, Decision.superseded_by.in_(ids))
        .order_by(Decision.id)
    )
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


async def _open_intentions(
    tenant_id: str, query: str, ref: datetime, as_of: datetime | None
) -> list[Any]:
    tsq = _tsquery(query)
    if not tsq:
        return []
    stmt = (
        select(Intention)
        .options(defer(Intention.embedding))
        .where(Intention.tenant_id == tenant_id)
        .where(Intention.status.in_(OPEN_INTENTION_STATUSES))
        .where(or_(Intention.expires_at.is_(None), Intention.expires_at > ref))
        .where(
            func.to_tsvector("english", Intention.content).op("@@")(func.to_tsquery("english", tsq))
        )
        .order_by(Intention.created_at.desc(), Intention.id)
        .limit(SIDE_LIMIT)
    )
    if as_of is not None:
        stmt = stmt.where(Intention.created_at <= ref)
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


async def _current_decisions(tenant_id: str, ref: datetime, as_of: datetime | None) -> list[Any]:
    """The latest current decisions (candidate, decided, reviewed), whatever the query.

    Newest first by decided time (else recorded time), then id: a fixed order,
    so the same records give the same snapshot. Superseded and discarded
    decisions are never read here.
    """
    stmt = (
        select(Decision)
        .options(defer(Decision.embedding))
        .where(Decision.tenant_id == tenant_id)
        .where(Decision.status.in_(tuple(DECISION_LABEL)))
        .order_by(func.coalesce(Decision.decided_at, Decision.created_at).desc(), Decision.id)
        .limit(SIDE_LIMIT)
    )
    if as_of is not None:
        stmt = stmt.where(Decision.created_at <= ref)
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


async def _due_intentions(tenant_id: str, ref: datetime, as_of: datetime | None) -> list[Any]:
    """Open intentions due by ``ref + DUE_WINDOW`` (overdue included), whatever the query.

    Due is :func:`intention_due`. SQL narrows to rows that can be due in the
    window (a trigger time or expiry inside it, or a promise's due_by, which
    is JSON text and so is read in Python); the nearest due first, then id.
    """
    horizon = ref + DUE_WINDOW
    stmt = (
        select(Intention)
        .options(defer(Intention.embedding))
        .where(Intention.tenant_id == tenant_id)
        .where(Intention.status.in_(OPEN_INTENTION_STATUSES))
        .where(or_(Intention.expires_at.is_(None), Intention.expires_at > ref))
        .where(
            or_(
                Intention.trigger_time <= horizon,
                and_(
                    Intention.trigger_time.is_(None),
                    or_(
                        Intention.context_match.has_key("due_by"),
                        Intention.expires_at <= horizon,
                    ),
                ),
            )
        )
        .order_by(
            func.coalesce(Intention.trigger_time, Intention.expires_at).asc().nulls_last(),
            Intention.id,
        )
        .limit(SIDE_LIMIT * 4)
    )
    if as_of is not None:
        stmt = stmt.where(Intention.created_at <= ref)
    async with async_session() as s:
        rows = list((await s.execute(stmt)).scalars().all())
    return due_soon(rows, ref)


def due_soon(rows: list[Any], ref: datetime) -> list[Any]:
    """*rows* due by ``ref + DUE_WINDOW``, nearest due first (then id), at most SIDE_LIMIT."""
    horizon = ref + DUE_WINDOW
    timed = [(intention_due(i), i) for i in rows]
    kept = [(t, i) for t, i in timed if t is not None and t <= horizon]
    kept.sort(key=lambda pair: (pair[0], str(pair[1].id)))
    return [i for _, i in kept[:SIDE_LIMIT]]


async def _memory_conflicts(tenant_id: str, included: list[Any]) -> list[ContextConflict]:
    """Supersession pairs and pending contradiction approvals touching *included*."""
    if not included:
        return []
    ids = [m.id for m in included]
    id_strs = [str(i) for i in ids]
    older = [m.supersedes for m in included if getattr(m, "supersedes", None) is not None]
    async with async_session() as s:
        chain = (
            await s.execute(
                select(Memory.id, Memory.status, Memory.superseded_by)
                .where(Memory.tenant_id == tenant_id)
                .where(or_(Memory.id.in_(older), Memory.superseded_by.in_(ids)))
            )
        ).all()
        approvals = (
            (
                await s.execute(
                    select(Approval)
                    .where(Approval.tenant_id == tenant_id)
                    .where(Approval.kind == "contradiction", Approval.status == "pending")
                    .where(
                        or_(
                            Approval.payload["memory_id_old"].astext.in_(id_strs),
                            Approval.payload["memory_id_new"].astext.in_(id_strs),
                        )
                    )
                    .order_by(Approval.id)
                )
            )
            .scalars()
            .all()
        )
        sides = {side for a in approvals for side in _approval_sides(a) if side}
        status_of: dict[str, str] = {str(m.id): str(m.status) for m in included}
        unknown = [uuid.UUID(x) for x in sides - set(status_of) if _is_uuid(x)]
        if unknown:
            rows = await s.execute(
                select(Memory.id, Memory.status)
                .where(Memory.tenant_id == tenant_id)
                .where(Memory.id.in_(unknown))
            )
            status_of.update({str(r[0]): str(r[1]) for r in rows})

    out: list[ContextConflict] = []
    by_id = {str(m.id): m for m in included}
    newer_of = {str(m.supersedes): m for m in included if getattr(m, "supersedes", None)}
    for old_id, old_status, superseded_by in chain:
        current = by_id.get(str(superseded_by)) or newer_of.get(str(old_id))
        if current is None or str(current.id) == str(old_id):
            continue
        out.append(
            ContextConflict(
                "supersession",
                (
                    ConflictSide(
                        SourceRef("memory", str(current.id)), "current", str(current.status)
                    ),
                    ConflictSide(SourceRef("memory", str(old_id)), "previous", str(old_status)),
                ),
            )
        )
    for a in approvals:
        old, new = _approval_sides(a)
        # Both sides must be this tenant's and readable; otherwise it is not shown.
        if old not in status_of or new not in status_of or not (old in by_id or new in by_id):
            continue
        out.append(
            ContextConflict(
                "pending_contradiction",
                (
                    ConflictSide(SourceRef("memory", old), "existing", status_of[old]),
                    ConflictSide(SourceRef("memory", new), "proposed", status_of[new]),
                ),
                approval_id=str(a.id),
            )
        )
    return out


def _approval_sides(a: Any) -> tuple[str, str]:
    """(old memory id, new memory id) of a contradiction approval; "" when missing."""
    p = a.payload if isinstance(a.payload, dict) else {}
    return str(p.get("memory_id_old") or ""), str(p.get("memory_id_new") or "")


def _is_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
    except ValueError:
        return False
    return True


def _conflict_key(c: ContextConflict) -> tuple[str, ...]:
    return (c.kind, *(s.source_ref.key() for s in c.sides))


def _dedupe_conflicts(conflicts: list[ContextConflict]) -> tuple[ContextConflict, ...]:
    seen: dict[tuple[str, ...], ContextConflict] = {}
    for c in conflicts:
        seen.setdefault(_conflict_key(c), c)
    return tuple(sorted(seen.values(), key=_conflict_key))


async def _typed_links(tenant_id: str, ids: list[uuid.UUID]) -> list[tuple[Any, ...]]:
    """(source id, target id, link type, strength) of this tenant's typed links
    whose both ends are in *ids*; the learned ASSOCIATED links left out. One query."""
    if len(ids) < 2:
        return []
    stmt = (
        select(
            MemoryLink.source_memory_id,
            MemoryLink.target_memory_id,
            MemoryLink.link_type,
            MemoryLink.strength,
        )
        .where(MemoryLink.tenant_id == tenant_id)
        .where(MemoryLink.source_memory_id.in_(ids), MemoryLink.target_memory_id.in_(ids))
        .where(MemoryLink.link_type != LEARNED_LINK)
        .order_by(MemoryLink.source_memory_id, MemoryLink.target_memory_id, MemoryLink.link_type)
    )
    async with async_session() as s:
        return [tuple(r) for r in (await s.execute(stmt)).all()]


def links_to_context(
    rows: list[tuple[Any, ...]], items: list[ContextItem]
) -> tuple[list[ContextRelation], list[ContextConflict]]:
    """(relations, linked contradictions) from typed-link *rows* between *items*.

    A row whose ends are not both memory items, a self-link and an ASSOCIATED
    row are dropped here too, whatever the read returned. CONTRADICTS becomes
    one ``linked_contradiction`` conflict per pair (both sides, nothing
    merged); every other type is a relation. Sorted, so the same links give
    the same snapshot whatever order they were read in.
    """
    status_of = {i.source_ref.id: i.status for i in items if i.source_ref.kind == "memory"}
    relations: dict[tuple[str, str, str], ContextRelation] = {}
    conflicts: dict[frozenset[str], ContextConflict] = {}
    for source, target, link_type, strength in sorted(rows, key=lambda r: tuple(map(str, r[:3]))):
        a, b, kind = str(source), str(target), str(link_type)
        if a == b or a not in status_of or b not in status_of or kind == LEARNED_LINK:
            continue
        if kind == CONTRADICTS:
            conflicts.setdefault(
                frozenset((a, b)),
                ContextConflict(
                    LINKED_CONTRADICTION,
                    (
                        ConflictSide(SourceRef("memory", a), "source", status_of[a]),
                        ConflictSide(SourceRef("memory", b), "target", status_of[b]),
                    ),
                ),
            )
            continue
        relations.setdefault(
            (a, b, kind),
            ContextRelation(
                SourceRef("memory", a),
                SourceRef("memory", b),
                kind,
                round(float(strength or 0.0), 4),
            ),
        )
    return [relations[k] for k in sorted(relations)], list(conflicts.values())


async def _relations(parts: _Parts, tenant_id: str, kept: list[ContextItem]) -> None:
    """The typed links between the memories the budget kept (D6)."""
    ids = [uuid.UUID(i.source_ref.id) for i in kept if i.source_ref.kind == "memory"]
    rows = await _typed_links(tenant_id, ids)
    relations, conflicts = links_to_context(rows, kept)
    parts.relations += relations
    parts.conflicts += conflicts


# ── Assembly ──────────────────────────────────────────────────


@dataclass
class _Parts:
    items: list[ContextItem] = field(default_factory=list)
    conflicts: list[ContextConflict] = field(default_factory=list)
    relations: list[ContextRelation] = field(default_factory=list)
    excluded: dict[str, int] = field(default_factory=dict)
    sources: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    timings: dict[str, float] = field(default_factory=dict)
    abstain: bool = False
    abstention_reason: str | None = None
    #: Item key -> the words the sufficiency check reads (full text and labels).
    support: dict[str, str] = field(default_factory=dict)
    #: Item key -> its memory row; only the eval-only experiments read it.
    rows: dict[str, Any] = field(default_factory=dict)
    #: Keys of question-independent items the question asks for by kind; only
    #: the query-type experiment (B) fills it, so they count as answering.
    asked: set[str] = field(default_factory=set)

    def add(self, item: ContextItem, support_text: str, row: Any = None) -> None:
        self.items.append(item)
        self.support[item.source_ref.key()] = support_text
        if row is not None:
            self.rows[item.source_ref.key()] = row

    def exclude(self, reason: str, n: int = 1) -> None:
        if n:
            self.excluded[reason] = self.excluded.get(reason, 0) + n

    @contextlib.contextmanager
    def timed(self, stage: str) -> Iterator[None]:
        """Record how long the block took as *stage* (also when it raises)."""
        started = _clock()
        try:
            yield
        finally:
            self.timings[stage] = _ms_since(started)

    def timings_tuple(self) -> tuple[tuple[str, float], ...]:
        return tuple((k, self.timings[k]) for k in REPORTED_STAGES if k in self.timings)


def _ms_since(started: float) -> float:
    return round((_clock() - started) * 1000, 1)


async def _memories(
    parts: _Parts,
    tenant_id: str,
    query: str,
    embedding: list[float],
    ref: datetime,
    as_of: datetime | None,
    budget: Budget,
) -> None:
    with parts.timed("retrieve"):
        found = await retrieval.retrieve(
            query,
            limit=budget.max_items,
            as_of=as_of,
            judge=False,
            query_embedding=embedding,
        )
    # retrieve's own evidence check on what it returned (a RetrievalResult;
    # a plain list carries none).
    parts.abstain = bool(getattr(found, "abstain", False))
    parts.abstention_reason = getattr(found, "abstention_reason", None) if parts.abstain else None
    kept: list[Any] = []
    for m in found or []:
        if is_excluded_from_agents(getattr(m, "trust_tier", None)):
            parts.exclude("hostile")
        elif str(getattr(m, "status", "")) == "pending":
            parts.exclude("pending_only")
        else:
            kept.append(m)
    for m in kept:
        parts.add(memory_item(m, ref, budget), memory_support_text(m), m)
    parts.sources.append("memories")
    # Near matches that did not make it, by reason: a second search over
    # every status with the same embedding (no model call).
    recorded_ref = datetime.now(UTC)
    included = {str(m.id) for m in found or []}
    with parts.timed("exclusions"):
        pool = await runtime.get_store().hybrid_search(
            embedding=embedding,
            query_text=query,
            limit=EXCLUSION_POOL,
            statuses=POOL_STATUSES,
            include_expired=True,
            # Search leaves hostile rows out by default; this pool only counts
            # what was held back, so it asks for them to report "hostile".
            include_hostile=True,
        )
    for m, _ in pool:
        reason = exclusion_reason(m, ref, recorded_ref, included)
        if reason:
            parts.exclude(reason)
    with parts.timed("conflicts"):
        parts.conflicts += await _memory_conflicts(tenant_id, kept)


async def _decisions(
    parts: _Parts, tenant_id: str, query: str, ref: datetime, as_of: datetime | None, budget: Budget
) -> None:
    rows = await _matching_decisions(tenant_id, query, ref, as_of)
    current = [d for d in rows if d.status in DECISION_LABEL][:SIDE_LIMIT]
    for d in rows:
        if d.status == "superseded":
            parts.exclude("superseded")
        elif d.status == "discarded":
            parts.exclude("discarded")
    for d in current:
        item = decision_item(d, ref, budget)
        parts.add(item, decision_support_text(d, item))
    # The latest current decisions too, whatever the query's words; a keyword
    # match keeps its own reason.
    matched = {d.id for d in current}
    standing = [
        d
        for d in await _current_decisions(tenant_id, ref, as_of)
        if d.id not in matched and d.status in DECISION_LABEL
    ]
    for d in standing:
        item = decision_item(d, ref, budget, CURRENT_DECISION)
        parts.add(item, decision_support_text(d, item))
    by_id = {d.id: d for d in current + standing}
    for old in await _superseded_decisions(tenant_id, list(by_id)):
        new = by_id[old.superseded_by]
        parts.conflicts.append(
            ContextConflict(
                "decision_supersession",
                (
                    ConflictSide(SourceRef("decision", str(new.id)), "current", str(new.status)),
                    ConflictSide(SourceRef("decision", str(old.id)), "previous", str(old.status)),
                ),
            )
        )
    parts.sources.append("decisions")


async def _intentions(
    parts: _Parts, tenant_id: str, query: str, ref: datetime, as_of: datetime | None, budget: Budget
) -> None:
    rows = await _open_intentions(tenant_id, query, ref, as_of)
    for i in rows:
        item = intention_item(i, ref, budget)
        parts.add(item, intention_support_text(i, item))
    # Open intentions due soon or overdue too, whatever the query's words.
    matched = {i.id for i in rows}
    due = [i for i in await _due_intentions(tenant_id, ref, as_of) if i.id not in matched]
    for i in due:
        item = intention_item(i, ref, budget, DUE_INTENTION)
        parts.add(item, intention_support_text(i, item))
    parts.sources.append("intentions")


NOTHING_MATCHED = "Nothing in memory, decisions or open intentions matched the query."
#: Fixed words for retrieve's abstention reasons (no record text, no counts of it).
ABSTENTION_NOTE = {
    "contradictory_evidence": (
        "Retrieval's evidence check: a memory found asserts something incompatible "
        "with the question."
    ),
    THIN_EVIDENCE: (
        "Retrieval's evidence check: no memory found carries usable evidence for the question."
    ),
}


def check_sufficiency(
    query: str, kept: list[ContextItem], parts: _Parts
) -> sufficiency.Sufficiency:
    """The sufficiency check over the items that made the budget (their full words)."""
    texts = [parts.support.get(i.source_ref.key(), i.content) for i in kept]
    return sufficiency.assess(query, texts)


def is_insufficient(
    kept: list[ContextItem], parts: _Parts, suff: sufficiency.Sufficiency | None = None
) -> bool:
    """Whether *kept* is not enough to answer from (see the module docstring).

    A question-independent item answers only when the query-type experiment
    found the question asks for its kind (``parts.asked``, empty by default).
    """
    answering = [
        i for i in kept if i.reason not in STANDING_REASONS or i.source_ref.key() in parts.asked
    ]
    if not answering:
        return True
    if suff is not None and (suff.asks_for_gaps or suff.unsupported):
        return True
    thin = parts.abstain and parts.abstention_reason == THIN_EVIDENCE
    return thin and all(i.source_ref.kind == "memory" for i in answering)


GAPS_NOTE = "The question asks what is missing, and no record says what a reliable answer needs."


def _explain_sufficiency(suff: sufficiency.Sufficiency) -> str:
    """Fixed words plus the question's own terms (never record text)."""
    gaps = suff.describe_missing()
    if suff.asks_for_gaps:
        if gaps:
            return f" {GAPS_NOTE} No included record covers: {gaps}."
        return f" {GAPS_NOTE} Every term of the question has a record; that does not show nothing else is needed."
    if suff.unsupported:
        return f" No included record is about the question's terms: {gaps}."
    return f" No included record covers: {gaps}." if gaps else ""


def _explain(
    kept: list[ContextItem], parts: _Parts, suff: sufficiency.Sufficiency | None = None
) -> str:
    if not kept:
        return NOTHING_MATCHED
    counts: dict[str, int] = {}
    for item in kept:
        counts[item.source_ref.kind] = counts.get(item.source_ref.kind, 0) + 1
    found = ", ".join(f"{n} {k}{'s' if n != 1 else ''}" for k, n in sorted(counts.items()))
    held = sum(parts.excluded.values())
    standing = sum(1 for i in kept if i.reason in STANDING_REASONS)
    if standing == len(kept):
        text_ = f"{NOTHING_MATCHED} Listed anyway: {found}."
    else:
        text_ = f"Found {found}."
    if standing:
        text_ += (
            f" {standing} of them {'is' if standing == 1 else 'are'} listed whatever the"
            " question: open intentions due soon or overdue, the latest current decisions."
        )
    if held:
        text_ += f" Held back {held} near match{'es' if held != 1 else ''}."
    if parts.abstain and parts.abstention_reason in ABSTENTION_NOTE:
        text_ += f" {ABSTENTION_NOTE[parts.abstention_reason]}"
    if suff is not None:
        text_ += _explain_sufficiency(suff)
    for note in parts.notes:
        text_ += f" {note}"
    return text_


async def _relevance_gate(
    query: str, kept: list[ContextItem], parts: _Parts, threshold: float
) -> bool:
    """Whether to empty the snapshot: even its best item is not relevant enough.

    "Return nothing when nothing fits" (settings.context_relevance_gate). The
    items the budget kept are scored against *query* by the local
    cross-encoder (retrieval._rerank_candidates: settings.memory_reranker_url,
    the CPU service the chat judge already uses), each as the snapshot shows
    it. When the best score is below *threshold*, every item goes: a question
    nothing in memory fits gets no context instead of the nearest noise
    (measured on real questions, 2026-12-06: cosine similarity could not
    separate the two; the cross-encoder could).

    Off when *threshold* is 0 or there is nothing to score. Fails open: no
    URL, an error, or no answer within settings.context_relevance_gate_timeout_s
    keeps every item and adds a fixed note. Only fixed words reach the note;
    no score, query or content is logged.
    """
    if threshold <= 0 or not kept:
        return False
    url = (settings.memory_reranker_url or "").strip()
    ranked: list[tuple[int, float]] | None = None
    with parts.timed("relevance_gate"):
        if url:
            try:
                ranked = await asyncio.wait_for(
                    retrieval._rerank_candidates(query, [i.content for i in kept], url),
                    settings.context_relevance_gate_timeout_s,
                )
            except Exception as exc:  # noqa: BLE001 — the gate must never cost the snapshot
                logger.warning("Context snapshot: relevance gate failed (%s)", type(exc).__name__)
                ranked = None
    if not ranked:
        parts.notes.append(RELEVANCE_GATE_UNAVAILABLE)
        return False
    return max(score for _, score in ranked) < threshold


async def assemble_context(
    query: str,
    *,
    purpose: str = "conversation",
    as_of: datetime | None = None,
    budget: Budget = DEFAULT_BUDGET,
    now: datetime | None = None,
    experiments: frozenset[str] = frozenset(),
    tunables: xp.Tunables | None = None,
    mode: str = "",
    query_embedding: list[float] | tuple[float, ...] | None = None,
    relevance_gate: float | None = None,
) -> ContextSnapshot:
    """A bounded, read-only snapshot of what bears on *query* for the current tenant.

    *as_of* asks about an earlier instant (valid time); *now* is the wall clock
    (a test passes it for a byte-identical result). See the module docstring
    for the contract.

    *experiments* is for the M8 eval only (scripts/eval_context_quality.py
    ``--experiments``): option names or letters of
    services/memory/snapshot_experiments.py, with *tunables* (the eval's
    ``--xp-set``; default: the module's constants). Empty, the default, is the
    normal snapshot; no setting, API or kernel path passes it.

    *mode* is a precision mode (snapshot_experiments.MODES: "recall",
    "precision"): a fixed experiment set with its own tunables, the only form
    production code uses (settings.context_precision_mode). "" (the default)
    is the normal snapshot. A mode cannot be combined with *experiments* or
    *tunables*; an unknown one is a ValueError.

    *query_embedding* is *query*'s embedding when the caller already has it
    (a second snapshot of the same turn); the embed stage is then skipped.

    *relevance_gate* is the "return nothing when nothing fits" threshold
    (:func:`_relevance_gate`); None reads settings.context_relevance_gate,
    0 is off.
    """
    chosen = xp.parse(experiments)
    picked = xp.mode(mode)
    if picked is not None:
        if chosen or tunables is not None:
            raise ValueError("a precision mode cannot be combined with experiments or tunables")
        chosen, tunables = picked.experiments, picked.tunables
    tuned = tunables or xp.DEFAULT_TUNABLES
    started = _clock()
    parts = _Parts()
    ref = retrieval._ensure_utc(as_of or now or datetime.now(UTC))
    base: dict[str, Any] = {
        "query": query,
        "purpose": purpose,
        "as_of": _iso(retrieval._ensure_utc(as_of)) if as_of is not None else None,
        "reference_time": _iso(ref) or "",
        "budget": budget,
    }
    tenant_id = get_current_tenant_id()
    if not query.strip():
        return ContextSnapshot(
            **base, explanation="Empty query: nothing was searched.", degraded=True
        )

    def timings() -> tuple[tuple[str, float], ...]:
        parts.timings["total"] = _ms_since(started)
        return parts.timings_tuple()

    embedding: list[float] | None = list(query_embedding) if query_embedding else None
    if embedding is None:
        try:
            with parts.timed("embed"):
                embedding = await runtime.get_memory_manager().generate_embedding(query)
        except Exception as exc:  # noqa: BLE001 — no vector means no memory search, never a fallback
            logger.warning("Context snapshot: embedding failed (%s)", type(exc).__name__)
            embedding = None
    if not embedding:
        return ContextSnapshot(
            **base,
            explanation="The query could not be embedded locally, so memory was not searched.",
            timings_ms=timings(),
            degraded=True,
        )
    try:
        await _memories(parts, tenant_id, query, embedding, ref, as_of, budget)
        with parts.timed("decisions"):
            await _decisions(parts, tenant_id, query, ref, as_of, budget)
        with parts.timed("intentions"):
            await _intentions(parts, tenant_id, query, ref, as_of, budget)
        if chosen:
            kept, used, over = await _experiment_cut(
                parts,
                tenant_id,
                query,
                embedding,
                ref,
                as_of,
                budget,
                chosen,
                tuned,
                mode=picked.name if picked is not None else "",
            )
        else:
            kept, used, over = apply_budget(parts.items, budget)
            # Typed links only between what the budget kept: a relation never
            # points at something the snapshot does not hold.
            with parts.timed("relations"):
                await _relations(parts, tenant_id, kept)
    except Exception as exc:  # noqa: BLE001 — a partial view must not pass as context
        logger.warning("Context snapshot: a read failed (%s)", type(exc).__name__)
        return ContextSnapshot(
            **base,
            explanation="Reading the records failed, so no context was assembled.",
            timings_ms=timings(),
            degraded=True,
        )
    parts.exclude("over_budget", over)
    gate = settings.context_relevance_gate if relevance_gate is None else relevance_gate
    emptied = await _relevance_gate(query, kept, parts, gate)
    if emptied:
        parts.exclude(RELEVANCE_GATE, len(kept))
        kept, used = [], 0
        parts.conflicts.clear()
        parts.relations.clear()
    suff = check_sufficiency(query, kept, parts)
    return ContextSnapshot(
        **base,
        items=tuple(kept),
        conflicts=_dedupe_conflicts(parts.conflicts),
        exclusions=tuple(sorted(parts.excluded.items())),
        insufficient=is_insufficient(kept, parts, suff),
        explanation=RELEVANCE_GATE_EMPTIED if emptied else _explain(kept, parts, suff),
        missing=suff.missing,
        content_chars=used,
        sources=tuple(parts.sources),
        abstain=parts.abstain,
        abstention_reason=parts.abstention_reason,
        relations=tuple(parts.relations),
        timings_ms=timings(),
        query_embedding=tuple(embedding),
    )


# ── Eval-only experiments (services/memory/snapshot_experiments.py) ──


async def _links_touching(tenant_id: str, ids: list[uuid.UUID]) -> list[tuple[Any, ...]]:
    """(source id, target id, link type, strength) of this tenant's typed links
    with either end in *ids*; the learned ASSOCIATED links left out. One query."""
    if not ids:
        return []
    stmt = (
        select(
            MemoryLink.source_memory_id,
            MemoryLink.target_memory_id,
            MemoryLink.link_type,
            MemoryLink.strength,
        )
        .where(MemoryLink.tenant_id == tenant_id)
        .where(or_(MemoryLink.source_memory_id.in_(ids), MemoryLink.target_memory_id.in_(ids)))
        .where(MemoryLink.link_type != LEARNED_LINK)
        .order_by(MemoryLink.source_memory_id, MemoryLink.target_memory_id, MemoryLink.link_type)
    )
    async with async_session() as s:
        return [tuple(r) for r in (await s.execute(stmt)).all()]


async def _memories_by_id(tenant_id: str, ids: list[uuid.UUID]) -> list[Any]:
    """This tenant's active memories with these ids, by id."""
    if not ids:
        return []
    stmt = (
        select(Memory)
        .options(defer(Memory.embedding))
        .where(Memory.tenant_id == tenant_id, Memory.id.in_(ids), Memory.status == "active")
        .order_by(Memory.id)
    )
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


def linked_memory_ok(m: Any, tenant_id: str, ref: datetime, recorded_ref: datetime) -> bool:
    """The checks a typed-link neighbour must pass to be pulled in (experiment C).

    The same ones every other memory item passes: this tenant's, active, not
    someone else's words (hostile), not replaced, valid at *ref* and known now.
    """
    own = str(getattr(m, "tenant_id", tenant_id)) == str(tenant_id)
    return (
        own
        and not is_excluded_from_agents(getattr(m, "trust_tier", None))
        and str(getattr(m, "status", "") or "") == "active"
        and getattr(m, "superseded_by", None) is None
        and retrieval.is_valid_at(m, ref)
        and retrieval.is_known_at(m, recorded_ref)
    )


async def _pull_linked(
    parts: _Parts,
    tenant_id: str,
    items: list[ContextItem],
    touching: list[tuple[Any, ...]],
    ref: datetime,
    budget: Budget,
    t: xp.Tunables = xp.DEFAULT_TUNABLES,
) -> list[ContextItem]:
    """Experiment C: the memories a typed link joins to a top hit, strongest link first."""
    have = {i.source_ref.id for i in items if i.source_ref.kind == "memory"}
    strength: dict[str, float] = {}
    for source, target, _type, value in touching:
        for end in (str(source), str(target)):
            if end not in have and _is_uuid(end):
                strength[end] = max(strength.get(end, 0.0), float(value or 0.0))
    want = sorted(strength, key=lambda x: (-strength[x], x))[: int(t.link_pull)]
    recorded_ref = datetime.now(UTC)
    out: list[ContextItem] = []
    for m in await _memories_by_id(tenant_id, [uuid.UUID(x) for x in want]):
        if not linked_memory_ok(m, tenant_id, ref, recorded_ref):
            continue
        retrieval._marked([m], xp.LINKED_EVIDENCE)
        item = memory_item(m, ref, budget)
        parts.add(item, memory_support_text(m), m)
        out.append(item)
    return out


def _memory_ids(items: list[ContextItem]) -> list[uuid.UUID]:
    return [uuid.UUID(i.source_ref.id) for i in items if i.source_ref.kind == "memory"]


def _confidences(parts: _Parts) -> dict[str, float]:
    out: dict[str, float] = {}
    for key, row in parts.rows.items():
        value = getattr(row, "confidence", None)
        if isinstance(value, int | float):
            out[key] = float(value)
    return out


async def _cosines(tenant_id: str, ids: list[uuid.UUID], vector: list[float]) -> dict[str, float]:
    """memory id -> cosine similarity of its stored vector to *vector* (this tenant's only).

    Empty when the read fails (no pgvector type, as under pytest): F then
    falls back to the fused search score and says so in the explanation.
    """
    if not ids:
        return {}
    try:
        similarity = 1 - Memory.embedding.cosine_distance(vector)
        stmt = (
            select(Memory.id, similarity)
            .where(Memory.tenant_id == tenant_id, Memory.id.in_(ids))
            .where(Memory.embedding.is_not(None))
            .order_by(Memory.id)
        )
        async with async_session() as s:
            return {str(r[0]): float(r[1]) for r in (await s.execute(stmt)).all()}
    except Exception as exc:  # noqa: BLE001 — eval-only; the fallback is reported
        logger.warning("Context snapshot experiment: cosine read failed (%s)", type(exc).__name__)
        return {}


#: G's probe embeddings per embedder: memory manager -> (embedding model, vectors).
#: The probes are fixed strings (no user content), so they are embedded once
#: per process and embedder, not on every snapshot.
_PROBE_CACHE: weakref.WeakKeyDictionary[Any, tuple[str, tuple[list[float], ...]]] = (
    weakref.WeakKeyDictionary()
)


def clear_probe_cache() -> None:
    """Forget the cached probe embeddings (the eval calls it when it swaps the embedder)."""
    _PROBE_CACHE.clear()


async def probe_vectors() -> tuple[list[float], ...]:
    """The embeddings of xp.HUB_PROBES, cached per memory manager and embedding model.

    A probe that cannot be embedded is left out and nothing is cached, so a
    later call tries again.
    """
    manager = runtime.get_memory_manager()
    model = str(getattr(settings, "embedding_model", ""))
    try:
        cached = _PROBE_CACHE.get(manager)
    except TypeError:  # not weak-referenceable: no cache
        cached = None
    if cached is not None and cached[0] == model:
        return cached[1]
    vectors = []
    for probe in xp.HUB_PROBES:
        vector = await manager.generate_embedding(probe)
        if vector:
            vectors.append(list(vector))
    out = tuple(vectors)
    if len(out) == len(xp.HUB_PROBES):
        with contextlib.suppress(TypeError):
            _PROBE_CACHE[manager] = (model, out)
    return out


async def _relevance(
    tenant_id: str,
    items: list[ContextItem],
    embedding: list[float],
    hub: bool,
    t: xp.Tunables = xp.DEFAULT_TUNABLES,
) -> dict[str, float]:
    """Experiment F (and G): item key -> cosine to the question, hub-adjusted under G.

    Embeds the fixed hub probes through the normal local path (no other model).
    """
    ids = _memory_ids(items)
    by_id = await _cosines(tenant_id, ids, embedding)
    if hub and by_id:
        probes: dict[str, list[float]] = {}
        for vector in await probe_vectors():
            for mid, value in (await _cosines(tenant_id, ids, vector)).items():
                probes.setdefault(mid, []).append(value)
        by_id = xp.hub_adjusted(by_id, probes, t=t)
    return {f"memory:{mid}": value for mid, value in by_id.items()}


def _experiment_filters(
    parts: _Parts,
    query: str,
    items: list[ContextItem],
    chosen: frozenset[str],
    as_of: datetime | None,
    protected: set[str],
    links: dict[str, set[str]],
    relevance: dict[str, float] | None = None,
    t: xp.Tunables = xp.DEFAULT_TUNABLES,
) -> list[ContextItem]:
    """B, C (the drop half), D and F in that order; each left-out item is counted."""
    if xp.QUERY_TYPE in chosen:
        types = xp.classify(query, as_of=as_of is not None)
        items, out, parts.asked = xp.query_type_filter(
            query, items, parts.support, types, protected
        )
        parts.exclude("experiment_query_type", len(out))
    if xp.LINKS in chosen:
        items, out = xp.drop_unlinked_neighbours(items, links, protected, t=t)
        parts.exclude("experiment_links", len(out))
    if xp.DEDUPE in chosen:
        ordered = xp.ranked(
            items, order_key, rank=xp.RANK in chosen, evidence=xp.EVIDENCE in chosen, t=t
        )
        items, out = xp.dedupe(ordered, protected, t=t)
        parts.exclude("experiment_dedupe", len(out))
    if xp.BUDGET in chosen:
        cut_t, held = t, set()
        if chosen & {xp.OVERVIEW, xp.DOMAIN} and xp.is_overview(query):
            if xp.OVERVIEW in chosen:
                cut_t = xp.overview_tunables(t)
            if xp.DOMAIN in chosen:
                held = _domain_held(parts, items, query)
        items, out = xp.adaptive_cut(items, protected | held, relevance, t=cut_t)
        parts.exclude("experiment_budget", len(out))
    return items


def _domain_held(parts: _Parts, items: list[ContextItem], query: str) -> set[str]:
    """Experiment K: the memory items tagged with a domain the question names."""
    tags = xp.domain_tags(xp.query_domains(query))
    if not tags:
        return set()
    held: set[str] = set()
    for item in items:
        row = parts.rows.get(item.source_ref.key())
        own = {
            str(x).strip().lower() for x in (getattr(row, "tags", None) or []) if isinstance(x, str)
        }
        if item.source_ref.kind == "memory" and own & tags:
            held.add(item.source_ref.key())
    return held


async def _undated_intentions(tenant_id: str, ref: datetime, limit: int) -> list[Any]:
    """Experiment H: this tenant's open intentions with no due time, newest first.

    Open (pending, nudged), not expired at *ref*, no trigger time and no
    expiry. The promise's ``due_by`` is JSON: :func:`undated_open` drops those
    (and checks the rest again) in Python.
    """
    stmt = (
        select(Intention)
        .options(defer(Intention.embedding))
        .where(Intention.tenant_id == tenant_id)
        .where(Intention.status.in_(OPEN_INTENTION_STATUSES))
        .where(Intention.trigger_time.is_(None), Intention.expires_at.is_(None))
        .order_by(Intention.created_at.desc(), Intention.id)
        .limit(int(limit))
    )
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


def undated_open(i: Any, tenant_id: str) -> bool:
    """Experiment H's checks, whatever the read returned: this tenant's, open, no due time."""
    return (
        str(getattr(i, "tenant_id", tenant_id)) == str(tenant_id)
        and str(getattr(i, "status", "")) in OPEN_INTENTION_STATUSES
        and intention_due(i) is None
    )


async def _pull_undated(
    parts: _Parts,
    tenant_id: str,
    query: str,
    embedding: list[float],
    items: list[ContextItem],
    types: frozenset[str],
    ref: datetime,
    budget: Budget,
    t: xp.Tunables,
) -> list[ContextItem]:
    """Experiment H: undated open intentions the question asks for, by kind, words or meaning."""
    have = {i.source_ref.key() for i in items}
    whole = xp.asks_for(query, types, xp.COMMITMENT) and not xp.asks_for_due(query)
    out: list[ContextItem] = []
    for i in await _undated_intentions(tenant_id, ref, t.side_pull):
        if f"intention:{i.id}" in have or not undated_open(i, tenant_id):
            continue
        item = intention_item(i, ref, budget, xp.UNDATED_INTENTION)
        support = intention_support_text(i, item)
        keep = whole or xp.supports(query, support)
        if not keep:
            vector = await runtime.get_memory_manager().generate_embedding(
                str(getattr(i, "content", "") or "")
            )
            similarity = xp.cosine(embedding, vector)
            keep = similarity is not None and similarity >= t.intention_floor
        if keep:
            parts.add(item, support)
            out.append(item)
    return out


async def _goal_memories(tenant_id: str, limit: int) -> list[Any]:
    """Experiment I: this tenant's active memories that may be goals, newest first."""
    stmt = (
        select(Memory)
        .options(defer(Memory.embedding))
        .where(Memory.tenant_id == tenant_id, Memory.status == "active")
        .where(Memory.superseded_by.is_(None))
        .where(
            or_(
                Memory.tags.overlap(sorted(xp.GOAL_TAGS)),
                Memory.properties["fact_type"].astext == xp.GOAL_FACT_TYPE,
            )
        )
        .order_by(Memory.created_at.desc(), Memory.id)
        .limit(int(limit))
    )
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


async def _pull_goals(
    parts: _Parts,
    tenant_id: str,
    query: str,
    items: list[ContextItem],
    types: frozenset[str],
    ref: datetime,
    budget: Budget,
    t: xp.Tunables,
) -> list[ContextItem]:
    """Experiment I: goal records the question asks for as a whole, or whose words support it.

    The same checks as C's pulls (linked_memory_ok): this tenant's, active,
    not hostile, not replaced, valid now.
    """
    have = {i.source_ref.key() for i in items}
    whole = xp.asks_for(query, types, xp.GOAL)
    recorded_ref = datetime.now(UTC)
    out: list[ContextItem] = []
    for m in await _goal_memories(tenant_id, int(t.goal_pull) * 3):
        if len(out) >= int(t.goal_pull):
            break
        if f"memory:{m.id}" in have or not linked_memory_ok(m, tenant_id, ref, recorded_ref):
            continue
        fact_type = _props(m).get("fact_type")
        if not xp.is_goal_memory(getattr(m, "tags", None), fact_type, str(m.content or "")):
            continue
        support = memory_support_text(m)
        if not (whole or xp.supports(query, support)):
            continue
        retrieval._marked([m], xp.GOAL_RECORD)
        item = memory_item(m, ref, budget)
        parts.add(item, support, m)
        out.append(item)
    return out


#: L's read: constant patterns (never the question's words) for blocker and
#: dependency records; xp.is_blocker_text decides in Python.
_BLOCKER_LIKE = (
    "%block%",
    "%waiting%",
    "%depend%",
    "%stuck%",
    "%held up%",
    "%on hold%",
    "%still has not%",
    "%thadai%",
    "%kaathiru%",
    "%nikku%",
    "%தடை%",
    "%தடங்கல%",
    "%காத்திரு%",
    "%சார்ந்து%",
)


async def _blocker_memories(tenant_id: str, limit: int) -> list[Any]:
    """Experiment L: this tenant's active memories that may be blockers, newest first."""
    stmt = (
        select(Memory)
        .options(defer(Memory.embedding))
        .where(Memory.tenant_id == tenant_id, Memory.status == "active")
        .where(Memory.superseded_by.is_(None))
        .where(
            or_(
                Memory.tags.overlap(sorted(xp.BLOCKER_TAGS)),
                *(Memory.content.ilike(p) for p in _BLOCKER_LIKE),
            )
        )
        .order_by(Memory.created_at.desc(), Memory.id)
        .limit(int(limit))
    )
    async with async_session() as s:
        return list((await s.execute(stmt)).scalars().all())


def _newer(a: Any, b: Any) -> bool:
    """Whether *a* was recorded after *b*."""
    ta, tb = retrieval.recorded_time_of(a), retrieval.recorded_time_of(b)
    return ta is not None and tb is not None and ta > tb


def _blocker_joins(touching: list[tuple[Any, ...]], ids: set[str]) -> dict[str, set[str]]:
    """Blocker id -> the memory ids a typed link (not CONTRADICTS) joins it to."""
    joined: dict[str, set[str]] = {}
    for source, target, link_type, *_ in touching:
        a, b = str(source), str(target)
        if str(link_type) == CONTRADICTS or a == b:
            continue
        if a in ids:
            joined.setdefault(a, set()).add(b)
        if b in ids:
            joined.setdefault(b, set()).add(a)
    return joined


def blocker_resolved(blocker: Any, pool: dict[str, Any], joined: dict[str, set[str]]) -> bool:
    """Experiment L: whether a newer record in *pool* says *blocker* is over.

    Joined to it by a typed link and saying it is over, or (unlinked) sharing
    its blocker/dependency tag and subject words (snapshot_experiments.resolves).
    """
    linked = joined.get(str(blocker.id), set())
    for r in pool.values():
        if str(r.id) == str(blocker.id) or not _newer(r, blocker):
            continue
        text_ = str(r.content or "")
        if str(r.id) in linked and xp.is_resolved_text(text_):
            return True
        if xp.resolves(text_, getattr(r, "tags", None), blocker):
            return True
    return False


async def _pull_blockers(
    parts: _Parts,
    tenant_id: str,
    query: str,
    items: list[ContextItem],
    ref: datetime,
    budget: Budget,
    t: xp.Tunables,
) -> list[ContextItem]:
    """Experiment L: current, unresolved blocker and dependency records (see the module doc).

    The same checks as C's pulls (linked_memory_ok) for a blocker and for any
    record that resolves one (:func:`blocker_resolved`).
    """
    have = {i.source_ref.key() for i in items}
    recorded_ref = datetime.now(UTC)
    rows = [
        m
        for m in await _blocker_memories(tenant_id, int(t.blocker_pull) * 5)
        if linked_memory_ok(m, tenant_id, ref, recorded_ref)
    ]
    blockers = [
        m for m in rows if xp.is_blocker_text(getattr(m, "tags", None), str(m.content or ""))
    ]
    if not blockers:
        return []
    joined = _blocker_joins(
        await _links_touching(tenant_id, [m.id for m in blockers]), {str(m.id) for m in blockers}
    )
    pool = {str(m.id): m for m in rows}
    missing = {x for ends in joined.values() for x in ends if x not in pool and _is_uuid(x)}
    for m in await _memories_by_id(tenant_id, [uuid.UUID(x) for x in sorted(missing)]):
        if linked_memory_ok(m, tenant_id, ref, recorded_ref):
            pool[str(m.id)] = m
    whole = not xp.blocker_subject(query)
    out: list[ContextItem] = []
    for m in blockers:
        if len(out) >= int(t.blocker_pull):
            break
        if f"memory:{m.id}" in have or blocker_resolved(m, pool, joined):
            continue
        support = memory_support_text(m)
        if not (whole or xp.supports(query, support)):
            continue
        retrieval._marked([m], xp.BLOCKER_RECORD)
        item = memory_item(m, ref, budget)
        parts.add(item, support, m)
        out.append(item)
    return out


async def _experiment_cut(
    parts: _Parts,
    tenant_id: str,
    query: str,
    embedding: list[float],
    ref: datetime,
    as_of: datetime | None,
    budget: Budget,
    chosen: frozenset[str],
    t: xp.Tunables = xp.DEFAULT_TUNABLES,
    *,
    mode: str = "",
) -> tuple[list[ContextItem], int, int]:
    """The candidates cut and ordered by the experiments *chosen*, with *t*'s values.

    *mode* names the precision mode they came from ("" for the eval's own
    choice); it only changes the explanation's note.

    Then the same hard budget. Typed links are read once over all candidates:
    a CONTRADICTS link among them is a conflict whether or not both sides
    survive the cut, and relations are only those between kept items.
    """
    with parts.timed("experiments"):
        items = list(parts.items)
        seeds = xp.link_seeds(items, order_key, t.link_seeds)
        touching: list[tuple[Any, ...]] = []
        if xp.LINKS in chosen:
            touching = await _links_touching(tenant_id, _memory_ids(seeds))
            # Not for an as_of question: a link says nothing about when its
            # end was true, so the pull would need the history reads retrieve does.
            if as_of is None:
                items += await _pull_linked(parts, tenant_id, items, touching, ref, budget, t)
        if chosen & {xp.UNDATED, xp.GOALS} and as_of is None:
            # Not for an as_of question either: these reads know only what is open now.
            types = xp.classify(query)
            if xp.UNDATED in chosen:
                items += await _pull_undated(
                    parts, tenant_id, query, embedding, items, types, ref, budget, t
                )
            if xp.GOALS in chosen:
                items += await _pull_goals(parts, tenant_id, query, items, types, ref, budget, t)
        if xp.BLOCKERS in chosen and as_of is None and xp.asks_for_blockers(query):
            items += await _pull_blockers(parts, tenant_id, query, items, ref, budget, t)
        rows = await _typed_links(tenant_id, _memory_ids(items))
        _, linked_conflicts = links_to_context(rows, items)
        protected: set[str] = set()
        if xp.EVIDENCE in chosen:
            protected = xp.conflict_sides(parts.conflicts + linked_conflicts)
        links = xp.linked_to(touching, {i.source_ref.id for i in seeds})
        relevance = None
        if xp.BUDGET in chosen:
            relevance = await _relevance(tenant_id, items, embedding, xp.HUB in chosen, t)
            if not relevance:
                parts.notes.append("Experiment F had no cosine; it cut on the fused search score.")
        items = _experiment_filters(
            parts, query, items, chosen, as_of, protected, links, relevance, t
        )
        order = xp.ranked(
            items,
            order_key,
            rank=xp.RANK in chosen,
            evidence=xp.EVIDENCE in chosen,
            confidence=_confidences(parts),
            t=t,
        )
    position = {i.source_ref.key(): n for n, i in enumerate(order)}
    kept, used, over = apply_budget(order, budget, key=lambda i: position[i.source_ref.key()])
    with parts.timed("relations"):
        relations, _ = links_to_context(rows, kept)
        parts.relations += relations
        parts.conflicts += linked_conflicts
    if mode:
        parts.notes.append(f"Precision mode {mode}: {', '.join(xp.letters(chosen))}.")
    else:
        parts.notes.append(f"Eval-only experiments on: {', '.join(xp.letters(chosen))}.")
    return kept, used, over


async def shadow_snapshot(
    tenant_id: str,
    message: str,
    history: list[dict[str, Any]] | None = None,
    *,
    timeout: float | None = None,
) -> tuple[ContextSnapshot | None, dict[str, Any]]:
    """(the snapshot or None, its compact form for the trace), time-boxed; never raises.

    A failure or timeout is logged (no content), the snapshot is None and
    the compact form is ``{"error": <type>}``. Either way it carries ``ms``.
    """
    started = time.monotonic()
    snap: ContextSnapshot | None = None
    try:
        with tenant_scope(tenant_id):
            snap = await asyncio.wait_for(
                assemble_context(search_text(message, history)), timeout or SHADOW_TIMEOUT_S
            )
        out = snap.compact()
    except Exception as exc:  # noqa: BLE001 — shadow mode must never cost the turn
        logger.warning("Context snapshot (shadow) failed: %s", type(exc).__name__)
        snap = None
        out = {"error": type(exc).__name__}
    out["ms"] = round((time.monotonic() - started) * 1000)
    return snap, out


async def shadow_compact(
    tenant_id: str,
    message: str,
    history: list[dict[str, Any]] | None = None,
    *,
    timeout: float | None = None,
) -> dict[str, Any]:
    """The compact snapshot for a turn's trace, time-boxed; never raises.

    Shadow mode (settings.context_snapshot_shadow): the kernel runs this
    (through services/memory/changes.py shadow_trace) next to the memory
    block and keeps the result in the turn trace. The prompt is not changed.
    A failure or timeout is logged (no content) and recorded as
    ``{"error": <type>}``.
    """
    return (await shadow_snapshot(tenant_id, message, history, timeout=timeout))[1]


# ── Precision-mode shadow comparison (settings.context_precision_shadow) ──

#: Format of the trace's ``context_precision`` record (:func:`precision_comparison`).
PRECISION_COMPARE_FORMAT = 1
#: The error when the turn's default snapshot failed: nothing to compare with.
NO_BASELINE = "no_baseline"


def precision_comparison(
    default: ContextSnapshot, moded: ContextSnapshot, mode_name: str
) -> dict[str, Any]:
    """The trace record comparing a precision-mode snapshot with the default one.

    References, labels and counts only, the same item form as
    :meth:`ContextSnapshot.compact` (``ref``, labels, ``fp``, ``rec``, ``due``):
    no content, no query, no missing terms, no explanation. ``kept`` and
    ``dropped`` are the default snapshot's refs in its order, split by whether
    the mode kept them; ``added`` the mode's refs the default did not have
    (typed-link pulls), in the mode's order.
    """
    base_refs = [i.source_ref.key() for i in default.items]
    mode_refs = [i.source_ref.key() for i in moded.items]
    in_mode, in_base = set(mode_refs), set(base_refs)
    kept = [r for r in base_refs if r in in_mode]
    dropped = [r for r in base_refs if r not in in_mode]
    added = [r for r in mode_refs if r not in in_base]
    return {
        "v": PRECISION_COMPARE_FORMAT,
        "mode": mode_name,
        "experiments": xp.letters(xp.MODES[mode_name].experiments),
        "items": moded.compact()["items"],
        "counts": {
            "default": len(base_refs),
            "mode": len(mode_refs),
            "kept": len(kept),
            "dropped": len(dropped),
            "added": len(added),
        },
        "kept": kept,
        "dropped": dropped,
        "added": added,
        "exclusions": dict(moded.exclusions),
        "timings_ms": dict(moded.timings_ms),
    }


async def shadow_precision(
    tenant_id: str,
    message: str,
    history: list[dict[str, Any]] | None,
    mode_name: str,
    default: ContextSnapshot | None,
    *,
    timeout: float = SHADOW_PRECISION_TIMEOUT_S,
) -> dict[str, Any]:
    """The turn's snapshot under precision mode *mode_name*, compared with *default*.

    Shadow only (settings.context_precision_shadow, inside
    context_snapshot_shadow's personal and local gate): kept in the turn
    trace as ``context_precision``, never in the prompt. Built for the same
    question, with the same query embedding and at the same reference time
    as *default*, time-boxed to *timeout* (its own box,
    SHADOW_PRECISION_TIMEOUT_S), and it never raises: a failure, a timeout,
    an unknown mode, or a missing or degraded default snapshot (nothing to
    compare with: ``no_baseline``) is logged (no content) and recorded as
    ``{"error": <type>}``.
    Either way it carries ``mode`` (a known mode name, else "other") and ``ms``.
    """
    started = time.monotonic()
    known = (mode_name or "").strip().lower()
    out: dict[str, Any]
    try:
        picked = xp.mode(known)
        if picked is None:
            raise ValueError("no precision mode")
        if default is None or default.degraded:
            out = {"error": NO_BASELINE}
        else:
            if timeout <= 0:
                raise TimeoutError
            ref = datetime.fromisoformat(default.reference_time) if default.reference_time else None
            with tenant_scope(tenant_id):
                moded = await asyncio.wait_for(
                    assemble_context(
                        search_text(message, history),
                        now=ref,
                        mode=picked.name,
                        query_embedding=default.query_embedding,
                    ),
                    timeout,
                )
            out = precision_comparison(default, moded, picked.name)
    except Exception as exc:  # noqa: BLE001 — shadow mode must never cost the turn
        logger.warning("Context precision (shadow) failed: %s", type(exc).__name__)
        out = {"error": type(exc).__name__}
    out.setdefault("mode", known if known in xp.MODES else "other")
    out["ms"] = round((time.monotonic() - started) * 1000)
    return out


__all__ = [
    "Budget",
    "ContextConflict",
    "ContextItem",
    "ContextRelation",
    "ContextSnapshot",
    "SourceRef",
    "assemble_context",
    "fingerprint",
    "normalise_text",
    "precision_comparison",
    "shadow_compact",
    "shadow_precision",
    "shadow_snapshot",
    "without_timings",
]
