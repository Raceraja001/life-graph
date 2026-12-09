"""Research on demand and the tech watch (docs/specs/research-and-tech-watch.md).

``POST /research`` answers a question from pages fetched now, every claim with
its source (AC-6.4); ``GET /tech-watch`` lists what the tech watch found
(AC-10.5). The preference research engine's routes live in api/research.py
under ``/research/runs`` and ``/research/trigger``.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select

from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.storage.database import async_session
from life_graph.watchers.models import ToolFacts, WatchEvent
from life_graph.watchers.tool_watch_watcher import KINDS, WATCHER_NAME

router = APIRouter(tags=["research"])


class ResearchRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)


@router.post("/research", summary="Answer a question from web pages read now, with sources")
async def ask_research(body: ResearchRequest):
    from life_graph.services.web_research import research
    from life_graph.services.workers import WorkerError

    try:
        data = await research(body.question, get_current_tenant_id())
    except WorkerError as exc:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc)) from None
    return success_response(data=data)


@router.get("/tech-watch", summary="What the tech watch found new on your topics")
async def list_findings(
    topic: str | None = Query(None, max_length=120),
    limit: int = Query(50, ge=1, le=200),
):
    from life_graph.models.assistant import TopicFinding
    from life_graph.services.web_research import to_dict

    query = select(TopicFinding).where(TopicFinding.tenant_id == get_current_tenant_id())
    if topic:
        query = query.where(TopicFinding.topic == topic)
    async with async_session() as session:
        rows = (
            await session.execute(query.order_by(TopicFinding.found_at.desc()).limit(limit))
        ).scalars()
        return success_response(data=[to_dict(r) for r in rows])


@router.get("/tech-watch/tools", summary="The tool watch: what changed on the v2 library's tools")
async def tool_watch(days: int = Query(7, ge=1, le=90)) -> dict[str, Any]:
    """The tool watch's changes (release, licence, archived, stars trend) in the
    last *days*, its last summary, and how many repositories have facts."""
    from datetime import UTC, datetime, timedelta

    from sqlalchemy import func

    tenant = get_current_tenant_id()
    since = datetime.now(UTC) - timedelta(days=days)
    async with async_session() as session:
        events = (
            (
                await session.execute(
                    select(WatchEvent)
                    .where(
                        WatchEvent.tenant_id == tenant,
                        WatchEvent.watcher_name == WATCHER_NAME,
                        WatchEvent.created_at >= since,
                    )
                    .order_by(WatchEvent.created_at.desc())
                )
            )
            .scalars()
            .all()
        )
        known, last = (
            await session.execute(
                select(func.count(), func.max(ToolFacts.checked_at)).where(
                    ToolFacts.tenant_id == tenant
                )
            )
        ).one()
    changes = [e for e in events if (e.details or {}).get("kind") in KINDS]
    summary = next((e for e in events if (e.details or {}).get("kind") == "summary"), None)
    return success_response(
        data={
            "repos_with_facts": known,
            "last_checked": last.isoformat() if last else None,
            "last_run": (summary.summary if summary else None),
            "changes": [
                {
                    "text": e.summary or e.title,
                    "severity": e.severity,
                    "found_at": e.created_at.isoformat() if e.created_at else None,
                    **{k: e.details.get(k) for k in ("kind", "tool", "repo", "old", "new", "url")},
                }
                for e in sorted(changes, key=lambda e: KINDS[e.details["kind"]])
            ],
        }
    )


@router.get("/tech-watch/ideas", summary="Ideas for Jarvis: features other apps shipped, judged")
async def list_ideas(
    status_: str = Query(
        "open", alias="status", pattern="^(open|considering|decided|flagged|all)$"
    ),
    limit: int = Query(100, ge=1, le=300),
):
    """``open`` new ideas · ``considering`` · ``decided`` (not for us, dismissed) ·
    ``flagged`` findings from a suspicious source (kept for the record, never
    offered as ideas) · ``all``. Only features: pricing, payments and news are left out.

    Most worth first (high, medium, low, not rated), then newest. A finding that
    repeats an earlier one is not listed: its link is under the earlier one's
    ``also_from``."""
    from sqlalchemy import case

    from life_graph.models.assistant import TopicFinding
    from life_graph.services.web_research import to_dict

    tenant = get_current_tenant_id()
    query = select(TopicFinding).where(TopicFinding.tenant_id == tenant)
    if status_ == "flagged":
        query = query.where(TopicFinding.trust == "suspicious")
    else:
        query = query.where(
            TopicFinding.is_feature.is_(True),
            TopicFinding.trust != "suspicious",
            TopicFinding.duplicate_of.is_(None),
        )
        if status_ == "open":
            query = query.where(TopicFinding.status == "new")
        elif status_ == "considering":
            query = query.where(TopicFinding.status == "considering")
        elif status_ == "decided":
            query = query.where(TopicFinding.status.in_(("not_for_us", "dismissed")))
    rank = case({"high": 0, "medium": 1, "low": 2}, value=TopicFinding.worth, else_=3)
    async with async_session() as session:
        rows = list(
            (
                await session.execute(
                    query.order_by(rank, TopicFinding.published_on.desc().nullslast()).limit(limit)
                )
            ).scalars()
        )
        dupes = (
            await session.execute(
                select(TopicFinding.duplicate_of, TopicFinding.source_url).where(
                    TopicFinding.tenant_id == tenant,
                    TopicFinding.duplicate_of.in_([r.id for r in rows]),
                )
            )
        ).all()
    also: dict[str, list[str]] = {}
    for of, url in dupes:
        also.setdefault(str(of), []).append(url)
    return success_response(
        data=[{**to_dict(r), "also_from": also.get(str(r.id), [])} for r in rows]
    )


class DecisionBody(BaseModel):
    decision: str = Field(..., pattern="^(consider|not_for_us|dismiss|reset)$")


@router.post("/tech-watch/{finding_id}/decision", summary="Consider, rule out or dismiss an idea")
async def decide_idea(finding_id: str, body: DecisionBody):
    """Marks the finding only: "consider" starts no task (the text came from a web page)."""
    from life_graph.services import feature_ideas
    from life_graph.services.web_research import to_dict

    async with async_session() as session:
        row = await feature_ideas.decide(
            session, get_current_tenant_id(), finding_id, body.decision
        )
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Finding not found")
        return success_response(data=to_dict(row))
