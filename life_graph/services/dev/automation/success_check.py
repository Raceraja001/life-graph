"""A scheduled job's success check: its own definition of done (pure, plus one port).

A job's task can "finish" and still not have done its job: a nightly health
check that changed code when it should have found nothing, or a sweep whose
result does not hold. ``ScheduledDevJob.success_check`` (settings.py) says what
done means, checked once per run after the task finished
(:meth:`Scheduler._observe`):

* ``expect`` -- the task's outcome must be one of these words
  (:func:`outcome_words`): ``no_changes``, ``merged``, ``waiting`` (a change
  waits for the owner) or ``completed``;
* ``command`` -- runs on the project's checkout in the verifier sandbox (no
  network, read-only) and must exit 0 (:class:`SuccessChecker`).

A failed check trips the job's breaker at once (automatic starts stop until the
owner resets it) and shows in the morning report; an inconclusive one (no
sandbox, a timeout) is reported but trips nothing. Idea from goose's recipe
``retry.checks`` (block/goose, Apache-2.0); no code was ported.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from life_graph.services.dev.automation.status import no_changes

if TYPE_CHECKING:
    from datetime import datetime

    from life_graph.services.dev.automation.ports import SuccessChecker
    from life_graph.services.dev.automation.settings import SuccessCheck

PASSED, FAILED, INCONCLUSIVE = "passed", "failed", "inconclusive"
#: Stages where a change waits for the owner (a PR or a merge to approve).
WAITING_STAGES = frozenset({"awaiting_pr", "pr_open", "awaiting_merge"})
DETAIL_MAX = 300


def outcome_words(view: dict[str, Any] | None) -> set[str]:
    """What the task's outcome counts as, in ``SuccessCheck.expect``'s words."""
    if not view:
        return set()
    words: set[str] = set()
    stage = view.get("stage")
    if view.get("status") == "completed":
        words.add("completed")
    if no_changes(view):
        words.add("no_changes")
    if stage in ("merged", "landed"):
        words.add("merged")
    if stage in WAITING_STAGES:
        words.add("waiting")
    return words


def result(status: str, detail: str, now: datetime) -> dict[str, Any]:
    return {"status": status, "detail": detail[:DETAIL_MAX], "at": now.isoformat()}


async def evaluate(
    check: SuccessCheck,
    view: dict[str, Any],
    project: dict[str, Any] | None,
    checker: SuccessChecker | None,
    tenant_id: str,
    now: datetime,
) -> dict[str, Any]:
    """``{status, detail, at}`` for *check* on the finished task *view*."""
    if check.expect:
        got = outcome_words(view)
        if not got & set(check.expect):
            seen = view.get("stage") or view.get("status") or "unknown"
            return result(
                FAILED, f"expected {' or '.join(check.expect)}, the task ended {seen}", now
            )
    command = (check.command or "").strip()
    if not command:
        return result(PASSED, f"the task ended {' / '.join(sorted(outcome_words(view)))}", now)
    if checker is None or not project:
        return result(INCONCLUSIVE, "the check command could not run here", now)
    ok, output = await checker.run(tenant_id, project, command, check.timeout)
    tail = output.strip().splitlines()[-1] if output.strip() else ""
    if ok is None:
        return result(INCONCLUSIVE, f"`{command}` could not run: {tail or 'no output'}", now)
    if ok:
        return result(PASSED, f"`{command}` passed", now)
    return result(FAILED, f"`{command}` failed: {tail or 'non-zero exit'}", now)
