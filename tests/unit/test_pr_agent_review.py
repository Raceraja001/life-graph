"""PRAgentReviewer: a diff-reading second opinion, fail-closed on any trouble.

Parsing/fail-open behavior is tested against mocked subprocesses (fast,
deterministic); one real end-to-end test proves the actual wiring against
the installed pr-agent binary and a local Ollama model, skipping gracefully
if either isn't available in this environment.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess

import pytest

from life_graph.services.dev.pr_agent_review import (
    REVIEW_FLAGS,
    PRAgentReviewer,
    ReviewStatus,
    ReviewVerdict,
)

ISSUE = {
    "relevant_file": "a.py\n",
    "issue_header": "Division by Zero\n",
    "issue_content": "No zero check.\n",
}


def _review(recommendation="no_concerns_found", risk="low", issues=(), security="No\n"):
    review = {"key_issues_to_review": list(issues), "security_concerns": security}
    if recommendation is not None:
        review["merge_recommendation"] = recommendation
    if risk is not None:
        review["risk_level"] = risk
    return {"review": review}


def test_parse_approves_when_no_concerns_are_found():
    verdict = PRAgentReviewer._parse(_review())
    assert verdict == ReviewVerdict(approved=True, ran=True, issues=[])


def test_a_bare_key_issue_no_longer_vetoes():
    """Review council 2026-11-29: one nitpick used to start a fix round."""
    data = _review(issues=[ISSUE])
    verdict = PRAgentReviewer._parse(data)
    assert verdict.status is ReviewStatus.APPROVED and verdict.may_auto_land
    assert verdict.issues == [ISSUE]  # kept for the record


def test_changes_required_objects_with_the_issues():
    data = _review("changes_required", "medium", issues=[ISSUE])
    verdict = PRAgentReviewer._parse(data)
    assert verdict.status is ReviewStatus.OBJECTED
    assert "changes required" in verdict.concern
    assert "Division by Zero" in verdict.concern and "a.py" in verdict.concern
    assert verdict.issues == [ISSUE]


def test_parse_blocks_on_security_concern_even_with_no_concerns_found():
    verdict = PRAgentReviewer._parse(_review(security="Hardcoded API key in config.py\n"))
    assert verdict.status is ReviewStatus.OBJECTED
    assert "SECURITY" in verdict.concern
    assert "API key" in verdict.concern


@pytest.mark.parametrize(
    ("recommendation", "risk", "text"),
    [("needs_review", "medium", "needs review"), ("no_concerns_found", "high", "high risk")],
)
def test_needs_review_and_high_risk_go_to_a_person_without_a_fix_round(recommendation, risk, text):
    verdict = PRAgentReviewer._parse(_review(recommendation, risk, issues=[ISSUE]))
    assert verdict.status is ReviewStatus.NEEDS_PERSON
    assert verdict.needs_human and not verdict.may_auto_land
    assert not verdict.ran  # not an objection: no review-fix round
    assert text in verdict.concern and "Division by Zero" in verdict.concern


@pytest.mark.parametrize("recommendation", [None, "", "looks_fine"])
def test_a_missing_recommendation_is_not_reviewed(recommendation):
    verdict = PRAgentReviewer._parse(_review(recommendation, issues=[ISSUE]))
    assert verdict.status is ReviewStatus.NOT_REVIEWED
    assert "no merge recommendation" in verdict.concern


@pytest.mark.parametrize("security_text", ["No\n", "no", "None.", "", "NO"])
def test_parse_treats_common_no_concern_spellings_as_clear(security_text):
    assert PRAgentReviewer._parse(_review(security=security_text)).approved is True


@pytest.mark.asyncio
async def test_review_asks_for_the_merge_recommendation_and_risk(monkeypatch):
    import life_graph.services.dev.pr_agent_review as mod

    seen = {}

    async def _fake_exec(*argv, **_k):
        seen["argv"] = argv
        out = argv[argv.index("--json-output") + 1]

        class _FakeProc:
            returncode = 0

            async def communicate(self, _input=None):
                from pathlib import Path

                Path(out).write_text(json.dumps(_review()), encoding="utf-8")
                return b"", b""

        return _FakeProc()

    monkeypatch.setattr(mod.asyncio, "create_subprocess_exec", _fake_exec)
    verdict = await PRAgentReviewer(enabled=True).review("code_change", "x", "diff --git a b\n+x\n")
    assert verdict.status is ReviewStatus.APPROVED
    assert "--pr_reviewer.require_merge_recommendation=true" in seen["argv"]
    assert "--pr_reviewer.require_risk_assessment=true" in seen["argv"]


@pytest.mark.asyncio
async def test_disabled_never_runs_a_process():
    reviewer = PRAgentReviewer(enabled=False)
    verdict = await reviewer.review("code_change", "do a thing", "diff --git a/x b/x\n")
    assert verdict == ReviewVerdict(approved=True, ran=False)


@pytest.mark.asyncio
async def test_empty_diff_never_runs_a_process():
    reviewer = PRAgentReviewer(enabled=True)
    verdict = await reviewer.review("code_change", "do a thing", "")
    assert verdict.ran is False
    assert verdict.approved is True


@pytest.mark.asyncio
async def test_missing_binary_is_not_reviewed():
    reviewer = PRAgentReviewer(enabled=True, bin_path="/no/such/pr-agent-binary")
    verdict = await reviewer.review("code_change", "do a thing", "diff --git a/x b/x\n+x\n")
    assert verdict.status is ReviewStatus.NOT_REVIEWED
    assert verdict.needs_human and not verdict.may_auto_land and not verdict.approved
    assert "not found" in verdict.concern


@pytest.mark.asyncio
async def test_nonzero_exit_is_not_reviewed(monkeypatch):
    import life_graph.services.dev.pr_agent_review as mod

    class _FakeProc:
        returncode = 1

        async def communicate(self, _input=None):
            return b"", b"boom"

    async def _fake_exec(*_a, **_k):
        return _FakeProc()

    monkeypatch.setattr(mod.asyncio, "create_subprocess_exec", _fake_exec)
    reviewer = PRAgentReviewer(enabled=True)
    verdict = await reviewer.review("code_change", "do a thing", "diff --git a/x b/x\n+x\n")
    assert verdict == ReviewVerdict.not_reviewed("pr-agent failed (exit 1, no review written)")
    assert verdict.needs_human


@pytest.mark.asyncio
@pytest.mark.parametrize("written", ["{}", '{"review": null}', "[]", "not json"])
async def test_output_without_a_review_is_not_reviewed(monkeypatch, written):
    """A run that writes no readable review section reviewed nothing."""
    import life_graph.services.dev.pr_agent_review as mod

    async def _fake_exec(*argv, **_k):
        out = argv[argv.index("--json-output") + 1]

        class _FakeProc:
            returncode = 0

            async def communicate(self, _input=None):
                from pathlib import Path

                Path(out).write_text(written, encoding="utf-8")
                return b"", b""

        return _FakeProc()

    monkeypatch.setattr(mod.asyncio, "create_subprocess_exec", _fake_exec)
    verdict = await PRAgentReviewer(enabled=True).review("code_change", "x", "diff --git a b\n+x\n")
    assert verdict.status is ReviewStatus.NOT_REVIEWED
    assert verdict.needs_human


@pytest.mark.asyncio
async def test_model_pin_goes_through_env_not_a_forbidden_cli_arg(monkeypatch):
    """PR-Agent 0.50 rejects --config.fallback_models on the command line (no
    review is written). The pin travels as CONFIG__FALLBACK_MODELS, and the local
    Ollama address as OLLAMA__API_BASE."""
    import life_graph.services.dev.pr_agent_review as mod

    seen: dict = {}

    async def _fake_exec(*argv, **kwargs):
        seen["argv"], seen["env"] = list(argv), kwargs.get("env") or {}
        out = argv[argv.index("--json-output") + 1]

        class _FakeProc:
            returncode = 0

            async def communicate(self, _input=None):
                from pathlib import Path

                Path(out).write_text(
                    '{"review": {"key_issues_to_review": [], "security_concerns": "No"}}',
                    encoding="utf-8",
                )
                return b"", b""

        return _FakeProc()

    monkeypatch.setattr(mod.asyncio, "create_subprocess_exec", _fake_exec)
    reviewer = PRAgentReviewer(enabled=True, model="ollama_chat/qwen3:14b")
    await reviewer.review("code_change", "x", "diff --git a b\n+x\n")
    assert not any(a.startswith("--config.fallback_models") for a in seen["argv"])
    assert "--config.model=ollama_chat/qwen3:14b" in seen["argv"]
    assert seen["env"]["CONFIG__FALLBACK_MODELS"] == "[]"
    assert seen["env"]["OLLAMA__API_BASE"]


# ── Real end-to-end: the actual installed binary + a local model ──


def _pr_agent_available() -> bool:
    return shutil.which("pr-agent") is not None


def _ollama_available() -> bool:
    try:
        import httpx

        return httpx.get("http://localhost:11434/api/tags", timeout=1.0).status_code == 200
    except Exception:
        return False


@pytest.mark.network
@pytest.mark.asyncio
async def test_real_review_catches_an_obvious_bug():
    if not _pr_agent_available():
        pytest.skip("pr-agent binary not installed in this environment")
    if not _ollama_available():
        pytest.skip("no local Ollama server available in this environment")

    diff_text = (
        "diff --git a/buggy.py b/buggy.py\n"
        "new file mode 100644\n"
        "index 0000000..490f3e7\n"
        "--- /dev/null\n"
        "+++ b/buggy.py\n"
        "@@ -0,0 +1,2 @@\n"
        "+def divide(a, b):\n"
        "+    return a / b\n"
    )
    reviewer = PRAgentReviewer(enabled=True, model="ollama_chat/qwen3:4b")
    verdict = await reviewer.review("code_change", "add a divide helper", diff_text)

    # A real model reading real code -- allow it to phrase the finding
    # differently, but it must not let it land unattended.
    assert verdict.status in (ReviewStatus.OBJECTED, ReviewStatus.NEEDS_PERSON)
    assert verdict.approved is False
    assert verdict.concern


@pytest.mark.network
def test_json_schema_assumption_still_holds():
    """Pin the exact PR-Agent output shape _parse() depends on, so a
    version bump that changes it fails here instead of silently
    approving everything in production."""
    if not _pr_agent_available():
        pytest.skip("pr-agent binary not installed in this environment")
    if not _ollama_available():
        pytest.skip("no local Ollama server available in this environment")

    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmp:
        json_path = Path(tmp) / "review.json"
        diff = (
            "diff --git a/x.py b/x.py\nnew file mode 100644\nindex 0000000..1\n"
            "--- /dev/null\n+++ b/x.py\n@@ -0,0 +1,1 @@\n+x = 1\n"
        )
        subprocess.run(
            [
                "pr-agent",
                "--json-output",
                str(json_path),
                "--stdin",
                "review",
                *REVIEW_FLAGS,
                "--config.model=ollama_chat/qwen3:4b",
            ],
            # PR-Agent >= 0.50 forbids --config.fallback_models on the CLI.
            env={**os.environ, "CONFIG__FALLBACK_MODELS": "[]"},
            input=diff.encode(),
            capture_output=True,
            timeout=120,
        )
        data = json.loads(json_path.read_text())
        assert "review" in data
        assert "key_issues_to_review" in data["review"]
        assert "security_concerns" in data["review"]
        assert data["review"].get("merge_recommendation") in (
            "no_concerns_found",
            "needs_review",
            "changes_required",
        )
