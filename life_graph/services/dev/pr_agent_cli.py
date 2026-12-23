"""Run PR-Agent and keep the reviewing model's own merge recommendation.

PR-Agent 0.51 replaces the model's ``merge_recommendation`` with one it computes
from GitHub facts (CI on the head, authors, staleness; ``algo/merge_verdict.py``).
A bare diff on stdin has none of them, and an unknown fact counts as failed, so
the answer could never be ``no_concerns_found``: from 2026-12-05 to 2026-12-23
every agent change went to a person, a one-line docstring edit included.
life-graph checks those facts itself (verifier chain, ``change_policy.auto_gate``,
CI at merge), so here the model's answer is the one that counts.

:mod:`life_graph.services.dev.pr_agent_review` starts this file with the Python of
the environment PR-Agent is installed in; it imports nothing from life_graph.
A PR-Agent whose computation cannot be found stops with an error (the review is
then "not reviewed" and a person decides), never with a guessed verdict.
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
from typing import Any

#: Names the row that says whose recommendation the review carries.
MODEL_ANSWER_CHECK = "Recommendation is the model's own"


def model_verdict(
    _git_provider: Any = None,
    _diff_files: Any = None,
    model_recommendation: Any = None,
    model_risk_level: Any = None,
    **_kwargs: Any,
) -> dict[str, Any]:
    """Stands in for ``compute_merge_verdict``: what the model said, unchanged.

    ``""`` when it said nothing, which the caller reads as "not reviewed".
    """
    return {
        "recommendation": str(model_recommendation or "").strip().lower(),
        "checks": [{"name": MODEL_ANSWER_CHECK, "passed": True, "detail": "bare diff review"}],
        "decided_by": [],
    }


def keep_model_verdict() -> None:
    """Install :func:`model_verdict`. PR-Agent before 0.51 needs nothing."""
    if importlib.util.find_spec("pr_agent.algo.merge_verdict") is None:
        return
    reviewer = importlib.import_module("pr_agent.commands.pr_reviewer")
    if not hasattr(reviewer, "compute_merge_verdict"):
        raise RuntimeError(
            "this PR-Agent computes its merge recommendation somewhere new: "
            "update life_graph/services/dev/pr_agent_cli.py"
        )
    reviewer.compute_merge_verdict = model_verdict


def main() -> Any:
    keep_model_verdict()
    from pr_agent.cli import run

    return run()


if __name__ == "__main__":
    sys.exit(main())
