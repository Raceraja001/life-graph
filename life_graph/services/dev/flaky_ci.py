"""Evidence-backed flaky-CI rerun: re-run only a failed job whose log says "infrastructure".

A failed check used to cost a coding round (``pr_watch`` turns it into a
``continue_task``), a revert PR (the post-merge check) or a stuck merge (the
auto-merge sweep), even when the job died on the npm registry or a Postgres
restart and the code was fine. Twice on 2026-11-29 such jobs were re-run by
hand. Now, before any of those, each failed job is checked here:

* its log tail (the last :data:`LOG_TAIL_BYTES`) must match one of the
  **known-flaky patterns** below, or the check is a GitHub stale status
  (conclusion ``STALE``, or the same check also reported a success on the same
  head). The matched line, clipped to :data:`EVIDENCE_CHARS`, is the evidence;
* at most :data:`MAX_RETRIES_PER_HEAD` reruns per head commit (the PR head,
  or the merge commit for the post-merge check); the count starts again when
  the head moves;
* only that job is re-run (``POST /actions/jobs/{id}/rerun``), nothing else;
* every rerun is recorded with its evidence: on the task
  (``properties.flaky_ci_reruns`` and a ``ci_rerun`` task event) and on the
  task's outcome-log row (``properties.flaky_ci_reruns``), plus on the PR
  watch / approval that triggered it (``flaky_ci`` ledger).

An unknown failure is never re-run, and a fourth flaky failure on the same
head falls back to what happened before this existed. No model is called.

Ported from langchain-ai/open-swe@5da7243b (MIT) -- openswe/baby_sit.py:
``MAX_RETRIES_PER_HEAD = 3``, the retry count that resets when the PR head
moves, refusing past the limit, and the evidence clipped to 500 characters
(``record_retry``). Adapted: the agent there records its own flakiness
evidence; here the evidence is a fixed pattern list matched against the job's
own log, the ledger is a JSON dict on our own rows, and only the one failed
job is re-run through ``gh``. Licence: THIRD_PARTY_NOTICES.md.
"""

from __future__ import annotations

import logging
import re
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Protocol

from life_graph.autonomy.kill_switch import autonomy_stopped
from life_graph.config import settings
from life_graph.models.db import AgentTask
from life_graph.services.dev import github_pr, outcome_log, task_events
from life_graph.services.dev.pr_feedback_signals import parse_pr_url

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

MAX_RETRIES_PER_HEAD = 3
EVIDENCE_CHARS = 500
LOG_TAIL_BYTES = 64 * 1024
MAX_RECORDED = 20
STALE = "github_stale_status"


@dataclass(frozen=True)
class FlakyPattern:
    """One known-flaky failure: a name for the record and the log line that proves it."""

    name: str
    regex: re.Pattern[str]


def _p(name: str, *alternatives: str) -> FlakyPattern:
    return FlakyPattern(name, re.compile("|".join(alternatives), re.IGNORECASE))


#: Infrastructure failures only: none of these can be caused by the change under test.
PATTERNS: tuple[FlakyPattern, ...] = (
    _p(
        "npm_registry",
        # npm / yarn / pnpm / bun fetching from the registry: a 404 for a
        # package that exists, or the connection timing out.
        r"npm (?:ERR!|error) (?:code )?E?404\b.*registry",
        r"npm (?:ERR!|error) 404 Not Found\s*-\s*GET https?://registry\.",
        r"npm (?:ERR!|error) (?:code|errno) ETIMEDOUT",
        r"ERR_PNPM_FETCH_404",
        r"ERR_PNPM_META_FETCH_FAIL",
        r"request to https?://registry\.(?:npmjs\.org|yarnpkg\.com)\S* failed, reason: "
        r"(?:connect )?ETIMEDOUT",
        r"\bGET https?://registry\.(?:npmjs\.org|yarnpkg\.com)/\S+ - (?:404|5\d\d)\b",
        r"error An unexpected error occurred: \"https?://registry\.yarnpkg\.com\S*: "
        r"(?:ETIMEDOUT|Request failed \"404)",
    ),
    _p(
        "postgres_shutdown",
        # The service container restarted under the integration tests.
        r"terminating connection due to administrator command",
        r"the database system is shutting down",
        r"the database system is starting up",
    ),
    _p(
        STALE,
        r"This check run is stale",
        r"status (?:is|was) stale",
    ),
    _p(
        "runner_network_tls",
        r"TLS handshake timeout",
        r"net/http: TLS handshake timeout",
        r"SSL: [^\n]*handshake operation timed out",
        r"_ssl\.c:\d+: The handshake operation timed out",
        r"gnutls_handshake\(\) failed",
        r"OpenSSL SSL_connect: SSL_ERROR_SYSCALL",
        r"Failed to connect to [\w.-]+ port 443[^\n]*(?:timed out|Timeout)",
    ),
)


@dataclass(frozen=True)
class FlakyMatch:
    """Which known-flaky pattern a log matched, and the line that proves it."""

    pattern: str
    evidence: str


def clip(text: str, n: int = EVIDENCE_CHARS) -> str:
    """One line of evidence, whitespace collapsed, at most *n* characters."""
    flat = " ".join((text or "").split())
    return flat if len(flat) <= n else flat[: n - 1] + "…"


def match_flaky(log_text: str | None) -> FlakyMatch | None:
    """The first known-flaky pattern in the log's tail, with its evidence; else None."""
    if not log_text:
        return None
    tail = log_text[-LOG_TAIL_BYTES:]
    for pattern in PATTERNS:
        m = pattern.regex.search(tail)
        if m is None:
            continue
        start = tail.rfind("\n", 0, m.start()) + 1
        end = tail.find("\n", m.end())
        line = tail[start : end if end != -1 else len(tail)]
        return FlakyMatch(pattern.name, clip(line))
    return None


# ── Failed jobs ───────────────────────────────────────────────

_JOB_URL = re.compile(r"/actions/runs/(\d+)/jobs?/(\d+)")
_RUN_URL = re.compile(r"/actions/runs/(\d+)")


@dataclass
class FailedJob:
    """A failed check that is a GitHub Actions job (a ``job_id`` to re-run)."""

    name: str
    job_id: str | None = None
    run_id: str | None = None
    url: str | None = None
    conclusion: str | None = None
    # The same check also reported success on this head (a stale status).
    also_succeeded: bool = False


def ids_from_url(url: str | None) -> tuple[str | None, str | None]:
    """``(run_id, job_id)`` from an Actions details URL (``.../runs/1/job/2``)."""
    m = _JOB_URL.search(url or "")
    if m:
        return m.group(1), m.group(2)
    r = _RUN_URL.search(url or "")
    return (r.group(1) if r else None), None


def from_url(name: str, url: str | None, conclusion: str | None = None) -> FailedJob:
    run_id, job_id = ids_from_url(url)
    return FailedJob(name, job_id=job_id, run_id=run_id, url=url, conclusion=conclusion)


def failed_jobs_from_rollup(rollup: Any) -> list[FailedJob]:
    """Failed check runs of gh's ``statusCheckRollup`` (commit statuses have no job)."""
    entries = [e for e in (rollup if isinstance(rollup, list) else []) if isinstance(e, dict)]
    succeeded = {
        str(e.get("name"))
        for e in entries
        if str(e.get("conclusion") or "").upper() == "SUCCESS" and e.get("name")
    }
    out: list[FailedJob] = []
    for e in entries:
        if e.get("__typename") == "StatusContext" or not e.get("name"):
            continue
        conclusion = str(e.get("conclusion") or "").upper()
        if conclusion not in ("FAILURE", "TIMED_OUT", "STARTUP_FAILURE", "STALE"):
            continue
        job = from_url(str(e["name"]), e.get("detailsUrl"), conclusion)
        job.also_succeeded = str(e["name"]) in succeeded
        out.append(job)
    return out


def failed_jobs_from_check_runs(runs: list[dict[str, Any]]) -> list[FailedJob]:
    """Failed entries of ``/commits/{sha}/check-runs`` (an Actions check run id is its job id)."""
    succeeded = {
        str(r.get("name")) for r in runs if str(r.get("conclusion") or "").upper() == "SUCCESS"
    }
    out: list[FailedJob] = []
    for r in runs:
        conclusion = str(r.get("conclusion") or "").upper()
        if conclusion not in ("FAILURE", "TIMED_OUT", "STARTUP_FAILURE", "STALE"):
            continue
        job = from_url(str(r.get("name") or "check"), r.get("details_url"), conclusion)
        if job.job_id is None and (r.get("app") or {}).get("slug") == "github-actions":
            job.job_id = str(r.get("id")) if r.get("id") else None
        job.also_succeeded = job.name in succeeded
        out.append(job)
    return out


def stale_match(job: FailedJob) -> FlakyMatch | None:
    """A GitHub stale status needs no log: the check itself says so."""
    if job.conclusion == "STALE":
        return FlakyMatch(STALE, clip(f"check {job.name!r} concluded STALE on this head"))
    if job.also_succeeded:
        return FlakyMatch(
            STALE,
            clip(f"check {job.name!r} reported both a failure and a success on this head"),
        )
    return None


# ── The per-head ledger (JSON, kept on our own rows) ─────────────


def ledger_for(state: Any, head_sha: str) -> dict[str, Any]:
    """The ledger for *head_sha*: the stored one, or a fresh one when the head moved."""
    if isinstance(state, dict) and state.get("head_sha") == head_sha:
        return {
            "head_sha": head_sha,
            "count": int(state.get("count") or 0),
            "reruns": list(state.get("reruns") or []),
        }
    return {"head_sha": head_sha, "count": 0, "reruns": []}


def can_rerun(ledger: dict[str, Any]) -> bool:
    return int(ledger.get("count") or 0) < MAX_RETRIES_PER_HEAD


# ── gh ────────────────────────────────────────────────────────


class CiJobs(Protocol):
    """The two gh calls a rerun needs: read a job's log, re-run that job."""

    async def job_log(self, repo: str, job_id: str, cwd: str | None) -> str | None: ...

    async def rerun_job(self, repo: str, job_id: str, cwd: str | None) -> None: ...


class CliCiJobs:
    """:class:`CiJobs` over the ``gh`` CLI (argv only, never a shell).

    *repo* is ``owner/name``, or ``{owner}/{repo}`` for gh to fill in from *cwd*.
    """

    async def job_log(self, repo: str, job_id: str, cwd: str | None) -> str | None:
        code, out, _err = await github_pr._run(
            [settings.driver_gh_bin, "api", f"repos/{repo}/actions/jobs/{job_id}/logs"], cwd=cwd
        )
        return out[-LOG_TAIL_BYTES:] if code == 0 and out else None

    async def rerun_job(self, repo: str, job_id: str, cwd: str | None) -> None:
        code, out, err = await github_pr._run(
            [
                settings.driver_gh_bin, "api", "-X", "POST",
                f"repos/{repo}/actions/jobs/{job_id}/rerun",
            ],
            cwd=cwd,
        )  # fmt: skip
        if code != 0:
            raise RuntimeError(f"gh could not re-run job {job_id}: {(err or out)[-200:]}")


def enabled() -> bool:
    return bool(getattr(settings, "driver_flaky_ci_rerun_enabled", True))


async def paused(tenant_id: str) -> bool:
    """The kill switch: a paused tenant gets no reruns (fails closed on any error)."""
    try:
        return await autonomy_stopped(tenant_id)
    except Exception:  # noqa: BLE001 - fail closed: an unreadable kill switch means paused
        return True


@dataclass
class RerunPass:
    """What one look at a head's failed jobs did."""

    ledger: dict[str, Any]
    reruns: list[dict[str, Any]] = field(default_factory=list)
    # check name -> why it was not re-run (unknown failure, limit, no job id, ...)
    refused: dict[str, str] = field(default_factory=dict)

    @property
    def rerun_names(self) -> set[str]:
        return {r["check"] for r in self.reruns}


async def rerun_flaky(
    jobs: list[FailedJob],
    *,
    repo: str,
    head_sha: str,
    state: Any,
    ci: CiJobs,
    cwd: str | None = None,
    where: str = "ci",
    now: datetime | None = None,
) -> RerunPass:
    """Re-run the failed *jobs* when every one of them is known-flaky.

    All or nothing: one unknown failure among them means the head is really
    broken, so re-running the flaky ones would only delay what happens next
    (a feedback round, a revert); nothing is re-run then. The same when the
    reruns needed would go past :data:`MAX_RETRIES_PER_HEAD` on this head.
    """
    out = RerunPass(ledger=ledger_for(state, head_sha))
    if not jobs:
        return out
    matched: list[tuple[FailedJob, FlakyMatch]] = []
    for job in jobs:
        if not job.job_id:
            out.refused[job.name] = "not a GitHub Actions job"
            continue
        match = stale_match(job)
        if match is None:
            try:
                log = await ci.job_log(repo, job.job_id, cwd)
            except Exception as exc:  # noqa: BLE001 - no log, no evidence, no rerun
                log = None
                logger.debug("flaky-ci: no log for job %s: %s", job.job_id, exc)
            match = match_flaky(log)
        if match is None:
            out.refused[job.name] = "unknown failure (no known-flaky evidence in its log)"
            continue
        matched.append((job, match))
    if out.refused:
        for job, _m in matched:
            out.refused[job.name] = "known-flaky, but another failed job is not"
        return out
    room = MAX_RETRIES_PER_HEAD - int(out.ledger["count"])
    if len(matched) > room:
        for job, _m in matched:
            out.refused[job.name] = (
                f"flaky rerun limit reached ({MAX_RETRIES_PER_HEAD} per head, "
                f"{out.ledger['count']} used on {head_sha[:12]})"
            )
        return out
    for job, match in matched:
        if job.job_id is None:  # never: refused above
            continue
        try:
            await ci.rerun_job(repo, job.job_id, cwd)
        except Exception as exc:  # noqa: BLE001 - not re-run: the caller falls back
            out.refused[job.name] = clip(f"rerun failed: {exc}", 200)
            continue
        count = int(out.ledger["count"]) + 1
        entry = {
            "check": job.name[:200],
            "job_id": job.job_id,
            "run_id": job.run_id,
            "head_sha": head_sha,
            "pattern": match.pattern,
            "evidence": match.evidence,
            "rerun": count,
            "max": MAX_RETRIES_PER_HEAD,
            "where": where,
            "at": (now or datetime.now(UTC)).isoformat(),
        }
        out.ledger = {
            **out.ledger,
            "count": count,
            "reruns": [*out.ledger["reruns"], entry][-MAX_RECORDED:],
        }
        out.reruns.append(entry)
        logger.info(
            "flaky-ci: re-ran %s (job %s) on %s: %s (%d/%d)",
            job.name, job.job_id, head_sha[:12], match.pattern, count, MAX_RETRIES_PER_HEAD,
        )  # fmt: skip
    return out


# ── Recording on the task ─────────────────────────────────────


def summary(entry: dict[str, Any]) -> str:
    return (
        f"Re-ran CI job {entry['check']} ({entry['pattern']}), "
        f"{entry['rerun']}/{entry['max']} on {str(entry['head_sha'])[:12]}"
    )


async def record_on_task(
    session: AsyncSession,
    tenant_id: str,
    task_id: Any,
    entries: list[dict[str, Any]],
    *,
    task: Any = None,
    source: str = "ci",
) -> None:
    """Every rerun on the task row, its timeline and its outcome-log row (best-effort)."""
    if not entries or not task_id:
        return
    try:
        if task is None:
            row = await session.get(AgentTask, uuid.UUID(str(task_id)))
            task = row if row is not None and row.tenant_id == tenant_id else None
        if task is not None:
            props = dict(task.properties or {})
            props["flaky_ci_reruns"] = [*(props.get("flaky_ci_reruns") or []), *entries][
                -MAX_RECORDED:
            ]
            task.properties = props
    except Exception:  # noqa: BLE001 - the rerun happened; the record is best-effort
        logger.debug("flaky-ci: could not record on task %s", task_id, exc_info=True)
    await outcome_log.note_flaky_reruns(session, tenant_id, task_id, entries)
    for entry in entries:
        task_events.emit(tenant_id, str(task_id), "ci_rerun", summary(entry), data=entry,
                         source=source)  # fmt: skip


# ── The post-merge check and the auto-merge (landing) flow ─────


async def post_merge_pass(
    session: AsyncSession, merge_approval: Any, *, ci: CiJobs | None = None
) -> list[dict[str, Any]]:
    """A merged commit's CI failed: re-run its failed jobs if all are known-flaky.

    Returns the reruns ([] = none: the caller reverts as before). The ledger
    is ``payload.flaky_ci`` of the merge approval, keyed by the merge commit.
    Never raises.
    """
    payload = dict(merge_approval.payload or {})
    sha = str(payload.get("merge_commit") or "")
    if not enabled() or not sha or await paused(merge_approval.tenant_id):
        return []
    try:
        repo_path, runs = await github_pr.commit_check_runs(payload)
        jobs = [j for j in failed_jobs_from_check_runs(runs) if j.conclusion != "STALE"]
        done = await rerun_flaky(
            jobs, repo="{owner}/{repo}", head_sha=sha, state=payload.get("flaky_ci"),
            ci=ci or CliCiJobs(), cwd=repo_path, where="post_merge_ci",
        )  # fmt: skip
    except Exception:  # noqa: BLE001 - no rerun: the revert path runs as before
        logger.warning("flaky-ci: post-merge pass failed", exc_info=True)
        return []
    merge_approval.payload = {**payload, "flaky_ci": done.ledger}
    if done.reruns:
        await record_on_task(
            session, merge_approval.tenant_id, payload.get("task_id"), done.reruns,
            source="post_merge_ci",
        )  # fmt: skip
    return done.reruns


async def landing_pass(
    session: AsyncSession, merge_approval: Any, error: Any, *, ci: CiJobs | None = None
) -> list[dict[str, Any]]:
    """An auto-merge was refused for failing checks: re-run them if all are known-flaky.

    *error* is the :class:`~life_graph.services.dev.github_pr.FailingChecksError`
    (its rollup and the PR head). The ledger is ``payload.flaky_ci`` of the
    merge approval, keyed by the PR head; the 15-minute auto-merge sweep tries
    the merge again once the rerun finished. Never raises.
    """
    payload = dict(merge_approval.payload or {})
    head = str(getattr(error, "head", "") or payload.get("head_commit") or "")
    ref = parse_pr_url(str(payload.get("pr_url") or ""))
    if not enabled() or not head or ref is None or await paused(merge_approval.tenant_id):
        return []
    try:
        jobs = failed_jobs_from_rollup(getattr(error, "rollup", None))
        done = await rerun_flaky(
            jobs, repo=ref[0], head_sha=head, state=payload.get("flaky_ci"),
            ci=ci or CliCiJobs(), cwd=payload.get("repo_path") or None, where="auto_merge",
        )  # fmt: skip
    except Exception:  # noqa: BLE001 - no rerun: the merge stays pending as before
        logger.warning("flaky-ci: landing pass failed", exc_info=True)
        return []
    merge_approval.payload = {**payload, "flaky_ci": done.ledger}
    if done.reruns:
        await record_on_task(
            session, merge_approval.tenant_id, payload.get("task_id"), done.reruns,
            source="auto_merge",
        )  # fmt: skip
    return done.reruns
