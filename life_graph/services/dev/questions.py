"""Questions waiting on the owner, answerable from the phone.

race-app docs/research/2026-11-30-feature-scan, item 3 (one interaction form
for questions and permission requests, after Omnara's ``interactions``,
Apache-2.0, ideas only: options, free text, evidence, deny with a reason).
``GET /questions`` lists three kinds in one shape (:func:`list_questions`):

* ``question`` -- a dev task that asked the owner something: its
  ``properties.question = {text, options?, evidence?, asked_by, asked_at?}``
  with no ``answer`` yet. The triage gate parks tasks this way
  (``asked_by: "triage"``); any producer may.
* ``permission`` -- a pending autonomy-queue entry (``approval_queue``) with
  no runnable copy in the unified feed (those already show as approval
  cards). Allow once, or deny with a reason. Never a standing grant: there is
  no "allow for session" and no command-prefix rule here.
  A change that failed its checks is a ``question`` about its task instead
  (services/dev/failed_change.py): try again or drop it.
* ``reason`` -- an approval whose push Reject was tapped
  (``payload.reject_requested``, services/notifications/push_actions.py):
  it waits for the owner's reason before anything is rejected.

Answering a task question (:func:`answer_task_question`) records the answer
on the question and resumes the task through the existing mechanisms: a
parked task gets the answer as a steering message and is resumed
(services/dev/tasks.py ``resume_parked``); a queued or running one gets the
steering message (delivered at its next start or turn boundary,
drivers/steering.py); a finished one is continued in its own session with
the answer as feedback (services/dev/continuation.py ``continue_task``).
The one exception is a triage question's drop option (:func:`is_drop`): the
task is dismissed instead (services/dev/tasks.py ``dismiss_task``, the
``POST /kernel/drivers/tasks/{id}/dismiss`` path), noted "dropped from triage
question" plus any text the owner wrote.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.autonomy.models import ApprovalQueueEntry
from life_graph.core.redaction import redact_secrets
from life_graph.models.db import AgentTask, Approval
from life_graph.runtime import get_approval_service
from life_graph.services.dev import failed_change, task_events, triage
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.continuation import ContinueError, continue_task

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

PROP = "question"
MAX_TEXT_CHARS = 4000
MAX_OPTIONS = 8
MAX_LIST = 200
#: Steering messages a dev task carries (services/dev/task_messages.py).
_STEER_PROP = "steer_messages"
_MESSAGE_STATUSES = frozenset({"queued", "running"})
_GONE_STATUSES = frozenset({"cancelled"})


class QuestionError(Exception):
    """An answer was refused; ``code`` names why, ``http_status`` for the API."""

    def __init__(self, code: str, message: str, http_status: int = 409) -> None:
        super().__init__(message)
        self.code = code
        self.http_status = http_status


# ── Shapes (pure) ─────────────────────────────────────────────


def _clip(value: Any, limit: int = 500) -> str:
    text = str(value if value is not None else "").strip()
    return text if len(text) <= limit else f"{text[: limit - 1]}…"


def normalize_options(raw: Any) -> list[dict[str, str]]:
    """``[{id, label}]`` from a list of strings or ``{id?, label|text}`` dicts."""
    out: list[dict[str, str]] = []
    if not isinstance(raw, list):
        return out
    for index, item in enumerate(raw[:MAX_OPTIONS]):
        if isinstance(item, dict):
            label = _clip(item.get("label") or item.get("text") or "", 200)
            ident = _clip(item.get("id") or f"o{index + 1}", 64)
        else:
            label, ident = _clip(item, 200), f"o{index + 1}"
        if label:
            out.append({"id": ident, "label": label})
    return out


def normalize_evidence(raw: Any) -> list[dict[str, str]]:
    """``[{label, value}]`` from a dict, a list of pairs/strings, or one string."""
    if isinstance(raw, dict):
        return [{"label": _clip(k, 80), "value": _clip(v)} for k, v in list(raw.items())[:12]]
    if isinstance(raw, list):
        out = []
        for item in raw[:12]:
            if isinstance(item, dict):
                out.append(
                    {
                        "label": _clip(item.get("label") or "Evidence", 80),
                        "value": _clip(item.get("value") or item.get("text") or ""),
                    }
                )
            else:
                out.append({"label": "Evidence", "value": _clip(item)})
        return out
    if isinstance(raw, str) and raw.strip():
        return [{"label": "Evidence", "value": _clip(raw)}]
    return []


def normalize_question(raw: Any) -> dict[str, Any] | None:
    """A task's ``properties.question`` in one shape, or None when there is none."""
    if isinstance(raw, str):
        raw = {"text": raw}
    if not isinstance(raw, dict):
        return None
    text = _clip(raw.get("text") or raw.get("question") or "", MAX_TEXT_CHARS)
    if not text:
        return None
    return {
        "text": text,
        "options": normalize_options(raw.get("options")),
        "evidence": normalize_evidence(raw.get("evidence")),
        "asked_by": _clip(raw.get("asked_by") or "agent", 64),
        "asked_at": raw.get("asked_at"),
        "answer": raw.get("answer"),
        # Set when the owner released the task without answering ("resume
        # now", services/dev/tasks.py ``_unpark``): no longer waiting.
        "resolved_at": raw.get("resolved_at"),
    }


def _item(**fields: Any) -> dict[str, Any]:
    base = {
        "options": [],
        "allows_text": True,
        "text_required": False,
        "evidence": [],
        "deny": None,
        "task_id": None,
        "approval_id": None,
        "decision_hash": None,
        "asked_at": None,
    }
    return {**base, **fields}


def triage_evidence(record: Any) -> list[dict[str, str]]:
    """What the triage gate found (``properties.triage``), as evidence rows.

    The verdict, its reason and the reproduction test it wrote (the bound test
    node ids, or the file when none were bound -- an unreproducible bug's test
    passed on the base and was removed). Never the test's source.
    """
    if not isinstance(record, dict):
        return []
    rows = [
        {"label": label, "value": _clip(record.get(key))}
        for label, key in (("Triage verdict", "verdict"), ("Triage reason", "reason"))
        if record.get(key)
    ]
    repro = record.get("repro")
    if isinstance(repro, dict) and repro.get("path"):
        nodes = [str(n) for n in repro.get("nodes") or [] if n]
        rows.append(
            {"label": "Reproduction test", "value": _clip(", ".join(nodes) or repro["path"])}
        )
        code = (repro.get("base") or {}).get("returncode")
        if code is not None:
            rows.append({"label": "Base commit run", "value": f"exit {code}"})
    return rows


def task_item(task: Any) -> dict[str, Any] | None:
    """The card for a dev task's unanswered question, or None."""
    props = task.properties or {}
    q = normalize_question(props.get(PROP))
    if (
        q is None
        or q["answer"]
        or q["resolved_at"]
        or task.status in _GONE_STATUSES
        or props.get("dismissed")
    ):
        return None
    evidence = list(q["evidence"])
    if q["asked_by"] == "triage":
        raw = props.get(PROP)
        verdict = raw.get("verdict") if isinstance(raw, dict) else None
        found = triage_evidence(props.get("triage"))
        if verdict and not any(r["label"] == "Triage verdict" for r in found):
            found.insert(0, {"label": "Triage verdict", "value": _clip(verdict)})
        evidence += found
    evidence.append({"label": "Task status", "value": str(task.status)})
    return _item(
        id=f"task:{task.id}",
        kind="question",
        asked_by=q["asked_by"],
        title=_clip(task.title or "Dev task", 200),
        text=q["text"],
        options=q["options"],
        allows_text=True,
        text_required=not q["options"],
        evidence=evidence,
        task_id=str(task.id),
        asked_at=q["asked_at"]
        or (task.updated_at.isoformat() if getattr(task, "updated_at", None) else None),
    )


REASON_OPTIONS = [
    {"id": "reject", "label": "Reject with this reason"},
    {"id": "keep", "label": "Keep it pending"},
]


def reason_item(appr: Any) -> dict[str, Any] | None:
    """The card asking why the owner tapped Reject on an approval's push."""
    requested = (appr.payload or {}).get("reject_requested")
    if appr.status != "pending" or not isinstance(requested, dict):
        return None
    task_id = (appr.payload or {}).get("task_id")
    return _item(
        id=f"approval:{appr.id}",
        kind="reason",
        asked_by="you (notification)",
        title=_clip(f"Why reject: {appr.title}", 200),
        text="You tapped Reject on the notification. Say why, so the agent knows what to change.",
        options=[dict(o) for o in REASON_OPTIONS],
        # Only "reject" needs the reason (enforced on answer); "keep" needs none.
        text_required=False,
        evidence=[
            {"label": "Approval", "value": str(appr.kind)},
            {"label": "Decision", "value": str(requested.get("decision_hash") or "")[:12]},
        ],
        task_id=str(task_id) if task_id else None,
        approval_id=str(appr.id),
        decision_hash=requested.get("decision_hash"),
        asked_at=requested.get("at"),
    )


PERMISSION_OPTIONS = [{"id": "allow_once", "label": "Allow once"}]


def permission_item(entry: Any) -> dict[str, Any]:
    """The card for a pending autonomy-queue entry (a permission request)."""
    evidence = [
        {"label": label, "value": _clip(value)}
        for label, value in (
            ("Command", entry.action_command),
            ("Risk", entry.risk_level),
            ("Agent", entry.agent_id),
            ("Impact", entry.estimated_impact),
        )
        if value
    ]
    return _item(
        id=f"permission:{entry.id}",
        kind="permission",
        asked_by=_clip(entry.agent_id or "autonomy", 64),
        title=_clip(entry.action_name or "Permission request", 200),
        text=_clip(entry.trigger_detail or "", MAX_TEXT_CHARS),
        options=[dict(o) for o in PERMISSION_OPTIONS],
        allows_text=False,
        evidence=evidence,
        deny={"label": "Deny", "reason_required": True},
        asked_at=entry.created_at.isoformat() if entry.created_at else None,
    )


def compose_answer(question: str, option_label: str | None, text: str | None) -> str:
    """The steering message / continue feedback the agent receives."""
    lines = ["The owner answered your question.", f"Question: {_clip(question, 1500)}"]
    if option_label:
        lines.append(f"Answer: {option_label}")
    if text:
        lines.append(("Answer: " if not option_label else "Note: ") + _clip(text, 2000))
    return "\n".join(lines)


# ── Reads ─────────────────────────────────────────────────────


async def list_questions(session: AsyncSession, tenant_id: str) -> list[dict[str, Any]]:
    """Every question waiting on the owner, newest first (see the module doc)."""
    tasks = (
        (
            await session.execute(
                select(AgentTask)
                .where(
                    AgentTask.tenant_id == tenant_id,
                    dev_tasks._kind_filter(),
                    AgentTask.properties.has_key(PROP),
                )
                .order_by(AgentTask.created_at.desc())
                .limit(MAX_LIST)
            )
        )
        .scalars()
        .all()
    )
    items = [i for i in (task_item(t) for t in tasks) if i]

    approvals = (
        (
            await session.execute(
                select(Approval)
                .where(
                    Approval.tenant_id == tenant_id,
                    Approval.status == "pending",
                    Approval.payload.has_key("reject_requested"),
                )
                .order_by(Approval.created_at.desc())
                .limit(MAX_LIST)
            )
        )
        .scalars()
        .all()
    )
    items += [i for i in (reason_item(a) for a in approvals) if i]

    entries = (
        (
            await session.execute(
                select(ApprovalQueueEntry)
                .where(
                    ApprovalQueueEntry.tenant_id == tenant_id,
                    ApprovalQueueEntry.status == "pending",
                )
                .order_by(ApprovalQueueEntry.created_at.desc())
                .limit(MAX_LIST)
            )
        )
        .scalars()
        .all()
    )
    if entries:
        copies = await get_approval_service().pending_feed_copies(
            tenant_id, [e.id for e in entries]
        )
        failed = await failed_change.tasks_of(session, tenant_id, entries)
        for e in entries:
            if e.id in copies:
                continue
            task = failed.get(str(e.id))
            items.append(_item(**failed_change.card(e, task)) if task else permission_item(e))
    items.sort(key=lambda i: str(i.get("asked_at") or ""), reverse=True)
    return items


# ── Answering a task's question ───────────────────────────────


def _pk(task_id: str) -> uuid.UUID:
    try:
        return uuid.UUID(str(task_id))
    except ValueError:
        raise QuestionError("not_found", "Dev task not found", 404) from None


async def _locked_task(session: Any, tenant_id: str, pk: uuid.UUID) -> AgentTask:
    task = (
        await session.execute(
            select(AgentTask)
            .where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id, dev_tasks._kind_filter())
            .with_for_update()
        )
    ).scalar_one_or_none()
    if task is None:
        raise QuestionError("not_found", "Dev task not found", 404)
    return task


def _check(task: AgentTask, option: str | None, text: str | None) -> tuple[dict, str | None]:
    q = normalize_question((task.properties or {}).get(PROP))
    if q is None:
        raise QuestionError("no_question", "This task is not asking anything", 404)
    if q["answer"]:
        raise QuestionError("already_answered", "This question was already answered")
    label = None
    if option:
        match = next((o for o in q["options"] if o["id"] == option), None)
        if match is None:
            raise QuestionError("bad_option", "That option is not offered", 422)
        label = match["label"]
    if not label and not text:
        raise QuestionError("empty", "Pick an option or write an answer", 422)
    return q, label


DROP_NOTE = "dropped from triage question"


def is_drop(question: dict[str, Any], option: str | None) -> bool:
    """True for a triage question's drop option (services/dev/triage.py).

    By id (``drop``) since the default options carry one; by label for the
    questions parked before that, whose options were positional (``o1``/``o2``).
    """
    if question.get("asked_by") != "triage" or not option:
        return False
    if option == triage.DROP_OPTION:
        return True
    match = next((o for o in question["options"] if o["id"] == option), None)
    return match is not None and match["label"] in triage.DROP_LABELS


def drop_note(text: str | None) -> str:
    """The dismissal note: :data:`DROP_NOTE`, then the owner's text if any."""
    return f"{DROP_NOTE}: {text}"[:1000] if text else DROP_NOTE


def _record(task: AgentTask, answer: dict, message: str | None) -> None:
    props = dict(task.properties or {})
    raw = props.get(PROP)
    question = dict(raw) if isinstance(raw, dict) else {"text": str(raw)}
    question["answer"] = answer
    props[PROP] = question
    if message is not None:
        steer = [dict(m) for m in props.get(_STEER_PROP) or [] if isinstance(m, dict)]
        steer.append(
            {"id": str(uuid.uuid4()), "text": message, "at": answer["at"], "delivered_at": None}
        )
        props[_STEER_PROP] = steer
    task.properties = props


async def answer_task_question(
    session_factory: Any,
    tenant_id: str,
    task_id: str,
    *,
    option: str | None,
    text: str | None,
    by: str,
    decided_by: str,
) -> dict[str, Any]:
    """Record the owner's answer and resume the task (see the module doc).

    Returns ``{outcome, task_id}``: ``resumed`` (was parked), ``message_queued``
    (queued or running), ``continued`` (finished) or ``dismissed`` (a triage
    question's drop option). Raises :class:`QuestionError`; a refused continue
    or dismissal records nothing.
    """
    text = redact_secrets(_clip(text, MAX_TEXT_CHARS)) if text and text.strip() else None
    pk = _pk(task_id)
    task_id = str(pk)
    now = datetime.now(UTC).isoformat()
    async with session_factory() as session:
        task = await _locked_task(session, tenant_id, pk)
        q, label = _check(task, option, text)
        message = compose_answer(q["text"], label, text)
        answer = {
            "option": option,
            "label": label,
            "text": text,
            "by": by,
            "decided_by": decided_by,
            "at": now,
        }
        status = task.status
        # The drop option dismisses instead (dismiss_task takes the row lock itself).
        dropping = is_drop(q, option)
        if not dropping and (status == dev_tasks.PARKED or status in _MESSAGE_STATUSES):
            _record(task, answer, message)
            await session.commit()
    if dropping:
        return await _drop(session_factory, tenant_id, pk, answer)
    if status == dev_tasks.PARKED:
        await dev_tasks.resume_parked(session_factory, tenant_id, task_id)
        outcome = "resumed"
    elif status in _MESSAGE_STATUSES:
        outcome = "message_queued"
    else:
        try:
            await continue_task(session_factory, tenant_id, task_id, message, reason="owner_answer")
        except ContinueError as exc:
            raise QuestionError(exc.code, str(exc), exc.http_status) from exc
        async with session_factory() as session:
            task = await _locked_task(session, tenant_id, pk)
            _record(task, {**answer, "via": "continue"}, None)
            await session.commit()
        outcome = "continued"
    task_events.emit(
        tenant_id, task_id, "question", f"owner answered ({outcome})",
        data={"outcome": outcome, "option": option, "decided_by": decided_by}, source="api",
    )  # fmt: skip
    return {"outcome": outcome, "task_id": task_id}


async def answer_failed_change(
    session_factory: Any,
    tenant_id: str,
    entry_id: str,
    *,
    option: str | None,
    text: str | None,
    by: str,
    decided_by: str,
) -> dict[str, Any]:
    """The answer to a failed change's card, as a :class:`QuestionError` when refused."""
    text = redact_secrets(_clip(text, MAX_TEXT_CHARS)) if text and text.strip() else None
    if option not in (None, failed_change.RETRY, failed_change.DROP):
        raise QuestionError("bad_option", "That option is not offered", 422)
    if not option and not text:
        raise QuestionError("empty", "Pick an option or write an answer", 422)
    try:
        return await failed_change.answer(
            session_factory, tenant_id, entry_id,
            option=option, text=text, by=by, decided_by=decided_by,
        )  # fmt: skip
    except LookupError:
        raise QuestionError("not_found", "This was already decided", 404) from None
    except failed_change.NotPossibleError as exc:
        raise QuestionError("not_dismissable", str(exc)) from exc
    except ContinueError as exc:
        raise QuestionError(exc.code, str(exc), exc.http_status) from exc


async def _drop(
    session_factory: Any, tenant_id: str, pk: uuid.UUID, answer: dict[str, Any]
) -> dict[str, Any]:
    """The drop option: dismiss the task, then record the answer as resolving it."""
    task_id = str(pk)
    state = await dev_tasks.dismiss_task(
        session_factory, tenant_id, task_id,
        by=answer["by"], note=drop_note(answer["text"]), decided_by=answer["decided_by"],
    )  # fmt: skip
    if state is None:
        raise QuestionError("not_found", "Dev task not found", 404)
    if not state.get("dismissed"):
        raise QuestionError("not_dismissable", str(state.get("reason") or "Cannot dismiss"))
    async with session_factory() as session:
        task = await _locked_task(session, tenant_id, pk)
        _record(task, {**answer, "via": "dismiss"}, None)
        props = dict(task.properties or {})
        props[PROP] = {
            **props[PROP],
            "resolved_at": answer["at"],
            "resolved_by": answer["decided_by"],
        }
        task.properties = props
        await session.commit()
    task_events.emit(
        tenant_id, task_id, "question", "owner answered (dismissed)",
        data={"outcome": "dismissed", "option": answer["option"],
              "decided_by": answer["decided_by"]},
        source="api",
    )  # fmt: skip
    return {"outcome": "dismissed", "task_id": task_id}


async def keep_pending(session_factory: Any, tenant_id: str, approval_id: str) -> None:
    """The owner changed their mind about rejecting: drop the reject request."""
    try:
        pk = uuid.UUID(str(approval_id))
    except ValueError:
        raise QuestionError("not_found", "Approval not found", 404) from None
    async with session_factory() as session:
        appr = await session.get(Approval, pk, with_for_update=True)
        if appr is None or appr.tenant_id != tenant_id:
            raise QuestionError("not_found", "Approval not found", 404)
        if appr.status != "pending":
            raise QuestionError("already_resolved", f"This approval is already {appr.status}")
        appr.payload = {k: v for k, v in (appr.payload or {}).items() if k != "reject_requested"}
        await session.commit()
