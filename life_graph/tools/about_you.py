"""about_you_next / about_you_answer / about_you_skip: Jarvis gets to know the owner.

docs/specs/about-you-questions.md. When the owner says "ask me something",
"get to know me" or similar, Jarvis takes the next basic question
(services/about_you.py), asks it in its own words, one at a time, and records
the owner's reply. The reply becomes a memory with its question, through the
interview engine (services/interview.py) and the capture spine.

Personal tools: local model only (services/lead.py PERSONAL_TOOLS). Answering
writes memory, so after a run has read outside content (an email, a web page,
shared text) the answer and skip tools refuse (core/run_taint.py): that text
must not be able to answer questions about the owner in the owner's name.
"""

from __future__ import annotations

import json
import uuid

from life_graph.core.run_taint import TAINTED_REFUSAL, outside_content_seen
from life_graph.tools.registry import tool


def _tenant() -> str | None:
    from life_graph.core.task_context import get_current_task_context
    from life_graph.core.tenant import get_current_tenant_id, has_tenant_context

    if has_tenant_context():
        return get_current_tenant_id()
    ctx = get_current_task_context()
    return ctx.tenant_id if ctx is not None else None


@tool(
    name="about_you_next",
    description=(
        "The next basic questions about the user that you do not know yet (family,"
        " health, money, places, work, routine). Use when the user asks you to get to"
        " know them or to ask them questions. Ask ONE at a time, in your own short words;"
        " after they reply, call about_you_answer with that question's id and their reply."
    ),
    parameters_schema={
        "type": "object",
        "properties": {"count": {"type": "integer", "minimum": 1, "maximum": 5, "default": 1}},
    },
)
async def about_you_next(count: int = 1) -> str:
    """Open about-you questions, first in the bank first; marks them asked. Never raises."""
    from life_graph.services import about_you
    from life_graph.storage.database import async_session

    tenant = _tenant()
    if not tenant:
        return json.dumps({"error": "about_you_next has no tenant context."})
    async with async_session() as session:
        # The bank is added on first use, and again when it grows (keys never repeat).
        await about_you.seed(session, tenant)
        await session.flush()
        qs = await about_you.open_questions(session, tenant, max(1, min(int(count), 5)))
        for q in qs:
            q.status = "asked"
        await session.commit()
        out = [{"id": str(q.id), "question": q.question} for q in qs]
    if not out:
        return json.dumps({"questions": [], "note": "No questions left; thank the user."})
    return json.dumps({"questions": out})


@tool(
    name="about_you_answer",
    description=(
        "Save the user's reply to an about_you_next question. Pass the question's id and"
        " the reply in the user's own words. It is kept as a memory with its question."
    ),
    parameters_schema={
        "type": "object",
        "properties": {
            "question_id": {"type": "string"},
            "answer": {"type": "string", "description": "The user's reply, in their words."},
        },
        "required": ["question_id", "answer"],
    },
)
async def about_you_answer(question_id: str, answer: str) -> str:
    """Record one answer through the interview engine. Never raises."""
    from life_graph.services.interview import ExpiredQuestionError, InterviewService
    from life_graph.storage.database import async_session

    tenant = _tenant()
    if not tenant:
        return json.dumps({"error": "about_you_answer has no tenant context."})
    if outside_content_seen():
        return json.dumps({"error": TAINTED_REFUSAL})
    text = (answer or "").strip()
    if not text:
        return json.dumps({"error": "Empty answer; ask the user again or skip."})
    try:
        qid = uuid.UUID(str(question_id))
    except ValueError:
        return json.dumps({"error": "question_id must be the id from about_you_next."})
    async with async_session() as session:
        try:
            q = await InterviewService(session).answer(tenant, qid, text[:2000])
        except LookupError:
            return json.dumps({"error": "No such question; call about_you_next."})
        except ExpiredQuestionError:
            return json.dumps({"saved": True, "note": "Question had expired; reply kept."})
        if q.origin != "about_you":
            await session.rollback()
            return json.dumps({"error": "That is not an about-you question."})
        await session.commit()
    return json.dumps({"saved": True})


@tool(
    name="about_you_skip",
    description=(
        "Skip an about_you_next question the user does not want to answer, or that you"
        " already know from memory. It is not asked again."
    ),
    parameters_schema={
        "type": "object",
        "properties": {"question_id": {"type": "string"}},
        "required": ["question_id"],
    },
)
async def about_you_skip(question_id: str) -> str:
    """Mark one about-you question skipped. Never raises."""
    from life_graph.services import about_you
    from life_graph.storage.database import async_session

    tenant = _tenant()
    if not tenant:
        return json.dumps({"error": "about_you_skip has no tenant context."})
    if outside_content_seen():
        return json.dumps({"error": TAINTED_REFUSAL})
    try:
        qid = uuid.UUID(str(question_id))
    except ValueError:
        return json.dumps({"error": "question_id must be the id from about_you_next."})
    async with async_session() as session:
        # Not InterviewService.skip: that halves the priority of every other open
        # question of the origin, which would reorder the whole bank.
        for q in await about_you.open_questions(session, tenant, limit=len(about_you.BANK)):
            if q.id == qid:
                q.status = "skipped"
                await session.commit()
                return json.dumps({"skipped": True})
    return json.dumps({"error": "No such open question; call about_you_next."})
