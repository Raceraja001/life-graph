"""Unit tests for ``parse_failing_checks``.

Each test covers a distinct decision point of the function.
"""

from __future__ import annotations

from life_graph.services.dev.pr_feedback_signals import (
    FailingCheck,
    parse_failing_checks,
)

# Helper constants for the test data
STATUS_TYPENAME = "StatusContext"


def test_non_list_rollup_returns_empty():
    """When ``rollup`` is not a list, the function returns an empty list."""
    assert parse_failing_checks("not a list") == []


def test_non_dict_entry_skips_entry():
    """Entries that are not dicts are ignored and do not produce a result."""
    rollup = ["string entry", 123]
    assert parse_failing_checks(rollup) == []


def test_status_context_failure_state_includes_check():
    """A failing ``StatusContext`` with ``state`` in ``FAILED_STATES`` yields a check."""
    entry = {
        "__typename": STATUS_TYPENAME,
        "context": "my-check",
        "state": "failure",
    }
    result = parse_failing_checks([entry])
    assert result == [FailingCheck(name="my-check", run_id=None, url=None)]


def test_status_context_failure_with_same_workflow_name():
    """When ``workflowName`` equals the base name, the workflow is omitted from the name."""
    entry = {
        "__typename": STATUS_TYPENAME,
        "context": "build",
        "state": "failure",
        "workflowName": "build",
    }
    result = parse_failing_checks([entry])
    assert result == [FailingCheck(name="build", run_id=None, url=None)]


def test_status_context_failure_with_different_workflow_name():
    """When ``workflowName`` differs from the base, it is prefixed in the name."""
    entry = {
        "__typename": STATUS_TYPENAME,
        "context": "lint",
        "state": "failure",
        "workflowName": "ci",
    }
    result = parse_failing_checks([entry])
    assert result == [FailingCheck(name="ci / lint", run_id=None, url=None)]


def test_status_context_default_base_when_no_name_or_context():
    """If both ``context`` and ``name`` are missing, the base defaults to ``"check"``."""
    entry = {
        "__typename": STATUS_TYPENAME,
        "state": "failure",
    }
    result = parse_failing_checks([entry])
    assert result == [FailingCheck(name="check", run_id=None, url=None)]


def test_status_context_non_failing_state_skips():
    """A ``StatusContext`` with a non‑failing ``state`` is ignored."""
    entry = {
        "__typename": STATUS_TYPENAME,
        "context": "test",
        "state": "success",
    }
    assert parse_failing_checks([entry]) == []


def test_check_run_failure_conclusion_includes_check():
    """A failing check run (``conclusion`` in ``FAILED_CONCLUSIONS``) produces a result."""
    entry = {
        "name": "unit-test",
        "conclusion": "failure",
    }
    result = parse_failing_checks([entry])
    assert result == [FailingCheck(name="unit-test", run_id=None, url=None)]


def test_check_run_failure_with_same_workflow_name():
    """If ``workflowName`` matches the base name, the workflow is omitted."""
    entry = {
        "name": "deploy",
        "conclusion": "failure",
        "workflowName": "deploy",
    }
    result = parse_failing_checks([entry])
    assert result == [FailingCheck(name="deploy", run_id=None, url=None)]


def test_check_run_failure_with_different_workflow_name():
    """If ``workflowName`` differs from the base, it prefixes the name."""
    entry = {
        "name": "test",
        "conclusion": "failure",
        "workflowName": "ci",
    }
    result = parse_failing_checks([entry])
    assert result == [FailingCheck(name="ci / test", run_id=None, url=None)]


def test_duplicate_name_suppressed():
    """Duplicate names are suppressed; only the first instance is kept."""
    entry1 = {"name": "unit-test", "conclusion": "failure"}
    entry2 = {"name": "unit-test", "conclusion": "failure"}
    result = parse_failing_checks([entry1, entry2])
    assert result == [FailingCheck(name="unit-test", run_id=None, url=None)]


def test_status_context_with_target_url_and_run_id():
    """A status context uses ``targetUrl`` and extracts the run id."""
    entry = {
        "__typename": STATUS_TYPENAME,
        "context": "build",
        "state": "failure",
        "targetUrl": "https://github.com/o/r/actions/runs/12345",
    }
    result = parse_failing_checks([entry])
    assert result == [
        FailingCheck(name="build", run_id="12345", url="https://github.com/o/r/actions/runs/12345")
    ]


def test_check_run_with_details_url_and_run_id():
    """A check run uses ``detailsUrl`` and extracts the run id."""
    entry = {
        "name": "unit-test",
        "conclusion": "failure",
        "detailsUrl": "https://github.com/o/r/actions/runs/67890",
    }
    result = parse_failing_checks([entry])
    assert result == [
        FailingCheck(
            name="unit-test", run_id="67890", url="https://github.com/o/r/actions/runs/67890"
        )
    ]


# The fixture-based autouse settings in tests/unit/conftest.py are automatically applied.
""
