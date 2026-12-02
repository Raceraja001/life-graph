"""Read a skill folder from a git repository at one pinned commit.

Git plumbing only (``fetch``, ``ls-tree``, ``cat-file``): nothing is checked
out, no hook, filter or script runs, and no file from the skill is executed.
Sources:

- ``github:<owner>/<repo>`` -- a full 40-hex sha is fetched (``--depth 1``) into
  a throwaway bare repository;
- ``local:<project>`` -- a registered project's own repository, read in place
  (the caller resolves the path from the project registry, never from input).
"""

from __future__ import annotations

import asyncio
import os
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_REPO_RE = re.compile(r"^github:([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")
_PATH_RE = re.compile(r"^[A-Za-z0-9_./ -]{0,300}$")
_HARDENED = (
    "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
    "-c", "protocol.file.allow=never", "-c", "credential.helper=",
)  # fmt: skip
#: Never read more than this many entries from a folder (a refused skill is small).
MAX_ENTRIES = 200
#: A single blob over this size is not read at all (the whole skill is capped lower).
MAX_BLOB = 200_000


class FetchError(Exception):
    """The skill could not be read at that sha."""


@dataclass
class Fetched:
    sha: str
    files: dict[str, str] = field(default_factory=dict)
    executables: tuple[str, ...] = ()
    skipped: list[str] = field(default_factory=list)


def _env() -> dict[str, str]:
    return {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": tempfile.gettempdir(),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "LANG": "C.UTF-8",
    }


async def _git(cwd: Path, *args: str, timeout: int = 120) -> bytes:
    proc = await asyncio.create_subprocess_exec(
        "git", *_HARDENED, *args, cwd=str(cwd), env=_env(),
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )  # fmt: skip
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except TimeoutError as exc:
        proc.kill()
        raise FetchError(f"git {args[0]} timed out") from exc
    if proc.returncode != 0:
        raise FetchError(f"git {args[0]} failed: {err.decode(errors='replace').strip()[:200]}")
    return out


def check_source(source_repo: str, path: str) -> None:
    """Raise FetchError for a malformed source or folder path."""
    if not (_REPO_RE.match(source_repo) or source_repo.startswith("local:")):
        raise FetchError("source must be github:<owner>/<repo> or local:<project>")
    if not _PATH_RE.match(path) or ".." in path.split("/"):
        raise FetchError(f"bad folder path {path!r}")


async def _read_tree(repo: Path, sha: str, folder: str, include: list[str] | None) -> Fetched:
    prefix = folder.strip("/")
    spec = f"{sha}:{prefix}" if prefix else sha
    listing = await _git(repo, "ls-tree", "-r", "-z", "--full-tree", spec)
    got = Fetched(sha=sha)
    executables: list[str] = []
    entries = [e for e in listing.decode("utf-8", errors="replace").split("\0") if e]
    if len(entries) > MAX_ENTRIES:
        raise FetchError(f"{len(entries)} files: more than a skill folder holds")
    for entry in entries:
        meta, _, rel = entry.partition("\t")
        mode, kind, blob = meta.split()
        if include is not None and rel not in include:
            continue
        if kind != "blob" or mode == "120000":
            got.skipped.append(f"{rel} ({'symlink' if mode == '120000' else kind})")
            continue
        size = int((await _git(repo, "cat-file", "-s", blob)).strip() or 0)
        if size > MAX_BLOB:
            got.skipped.append(f"{rel} ({size} bytes)")
            got.files[rel] = "\x00"  # recorded as binary/oversize: intake refuses it
            continue
        data = await _git(repo, "cat-file", "blob", blob)
        try:
            got.files[rel] = data.decode("utf-8")
        except UnicodeDecodeError:
            got.files[rel] = "\x00"
        if mode == "100755":
            executables.append(rel)
    if include is not None:
        missing = sorted(set(include) - set(got.files))
        if missing:
            raise FetchError(f"not in the folder at that sha: {', '.join(missing)}")
    got.executables = tuple(executables)
    return got


async def fetch(
    source_repo: str,
    sha: str,
    folder: str = "",
    *,
    include: list[str] | None = None,
    local_path: Path | None = None,
) -> Fetched:
    """The folder's files at *sha* (``include``: only these relative paths)."""
    check_source(source_repo, folder)
    if source_repo.startswith("local:"):
        if local_path is None or not Path(local_path, ".git").exists():
            raise FetchError(f"{source_repo}: no such registered repository")
        full = await _git(Path(local_path), "rev-parse", "--verify", f"{sha}^{{commit}}")
        full_sha = full.decode().strip()
        return await _read_tree(Path(local_path), full_sha, folder, include)
    if not SHA_RE.match(sha):
        raise FetchError("a GitHub source needs the full 40-hex commit sha")
    owner, repo = _REPO_RE.match(source_repo).groups()  # type: ignore[union-attr]
    tmp = Path(tempfile.mkdtemp(prefix="lg-skill-"))
    try:
        await _git(tmp, "init", "--quiet", "--bare", ".")
        await _git(
            tmp, "fetch", "--quiet", "--depth", "1", "--no-tags",
            f"https://github.com/{owner}/{repo}.git", sha, timeout=180,
        )  # fmt: skip
        return await _read_tree(tmp, sha, folder, include)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
