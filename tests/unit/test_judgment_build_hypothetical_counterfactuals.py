import pytest
from types import SimpleNamespace

from life_graph.services.judgment import (
    build_hypothetical_counterfactuals,
    HYPOTHETICAL_COUNTERFACTUAL_PREFIX,
)


@pytest.fixture

def decision_with_chosen():
    return SimpleNamespace(chosen_option="Option A")


@pytest.fixture

def decision_with_title():
    return SimpleNamespace(title="Title B")


@pytest.fixture

def decision_without_attrs():
    return SimpleNamespace()


def test_chosen_option_attribute(decision_with_chosen):
    decision = decision_with_chosen
    rejected_options = [
        {
            "option": "Option X",
            "rejected_because": "Because Y",
        }
    ]
    result = build_hypothetical_counterfactuals(decision, rejected_options)
    assert len(result) == 1
    item = result[0]
    assert item["chosen_option"] == "Option A"
    assert item["rejected_option"] == "Option X"
    assert item["is_hypothetical"] is True
    assert item["epistemic_status"] == "hypothetical_counterfactual"
    assert item["never_remembered_as_fact"] is True
    assert item["statement"].startswith(HYPOTHETICAL_COUNTERFACTUAL_PREFIX)
    assert "Option X" in item["statement"]
    assert "Option A" in item["statement"]
    assert "Because Y" in item["statement"]


def test_title_attribute_used_when_no_chosen(decision_with_title):
    decision = decision_with_title
    rejected_options = [
        {
            "option": "Opt Y",
            "rejected_because": "Reason Z",
        }
    ]
    result = build_hypothetical_counterfactuals(decision, rejected_options)
    assert result[0]["chosen_option"] == "Title B"


def test_default_chosen_when_no_attrs(decision_without_attrs):
    decision = decision_without_attrs
    rejected_options = [
        {
            "option": "Opt Z",
            "rejected_because": "Some reason",
        }
    ]
    result = build_hypothetical_counterfactuals(decision, rejected_options)
    assert result[0]["chosen_option"] == "chosen path"


def test_skips_empty_option(decision_with_chosen):
    decision = decision_with_chosen
    rejected_options = [
        {"option": "   ", "rejected_because": "Ignored"},
        {"option": "Valid", "rejected_because": "Ok"},
    ]
    result = build_hypothetical_counterfactuals(decision, rejected_options)
    assert len(result) == 1
    assert result[0]["rejected_option"] == "Valid"


def test_default_rejected_because(decision_with_chosen):
    decision = decision_with_chosen
    rejected_options = [{"option": "Opt Y"}]
    result = build_hypothetical_counterfactuals(decision, rejected_options)
    assert "trade-offs at decision time" in result[0]["statement"]


def test_multiple_rejected_options(decision_with_chosen):
    decision = decision_with_chosen
    rejected_options = [
        {"option": "Opt Y", "rejected_because": "Reason Y"},
        {"option": "   ", "rejected_because": "Ignored"},
        {"option": "Opt Z"},
    ]
    result = build_hypothetical_counterfactuals(decision, rejected_options)
    assert len(result) == 2
    # first item
    assert result[0]["rejected_option"] == "Opt Y"
    assert "Reason Y" in result[0]["statement"]
    # second item should use default rejected_because
    assert "trade-offs at decision time" in result[1]["statement"]
    assert result[1]["rejected_option"] == "Opt Z"
