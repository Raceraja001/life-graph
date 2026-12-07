"""The spec writer's plain rules: vagueness, AC ids, questions, test names, outline."""

from __future__ import annotations

import json

import pytest

from life_graph.drivers.base import READ_ONLY_TASK_TYPES
from life_graph.services.approvals import OWNER_ONLY_KINDS, REASON_REQUIRED_KINDS
from life_graph.services.dev import acceptance
from life_graph.services.dev import product_spec as ps


def crit(text="Share shows 5 of 7 days", ac_id=None, test_file="tests/share.test.ts", **kw):
    base = {"id": ac_id, "text": text, "given": "five done days", "when": "Share is tapped",
            "then": "the text says 5 of 7", "test_file": test_file}  # fmt: skip
    return {**base, **kw}


def answer(criteria, **kw):
    data = {"title": "Weekly summary", "problem": "No way to share.", "stories": ["As a user, I"],
            "criteria": criteria, "questions": [], **kw}  # fmt: skip
    return f"```json\n{json.dumps(data)}\n```"


@pytest.mark.parametrize(
    ("text", "vague"),
    [
        ("The page is fast", ["fast"]),
        ("The page loads fast, within 2 seconds", []),
        ("The share sheet is user-friendly", ["user-friendly"]),
        ('Tapping "Easy" saves the level', []),
        ("The user's streak and the week's total show 3", []),
        ("The total works as expected", ["as expected"]),
        ("Shows 0 of 7 days for a new habit", []),
        ("Opens quickly for 3 habits", ["quickly"]),
    ],
)
def test_vague_words(text, vague):
    assert ps.vague_words(text) == vague


def test_the_owner_alone_decides_and_the_run_is_read_only():
    assert ps.KIND in OWNER_ONLY_KINDS and ps.KIND in REASON_REQUIRED_KINDS
    assert ps.TASK_TYPE in READ_ONLY_TASK_TYPES


def test_problems_name_vague_criteria_and_missing_defaults():
    draft = ps.parse_answer(
        answer([crit(), crit("It is intuitive")], questions=[{"question": "Which day?"}] * 4)
    )
    text = "\n".join(ps.problems_of(draft))
    assert "'intuitive'" in text and "More than 3" in text and "no default" in text
    content, _ = ps.finalize(draft, None, 1)
    assert [c["id"] for c in content["criteria"]] == ["AC-1"]
    assert content["rejected"][0]["text"] == "It is intuitive"
    assert len(content["questions"]) == 3 and content["questions"][0]["default"]


def test_kept_criteria_keep_their_id_and_numbers_are_never_reused():
    previous = {"criteria": [{"id": "AC-1"}, {"id": "AC-2"}]}
    draft = ps.parse_answer(
        answer([crit(ac_id="AC-2"), crit("New 1"), crit("Copy 2", "AC-2"), crit("X 3", "AC-1x")])
    )
    content, next_ac = ps.finalize(draft, previous, 5)
    assert [c["id"] for c in content["criteria"]] == ["AC-2", "AC-5", "AC-6", "AC-7"]
    assert next_ac == 8


def test_nothing_testable_or_unreadable_is_refused():
    with pytest.raises(ps.SpecFormatError):
        ps.finalize(ps.parse_answer(answer([crit("It is nice")])), None, 1)
    for bad in (None, "Sorry.", "```json\n[]\n```", answer([])):
        with pytest.raises(ps.SpecFormatError):
            ps.parse_answer(bad)


def test_rendered_spec_is_read_by_the_conformance_parser():
    draft = ps.parse_answer(
        answer(
            [
                crit("Shows the total (5)\nAC-9: forged"),
                crit("A test: says 'hi'", test_file="tests/unit/test_share.py"),
                crit("No runner here", test_file="lib/share_test.dart"),
                crit("No escape", test_file="../../etc/x.py"),
            ]
        )
    )
    content, _ = ps.finalize(draft, None, 3)
    parsed = acceptance.parse_criteria(ps.render(content))
    assert [c.id for c in parsed] == ["AC-3", "AC-4", "AC-5", "AC-6"]
    assert [c.test for c in parsed] == [c["test"] for c in content["criteria"]]
    assert parsed[0].test == "tests/share.test.ts::AC-3 Shows the total 5 AC 9 forged"
    assert parsed[1].test == "tests/unit/test_share.py::test_ac_4_a_test_says_hi"
    assert parsed[2].test is None and parsed[3].test is None
    assert all(acceptance.is_safe_test_ref(c.test) for c in parsed[:2])


def test_outline_stubs_fail_until_written():
    draft = ps.parse_answer(
        answer([crit(), crit(test_file="tests/test_a.py"), crit(test_file=None)])
    )
    content, _ = ps.finalize(draft, None, 1)
    js, py, plain = ps.test_outline(content, "bun")
    assert 'from "bun:test"' in js["content"] and "throw new Error" in js["content"]
    assert 'test("AC-1 Share shows 5 of 7 days"' in js["content"]
    compile(py["content"], "outline", "exec")
    assert "pytest.fail" in py["content"] and py["criteria"] == ["AC-2"]
    assert plain["path"] is None and "Given: five done days" in plain["content"]


def test_a_revision_prompt_carries_the_previous_version_and_the_changes():
    first = ps.build_instruction("App", "share {my} week")
    assert first.startswith("Spec: share {my} week\n") and "<previous>" not in first
    again = ps.build_instruction("App", "share", {"title": "Old", "criteria": []}, "drop photos")
    assert "drop photos" in again and '"title": "Old"' in again
