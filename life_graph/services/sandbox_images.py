"""Are the sandbox images there? Check, report and rebuild them.

On 2026-11-29 every locally built sandbox image (the claude_code driver, the
egress proxy, both verifiers) vanished from Docker overnight. Every sandboxed
dev task then failed with "runtime image ... not found" while ``/health`` still
said healthy, because nothing ever asked Docker.

* :func:`check` inspects each configured image (``docker image inspect``).
* :func:`ensure` -- the worker, at startup and every 15 minutes -- also
  rebuilds a missing image from the commit its tag names: ``git archive
  <sha>`` of the life-graph checkout, then ``docker build --label
  life-graph.keep=true`` with that image's Dockerfile (the driver through
  ``docker/claude-driver/build.sh <tag>``, the codex driver through
  ``docker/codex-driver/build.sh <tag>``). At most one attempt per image per
  hour, one rebuild at a time (a lock file). Each rebuild or failure is an
  automation notice (notification, Web Push, Telegram).
* :func:`health_view` is ``/health``'s ``checks.sandbox_images``: the worker's
  last result when fresh, else a direct inspect-only check.

A tag that names no commit, an unknown commit or a failed build stays
``degraded`` and notifies. Nothing here ever lets a task run without its
sandbox: the dispatch paths still refuse when the image is missing.

State (last check, rebuild attempts, notices sent) is one JSON file in
``sandbox_images_state_dir``; the API and the worker run on the docker host.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import os
import re
import shutil
import tarfile
import tempfile
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Protocol

from life_graph.config import settings

logger = logging.getLogger(__name__)

#: One rebuild attempt per image per this long.
ATTEMPT_EVERY = timedelta(hours=1)
#: The same failure is notified again only after this long.
RENOTIFY_EVERY = timedelta(hours=6)
#: A worker result older than this is not trusted by /health.
FRESH_FOR = timedelta(minutes=45)
#: /health's own inspect-only check is cached this long (seconds).
DIRECT_CACHE_SECONDS = 300
#: A lock file older than this is a crashed rebuild's; it is taken over.
LOCK_STALE = timedelta(hours=2)
KEEP_LABEL = "life-graph.keep=true"
STATE_FILE = "sandbox-images.json"
LOCK_FILE = "sandbox-images.lock"

_SHA = re.compile(r"[0-9a-f]{7,40}")


@dataclass(frozen=True)
class ImageSpec:
    """One configured image: what it is for, its name, how it is built."""

    role: str
    image: str
    #: "claude_driver" / "codex_driver" (their build.sh) or a docker build
    #: context path in the repo.
    context: str
    dockerfile: str | None = None


@dataclass
class RunResult:
    returncode: int
    stdout: str
    stderr: str


class Runner(Protocol):
    """How this module reaches docker and git: one call, so tests inject a fake."""

    async def __call__(
        self, argv: list[str], *, timeout: int, cwd: str | None = None
    ) -> RunResult: ...


Notify = Callable[[str, str, str], Awaitable[None]]  # (kind, title, body)


async def cli_runner(argv: list[str], *, timeout: int, cwd: str | None = None) -> RunResult:
    """The real runner: a subprocess, killed on timeout."""
    try:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
    except FileNotFoundError:
        return RunResult(127, "", f"{argv[0]}: command not found")
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except TimeoutError:
        with contextlib.suppress(ProcessLookupError):
            proc.kill()
        await proc.communicate()
        return RunResult(124, "", f"timed out after {timeout}s")
    return RunResult(
        proc.returncode if proc.returncode is not None else -1,
        out.decode("utf-8", errors="replace"),
        err.decode("utf-8", errors="replace"),
    )


# ── configuration ────────────────────────────────────────


def configured() -> list[ImageSpec]:
    """The images the configured sandboxes need ([] when no sandbox is on)."""
    claude_task = settings.driver_claude_sandbox == "task"
    codex_task = settings.driver_codex_sandbox == "task"
    verifier = settings.verifier_sandbox == "docker"
    out: list[ImageSpec] = []
    if claude_task:
        out.append(
            ImageSpec("claude_driver", settings.driver_claude_sandbox_image, "claude_driver")
        )
    if codex_task:
        out.append(ImageSpec("codex_driver", settings.driver_codex_sandbox_image, "codex_driver"))
    if claude_task or codex_task or verifier:
        # The task runtime's proxy; verifier setup also leaves through it.
        out.append(
            ImageSpec("egress", settings.driver_runtime_egress_image, ".", "Dockerfile.egress")
        )
    if verifier:
        out.append(ImageSpec("verifier", settings.verifier_sandbox_image, "docker/verifier"))
        out.append(
            ImageSpec("verifier_node", settings.verifier_sandbox_node_image, "docker/verifier-node")
        )
        # The ui_geometry verifier's browser image (docker/verifier-ui).
        out.append(
            ImageSpec("verifier_ui", settings.verifier_sandbox_ui_image, "docker/verifier-ui")
        )
        # The quality gates' tools (docker/verifier-quality, services/dev/quality).
        out.append(
            ImageSpec(
                "verifier_quality",
                settings.verifier_sandbox_quality_image,
                "docker/verifier-quality",
            )
        )
    return out


def parse_sha(image: str) -> str | None:
    """The commit an image's tag names: the first ``-``-separated part of the
    tag that is 7-40 hex digits (``py3.12-821beec`` -> ``821beec``,
    ``2725d12-cli2.1.328`` -> ``2725d12``). None for ``latest``, ``dev`` or no tag."""
    name = image.rsplit("/", 1)[-1]
    if ":" not in name:
        return None
    tag = name.split(":", 1)[1]
    for part in tag.split("-"):
        if _SHA.fullmatch(part):
            return part
    return None


def repo_dir() -> Path:
    if settings.sandbox_images_repo_dir:
        return Path(settings.sandbox_images_repo_dir).expanduser()
    return Path(__file__).resolve().parents[2]


def state_dir() -> Path:
    if settings.sandbox_images_state_dir:
        return Path(settings.sandbox_images_state_dir).expanduser()
    return Path.home() / ".cache" / "life-graph"


# ── state file and lock ──────────────────────────────────


def load_state(root: Path | None = None) -> dict[str, Any]:
    path = (root or state_dir()) / STATE_FILE
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_state(state: dict[str, Any], root: Path | None = None) -> None:
    root = root or state_dir()
    try:
        root.mkdir(parents=True, exist_ok=True)
        tmp = root / f".{STATE_FILE}.{os.getpid()}"
        tmp.write_text(json.dumps(state, indent=1, sort_keys=True))
        tmp.replace(root / STATE_FILE)
    except OSError:
        logger.warning("sandbox images: could not write the state file", exc_info=True)


@contextlib.contextmanager
def rebuild_lock(root: Path | None = None, *, now: datetime | None = None):
    """Yield True when this process holds the rebuild lock, False when another does."""
    root = root or state_dir()
    root.mkdir(parents=True, exist_ok=True)
    path = root / LOCK_FILE
    now = now or datetime.now(UTC)
    try:
        age = now.timestamp() - path.stat().st_mtime
        if age > LOCK_STALE.total_seconds():
            path.unlink(missing_ok=True)
    except FileNotFoundError:
        pass
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        yield False
        return
    try:
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        yield True
    finally:
        path.unlink(missing_ok=True)


# ── check ────────────────────────────────────────────────


def _iso(at: datetime) -> str:
    return at.astimezone(UTC).isoformat()


def _parse(value: Any) -> datetime | None:
    try:
        return datetime.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


async def check(runner: Runner = cli_runner, *, now: datetime | None = None) -> dict[str, Any]:
    """Inspect each configured image. Never raises.

    ``status``: ``disabled`` (no sandbox configured), ``healthy`` (all
    present) or ``degraded`` (one missing, or docker unreachable).
    """
    now = now or datetime.now(UTC)
    specs = configured()
    images: dict[str, dict[str, Any]] = {}
    missing: list[str] = []
    error: str | None = None
    for spec in specs:
        res = await runner(
            ["docker", "image", "inspect", "--format", "{{.Id}}", spec.image], timeout=30
        )
        present = res.returncode == 0
        if not present and "no such image" not in res.stderr.lower():
            # Not "missing": the daemon could not be asked at all.
            error = error or "docker unreachable: " + (res.stderr.strip()[-200:] or "no output")
        images[spec.role] = {"image": spec.image, "present": present}
        if not present:
            missing.append(spec.image)
    if not specs:
        status = "disabled"
    elif missing:
        status = "degraded"
    else:
        status = "healthy"
    out: dict[str, Any] = {
        "status": status,
        "checked_at": _iso(now),
        "total": len(specs),
        "missing": missing,
        "images": images,
    }
    if error:
        out["error"] = error
    return out


# ── rebuild ──────────────────────────────────────────────


class RebuildError(Exception):
    """The image could not be rebuilt; the message says why (no secrets)."""


def _build_argv(spec: ImageSpec) -> list[str]:
    if spec.context == "claude_driver":
        return ["bash", "docker/claude-driver/build.sh", spec.image]
    if spec.context == "codex_driver":
        return ["bash", "docker/codex-driver/build.sh", spec.image]
    argv = ["docker", "build", "--label", KEEP_LABEL, "-t", spec.image]
    if spec.dockerfile:
        argv += ["-f", spec.dockerfile]
    return [*argv, spec.context]


def _tail(res: RunResult) -> str:
    return (res.stderr.strip() or res.stdout.strip())[-300:] or f"exit {res.returncode}"


async def rebuild(spec: ImageSpec, runner: Runner = cli_runner, *, repo: Path | None = None) -> str:
    """Rebuild *spec* from the commit its tag names; returns that commit.

    Raises :class:`RebuildError` for a tag with no commit, an unknown commit,
    a failed archive or build, or an image still absent afterwards.
    """
    sha = parse_sha(spec.image)
    if sha is None:
        raise RebuildError(f"the tag of {spec.image} names no commit; rebuild it by hand")
    repo = repo or repo_dir()
    res = await runner(
        ["git", "-C", str(repo), "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}"],
        timeout=30,
    )
    if res.returncode != 0 or not res.stdout.strip():
        raise RebuildError(f"commit {sha} (from {spec.image}) is not in {repo.name}")
    full = res.stdout.strip().splitlines()[0]
    work = Path(tempfile.mkdtemp(prefix="lg-image-", dir=_tmp_root()))
    try:
        tar_path = work / "src.tar"
        res = await runner(
            ["git", "-C", str(repo), "archive", "--format=tar", "-o", str(tar_path), full],
            timeout=120,
        )
        if res.returncode != 0:
            raise RebuildError(f"git archive {sha} failed: {_tail(res)}")
        src = work / "src"
        src.mkdir()
        if tar_path.exists():
            with tarfile.open(tar_path) as tar:
                tar.extractall(src, filter="data")
        res = await runner(
            _build_argv(spec), timeout=settings.sandbox_images_build_timeout, cwd=str(src)
        )
        if res.returncode != 0:
            raise RebuildError(f"building {spec.image} failed: {_tail(res)}")
        res = await runner(
            ["docker", "image", "inspect", "--format", "{{.Id}}", spec.image], timeout=30
        )
        if res.returncode != 0:
            raise RebuildError(f"{spec.image} is still missing after its build")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return full


def _tmp_root() -> str | None:
    root = state_dir() / "image-builds"
    try:
        root.mkdir(parents=True, exist_ok=True)
        return str(root)
    except OSError:
        return None


# ── the worker's job ─────────────────────────────────────


def _should_notify(sent: dict[str, Any], key: str, message: str, now: datetime) -> bool:
    last = sent.get(key) or {}
    at = _parse(last.get("at"))
    if last.get("message") == message and at and now - at < RENOTIFY_EVERY:
        return False
    sent[key] = {"message": message, "at": _iso(now)}
    return True


async def _rebuild_missing(
    missing: list[str],
    runner: Runner,
    repo: Path | None,
    now: datetime,
    root: Path,
    prior: dict[str, Any],
    attempts: dict[str, str],
    rebuilds: dict[str, Any],
    sent: dict[str, Any],
    notices: list[tuple[str, str, str]],
) -> None:
    """Rebuild each missing image not attempted within the hour (updates the dicts)."""
    by_image = {s.image: s for s in configured()}
    for image in list(missing):
        last = _parse(attempts.get(image))
        if last and now - last < ATTEMPT_EVERY:
            continue
        attempts[image] = _iso(now)
        save_state({**prior, "attempts": attempts}, root)
        t0 = time.monotonic()
        try:
            sha = await rebuild(by_image[image], runner, repo=repo)
        except Exception as exc:  # noqa: BLE001 — recorded and notified
            err = (
                str(exc)[:400]
                if isinstance(exc, RebuildError)
                else (f"{type(exc).__name__}: {str(exc)[:300]}")
            )
            logger.warning("sandbox image rebuild failed: %s", err)
            rebuilds[image] = {"at": _iso(now), "ok": False, "error": err}
            if _should_notify(sent, f"fail:{image}", err, now):
                notices.append(
                    (
                        "sandbox_images",
                        f"Sandbox image rebuild failed: {image}"[:500],
                        f"{err} Sandboxed dev tasks fail until it exists; "
                        "nothing runs without the sandbox.",
                    )
                )
            continue
        took = round(time.monotonic() - t0)
        logger.info("sandbox image %s rebuilt from %s in %ss", image, sha, took)
        rebuilds[image] = {"at": _iso(now), "ok": True, "commit": sha[:12]}
        sent.pop(f"fail:{image}", None)
        notices.append(
            (
                "sandbox_images",
                f"Sandbox image rebuilt: {image}"[:500],
                f"It was missing from Docker; rebuilt from commit {sha[:12]} in {took}s.",
            )
        )


async def ensure(
    runner: Runner = cli_runner,
    notify: Notify | None = None,
    *,
    now: datetime | None = None,
    root: Path | None = None,
    repo: Path | None = None,
) -> dict[str, Any]:
    """Check, rebuild what is missing (bounded), record and notify. Never raises."""
    now = now or datetime.now(UTC)
    root = root or state_dir()
    prior = load_state(root)
    attempts: dict[str, str] = dict(prior.get("attempts") or {})
    rebuilds: dict[str, Any] = dict(prior.get("rebuilds") or {})
    sent: dict[str, Any] = dict(prior.get("notices") or {})
    notices: list[tuple[str, str, str]] = []

    state = await check(runner, now=now)
    if state.get("error"):
        if _should_notify(sent, "docker", "unreachable", now):
            notices.append(
                (
                    "sandbox_images",
                    "Sandbox images: Docker is unreachable",
                    f"Sandboxed dev tasks cannot run until Docker answers. {state['error'][:300]}",
                )
            )
    elif state["missing"]:
        if not settings.sandbox_images_auto_rebuild:
            msg = ", ".join(state["missing"])
            if _should_notify(sent, "missing", msg, now):
                notices.append(
                    (
                        "sandbox_images",
                        f"Sandbox images missing: {msg}"[:500],
                        "Automatic rebuild is off; sandboxed dev tasks fail until they are rebuilt.",
                    )
                )
        else:
            with rebuild_lock(root, now=now) as held:
                if not held:
                    state["rebuild"] = "another rebuild is running"
                else:
                    await _rebuild_missing(
                        state["missing"],
                        runner,
                        repo,
                        now,
                        root,
                        prior,
                        attempts,
                        rebuilds,
                        sent,
                        notices,
                    )
                    state = await check(runner, now=now)

    state["rebuilds"] = rebuilds
    save_state({**state, "attempts": attempts, "notices": sent}, root)
    for kind, title, body in notices:
        if notify is None:
            continue
        try:
            await notify(kind, title, body)
        except Exception:  # noqa: BLE001 — a notice never breaks the check
            logger.warning("sandbox images: notice failed", exc_info=True)
    return state


# ── /health ──────────────────────────────────────────────

_direct: tuple[float, dict[str, Any]] | None = None


def _public(state: dict[str, Any]) -> dict[str, Any]:
    """What unauthenticated /health may show: names and flags, never build
    output or daemon errors (they can carry host paths)."""
    keep = ("status", "checked_at", "total", "missing", "images", "rebuild")
    out = {k: state[k] for k in keep if k in state}
    if state.get("error"):
        out["error"] = "docker unreachable"
    rebuilds = state.get("rebuilds") or {}
    if rebuilds:
        out["rebuilds"] = {
            image: {"at": r.get("at"), "ok": bool(r.get("ok"))} for image, r in rebuilds.items()
        }
    return out


async def health_view(runner: Runner = cli_runner, *, now: datetime | None = None) -> dict:
    """``checks.sandbox_images``: the worker's last check when fresh, else our own."""
    global _direct
    if not settings.sandbox_images_check_enabled or not configured():
        return {"status": "disabled", "total": 0, "missing": []}
    now = now or datetime.now(UTC)
    state = load_state()
    at = _parse(state.get("checked_at"))
    if at and now - at < FRESH_FOR and state.get("status"):
        return {**_public(state), "source": "worker"}
    if _direct and time.monotonic() - _direct[0] < DIRECT_CACHE_SECONDS:
        return _direct[1]
    view = {**_public(await check(runner, now=now)), "source": "api"}
    _direct = (time.monotonic(), view)
    return view
