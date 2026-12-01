"""Why a run did not climb: measurement only, it never changes a route.

race-app docs/research/2026-11-29-router-v2/04-decision.md, "Build now --
measurement only", item 1. Every dispatch that does not land gets
``properties.climb`` on its outcome row:

* ``failure_class`` -- ``capability`` (the model could not do it: a
  capability gate failed, it never edited, it looped or ran out of rounds),
  ``policy`` (a policy gate refused it -- secrets, test weakening, scope,
  tampering -- or a reviewer objected) or ``infra`` (budget, sandbox, restart,
  timeout, unavailable model, a check that could not run). None for an
  outcome that is not a failure (``no_changes``).
* ``would_climb`` -- the cascade rule we *would* apply (study B): climb on a
  capability failure when a higher rung exists. Shadow only.
* ``blocked_by`` -- why it did not: ``pinned``, ``cap``, ``policy``,
  ``unavailable``, ``top`` or ``off_ladder`` (a refused climb the ladder
  logged wins; else the pin, else the ladder being off).

and a pinned dispatch also gets ``properties.pin_override``: the tier the pin
started it on next to the shadow tier (``same`` / ``shadow_cheaper`` /
``shadow_dearer`` / ``off_ladder``). All pure functions; the dispatcher's
``LadderMixin._outcome_row`` calls :func:`explain` and :func:`pin_override`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from life_graph.services.dev import egress_audit, failure_causes

if TYPE_CHECKING:
    from collections.abc import Mapping

CAPABILITY, POLICY, INFRA = "capability", "policy", "infra"
#: ``blocked_by`` values.
PINNED, CAP, BLOCK_POLICY, UNAVAILABLE, TOP, OFF_LADDER = (
    "pinned",
    "cap",
    "policy",
    "unavailable",
    "top",
    "off_ladder",
)
BLOCKS = (PINNED, CAP, BLOCK_POLICY, UNAVAILABLE, TOP, OFF_LADDER)

#: Gates whose failure is a refusal, never a reason to try a stronger model.
POLICY_GATES = frozenset(
    {
        "no_secrets_in_diff",
        "no_high_entropy_in_diff",
        "no_vulnerable_deps_in_diff",
        "no_test_weakening",
        "diff_within_scope",
        "worktree_intact",
        "no_diff_in_plan",
    }
)
#: failure_causes keys that are the machine's fault, not the model's.
_INFRA_CAUSES = frozenset(
    {
        "budget_exhausted",
        "sandbox_unavailable",
        "egress_refused",
        "interrupted",
        "timeout",
        "model_unavailable",
        "cancelled",
        "plan_not_run",
    }
)
#: Outcomes that are not failures of the work (nothing to climb for).
NOT_FAILURES = ("landed", "succeeded", "no_changes")
_TIER_ORDER = {"cheap": 0, "balanced": 1, "best": 2}

_CAP_WORDS = ("cap reached", "could not be counted", "budget:", "per-task cost cap", "subscription")
# "vram:": over the local VRAM budget (services/llm/vram_budget.py).
_POLICY_WORDS = ("metered", "autonomy is paused", "escalation is off", "vram:")


def block_of(blocked: str | None) -> str | None:
    """The ``blocked_by`` class of a refusal text (``_rung_blocker`` / ``_climb``)."""
    low = (blocked or "").lower()
    if not low:
        return None
    if "pinned" in low or "persona pins" in low or "persona's own driver" in low:
        return PINNED
    if any(w in low for w in _CAP_WORDS):
        return CAP
    if any(w in low for w in _POLICY_WORDS):
        return BLOCK_POLICY
    if "already the top" in low:
        return TOP
    if "not on the ladder" in low:
        return OFF_LADDER
    return UNAVAILABLE


def failure_class(
    *,
    outcome: str,
    error: str | None,
    failed_gates: list[str],
    inconclusive: bool,
    review_verdict: str | None,
    metadata: Mapping[str, Any] | None = None,
) -> str | None:
    """capability | policy | infra for a run that did not land; None otherwise.

    An egress refusal (``ERR_PROXY_TUNNEL`` in the error, or the task's egress
    proxy refusing an allowlisted host in ``metadata.runtime.egress_audit``)
    is infra whatever else the run shows: the model never reached its API.
    """
    if outcome in NOT_FAILURES:
        return None
    if egress_audit.infra_reason(error, metadata):
        return INFRA
    if any(g in POLICY_GATES for g in failed_gates):
        return POLICY
    if failed_gates:
        return CAPABILITY
    if outcome in ("budget_denied", "parked", "error") or inconclusive:
        return INFRA
    if review_verdict == "objected":
        return POLICY
    cause = failure_causes.classify(status="failed", error=error)["cause"]
    return INFRA if cause in _INFRA_CAUSES else CAPABILITY


def _refused(escalations: list[dict[str, Any]]) -> dict[str, Any] | None:
    for e in reversed(escalations or []):
        if not e.get("to") and (e.get("blocked") or e.get("block")):
            return e
    return None


def explain(
    *,
    outcome: str,
    error: str | None,
    failed_gates: list[str],
    inconclusive: bool,
    review_verdict: str | None,
    escalations: list[dict[str, Any]],
    pinned: bool,
    pin_allows_escalation: bool,
    ladder_enabled: bool,
    final_index: int | None,
    ladder_size: int,
    metadata: Mapping[str, Any] | None = None,
) -> dict[str, Any] | None:
    """``properties.climb`` for a run that did not land (None for one that did)."""
    if outcome in ("landed", "succeeded"):
        return None
    cls = failure_class(
        outcome=outcome,
        error=error,
        failed_gates=failed_gates,
        inconclusive=inconclusive,
        review_verdict=review_verdict,
        metadata=metadata,
    )
    has_higher = final_index is not None and final_index < ladder_size - 1
    would = cls == CAPABILITY and has_higher
    refused = _refused(escalations)
    blocked: str | None = None
    detail: str | None = None
    if refused is not None:
        blocked = refused.get("block") or block_of(refused.get("blocked"))
        detail = str(refused.get("blocked") or "")[:300] or None
    elif cls == CAPABILITY:
        if final_index is None:
            blocked = OFF_LADDER
        elif not has_higher:
            blocked = TOP
        elif pinned and not pin_allows_escalation:
            blocked = PINNED
        elif not ladder_enabled:
            blocked, detail = BLOCK_POLICY, "escalation is off"
        else:
            # A capability failure that never reached the bounce (the driver
            # run failed, so verification and the ladder were skipped).
            blocked, detail = BLOCK_POLICY, "failed before verification: no bounce"
    return {
        "would_climb": would,
        "failure_class": cls,
        "blocked_by": blocked,
        **({"detail": detail} if detail else {}),
    }


def pin_override(start_tier: str | None, shadow_tier: str | None) -> dict[str, Any]:
    """The pinned start tier vs the shadow tier (``properties.pin_override``)."""
    a, b = _TIER_ORDER.get(start_tier or ""), _TIER_ORDER.get(shadow_tier or "")
    if a is None or b is None:
        direction = OFF_LADDER
    elif a == b:
        direction = "same"
    else:
        direction = "shadow_cheaper" if b < a else "shadow_dearer"
    return {"start_tier": start_tier, "shadow_tier": shadow_tier, "direction": direction}
