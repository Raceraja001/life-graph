"""Run one step of the site flow (called by services/dev/tasks._run in place of a dispatch).

Every step is a claude_code run in the usual task sandbox, in a folder of its own with no
repository in it: it may write as many files as the design needs, and nothing it writes
lands anywhere but the site's own branch. Normal dev tasks and their gates are untouched.
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import json
import logging
import re
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import delete

from life_graph.config import settings
from life_graph.drivers.base import ContextPacket, DriverResult
from life_graph.drivers.claude_code import ClaudeCodeDriver
from life_graph.drivers.errors import ClaudePausedError
from life_graph.drivers.run_health import park_decision
from life_graph.models.db import AgentTask, DevTaskArtifact, Project
from life_graph.services.dev import model_health
from life_graph.services.dev import product_spec as ps
from life_graph.services.dev.deploy import health
from life_graph.services.dev.site import critic, flow, fonts, prompts, shots, workspace
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from life_graph.models.db import SiteFlow

logger = logging.getLogger(__name__)

BUILD_TOOLS = ["file_read", "file_write", "run_command"]
READ_TOOLS = ["file_read"]
#: A step that fails for another reason than a plan limit runs again this often.
RETRIES = 2
RETRY_MINUTES = 5
_JSON = re.compile(r"```json\s*(\{.*\})\s*```", re.DOTALL)
_HEX = re.compile(r"^#[0-9a-fA-F]{3,8}$")


class StepError(Exception):
    """The step did not work; the message is shown to the owner."""


class RunFailedError(Exception):
    """A Claude run failed; the result says how."""

    def __init__(self, result: DriverResult) -> None:
        super().__init__(result.error or "the run failed")
        self.result = result


def read_json(output: str | None) -> dict[str, Any]:
    match = _JSON.search(output or "")
    data = json.loads(match.group(1) if match else (output or ""))
    if not isinstance(data, dict):
        raise ValueError("the answer is not a JSON object")
    return data


def _words(value: Any, limit: int = 600) -> str:
    return " ".join(str(value or "").split())[:limit]


def read_site(output: str | None) -> dict[str, Any]:
    """The brief's "site" part. Raises ValueError saying what is missing."""
    raw = read_json(output).get("site")
    if not isinstance(raw, dict):
        raise ValueError('the "site" key is missing')
    keys = ("name", "audience", "goal", "distinctive", "voice")
    site: dict[str, Any] = {k: _words(raw.get(k), 1500) for k in keys}
    site["languages"] = [_words(x, 40) for x in raw.get("languages") or []][:4]
    site["pages"] = [
        {"slug": re.sub(r"[^a-z0-9]+", "-", str(p.get("slug")).lower()).strip("-")[:40],
         "title": _words(p.get("title"), 80), "purpose": _words(p.get("purpose"), 300)}
        for p in raw.get("pages") or [] if isinstance(p, dict)
    ][:7]  # fmt: skip
    site["key_page"] = _words(raw.get("key_page"), 40)
    site["admired"] = [
        {"name": _words(a.get("name"), 40), "url": str(a["url"]), "why": _words(a.get("why"), 300)}
        for a in raw.get("admired") or []
        if isinstance(a, dict) and re.fullmatch(r"https://[\w.-]+(/[^\s\"'<>]*)?", str(a.get("url")))
    ][:6]  # fmt: skip
    missing = [k for k, v in site.items() if not v]
    if missing:
        raise ValueError(f'"site" has no {", ".join(missing)}')
    if site["key_page"] not in [p["slug"] for p in site["pages"][1:]]:
        raise ValueError('"key_page" must be the slug of a page other than home')
    return site


def read_directions(output: str | None) -> list[dict[str, Any]]:
    by_id = {str(d["id"]).lower(): d for d in read_json(output)["directions"]}
    out = []
    for i in flow.DESIGNS:
        d = by_id[i]
        keys = ("name", "idea", "first_screen", "layout", "imagery", "motion")
        families = [_words(f["family"], 60) for f in d["fonts"]][:3]
        uses = [_words(f.get("use"), 200) for f in d["fonts"]][:3]
        out.append(
            {
                "id": i,
                **{k: _words(d.get(k), 1500) for k in keys},
                "fonts": [{"family": f, "use": u} for f, u in zip(families, uses, strict=True)],
                "palette": [
                    {"hex": p["hex"], "use": _words(p.get("use"), 120)}
                    for p in d["palette"]
                    if _HEX.match(str(p.get("hex")))
                ][:8],
            }
        )
    if not all(d["name"] and d["idea"] and d["fonts"] and d["palette"] for d in out):
        raise ValueError("every direction needs a name, an idea, fonts and a palette")
    return out


def brief_md(site: dict[str, Any], sentence: str) -> str:
    pages = "\n".join(f"- {p['slug']}: {p['title']}. {p['purpose']}" for p in site["pages"])
    return (
        f"# {site['name']}\n\nThe owner asked for: {sentence}\n\n"
        f"**For:** {site['audience']}\n\n**Goal:** {site['goal']}\n\n"
        f"**Only here:** {site['distinctive']}\n\n**Voice:** {site['voice']}\n\n"
        f"**Languages:** {', '.join(site['languages'])}\n\n"
        f"**Pages** (the goal is reached on {site['key_page']}):\n{pages}\n\n"
        "Text like [[this]] is a fact only the client knows.\n"
    )


class Step:
    """One run of one step: its folder, its Claude calls and what they cost."""

    def __init__(self, site: SiteFlow, task_id: str, repo: str, push: bool, timeout: int) -> None:
        self.site, self.task_id, self.repo, self.push = site, task_id, repo, push
        self.state: dict[str, Any] = site.state
        self.timeout = timeout
        self.name = self.state["todo"][0]
        self.cost, self.seconds = 0.0, 0
        self.tokens = {"input": 0, "output": 0}
        self.changes: dict[str, Any] = {}
        self.then: list[str] = self.state["todo"][1:]
        self.files: list[DevTaskArtifact] = []
        self.metadata: dict[str, Any] = {}
        self.replace: set[str] = set()  # phases whose stored files are replaced

    async def claude(self, work: Path, prompt: str, tools: list[str]) -> str:
        tenant = self.site.tenant_id
        if await model_health.claude_paused(async_session, tenant):
            raise ClaudePausedError("Claude refuses its login; waiting until it works again")
        left = self.site.cap_usd - flow.spent(self.site) - self.cost
        packet = ContextPacket(
            task_id=uuid.UUID(self.task_id),
            tenant_id=tenant,
            task_type=flow.TASK_TYPE,
            instruction=prompt,
            # "node": no Python environment is built for a folder that needs none.
            project_context={"sandbox_toolchain": "node"},
            private=True,
            allowed_tools=tools,
            cli_model=settings.site_flow_model,
            max_cost_usd=max(0.5, left),
            tmp_size="2g",
        )
        result = await ClaudeCodeDriver().dispatch(packet, work, timeout=self.timeout)
        md = result.metadata or {}
        self.cost += float(result.cost_usd or 0)
        self.seconds += int(result.duration_ms or 0) // 1000
        for use in (md.get("model_usage") or {}).values():
            self.tokens["output"] += int(use.get("outputTokens") or 0)
            for key in ("inputTokens", "cacheReadInputTokens", "cacheCreationInputTokens"):
                self.tokens["input"] += int(use.get(key) or 0)
        if await model_health.claude_result(async_session, tenant, result):
            raise ClaudePausedError(f"Claude refused its login: {(result.error or '')[:200]}")
        if not result.success:
            raise RunFailedError(result)
        return result.output

    async def ask(
        self, work: Path, prompt: str, tools: list[str], read: Callable[[str], Any]
    ) -> Any:
        """The answer read by *read*; an unreadable one is asked for once more."""
        output = await self.claude(work, prompt, tools)
        try:
            return read(output)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            again = (
                f"{prompt}\n\nYour previous answer was not accepted: {exc}. Files you wrote are "
                f"still here. Your previous answer:\n{output[:20_000]}\n\nAnswer again, complete."
            )
            output = await self.claude(work, again, tools)
        try:
            return read(output)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise StepError(f"The answer could not be used: {exc}") from exc

    def keep(self, phase: str, name: str, width: int, data: bytes, kind: str = "site_shot") -> None:
        self.files.append(
            DevTaskArtifact(
                tenant_id=self.site.tenant_id, task_id=str(self.site.id), kind=kind, phase=phase,
                route=name[:100], width=width, scheme="light", data=data, size_bytes=len(data),
                content_type="text/html" if kind == "site_html" else "image/jpeg",
                sha256=hashlib.sha256(data).hexdigest(),
            )
        )  # fmt: skip

    def keep_shots(self, phase: str, folder: Path, pages: list[dict[str, Any]]) -> None:
        self.replace.add(phase)
        for page in pages:
            for shot in page["shots"]:
                self.keep(phase, shot, page["width"], (folder / shot).read_bytes())

    async def assignment(self, work: Path) -> None:
        """brief.md, content.md and the admired sites' pictures."""
        (work / "brief.md").write_text(
            brief_md(self.state["brief"], self.site.sentence), encoding="utf-8"
        )
        if self.state.get("content"):
            (work / "content.md").write_text(self.state["content"], encoding="utf-8")
        await self.stored("adm-", work / "admired")

    async def stored(self, phase: str, dest: Path) -> None:
        dest.mkdir(parents=True, exist_ok=True)
        async with async_session() as session:
            for name, data in await flow.pictures(session, self.site, phase):
                (dest / name).write_bytes(data)


async def _brief(step: Step, work: Path) -> None:
    prompt = ps.build_instruction(step.site.name, step.site.sentence, extra=prompts.BRIEF)

    def read(output: str) -> tuple[dict[str, Any], dict[str, Any]]:
        draft, site = ps.parse_answer(output), read_site(output)
        if problems := ps.problems_of(draft):
            raise ValueError(" ".join(problems))
        return ps.finalize(draft, None, 1)[0], site

    content, site = await step.ask(work, prompt, READ_TOOLS, read)
    named = [{"id": f"s{i}", "url": a["url"]} for i, a in enumerate(site["admired"])]
    try:
        pages = await shots.public_sites(named, work / "shots")
    except shots.ShotError as exc:
        raise StepError(f"The admired sites could not be opened: {exc}") from exc
    opened = []
    for i, a in enumerate(site["admired"]):
        mine = [p for p in pages if p["id"] == f"s{i}" and shots.usable(p)]
        if len(mine) == len(shots.WIDTHS) and len(opened) < 3:
            step.keep_shots(f"adm-{len(opened)}", work / "shots", mine)
            opened.append(a)
    if len(opened) < 2:
        raise StepError("Fewer than two of the admired sites could be opened.")
    site.pop("admired")
    step.changes = {"brief": site, "admired": opened, "spec_task_id": step.task_id}
    async with async_session() as session:
        task = await session.get(AgentTask, uuid.UUID(step.task_id), with_for_update=True)
        spec = dict(task.properties[ps.KIND])
        spec.update(state="draft", content=content, next_ac=len(content["criteria"]) + 1)
        task.properties = {**task.properties, ps.KIND: spec}
        await session.commit()
    step.metadata = {"spec": ps.render(content)}  # where the conformance check reads it
    text = f"{brief_md(site, step.site.sentence)}\n{ps.render(content)}\n"
    await workspace.save(
        step.repo, step.site.tenant_id, {"docs/brief.md": text}, "Brief", step.push
    )


async def _content(step: Step, work: Path) -> None:
    await step.assignment(work)
    site = step.state["brief"]

    def read(output: str) -> tuple[str, list[dict[str, str]]]:
        file = work / "content.md"
        if file.is_symlink() or not file.is_file() or file.stat().st_size > 200_000:
            raise ValueError("content.md was not written")
        gaps = [
            {"what": _words(p["what"], 300), "where": _words(p.get("where"), 200)}
            for p in read_json(output)["placeholders"]
        ]
        return file.read_text("utf-8"), gaps

    prompt = prompts.CONTENT.format(
        key_page=site["key_page"], languages=" and ".join(site["languages"])
    )
    text, gaps = await step.ask(work, prompt, ["file_read", "file_write"], read)
    step.changes = {"content": text, "placeholders": gaps}
    listed = "# Facts only the client knows\n\n" + "".join(
        f"- [ ] {g['what']} ({g['where']})\n" for g in gaps
    )
    parts: dict[str, Any] = {"docs/content.md": text, "docs/facts-needed.md": listed}
    await workspace.save(step.repo, step.site.tenant_id, parts, "Words", step.push)


async def _directions(step: Step, work: Path) -> None:
    await step.assignment(work)
    feedback = ""
    if rounds := step.state.get("feedback"):
        old = [f"- {d['name']}: {d['idea']}" for d in step.state.get("directions") or []]
        feedback = (
            "\nThe owner saw earlier designs and asked for three new ones. Their words:\n"
            + "\n".join(f"- {r['text']}" for r in rounds)
            + "\nThe last three, not to be repeated unless they asked for it:\n"
            + "\n".join(old)
            + "\n"
        )
    prompt = prompts.DIRECTIONS.format(
        feedback=feedback, languages=", ".join(step.state["brief"]["languages"])
    )
    step.changes = {
        "directions": await step.ask(work, prompt, READ_TOOLS, read_directions),
        "reviews": [],
        "checks": {},
    }


def _direction_md(state: dict[str, Any], which: str) -> str:
    mine = next(d for d in state["directions"] if d["id"] == which)
    rivals = [f"- {d['name']}: {d['idea']}" for d in state["directions"] if d["id"] != which]
    body = "\n\n".join(
        f"**{k.replace('_', ' ').capitalize()}:** {mine[k]}"
        for k in ("idea", "first_screen", "layout", "imagery", "motion")
    )
    type_ = "\n".join(f"- {f['family']}: {f['use']}" for f in mine["fonts"])
    colours = "\n".join(f"- {p['hex']}: {p['use']}" for p in mine["palette"])
    return (
        f"# {mine['name']}\n\n{body}\n\n**Type:**\n{type_}\n\n**Colours:**\n{colours}\n\n"
        f"You may improve on this, not water it down.\n\n**The rivals:**\n" + "\n".join(rivals)
    )


async def _design(step: Step, work: Path, *, fix: bool = False) -> None:
    which = step.name.partition(":")[2]
    where = f"designs/round-{step.state['round']}/{which}"
    await step.assignment(work)
    (work / "direction.md").write_text(_direction_md(step.state, which), encoding="utf-8")
    page = work / "design"
    prompt = prompts.design()
    if fix:
        async with workspace.checkout(step.repo, step.site.tenant_id) as tree:
            workspace.copy_plain(tree / where, page)
        review = step.state["reviews"][-1]
        said = critic.fixes(review["works"][which], review["too_similar"])
        checks = (step.state.get("checks") or {}).get(which) or []
        if checks:
            said += "\nMeasured problems:\n" + "\n".join(f"- {c}" for c in checks)
        prompt = prompts.fix(said)
    else:
        mine = next(d for d in step.state["directions"] if d["id"] == which)
        missing = await fonts.add([f["family"] for f in mine["fonts"]], page / "fonts")
        if missing:
            prompt += (
                f"\n\nThese families could not be fetched: {', '.join(missing)}. Use the others."
            )
    workspace.add_tools(work, "design")
    await step.claude(work, prompt, BUILD_TOOLS)
    if not (page / "index.html").is_file():
        raise StepError("The run ended without a page.")
    clean = work / "clean"
    workspace.copy_plain(page, clean)
    pages = await shots.own_pages(clean, [{"id": "home", "path": "/"}], work / "shots")
    phase = f"r{step.state['round']}-{which}"
    step.keep_shots(phase, work / "shots", pages)
    step.keep(phase, "home.html", 0, shots.single_file(clean), kind="site_html")
    step.changes = {"checks": {**(step.state.get("checks") or {}), which: shots.problems(pages)}}
    note = f"{'Fix' if fix else 'Design'} {which.upper()}, round {step.state['round']}"
    await workspace.save(step.repo, step.site.tenant_id, {where: clean}, note, step.push)


async def _fix(step: Step, work: Path) -> None:
    await _design(step, work, fix=True)


async def _critique(step: Step, work: Path) -> None:
    """Only the brief and pictures are in the folder, and the run can only read."""
    await step.assignment(work)
    (work / "content.md").unlink(missing_ok=True)
    names = list(flow.DESIGNS)
    for n in names:
        shown = work / "work" / n
        await step.stored(f"r{step.state['round']}-{n}", shown)
        for shot in sorted(shown.iterdir()):
            bar = f"WORK {n} - {shot.stem}"
            (shown / f"{n}-{shot.name}").write_bytes(critic.labelled(shot.read_bytes(), bar))
            shot.unlink()
    prompt = critic.instruction(names, alternatives=True)
    review = await step.ask(work, prompt, READ_TOOLS, lambda out: critic.parse(out, names))
    reviews = [*(step.state.get("reviews") or []), review]
    step.changes = {"reviews": reviews}
    checks = step.state.get("checks") or {}
    weak = [n for n in names if not critic.passes(review["works"][n]) or checks.get(n)]
    if review["too_similar"] and not weak:
        weak = [review["ranking"][-1]]
    if weak and len(reviews) < critic.MAX_REVIEWS:
        step.then = [*(f"fix:{n}" for n in weak), "critique"]


_STEPS = {"brief": _brief, "content": _content, "directions": _directions, "design": _design,
          "fix": _fix, "critique": _critique}  # fmt: skip


async def run(tenant_id: str, task_id: str, info: dict[str, Any], timeout: int) -> DriverResult:
    """Run the step a dev task stands for, save it and queue the next one."""
    async with async_session() as session:
        site = await flow.get(session, tenant_id, info["id"], lock=True)
        if site is None or site.status != flow.WORKING or site.state.get("task_id") != task_id:
            return DriverResult(success=True, output="This step is already done or was replaced.")
        project = await session.get(Project, site.project_id)
        if project is None or project.tenant_id != tenant_id:
            return DriverResult(success=False, error="The site's project is gone.")
        repo, push = project.path, (project.scan_metadata or {}).get("pr_mode") == "github"
        await session.commit()
        await session.refresh(site)
        session.expunge(site)
    step = Step(site, task_id, str(repo), push, timeout)
    try:
        with workspace.folder(tenant_id) as work:
            await _STEPS[step.name.partition(":")[0]](step, work)
    except ClaudePausedError:
        await _failed(step, None)
        raise
    except RunFailedError as exc:
        return await _failed(step, exc.result)
    except (asyncio.CancelledError, GeneratorExit):
        raise
    except Exception as exc:
        logger.warning("Site step %s failed", step.name, exc_info=True)
        return await _failed(step, DriverResult(success=False, error=str(exc)[:500]))
    return await _finished(step)


def _record(step: Step, ok: bool) -> dict[str, Any]:
    return {
        "step": step.name, "task_id": step.task_id, "ok": ok, "cost_usd": round(step.cost, 4),
        "tokens_in": step.tokens["input"], "tokens_out": step.tokens["output"],
        "seconds": step.seconds, "at": datetime.now(UTC).isoformat(),
    }  # fmt: skip


def _result(step: Step, **more: Any) -> DriverResult:
    return DriverResult(
        **{"success": True, "cost_usd": step.cost, "duration_ms": step.seconds * 1000, **more}
    )


async def _finished(step: Step) -> DriverResult:
    appr = None
    async with async_session() as session:
        site = await flow.get(session, step.site.tenant_id, step.site.id, lock=True)
        if site is None:
            return _result(step, success=False, error="The site is gone.")
        flow.put(site, steps=[*site.state["steps"], _record(step, True)])
        if site.state.get("task_id") == step.task_id:  # else paused meanwhile: cost only
            flow.put(site, **step.changes, todo=step.then, tries=0)
            if step.replace:
                await session.execute(
                    delete(DevTaskArtifact).where(
                        DevTaskArtifact.tenant_id == site.tenant_id,
                        DevTaskArtifact.task_id == str(site.id),
                        DevTaskArtifact.phase.in_(step.replace),
                    )
                )
            session.add_all(step.files)
            if step.then:
                await flow.queue_next(session, site)
            else:
                appr = await flow.ask_owner(session, site)
        await session.commit()
        status = site.status
    if appr is not None:
        await health.ask_owner(step.site.tenant_id, appr)
    if status == flow.PAUSED:
        await _say(step, "is paused at its cost limit", "Open it in race-app to go on.")
    if status != flow.WORKING:
        await flow.kick(step.site.tenant_id)
    return _result(step, output=f"{flow.label(step.name)}: done", metadata=step.metadata)


async def _failed(step: Step, result: DriverResult | None) -> DriverResult:
    """Wait for a plan limit, try again soon, or stop and tell the owner."""
    now = datetime.now(UTC)
    md = (result.metadata if result else None) or {}
    park = park_decision(result) if result else None
    capped = md.get("stop") == "error_max_budget_usd"
    error = (result.error if result else "") or "The run failed."
    async with async_session() as session:
        site = await flow.get(session, step.site.tenant_id, step.site.id, lock=True)
        if site is None or site.state.get("task_id") != step.task_id or result is None:
            if site is not None and step.cost:
                flow.put(site, steps=[*site.state["steps"], _record(step, False)])
                await session.commit()
            return _result(step, success=False, error=error)
        if step.cost:
            flow.put(site, steps=[*site.state["steps"], _record(step, False)])
        tries = int(site.state.get("tries") or 0)
        if capped:
            site.status = flow.PAUSED
            flow.put(site, reason=f"It reached its cost limit of ${site.cap_usd:.0f}.")
        elif park is None and tries < RETRIES:
            when = (now + timedelta(minutes=RETRY_MINUTES)).isoformat()
            park = {"resume_at": when, "resets_at": when, "reason": f"trying again ({error[:150]})"}
            flow.put(site, tries=tries + 1)
        elif park is None:
            site.status = flow.STOPPED
            flow.put(site, reason=error[:300])
        await session.commit()
    if park is None:
        what = "is paused at its cost limit" if capped else "stopped"
        await _say(step, what, "Open it in race-app to go on.")
        with contextlib.suppress(Exception):
            await flow.kick(step.site.tenant_id)
    more = {"park": park} if park else {}
    return _result(step, success=False, error=error, metadata={**md, **more})


async def _say(step: Step, what: str, body: str) -> None:
    await health.announce(
        step.site.tenant_id, f"site-{step.site.id.hex[:12]}", f"{step.site.name} {what}", body
    )
