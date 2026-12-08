"""One product's overview: everything race-app's product page needs in one read.

A query over rows that already exist (agent_tasks, approvals,
verification_runs) plus the repo's GitHub link and ``prod-*`` tags. Nothing is
stored and nothing calls a model. Quality trends and audits stay on
``/quality/*``; this covers the rest: header, spec, mockups, tasks and plans,
security gate findings, releases, and tasks and cost per model.
"""

from __future__ import annotations

import asyncio
import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.models.db import AgentTask, VerificationRun
from life_graph.services.dev import acceptance, product_spec_flow, product_view
from life_graph.services.dev.deploy import flow as release_flow
from life_graph.services.dev.tasks import (
    _approvals_by_task,
    _kind_filter,
    _not_incident,
    serialize,
)

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

#: Tasks the counts and per-model numbers cover (newest first).
SCAN_LIMIT = 500
#: Verification runs the security section looks through (newest first).
RUN_LIMIT = 60


def _spec(tasks: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The newest plan's (else task's) spec with its acceptance criteria."""
    plans = [t for t in tasks if t.get("task_type") == "plan" and t.get("spec")]
    src = plans[0] if plans else next((t for t in tasks if t.get("spec")), None)
    if src is None:
        return None
    report = {
        c.get("id"): c for c in ((src.get("conformance") or {}).get("criteria") or [])
    }  # fmt: skip
    return {
        "task_id": src["id"],
        "title": src.get("title"),
        "kind": "plan" if src.get("task_type") == "plan" else "task",
        "created_at": src.get("created_at"),
        "spec": src["spec"],
        "criteria": [
            {
                "id": c.id,
                "text": c.text,
                "test": c.test,
                "status": (report.get(c.id) or {}).get("status", "unchecked"),
            }
            for c in acceptance.parse_criteria(src["spec"])
        ],
    }


def _mockups(tasks: list[dict[str, Any]], limit: int = 12) -> list[dict[str, Any]]:
    out = []
    for t in tasks:
        m = t.get("ui_mockup")
        if not m:
            continue
        approval = next(
            (a for a in t.get("approvals") or [] if a.get("id") == m.get("approval_id")), None
        )
        out.append(
            {
                "task_id": t["id"],
                "title": t.get("title"),
                "state": m.get("state"),
                "revision": m.get("revision"),
                "approval_id": m.get("approval_id"),
                "approval_status": approval.get("status") if approval else None,
                "artifacts": m.get("artifacts") or [],
                "created_at": t.get("created_at"),
            }
        )
    return out[:limit]


def _brief(t: dict[str, Any]) -> dict[str, Any]:
    keep = (
        "id", "title", "task_type", "stage", "status", "driver", "model", "persona", "cost_usd",
        "pr_url", "plan_task_id", "created_at", "completed_at", "error",
    )  # fmt: skip
    row = {k: t.get(k) for k in keep}
    row["bucket"] = product_view.bucket_of(t.get("stage"))
    if row["error"]:
        row["error"] = str(row["error"])[:200]
    return row


async def _runs(session: AsyncSession, tenant_id: str, rows: list[AgentTask]) -> list[tuple]:
    if not rows:
        return []
    titles = {r.id: r.title for r in rows}
    found = await session.execute(
        select(VerificationRun.task_id, VerificationRun.created_at, VerificationRun.results)
        .where(VerificationRun.tenant_id == tenant_id, VerificationRun.task_id.in_(list(titles)))
        .order_by(VerificationRun.created_at.desc(), VerificationRun.attempt.desc())
        .limit(RUN_LIMIT)
    )
    return [(str(tid), titles.get(tid), at, res) for tid, at, res in found.all()]


async def project_overview(
    session: AsyncSession, tenant_id: str, project: dict[str, Any], limit: int = 40
) -> dict[str, Any]:
    """The product page's data for *project* (a project-registry dict)."""
    pid = uuid.UUID(str(project["id"]))
    rows = (
        (
            await session.execute(
                select(AgentTask)
                .where(
                    AgentTask.tenant_id == tenant_id,
                    AgentTask.project_id == pid,
                    _kind_filter(),
                    _not_incident(),
                )
                .order_by(AgentTask.created_at.desc())
                .limit(SCAN_LIMIT)
            )
        )
        .scalars()
        .all()
    )
    approvals = await _approvals_by_task(session, tenant_id, [str(r.id) for r in rows])
    tasks = [serialize(r, approvals.get(str(r.id), [])) for r in rows]
    runs = await _runs(session, tenant_id, list(rows))
    # The spec writer's versions (not cut off by SCAN_LIMIT), newest first.
    specs = [
        product_spec_flow.view(t)
        for t in await product_spec_flow.spec_tasks(session, tenant_id, pid)
    ]
    path = str(project.get("path") or "")
    repo, tags = await asyncio.gather(
        asyncio.to_thread(product_view.repo_url, path),
        asyncio.to_thread(product_view.prod_tags, path),
    )
    models = product_view.by_model(tasks)
    return {
        "project": {**product_view.header(project), "repo_url": repo},
        "spec": specs[0]
        if specs
        else _spec([t for t in tasks if t["task_type"] != "product_spec"]),
        # Every approved product spec, so a newer draft never hides what was agreed.
        "approved_specs": [s for s in specs if s["status"] == product_spec_flow.APPROVED],
        "mockups": _mockups(tasks),
        "tasks": {
            "scanned": len(tasks),
            "counts": product_view.task_counts(
                [t for t in tasks if t["task_type"] not in ("plan", "product_spec", "site_step")]
            ),
            "recent": [_brief(t) for t in tasks[:limit]],
        },
        "plans": product_view.plan_progress(tasks)[:10],
        "security": product_view.security_findings(runs),
        "releases": tags,
        "deploy": await release_flow.view(session, tenant_id, project),
        "models": models,
        "cost_usd": round(sum(m["cost_usd"] for m in models), 4),
    }
