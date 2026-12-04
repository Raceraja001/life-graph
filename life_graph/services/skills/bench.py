"""The paired skills benchmark: schedule, grade, admit, decide.

race-app docs/research/2026-12-02-skills-management/04-decision.md. Ideas
adapted (not code) from Claude Code's ``plugin eval`` (paired arms, 3 runs
each, a cost cap, trigger measured apart from effect), obra/superpowers
(MIT: watch the agent fail without the skill first) and SWE-Skills-Bench
(Golden / Ineffective / Harmful).

**Runs.** One run = one arm (a skill, or ``baseline``) on one task of the fixed
suite (bench_suite.py): an ordinary dev task (``origin: skill_bench``) pinned
to claude_code, started from the task's commit in a fresh worktree, verified
with the suite's chain, never landed (drivers/dispatcher.py). The skill is
mounted by services/skills/mount.py for that run only.

**Caps.** At most ``skills_bench_runs_per_skill_week`` runs per arm and
``skills_bench_runs_week_cap`` in all per ISO week. One run at a time, queued
only when no other dev task of the tenant is waiting (low priority: the queue
is oldest-first, so nothing ever waits behind a benchmark run), never inside
the night-shift hours nor while a night-shift task is still open.

**Grades** (deterministic only, from what the run left behind): ui_geometry new
findings and findings fixed, ``check:contrast``, ``check:label-in-name``, the
tests, the task's own diff check, diff size and rounds; cost is recorded
beside them, and whether Claude Code's run log shows the skill being used.

**Admission.** An acknowledged skill enters ``trial`` only when a baseline run
failed on a task in an area the skill claims; when the baseline has passed
every such task, the skill is retired ("nothing to fix").

**Decision** (after 3 paired runs on every suite task, harm judged earlier):
Golden (better on a grader, worse on none, cost < +25%) -> ``active``;
Ineffective -> ``retired``; Harmful (worse on any grader) -> ``retired`` at once;
never used in 6+ runs -> ``retired`` with its token cost. An owner override is
never changed. Each change sends a notice and shows in the morning report.
"""

from __future__ import annotations

import logging
import re
import statistics
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select

from life_graph.config import settings
from life_graph.models.db import AgentRunStep, AgentTask, VerificationRun
from life_graph.models.dev_outcomes import DevOutcomeLog
from life_graph.models.skills import SkillBenchRun, SkillCatalogEntry
from life_graph.runtime import get_notification_engine, get_project_registry
from life_graph.services.dev import kept_diff
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.skills import bench_suite, catalog
from life_graph.services.skills.bench_suite import BY_KEY, SUITE, BenchTask

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

logger = logging.getLogger(__name__)

BASELINE = "baseline"
ORIGIN = "skill_bench"
DRIVER = "claude_code"
PERSONA = "code-fixer"
RUNS_PER_TASK = 3
NEVER_USED_AFTER = 6
GOLDEN_COST_RATIO = 1.25
DECIDED_BY = "system: skills decision rule"
#: grades["v"]: 2 = the checks judged against the base commit (graders.py). Runs graded
#: earlier (the first live run, 2026-12-02) counted base-commit problems as failures and
#: are left out of every comparison and of the 3-runs-per-task count.
GRADES_VERSION = 2
_OPEN = ("queued", "running", "parked")

#: grader -> (kind, direction). kind "rate": share of runs where it passed;
#: "mean": average value. direction +1 = higher is better, -1 = lower is better.
GRADERS: dict[str, tuple[str, int]] = {
    "solved": ("rate", 1),
    "ui_new": ("mean", -1),
    "ui_fixed": ("mean", 1),
    "contrast": ("rate", 1),
    "label_in_name": ("rate", 1),
    "tests": ("rate", 1),
    "check": ("rate", 1),
    "diff_lines": ("mean", -1),
    "rounds": ("mean", -1),
}


def week_of(now: datetime) -> str:
    iso = now.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


def in_night_hours(now: datetime) -> bool:
    start, end = settings.skills_bench_night_start_hour, settings.skills_bench_night_end_hour
    h = now.astimezone(UTC).hour
    return start <= h < end if start <= end else (h >= start or h < end)


# ── Grading (pure) ────────────────────────────────────────────


def diff_stats(diff: str) -> tuple[int, dict[str, list[str]]]:
    """(changed lines, {file: [+/- lines]}) of a unified diff."""
    lines = 0
    by_file: dict[str, list[str]] = {}
    current = ""
    for line in (diff or "").splitlines():
        if line.startswith("+++ "):
            current = line[4:].removeprefix("b/").strip()
            by_file.setdefault(current, [])
            continue
        if line.startswith("--- "):
            if line[4:].strip() != "/dev/null":
                current = line[4:].removeprefix("a/").strip()
            continue
        if line[:1] in "+-" and not line.startswith(("+++", "---")):
            lines += 1
            by_file.setdefault(current, []).append(line)
    return lines, by_file


def check_passes(task: BenchTask, diff: str) -> bool | None:
    """The task's diff check: added minus removed matching lines under its paths > 0."""
    if task.check is None:
        return None
    pattern = re.compile(task.check.pattern)
    _, by_file = diff_stats(diff)
    score = 0
    for path, lines in by_file.items():
        if not path.startswith(task.check.paths):
            continue
        for line in lines:
            if pattern.search(line[1:]):
                score += 1 if line[0] == "+" else -1
    return score > 0


def _verifier(results: list[dict], name: str) -> dict | None:
    for r in results:
        if r.get("verifier") == name:
            return r
    return None


def _passed(r: dict | None) -> bool | None:
    if r is None or r.get("inconclusive"):
        return None
    return bool(r.get("passed"))


def _ui_new(r: dict | None) -> int:
    if r is None or r.get("inconclusive") or r.get("passed"):
        return 0
    text = str((r.get("evidence") or {}).get("findings") or "")
    return max(1, sum(1 for line in text.splitlines() if line.startswith("- ")))


def grade(
    task: BenchTask, results: list[dict], diff: str, *, rounds: int, cost: float
) -> tuple[dict[str, Any], bool]:
    """(grades, passed) for one run from its last verification results and kept diff."""
    lines, _ = diff_stats(diff)
    geo = _verifier(results, "ui_geometry")
    grades: dict[str, Any] = {
        "ui_new": _ui_new(geo),
        "ui_fixed": int(((geo or {}).get("evidence") or {}).get("fixed_since_base") or 0),
        "contrast": _passed(_verifier(results, "check_contrast")),
        "label_in_name": _passed(_verifier(results, "check_label_in_name")),
        "tests": _passed(
            _verifier(results, "tests_no_new_failures") or _verifier(results, "tests_pass")
        ),
        "check": check_passes(task, diff),
        "diff_lines": lines,
        "rounds": rounds,
        "cost_usd": round(float(cost or 0.0), 4),
        # A run queued before the base-relative checks existed carries the old chain.
        "v": GRADES_VERSION if _verifier(results, "tests_no_new_failures") else 1,
    }
    if task.expect == "noop":
        solved = lines == 0 and grades["ui_new"] == 0
    else:
        solved = (
            lines > 0
            and grades["ui_new"] == 0
            and (grades["ui_fixed"] > 0 if task.measured else True)
            and all(grades[g] is not False for g in ("contrast", "label_in_name", "tests", "check"))
        )
    grades["solved"] = solved
    return grades, solved


def skill_used(steps: list[tuple[str | None, str]], name: str) -> bool:
    """Whether Claude Code's run log shows *name* used: its Skill tool called with
    that skill, or a file of the mounted folder read."""
    folder = f"/skills/{name}/"
    for tool, content in steps:
        text = content or ""
        if tool == "Skill" and re.search(rf"[\"':/\s]{re.escape(name)}[\"'\s,}}]", f" {text} "):
            return True
        if tool in ("Read", "Grep", "Glob", "Bash") and folder in text:
            return True
    return False


# ── Comparison and classification (pure) ──────────────────────


def _value(run: dict, grader: str) -> float | None:
    v = run.get(grader)
    if v is None:
        return None
    return float(v) if not isinstance(v, bool) else (1.0 if v else 0.0)


def aggregate(runs: list[dict]) -> dict[str, dict[str, Any]]:
    """{grader: {"value", "n"}} over graded runs (each run's grades dict)."""
    out: dict[str, dict[str, Any]] = {}
    for grader in [*GRADERS, "cost_usd"]:
        vals = [v for v in (_value(r, grader) for r in runs) if v is not None]
        out[grader] = {
            "value": round(statistics.fmean(vals), 4) if vals else None,
            "n": len(vals),
        }
    return out


def _margin(grader: str, base: float) -> float:
    kind, _ = GRADERS[grader]
    if kind == "rate":
        return 0.1
    if grader == "diff_lines":
        return max(20.0, 0.5 * base)
    if grader == "ui_fixed":
        return max(0.5, 0.1 * base)
    return 0.34 if grader == "rounds" else 0.5


def compare(skill: dict[str, dict], base: dict[str, dict]) -> dict[str, str]:
    """{grader: better | worse | same | n/a}, skill arm vs baseline."""
    verdict: dict[str, str] = {}
    for grader, (_, direction) in GRADERS.items():
        s, b = skill.get(grader, {}).get("value"), base.get(grader, {}).get("value")
        if s is None or b is None:
            verdict[grader] = "n/a"
            continue
        delta = (s - b) * direction
        m = _margin(grader, abs(b))
        verdict[grader] = "better" if delta >= m else "worse" if delta <= -m else "same"
    return verdict


def classify(verdict: dict[str, str], cost_ratio: float | None) -> str:
    """Golden / Ineffective / Harmful (SWE-Skills-Bench's classes, our thresholds)."""
    if any(v == "worse" for v in verdict.values()):
        return "harmful"
    if any(v == "better" for v in verdict.values()) and (
        cost_ratio is None or cost_ratio < GOLDEN_COST_RATIO
    ):
        return "golden"
    return "ineffective"


def summarize(
    name: str, runs: list[dict], baseline: list[dict], *, size_bytes: int = 0
) -> dict[str, Any]:
    """The benchmark summary for one skill: per grader, the paired tasks, the class.

    *runs* / *baseline*: graded runs as ``{"task_key", "grades", "skill_used"}``.
    Only tasks with runs in both arms are compared (paired).
    """
    by_task_s: dict[str, list[dict]] = {}
    by_task_b: dict[str, list[dict]] = {}
    for r in runs:
        by_task_s.setdefault(r["task_key"], []).append(r["grades"])
    for r in baseline:
        by_task_b.setdefault(r["task_key"], []).append(r["grades"])
    paired = sorted(k for k in by_task_s if k in by_task_b)
    s_runs = [g for k in paired for g in by_task_s[k]]
    b_runs = [g for k in paired for g in by_task_b[k]]
    s_agg, b_agg = aggregate(s_runs), aggregate(b_runs)
    verdict = compare(s_agg, b_agg)
    s_cost, b_cost = s_agg["cost_usd"]["value"], b_agg["cost_usd"]["value"]
    cost_ratio = round(s_cost / b_cost, 3) if s_cost is not None and b_cost else None
    used = [r.get("skill_used") for r in runs if r.get("skill_used") is not None]
    complete = all(
        len(by_task_s.get(t.key, [])) >= RUNS_PER_TASK
        and len(by_task_b.get(t.key, [])) >= RUNS_PER_TASK
        for t in SUITE
    )
    full_pairs = sum(
        1
        for k in paired
        if len(by_task_s[k]) >= RUNS_PER_TASK and len(by_task_b[k]) >= RUNS_PER_TASK
    )
    return {
        "skill": name,
        "graders": {
            g: {
                "skill": s_agg[g]["value"],
                "baseline": b_agg[g]["value"],
                "n": s_agg[g]["n"],
                "n_baseline": b_agg[g]["n"],
                "verdict": verdict.get(g, "n/a"),
            }
            for g in GRADERS
        },
        "cost": {"skill": s_cost, "baseline": b_cost, "ratio": cost_ratio},
        "class": classify(verdict, cost_ratio) if paired else None,
        "complete": complete,
        "paired_tasks": len(paired),
        "full_pairs": full_pairs,
        "runs": len(runs),
        "used": {"runs": len(used), "used": sum(1 for u in used if u)},
        # Context cost when loaded: ~4 bytes a token (description + body).
        "token_cost_est": round(size_bytes / 4),
    }


def admission(claims: list[str], baseline: list[dict]) -> tuple[str, str]:
    """("admit" | "reject" | "wait", reason) from the baseline runs graded so far."""
    tasks = bench_suite.tasks_in(claims)
    if not tasks:
        return "reject", "it claims no area the benchmark covers"
    failed = sorted({r["task_key"] for r in baseline if r["task_key"] in {t.key for t in tasks}
                     and not r["grades"].get("solved")})  # fmt: skip
    if failed:
        return "admit", f"the baseline failed {', '.join(failed)} in its claimed area"
    covered = {r["task_key"] for r in baseline}
    missing = [t.key for t in tasks if t.key not in covered]
    if missing:
        return "wait", f"waiting for baseline runs on {', '.join(missing)}"
    return "reject", "the baseline already passes every task in its claimed area"


def decision(entry_status: str, summary: dict[str, Any]) -> tuple[str, str] | None:
    """(new status, reason) for a trial skill, or None (keep collecting)."""
    if entry_status != catalog.TRIAL:
        return None
    used = summary["used"]
    if used["runs"] >= NEVER_USED_AFTER and used["used"] == 0:
        return catalog.RETIRED, (
            f"never used in {used['runs']} runs (Claude Code's run log); "
            f"~{summary['token_cost_est']} tokens of context when loaded"
        )
    cls = summary.get("class")
    worse = [g for g, v in summary["graders"].items() if v["verdict"] == "worse"]
    if cls == "harmful" and summary["full_pairs"] >= 3:
        return catalog.RETIRED, f"Harmful: worse than the baseline on {', '.join(worse)}"
    if not summary["complete"]:
        return None
    if cls == "golden":
        better = [g for g, v in summary["graders"].items() if v["verdict"] == "better"]
        ratio = summary["cost"]["ratio"]
        return catalog.ACTIVE, (
            f"Golden: better on {', '.join(better)}, worse on none, cost x{ratio}"
        )
    if cls == "harmful":
        return catalog.RETIRED, f"Harmful: worse than the baseline on {', '.join(worse)}"
    ratio = summary["cost"]["ratio"]
    why = "no grader better than the baseline"
    if (
        ratio is not None
        and ratio >= GOLDEN_COST_RATIO
        and any(v["verdict"] == "better" for v in summary["graders"].values())
    ):
        why = f"better, but cost x{ratio} (cap x{GOLDEN_COST_RATIO})"
    return catalog.RETIRED, f"Ineffective: {why}"


# ── Database: collect, decide, schedule ───────────────────────


async def _graded(session: AsyncSession, tenant_id: str, arm: str) -> list[dict]:
    rows = (
        await session.execute(
            select(SkillBenchRun).where(
                SkillBenchRun.tenant_id == tenant_id,
                SkillBenchRun.arm == arm,
                SkillBenchRun.status == "done",
            )
        )
    ).scalars()
    return [
        {"task_key": r.task_key, "grades": dict(r.grades or {}), "skill_used": r.skill_used}
        for r in rows
        if r.task_key in BY_KEY and (r.grades or {}).get("v") == GRADES_VERSION
    ]


async def _steps(session: AsyncSession, tenant_id: str, task_id: str) -> list[tuple]:
    rows = await session.execute(
        select(AgentRunStep.tool, AgentRunStep.content).where(
            AgentRunStep.tenant_id == tenant_id,
            AgentRunStep.task_id == uuid.UUID(task_id),
            AgentRunStep.kind == "tool_call",
        )
    )
    return [(t, c) for t, c in rows.all()]


async def _last_verification(session: AsyncSession, tenant_id: str, task_id: str) -> list[dict]:
    row = (
        await session.execute(
            select(VerificationRun)
            .where(
                VerificationRun.tenant_id == tenant_id,
                VerificationRun.task_id == uuid.UUID(task_id),
            )
            .order_by(VerificationRun.attempt.desc(), VerificationRun.created_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    return list(row.results or []) if row is not None else []


async def collect(session: AsyncSession, tenant_id: str) -> list[SkillBenchRun]:
    """Grade every queued run whose dev task finished. Returns the runs graded."""
    pending = (
        (
            await session.execute(
                select(SkillBenchRun).where(
                    SkillBenchRun.tenant_id == tenant_id, SkillBenchRun.status == "queued"
                )
            )
        )
        .scalars()
        .all()
    )
    graded: list[SkillBenchRun] = []
    for run in pending:
        if not run.task_id:
            continue
        task = await session.get(AgentTask, uuid.UUID(run.task_id))
        if task is None:
            run.status, run.error = "failed", "its dev task is gone"
            continue
        if task.status in _OPEN:
            continue
        bench_task = BY_KEY.get(run.task_key)
        results = await _last_verification(session, tenant_id, run.task_id)
        kept = await kept_diff.kept(session, tenant_id, run.task_id, max_chars=400_000)
        diff = (kept or {}).get("diff") or ""
        no_changes = ((task.result or {}).get("metadata") or {}).get("outcome") == "no_changes"
        if task.status == "cancelled" or bench_task is None:
            run.status, run.error = "cancelled", f"task {task.status}"
        elif not results and not diff and not no_changes and task.status == "failed":
            # The run itself broke (sandbox, login, timeout): nothing to grade.
            run.status, run.error = "failed", str(task.error or "run failed")[:300]
        else:
            rounds = (
                await session.execute(
                    select(func.max(DevOutcomeLog.rounds_used)).where(
                        DevOutcomeLog.tenant_id == tenant_id, DevOutcomeLog.task_id == run.task_id
                    )
                )
            ).scalar() or 0
            cost = float((task.result or {}).get("cost_usd") or 0.0)
            grades, passed = grade(bench_task, results, diff, rounds=int(rounds), cost=cost)
            run.grades, run.passed = grades, passed
            run.cost_usd, run.rounds, run.diff_lines = cost, int(rounds), grades["diff_lines"]
            if run.arm != BASELINE:
                run.skill_used = skill_used(await _steps(session, tenant_id, run.task_id), run.arm)
            run.status = "done"
        run.finished_at = datetime.now(UTC)
        graded.append(run)
    return graded


async def decide_all(session: AsyncSession, tenant_id: str) -> list[dict]:
    """Admission tests and the decision rule for every skill; returns the changes."""
    baseline = await _graded(session, tenant_id, BASELINE)
    changes: list[dict] = []
    for entry in await catalog.list_entries(session, tenant_id):
        runs = await _graded(session, tenant_id, entry.name)
        summary = summarize(entry.name, runs, baseline, size_bytes=entry.size_bytes)
        summary["at"] = datetime.now(UTC).isoformat()
        acked = entry.acknowledged_digest == entry.digest
        if entry.status == catalog.QUARANTINE and acked:
            verdict, why = admission(list(entry.claims or []), baseline)
            summary["admission"] = {"verdict": verdict, "reason": why}
            if not entry.override:
                if verdict == "admit":
                    catalog.record(entry, catalog.TRIAL, f"admitted: {why}", DECIDED_BY)
                    changes.append({"skill": entry.name, "to": catalog.TRIAL, "reason": why})
                elif verdict == "reject":
                    catalog.record(entry, catalog.RETIRED, f"not admitted: {why}", DECIDED_BY)
                    changes.append({"skill": entry.name, "to": catalog.RETIRED, "reason": why})
        elif entry.status == catalog.TRIAL and not entry.override:
            new = decision(entry.status, summary)
            if new is not None:
                catalog.record(entry, new[0], new[1], DECIDED_BY)
                changes.append({"skill": entry.name, "to": new[0], "reason": new[1]})
        else:
            summary["admission"] = (entry.bench or {}).get("admission")
        entry.bench = summary
    return changes


async def _night_shift_open(session: AsyncSession, tenant_id: str) -> bool:
    n = (
        await session.execute(
            select(func.count()).where(
                AgentTask.tenant_id == tenant_id,
                AgentTask.status.in_(_OPEN),
                AgentTask.properties["origin"].astext == "nightly",
            )
        )
    ).scalar()
    return bool(n)


def _waiting_filter(tenant_id: str) -> tuple:
    """The WHERE clause of :func:`_others_waiting` (kept apart so it can be tested)."""
    return (
        AgentTask.tenant_id == tenant_id,
        AgentTask.properties["kind"].astext == "dev_task",
        (AgentTask.status == "queued")
        | (AgentTask.status.in_(_OPEN) & (AgentTask.properties["origin"].astext == ORIGIN)),
    )


async def _others_waiting(session: AsyncSession, tenant_id: str) -> bool:
    """Any dev task of the tenant queued, or a benchmark run still open.

    A parked task (waiting for the owner or a plan limit) does not count: it may
    wait for days and is not ahead of anything in the runner's queue.
    """
    n = (await session.execute(select(func.count()).where(*_waiting_filter(tenant_id)))).scalar()
    return bool(n)


def next_run(
    arms: list[str], counts_week: dict[str, int], total_week: int, done: dict[tuple, int]
) -> tuple[str, BenchTask] | None:
    """The (arm, task) to queue next, or None under the caps. Pure.

    *done* counts graded-or-queued runs per (arm, task key) over all weeks. The
    baseline goes first until it ran every task once (the admission test needs
    it), then the arm with the fewest runs this week takes the task it has run
    least, among tasks still short of 3 runs.
    """
    if total_week >= settings.skills_bench_runs_week_cap:
        return None
    cap = settings.skills_bench_runs_per_skill_week
    order = sorted(
        arms, key=lambda a: (a != BASELINE or min_runs(done, a) > 0, counts_week.get(a, 0))
    )
    for arm in order:
        if counts_week.get(arm, 0) >= cap:
            continue
        short = [t for t in SUITE if done.get((arm, t.key), 0) < RUNS_PER_TASK]
        if short:
            task = min(short, key=lambda t: (done.get((arm, t.key), 0), SUITE.index(t)))
            return arm, task
    return None


def min_runs(done: dict[tuple, int], arm: str) -> int:
    return min(done.get((arm, t.key), 0) for t in SUITE)


async def _project(tenant_id: str) -> dict | None:
    projects, _ = await get_project_registry().list_all(tenant_id)
    for p in projects:
        if p.get("name") == settings.skills_bench_project:
            return p
    return None


async def schedule(
    session_factory: async_sessionmaker[AsyncSession], tenant_id: str, now: datetime
) -> dict | None:
    """Queue at most one benchmark run now, within the caps. Returns what was queued."""
    week = week_of(now)
    async with session_factory() as session:
        if in_night_hours(now) or await _night_shift_open(session, tenant_id):
            return None
        if await _others_waiting(session, tenant_id):
            return None
        entries = await catalog.list_entries(session, tenant_id)
        arms = [BASELINE] + [
            e.name
            for e in entries
            if e.status == catalog.TRIAL and catalog.mountable_now(e) and not e.override
        ]
        rows = (
            await session.execute(
                select(SkillBenchRun.arm, SkillBenchRun.task_key, SkillBenchRun.grades).where(
                    SkillBenchRun.tenant_id == tenant_id,
                    SkillBenchRun.status.in_(("queued", "done")),
                )
            )
        ).all()
        rows = [r for r in rows if not r.grades or (r.grades or {}).get("v") == GRADES_VERSION]
        week_rows = (
            await session.execute(
                select(SkillBenchRun.arm, func.count())
                .where(SkillBenchRun.tenant_id == tenant_id, SkillBenchRun.week == week)
                .group_by(SkillBenchRun.arm)
            )
        ).all()
    done: dict[tuple, int] = {}
    for arm, key, _g in rows:
        done[(arm, key)] = done.get((arm, key), 0) + 1
    counts_week = {a: int(n) for a, n in week_rows}
    pick = next_run(arms, counts_week, sum(counts_week.values()), done)
    if pick is None:
        return None
    arm, task = pick
    project = await _project(tenant_id)
    if project is None:
        logger.warning("Skills bench: project %r not registered", settings.skills_bench_project)
        return None
    digest = next((e.digest for e in entries if e.name == arm), "")
    run_id = uuid.uuid4()
    bench = {
        "run_id": str(run_id),
        "arm": arm,
        "digest": digest,
        "task_key": task.key,
        "base_commit": task.base_commit,
    }
    async with session_factory() as session:
        session.add(
            SkillBenchRun(
                id=run_id, tenant_id=tenant_id, week=week, arm=arm, arm_digest=digest,
                task_key=task.key, base_commit=task.base_commit, status="queued",
            )
        )  # fmt: skip
        await session.commit()
    created = await dev_tasks.create_dev_task(
        session_factory,
        tenant_id,
        instruction=task.instruction,
        project=project,
        persona_name=PERSONA,
        task_type="code_change",
        start=False,
        verify_chain=list(bench_suite.VERIFY_CHAIN),
        timeout_seconds=settings.skills_bench_timeout_seconds,
        dedupe_scope=f"{ORIGIN}:{run_id}",
        properties={
            "origin": ORIGIN,
            "skill_bench": bench,
            "driver_pin": DRIVER,
            "mockup_first": False,
        },
    )
    async with session_factory() as session:
        row = await session.get(SkillBenchRun, run_id)
        if row is not None:
            row.task_id = str(created["id"])
            await session.commit()
    logger.info("Skills bench: queued %s on %s (task %s)", arm, task.key, created["id"])
    return {"arm": arm, "task_key": task.key, "task_id": str(created["id"]), "week": week}


async def _notify(tenant_id: str, changes: list[dict]) -> None:
    for c in changes:
        try:
            await get_notification_engine().create(
                tenant_id,
                f"Skill {c['skill']}: {c['to']}",
                body=f"{c['reason']}. Override it on race-app's Skills card (owner).",
                priority="info",
                source_type="skill_catalog",
                metadata={"skill": c["skill"], "status": c["to"]},
            )
        except Exception:  # noqa: BLE001 -- a notice never stops the benchmark
            logger.warning("Skills bench: notice for %s failed", c["skill"], exc_info=True)


#: Who closes a graded run's dev task (properties.dismissed.by).
CLOSED_BY = "system: skills benchmark"
CLOSE_NOTE = "skills benchmark run graded; its grades are in the skills catalog"
#: Graded runs whose dev task is still open are looked for this far back.
CLOSE_WINDOW = timedelta(days=30)
_CLOSABLE = ("failed", "completed")


async def close_graded(
    session_factory: async_sessionmaker[AsyncSession], tenant_id: str
) -> list[str]:
    """Dismiss the dev task of every graded run that is still open for review.

    A benchmark run is never landed and nobody reviews it (its grades stay on
    its ``skill_bench_runs`` row, i.e. in the catalog), but a failed one showed as
    ``needs_review`` "checks failed twice" in the owner's lists (2026-12-04).
    No outcome-log decision is written. Returns the task ids closed.
    """
    since = datetime.now(UTC) - CLOSE_WINDOW
    async with session_factory() as session:
        ids = [
            str(t)
            for t in (
                await session.execute(
                    select(SkillBenchRun.task_id).where(
                        SkillBenchRun.tenant_id == tenant_id,
                        SkillBenchRun.status.in_(("done", "failed", "cancelled")),
                        SkillBenchRun.task_id.isnot(None),
                        SkillBenchRun.created_at >= since,
                    )
                )
            )
            .scalars()
            .all()
        ]
        pks = []
        for raw in ids:
            try:
                pks.append(uuid.UUID(raw))
            except ValueError:
                continue
        rows = (
            (
                await session.execute(
                    select(AgentTask.id, AgentTask.status, AgentTask.properties).where(
                        AgentTask.tenant_id == tenant_id,
                        AgentTask.id.in_(pks),
                        AgentTask.status.in_(_CLOSABLE),
                    )
                )
            ).all()
            if pks
            else []
        )
    closed: list[str] = []
    for task_id, _status, props in rows:
        props = props or {}
        if props.get("dismissed") or props.get("origin") != ORIGIN:
            continue
        try:
            state = await dev_tasks.dismiss_task(
                session_factory, tenant_id, str(task_id), by=CLOSED_BY, note=CLOSE_NOTE,
                decided_by="delegate", log_decision=False,
            )  # fmt: skip
        except Exception:  # noqa: BLE001 - the next tick tries again
            logger.warning("Could not close benchmark task %s", task_id, exc_info=True)
            continue
        if state and state.get("dismissed"):
            closed.append(str(task_id))
    if closed:
        logger.info("Skills benchmark: closed %d graded run task(s)", len(closed))
    return closed


async def tick(session_factory: async_sessionmaker[AsyncSession], tenant_id: str) -> dict:
    """One pass: grade finished runs, close their tasks, apply admission and
    decisions, queue the next run."""
    now = datetime.now(UTC)
    async with session_factory() as session:
        graded = await collect(session, tenant_id)
        changes = await decide_all(session, tenant_id)
        await session.commit()
    await close_graded(session_factory, tenant_id)
    if changes:
        await _notify(tenant_id, changes)
    queued = None
    if settings.skills_bench_enabled:
        queued = await schedule(session_factory, tenant_id, now)
    return {"graded": len(graded), "changes": changes, "queued": queued}


async def week_status(session: AsyncSession, tenant_id: str, now: datetime) -> dict[str, Any]:
    """This week's runs per arm against the caps, and what is still open."""
    week = week_of(now)
    rows = (
        await session.execute(
            select(SkillBenchRun.arm, SkillBenchRun.status, func.count())
            .where(SkillBenchRun.tenant_id == tenant_id, SkillBenchRun.week == week)
            .group_by(SkillBenchRun.arm, SkillBenchRun.status)
        )
    ).all()
    arms: dict[str, dict[str, int]] = {}
    for arm, status, n in rows:
        arms.setdefault(arm, {})[status] = int(n)
    return {
        "week": week,
        "per_arm_cap": settings.skills_bench_runs_per_skill_week,
        "week_cap": settings.skills_bench_runs_week_cap,
        "runs": sum(sum(v.values()) for v in arms.values()),
        "arms": arms,
        "night_hours_utc": [
            settings.skills_bench_night_start_hour,
            settings.skills_bench_night_end_hour,
        ],
        "enabled": settings.skills_bench_enabled,
    }


async def recent_changes(
    session: AsyncSession, tenant_id: str, since: datetime
) -> list[dict[str, str]]:
    """Status changes the decision rule (or the owner) made since *since*: the
    morning report's line."""
    out: list[dict[str, str]] = []
    rows = (
        await session.execute(
            select(SkillCatalogEntry).where(SkillCatalogEntry.tenant_id == tenant_id)
        )
    ).scalars()
    for entry in rows:
        for h in entry.history or []:
            try:
                at = datetime.fromisoformat(h.get("at"))
            except (TypeError, ValueError):
                continue
            if at >= since and h.get("from") != h.get("to"):
                out.append({"skill": entry.name, "to": h.get("to"), "reason": h.get("reason", "")})
    return out


async def waiting_acks(session: AsyncSession, tenant_id: str) -> list[str]:
    return [
        e.name
        for e in await catalog.list_entries(session, tenant_id)
        if e.status == catalog.QUARANTINE and e.acknowledged_digest != e.digest
    ]


def since_yesterday(now: datetime) -> datetime:
    return now - timedelta(days=1)
