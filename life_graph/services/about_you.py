"""About you: the basic questions Jarvis asks the owner to learn who they are.

The owner, 2026-12-10: "Jarvis can ask many personal questions to me for
building basic things about me." docs/specs/about-you-questions.md.

The questions are interview questions (services/interview.py) with origin
``about_you`` and no expiry. They wait until the owner wants to talk: in
chat or by voice Jarvis takes the next one (tools/about_you.py), asks it in
its own words, and records the answer. The answer goes through the capture
spine with its question ("Question: What is your wife's name? Answer:
Priya"), so the memory says what the answer means. The daily brief can also
carry one, under its normal budget.

Each question has a stable ``key`` (in ``origin_ref``), so seeding twice adds
nothing, and an ``area`` (the Memory map's life areas, docs/specs/memory-map.md).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import TYPE_CHECKING

from sqlalchemy import select

from life_graph.models.db import InterviewQuestion

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

ORIGIN = "about_you"


@dataclass(frozen=True)
class Question:
    key: str
    area: str
    text: str


#: Asked in this order: names and family first, then health, money, places, work, the rest.
BANK: tuple[Question, ...] = (
    Question(
        "full_name", "about_you", "What is your full name, and what do people usually call you?"
    ),
    Question("birthday", "about_you", "When is your birthday?"),
    Question("wife_name", "family", "What is your wife's name?"),
    Question("son_name", "family", "What is your son's name, and how old is he?"),
    Question("daughter_name", "family", "What is your daughter's name, and how old is she?"),
    Question("father_name", "family", "What is your father's name, and what does he do now?"),
    Question("mother_name", "family", "What is your mother's name?"),
    Question("who_is_diya", "family", "Who is Diya?"),
    Question("anniversary", "family", "When is your wedding anniversary?"),
    Question("family_birthdays", "family", "When are your wife's and children's birthdays?"),
    Question("siblings", "family", "Do you have brothers or sisters? What are their names?"),
    Question(
        "children_school", "family", "Which school do your children go to, and in which class?"
    ),
    Question("close_friends", "family", "Who are your closest friends, and how do you know them?"),
    Question("home_town", "places", "Where do you live now, and where is your family home?"),
    Question("office_place", "places", "Where is your office, and how do you get there?"),
    Question("blood_group", "health", "What is your blood group?"),
    Question(
        "own_health", "health", "Do you have any health conditions or take any regular medicine?"
    ),
    Question(
        "family_health",
        "health",
        "Apart from your mother's BP, does anyone in the family need regular care?",
    ),
    Question("doctor", "health", "Which doctor or hospital does your family usually go to?"),
    Question(
        "health_insurance",
        "health",
        "Do you have health insurance? Which company, and when does it renew?",
    ),
    Question("banks", "money", "Which banks do you use, and for what?"),
    Question("jewel_loan", "money", "Your jewel loan: which bank, how much, and when is it due?"),
    Question("other_loans", "money", "Do you have any other loans or EMIs? When do they end?"),
    Question("monthly_bills", "money", "Which bills do you pay every month, and on which day?"),
    Question("savings_goal", "money", "What are you saving for right now?"),
    Question(
        "life_insurance",
        "money",
        "Do you have life insurance or other policies? When are premiums due?",
    ),
    Question(
        "vehicles", "money", "Which vehicles do you have? When are their insurance and service due?"
    ),
    Question(
        "job_role", "work", "What is your role at Logimax, and what do you work on day to day?"
    ),
    Question("work_hours", "work", "What are your usual work hours and days off?"),
    Question("manager", "work", "Who is your manager or team lead?"),
    Question("career_goal", "work", "Where do you want your career to be in two years?"),
    Question("side_business", "work", "What kind of side business would you most like to build?"),
    Question(
        "daily_routine",
        "about_you",
        "What does a normal weekday look like for you, from waking up to sleeping?",
    ),
    Question("food", "about_you", "What food do you like, and is there anything you don't eat?"),
    Question("hobbies", "hobby", "What do you enjoy doing when you are not working?"),
    Question("learning", "about_you", "What are you trying to learn right now?"),
    Question("worries", "about_you", "What is worrying you most these days?"),
    Question("year_goal", "about_you", "What would make next year a good year for you?"),
)

BY_KEY = {q.key: q for q in BANK}


async def seed(session: AsyncSession, tenant_id: str, skip_keys: set[str] | None = None) -> int:
    """Add the bank's questions the tenant does not have yet; how many were added.

    A key the tenant already has, in any status (answered, skipped too), is not
    added again. ``skip_keys`` leaves out questions memory already answers.
    """
    have = {
        (ref or {}).get("key")
        for (ref,) in (
            await session.execute(
                select(InterviewQuestion.origin_ref).where(
                    InterviewQuestion.tenant_id == tenant_id,
                    InterviewQuestion.origin == ORIGIN,
                )
            )
        ).all()
    }
    added = 0
    for i, q in enumerate(BANK):
        if q.key in have or q.key in (skip_keys or set()):
            continue
        session.add(
            InterviewQuestion(
                id=uuid.uuid4(),
                tenant_id=tenant_id,
                question=q.text,
                origin=ORIGIN,
                origin_ref={"key": q.key, "area": q.area},
                # Earlier in the bank = asked first; kept below the brief's own origins.
                priority=round(0.3 - i * 0.005, 3),
                status="pending",
                expires_at=None,
            )
        )
        added += 1
    return added


async def open_questions(
    session: AsyncSession, tenant_id: str, limit: int = 1
) -> list[InterviewQuestion]:
    """The next unanswered about-you questions, first in the bank first."""
    result = await session.execute(
        select(InterviewQuestion)
        .where(
            InterviewQuestion.tenant_id == tenant_id,
            InterviewQuestion.origin == ORIGIN,
            InterviewQuestion.status.in_(["pending", "asked"]),
        )
        .order_by(InterviewQuestion.priority.desc(), InterviewQuestion.created_at)
        .limit(limit)
    )
    return list(result.scalars())


def capture_text(question: str, answer: str) -> str:
    """What goes into memory: the answer only means something with its question."""
    return f"Question to the owner: {question}\nThe owner's answer: {answer}"
