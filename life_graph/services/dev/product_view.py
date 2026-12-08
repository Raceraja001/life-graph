"""Pure pieces of a product's overview (services/dev/product_overview.py).

Nothing here touches the database or runs a model: it buckets serialized dev
tasks, groups them by driver and model, picks the security gates' latest
findings out of verification runs, and reads a repo's GitHub link and prod
tags without ever returning a raw remote URL (it may carry credentials).
"""

from __future__ import annotations

import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

#: Where a task's ``stage`` (services/dev/tasks._stage) puts it on the product page.
BUCKETS: dict[str, str] = {
    "queued": "open",
    "parked": "open",
    "running": "running",
    "needs_review": "waiting",
    "awaiting_pr": "waiting",
    "awaiting_merge": "waiting",
    "pr_open": "waiting",
    "merged": "landed",
    "landed": "landed",
    "no_changes": "landed",
    "failed": "failed",
    "cancelled": "failed",
    "timeout": "failed",
    "pr_rejected": "failed",
    "closed": "failed",
}
BUCKET_ORDER = ("open", "running", "waiting", "landed", "failed", "other")

#: Verifiers whose findings are security findings (services/dev/verifiers.py, quality/gates.py).
SECURITY_GATES = (
    "security_patterns_diff",
    "no_secrets_in_diff",
    "no_high_entropy_in_diff",
    "no_vulnerable_deps_in_diff",
)
MAX_FINDINGS = 10
MAX_TEXT = 300

_GITHUB = re.compile(r"github\.com[:/]+([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$")


def bucket_of(stage: str | None) -> str:
    return BUCKETS.get(stage or "", "other")


def task_counts(tasks: list[dict[str, Any]]) -> dict[str, int]:
    """Tasks per bucket, every bucket present (zero when empty)."""
    counts = Counter(bucket_of(t.get("stage")) for t in tasks)
    return {b: counts.get(b, 0) for b in BUCKET_ORDER}


def by_model(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Tasks, landed tasks and cost per (driver, model), most tasks first."""
    groups: dict[tuple[str, str], dict[str, Any]] = {}
    for t in tasks:
        if t.get("task_type") in ("plan", "product_spec", "site_step"):
            continue
        key = (t.get("driver") or "unknown", t.get("model") or "unknown")
        g = groups.setdefault(
            key, {"driver": key[0], "model": key[1], "tasks": 0, "landed": 0, "cost_usd": 0.0}
        )
        g["tasks"] += 1
        g["landed"] += bucket_of(t.get("stage")) == "landed"
        g["cost_usd"] += float(t.get("cost_usd") or 0)
    out = sorted(groups.values(), key=lambda g: (-g["tasks"], g["driver"], g["model"]))
    for g in out:
        g["cost_usd"] = round(g["cost_usd"], 4)
    return out


def plan_progress(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each plan among *tasks* with its child tasks counted per bucket."""
    children: dict[str, list[dict[str, Any]]] = {}
    for t in tasks:
        if t.get("plan_task_id"):
            children.setdefault(str(t["plan_task_id"]), []).append(t)
    out = []
    for p in tasks:
        if p.get("task_type") != "plan":
            continue
        kids = children.get(p["id"], [])
        out.append(
            {
                "id": p["id"],
                "title": p.get("title"),
                "stage": p.get("stage"),
                "created_at": p.get("created_at"),
                "total": len(kids),
                "by_bucket": task_counts(kids),
            }
        )
    return out


def _clip(text: Any) -> str:
    return str(text)[:MAX_TEXT]


def security_findings(runs: list[tuple[str, str, Any, list]]) -> list[dict[str, Any]]:
    """The newest result of each security gate across *runs*.

    *runs* are ``(task_id, task_title, created_at, results)`` newest first; each
    result is ``{verifier, passed, evidence, inconclusive?}``. Evidence is cut
    to its findings lines, error and note: never matched values or diffs.
    """
    seen: dict[str, dict[str, Any]] = {}
    for task_id, title, at, results in runs:
        for r in results or []:
            gate = r.get("verifier") if isinstance(r, dict) else None
            if gate not in SECURITY_GATES or gate in seen:
                continue
            ev = r.get("evidence") if isinstance(r.get("evidence"), dict) else {}
            findings = ev.get("findings") if isinstance(ev.get("findings"), list) else []
            seen[gate] = {
                "gate": gate,
                "passed": bool(r.get("passed")),
                "inconclusive": bool(r.get("inconclusive")),
                "findings": [_clip(f) for f in findings[:MAX_FINDINGS]],
                "finding_count": len(findings),
                "note": _clip(ev.get("error") or ev.get("note") or ev.get("summary") or "") or None,
                "task_id": task_id,
                "task_title": title,
                "checked_at": at.isoformat() if hasattr(at, "isoformat") else at,
            }
    return [seen[g] for g in SECURITY_GATES if g in seen]


def github_url(remote: str | None) -> str | None:
    """``https://github.com/<owner>/<repo>`` for a GitHub remote, else None.
    Built from the owner and repo only, so credentials in the remote never leak."""
    m = _GITHUB.search((remote or "").strip())
    return f"https://github.com/{m.group(1)}/{m.group(2)}" if m else None


def _git(path: str, *args: str) -> str | None:
    if not path or not Path(path).is_dir():
        return None
    try:
        out = subprocess.run(  # noqa: S603 -- fixed git arguments, no shell
            ["git", "-C", path, *args], capture_output=True, text=True, timeout=10, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def repo_url(path: str) -> str | None:
    return github_url(_git(path, "remote", "get-url", "origin"))


def parse_tags(text: str | None) -> list[dict[str, Any]]:
    """``name<TAB>date<TAB>subject`` lines → release dicts."""
    out = []
    for line in (text or "").splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0]:
            out.append(
                {
                    "tag": parts[0],
                    "at": parts[1] or None,
                    "label": _clip(parts[2]) if len(parts) > 2 else "",
                }
            )
    return out


def prod_tags(path: str, limit: int = 10) -> list[dict[str, Any]]:
    """The repo's newest ``prod-*`` tags (lg-release-prod tags each production release)."""
    fmt = "%(refname:short)%09%(creatordate:iso-strict)%09%(contents:subject)"
    return parse_tags(
        _git(
            path,
            "for-each-ref",
            "refs/tags/prod-*",
            "--sort=-creatordate",
            f"--count={limit}",
            f"--format={fmt}",
        )
    )


def header(project: dict[str, Any]) -> dict[str, Any]:
    """The product's identity and settings, without host paths or commands."""
    meta = project.get("scan_metadata") or {}
    ds = meta.get("design_system") if isinstance(meta.get("design_system"), dict) else {}
    return {
        "id": str(project.get("id")),
        "name": project.get("name"),
        "language": project.get("language"),
        "framework": project.get("framework"),
        "git_branch": project.get("git_branch"),
        "base_branch": meta.get("base_branch"),
        "pr_mode": meta.get("pr_mode") or "github",
        "design_system": {"kind": ds.get("kind"), "package": ds.get("package")} if ds else None,
        "house_rules": meta.get("house_rules"),
        "mockup_first": meta.get("mockup_first") or "auto",
        "deploy_configured": bool(meta.get("deploy_command")),
        "health_url_configured": bool(meta.get("health_url")),
        "last_scanned_at": project.get("last_scanned_at"),
    }
