# About you: Jarvis asks the owner basic questions

**Status:** Built (2026-12-10).

The owner, 2026-12-10: "Jarvis can ask many personal questions to me for building basic things
about me." Life-graph knows little of the basics (family names, birthdays, health, money, work), so
the Memory map (docs/specs/memory-map.md) shows few links. Jarvis asks, the owner answers, and each
answer becomes a memory.

## How it works

- **The bank:** `services/about_you.py` `BANK` holds the questions, each with a stable `key` and a
  life `area`. They are interview questions (`interview_questions`, origin `about_you`), in bank
  order, with no expiry.
- **When:** the owner says "ask me something", "get to know me" or similar, in the app, by voice or
  in the dashboard chat. Jarvis calls `about_you_next` and asks ONE question in its own words. The
  bank is seeded on first use, and new bank questions are added later without repeating old keys.
  The daily brief may also carry one, after its own questions, within its budget of 3.
- **Answer:** `about_you_answer(question_id, answer)` goes through `InterviewService.answer`. The
  capture holds the question as well as the answer ("Question to the owner: What is your wife's
  name? The owner's answer: Priya"), so extraction makes a memory that says what the answer means.
- **Skip:** `about_you_skip` for a question the owner won't answer or memory already answers. It is
  not asked again, and the other questions keep their order.

## Guards

- The three tools are personal (`services/lead.py` `PERSONAL_TOOLS`): local model only.
- In a temporary chat, answer and skip are blocked (`TEMPORARY_BLOCKED_TOOLS`); next still reads.
- After a run has read outside content (email, a web page, shared text), answer and skip refuse
  (`core/run_taint.py`): that text must not answer questions about the owner in the owner's name.
- Jarvis never presses: one question at a time, and it asks if the owner wants another.

## Acceptance

- AC-1 Seeding adds every bank question once; a second seed adds none; skip keys are left out.
- AC-2 An about-you answer is captured with its question.
- AC-3 The tools are registered, personal, held by Jarvis, and blocked from writing in a temporary
  chat.

Tests: `tests/unit/test_about_you.py`.
