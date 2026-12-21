"""Layer 4: the weekly deep audit of a sample of each project's merged code.

Once per ISO week per project (``quality_audits``' unique key is the cap: at
most one claude_code task per project per week), :func:`queue_audits` picks a
random sample of the code files the base branch changed in the last 7 days
and queues one read-only ``review`` task pinned to claude_code. It queues
only from ``quality_audit_weekday``/``quality_audit_hour_utc`` on, outside the
night shift (21:00-03:00 UTC) and while no other dev task of the tenant is
queued: low priority.

When the task finishes, :func:`collect_audits` parses the ranked JSON report
from its output, stores it, and files the top ``quality_audit_max_tasks``
findings as normal dev tasks through the duplicate guard
(``create_dev_task(skip_recent_duplicates=True)``, as intake does).
"""

from __future__ import annotations

import json
import logging
import random
import re
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from life_graph.config import settings
from life_graph.models.db import AgentTask, QualityAudit
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.quality.config import CODE_SUFFIXES, from_registry, is_test_path
from life_graph.services.dev.quality.trends import base_branch, git, resolve_commit

logger = logging.getLogger(__name__)

ORIGIN = "quality_audit"
DRIVER = "claude_code"
PERSONA = "code-fixer"
FIX_ORIGIN = "quality_audit_fix"
NIGHT_START, NIGHT_END = 21, 3
SEVERITIES = {"critical": 0, "high": 1, "medium": 2, "low": 3}
CATEGORIES = ("design", "inconsistency", "security", "dead_code", "other")

INSTRUCTION = """Weekly code-quality audit of {project} (read-only: change NO files).

Audit these {n} files, sampled at random from the code merged into {branch} in the
last 7 days ({commits} commits), and whatever they import that you need to judge them:

{files}

Look for, in this order of importance:
1. security problems (injection, missing auth or tenant checks, secrets, unsafe input);
2. design flaws (wrong layer, god functions, hidden coupling, leaky abstractions);
3. inconsistent patterns (the same thing done differently from the rest of the codebase,
   or against the project's STANDARDS.md / CLAUDE.md / AGENTS.md);
4. dead code (unused functions, unreachable branches, stale flags).

Report only concrete problems you can point at; no style nits a linter would catch.
Rank them by impact. Your answer IS the report: start it with exactly one fenced ```json
block and write nothing before it (only the first 8000 characters of an answer are kept,
so keep each detail and fix under 300 characters):
{{"findings": [{{"rank": 1, "severity": "critical|high|medium|low",
  "category": "security|design|inconsistency|dead_code|other", "file": "path",
  "line": 123, "title": "short title", "detail": "what is wrong and why it matters",
  "fix": "the change that fixes it, as a task instruction"}}],
 "summary": "two sentences on the overall state"}}
At most 10 findings. If the sample is clean, return an empty list."""


def week_of(now: datetime) -> str:
    year, week, _ = now.astimezone(UTC).isocalendar()
    return f"{year}-W{week:02d}"


def in_night_hours(now: datetime) -> bool:
    h = now.astimezone(UTC).hour
    return h >= NIGHT_START or h < NIGHT_END


def due(now: datetime) -> bool:
    """From the configured weekday and hour on, for the rest of the ISO week."""
    n = now.astimezone(UTC)
    if in_night_hours(n):
        return False
    if n.weekday() != settings.quality_audit_weekday:
        return n.weekday() > settings.quality_audit_weekday
    return n.hour >= settings.quality_audit_hour_utc


def sample_files(
    repo: Path, commit: str, cfg_raw: Any, seed: str, size: int, days: int = 7
) -> dict[str, Any]:
    """A seeded random sample of code files the branch changed in *days* days."""
    cfg = from_registry(cfg_raw)
    since = f"{days}.days.ago"
    commits = [c for c in git(repo, "log", f"--since={since}", "--format=%H", commit).split() if c]
    names = git(repo, "log", f"--since={since}", "--name-only", "--format=", commit).split("\n")
    present = set(git(repo, "ls-tree", "-r", "--name-only", commit).splitlines())
    candidates = sorted(
        {
            n.strip()
            for n in names
            if n.strip() in present
            and n.strip().endswith(CODE_SUFFIXES)
            and not cfg.excluded(n.strip())
        }
    )
    code = [f for f in candidates if not is_test_path(f)] or candidates
    rng = random.Random(seed)
    picked = sorted(rng.sample(code, min(size, len(code))))
    return {"since": since, "commits": len(commits), "candidates": len(code), "files": picked}


def build_instruction(project: str, branch: str, sample: dict[str, Any]) -> str:
    return INSTRUCTION.format(
        project=project,
        branch=branch,
        n=len(sample["files"]),
        commits=sample["commits"],
        files="\n".join(f"- {f}" for f in sample["files"]),
    )


#: The start of every parse failure's message: such an audit is read again
#: (collect_audits), so a parser fix recovers it without a second claude_code run.
PARSE_ERROR = "the audit's report could not be read"
#: The same failure as #547 worded it.
LEGACY_PARSE_ERROR = "the audit's answer has no ```json"


def _salvage(text: str) -> dict[str, Any]:
    """The complete findings of a ```json block cut off mid-way (the stored output
    keeps only its first 8000 characters): each finding object is decoded on its
    own until the cut. Raises ValueError when not even one survived."""
    start = text.find("[", text.find('"findings"'))
    if text.find('"findings"') < 0 or start < 0:
        raise ValueError(f"{PARSE_ERROR}: no findings list")
    decoder, findings, i = json.JSONDecoder(), [], start + 1
    while True:
        while i < len(text) and text[i] in " \t\r\n,":
            i += 1
        if i >= len(text) or text[i] != "{":
            break
        try:
            obj, i = decoder.raw_decode(text, i)
        except json.JSONDecodeError:
            break  # the cut
        findings.append(obj)
    if not findings and "]" not in text[start:]:
        raise ValueError(f"{PARSE_ERROR}: the report was cut off before its first finding")
    return {"findings": findings, "summary": "(report cut off; complete findings kept)"}


def parse_report(output: str | None) -> tuple[list[dict], str]:
    """The ranked findings and summary from the audit's ```json block (the last
    complete one; else the complete findings of a block that was cut off)."""
    text = output or ""
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if blocks:
        try:
            data = json.loads(blocks[-1])
        except json.JSONDecodeError as exc:
            raise ValueError(f"{PARSE_ERROR}: {exc}") from exc
    elif "```json" in text:
        data = _salvage(text[text.rindex("```json") :])
    else:
        raise ValueError(f"{PARSE_ERROR}: no ```json report block")
    findings = []
    for f in data.get("findings") or []:
        if not isinstance(f, dict) or not f.get("title"):
            continue
        sev = str(f.get("severity", "low")).lower()
        findings.append(
            {
                "severity": sev if sev in SEVERITIES else "low",
                "category": f.get("category") if f.get("category") in CATEGORIES else "other",
                "file": str(f.get("file") or ""),
                "line": f.get("line") if isinstance(f.get("line"), int) else None,
                "title": str(f["title"])[:200],
                "detail": str(f.get("detail") or "")[:1500],
                "fix": str(f.get("fix") or "")[:1500],
                "rank_given": f.get("rank"),
            }
        )
    findings.sort(
        key=lambda f: (
            SEVERITIES[f["severity"]],
            f["rank_given"] if isinstance(f["rank_given"], int) else 99,
        )
    )
    for i, f in enumerate(findings, start=1):
        f["rank"] = i
    return findings, str(data.get("summary") or "")[:1000]


def fix_instruction(project: str, f: dict[str, Any]) -> str:
    where = f"{f['file']}:{f['line']}" if f.get("line") else f["file"]
    return (
        f"{f['title']} ({where})\n\nFound by the weekly code-quality audit of {project} "
        f"({f['severity']}, {f['category']}).\n\n{f['detail']}\n\nFix: {f['fix']}"
    )


async def _others_waiting(session, tenant_id: str) -> bool:
    n = (
        await session.execute(
            select(func.count(AgentTask.id)).where(
                AgentTask.tenant_id == tenant_id,
                AgentTask.status == "queued",
                AgentTask.project_id.isnot(None),
            )
        )
    ).scalar()
    return bool(n)


async def queue_audit(
    session_factory, tenant_id: str, project: dict[str, Any], now: datetime, *, force: bool = False
) -> dict[str, Any]:
    """Queue this week's audit of *project* (one per week; *force* skips the
    timing and queue checks, never the weekly cap)."""
    week = week_of(now)
    pid = uuid.UUID(str(project["id"]))
    async with session_factory() as session:
        exists = (
            await session.execute(
                select(QualityAudit.id).where(
                    QualityAudit.tenant_id == tenant_id,
                    QualityAudit.project_id == pid,
                    QualityAudit.week == week,
                )
            )
        ).scalar_one_or_none()
        if exists:
            return {"project": project["name"], "skipped": "already audited this week"}
        if not force and await _others_waiting(session, tenant_id):
            return {"project": project["name"], "skipped": "other tasks are waiting"}
    repo, branch = Path(project["path"]), base_branch(project)
    commit = resolve_commit(repo, branch)
    meta = project.get("scan_metadata") or {}
    sample = sample_files(
        repo,
        commit,
        meta.get("quality_gates"),
        f"{week}:{pid}",
        settings.quality_audit_sample_files,
    )
    audit = QualityAudit(
        id=uuid.uuid4(), tenant_id=tenant_id, project_id=pid, week=week, sample=sample
    )
    if not sample["files"]:
        audit.status, audit.error = "skipped", "no code merged in the last 7 days"
    async with session_factory() as session:
        session.add(audit)
        try:
            await session.commit()
        except IntegrityError:
            return {"project": project["name"], "skipped": "already audited this week"}
    if audit.status == "skipped":
        return {"project": project["name"], "skipped": audit.error}
    created = await dev_tasks.create_dev_task(
        session_factory,
        tenant_id,
        instruction=build_instruction(project["name"], branch, sample),
        project=project,
        persona_name=PERSONA,
        task_type="review",
        start=False,
        verify_chain=["no_diff_in_plan"],
        timeout_seconds=settings.quality_audit_timeout_seconds,
        dedupe_scope=f"{ORIGIN}:{audit.id}",
        properties={
            "origin": ORIGIN,
            "driver_pin": DRIVER,
            "mockup_first": False,
            "quality_audit": str(audit.id),
        },
    )
    async with session_factory() as session:
        row = await session.get(QualityAudit, audit.id)
        if row is not None:
            row.task_id = str(created["id"])
            await session.commit()
    logger.info("Quality audit of %s queued (task %s)", project["name"], created["id"])
    return {"project": project["name"], "audit_id": str(audit.id), "task_id": str(created["id"])}


async def _file_findings(
    session_factory, tenant_id: str, project: dict[str, Any], findings: list[dict]
) -> list[dict]:
    filed = []
    meta = project.get("scan_metadata") or {}
    persona = meta.get("fix_persona") or settings.dev_default_code_persona
    for f in findings[: settings.quality_audit_max_tasks]:
        if f["severity"] == "low":
            continue
        task = await dev_tasks.create_dev_task(
            session_factory,
            tenant_id,
            instruction=fix_instruction(project["name"], f),
            project=project,
            persona_name=persona,
            start=False,
            properties={"origin": FIX_ORIGIN, "finding_kind": f["category"]},
            skip_recent_duplicates=True,
        )
        filed.append(
            {
                "finding": f["rank"],
                "task_id": str(task.get("id")),
                "skipped": bool(task.get("skipped")),
                "reason": str(task.get("skip_reason") or ""),
            }
        )
    return filed


async def collect_audits(session_factory, projects: dict[str, dict]) -> list[dict]:
    """Store the report of every finished audit task and file its top findings.
    *projects* maps project id -> registry dict."""
    out = []
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(QualityAudit).where(
                        (QualityAudit.status == "queued")
                        | (
                            (QualityAudit.status == "failed")
                            & (
                                QualityAudit.error.startswith(PARSE_ERROR)
                                | QualityAudit.error.startswith(LEGACY_PARSE_ERROR)
                            )
                        )
                    )
                )
            )
            .scalars()
            .all()
        )
        pending = [(r.id, r.tenant_id, str(r.project_id), r.task_id) for r in rows if r.task_id]
    for audit_id, tenant_id, project_id, task_id in pending:
        async with session_factory() as session:
            task = await session.get(AgentTask, uuid.UUID(task_id))
            if task is None or task.status in ("queued", "running", "parked"):
                continue
            output = (task.result or {}).get("output")
            status, error = task.status, task.error
        findings, summary, problem = [], "", ""
        if status != "completed":
            problem = f"the audit task ended {status}: {error or ''}"[:500]
        else:
            try:
                findings, summary = parse_report(output)
            except (ValueError, TypeError) as exc:
                problem = str(exc)[:500]
        project = projects.get(project_id)
        filed = (
            await _file_findings(session_factory, tenant_id, project, findings)
            if project and findings and not problem
            else []
        )
        async with session_factory() as session:
            row = await session.get(QualityAudit, audit_id)
            if row is None:
                continue
            row.status = "failed" if problem else "done"
            row.error = problem
            row.findings = findings
            row.report = summary or (output or "")[-4000:]
            row.filed = filed
            row.completed_at = datetime.now(UTC)
            await session.commit()
        out.append({"audit_id": str(audit_id), "status": row.status, "filed": len(filed)})
    return out


def to_dict(row: QualityAudit, project_name: str | None = None) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "project_id": str(row.project_id),
        "project": project_name,
        "week": row.week,
        "status": row.status,
        "task_id": row.task_id,
        "sample": row.sample,
        "findings": row.findings,
        "summary": row.report if row.status == "done" else "",
        "filed": row.filed,
        "error": row.error,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "completed_at": row.completed_at.isoformat() if row.completed_at else None,
    }
