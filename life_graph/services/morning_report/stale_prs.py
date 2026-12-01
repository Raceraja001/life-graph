"""Stale agent PRs for the morning report: warn only, never close (pure + gh reads).

An agent's PR (a ``lg/*`` branch: ``lg/task-…``, ``lg/revert-…``) parks at
"needs you" until the owner acts, so forgotten ones pile up. Each morning,
every registered project's GitHub repository is listed (``gh pr list``, open
PRs only) and an agent PR is reported when it has been open longer than
``morning_report_stale_pr_days`` days or its CI is red. Nothing is labelled,
commented on or closed. Deterministic, no model call. Idea from OpenHands'
``github-stale-ci-pr-closer`` (MIT), without the closing; no code was ported.
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from life_graph.services.dev.pr_feedback_signals import parse_failing_checks

if TYPE_CHECKING:
    from life_graph.services.sandbox_images import Runner

logger = logging.getLogger(__name__)

AGENT_BRANCH_PREFIX = "lg/"
MAX_PRS = 100
_GITHUB = re.compile(r"github\.com[:/]+([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")


def repo_slug(remote_url: str) -> str | None:
    """``owner/repo`` of a GitHub remote URL (https or ssh), else None."""
    m = _GITHUB.search((remote_url or "").strip())
    return f"{m.group(1)}/{m.group(2)}" if m else None


def _when(value: Any) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def stale_from_list(
    slug: str, prs: list[dict[str, Any]], now: datetime, days: int
) -> list[dict[str, Any]]:
    """The agent PRs of one ``gh pr list`` that are old or red, oldest first."""
    out: list[dict[str, Any]] = []
    for pr in prs:
        if not str(pr.get("headRefName") or "").startswith(AGENT_BRANCH_PREFIX):
            continue
        opened = _when(pr.get("createdAt"))
        age_days = (now - opened).days if opened else 0
        red = [c.name for c in parse_failing_checks(pr.get("statusCheckRollup"))]
        old = opened is not None and now - opened > timedelta(days=days)
        if not (old or red):
            continue
        out.append(
            {
                "repo": slug,
                "number": pr.get("number"),
                "title": str(pr.get("title") or "")[:200],
                "url": str(pr.get("url") or ""),
                "age_days": age_days,
                "old": old,
                "red_ci": red[:3],
            }
        )
    return sorted(out, key=lambda p: -p["age_days"])


async def stale_pr_facts(
    runner: Runner, project_paths: list[str], now: datetime, days: int
) -> dict[str, Any]:
    """``{"days", "prs": [...]}`` over the GitHub repositories of *project_paths*."""
    slugs: list[str] = []
    for path in project_paths:
        res = await runner(["git", "-C", path, "remote", "get-url", "origin"], timeout=15)
        slug = repo_slug(res.stdout) if res.returncode == 0 else None
        if slug and slug not in slugs:
            slugs.append(slug)
    prs: list[dict[str, Any]] = []
    for slug in slugs:
        res = await runner(
            [
                "gh",
                "pr",
                "list",
                "-R",
                slug,
                "--state",
                "open",
                "--limit",
                str(MAX_PRS),
                "--json",
                "number,title,url,createdAt,headRefName,statusCheckRollup",
            ],
            timeout=60,
        )
        if res.returncode != 0:
            logger.warning("morning report: could not list PRs of %s", slug)
            continue
        try:
            listed = json.loads(res.stdout or "[]")
        except ValueError:
            continue
        prs.extend(stale_from_list(slug, listed if isinstance(listed, list) else [], now, days))
    return {"days": days, "prs": prs}
