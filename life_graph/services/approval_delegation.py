"""Owner-granted approval delegation: let a named agent decide narrow approvals.

Without this, approving a ``driver_objection`` (overruling a reviewer's
objection, services/dev/objection_override.py) is the owner's alone, and no
non-owner key may approve work it asked for itself
(api/approval_identity.refuse_self_approval). Both stay the default. A
delegation is the owner saying, ahead of time and in writing, "this agent may
approve these, under these conditions":

* **Only the owner** creates or revokes a rule (an owner key or a paired
  phone; api/approvals.py uses ``owner_only``). A rule names one non-owner
  service key by its fingerprint (``service-key:<8 hex>``,
  api/approval_identity.key_label), never the owner's own key.
* **Only kinds in** :data:`DELEGABLE_KINDS`. Product and design decisions
  (``OWNER_ONLY_KINDS``), review-lesson tasks (changes to the rules agents
  follow), merges, deploys and everything else are not delegable.
* **Every condition is checked by the server** from the approval, its task's
  kept diff and its project: the caller cannot vouch for any of them. For a
  ``driver_objection``: the reviewer's verdict is one the rule allows, the kept
  diff is complete (not cut), touches only paths the rule allows and changes
  at most ``max_changed_lines`` lines, and the project opens a pull request
  (``pr_mode`` github). In ``pr_mode: local`` the same approve would merge at
  once, so the merge decision would leave the owner: refused. In github mode
  the PR's merge is its own ``driver_merge`` approval, still the owner's.
* **Own requests** are covered only when the rule says ``own_requests``.
* **Rules expire** (30 days by default, 90 at most) and can be revoked; rows
  are never deleted, so the audit trail keeps what was allowed when.
* **Approve only.** Rejecting needs no delegation (it can only stop work).
  With ``approvals_require_owner`` on, no delegation applies at all.

A delegated decision is recorded as a ``delegate`` decision (calibration and
the panel's agreement count only the owner's), with ``payload.delegation``
naming the rule, the agent and the owner who granted it, and a line in the
resolution note.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any, Literal

from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select

from life_graph.models.approval_delegation import ApprovalDelegation
from life_graph.models.db import Approval
from life_graph.services.dev import kept_diff, objection_override
from life_graph.services.dev.local_merge import pr_mode

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

#: The approval kinds a rule may cover. Adding one is a code change, reviewed.
DELEGABLE_KINDS = frozenset({objection_override.KIND})
#: Test files in the layouts the projects use.
TEST_PATHS = (
    "tests/**",
    "**/tests/**",
    "**/__tests__/**",
    "**/test_*.py",
    "**/*_test.py",
    "**/*.test.ts",
    "**/*.test.tsx",
    "**/*.test.js",
    "**/*.spec.ts",
    "**/*.spec.tsx",
)
#: Patterns that would cover every file: a rule must be scoped.
_EVERYTHING = frozenset({"*", "**", "**/*", "/**", "./**"})
MAX_CHANGED_LINES = 500
MAX_DAYS = 90
MAX_ACTIVE_RULES = 20
KEY_LABEL = re.compile(r"^service-key:[0-9a-f]{8}$")
NO_RULE = "No delegation rule from the owner lets this caller approve this."


def _glob_regex(pattern: str) -> re.Pattern[str]:
    """A path glob as a regex: ``**/`` any directories (or none), ``**`` anything,
    ``*`` and ``?`` within one path segment."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def path_allowed(path: str, patterns: list[str] | tuple[str, ...]) -> bool:
    """Whether *path* (repo-relative, ``/``-separated) matches one of *patterns*."""
    clean = path.strip().lstrip("/")
    if not clean or ".." in clean.split("/"):
        return False
    return any(_glob_regex(p).match(clean) for p in patterns)


def changed_lines(diff_text: str) -> int:
    """Added plus removed lines of a unified diff (file headers not counted)."""
    return sum(
        1
        for line in diff_text.splitlines()
        if line[:1] in "+-" and not line.startswith(("+++ ", "--- "))
    )


class RuleIn(BaseModel):
    """What the owner sends to create a rule."""

    kind: Literal["driver_objection"] = "driver_objection"
    delegate: str = Field(..., description="The agent's key label, service-key:<8 hex>")
    name: str = Field("claude", min_length=1, max_length=40, pattern=r"^[A-Za-z0-9 ._-]+$")
    paths: list[str] = Field(default_factory=lambda: list(TEST_PATHS), min_length=1, max_length=20)
    max_changed_lines: int = Field(200, ge=1, le=MAX_CHANGED_LINES)
    verdicts: list[Literal["needs_person", "objected"]] = Field(
        default_factory=lambda: ["needs_person"], min_length=1
    )
    project_ids: list[uuid.UUID] = Field(default_factory=list, max_length=50)
    own_requests: bool = False
    expires_in_days: int = Field(30, ge=1, le=MAX_DAYS)

    @field_validator("delegate")
    @classmethod
    def _key_label(cls, value: str) -> str:
        value = value.strip()
        if not KEY_LABEL.match(value):
            raise ValueError("delegate must be a service key label: service-key:<8 hex>")
        return value

    @field_validator("paths")
    @classmethod
    def _scoped(cls, value: list[str]) -> list[str]:
        cleaned = [p.strip() for p in value if p.strip()]
        if not cleaned:
            raise ValueError("paths must name at least one pattern")
        for p in cleaned:
            if len(p) > 100 or p in _EVERYTHING or ".." in p.split("/"):
                raise ValueError(f"path pattern {p!r} is not allowed: a rule must be scoped")
        return cleaned


@dataclass(frozen=True)
class Grant:
    """A rule that covers one approval, as checked just now."""

    rule_id: str
    name: str
    delegate: str
    kind: str
    approval_id: str
    granted_by: str
    facts: dict[str, Any] = field(default_factory=dict)

    def record(self) -> dict[str, Any]:
        """What goes on the approval's payload as ``delegation``."""
        return asdict(self)

    def note_line(self) -> str:
        return (
            f"Decided by {self.name} ({self.delegate}) under the owner's delegation "
            f"rule {self.rule_id[:8]}, granted by {self.granted_by}."
        )


@dataclass
class Match:
    """The result of :func:`grant_for`: a grant, or why none applied."""

    grant: Grant | None = None
    reasons: list[str] = field(default_factory=list)

    def refusal(self) -> str:
        return f"{NO_RULE} {'; '.join(self.reasons)}" if self.reasons else NO_RULE


def serialize(rule: ApprovalDelegation, now: datetime | None = None) -> dict[str, Any]:
    now = now or datetime.now(UTC)
    active = rule.revoked_at is None and rule.expires_at > now
    return {
        "id": str(rule.id),
        "kind": rule.kind,
        "delegate": rule.delegate,
        "name": rule.name,
        "conditions": rule.conditions or {},
        "created_by": rule.created_by,
        "created_at": rule.created_at.isoformat() if rule.created_at else None,
        "expires_at": rule.expires_at.isoformat() if rule.expires_at else None,
        "revoked_at": rule.revoked_at.isoformat() if rule.revoked_at else None,
        "revoked_by": rule.revoked_by,
        "active": active,
    }


async def list_rules(session: AsyncSession, tenant_id: str) -> list[dict[str, Any]]:
    rows = (
        (
            await session.execute(
                select(ApprovalDelegation)
                .where(ApprovalDelegation.tenant_id == tenant_id)
                .order_by(ApprovalDelegation.created_at.desc())
            )
        )
        .scalars()
        .all()
    )
    now = datetime.now(UTC)
    return [serialize(r, now) for r in rows]


async def _active(
    session: AsyncSession, tenant_id: str, now: datetime, *, kind: str | None = None
) -> list[ApprovalDelegation]:
    query = select(ApprovalDelegation).where(
        ApprovalDelegation.tenant_id == tenant_id,
        ApprovalDelegation.revoked_at.is_(None),
        ApprovalDelegation.expires_at > now,
    )
    if kind is not None:
        query = query.where(ApprovalDelegation.kind == kind)
    return list((await session.execute(query.order_by(ApprovalDelegation.created_at))).scalars())


class DelegationLimitError(Exception):
    """Too many active rules for one tenant."""


async def create_rule(
    session: AsyncSession, tenant_id: str, body: RuleIn, created_by: str
) -> dict[str, Any]:
    now = datetime.now(UTC)
    if len(await _active(session, tenant_id, now)) >= MAX_ACTIVE_RULES:
        raise DelegationLimitError(
            f"At most {MAX_ACTIVE_RULES} active delegation rules; revoke one first."
        )
    rule = ApprovalDelegation(
        id=uuid.uuid4(),
        tenant_id=tenant_id,
        kind=body.kind,
        delegate=body.delegate,
        name=body.name.strip(),
        conditions={
            "paths": body.paths,
            "max_changed_lines": body.max_changed_lines,
            "verdicts": sorted(set(body.verdicts)),
            "project_ids": [str(p) for p in body.project_ids],
            "own_requests": body.own_requests,
        },
        created_by=created_by,
        created_at=now,
        expires_at=now + timedelta(days=body.expires_in_days),
    )
    session.add(rule)
    await session.flush()
    return serialize(rule, now)


async def revoke_rule(
    session: AsyncSession, tenant_id: str, rule_id: str, revoked_by: str
) -> dict[str, Any] | None:
    """Revoke a rule (idempotent: an already revoked one is returned as it is)."""
    try:
        pk = uuid.UUID(str(rule_id))
    except ValueError:
        return None
    rule = await session.get(ApprovalDelegation, pk)
    if rule is None or rule.tenant_id != tenant_id:
        return None
    if rule.revoked_at is None:
        rule.revoked_at = datetime.now(UTC)
        rule.revoked_by = revoked_by
        await session.flush()
    return serialize(rule)


async def _objection_facts(session: AsyncSession, tenant_id: str, appr: Approval) -> dict[str, Any]:
    """What a ``driver_objection`` rule is checked against, all read server-side."""
    payload = appr.payload or {}
    task_id = str(payload.get("task_id") or appr.source_ref or "")
    diff = await kept_diff.kept(session, tenant_id, task_id, max_chars=kept_diff.MAX_BYTES + 1)
    text = (diff or {}).get("diff") or ""
    return {
        "task_id": task_id,
        "project_id": str(payload.get("project_id") or ""),
        "verdict": str(payload.get("verdict") or ""),
        "pr_mode": await pr_mode(session, payload.get("project_id"), tenant_id),
        "has_diff": bool(text.strip()),
        "truncated": bool((diff or {}).get("truncated")),
        "files": kept_diff.changed_files(text),
        "changed_lines": changed_lines(text),
        "diff_hash": (diff or {}).get("diff_hash"),
    }


def _misses(rule: ApprovalDelegation, facts: dict[str, Any], own: bool) -> list[str]:
    """Why *rule* does not cover an objection with these *facts* (empty: it does)."""
    cond = rule.conditions or {}
    misses: list[str] = []
    if facts["verdict"] not in (cond.get("verdicts") or []):
        misses.append(f"verdict {facts['verdict'] or 'unknown'} is not delegated")
    projects = cond.get("project_ids") or []
    if not facts["project_id"]:
        misses.append("the approval names no project")
    elif projects and facts["project_id"] not in projects:
        misses.append("the project is not in the rule")
    if facts["pr_mode"] != "github":
        misses.append("the project merges locally, so approving would merge at once")
    if not facts["has_diff"] or facts["truncated"]:
        misses.append("the task's kept diff is missing or was cut")
    outside = [f for f in facts["files"] if not path_allowed(f, cond.get("paths") or [])]
    if outside:
        misses.append(f"changes files outside the rule's paths: {', '.join(outside[:5])}")
    limit = int(cond.get("max_changed_lines") or 0)
    if facts["changed_lines"] > limit:
        misses.append(f"changes {facts['changed_lines']} lines (rule allows {limit})")
    if own and not cond.get("own_requests"):
        misses.append("the caller asked for this work itself, and the rule does not cover that")
    return misses


async def grant_for(
    session: AsyncSession,
    tenant_id: str,
    approval_id: str,
    caller: str,
    requested_by: str | None,
    now: datetime | None = None,
) -> Match:
    """The first active rule letting *caller* approve *approval_id*, or why none does.

    *caller* is the non-owner key label (api/approval_identity.resolver);
    *requested_by* who asked for the work (api/approvals._requested_by).
    """
    now = now or datetime.now(UTC)
    if not KEY_LABEL.match(caller or ""):
        return Match()
    try:
        pk = uuid.UUID(str(approval_id))
    except (TypeError, ValueError):
        return Match()
    appr = await session.get(Approval, pk)
    if appr is None or appr.tenant_id != tenant_id or appr.status != "pending":
        return Match()
    if appr.kind not in DELEGABLE_KINDS:
        return Match()
    rules = [
        r for r in await _active(session, tenant_id, now, kind=appr.kind) if r.delegate == caller
    ]
    if not rules:
        return Match()
    facts = await _objection_facts(session, tenant_id, appr)
    own = bool(requested_by) and requested_by == caller
    reasons: list[str] = []
    for rule in rules:
        misses = _misses(rule, facts, own)
        if not misses:
            return Match(
                Grant(
                    rule_id=str(rule.id),
                    name=rule.name,
                    delegate=rule.delegate,
                    kind=appr.kind,
                    approval_id=str(appr.id),
                    granted_by=rule.created_by,
                    facts={k: facts[k] for k in ("verdict", "files", "changed_lines", "diff_hash")},
                )
            )
        reasons.extend(misses)
    return Match(reasons=list(dict.fromkeys(reasons)))
