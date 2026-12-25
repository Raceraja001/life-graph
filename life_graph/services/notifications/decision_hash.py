"""What exactly an approval decides, as one hash.

A decision made away from the review surface (a push button, the phone diff
view, an answer card) carries the hash of what the owner was shown, and the
server refuses it when the approval now means something else
(race-app docs/research/2026-11-30-feature-scan, item 2; the safety flag
"no offline-queued decisions without a diff-hash check").

* A dev-task approval that names its landed commits (``repo_path``,
  ``base_commit``, ``head_commit`` -- driver_pr, driver_merge and the deploy
  copied from them) is the **diff**: the SHA-256 of ``git diff base head``,
  the same text ``GET /kernel/drivers/tasks/{id}/diff`` returns (in full,
  before its size cap). A continued task updates its pending PR approval in
  place with new commits, so the hash changes and an old tap is refused.
* Anything else is its **content**: kind, title, detail and payload (minus
  bookkeeping the decision itself writes), canonical JSON, SHA-256.

When git cannot read the diff the content hash is used instead, so an
outage never matches a hash minted from a readable diff: fail closed.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from sqlalchemy import select

from life_graph.models.db import Approval
from life_graph.services.dev.github_pr import landed_diff

#: Payload keys written by deciding (or trying to), not part of what is decided.
_BOOKKEEPING = frozenset({"execution", "decided_by", "reject_requested"})
_SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")


def diff_hash(diff_text: str) -> str:
    """SHA-256 hex of a unified diff's full text."""
    return hashlib.sha256(diff_text.encode("utf-8", errors="replace")).hexdigest()


def content_hash(kind: str, title: str | None, detail: str | None, payload: dict | None) -> str:
    """SHA-256 hex of an approval's canonical content (bookkeeping keys left out)."""
    body = {k: v for k, v in (payload or {}).items() if k not in _BOOKKEEPING}
    canonical = json.dumps(
        {"kind": kind, "title": title or "", "detail": detail or "", "payload": body},
        sort_keys=True,
        default=str,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def has_commits(payload: dict | None) -> bool:
    """Whether the approval names a landed change git can diff."""
    p = payload or {}
    return bool(
        p.get("repo_path")
        and _SHA_RE.match(str(p.get("base_commit") or ""))
        and _SHA_RE.match(str(p.get("head_commit") or ""))
    )


async def decision_hash(appr: Any) -> str:
    """The hash of what deciding *appr* means right now (see the module doc)."""
    payload = getattr(appr, "payload", None) or {}
    if has_commits(payload):
        diff = await landed_diff(
            payload["repo_path"], payload["base_commit"], payload["head_commit"]
        )
        if diff:
            return diff_hash(diff)
    return content_hash(
        str(getattr(appr, "kind", "") or ""),
        getattr(appr, "title", None),
        getattr(appr, "detail", None),
        payload,
    )


STALE_DIFF = (
    "stale_diff: This change was updated after you were shown it. "
    "Open race-app and review the new diff."
)


def matches(expected: str | None, current: str) -> bool:
    """Whether the hash a client decided on is the current one (case-insensitive)."""
    return bool(expected) and str(expected).strip().lower() == current


#: The approvals a dev task's diff view decides (GET /kernel/drivers/tasks/{id}/diff).
DIFF_DECISION_KINDS = ("driver_pr", "driver_merge", "driver_deploy")


#: Hashes of landed diffs already worked out, by (repo, base commit, head commit).
#: Commits never change, so an entry is never stale; the oldest go first.
_landed_hashes: dict[tuple[str, str, str], str] = {}
_LANDED_HASHES_MAX = 500


async def add_decision_hashes(rows: list[dict[str, Any]]) -> None:
    """Put ``decision_hash`` on the pending PR / merge / deploy rows of an approvals list.

    The list is polled, so a landed diff is hashed once and remembered. A diff
    git could not read is not remembered: its content hash is given for now.
    """
    for row in rows:
        if row.get("status") != "pending" or row.get("kind") not in DIFF_DECISION_KINDS:
            continue
        payload = row.get("payload") or {}
        if has_commits(payload):
            key = (str(payload["repo_path"]), payload["base_commit"], payload["head_commit"])
            if key in _landed_hashes:
                row["decision_hash"] = _landed_hashes[key]
                continue
            diff = await landed_diff(*key)
            if diff:
                if len(_landed_hashes) >= _LANDED_HASHES_MAX:
                    _landed_hashes.pop(next(iter(_landed_hashes)))
                row["decision_hash"] = _landed_hashes[key] = diff_hash(diff)
                continue
        row["decision_hash"] = content_hash(
            row["kind"], row.get("title"), row.get("detail"), payload
        )


async def pending_decision_for_task(session: Any, tenant_id: str, task_id: str) -> dict | None:
    """The newest pending PR / merge / deploy approval of a dev task, with its hash.

    ``{id, kind, status, title, decision_hash}``, or None when nothing about
    the task's change is waiting on the owner. The phone diff view's
    Approve / Reject bar decides this one, sending ``decision_hash`` back as
    ``expected_hash``.
    """
    appr = (
        await session.execute(
            select(Approval)
            .where(
                Approval.tenant_id == tenant_id,
                Approval.status == "pending",
                Approval.kind.in_(DIFF_DECISION_KINDS),
                Approval.payload["task_id"].astext == task_id,
            )
            .order_by(Approval.created_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if appr is None:
        return None
    return {
        "id": str(appr.id),
        "kind": appr.kind,
        "status": appr.status,
        "title": appr.title,
        "decision_hash": await decision_hash(appr),
    }
