"""Jobs 6 and 10 — research on demand and the tech watch.

docs/specs/research-and-tech-watch.md. As in Job 1, code collects and a worker
only reads: plain code searches and fetches (services/web_pages.py), a worker
in the research envelope (free cloud model, no tools, reasoning off) reads the
pages it is handed, and its reply is validated against those pages.

* **Research** (on demand): the owner's question, scrubbed, is searched; up to
  ``research_max_pages`` pages are read; the ``researcher`` answers in claims,
  each citing the pages that state it. A claim citing nothing that was read
  is dropped, so every sentence of the answer has a fetched source.
* **Tech watch** (daily): per topic, its queries -> pages not read yet -> the
  ``topic_reader`` -> findings stored once per source per topic. On Mondays
  the brief lists the ones not sent yet.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import or_, select

from life_graph.config import settings
from life_graph.services import tool_library, workers

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

logger = logging.getLogger(__name__)

NOT_FOUND = "I could not find this in the pages I read."
_PAGES_PER_WORKER = 2
_SEEN_KEY = "lg:techwatch:seen:{tenant_id}:{topic}"
# One reading call at a time on the local model: the GPU is shared with the
# mail summaries, chat and the coding agents.
_LOCAL_READS = asyncio.Lock()
_LOCAL_MAX_TOKENS = 6000


async def ask_reader(
    *, brief: str, inputs: str, tenant_id: str, reasoning: bool = False
) -> tuple[str, str | None]:
    """One tech-watch reading or judging call: (reply, error or None).

    ``tech_watch_reader`` "local" (the default) asks the local runtime through
    ``chat_local_only``, one call at a time; "cloud" runs a worker in the
    research envelope as before. An empty reply is an error: the caller must
    not count the pages as read.

    Raises:
        WorkerError: "cloud" and no free model is available.
    """
    if settings.tech_watch_reader == "cloud":
        result = await workers.run_worker(
            "research",
            brief=brief,
            inputs=inputs,
            tools=(),
            tenant_id=tenant_id,
            reasoning=reasoning,
        )
        error = result.error or (None if result.text.strip() else "empty reply")
        return result.text, error
    from life_graph.runtime import get_lm_client

    model = settings.tech_watch_local_model or settings.lm_synthesis_model
    messages = [{"role": "system", "content": brief}, {"role": "user", "content": inputs}]
    async with _LOCAL_READS:
        try:
            text = await asyncio.wait_for(
                get_lm_client().chat_local_only(
                    messages, model=model, temperature=0.1, max_tokens=_LOCAL_MAX_TOKENS
                ),
                timeout=settings.tech_watch_local_timeout_seconds,
            )
        except TimeoutError:
            return "", f"local model timed out after {settings.tech_watch_local_timeout_seconds}s"
        except Exception as exc:  # noqa: BLE001 - reported, the pages stay unread
            return "", f"local model failed: {type(exc).__name__}"
    # chat_local_only returns "" when the call failed (it logs why).
    return text, None if text.strip() else "local model gave no answer"


# ── Job 6: research on demand ────────────────────────────────


async def research(question: str, tenant_id: str) -> dict[str, Any]:
    """Answer *question* from pages fetched now, every claim cited (AC-6.1/6.2).

    Raises:
        WorkerError: no free model is available for the research envelope.
    """
    from life_graph.services import web_pages
    from life_graph.services.scrub import scrub
    from life_graph.services.worker_templates import RESEARCHER, validate_claims
    from life_graph.services.workers import json_array, run_worker

    # The query goes to a search engine and the pages to a cloud model:
    # personal details are hidden first (AC-6.3). The worker scrubs its
    # inputs too; the search query never passes through it.
    asked = scrub(question.strip())
    hits = await web_pages.candidates([asked], limit=settings.research_max_pages)
    pages = await web_pages.read([h.url for h in hits], settings.research_page_chars)
    titles = {h.url: h.title for h in hits}
    read = [{"url": u, "title": titles.get(u) or u} for u in pages]
    out: dict[str, Any] = {
        "question": asked,
        "answer": NOT_FOUND,
        "sources": [],
        "claims": [],
        "pages_read": read,
        "model": None,
    }
    if not pages:
        return out
    result = await run_worker(
        RESEARCHER.envelope,
        brief=RESEARCHER.brief,
        inputs=f"QUESTION: {asked}\n\n{web_pages.as_inputs(list(pages.items()))}",
        tools=RESEARCHER.tools,
        tenant_id=tenant_id,
        reasoning=RESEARCHER.reasoning,
    )
    out["model"] = result.model
    if result.error:
        out["error"] = result.error
    claims = validate_claims(json_array(result.text), set(pages))
    if not claims:
        return out
    order = list(dict.fromkeys(u for c in claims for u in c["sources"]))
    number = {u: i + 1 for i, u in enumerate(order)}
    out["claims"] = claims
    out["sources"] = [{"url": u, "title": titles.get(u) or u} for u in order]
    out["answer"] = "\n".join(
        f"- {c['text']} " + "".join(f"[{number[u]}]" for u in c["sources"]) for c in claims
    )
    return out


# ── Job 10: tech watch ───────────────────────────────────────


def _topic_slug(topic: str) -> str:
    import re

    return re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:60]


def finding_key(source: str, title: str) -> str:
    """One row per item per page: a blog index holds many releases (the first
    live scan found 16 on ollama.com/blog), so the page alone is not the key."""
    from life_graph.services.sources import normalise

    return f"{normalise(source)[:400]}#{_topic_slug(title)}"[:500]


def dated_queries(queries: list[str], today: date | None = None) -> list[str]:
    """``{month}`` in a query becomes this month ("October 2026"): undated
    queries return evergreen "best of" lists whose items are months old."""
    today = today or datetime.now(UTC).date()
    return [q.replace("{month}", today.strftime("%B %Y")) for q in queries]


async def scan_topic(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    topic: str,
    queries: list[str],
    *,
    kind: str | None = None,
    max_memory_gb: float | None = None,
    spread: bool = False,
) -> dict[str, int]:
    """Read the topic's new pages and store what is new on it (AC-10.2/10.3).

    *spread* (feature-watch topics) takes results a query at a time, at most
    two pages per site (services/web_pages.candidates)."""
    from sqlalchemy.dialects.postgresql import insert

    from life_graph.models.assistant import TopicFinding
    from life_graph.services import web_pages
    from life_graph.services.source_trust import source_trust
    from life_graph.services.worker_templates import topic_reader, validate_finding
    from life_graph.services.workers import WorkerError, json_array

    key = _SEEN_KEY.format(tenant_id=tenant_id, topic=_topic_slug(topic))
    redis, seen = await web_pages.seen(key)
    hits = await web_pages.candidates(
        dated_queries(queries), limit=settings.tech_watch_max_pages, skip=seen, spread=spread
    )
    urls = [h.url for h in hits]
    pages = await web_pages.read(urls)
    reader = topic_reader(topic)
    findings: list[dict] = []
    # Only pages a reader really read are marked seen: a page whose fetch or
    # reading failed (model error, timeout, no answer) is tried again next run
    # (AC-10.22).
    read_ok: list[str] = []
    batch = list(pages.items())
    for i in range(0, len(batch), _PAGES_PER_WORKER):
        chunk = batch[i : i + _PAGES_PER_WORKER]
        try:
            text, error = await ask_reader(
                brief=reader.brief,
                inputs=web_pages.as_inputs(chunk),
                tenant_id=tenant_id,
                reasoning=reader.reasoning,
            )
        except WorkerError as exc:
            logger.info("tech watch reading stopped: %s", exc)
            break
        if error:
            logger.warning("topic reader on %s: %s", [u for u, _ in chunk], error)
            continue
        read_ok += [u for u, _ in chunk]
        sources = {u for u, _ in chunk}
        findings += [
            f
            for f in (
                validate_finding(x, sources, kind=kind, max_memory_gb=max_memory_gb)
                for x in json_array(text)
            )
            if f
        ]

    # The same release under the same title on two pages of one run is one
    # finding (the eval: "Wren 9B released" from the blog and from a guide).
    # Different wordings still make two; see the spec's known gaps.
    seen_titles: set[str] = set()
    unique = []
    for f in findings:
        slug = _topic_slug(f["title"])
        if slug not in seen_titles:
            seen_titles.add(slug)
            unique.append(f)
    findings = unique

    stored = 0
    async with session_factory() as session:
        for f in findings:
            # A known tool's news is a change to it; an unknown one is new
            # (AC-10.15). Models are not tools: a models topic names none.
            tool = (
                None
                if kind == "model"
                else tool_library.find_tool(f["title"], f["summary"] or "", f["source"])
            )
            row = (
                insert(TopicFinding)
                .values(
                    tenant_id=tenant_id,
                    topic=topic,
                    library_tool=tool.id if tool else None,
                    dedup_key=finding_key(f["source"], f["title"]),
                    title=f["title"],
                    summary=f["summary"],
                    source_url=f["source"],
                    published_on=date.fromisoformat(f["published_on"]),
                    trust=source_trust(f["source"]),
                )
                .on_conflict_do_nothing(index_elements=["tenant_id", "topic", "dedup_key"])
                .returning(TopicFinding.id)
            )
            if (await session.execute(row)).first():
                stored += 1
        await session.commit()
    await web_pages.mark_seen(redis, key, read_ok)
    return {
        "searched": len(urls),
        "read": len(read_ok),
        "unread": len(urls) - len(read_ok),
        "found": len(findings),
        "stored": stored,
    }


async def tech_watch(
    session_factory: async_sessionmaker[AsyncSession], tenant_id: str
) -> dict[str, Any]:
    """Every configured topic, one after the other; one failing skips that one."""
    out: dict[str, Any] = {}
    for topic, spec in settings.tech_watch_topic_specs.items():
        try:
            out[topic] = await scan_topic(
                session_factory,
                tenant_id,
                topic,
                spec["queries"],
                kind=spec["kind"],
                max_memory_gb=spec["max_memory_gb"],
                spread=spec.get("ideas", False),
            )
        except Exception as exc:  # noqa: BLE001 - the next topic still runs
            logger.warning("tech watch on %r failed", topic, exc_info=True)
            out[topic] = {"error": str(exc)[:300]}
            continue
        if spec.get("ideas"):
            from life_graph.services import feature_ideas

            try:
                out[topic]["assessed"] = await feature_ideas.assess(
                    session_factory, tenant_id, topic
                )
            except Exception as exc:  # noqa: BLE001 - the findings are stored either way
                logger.warning("feature ideas on %r failed", topic, exc_info=True)
                out[topic]["assessed"] = {"error": str(exc)[:300]}
    return out


# Findings the owner set aside, from a doubtful source, or judged not a feature
# never go out in the brief (services/feature_ideas.py).
_DIGEST_HIDDEN_STATUS = ("not_for_us", "dismissed")


async def digest_lines(session: AsyncSession, tenant_id: str, *, mark: bool = True) -> list[str]:
    """The Monday "Tech watch" section: findings not sent yet, up to
    ``tech_watch_digest_per_topic`` per topic, newest first (AC-10.4). Marks
    them sent unless *mark* is False. Nothing new -> []."""
    from life_graph.models.assistant import TopicFinding

    rows = (
        (
            await session.execute(
                select(TopicFinding)
                .where(
                    TopicFinding.tenant_id == tenant_id,
                    TopicFinding.sent_at.is_(None),
                    TopicFinding.status.not_in(_DIGEST_HIDDEN_STATUS),
                    or_(TopicFinding.trust.is_(None), TopicFinding.trust != "suspicious"),
                    or_(TopicFinding.is_feature.is_(None), TopicFinding.is_feature.is_(True)),
                    TopicFinding.duplicate_of.is_(None),  # sent once, as the first report
                )
                .order_by(TopicFinding.topic, TopicFinding.found_at.desc())
            )
        )
        .scalars()
        .all()
    )
    library = tool_library.load()
    specs = settings.tech_watch_topic_specs
    per = settings.tech_watch_digest_per_topic
    by: dict[str, list[Any]] = {}
    already: list[Any] = []
    for row in rows:
        tools_topic = (specs.get(row.topic) or {}).get("kind") != "model"
        if tools_topic and row.library_tool is None and library.tools:
            # Stored before the library was imported (or before it knew the
            # tool): name it now, so an old Claude Code release is not "new".
            tool = tool_library.find_tool(row.title, row.summary or "", row.source_url, library)
            if tool:
                row.library_tool = tool.id
        if library_already_knows(row, library):
            already.append(row)  # nothing new to the owner: sent quietly, never shown
        elif len(by.setdefault(row.topic, [])) < per:
            by[row.topic].append(row)
    lines: list[str] = []
    now = datetime.now(UTC)
    for topic, picked in by.items():
        if not picked:
            continue
        tools_topic = (specs.get(topic) or {}).get("kind") != "model"
        lines.append(f"{topic}:")
        for row in picked:
            lines.append(f"  - {digest_text(row, library, tools_topic=tools_topic)}")
            if mark:
                row.sent_at = now
    if mark:
        for row in already:
            row.sent_at = now
        if lines or already:
            await session.commit()
    else:
        await session.rollback()  # a preview changes nothing, not even the names
    return lines


_FIT_WORDS = {
    "new": "we don't have this",
    "part": "we have part of this",
    "have": "we have this",
}


def library_already_knows(row: Any, library: Any) -> bool:
    """The library already records this tool having this feature: not news (AC-10.17)."""
    tool = library.by_id.get(row.library_tool) if row.library_tool else None
    return bool(tool and row.library_feature and row.library_feature in tool.features)


def digest_text(row: Any, library: Any, *, tools_topic: bool = True) -> str:
    """One finding in plain words (AC-10.16).

    A tool the v2 library knows reads as a change to it: "OpenCode (in the
    library): Plan mode added — we don't have this". On a tools topic, a tool
    the library does not know is marked "New, not yet looked at". A models
    topic reads as before."""
    tool = library.by_id.get(row.library_tool) if row.library_tool else None
    feature = library.feature_by_id.get(row.library_feature) if row.library_feature else None
    text = row.title
    if tool:
        text = f"{tool.short_name} (in the library): {text}"
    elif tools_topic and library.tools:
        text = f"New, not yet looked at: {text}"
    notes = []
    if row.fit in _FIT_WORDS:
        notes.append(_FIT_WORDS[row.fit])
    if feature:
        notes.append(f"library feature: {feature['name']}, ours: {feature.get('ours')}")
    if row.fit and row.suggestion:
        notes.append(f"idea: {row.suggestion}")
    note = f" [{'; '.join(notes)}]" if notes else ""
    return f"{text}{note} — {row.source_url}"


def to_dict(row: Any) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "topic": row.topic,
        "title": row.title,
        "summary": row.summary,
        "source_url": row.source_url,
        "published_on": row.published_on.isoformat() if row.published_on else None,
        "found_at": row.found_at.isoformat() if row.found_at else None,
        "sent_at": row.sent_at.isoformat() if row.sent_at else None,
        "status": row.status,
        "trust": row.trust,
        "is_feature": row.is_feature,
        "app": row.app,
        "fit": row.fit,
        "suggestion": row.suggestion,
        "worth": row.worth,
        "worth_why": row.worth_why,
        "duplicate_of": str(row.duplicate_of) if row.duplicate_of else None,
        "decided_at": row.decided_at.isoformat() if row.decided_at else None,
        "library_tool": row.library_tool,
        "library_feature": row.library_feature,
    }
