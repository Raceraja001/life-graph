"""Open, and later merge, a GitHub pull request for a verified driver task.

A dispatch that passes verification is committed onto a local ``lg/task-*``
branch (:func:`life_graph.drivers.workdir.preserve_verified_work`). The
dispatcher then files a ``driver_pr`` approval; approving it calls
:func:`open_pull_request`, which pushes that branch and opens a PR with ``gh``.

Nothing is pushed without that approval, and what is pushed is pinned:

* the branch must still point at the commit that was verified (``head_commit``)
  — the push sends that exact commit, not whatever the ref points at now;
* the commit the task started from (``base_commit``) must already be on the
  remote base branch. Otherwise the PR would silently carry the user's own
  unpushed local commits along with the agent's change.

Once the PR is open a second ``driver_merge`` approval is filed; approving it
calls :func:`merge_pull_request`, which squash-merges only if the PR head is
still the verified commit (enforced by GitHub via ``--match-head-commit``), the
PR is mergeable, and every CI check on it has passed.

Authentication is ``gh``'s: git is handed ``gh auth git-credential`` for this
push only, so no global git credential config is needed.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from life_graph.config import settings

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)

_BRANCH_RE = re.compile(r"^lg/task-[0-9a-f-]{1,36}$")
_REVERT_BRANCH_RE = re.compile(r"^lg/revert-[0-9a-f]{7,40}$")
_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_TIMEOUT = 120
_TITLE_MAX = 72


def _pr_title(instruction: str) -> str:
    """First line of an instruction, cut at a word boundary rather than mid-word.

    ``instruction`` is usually a full sentence ("Resolve this TODO comment
    in..."), so a hard ``[:72]`` slice regularly lands inside a word or a
    filename. Back off to the last space within the limit and mark the cut
    with an ellipsis; if there is no space to back off to (one long token),
    fall back to the hard cut so the title is never empty.
    """
    if len(instruction) <= _TITLE_MAX:
        return instruction
    budget = _TITLE_MAX - 1  # room for the trailing "…"
    cut = instruction[:budget].rsplit(" ", 1)[0]
    if not cut:
        cut = instruction[:budget]
    return f"{cut}…"


class PullRequestError(Exception):
    """The PR could not be opened. The message is safe to show the user."""


class FailingChecksError(PullRequestError):
    """A merge refused because checks on the PR head failed (names, rollup, head sha).

    The auto-merge flow reads it to re-run known-flaky jobs (services/dev/flaky_ci.py).
    """

    def __init__(
        self, message: str, *, failed: list[str], rollup: list[dict[str, Any]], head: str
    ) -> None:
        super().__init__(message)
        self.failed = failed
        self.rollup = rollup
        self.head = head


def _hardened_git(repo: str | Path) -> list[str]:
    gh = settings.driver_gh_bin
    return [
        "git",
        "-C",
        str(repo),
        "-c",
        "core.fsmonitor=false",
        "-c",
        "core.hooksPath=/dev/null",
        # Reset inherited helpers, then use gh's token for this command only.
        "-c",
        "credential.helper=",
        "-c",
        f"credential.helper=!{gh} auth git-credential",
    ]


async def _run(argv: list[str], cwd: str | Path | None = None) -> tuple[int, str, str]:
    try:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            cwd=str(cwd) if cwd else None,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GH_PROMPT_DISABLED": "1"},
        )
    except FileNotFoundError as exc:
        raise PullRequestError(f"{argv[0]} is not installed") from exc
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=_TIMEOUT)
    except TimeoutError:
        proc.kill()
        await proc.communicate()
        raise PullRequestError(f"{argv[0]} timed out after {_TIMEOUT}s") from None
    return (
        proc.returncode if proc.returncode is not None else -1,
        out.decode(errors="replace").strip(),
        err.decode(errors="replace").strip(),
    )


async def _git(repo: str | Path, *args: str) -> tuple[int, str, str]:
    # quotePath: a file name with non-ASCII letters comes back as that name.
    return await _run([*_hardened_git(repo), "-c", "core.quotePath=false", *args])


async def describe_landing(
    repo_path: str | Path, branch: str, *, base_branch: str | None = None
) -> dict[str, Any]:
    """What a later PR needs to know about a just-landed branch.

    *base_branch* is the project's pinned base when it has one (the worktree
    was cut from ``origin/<base>``); otherwise the origin checkout's current
    branch is used, read right after landing while it is still the one the
    task's worktree was cut from.
    """
    info: dict[str, Any] = {}
    code, out, _ = await _git(repo_path, "rev-parse", f"{branch}^{{commit}}")
    if code == 0:
        info["head_commit"] = out
    code, out, _ = await _git(repo_path, "rev-parse", f"{branch}^")
    if code == 0:
        info["base_commit"] = out
    if base_branch:
        info["base_branch"] = base_branch
        return info
    code, out, _ = await _git(repo_path, "symbolic-ref", "--short", "-q", "HEAD")
    if code == 0 and out:
        info["base_branch"] = out
    return info


async def landed_diff(repo_path: str | Path, base_commit: str, head_commit: str) -> str:
    """The landed change as a unified diff; empty on any git failure."""
    if not (_SHA_RE.match(base_commit or "") and _SHA_RE.match(head_commit or "")):
        return ""
    code, out, _ = await _git(repo_path, "diff", "--no-color", base_commit, head_commit)
    return out if code == 0 else ""


async def base_moved(payload: dict[str, Any]) -> bool:
    """Whether the PR's base branch has commits the change was not checked with.

    True too when that cannot be found out.
    """
    repo, base = payload.get("repo_path") or "", payload.get("base_branch") or ""
    if not repo or not base:
        return True
    ref = f"refs/remotes/origin/{base}"
    code, _, _ = await _git(repo, "fetch", "--quiet", "origin", f"+refs/heads/{base}:{ref}")
    if code != 0:
        return True
    code, newest, _ = await _git(repo, "rev-parse", f"{ref}^{{commit}}")
    return code != 0 or newest.strip() != payload.get("base_commit")


def _verification_line(payload: dict[str, Any]) -> str:
    checks = payload.get("checks") or []
    if payload.get("verified") is False:
        # An UNVERIFIED landing used to say "Passed: <every check>" here --
        # in a PR body anyone can read, about checks that never ran.
        unverified = payload.get("unverifiable_checks") or checks
        passed = [c for c in checks if c not in unverified]
        line = (
            "**Not verified:** "
            + (", ".join(f"`{c}`" for c in unverified) if unverified else "verification")
            + " could not run for this project. Reviewed by hand before opening."
        )
        if passed:
            line += " Passed: " + ", ".join(f"`{c}`" for c in passed) + "."
        return line
    return ("Passed: " + ", ".join(f"`{c}`" for c in checks)) if checks else "No checks ran."


def _pr_body(payload: dict[str, Any]) -> str:
    description = payload.get("pr_description")
    lines = [
        payload.get("instruction") or "",
        "",
        *(
            [description]
            if description
            else ["## Agent summary", (payload.get("summary") or "(none)")[:3000]]
        ),
        "",
        "## Verification",
        _verification_line(payload),
        "",
        f"Task `{payload.get('task_id')}` · driver `{payload.get('driver')}` · "
        f"opened by Life Graph after human approval.",
    ]
    return "\n".join(lines)


async def open_pull_request(payload: dict[str, Any]) -> dict[str, Any]:
    """Push the task branch and open (or find) its PR. Returns ``{"pr_url"}``.

    Raises:
        PullRequestError: anything that stops the PR; nothing is half-done in a
            way a retry cannot finish (push and create are both idempotent).
    """
    from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

    branch = payload.get("branch") or ""
    head = payload.get("head_commit") or ""
    base_commit = payload.get("base_commit") or ""
    base_branch = payload.get("base_branch") or ""
    if not _BRANCH_RE.match(branch):
        raise PullRequestError(f"refusing to push unexpected branch name {branch!r}")
    if not (_SHA_RE.match(head) and _SHA_RE.match(base_commit)):
        raise PullRequestError("approval is missing the verified commit ids")
    if not base_branch:
        raise PullRequestError(
            "the task was cut from a detached HEAD, so there is no base branch to open a PR against"
        )
    try:
        repo = resolve_in_roots(payload.get("repo_path") or "", tool_name="pull request")
    except ToolDeniedError as exc:
        raise PullRequestError(str(exc)) from exc

    code, current, _ = await _git(repo, "rev-parse", f"refs/heads/{branch}")
    if code != 0:
        raise PullRequestError(f"branch {branch} no longer exists locally")
    if current != head:
        raise PullRequestError(
            f"branch {branch} moved since it was verified ({head[:8]} → {current[:8]}); "
            "refusing to push unverified commits"
        )

    code, _, err = await _git(repo, "fetch", "--quiet", "origin", f"refs/heads/{base_branch}")
    if code != 0:
        raise PullRequestError(
            f"base branch {base_branch!r} is not on origin — push it first ({err[-200:]})"
        )
    code, _, _ = await _git(repo, "merge-base", "--is-ancestor", base_commit, "FETCH_HEAD")
    if code != 0:
        raise PullRequestError(
            f"the task was built on local commits of {base_branch!r} that origin does not "
            "have; push that branch first so the PR contains only the agent's change"
        )

    gh = settings.driver_gh_bin
    updates = (payload.get("continuation") or {}).get("pr_url")
    if updates:
        # Pushing would bring back a deleted branch and open a second PR.
        code, state, _ = await _run(
            [gh, "pr", "view", updates, "--json", "state", "-q", ".state"], cwd=repo
        )
        if code == 0 and state in ("MERGED", "CLOSED"):
            raise PullRequestError(
                f"{updates} is already {state.lower()}, so there is nothing to update; "
                "reject this instead"
            )

    code, _, err = await _git(repo, "push", "--quiet", "origin", f"{head}:refs/heads/{branch}")
    if code != 0:
        raise PullRequestError(f"git push failed: {err[-400:]}")

    code, url, _ = await _run([gh, "pr", "view", branch, "--json", "url", "-q", ".url"], cwd=repo)
    if code == 0 and url:
        return {"pr_url": url, "existing": True}

    title = (payload.get("instruction") or f"Life Graph task {payload.get('task_id')}").strip()
    title = _pr_title(title.splitlines()[0]) if title else branch
    code, out, err = await _run(
        [
            gh,
            "pr",
            "create",
            "--head",
            branch,
            "--base",
            base_branch,
            "--title",
            title,
            "--body",
            _pr_body(payload),
        ],
        cwd=repo,
    )
    if code != 0:
        raise PullRequestError(f"gh pr create failed: {(err or out)[-400:]}")
    url = out.splitlines()[-1].strip() if out else ""
    logger.info("Opened PR for %s: %s", branch, url)
    return {"pr_url": url, "existing": False}


# ── Merge ────────────────────────────────────────────────────

# Seconds to wait, in turn, while GitHub has not worked out whether a PR can merge.
MERGEABLE_WAITS: tuple[float, ...] = (3, 5, 8)
_PR_URL_RE = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/pull/(\d+)$")
_CHECK_OK = frozenset({"SUCCESS", "NEUTRAL", "SKIPPED"})


def merge_approval_fields(pr_payload: dict[str, Any]) -> dict[str, Any]:
    """Title/detail/payload for the ``driver_merge`` approval that follows a PR."""
    url = pr_payload.get("pr_url") or ""
    match = _PR_URL_RE.match(url)
    number = match.group(1) if match else "?"
    title_line = (pr_payload.get("instruction") or "").strip().splitlines()
    return {
        "title": f"Merge PR #{number}: {(title_line[0] if title_line else '')[:90]}",
        "detail": (
            f"{url} — squash-merge {pr_payload.get('branch')} into "
            f"{pr_payload.get('base_branch')}. Merges only if the PR head is still the "
            f"verified commit {str(pr_payload.get('head_commit') or '')[:8]}, it is "
            "mergeable, and every CI check on it has passed."
        ),
        "payload": {**pr_payload, "pr_number": number},
    }


def _check_failures(rollup: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    """(pending, failed) check names from gh's statusCheckRollup."""
    pending: list[str] = []
    failed: list[str] = []
    for check in rollup or []:
        name = check.get("name") or check.get("context") or "check"
        # CheckRun: status/conclusion. StatusContext: state.
        if check.get("__typename") == "StatusContext" or "state" in check:
            state = (check.get("state") or "").upper()
            if state in ("PENDING", "EXPECTED"):
                pending.append(name)
            elif state != "SUCCESS":
                failed.append(name)
            continue
        if (check.get("status") or "").upper() != "COMPLETED":
            pending.append(name)
        elif (check.get("conclusion") or "").upper() not in _CHECK_OK:
            failed.append(name)
    return pending, failed


# After a push GitHub needs a moment before a PR shows any check at all.
CHECKS_START = timedelta(minutes=2)


async def _gh_json(repo: Path, path: str) -> Any:
    """A GitHub API answer; None for "not found". Anything else unreadable refuses."""
    code, out, err = await _run([settings.driver_gh_bin, "api", path], cwd=repo)
    if code != 0:
        if "Not Found (HTTP 404)" in err:  # not "No commit found for the ref"
            return None
        raise PullRequestError(f"could not ask GitHub about its checks: {(err or out)[-300:]}")
    try:
        return json.loads(out)
    except ValueError as exc:
        raise PullRequestError("could not read GitHub's answer about its checks") from exc


async def _actions_settled(repo: Path, url: str, head: str, pr: dict, alone: bool) -> bool:
    """Whether GitHub Actions ran for *head*; raises until every run is finished.

    The PR's list of checks cannot say that: it is empty just after a push, and a job
    that needs another one joins it only when that one is done. race-app #40 was merged
    two seconds after it was opened, before its checks had begun (2026-12-23). *alone*
    (nobody tapped Merge): a repository with workflows needs a run, however long it takes.
    """
    # From the PR's own address: gh's {owner}/{repo} means another repository in a fork.
    owner_repo, _, number = url.removeprefix("https://github.com/").partition("/pull/")
    api = f"repos/{owner_repo}"
    found = await _gh_json(repo, f"{api}/actions/runs?head_sha={head}&per_page=100")
    newest: dict[Any, dict] = {}  # an older run of the same workflow was replaced
    for run in (found or {}).get("workflow_runs") or []:
        key = (run.get("workflow_id"), run.get("event"))
        if run.get("id", 0) >= newest.get(key, {}).get("id", 0):
            newest[key] = run
    busy = [r.get("name") or "a workflow" for r in newest.values() if r["status"] != "completed"]
    if busy:
        raise PullRequestError(
            f"PR #{number} checks still running: {', '.join(busy)} — approve again when done"
        )
    bad = [
        f"{r.get('name') or 'a workflow'} ({r.get('conclusion')})"
        for r in newest.values()
        if (r.get("conclusion") or "").upper() not in _CHECK_OK
    ]
    if bad:
        raise PullRequestError(f"PR #{number} has failing checks: {', '.join(bad)}")
    if newest:
        return True
    if not await _gh_json(repo, f"{api}/contents/.github/workflows?ref={pr['baseRefName']}"):
        return False  # another CI, or none
    if alone:
        raise PullRequestError(f"PR #{number}: GitHub has not run its checks on this change yet")
    if pr.get("statusCheckRollup"):
        return False
    try:
        changed = datetime.fromisoformat(pr.get("updatedAt") or "")
    except ValueError:
        return False
    if datetime.now(UTC) - changed < CHECKS_START:
        raise PullRequestError(f"PR #{number} checks have not started yet; try again in 2 minutes")
    return False


def _refuse_unless_green(number: str, rollup: list[dict[str, Any]], head: str) -> None:
    pending, failed = _check_failures(rollup)
    if failed:
        raise FailingChecksError(
            f"PR #{number} has failing checks: {', '.join(failed)}",
            failed=failed,
            rollup=rollup,
            head=head,
        )
    if pending:
        raise PullRequestError(
            f"PR #{number} checks still running: {', '.join(pending)} — approve again when done"
        )


async def merge_pull_request(payload: dict[str, Any], *, alone: bool = False) -> dict[str, Any]:
    """Squash-merge the task's PR if it is still exactly what was verified.

    *alone*: no person tapped Merge, so GitHub's checks must really have run.

    Returns ``{"merged": True, "merge_commit", "checks"}``. An already-merged PR
    returns the same shape, so a retried approval is harmless.

    Raises:
        PullRequestError: the PR moved, is not mergeable, has pending or failed
            checks, or gh refused the merge.
    """
    from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

    url = payload.get("pr_url") or ""
    match = _PR_URL_RE.match(url)
    head = payload.get("head_commit") or ""
    branch = payload.get("branch") or ""
    base_branch = payload.get("base_branch") or ""
    if not match:
        raise PullRequestError(f"approval has no valid PR url ({url!r})")
    if not (_SHA_RE.match(head) and _BRANCH_RE.match(branch) and base_branch):
        raise PullRequestError("approval is missing the verified commit, branch or base")
    try:
        repo = resolve_in_roots(payload.get("repo_path") or "", tool_name="pull request")
    except ToolDeniedError as exc:
        raise PullRequestError(str(exc)) from exc

    gh = settings.driver_gh_bin
    number = match.group(1)
    fields = "state,headRefOid,headRefName,baseRefName,mergeable,isDraft,statusCheckRollup,mergeCommit,title,updatedAt"

    async def view() -> dict[str, Any]:
        code, out, err = await _run([gh, "pr", "view", url, "--json", fields], cwd=repo)
        if code != 0:
            raise PullRequestError(f"could not read PR #{number}: {(err or out)[-300:]}")
        return json.loads(out)

    pr = await view()
    # GitHub works mergeability out lazily, after the base branch moves: right
    # after one agent PR merged, the next ones read UNKNOWN, and a retry run
    # merged only one PR per 15 minutes (2026-10-19). Wait a few seconds for it.
    for wait in MERGEABLE_WAITS:
        if pr.get("state") != "OPEN" or pr.get("mergeable") not in (None, "UNKNOWN"):
            break
        await asyncio.sleep(wait)
        pr = await view()

    if pr.get("state") == "MERGED":
        await _sync_base_branch(repo, base_branch)
        return {
            "merged": True,
            "already": True,
            "merge_commit": (pr.get("mergeCommit") or {}).get("oid"),
        }
    if pr.get("state") != "OPEN":
        raise PullRequestError(f"PR #{number} is {str(pr.get('state')).lower()}, not open")
    if pr.get("headRefName") != branch or pr.get("baseRefName") != base_branch:
        raise PullRequestError(
            f"PR #{number} now points {pr.get('headRefName')} → {pr.get('baseRefName')}, "
            f"not the approved {branch} → {base_branch}"
        )
    if pr.get("headRefOid") != head:
        raise PullRequestError(
            f"PR #{number} has commits that were not verified "
            f"(head {str(pr.get('headRefOid'))[:8]}, verified {head[:8]}); refusing to merge"
        )
    if pr.get("isDraft"):
        raise PullRequestError(f"PR #{number} is a draft")
    if pr.get("mergeable") == "CONFLICTING":
        raise PullRequestError(f"PR #{number} has merge conflicts with {base_branch}")
    if pr.get("mergeable") != "MERGEABLE":
        raise PullRequestError(
            f"GitHub is still computing whether PR #{number} can merge; try again shortly"
        )
    rollup = pr.get("statusCheckRollup") or []
    _refuse_unless_green(number, rollup, head)
    if await _actions_settled(repo, url, head, pr, alone):
        # Every run is finished now, so this list is complete.
        rollup = (await view()).get("statusCheckRollup") or []
        _refuse_unless_green(number, rollup, head)

    # Without --subject, a single-commit squash reuses that commit's message,
    # which for a task branch is not written for history.
    subject = f"{(pr.get('title') or branch).strip()[:90]} (#{number})"
    code, out, err = await _run(
        [
            gh,
            "pr",
            "merge",
            url,
            "--squash",
            "--delete-branch",
            "--match-head-commit",
            head,
            "--subject",
            subject,
        ],
        cwd=repo,
    )
    if code != 0:
        raise PullRequestError(f"gh pr merge failed: {(err or out)[-400:]}")

    code, out, _ = await _run([gh, "pr", "view", url, "--json", "mergeCommit"], cwd=repo)
    merge_commit = None
    if code == 0 and out:
        merge_commit = (json.loads(out).get("mergeCommit") or {}).get("oid")
    logger.info("Merged PR #%s (%s) as %s", number, branch, merge_commit)
    await _sync_base_branch(repo, base_branch)
    return {
        "merged": True,
        "already": False,
        "merge_commit": merge_commit,
        "checks": len(rollup),
    }


async def _sync_base_branch(repo: str | Path, base_branch: str) -> None:
    """Fast-forward the local base branch to match origin after a merge.

    Every dispatch clones its worktree from this local ref, not from GitHub
    directly (``resolve_workdir`` branches off local ``base_branch``). Leaving
    it behind here means every task dispatched after a merge is silently
    built on a stale base until someone happens to ``git pull`` by hand —
    missing files a just-merged PR added, and diffs computed against code
    that no longer matches what is actually on GitHub. Best-effort: a sync
    failure must not turn a successful merge into a reported failure.
    """
    code, current, _ = await _git(repo, "symbolic-ref", "--short", "-q", "HEAD")
    code2, _, err2 = await _git(
        repo, "fetch", "--quiet", "origin", f"{base_branch}:refs/remotes/origin/{base_branch}"
    )
    if code2 != 0:
        logger.warning("Could not fetch %s after merge: %s", base_branch, err2[-200:])
        return
    if code == 0 and current == base_branch:
        code3, _, err3 = await _git(repo, "merge", "--ff-only", f"origin/{base_branch}")
    else:
        code3, _, err3 = await _git(
            repo, "update-ref", f"refs/heads/{base_branch}", f"refs/remotes/origin/{base_branch}"
        )
    if code3 != 0:
        logger.warning("Could not fast-forward local %s after merge: %s", base_branch, err3[-200:])


# ── Post-merge CI safety net ────────────────────────────────────

_COMMIT_STATUS_OK = frozenset({"SUCCESS", "NEUTRAL", "SKIPPED", "EXPECTED"})
#: Conclusions that say the code is broken: a test, build or lint step failed
#: (or hung). Anything else that is not OK -- cancelled (a newer push
#: superseded the run), stale, action_required -- says nothing about the
#: commit, so it never triggers a revert.
_COMMIT_STATUS_BROKEN = frozenset({"FAILURE", "TIMED_OUT", "STARTUP_FAILURE"})


def ignored_check(name: str | None) -> bool:
    """Whether the post-merge check ignores the CI job *name* entirely.

    Matches a job name from ``post_merge_ci_ignored_checks`` exactly, or as
    the base of a matrix job (``state-doc (3.12)``), case-insensitively.
    """
    run = (name or "").strip().lower()
    if not run:
        return False
    for raw in (settings.post_merge_ci_ignored_checks or "").split(","):
        job = raw.strip().lower()
        if job and (run == job or run.startswith(job + " (")):
            return True
    return False


async def commit_check_runs(payload: dict[str, Any]) -> tuple[str, list[dict[str, Any]]]:
    """``(repo path, check runs)`` for the merge commit, minus ignored jobs (state-doc)."""
    from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

    sha = payload.get("merge_commit") or ""
    if not _SHA_RE.match(sha):
        raise PullRequestError(f"not a full commit sha: {sha!r}")
    try:
        repo = resolve_in_roots(payload.get("repo_path") or "", tool_name="pull request")
    except ToolDeniedError as exc:
        raise PullRequestError(str(exc)) from exc

    gh = settings.driver_gh_bin
    code, out, err = await _run(
        [gh, "api", f"repos/{{owner}}/{{repo}}/commits/{sha}/check-runs?per_page=100"],
        cwd=repo,
    )
    if code != 0:
        raise PullRequestError(f"could not read check runs for {sha[:8]}: {(err or out)[-300:]}")
    # Jobs that only maintain the repository (state-doc) are left out: their
    # failure is a race with the next merge, not a broken commit.
    runs = [
        r
        for r in (json.loads(out) or {}).get("check_runs") or []
        if not ignored_check(r.get("name"))
    ]
    return str(repo), runs


async def commit_ci_status(payload: dict[str, Any]) -> str:
    """Combined CI state for a commit already on the base branch: one of
    'success', 'failure', or 'pending' (includes "no checks configured" —
    treated the same as pending so a caller never acts on silence).

    ``merge_pull_request`` already refuses to merge a PR with failing or
    pending checks, so this is for the rarer case where the *base branch's*
    result differs from what the PR itself was tested with — a flaky test,
    or a squash landing differently than the branch that was checked.
    """
    _repo, runs = await commit_check_runs(payload)
    if not runs:
        return "pending"
    if any(run.get("status") != "completed" for run in runs):
        return "pending"
    broken = [r for r in runs if (r.get("conclusion") or "").upper() in _COMMIT_STATUS_BROKEN]
    if broken:
        return "failure"
    if not any((r.get("conclusion") or "").upper() in _COMMIT_STATUS_OK for r in runs):
        # Every run was cancelled or stale: nothing says the commit is good or bad.
        return "pending"
    return "success"


async def revert_merge_commit(payload: dict[str, Any]) -> dict[str, Any]:
    """Open a PR that reverts a commit already on the base branch.

    Used when :func:`commit_ci_status` comes back 'failure' for a commit
    that already merged. Reverts in a throwaway worktree so the shared
    checkout (and anything else using it concurrently) is never touched.

    Returns ``{"pr_url", "branch", "existing"}``. Idempotent: a second call
    for the same commit finds the existing revert PR rather than erroring or
    reverting twice. Raises PullRequestError on any git/gh failure,
    including a real revert conflict — that needs a human, not a retry.
    """
    from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

    sha = payload.get("merge_commit") or ""
    base_branch = payload.get("base_branch") or ""
    if not (_SHA_RE.match(sha) and base_branch):
        raise PullRequestError("revert needs a full merge commit sha and a base branch")
    try:
        repo = resolve_in_roots(payload.get("repo_path") or "", tool_name="pull request")
    except ToolDeniedError as exc:
        raise PullRequestError(str(exc)) from exc

    branch = f"lg/revert-{sha[:8]}"
    gh = settings.driver_gh_bin

    code, url, _ = await _run([gh, "pr", "view", branch, "--json", "url", "-q", ".url"], cwd=repo)
    if code == 0 and url:
        return {"pr_url": url, "branch": branch, "existing": True}

    code, _, err = await _git(
        repo, "fetch", "--quiet", "origin", f"{base_branch}:refs/remotes/origin/{base_branch}"
    )
    if code != 0:
        raise PullRequestError(f"could not fetch {base_branch!r}: {err[-200:]}")

    import tempfile
    from pathlib import Path

    worktree = Path(tempfile.mkdtemp(prefix="lg-revert-"))
    try:
        code, _, err = await _git(
            repo, "worktree", "add", "--detach", str(worktree), f"origin/{base_branch}"
        )
        if code != 0:
            raise PullRequestError(f"could not create revert worktree: {err[-300:]}")

        code, _, err = await _run(
            [
                "git",
                "-C",
                str(worktree),
                "-c",
                "core.hooksPath=/dev/null",
                "-c",
                "user.email=life-graph@localhost",
                "-c",
                "user.name=Life Graph",
                "revert",
                "--no-edit",
                sha,
            ]
        )
        if code != 0:
            await _run(["git", "-C", str(worktree), "revert", "--abort"])
            raise PullRequestError(
                f"git revert {sha[:8]} conflicted — needs a human to resolve: {err[-400:]}"
            )

        code, _, err = await _git(
            worktree, "push", "--quiet", "origin", f"HEAD:refs/heads/{branch}"
        )
        if code != 0:
            raise PullRequestError(f"git push of revert branch failed: {err[-300:]}")
    finally:
        await _run(["git", "-C", str(repo), "worktree", "remove", "--force", str(worktree)])

    title = f"Revert: {(payload.get('title') or sha[:8]).strip()}"[:_TITLE_MAX]
    body = (
        f"Reverts {sha} — its checks went red on `{base_branch}` after merging "
        "(the original PR's own checks had passed).\n\n"
        "Opened automatically by Life Graph's post-merge CI check. Investigate "
        "and re-apply the change once the underlying issue is understood."
    )
    code, out, err = await _run(
        [
            gh,
            "pr",
            "create",
            "--head",
            branch,
            "--base",
            base_branch,
            "--title",
            title,
            "--body",
            body,
        ],
        cwd=repo,
    )
    if code != 0:
        raise PullRequestError(f"gh pr create failed for revert: {(err or out)[-400:]}")
    pr_url = out.splitlines()[-1].strip() if out else ""
    logger.warning("Opened revert PR for %s (broke CI on %s): %s", sha[:8], base_branch, pr_url)
    return {"pr_url": pr_url, "branch": branch, "existing": False}


async def pr_state(payload: dict[str, Any]) -> str:
    """'OPEN', 'MERGED', or 'CLOSED' for the PR at ``payload['pr_url']``.

    Used to tell whether a revert has actually been acted on yet — opening
    a revert PR is not itself a verdict that the break was real, a human
    merging it is.
    """
    from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

    url = payload.get("pr_url") or ""
    if not _PR_URL_RE.match(url):
        raise PullRequestError(f"not a valid PR url: {url!r}")
    try:
        repo = resolve_in_roots(payload.get("repo_path") or "", tool_name="pull request")
    except ToolDeniedError as exc:
        raise PullRequestError(str(exc)) from exc

    gh = settings.driver_gh_bin
    code, out, err = await _run([gh, "pr", "view", url, "--json", "state"], cwd=repo)
    if code != 0:
        raise PullRequestError(f"could not read PR state for {url}: {(err or out)[-300:]}")
    return (json.loads(out) or {}).get("state", "")
