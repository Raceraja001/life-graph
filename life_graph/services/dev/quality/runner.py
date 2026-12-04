"""Run the quality probe (probe/probe.py) in ``docker/verifier-quality``.

Each gate is one container: the worktree read-only at ``/work``, the touched
files' base versions at ``/base`` (written here from ``git show HEAD:<path>``,
never read from the agent's worktree), the base's architecture config at
``/lg-config`` and the probe with our Semgrep rules at ``/lg-quality``. It
runs through :func:`sandbox.run`: no network (osv-scanner alone excepted),
read-only root, the verifier CPU budget and the host-wide slots (PR #522).

Anything that stops the probe -- no sandbox, a missing image, a timeout, a
tool error -- raises :class:`QualityUnavailableError`; the gates report that
as inconclusive, never as a pass.
"""

from __future__ import annotations

import json
import logging
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from life_graph.config import settings
from life_graph.services.dev import risk_report, sandbox
from life_graph.services.dev.verifiers import (
    DiffUnavailableError,
    diff_base,
    git_diff_query,
    in_git_worktree,
)

logger = logging.getLogger(__name__)

PROBE_DIR = Path(__file__).parent / "probe"
PROBE = "/lg-quality/probe.py"
MAX_FILES = 300


class QualityUnavailableError(RuntimeError):
    """The gate could not run its tool: the change was not checked."""


@dataclass
class Change:
    """What a worktree's change touched, relative to its base commit."""

    base: str
    touched: list[str]
    #: post-image path -> added line numbers (an untracked file: every line)
    added: dict[str, set[int]] = field(default_factory=dict)
    #: paths that exist at the base commit
    at_base: set[str] = field(default_factory=set)


def _unquote(name: str) -> str:
    """A diff header path as git wrote it, C-quoted when unusual (``"b/caf\\303\\251.py"``)."""
    if len(name) < 2 or not (name.startswith('"') and name.endswith('"')):
        return name
    raw = name[1:-1].encode("latin-1", "backslashreplace").decode("unicode_escape")
    path = raw.encode("latin-1").decode("utf-8", errors="replace")
    return path[2:] if path.startswith(("a/", "b/")) else path


def _names(workdir: Path, *args: str) -> list[str]:
    """Exact paths from a ``-z`` git listing: NUL-separated, never quoted."""
    command, *rest = args  # -z right after the subcommand: never into a pathspec
    return [n for n in git_diff_query(workdir, command, "-z", *rest).split("\0") if n]


def read_change(workdir: Path) -> Change:
    """The change in *workdir*: changed and untracked files, their added lines.

    Paths come from NUL-separated listings: git quotes a path with non-ASCII or
    special characters in its plain output, and a quoted name matched no file,
    so the gates skipped it (weekly audit, 2026-12-04). A changed file whose
    added lines the diff cannot be mapped to fails closed.

    Raises DiffUnavailableError (the chain fails it closed) when git cannot answer.
    """
    if not in_git_worktree(workdir):
        return Change(base="", touched=[])
    base = diff_base(workdir)
    diff = git_diff_query(
        workdir, "diff", "--no-color", "--no-ext-diff", "--no-textconv", "-U0", base
    )
    parsed = {_unquote(k): v for k, v in risk_report.parse_unified_diff(diff).items()}
    added: dict[str, set[int]] = {}
    for path in _names(workdir, "diff", "--name-only", base):
        if not (workdir / path).is_file():
            continue  # deleted
        info = parsed.get(path)
        if info is None:
            raise DiffUnavailableError(f"could not map the diff of {path!r} (a quoted path?)")
        added[path] = {n for n, _ in info["added"]}
    for rel in _names(workdir, "ls-files", "--others", "--exclude-standard"):
        if (workdir / rel).is_file():
            try:
                n = len((workdir / rel).read_text(encoding="utf-8").splitlines())
            except (UnicodeDecodeError, OSError):
                continue
            added[rel] = set(range(1, n + 1))
    touched = sorted(added)
    at_base: set[str] = set()
    if touched and base == "HEAD":
        at_base = set(_names(workdir, "ls-tree", "-r", "--name-only", base, "--", *touched))
    return Change(base=base, touched=touched, added=added, at_base=at_base)


def write_base_files(workdir: Path, change: Change, files: list[str], dest: Path) -> None:
    """The base versions of *files* (those that existed) under *dest*."""
    for rel in files:
        if rel not in change.at_base:
            continue
        text = git_diff_query(workdir, "show", f"{change.base}:{rel}")
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def write_base_config(workdir: Path, change: Change, name: str, dest: Path) -> bool:
    """The base commit's *name* (an architecture config) into *dest*; False if absent."""
    if not change.base or change.base != "HEAD":
        return False
    try:
        text = git_diff_query(workdir, "show", f"{change.base}:{name}")
    except DiffUnavailableError:
        return False
    (dest / Path(name).name).write_text(text, encoding="utf-8")
    return True


def _image() -> str:
    return settings.verifier_sandbox_quality_image


async def probe(
    command: str,
    job: dict[str, Any],
    workdir: Path,
    *,
    base_dir: Path | None = None,
    config_dir: Path | None = None,
    scan_dir: Path | None = None,
    network: bool = False,
    timeout: int | None = None,
) -> dict[str, Any]:
    """Run ``probe.py <command> <job>`` in the quality image; its JSON result.

    Raises:
        QualityUnavailableError: the sandbox is off, the container could not run,
            timed out, or the tool reported an error.
    """
    if not sandbox.enabled():
        raise QualityUnavailableError(
            "quality gates need the verifier sandbox (verifier_sandbox=docker)"
        )
    with tempfile.TemporaryDirectory(prefix="lg-quality-") as tmp:
        empty = Path(tmp) / "empty"
        empty.mkdir()
        mounts = {
            PROBE_DIR: "/lg-quality",
            base_dir or empty: "/base",
            config_dir or empty: "/lg-config",
        }
        if scan_dir is not None:
            mounts[scan_dir] = "/scan"
        try:
            res = await sandbox.run(
                ["python3", "-I", PROBE, command, json.dumps(job)],
                workdir,
                image=_image(),
                extra_ro=mounts,
                timeout=timeout or settings.verifier_quality_timeout,
                tmp_size="3g",
                network="bridge" if network else "none",
            )
        except sandbox.SandboxUnavailableError as exc:
            raise QualityUnavailableError(str(exc)) from exc
    lines = [ln for ln in (res.stdout or "").splitlines() if ln.startswith("{")]
    if not lines:
        raise QualityUnavailableError(
            f"the quality probe printed no result (exit {res.returncode}): "
            f"{(res.stderr or '').strip()[-400:]}"
        )
    try:
        out = json.loads(lines[-1])
    except json.JSONDecodeError as exc:
        raise QualityUnavailableError("the quality probe printed unreadable JSON") from exc
    if "error" in out:
        raise QualityUnavailableError(f"{command}: {out['error']}")
    return out


class BaseSnapshot:
    """A temporary directory holding the base versions of a change's files."""

    def __init__(self, workdir: Path, change: Change, files: list[str]) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="lg-quality-base-"))
        try:
            write_base_files(workdir, change, files[:MAX_FILES], self.dir)
        except Exception:
            self.close()
            raise

    def close(self) -> None:
        shutil.rmtree(self.dir, ignore_errors=True)

    def __enter__(self) -> Path:
        return self.dir

    def __exit__(self, *exc: object) -> None:
        self.close()
