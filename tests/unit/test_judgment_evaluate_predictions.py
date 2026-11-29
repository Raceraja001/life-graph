import pytest
from types import SimpleNamespace

from life_graph.services.judgment import evaluate_predictions

# Helper to create prediction objects

def pred(outcome: str, resolution_evidence=None, confidence=None):
    return SimpleNamespace(outcome=outcome, resolution_evidence=resolution_evidence, confidence=confidence)


def test_evaluate_predictions_none():
    result = evaluate_predictions(None)
    assert result == {
        "total_predictions": 0,
        "resolved_count": 0,
        "evidence_backed_resolved_count": 0,
        "pending_count": 0,
        "correct_count": 0,
        "incorrect_count": 0,
        "ambiguous_count": 0,
        "accuracy": None,
        "brier_score": None,
    }


def test_evaluate_predictions_pending_only():
    p = pred("pending")
    result = evaluate_predictions([p])
    assert result["total_predictions"] == 1
    assert result["resolved_count"] == 0
    assert result["pending_count"] == 1
    assert result["accuracy"] is None
    assert result["brier_score"] is None


def test_evaluate_predictions_resolved_no_evidence():
    p = pred("correct", resolution_evidence=None)
    result = evaluate_predictions([p])
    assert result["resolved_count"] == 1
    assert result["evidence_backed_resolved_count"] == 0
    assert result["correct_count"] == 0
    assert result["accuracy"] is None
    assert result["brier_score"] is None


def test_evaluate_predictions_correct_with_evidence_default_confidence():
    p = pred("correct", resolution_evidence="evidence")
    result = evaluate_predictions([p])
    assert result["correct_count"] == 1
    assert result["evidence_backed_resolved_count"] == 1
    assert result["accuracy"] == 1.0
    assert result["brier_score"] == 0.25


def test_evaluate_predictions_incorrect_with_evidence_default_confidence():
    p = pred("incorrect", resolution_evidence="evidence")
    result = evaluate_predictions([p])
    assert result["incorrect_count"] == 1
    assert result["accuracy"] == 0.0
    assert result["brier_score"] == 0.25


def test_evaluate_predictions_ambiguous_with_evidence():
    p = pred("ambiguous", resolution_evidence="evidence")
    result = evaluate_predictions([p])
    assert result["ambiguous_count"] == 1
    assert result["accuracy"] is None
    assert result["brier_score"] is None


def test_evaluate_predictions_multiple_decisive():
    p1 = pred("correct", resolution_evidence="evidence")
    p2 = pred("incorrect", resolution_evidence="evidence")
    result = evaluate_predictions([p1, p2])
    assert result["correct_count"] == 1
    assert result["incorrect_count"] == 1
    assert result["accuracy"] == 0.5
    assert result["brier_score"] == 0.25


def test_evaluate_predictions_confidence_variants():
    p1 = pred("correct", resolution_evidence="evidence", confidence=0.8)
    p2 = pred("incorrect", resolution_evidence="evidence", confidence=0.4)
    result = evaluate_predictions([p1, p2])
    assert result["correct_count"] == 1
    assert result["incorrect_count"] == 1
    assert result["accuracy"] == 0.5
    # Brier: (0.8-1)^2=0.04, (0.4-0)^2=0.16, mean=0.1
    assert result["brier_score"] == 0.1


def test_evaluate_predictions_confidence_none():
    p = pred("correct", resolution_evidence="evidence", confidence=None)
    result = evaluate_predictions([p])
    assert result["correct_count"] == 1
    assert result["brier_score"] == 0.25


def test_evaluate_predictions_confidence_full():
    p = pred("correct", resolution_evidence="evidence", confidence=1.0)
    result = evaluate_predictions([p])
    assert result["correct_count"] == 1
    assert result["brier_score"] == 0.0


def test_evaluate_predictions_evidence_empty_string():
    p = pred("correct", resolution_evidence="")
    result = evaluate_predictions([p])
    assert result["evidence_backed_resolved_count"] == 0
    assert result["correct_count"] == 0
    assert result["accuracy"] is None
