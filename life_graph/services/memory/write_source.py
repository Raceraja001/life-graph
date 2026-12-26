"""Who wrote a memory, and the trace of a write that was folded into another.

Shared by write_guard.py and novelty.py. No service imports, so the ingest
pipeline can use it without an import cycle.
"""

from __future__ import annotations

from typing import Any

from life_graph.core.trust import TrustTier

#: References kept in ``properties.folded`` (the count keeps going).
FOLDED_KEEP = 20


def source_key(source_type: str | None) -> str:
    """The cap/fold key for a write: its declared source, normalised."""
    return (source_type or "unknown").strip().lower()[:64] or "unknown"


def is_owner_write(tier: str) -> bool:
    """Owner-authored = the server gave it the ``self`` tier (owner ingress + owner surface)."""
    return tier == TrustTier.SELF.value


def folded_properties(
    props: dict[str, Any] | None, ref: dict[str, Any], keep: int = FOLDED_KEEP
) -> dict[str, Any]:
    """*props* with *ref* appended to ``folded`` (last *keep*) and ``folded_count`` + 1."""
    out = dict(props or {})
    refs = [*list(out.get("folded") or []), ref][-keep:]
    out["folded"] = refs
    out["folded_count"] = int(out.get("folded_count") or 0) + 1
    return out
