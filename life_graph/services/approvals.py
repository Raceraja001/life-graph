"""Approvals service — the unified human-in-the-loop queue.

Lists pending items and resolves them, running the source subsystem's real
side-effect on approve. Today it reconciles ``self_improving`` optimization
runs awaiting review into the feed; other producers (merges, contradictions,
weekly review) write ``approvals`` rows directly as they are added.

See docs/specs/approvals-feed.md.
"""

from __future__ import annotations

import logging
import time
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select, update

from life_graph.autonomy.approvals.service import FEED_STATUS_FOR
from life_graph.config import settings
from life_graph.core.events import EventType, event_bus
from life_graph.core.tenant import get_scoped
from life_graph.models.db import Approval, Memory, Project
from life_graph.self_improving.models import OptimizationRun, PromptVersion
from life_graph.services.approval_delegation import DELEGABLE_KINDS
from life_graph.services.dev import (
    flaky_ci,
    objection_override,
    product_spec_flow,
    review_lessons,
    task_events,
    teams,
)
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.autonomy_policy import with_policy_note
from life_graph.services.dev.deploy import flow as release_flow
from life_graph.services.dev.github_pr import FailingChecksError
from life_graph.services.dev.local_merge import pr_mode
from life_graph.services.dev.outcome_log import DECIDERS, decided_by_for
from life_graph.services.dev.outcomes import DevOutcomeRecorder
from life_graph.services.dev.site import flow as site_flow
from life_graph.services.dev.ui_mockup_decision import apply_decision, reason_of
from life_graph.services.memory import links, supersession
from life_graph.services.notifications.decision_hash import decision_hash, matches

if TYPE_CHECKING:
    from collections.abc import Callable

    from sqlalchemy.ext.asyncio import AsyncSession

    from life_graph.services.approval_delegation import Grant

logger = logging.getLogger(__name__)

# reconcile_promotions() used to run unconditionally on every list_approvals()
# call — 2 extra DB round trips on every GET /approvals for state that only
# actually changes once a day (the self_improving nightly cron is the only
# thing that sets OptimizationRun.status='needs_review'). A short per-tenant
# TTL skip is enough to eliminate nearly all of that redundant work; a new
# promotion still surfaces within one TTL window of the cron run finishing.
_RECONCILE_TTL_SECONDS = 60.0
_last_reconciled: dict[str, float] = {}

# How long an approved deploy command may run before it is stopped.
DEPLOY_TIMEOUT_SECONDS = 600
# After SIGKILL to a timed-out command's group: how long to wait to reap it.
_REAP_TIMEOUT_SECONDS = 10


class ApprovalAlreadyResolvedError(Exception):
    """Raised when approve/reject is called on an already-resolved item."""


class ApprovalActionError(Exception):
    """The approve side-effect failed; the item stays pending. Message is user-safe."""


class ApprovalReasonRequiredError(ValueError):
    """A reject of this kind needs the owner's reason (the API answers 422). Nothing decided."""


class ApprovalNeedsRetryError(ApprovalAlreadyResolvedError):
    """An earlier attempt failed part-way or its outcome is unknown.

    Running it again could do the side effect twice (a second deploy), so a
    plain approve is refused; the owner checks what happened and approves
    again with ``retry=True``. A subclass of the "already resolved" error so
    every caller already answers it as a conflict (409 / "Already ...").
    """


class ApprovalConflictError(ApprovalAlreadyResolvedError):
    """The other approval store already decided this item the other way.

    An ``autonomous_action`` row copies an autonomy-queue entry; when that
    entry was already rejected (or went stale) an approve here, or already
    approved a reject here, would report a decision that did not happen.
    Answered as 409 like an already-resolved item; the message says which
    store decided what.
    """


class ApprovalStaleError(Exception):
    """What the approval decides changed since the caller looked at it.

    Raised when a decision carries the hash of what the owner was shown
    (``expected_hash``; services/notifications/decision_hash.py) and the
    approval's current hash differs -- a continued task moved its PR's
    commits, say. The item stays pending; the owner reviews it again (409).
    """


# ── At-most-once execution (audit P0, 2026-11-20) ──────────────────────────
#
# Kinds whose approve side effect reaches outside this database transaction:
# git push / gh, a deploy command, dev tasks or autonomy actions committed by
# their own sessions. Rolling back the approval does not undo them, so before
# one runs an execution claim is committed on the row
# (``payload["execution"]``, state "started"). If the process dies before the
# final commit the row is still pending, but the claim says an attempt began:
# nothing runs it again on its own (not a plain approve, not the auto-merge
# sweep), and :func:`flag_stale_claims` turns it into "unknown" and tells the
# owner. The other kinds only change rows in this same transaction, so a crash
# rolls their effect back together with the status: they need no claim.
#
# The claim lives in ``payload``, not in a new ``status`` value: every client
# (dashboard, life-graph-ui, the phone app, Telegram /pending, MCP
# list_approvals) lists and offers decisions on ``status == 'pending'``, and an
# item in a new status would vanish from all of them exactly when it needs the
# owner's attention; ``ck_approvals_status`` would also need a migration.
DURABLE_CLAIM_KINDS = frozenset(
    {
        "driver_pr",
        "driver_merge",
        "driver_deploy",
        "driver_plan",
        "driver_objection",
        "autonomous_action",
    }
)
# Re-running is harmless and detects "already done": pushing the same commit,
# finding the open PR, merging an already-merged PR (github_pr.py, local_merge.py).
# driver_objection reuses its task branch when it already holds the kept change
# (services/dev/objection_override.prepare_landing), then runs driver_pr's path.
IDEMPOTENT_KINDS = frozenset({"driver_pr", "driver_merge", "driver_objection"})
# ApprovalActionError is only raised before anything was done (payload or
# project checks), so a "failed" attempt is safe to run again.
FAILS_BEFORE_EFFECT_KINDS = frozenset({"driver_plan"})
# Design taste and what a product must do are the owner's (race-app
# ui-design-capability wave 2; PRODUCT_AUTOMATION_PLAN decision 1), and so is every
# production release (decision 3, services/dev/deploy/flow.py): a delegate may
# neither approve nor reject these, whatever key it holds.
OWNER_ONLY_KINDS = frozenset({"ui_mockup", "product_spec", site_flow.KIND, release_flow.KIND})
# A reject of these must say why: the reason is what the next attempt works from.
REASON_REQUIRED_KINDS = frozenset({"ui_mockup", "product_spec", site_flow.KIND})
# A "started" claim older than this cannot still be running: every side effect
# is bounded well below it (a deploy: DEPLOY_TIMEOUT_SECONDS + smoke + a
# 600 s rollback; gh calls 120 s each; an agent task 280 s).
STALE_CLAIM_SECONDS = 3600


class ApprovalService:
    """Business logic for the unified approvals feed."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # ── Read ──────────────────────────────────────────────────

    async def list_approvals(
        self, tenant_id: str, status: str = "pending", limit: int = 100
    ) -> list[dict[str, Any]]:
        """Reconcile producers (at most once per TTL window), then return
        approvals (newest first)."""
        now = time.monotonic()
        last = _last_reconciled.get(tenant_id)
        if last is None or now - last >= _RECONCILE_TTL_SECONDS:
            await self.reconcile_promotions(tenant_id)
            _last_reconciled[tenant_id] = now

        query = select(Approval).where(Approval.tenant_id == tenant_id)
        if status != "all":
            query = query.where(Approval.status == status)
        query = query.order_by(Approval.created_at.desc()).limit(limit)

        rows = (await self.session.execute(query)).scalars().all()
        return [self._serialize(r) for r in rows]

    @staticmethod
    def _serialize(a: Approval) -> dict[str, Any]:
        return {
            "id": str(a.id),
            "kind": a.kind,
            "title": a.title,
            "detail": a.detail,
            "status": a.status,
            "source": a.source,
            # Producers stash kind-specific extras here (e.g. the
            # AutonomousApprovalProducer's risk_level) — passed through so the
            # mobile feed can render a risk badge without a dedicated endpoint.
            "payload": a.payload or {},
            "created_at": a.created_at.isoformat() if a.created_at else None,
            # Who decided (dashboard, or "phone:<device>") and when; None while pending.
            "resolved_by": a.resolved_by,
            "resolved_at": a.resolved_at.isoformat() if a.resolved_at else None,
        }

    # ── Producer: self_improving promotions ───────────────────

    async def reconcile_promotions(self, tenant_id: str) -> None:
        """Upsert optimization runs in ``needs_review`` into the feed.

        Idempotent on ``(tenant_id, source, source_ref)`` — existing rows are
        skipped, so pre-existing runs surface exactly once.
        """
        existing = set(
            (
                await self.session.execute(
                    select(Approval.source_ref).where(
                        Approval.tenant_id == tenant_id,
                        Approval.source == "self_improving",
                    )
                )
            )
            .scalars()
            .all()
        )

        runs = (
            (
                await self.session.execute(
                    select(OptimizationRun).where(
                        OptimizationRun.tenant_id == tenant_id,
                        OptimizationRun.status == "needs_review",
                    )
                )
            )
            .scalars()
            .all()
        )

        added = False
        for run in runs:
            ref = str(run.id)
            if ref in existing:
                continue
            self.session.add(
                Approval(
                    tenant_id=tenant_id,
                    kind="promotion",
                    source="self_improving",
                    source_ref=ref,
                    title=f"Promote {run.task_type} prompt to active",
                    detail=self._promotion_detail(run),
                    payload={
                        "candidate_version_id": run.candidate_version_id,
                        "previous_version_id": run.previous_version_id,
                        "task_type": run.task_type,
                        "candidate_accuracy_pct": _num(run.candidate_accuracy_pct),
                        "previous_accuracy_pct": _num(run.previous_accuracy_pct),
                    },
                )
            )
            added = True

        if added:
            await self.session.flush()

    @staticmethod
    def _promotion_detail(run: OptimizationRun) -> str:
        cand = run.candidate_accuracy_pct
        prev = run.previous_accuracy_pct
        if cand is not None and prev is not None:
            return f"optimizer · {cand}% candidate vs {prev}% current"
        if cand is not None:
            return f"optimizer · {cand}% candidate"
        return "optimizer · candidate prompt awaiting review"

    # ── Resolve ───────────────────────────────────────────────

    async def resolve(
        self,
        tenant_id: str,
        approval_id: str,
        decision: str,
        note: str | None = None,
        resolved_by: str | None = None,
        *,
        retry: bool = False,
        durable_claim: bool = True,
        decided_by: str | None = None,
        expected_hash: str | None = None,
        delegation: Grant | None = None,
    ) -> dict[str, Any]:
        """Approve or reject an item; run its side-effect on approve.

        ``expected_hash``, when given, is the decision hash the caller was
        shown (services/notifications/decision_hash.py); it is checked under
        the row lock, and a mismatch raises :class:`ApprovalStaleError` with
        nothing decided.

        ``decided_by`` (``owner`` | ``delegate``) is stored as
        ``payload.decided_by``: who made the decision, which the outcome log's
        calibration reads (services/dev/outcome_log.py). Default: worked out
        from ``resolved_by`` (``decided_by_for``).

        ``delegation`` is an owner-granted rule the API checked just now for
        this approval (services/approval_delegation.grant_for). Only with one
        may a delegate approve a delegable owner-only kind (``driver_objection``);
        it is recorded as ``payload.delegation`` and in the note.

        For :data:`DURABLE_CLAIM_KINDS` an approve commits an execution claim
        on the row first (this commits the caller's session), runs the side
        effect outside that short transaction, and leaves the final commit to
        the caller as before. ``retry`` is the owner's explicit "run it again"
        for an item whose earlier attempt failed part-way or never reported
        back. ``durable_claim=False`` is only for a caller that filed the
        approval in its own still-uncommitted transaction (the dispatcher's
        plan auto-approval): there is no committed row to claim, and if that
        transaction rolls back the approval never existed to be approved again.

        Raises:
            LookupError: no such approval for this tenant.
            ApprovalAlreadyResolved: item is not pending, or an attempt is running.
            ApprovalNeedsRetryError: an earlier attempt's outcome needs checking.
            ApprovalActionError: the side effect failed (recorded on the claim).
        """
        try:
            pk = uuid.UUID(str(approval_id))
        except (ValueError, TypeError):
            raise LookupError(approval_id) from None

        appr = await self.session.get(Approval, pk)
        if appr is None or appr.tenant_id != tenant_id:
            raise LookupError(approval_id)
        await self._claim(appr)
        if appr.status != "pending":
            raise ApprovalAlreadyResolvedError(appr.status)

        if expected_hash is not None and not matches(expected_hash, await decision_hash(appr)):
            raise ApprovalStaleError(str(appr.id))
        approve = decision == "approve"
        _check_execution(appr, approve, retry)
        who = decided_by if decided_by in DECIDERS else decided_by_for(resolved_by)
        if appr.kind in OWNER_ONLY_KINDS and who != "owner":
            raise review_lessons.OwnerOnlyApprovalError(
                f"Only the owner decides a {appr.kind} approval (product and design "
                "decisions are not delegated); a delegate cannot approve or reject it."
            )
        if not approve and appr.kind in REASON_REQUIRED_KINDS and not reason_of(note):
            raise ApprovalReasonRequiredError(f"Rejecting a {appr.kind} needs a reason.")
        # A change to the rules agents follow (review lessons into AGENTS.md)
        # lands only on the owner's own approval (services/dev/review_lessons.py).
        delegated = _covers(delegation, appr, approve, who)
        if approve and who != "owner":
            # Overruling a reviewer's objection is the person's call alone
            # (services/dev/objection_override.py), unless the person delegated
            # this one ahead of time (services/approval_delegation.py).
            if appr.kind == objection_override.KIND and not delegated:
                raise review_lessons.OwnerOnlyApprovalError(objection_override.OWNER_ONLY)
            if await review_lessons.owner_only_task(self.session, tenant_id, appr):
                raise review_lessons.OwnerOnlyApprovalError(review_lessons.OWNER_ONLY)
        appr.payload = {**(appr.payload or {}), "decided_by": who}
        if delegated and delegation is not None:
            appr.payload = {**appr.payload, "delegation": delegation.record()}
            line = delegation.note_line()
            note = f"{note}\n{line}" if note else line
        if appr.kind == "autonomous_action":
            await self._check_queue_agrees(tenant_id, appr, approve)
        if approve and durable_claim and appr.kind in DURABLE_CLAIM_KINDS:
            return await self._resolve_claimed(tenant_id, appr, note, resolved_by)

        appr.status = "approved" if approve else "rejected"
        appr.resolved_at = datetime.now(UTC)
        appr.resolved_by = resolved_by
        appr.resolution_note = note

        await self._apply(tenant_id, appr, approve, resolved_by)
        await self.session.flush()
        return self._serialize(appr)

    async def _resolve_claimed(
        self, tenant_id: str, appr: Approval, note: str | None, resolved_by: str | None
    ) -> dict[str, Any]:
        """Approve *appr* (already locked, pending) with a committed execution claim.

        1. Write ``payload["execution"] = {state: "started", ...}`` and commit:
           the row lock goes with that commit, and from then on any other
           resolve, the auto-merge sweep or a retried request sees the claim
           and stays away.
        2. Run the side effect. Its transaction holds no row lock, but it may
           read before a long command (the deploy's pinned-command check) and
           then idle through it, so it is exempt from the idle timeout: else a
           slow but successful deploy could not record its outcome.
        3. Success: status approved + claim "done", flushed; the caller commits.
           ApprovalActionError: "failed"; anything else: "unknown"; each
           committed here (the effect's own partial session changes are
           rolled back first), then re-raised. A crash before the caller's
           commit leaves "started", which :func:`flag_stale_claims` reports.
        """
        claim = _new_claim(appr, resolved_by)
        appr.payload = {**(appr.payload or {}), "execution": claim}
        await self.session.commit()
        await _exempt_from_idle_timeout(self.session)

        appr.resolution_note = note  # handlers append their outcome to it
        try:
            await self._apply(tenant_id, appr, True, resolved_by)
        except ApprovalActionError as exc:
            await self._end_attempt(appr, claim, "failed", str(exc))
            raise
        except Exception as exc:
            await self._end_attempt(appr, claim, "unknown", f"{type(exc).__name__}: {exc}")
            raise
        appr.status = "approved"
        appr.resolved_at = datetime.now(UTC)
        appr.resolved_by = resolved_by
        appr.payload = {
            **(appr.payload or {}),
            "execution": {**claim, "state": "done", "finished_at": datetime.now(UTC).isoformat()},
        }
        await self.session.flush()
        return self._serialize(appr)

    async def _end_attempt(self, appr: Approval, claim: dict, state: str, error: str) -> None:
        """Record that the attempt *claim* ended in *state* without completing.

        The side effect's own changes in this session are discarded (as the
        request's rollback did before); the item is pending again with the
        outcome on its claim. Best effort: if even this cannot be written the
        claim stays "started" and the stale sweep reports it.
        """
        try:
            await self.session.rollback()
            await self.session.refresh(appr, with_for_update=True)
            current = (appr.payload or {}).get("execution") or {}
            if current.get("attempt_id") != claim["attempt_id"]:
                logger.warning("Approval %s: claim moved on; not recording %s", appr.id, state)
                await self.session.rollback()
                return
            appr.payload = {
                **(appr.payload or {}),
                "execution": {
                    **claim,
                    "state": state,
                    "finished_at": datetime.now(UTC).isoformat(),
                    "error": error[:500],
                    "rerun_safe": _rerun_safe(appr.kind, state),
                },
            }
            await self.session.commit()
        except Exception:
            logger.warning(
                "Approval %s: could not record the %s attempt; its claim stays started",
                appr.id,
                state,
                exc_info=True,
            )

    async def _apply(
        self, tenant_id: str, appr: Approval, approve: bool, resolved_by: str | None
    ) -> None:
        """Run *appr*'s kind-specific side effect."""
        if appr.kind == "promotion":
            await self._apply_promotion(tenant_id, appr, approve, resolved_by)
        elif appr.kind == "merge":
            await self._apply_merge(tenant_id, appr, approve)
        elif appr.kind == "archive":
            await self._apply_archive(tenant_id, appr, approve)
        elif appr.kind == "contradiction":
            await self._apply_contradiction(tenant_id, appr, approve)
        elif appr.kind == "entity_alias":
            await self._apply_entity_alias(tenant_id, appr, approve)
        elif appr.kind == "autonomous_action":
            await self._apply_autonomous_action(tenant_id, appr, approve, resolved_by)
        elif appr.kind == "driver_pr":
            await self._apply_driver_pr(appr, approve)
        elif appr.kind == "driver_merge":
            await self._apply_driver_merge(appr, approve)
        elif appr.kind == "driver_deploy":
            await self._apply_driver_deploy(appr, approve)
        elif appr.kind == "driver_plan":
            await self._apply_driver_plan(tenant_id, appr, approve)
        elif appr.kind == objection_override.KIND:
            await self._apply_driver_objection(tenant_id, appr, approve, resolved_by)
        elif appr.kind in OWNER_ONLY_KINDS:
            await self._apply_owner_decision(tenant_id, appr, approve)
        elif appr.kind == "model_adoption":
            # A free model that passed evaluation (services/llm/offers.py):
            # approving adds it to the cloud model list at once.
            from life_graph.services.llm.offers import apply_adoption

            await apply_adoption(self.session, appr, approve)

    async def _apply_owner_decision(self, tenant_id: str, appr: Approval, approve: bool) -> None:
        """A mockup, product spec or production release the owner decided."""
        if appr.kind == "ui_mockup":
            await apply_decision(self.session, tenant_id, appr, approve)
        elif appr.kind == "product_spec":
            await product_spec_flow.apply_decision(self.session, tenant_id, appr, approve)
        elif appr.kind == site_flow.KIND:
            try:
                await site_flow.apply_decision(self.session, tenant_id, appr, approve)
            except site_flow.SiteStateError as exc:
                raise ApprovalActionError(str(exc)) from exc
        else:
            try:
                await release_flow.apply_decision(self.session, tenant_id, appr, approve)
            except release_flow.ReleaseStateError as exc:
                raise ApprovalActionError(str(exc)) from exc

    async def _claim(self, appr: Approval) -> None:
        """Lock *appr*'s row for this transaction and re-read it.

        Without a lock two approvals of the same item at once — the phone and
        the dashboard, or a client retrying after its own timeout — both read
        ``pending`` and both ran the side effect.

        ``SELECT ... FOR UPDATE NOWAIT``: a second resolve that arrives while
        the row is locked is told at once that the item is being resolved
        (the same 409 as an already-resolved item). For the kinds that only
        change rows in this transaction the lock lasts until the caller
        commits; for :data:`DURABLE_CLAIM_KINDS` only until the execution
        claim is committed, after which the claim itself turns others away
        (:func:`_check_execution`). The re-read matters too: the status and
        claim checked afterwards are the committed ones.
        """
        from sqlalchemy.exc import DBAPIError, InvalidRequestError

        try:
            await self.session.refresh(appr, with_for_update={"nowait": True})
        except DBAPIError as exc:
            if _lock_not_available(exc):
                raise ApprovalAlreadyResolvedError("being resolved") from None
            raise
        except InvalidRequestError:
            # Deleted between the read and the lock.
            raise LookupError(str(appr.id)) from None

    async def _apply_driver_objection(
        self, tenant_id: str, appr: Approval, approve: bool, resolved_by: str | None
    ) -> None:
        """Overrule a reviewer's objection and land the task (approve), or dismiss it.

        Approve (owner only, checked in :meth:`resolve`): the task's kept diff
        goes onto its branch and a ``driver_pr`` approval for it is filed and
        approved at once by the same decision, so the PR / local merge and
        everything that follows it (merge approval, outcome log, task stage)
        run exactly as for a task the reviewer let through. The objection and
        the owner's reason (the note, or :data:`objection_override.DEFAULT_REASON`)
        are recorded. Failures raise :class:`ApprovalActionError` with nothing
        landed; the item stays pending.

        Reject: the task is dismissed (``properties.dismissed``, stage ``dismissed``).
        """

        payload = appr.payload or {}
        task_id = str(payload.get("task_id") or appr.source_ref or "")
        who = payload.get("decided_by") or decided_by_for(resolved_by)
        note = (appr.resolution_note or "").strip() or None
        if not approve:
            state = await dev_tasks.dismiss_in_session(
                self.session, tenant_id, task_id, by=resolved_by or "owner",
                note=note or "reviewer objection upheld", decided_by=who,
            )  # fmt: skip
            if state is not None and state.get("dismissed"):
                task_events.emit(
                    tenant_id, task_id, "dismissed", "reviewer objection upheld; task dismissed",
                    data={**state["dismissal"], "from_stage": state["from_stage"]},
                    source="approvals",
                )  # fmt: skip
            elif state is not None:
                logger.info("Objection rejected; task %s not dismissed: %s", task_id, state)
            return

        delegation = payload.get("delegation") or {}
        if delegation and await self._is_local(payload.get("project_id"), tenant_id):
            # Checked when the rule was matched too: a delegate never merges.
            raise ApprovalActionError(
                "A delegated approval cannot land a local-merge project; the owner decides it."
            )
        reason = note or objection_override.DEFAULT_REASON
        try:
            pr_payload = await objection_override.prepare_landing(
                self.session, appr, reason=reason, decided_by=who
            )
        except objection_override.ObjectionLandingError as exc:
            raise ApprovalActionError(str(exc)) from exc
        local = await self._is_local(pr_payload.get("project_id"), tenant_id)
        by = (
            f"{delegation.get('name')}'s (under the owner's delegation)"
            if delegation
            else "the owner's"
        )
        pr_appr = Approval(
            tenant_id=tenant_id,
            kind="driver_pr",
            title=f"{'Merge' if local else 'Open PR'} (objection overruled): "
            f"{(pr_payload.get('instruction') or task_id).strip().splitlines()[0][:80]}",
            detail=f"Filed and approved by {by} overruling of approval {appr.id}.",
            source="driver",
            source_ref=task_id,
            payload=pr_payload,
        )
        self.session.add(pr_appr)
        await self.session.flush()
        pr_appr.resolution_note = f"Reviewer objection overruled: {reason}"
        await self._apply_driver_pr(pr_appr, True)
        now = datetime.now(UTC)
        pr_appr.status = "approved"
        pr_appr.resolved_at = now
        pr_appr.resolved_by = resolved_by
        pr_appr.payload = {**(pr_appr.payload or {}), "decided_by": who}
        record = pr_payload["overruled_objection"]
        appr.payload = {
            **payload,
            "overruled": record,
            "pr_approval_id": str(pr_appr.id),
            **{k: pr_appr.payload[k] for k in ("pr_url", "merge_commit") if k in pr_appr.payload},
        }
        outcome = pr_appr.resolution_note.splitlines()[-1]
        appr.resolution_note = f"{note}\n{outcome}" if note else outcome
        await objection_override.record_on_task(self.session, tenant_id, task_id, record)
        await self.session.flush()
        await DevOutcomeRecorder.handle(self.session, str(pr_appr.id))

    async def delegation_facts(self, tenant_id: str, appr: Approval) -> dict[str, Any]:
        """What a delegation rule for *appr* is checked against (its kind's owner reads it)."""
        if appr.kind == objection_override.KIND:
            return await objection_override.delegation_facts(self.session, tenant_id, appr)
        raise ValueError(f"{appr.kind} approvals are not delegable")

    async def _is_local(self, project_id: Any, tenant_id: str) -> bool:
        return await pr_mode(self.session, project_id, tenant_id) == "local"

    async def _apply_driver_pr(self, appr: Approval, approve: bool) -> None:
        """Push a verified task branch and open its PR (approve). Reject: no-op.

        Unlike the sibling handlers, a failure here raises: the approval stays
        pending (the request's transaction is not committed) so the user can
        fix the cause — ``gh`` not logged in, base branch not pushed — and
        approve again. Push and PR creation are both idempotent, so a retry
        after a partial success finishes the job.
        """
        if not approve:
            return  # a declined clash fix is taken back by outcomes.DevOutcomeRecorder
        from life_graph.services.dev.github_pr import PullRequestError, open_pull_request
        from life_graph.services.dev.local_merge import merge_locally, pr_mode

        if (
            await pr_mode(self.session, (appr.payload or {}).get("project_id"), appr.tenant_id)
            == "local"
        ):
            # No remote to open a PR on: this approval is the merge, into the
            # local base branch (services/dev/local_merge.py). One decision, made
            # by the user — local mode never merges on its own.
            try:
                merged = await merge_locally(appr.payload or {})
            except PullRequestError as exc:
                raise ApprovalActionError(str(exc)) from exc
            appr.payload = {
                **(appr.payload or {}),
                "merge_commit": merged["merge_commit"],
                "merged_locally": True,
            }
            note = f"Merged locally into {merged['base_branch']} as {merged['merge_commit'][:8]}"
            if merged.get("existing"):
                note += " (was already merged)"
            appr.resolution_note = (
                f"{appr.resolution_note}\n{note}" if appr.resolution_note else note
            )
            return

        try:
            outcome = await open_pull_request(appr.payload or {})
        except PullRequestError as exc:
            raise ApprovalActionError(str(exc)) from exc
        # Reassign: in-place mutation of a JSONB dict is not change-tracked.
        appr.payload = {**(appr.payload or {}), "pr_url": outcome["pr_url"]}
        note = f"PR: {outcome['pr_url']}"
        appr.resolution_note = f"{appr.resolution_note}\n{note}" if appr.resolution_note else note
        payload = appr.payload or {}
        merge_appr = self.file_merge_approval(appr)
        await self.maybe_auto_merge(
            merge_appr,
            payload.get("driver", ""),
            payload.get("project_id"),
            bool(payload.get("auto_merge")),
        )
        # Only notify if it's actually still waiting on someone -- earned
        # auto_merge just resolved this above, and "approval needed" for
        # something already approved is a false alarm.
        if merge_appr.status == "pending":
            await event_bus.emit(
                EventType.APPROVAL_FILED,
                {
                    "tenant_id": merge_appr.tenant_id,
                    "kind": "driver_merge",
                    "approval_id": str(merge_appr.id) if merge_appr.id else None,
                    "title": merge_appr.title,
                    "detail": merge_appr.detail,
                },
                source="approvals",
            )

    async def maybe_auto_merge(
        self,
        merge_appr: Approval,
        driver_name: str,
        project_id: str | None,
        auto_merge: bool,
    ) -> None:
        """Auto-resolve a freshly filed ``driver_merge`` approval, if earned.

        A second, separate opt-in from ``auto_open_pr``: opening a PR is
        reversible, merging to the base branch is the step that actually
        matters, so a project must choose that explicitly rather than
        inheriting it from the PR-open setting. Called from both places a
        ``driver_merge`` approval gets filed: here (a human approved
        ``driver_pr`` normally) and :meth:`TaskDispatcher._auto_open_pr`
        (the PR itself was opened automatically too).

        Same trust bar as ``auto_open_pr`` (established record, merge rate
        >= ``AUTO_PR_MERGE_RATE``) — CI/required-checks are always enforced
        regardless, by :func:`github_pr.merge_pull_request` itself via
        ``--match-head-commit``, exactly as a manual merge is. Any failure
        (untrusted driver, CI not green, merge conflict, ...) leaves the
        approval pending, exactly as if auto-merge were off.
        """
        if not auto_merge:
            return
        if (merge_appr.payload or {}).get("verified") is False:
            logger.info("Auto-merge skipped: branch was landed off an unverified diff")
            return
        from life_graph.services.dev.change_policy import auto_gate, review_if_unreviewed

        # No reviewer has looked yet (a tests change, or filed before the
        # dispatcher's review was recorded): the second opinion runs now, once,
        # so the owner's "a reviewer looked" condition is met or refuses for real.
        try:
            reviewed = await review_if_unreviewed(merge_appr.payload or {})
        except Exception:  # noqa: BLE001 - the gate below refuses as before
            logger.warning("Late second opinion failed for %s", merge_appr.id, exc_info=True)
            reviewed = None
        if reviewed is not None:
            merge_appr.payload = reviewed
        # Trust per kind of change, protected paths and size: change_policy.
        gate_payload = {
            "driver": driver_name,
            "project_id": project_id,
            **(merge_appr.payload or {}),
        }
        allowed, why, _record = await auto_gate(self.session, merge_appr.tenant_id, gate_payload)
        # Kept where the owner sees it; cleared when a retry's check passes.
        merge_appr.payload = with_policy_note(merge_appr.payload, None if allowed else why)
        if not allowed:
            logger.info("Auto-merge skipped for %s: %s", driver_name, why)
            return
        try:
            await self._apply_driver_merge(merge_appr, True, alone=True)
        except ApprovalActionError as exc:
            logger.warning("Auto-merge failed, left for approval: %s", exc)
            if isinstance(exc.__cause__, FailingChecksError):
                # Known-flaky failures only: re-run those jobs; the sweep
                # (retry_auto_merges) tries the merge again afterwards.
                await flaky_ci.landing_pass(self.session, merge_appr, exc.__cause__)
            return
        merge_appr.status = "approved"
        merge_appr.resolved_at = datetime.now(UTC)
        merge_appr.resolved_by = "auto: trusted driver"
        note = f"Merged automatically: {why} on this project."
        merge_appr.resolution_note = (
            f"{merge_appr.resolution_note}\n{note}" if merge_appr.resolution_note else note
        )
        logger.info("Auto-merged PR for driver %s", driver_name)

    def file_merge_approval(self, pr_approval: Approval) -> Approval:
        """Queue the separate decision to merge a PR that was just opened.

        Opening and merging are distinct approvals on purpose: the PR exists so
        the change can be read on GitHub before anything reaches the base.
        Keyed ``(source="driver_merge", source_ref=task_id)`` so it is filed
        once per task, and once more for each later update of its PR.
        """
        from life_graph.services.dev.github_pr import merge_approval_fields

        # Never the PR approval's execution claim: that is its own attempt, and
        # a copy would leave the new merge approval "being applied" for good.
        pr_payload = {k: v for k, v in (pr_approval.payload or {}).items() if k != "execution"}
        # Nor why opening was not automatic: the merge gets its own decision.
        pr_payload = with_policy_note(pr_payload, None)
        fields = merge_approval_fields(pr_payload)
        merge = Approval(
            tenant_id=pr_approval.tenant_id,
            kind="driver_merge",
            status="pending",
            # "driver:2" (an updated PR, dispatch_approvals._round_source) -> "driver_merge:2".
            source=(pr_approval.source or "driver").replace("driver", "driver_merge", 1),
            source_ref=pr_approval.source_ref,
            **fields,
        )
        self.session.add(merge)
        return merge

    async def _apply_driver_merge(
        self, appr: Approval, approve: bool, *, alone: bool = False
    ) -> None:
        """Squash-merge the task's PR (approve). Reject: leave the PR open.

        Raises like :meth:`_apply_driver_pr`, keeping the item pending, when the
        PR moved, conflicts, or its CI has not passed — a retry after CI
        finishes is the expected path, not an error to swallow.
        """
        if not approve:
            return
        from life_graph.services.dev.github_pr import PullRequestError, merge_pull_request

        try:
            outcome = await merge_pull_request(appr.payload or {}, alone=alone)
        except PullRequestError as exc:
            raise ApprovalActionError(str(exc)) from exc
        appr.payload = {**(appr.payload or {}), "merge_commit": outcome.get("merge_commit")}
        note = f"Merged as {str(outcome.get('merge_commit') or '?')[:8]}"
        if outcome.get("already"):
            note += " (was already merged)"
        elif not outcome.get("checks"):
            note += " — no CI checks ran on this PR; sandbox verification was the gate"
        appr.resolution_note = f"{appr.resolution_note}\n{note}" if appr.resolution_note else note
        await self._maybe_file_deploy_approval(appr)

    async def _maybe_file_deploy_approval(self, merge_appr: Approval) -> None:
        """File a ``driver_deploy`` approval when the project opted in.

        Deliberately a THIRD, separate opt-in from ``auto_open_pr``/
        ``auto_merge``, and unlike those two this one is never trust-gated —
        there is no ``auto_deploy``. A driver's trust record is calibrated
        against merge outcomes (did the PR turn out to be good code?), not
        against production incidents, and a bad deploy is live in a way a
        bad merge isn't. Approving ``driver_deploy`` always requires an
        explicit human click, regardless of how proven the driver is.
        """
        payload = merge_appr.payload or {}
        project_id = payload.get("project_id")
        if not project_id:
            return
        try:
            project = await get_scoped(
                self.session, Project, uuid.UUID(str(project_id)), merge_appr.tenant_id
            )
        except (ValueError, TypeError, LookupError):
            project = None
        if project is None:
            return
        from life_graph.kernel.project_registry import (
            approved_command,
            command_sha256,
            unapproved_commands,
        )

        meta = project.scan_metadata or {}
        if not (meta.get("deploy_on_merge") and meta.get("deploy_command")):
            return
        # Only commands the owner approved verbatim (audit 2026-11-19, H2). One
        # unapproved command of the three files no deploy at all: a deploy
        # without its configured smoke check or rollback is not what was set.
        unapproved = [f for f in unapproved_commands(meta) if f != "backup_check_command"]
        if unapproved:
            logger.warning(
                "No deploy filed for project %s: %s not owner-approved",
                project_id,
                ", ".join(unapproved),
            )
            await event_bus.emit(
                EventType.APPROVAL_FILED,
                {
                    "tenant_id": merge_appr.tenant_id,
                    "kind": "deploy_command_unapproved",
                    "title": f"Deploy of {project.name} not filed: command not approved",
                    "detail": (
                        f"{', '.join(unapproved)} changed or was set without the owner's"
                        " approval. Re-save it with the owner key (or a paired phone)"
                        " to approve it."
                    ),
                },
                source="approvals",
            )
            return
        command = approved_command(meta, "deploy_command")
        smoke = approved_command(meta, "smoke_command")
        rollback = approved_command(meta, "rollback_command")
        deploy_payload = {
            "task_id": payload.get("task_id"),
            "driver": payload.get("driver"),
            "project_id": str(project_id),
            "repo_path": payload.get("repo_path"),
            "branch": payload.get("base_branch"),
            "merge_commit": payload.get("merge_commit"),
            "deploy_command": command,
            # Run after a successful deploy (services/approvals.py
            # _post_deploy_checks); operator-set, like deploy_command.
            "smoke_command": smoke,
            "rollback_command": rollback,
            # Re-checked against the project when the deploy runs
            # (_apply_driver_deploy): it may be approved days after filing.
            "command_sha256": {
                field: command_sha256(text)
                for field, text in (
                    ("deploy_command", command),
                    ("smoke_command", smoke),
                    ("rollback_command", rollback),
                )
                if text
            },
        }
        deploy_appr = Approval(
            tenant_id=merge_appr.tenant_id,
            kind="driver_deploy",
            title=f"Deploy {project.name} @ {str(payload.get('merge_commit') or '?')[:8]}",
            # The actual command, not just that one exists -- every approvals
            # surface (dashboard, mobile) renders `detail` alone, never
            # `payload`, so a human approving a deploy from there needs to see
            # exactly what will run, not take it on faith.
            detail=(
                f"After merge {str(payload.get('merge_commit') or '?')[:8]}, run in "
                f"{project.name}'s repo:\n\n{command}\n\n"
                f"{_post_deploy_plan(meta)}"
                "Never auto-approved, regardless of driver trust."
            ),
            source="driver_deploy",
            source_ref=payload.get("task_id"),
            payload=deploy_payload,
        )
        self.session.add(deploy_appr)
        await event_bus.emit(
            EventType.APPROVAL_FILED,
            {
                "tenant_id": deploy_appr.tenant_id,
                "kind": "driver_deploy",
                "approval_id": str(deploy_appr.id) if deploy_appr.id else None,
                "title": deploy_appr.title,
                "detail": deploy_appr.detail,
            },
            source="approvals",
        )

    async def _apply_driver_deploy(self, appr: Approval, approve: bool) -> None:
        """Run the project's own deploy command (approve). Reject: no-op.

        The command is whatever the project operator configured in
        ``scan_metadata.deploy_command`` — never agent-authored, the same
        trust level as ``sandbox_setup``/``sandbox_test_command`` (an
        operator-supplied string, not something the worktree or the diff
        controls). Raises on failure so the approval stays pending for a
        retry, exactly like :meth:`_apply_driver_pr`.
        """
        if not approve:
            return
        import asyncio

        from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

        payload = appr.payload or {}
        command = payload.get("deploy_command")
        if not command:
            raise ApprovalActionError("no deploy_command on this approval")
        # The deploy, smoke and rollback commands this approval carries must
        # still be the ones the owner approved (audit 2026-11-19, H2); all three
        # are checked here, before anything runs.
        from life_graph.kernel.project_registry import pinned_command_mismatch

        project = await self._project_dict(appr.tenant_id, payload.get("project_id"))
        why = (
            "its project no longer exists"
            if project is None
            else pinned_command_mismatch(project["scan_metadata"], payload)
        )
        if why:
            logger.warning("Refusing deploy approval %s: %s", appr.id, why)
            raise ApprovalActionError(
                f"not run: {why}. Reject this approval; the next merge files a new one."
            )
        try:
            repo = resolve_in_roots(payload.get("repo_path") or "", tool_name="deploy")
        except ToolDeniedError as exc:
            raise ApprovalActionError(str(exc)) from exc

        try:
            proc = await asyncio.create_subprocess_shell(
                command,
                cwd=repo,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                start_new_session=True,  # its own process group: a timeout kills all of it
            )
            out, err = await _communicate_or_kill(proc, DEPLOY_TIMEOUT_SECONDS)
        except TimeoutError as exc:
            raise ApprovalActionError(
                f"deploy command timed out after {DEPLOY_TIMEOUT_SECONDS}s and was stopped"
            ) from exc
        except OSError as exc:
            raise ApprovalActionError(f"deploy command could not run: {exc}") from exc

        stdout = out.decode(errors="replace")[-2000:]
        stderr = err.decode(errors="replace")[-2000:]
        if proc.returncode != 0:
            raise ApprovalActionError(
                f"deploy command exited {proc.returncode}: {(stderr or stdout)[-500:]}"
            )
        appr.payload = {
            **payload,
            "deploy_output": stdout,
            "deployed_at": datetime.now(UTC).isoformat(),
        }
        done = f"Deployed (exit 0): {stdout[-300:] or '(no output)'}"
        checks = await self._post_deploy_checks(appr, repo)
        if checks:
            done = f"{done} | {checks}"
        appr.resolution_note = f"{appr.resolution_note} | {done}" if appr.resolution_note else done

    async def _post_deploy_checks(self, appr: Approval, repo: str) -> str | None:
        """After a successful deploy: smoke check, rollback on failure, file a fix.

        Returns a one-line outcome for the approval note, or None when the
        project has no smoke_command. Never raises: the deploy already
        happened, and the approval must record that whatever the checks find.
        """
        from life_graph.config import settings

        payload = appr.payload or {}
        smoke = payload.get("smoke_command")
        if not smoke:
            return None
        code, output = await _run_shell(smoke, repo, settings.post_deploy_smoke_timeout)
        appr.payload = {**payload, "smoke": {"exit": code, "output": output[-2000:]}}
        if code == 0:
            return "smoke check passed"

        outcome = f"smoke check FAILED (exit {code})"
        rollback = payload.get("rollback_command")
        if rollback:
            rcode, rout = await _run_shell(rollback, repo, 600)
            appr.payload = {**appr.payload, "rollback": {"exit": rcode, "output": rout[-2000:]}}
            outcome += "; rolled back" if rcode == 0 else f"; ROLLBACK FAILED (exit {rcode})"
        try:
            from life_graph.services.dev.production_findings import file_fix_task
            from life_graph.storage.database import async_session

            project = await self._project_dict(appr.tenant_id, payload.get("project_id"))
            if project is not None:
                commit = str(payload.get("merge_commit") or "?")[:8]
                filed = await file_fix_task(
                    async_session,
                    appr.tenant_id,
                    project,
                    kind="post_deploy_smoke",
                    title=f"smoke check failed after deploying {commit}",
                    detail=f"Command: {smoke}\nExit {code}\n\n{output[-3000:]}",
                    signature=smoke,
                )
                outcome += (
                    f"; fix task {filed['queued']} queued"
                    if "queued" in filed
                    else f"; fix task {filed['deduplicated']} already open"
                )
        except Exception:
            logger.warning("Could not file a fix task after a failed smoke check", exc_info=True)
        # Reuses the "needs your attention" channel (push + Telegram).
        await event_bus.emit(
            EventType.APPROVAL_FILED,
            {
                "tenant_id": appr.tenant_id,
                "kind": "deploy_smoke_failed",
                "title": f"Deploy smoke check failed: {appr.title}",
                "detail": outcome,
            },
            source="approvals",
        )
        return outcome

    async def _project_dict(self, tenant_id: str, project_id: str | None) -> dict | None:
        """A registry project as the dict dev-task creation takes, or None."""
        if not project_id:
            return None
        try:
            project = await self.session.get(Project, uuid.UUID(str(project_id)))
        except (ValueError, TypeError):
            return None
        if project is None or project.tenant_id != tenant_id:
            return None
        return {
            "id": str(project.id),
            "name": project.name,
            "path": project.path,
            "scan_metadata": project.scan_metadata or {},
        }

    async def _apply_driver_plan(self, tenant_id: str, appr: Approval, approve: bool) -> None:
        """Dispatch the approved plan as one task, or fan out its Tasks list.

        A spec whose ``**Tasks:**`` section parses into 2+ numbered items
        becomes that many child dev tasks, QUEUED (not started immediately)
        so :func:`dev_tasks.run_queue` — already running as an API lifespan
        task — runs them one at a time, oldest first: task 2 only starts
        once task 1 has actually finished, since it may depend on task 1's
        code. A spec with 0 or 1 parsed tasks falls back to today's single
        combined dispatch rather than fanning out on a guess.

        Reject: a plain no-op — the plan is simply abandoned, nothing was
        ever landed to clean up. Raises on a missing/stale project so the
        approval stays pending for a retry, same shape as the other
        producers in this module.
        """
        if not approve:
            return
        payload = appr.payload or {}
        project_id = payload.get("project_id")
        instruction = payload.get("instruction") or ""
        spec = payload.get("spec") or ""
        persona_name = payload.get("persona_name")
        if not (project_id and instruction and persona_name):
            raise ApprovalActionError(
                "plan approval payload is missing project_id/instruction/persona_name"
            )

        try:
            project = await get_scoped(self.session, Project, uuid.UUID(str(project_id)), tenant_id)
        except (ValueError, TypeError, LookupError):
            project = None
        if project is None:
            raise ApprovalActionError(f"project {project_id} no longer exists")

        from life_graph.drivers.dispatcher import _parse_tasks
        from life_graph.services.dev import acceptance
        from life_graph.services.dev import tasks as dev_tasks
        from life_graph.storage.database import async_session as session_factory

        project_dict = {"id": str(project.id), "name": project.name}
        parsed = _parse_tasks(spec)
        # Check-only tasks ("run ruff and pytest") are dropped: verification
        # already runs after every task, so they would cost a run and land nothing.
        tasks = [t for t in parsed if not acceptance.is_check_only_task(t)]
        skipped = len(parsed) - len(tasks)
        criteria = acceptance.parse_criteria(spec)
        defined = [c.id for c in criteria]

        def _criteria_block(ac_ids: list[str]) -> str:
            # The criteria plus each one's exact file and test name (the
            # acceptance_tests_pass check is strict).
            return acceptance.criteria_block(criteria, ac_ids)

        if len(tasks) < 2:
            combined_instruction = (
                f"{instruction}\n\n"
                "--- APPROVED PLAN ---\n"
                "The following plan was reviewed and approved. Implement it.\n\n"
                f"{spec}"
                f"{_criteria_block(defined)}"
            )
            task = await dev_tasks.create_dev_task(
                session_factory,
                tenant_id,
                instruction=combined_instruction,
                project=project_dict,
                persona_name=persona_name,
                task_type="code_change",
                properties={
                    "origin": "plan_approval",
                    "plan_task_id": payload.get("task_id"),
                    "acceptance_criteria": defined,
                    "acceptance_tests": acceptance.bound_tests(criteria, defined),
                },
            )
            appr.payload = {**payload, "dispatched_task_id": task.get("id")}
            done = f"Dispatched as task {task.get('id')}"
            appr.resolution_note = (
                f"{appr.resolution_note} | {done}" if appr.resolution_note else done
            )
            return

        if teams.team_mode(tasks):
            # Phase 4b: the tasks declare file scopes and parallel plans are on.
            await self._fan_out_team(
                session_factory, tenant_id, appr, project_dict, tasks,
                cited=[[ac for ac in acceptance.cited_criteria(t) if ac in defined] for t in tasks],
                defined=defined, criteria_block=_criteria_block,
                bound_tests=lambda ids: acceptance.bound_tests(criteria, ids), skipped=skipped,
            )  # fmt: skip
            return

        plan_group_id = str(uuid.uuid4())
        dispatched_ids = []
        for i, item in enumerate(tasks, start=1):
            # Only the criteria this task cites (and that the spec defines)
            # are checked on it -- task 1 isn't failed for AC-3's test that
            # task 3 is meant to write.
            cites = [ac for ac in acceptance.cited_criteria(item) if ac in defined]
            task_instruction = (
                f"{instruction}\n\n"
                "--- APPROVED PLAN (full spec, for context) ---\n"
                f"{spec}\n\n"
                f"--- YOUR TASK ({i} of {len(tasks)}) ---\n"
                f"{item}"
                f"{_criteria_block(cites)}"
            )
            task = await dev_tasks.create_dev_task(
                session_factory,
                tenant_id,
                instruction=task_instruction,
                project=project_dict,
                persona_name=persona_name,
                task_type="code_change",
                start=False,  # queued -- run_queue() runs the group in order
                properties={
                    "origin": "plan_approval",
                    "plan_task_id": payload.get("task_id"),
                    "plan_group_id": plan_group_id,
                    "plan_task_index": i,
                    "plan_task_count": len(tasks),
                    "acceptance_criteria": cites,
                    "acceptance_tests": acceptance.bound_tests(criteria, cites),
                },
            )
            dispatched_ids.append(task.get("id"))

        appr.payload = {
            **payload,
            "dispatched_task_ids": dispatched_ids,
            "plan_group_id": plan_group_id,
        }
        queued = f"Queued {len(dispatched_ids)} tasks (group {plan_group_id[:8]})"
        if skipped:
            queued += f"; skipped {skipped} check-only task{'s' if skipped > 1 else ''}"
        # Appended, not assigned: the reviewer's own note (why it was approved)
        # used to be overwritten here.
        appr.resolution_note = (
            f"{appr.resolution_note} | {queued}" if appr.resolution_note else queued
        )

    async def _fan_out_team(
        self,
        session_factory,
        tenant_id: str,
        appr: Approval,
        project_dict: dict,
        tasks: list[str],
        *,
        cited: list[list[str]],
        defined: list[str],
        criteria_block,
        bound_tests,
        skipped: int,
    ) -> None:
        """An approved plan as a team: parallel workers + one integration task.

        services/dev/teams.py (docs/specs/agent-drivers.md, "Phase 4b"); the
        integration task files the plan's one ``driver_pr`` approval.
        """
        payload = appr.payload or {}
        team = await teams.fan_out(
            session_factory,
            tenant_id,
            plan_task_id=payload.get("task_id"),
            project=project_dict,
            persona_name=payload.get("persona_name"),
            instruction=payload.get("instruction") or "",
            spec=payload.get("spec") or "",
            items=tasks,
            cited=cited,
            defined=defined,
            criteria_block=criteria_block,
            bound_tests=bound_tests,
        )
        appr.payload = {
            **payload,
            "dispatched_task_ids": team["worker_ids"] + [team["integration_task_id"]],
            "plan_group_id": team["group_id"],
            "team": {
                "max_parallel": team["max_parallel"],
                "integration_task_id": team["integration_task_id"],
            },
        }
        queued = (
            f"Queued a team of {len(team['worker_ids'])} parallel tasks + 1 integration "
            f"task (group {team['group_id'][:8]}, at most {team['max_parallel']} at once)"
        )
        if skipped:
            queued += f"; skipped {skipped} check-only task{'s' if skipped > 1 else ''}"
        appr.resolution_note = (
            f"{appr.resolution_note} | {queued}" if appr.resolution_note else queued
        )

    async def _apply_promotion(
        self, tenant_id: str, appr: Approval, approve: bool, resolved_by: str | None
    ) -> None:
        """Activate the candidate prompt version (approve) and mark the run.

        Defensive: if the run or candidate is missing the approval still
        resolves — we never trap the user on a dangling reference.
        """
        ref = appr.source_ref
        if not ref:
            return
        try:
            run = await get_scoped(self.session, OptimizationRun, uuid.UUID(ref), tenant_id)
        except (ValueError, TypeError, LookupError):
            run = None
        now = datetime.now(UTC)

        if not approve:
            if run is not None:
                run.review_decision = "reject"
                run.review_reason = appr.resolution_note
                run.reviewed_by = resolved_by
                run.reviewed_at = now
                run.status = "rejected"
            return

        candidate_id = (appr.payload or {}).get("candidate_version_id") or (
            run.candidate_version_id if run is not None else None
        )
        task_type = (appr.payload or {}).get("task_type") or (
            run.task_type if run is not None else None
        )

        if candidate_id and task_type:
            try:
                candidate = await get_scoped(
                    self.session, PromptVersion, uuid.UUID(str(candidate_id)), tenant_id
                )
            except (ValueError, TypeError, LookupError):
                candidate = None
            if candidate is not None:
                # One active version per (tenant, task_type): deactivate first.
                # Only with a usable candidate, or the tenant is left with none.
                await self.session.execute(
                    update(PromptVersion)
                    .where(
                        PromptVersion.tenant_id == tenant_id,
                        PromptVersion.task_type == task_type,
                        PromptVersion.is_active.is_(True),
                    )
                    .values(is_active=False, deactivated_at=now)
                )
                candidate.is_active = True
                candidate.activated_at = now

        if run is not None:
            run.review_decision = "approve"
            run.review_reason = appr.resolution_note
            run.reviewed_by = resolved_by
            run.reviewed_at = now
            run.status = "deployed"

    async def _apply_merge(self, tenant_id: str, appr: Approval, approve: bool) -> None:
        """Merge the two memories (approve) or leave them (reject).

        Winner = higher importance (ties → newer); tags unioned, properties
        merged (winner wins conflicts), loser superseded → winner. Defensive:
        if either memory is missing or no longer active, resolve without acting.
        """
        if not approve:
            return  # reject → keep both; the resolved row prevents re-suggestion
        payload = appr.payload or {}
        a_id, b_id = payload.get("memory_id_a"), payload.get("memory_id_b")
        if not a_id or not b_id:
            return
        try:
            a = await self.session.get(Memory, uuid.UUID(str(a_id)))
            b = await self.session.get(Memory, uuid.UUID(str(b_id)))
        except (ValueError, TypeError):
            return
        if a is None or b is None:
            return
        if a.tenant_id != tenant_id or b.tenant_id != tenant_id:
            return
        if a.status != "active" or b.status != "active":
            return  # already merged/changed since the suggestion was made

        winner, loser = (
            (a, b)
            if (a.importance or 0.5, a.created_at) >= (b.importance or 0.5, b.created_at)
            else (b, a)
        )
        winner.importance = max(a.importance or 0.5, b.importance or 0.5)
        winner.tags = sorted(set((winner.tags or []) + (loser.tags or [])))
        winner.properties = {**(loser.properties or {}), **(winner.properties or {})}
        # A duplicate, not an earlier value: merged_into tells the cold tier not
        # to show it as "later replaced" (services/memory/tiers.py). The helper
        # stamps superseded_at: from now the winner holds the belief
        # (retrieval.is_known_at). No valid_until: the merged words were never
        # untrue, only said twice.
        supersession.apply(
            tenant_id,
            loser,
            winner,
            why="merge approved",
            new_statuses=("active",),
            note={"merged_into": str(winner.id)},
        )

    async def _apply_archive(self, tenant_id: str, appr: Approval, approve: bool) -> None:
        """Archive a decayed memory (approve) or leave it alone (reject).

        Decay no longer archives anything by itself — it proposes, and a
        memory stays active and fully recallable until someone approves the
        proposal here. Rejecting is a genuine no-op: the memory was never
        touched, and the resolved approval keeps the sweep from re-queueing
        it, since proposals are idempotent on source_ref.

        Archiving is still reversible — PostgresMemoryStore.unarchive() sets
        status back to active — so this is a demotion out of recall, not a
        deletion. Nothing in the decay path ever deletes a memory.
        """
        if not approve:
            return

        memory_id = (appr.payload or {}).get("memory_id")
        if not memory_id:
            return
        try:
            memory = await self.session.get(Memory, uuid.UUID(str(memory_id)))
        except (ValueError, TypeError):
            return
        if memory is None or memory.tenant_id != tenant_id:
            return
        # Recalled since the proposal was raised — it has earned its place.
        if memory.status != "active":
            return
        # Became a form fact since (services/form_fill.py): the form never decays.
        if (getattr(memory, "properties", None) or {}).get("slot"):
            return
        memory.status = "archived"

    async def _apply_entity_alias(self, tenant_id: str, appr: Approval, approve: bool) -> None:
        """Two names, one person? (services/entities.py, migration 057)

        ``applied`` True: the link was made (same one-person role, fitting names);
        approve confirms, reject makes the name its own person again (or restores
        its earlier link). ``applied`` False: only suggested (the name already
        belongs to someone else, or the names do not fit); approve links it,
        reject leaves both as they are. Never raises: a stale item is a no-op.
        """
        from life_graph.services import entities

        payload = appr.payload or {}
        alias_id, canonical_id = payload.get("alias_id"), payload.get("canonical_id")
        if not alias_id:
            return
        try:
            if payload.get("applied") and not approve:
                # The whole link is undone: its own canonical_id and any role it
                # copied. Names pointing at the alias were never moved.
                await entities.undo_link(self.session, tenant_id, payload)
            elif not payload.get("applied") and approve and canonical_id:
                await entities.set_alias(
                    self.session, tenant_id, alias_id, canonical_id, via="approved"
                )
        except Exception:  # noqa: BLE001 — the decision is still recorded
            logger.warning("entity_alias %s could not be applied", appr.id, exc_info=True)

    async def _apply_contradiction(self, tenant_id: str, appr: Approval, approve: bool) -> None:
        """Apply or confirm a supersede (approve), or UNDO / decline it (reject).

        Since 2026-10-22 a contradiction found against a still-pending new
        memory is only recorded (``payload.applied`` False): the old memory
        stays active until the owner agrees. Approving such an item applies
        the supersede and activates the new memory, since agreeing that it
        replaces the old one is agreeing to it. Items whose supersede already
        happened (an owner's explicit "remember this", or an older row with
        no ``applied`` key) are confirmed by approving — a no-op.

        Reject restores the superseded memory to active and clears the chain —
        but only if it's still in the exact state we recorded (defensive
        against later edits). For a supersede that never happened, the old
        memory is still active and reject changes nothing.
        """
        if approve:
            if (appr.payload or {}).get("applied") is False:
                await self._apply_deferred_supersede(tenant_id, appr, activate_new=True)
            return
        payload = appr.payload or {}
        old_id, new_id = payload.get("memory_id_old"), payload.get("memory_id_new")
        if not old_id:
            return
        try:
            old = await self.session.get(Memory, uuid.UUID(str(old_id)))
            new = await self.session.get(Memory, uuid.UUID(str(new_id))) if new_id else None
        except (ValueError, TypeError):
            return
        if supersession.undo(tenant_id, old, new) and old is not None:
            await supersession.undo_decision_mirror(
                self.session, tenant_id, old_id=old.id, new_id=new.id if new else None
            )

    async def _apply_deferred_supersede(
        self, tenant_id: str, appr: Approval, *, activate_new: bool
    ) -> bool:
        """Supersede the old memory by the new one recorded on *appr*, now.

        Only while the old memory is still active and the new one is pending
        or active (the owner may have rejected or changed either since).
        Marks the payload ``applied`` so a later reject of *appr* undoes it.
        With ``ingest_supersession_tiers`` on, the owner's Keep is also a
        world change when the new fact has a known start: the old fact's
        ``valid_until`` is set (supersession.apply), and a later reject clears
        it again (supersession.undo). Returns whether the supersede happened.
        """
        payload = appr.payload or {}
        try:
            old = await self.session.get(Memory, uuid.UUID(str(payload.get("memory_id_old"))))
            new = await self.session.get(Memory, uuid.UUID(str(payload.get("memory_id_new"))))
        except (ValueError, TypeError):
            return False
        # Refused unless both are this tenant's, the old one is active and the
        # new one pending or active (services/memory/supersession.py).
        if not supersession.apply(
            tenant_id,
            old,
            new,
            why="contradiction approved",
            new_statuses=supersession.PENDING_OR_ACTIVE,
            activate_new=activate_new,
            world_change=settings.ingest_supersession_tiers,
        ):
            return False
        await supersession.mirror_decisions(self.session, tenant_id, old, new)
        # Reassign: in-place mutation of a JSONB dict is not change-tracked.
        appr.payload = {**payload, "applied": True}
        return True

    async def _pending_contradictions_for(self, tenant_id: str, memory_id: str) -> list[Approval]:
        """Pending contradiction approvals whose NEW side is *memory_id*."""
        rows = await self.session.execute(
            select(Approval).where(
                Approval.tenant_id == tenant_id,
                Approval.kind == "contradiction",
                Approval.status == "pending",
                Approval.source_ref.like(f"%|{memory_id}"),
            )
        )
        return list(rows.scalars().all())

    async def on_memory_approved(self, tenant_id: str, memory_id: str) -> int:
        """The owner approved a pending memory: apply its deferred supersedes.

        The contradiction approval stays pending, so the owner can still undo
        the supersede by rejecting it (2026-10-22). A low-tier "possible
        update" (ADR M8 §5.2, ``payload.confidence = "low"``) is never applied
        here: keeping the memory is not agreeing that it replaces the old one,
        and that tier is never automatic. Returns how many old memories were
        superseded.
        """
        applied = 0
        for appr in await self._pending_contradictions_for(tenant_id, memory_id):
            if (appr.payload or {}).get("applied") is not False:
                continue  # already applied at ingest; nothing deferred
            if (appr.payload or {}).get("confidence") == "low":
                continue  # only the item's own approve applies a possible update
            if await self._apply_deferred_supersede(tenant_id, appr, activate_new=False):
                applied += 1
        await self.session.flush()
        return applied

    async def on_memory_rejected(self, tenant_id: str, memory_id: str) -> int:
        """The owner rejected a pending memory: close its contradiction items
        and delete its links.

        Its supersedes were never applied (a pending memory supersedes
        nothing), so the old memories are already active; this only stops a
        moot review item lingering, and keeps a later approve of it from
        applying a supersede for a rejected memory. Returns how many closed.

        Every link where the rejected memory is either end goes too, in this
        tenant only (``links.delete_links_of_rejected_memory``, M8 ADR §5.3):
        a memory the owner never accepted must not show up through graph
        views, ``get_links`` or search expansion. Approving it again later
        does not bring the links back.
        """
        rows = await self._pending_contradictions_for(tenant_id, memory_id)
        for appr in rows:
            appr.status = "rejected"
            appr.resolved_at = datetime.now(UTC)
            appr.resolution_note = "The new memory was rejected; the old one stays."
        removed = await links.delete_links_of_rejected_memory(
            self.session, uuid.UUID(str(memory_id)), tenant_id
        )
        if removed:
            logger.info("Deleted %d links of rejected memory %s", removed, memory_id)
        await self.session.flush()
        return len(rows)

    async def _apply_autonomous_action(
        self, tenant_id: str, appr: Approval, approve: bool, resolved_by: str | None
    ) -> None:
        """Resolve the linked autonomy approval-queue entry; execute on approve.

        ``appr.payload`` carries the autonomy-side identifiers written by the
        ``AutonomousApprovalProducer`` (``approval_id`` — the ``approval_queue``
        row; ``auto_action_id`` — the queued ``AutoAction``). Imports are lazy
        to avoid an import cycle between ``life_graph.runtime`` (which
        wires this service) and the autonomy pipeline it depends on here.
        Defensive: a malformed payload (missing autonomy approval id) resolves
        the generic approval without acting, matching the sibling handlers.

        Idempotent retry-tap tolerance: the autonomy-side ``resolve()`` and
        ``execute_pending()`` each commit in their own session, independent of
        this method's caller flushing ``appr.status``. If ``execute_pending``
        raised a genuine infra error on a first attempt, the autonomy side is
        already committed "approved" while the generic feed row never
        resolved. A user retry re-enters this method: the autonomy
        ``resolve()`` then raises "already resolved" (see
        ``life_graph.autonomy.approvals.service.ApprovalService.resolve``,
        which raises ``ValueError(f"Approval already resolved: {status}")``)
        — tolerate exactly that case (not any other ``ValueError``, e.g. "not
        found"), and only when the queue decided the same way, and continue
        to ``execute_pending`` so the retry can still run the action. A queue
        that decided the other way is a conflict (``ApprovalConflictError``,
        409), except a reject that abandons this row's own failed attempt.
        :meth:`_check_queue_agrees` refuses the same before anything runs.
        Symmetrically, if the action already executed on a
        prior attempt, ``execute_pending`` raises
        ``ValueError(f"Cannot execute action in status: {status}")`` (see
        ``life_graph.autonomy.pipeline.service.AutoFixService.execute_pending``)
        — also swallowed, so the retry resolves the feed row cleanly instead
        of surfacing a stale error.

        Phase B2 Task 4: ``execute_pending`` on a ``kind="agent_task"``
        action can hit a ``dispatch_task`` failure (e.g. a WIP-limit
        ``DispatchError``). That is caught inside ``AutoFixService._run_action``
        and turned into an ordinary ``status="failure"`` ``AutoActionResponse``
        instead of raising — so it never reaches either ``except`` clause
        below. No broadening of the narrow ``ValueError`` swallow was needed
        here: ``appr.status`` is already set to "approved"/"rejected" by the
        caller (``resolve()``, above) before this method runs, so the generic
        feed row resolves on a normal return regardless of whether the
        underlying execution succeeded or failed — a failed-but-completed
        agent_task is still a *resolved* approval.
        """
        get_approval_service, get_autofix_service = _autonomy_services()

        payload = appr.payload or {}
        autonomy_approval_id = payload.get("approval_id")
        auto_action_id = payload.get("auto_action_id")
        if not autonomy_approval_id:
            return

        try:
            await get_approval_service().resolve(
                tenant_id=tenant_id,
                approval_id=autonomy_approval_id,
                decision="approve" if approve else "reject",
                note=appr.resolution_note,
                resolved_by=resolved_by,
                # This row is the copy being resolved (and locked) right here.
                close_feed=False,
            )
        except ValueError as exc:
            if "already resolved" not in str(exc):
                raise
            # "Already resolved" is a harmless repeat only when the queue
            # decided the same way. It used to be swallowed whatever it said,
            # so a reject here after the queue had approved reported
            # "rejected" over an approved action (audit H9).
            status = getattr(exc, "status", None) or str(exc).rsplit(":", 1)[-1].strip()
            if not approve and _execution(appr) and _queue_outcome(status) == "approved":
                # Abandoning an attempt this row started (it approved the
                # queue entry, then failed part-way or never reported): the
                # owner's reject only closes this row; nothing runs it again.
                logger.info(
                    "Autonomous action approval %s: rejected after attempt %s; the queue"
                    " entry stays approved as that attempt left it",
                    autonomy_approval_id,
                    _execution(appr).get("attempt"),
                )
                return
            problem = _queue_disagreement(status, approve, claimed=False)
            if problem:
                raise ApprovalConflictError(problem) from None
            logger.info(
                "Autonomous action approval %s: autonomy side already resolved "
                "(%s) — retry-tap, continuing",
                autonomy_approval_id,
                exc,
            )

        if approve and auto_action_id:
            try:
                await get_autofix_service().execute_pending(tenant_id, auto_action_id)
            except ValueError as exc:
                if "Cannot execute action in status" not in str(exc):
                    raise
                logger.info(
                    "Autonomous action %s: already executed — retry-tap, "
                    "resolving feed row without re-running (%s)",
                    auto_action_id,
                    exc,
                )

    async def _check_queue_agrees(self, tenant_id: str, appr: Approval, approve: bool) -> None:
        """409 before anything runs when the autonomy queue already decided otherwise.

        The queue entry's status is read without a lock:
        ``_apply_autonomous_action`` re-checks under the queue's own lock, so
        a decision that lands in between still ends in a conflict, not a
        wrong report.
        """
        get_approval_service, _ = _autonomy_services()

        queue_id = (appr.payload or {}).get("approval_id")
        if not queue_id:
            return
        status = await get_approval_service().status_of(tenant_id, str(queue_id))
        if not isinstance(status, str) or status == "pending":
            return
        problem = _queue_disagreement(status, approve, claimed=bool(_execution(appr)))
        if problem:
            raise ApprovalConflictError(problem)


async def _exempt_from_idle_timeout(session: Any) -> None:
    """``SET LOCAL idle_in_transaction_session_timeout = 0`` on Postgres.

    The engine sets that timeout (storage/database.py, 600 s by default) so a
    forgotten transaction cannot pin a connection. A claimed side effect may
    read (the deploy's pinned-command check) and then idle through a command
    of up to ``DEPLOY_TIMEOUT_SECONDS`` plus smoke and rollback; without this
    the server closed the connection and the outcome could not be recorded.
    Since P0 this transaction starts after the claim is committed and holds
    no row lock. ``LOCAL`` scopes it to this transaction only.

    A no-op on any other dialect, and for test doubles with no bind.
    """
    get_bind = getattr(session, "get_bind", None)
    if get_bind is None:
        return
    try:
        dialect = get_bind().dialect.name
    except Exception:  # noqa: BLE001 - unbound session: nothing to configure
        return
    if dialect != "postgresql":
        return
    from sqlalchemy import text

    await session.execute(text("SET LOCAL idle_in_transaction_session_timeout = 0"))


def _execution(appr: Any) -> dict:
    """The execution claim on *appr* (``payload["execution"]``), or ``{}``."""
    value = (getattr(appr, "payload", None) or {}).get("execution")
    return value if isinstance(value, dict) else {}


def _autonomy_services() -> tuple[Any, Any]:
    """``(get_approval_service, get_autofix_service)`` from ``life_graph.runtime``.

    Imported on use: ``runtime`` wires this service, so a module-level import
    would be a cycle.
    """
    from life_graph.runtime import get_approval_service, get_autofix_service

    return get_approval_service, get_autofix_service


def _queue_outcome(queue_status: str) -> str:
    """An ``approval_queue.status`` as the feed's approved/rejected."""

    return FEED_STATUS_FOR.get(queue_status, "rejected")


def _queue_disagreement(queue_status: str, approve: bool, *, claimed: bool) -> str | None:
    """Why deciding an ``autonomous_action`` row would contradict its queue entry, or None.

    ``claimed``: this row carries an execution claim, i.e. its own earlier
    attempt approved the queue entry; rejecting then abandons that attempt
    and is not a contradiction.
    """
    outcome = _queue_outcome(queue_status)
    if approve and outcome == "rejected":
        return (
            f"{queue_status} in the autonomy queue; approving it here would report"
            " an approval that did not happen. Ask the agent again if it is still wanted"
        )
    if not approve and outcome == "approved" and not claimed:
        return (
            "approved in the autonomy queue; rejecting it here would not undo that."
            " Approve it here to run it, or leave it"
        )
    return None


async def resolve_feed_copy(
    session_factory,
    tenant_id: str,
    feed_id: str,
    decision: str,
    note: str | None,
    resolved_by: str | None,
) -> dict[str, Any]:
    """Resolve one feed row in its own transaction, as ``POST /approvals/{id}/...`` does.

    Used by the autonomy queue's routes for an entry with a feed copy, so that
    approving from either list runs the action the same way (with the
    at-most-once claim) and resolves both stores. Raises the service's errors
    (``LookupError``, ``ApprovalAlreadyResolvedError`` and subclasses,
    ``ApprovalActionError``); emits ``APPROVAL_RESOLVED`` after the commit.
    """
    async with session_factory() as session:
        try:
            result = await ApprovalService(session).resolve(
                tenant_id, feed_id, decision, note=note, resolved_by=resolved_by
            )
        except ApprovalActionError:
            await session.rollback()
            raise
        await session.commit()
    await event_bus.emit(
        EventType.APPROVAL_RESOLVED,
        {
            "id": result["id"],
            "kind": result["kind"],
            "status": result["status"],
            "tenant_id": tenant_id,
        },
        source="approvals",
    )
    return result


def _new_claim(appr: Any, by: str | None) -> dict:
    """A fresh "started" claim for the next attempt at *appr*'s side effect."""
    previous = _execution(appr)
    claim = {
        "state": "started",
        "attempt_id": uuid.uuid4().hex,
        "attempt": int(previous.get("attempt") or 0) + 1,
        "started_at": datetime.now(UTC).isoformat(),
        "by": by,
    }
    if previous:
        claim["previous"] = {
            k: previous.get(k) for k in ("state", "attempt", "started_at", "error") if k in previous
        }
    return claim


def _rerun_safe(kind: str, state: str) -> bool:
    """May an attempt that ended in *state* simply be run again?"""
    if kind in IDEMPOTENT_KINDS:
        return True
    return state == "failed" and kind in FAILS_BEFORE_EFFECT_KINDS


def _stale_after(kind: str) -> int:
    """Seconds after which a "started" claim of *kind* cannot still be running."""
    if kind != "driver_deploy":
        return STALE_CLAIM_SECONDS
    from life_graph.config import settings

    longest = DEPLOY_TIMEOUT_SECONDS + int(settings.post_deploy_smoke_timeout) + 600 + 300
    return max(STALE_CLAIM_SECONDS, longest)


def _is_stale(claim: dict, kind: str, now: datetime | None = None) -> bool:
    """A "started" claim old enough that its attempt must have died."""
    if claim.get("state") != "started":
        return False
    try:
        started = datetime.fromisoformat(str(claim.get("started_at")))
    except ValueError:
        return True  # unreadable: treat as not running rather than block forever
    if started.tzinfo is None:
        started = started.replace(tzinfo=UTC)
    return ((now or datetime.now(UTC)) - started).total_seconds() > _stale_after(kind)


def _covers(delegation: Grant | None, appr: Any, approve: bool, who: str) -> bool:
    """Whether *delegation* was checked for exactly this approval and decision.

    Only a delegate's approve of a delegable kind, and only the grant made for
    this row (the API matched the rule against this approval just before).
    """
    return (
        delegation is not None
        and approve
        and who == "delegate"
        and appr.kind in DELEGABLE_KINDS
        and delegation.kind == appr.kind
        and delegation.approval_id == str(appr.id)
    )


def _check_execution(appr: Any, approve: bool, retry: bool) -> None:
    """Refuse a decision that could run *appr*'s side effect a second time.

    - an attempt is running ("started", not stale): approve and reject both
      wait for it (409 "being applied") — a reject now would be overwritten
      by the attempt's own result, and a second approve would run it twice;
    - an attempt failed part-way or never reported back ("failed",
      "unknown", or a stale "started"): reject is the owner abandoning it;
      approve runs it again only when that is harmless (:func:`_rerun_safe`)
      or the owner explicitly asked to retry.
    """
    claim = _execution(appr)
    state = claim.get("state")
    if state not in ("started", "failed", "unknown"):
        return
    if state == "started" and not _is_stale(claim, appr.kind):
        raise ApprovalAlreadyResolvedError("being applied")
    if not approve or retry:
        return
    if _rerun_safe(appr.kind, "unknown" if state == "started" else state):
        return
    outcome = "failed part-way" if state == "failed" else "has an unknown outcome"
    raise ApprovalNeedsRetryError(
        f"attempted: attempt {claim.get('attempt') or 1} (started {claim.get('started_at')}) "
        f"{outcome}. Check what it did, then approve again with retry to run it again"
    )


def _lock_not_available(exc: Exception) -> bool:
    """True when *exc* is Postgres refusing a ``NOWAIT`` lock (SQLSTATE 55P03)."""
    orig = getattr(exc, "orig", None)
    code = getattr(orig, "sqlstate", None) or getattr(orig, "pgcode", None)
    return code == "55P03"


def _num(value: Any) -> str | None:
    """JSON-safe rendering of a Numeric/Decimal accuracy value."""
    return None if value is None else str(value)


def _post_deploy_plan(meta: dict) -> str:
    """What runs after the deploy, for the approval's detail (shown to the approver)."""
    smoke = meta.get("smoke_command")
    if not smoke:
        return ""
    rollback = meta.get("rollback_command")
    tail = (
        f"and, if it fails, the rollback:\n\n{rollback}\n\n"
        if rollback
        else "No rollback_command is set: a failing smoke check only files a fix task.\n\n"
    )
    return f"Then the smoke check:\n\n{smoke}\n\n{tail}"


async def _communicate_or_kill(proc: Any, timeout: float) -> tuple[bytes, bytes]:
    """``proc.communicate()`` under *timeout*; on expiry, stop the command.

    ``wait_for`` only cancels the read: the command itself (a deploy, a smoke
    check, a rollback) kept running, and a retry started a second one beside
    it. *proc* must have been started with ``start_new_session=True``, so
    SIGKILL to its process group reaches the shell and everything it started.
    The process is reaped before ``TimeoutError`` is re-raised.
    """
    import asyncio
    import contextlib

    from life_graph.drivers.host_exec import kill_process_group

    try:
        return await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except TimeoutError:
        await kill_process_group(proc)
        with contextlib.suppress(TimeoutError, ProcessLookupError):
            await asyncio.wait_for(proc.wait(), timeout=_REAP_TIMEOUT_SECONDS)
        raise


async def _run_shell(command: str, cwd: str, timeout: int) -> tuple[int, str]:
    """Run an operator-set shell command in *cwd*: (exit code, combined output)."""
    import asyncio

    try:
        proc = await asyncio.create_subprocess_shell(
            command,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
            start_new_session=True,  # its own process group: a timeout kills all of it
        )
        out, _ = await _communicate_or_kill(proc, timeout)
    except TimeoutError:
        return 124, f"timed out after {timeout}s and was stopped"
    except OSError as exc:
        return 127, f"could not run: {exc}"
    return proc.returncode or 0, out.decode(errors="replace")


async def retry_auto_merges(
    session_factory, max_age_days: float = 7, *, only_project: Callable[[Any], bool] | None = None
) -> dict[str, int]:
    """Try auto-merge again on pending ``driver_merge`` approvals.

    :meth:`ApprovalService.maybe_auto_merge` runs once, right after the PR is
    opened, when its CI is usually still running; a "checks not green" there
    left the approval pending for good. On 2026-10-19 five agent PRs (#79,
    #81-#84) sat green and unmerged until someone approved them by hand. This
    re-runs the same check (same trust bar, CI still enforced by the merge
    itself) on approvals whose PR asked for auto-merge. Called by the
    15-minute ``sync_dev_task_prs`` job, and every minute for fresh ones of
    hands-free projects by ``land_fresh_merges``.

    Each approval is locked with ``FOR UPDATE SKIP LOCKED`` (one a person is
    approving right now is skipped) and then given the same committed
    execution claim a manual approve takes, before the merge runs: a manual
    approve meanwhile gets 409, and if this process dies mid-merge the claim
    stays behind. Rows whose last attempt is running or has an unknown
    outcome are never retried here; that is for the owner
    (:func:`flag_stale_claims`). A merge that did not go through (not
    trusted, CI not green yet) puts the claim back as it was.
    """
    from datetime import timedelta

    since = datetime.now(UTC) - timedelta(days=max_age_days)
    merged = tried = 0
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(Approval).where(
                        Approval.kind == "driver_merge",
                        Approval.status == "pending",
                        Approval.created_at >= since,
                    )
                )
            )
            .scalars()
            .all()
        )
        candidates = [
            a for a in rows if (a.payload or {}).get("auto_merge") and _sweep_may_merge(a)
        ]
        if only_project is not None:
            candidates = [a for a in candidates if only_project(a.payload.get("project_id"))]
        for candidate in candidates:
            appr = (
                await session.execute(
                    select(Approval)
                    .where(Approval.id == candidate.id, Approval.status == "pending")
                    .with_for_update(skip_locked=True)
                    .execution_options(populate_existing=True)
                )
            ).scalar_one_or_none()
            if appr is None:
                continue  # being resolved by someone else, or already resolved
            if not _sweep_may_merge(appr):
                await session.rollback()  # claimed meanwhile: release the lock, leave it
                continue
            previous = _execution(appr)
            claim = _new_claim(appr, "auto: retry_auto_merges")
            appr.payload = {**(appr.payload or {}), "execution": claim}
            await session.commit()  # the claim is durable; the row lock is released
            await _exempt_from_idle_timeout(session)  # gh may take minutes
            payload = appr.payload or {}
            tried += 1
            svc = ApprovalService(session)
            try:
                await svc.maybe_auto_merge(
                    appr, payload.get("driver") or "", payload.get("project_id"), True
                )
            except Exception as exc:  # maybe_auto_merge handles the expected failures
                logger.warning("Auto-merge retry of %s failed unexpectedly", appr.id, exc_info=True)
                await svc._end_attempt(appr, claim, "unknown", f"{type(exc).__name__}: {exc}")
                continue
            done = dict(appr.payload or {})
            if appr.status == "approved":
                merged += 1
                done["execution"] = {
                    **claim,
                    "state": "done",
                    "finished_at": datetime.now(UTC).isoformat(),
                }
            elif previous:
                done["execution"] = previous  # nothing happened: as it was
            else:
                done.pop("execution", None)
            appr.payload = done
            await session.commit()
    if tried:
        logger.info("Auto-merge retry: %d of %d pending merges went through", merged, tried)
    return {"tried": tried, "merged": merged}


def _sweep_may_merge(appr: Any) -> bool:
    """The auto-merge sweep only retries rows with no claim or a known failure."""
    return _execution(appr).get("state") in (None, "failed")


async def flag_stale_claims(session_factory, now: datetime | None = None) -> int:
    """Turn "started" claims that can no longer be running into "unknown".

    A claim stays "started" only when the process died (or lost its database
    connection) between running a side effect and committing its outcome:
    the effect may or may not have happened. Such an item is still pending,
    and :func:`_check_execution` already refuses to run it again unattended;
    this makes it visible: the claim says "unknown" and the owner is told
    through the "needs your attention" channel (push + Telegram). Re-running
    needs the owner's explicit retry, except for kinds where it is harmless.
    Called by the 15-minute ``sync_dev_task_prs`` job. Returns how many it flagged.
    """
    now = now or datetime.now(UTC)
    flagged = 0
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(Approval).where(
                        Approval.status == "pending",
                        Approval.kind.in_(sorted(DURABLE_CLAIM_KINDS)),
                    )
                )
            )
            .scalars()
            .all()
        )
        stale = [a for a in rows if _is_stale(_execution(a), a.kind, now)]
        for candidate in stale:
            appr = (
                await session.execute(
                    select(Approval)
                    .where(Approval.id == candidate.id, Approval.status == "pending")
                    .with_for_update(skip_locked=True)
                    .execution_options(populate_existing=True)
                )
            ).scalar_one_or_none()
            if appr is None:
                continue
            claim = _execution(appr)
            if not _is_stale(claim, appr.kind, now):
                await session.rollback()
                continue
            appr.payload = {
                **(appr.payload or {}),
                "execution": {
                    **claim,
                    "state": "unknown",
                    "flagged_at": now.isoformat(),
                    "error": (
                        "no outcome was recorded: the process stopped or lost its "
                        "database connection while this ran"
                    ),
                    "rerun_safe": _rerun_safe(appr.kind, "unknown"),
                },
            }
            await session.commit()
            flagged += 1
            how = (
                "Approving it again is safe: it checks what is already done."
                if _rerun_safe(appr.kind, "unknown")
                else "Check what it did; to run it again, approve with retry."
            )
            await event_bus.emit(
                EventType.APPROVAL_FILED,
                {
                    "tenant_id": appr.tenant_id,
                    "kind": "approval_needs_attention",
                    "title": f"Needs attention: {appr.title}",
                    "detail": (
                        f"Approved at {claim.get('started_at')}, but no outcome was recorded. {how}"
                    ),
                },
                source="approvals",
            )
    if flagged:
        logger.warning("Flagged %d approval(s) whose attempt never reported back", flagged)
    return flagged
