"""Layer 3: the nightly quality snapshot per project, and what got worse.

For each active project with a repository, :func:`snapshot_project` measures
the base branch's head (``git archive`` into a temporary directory, so local
edits in the checkout never count): complexity, duplication, function and
file sizes and each gate's existing debt through the quality probe, coverage
from a report the project left in its checkout (if any is under a week old),
and the dependency age (:mod:`.deps_age`). One row in ``quality_snapshots``.

:func:`regressions` compares a project's last two snapshots; the morning
report shows one line per project that got worse.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

from sqlalchemy import select

from life_graph.config import settings
from life_graph.models.db import Project, QualitySnapshot
from life_graph.services.dev.quality import deps_age, runner
from life_graph.services.dev.quality.config import CODE_SUFFIXES, QualityConfig, from_registry
from life_graph.services.dev.quality.gates import DEFAULT_ARCH_PATHS, OSV_FILES, find_arch_config

logger = logging.getLogger(__name__)

COVERAGE_MAX_AGE_DAYS = 7
GIT_TIMEOUT = 120
#: (metric, label, direction, threshold): direction +1 = higher is worse.
WATCHED: tuple[tuple[str, str, int, float], ...] = (
    ("complexity_max", "max complexity", 1, 0),
    ("complexity_excess", "complexity over the limit", 1, 0),
    ("duplication_pct", "duplication %", 1, 0.05),
    ("coverage_pct", "coverage %", -1, 0.5),
    ("dependency_libyears", "dependency libyears", 1, 0.5),
    ("files_over_size", "files over the size limit", 1, 0),
    ("functions_over_length", "functions over the length limit", 1, 0),
)


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        timeout=GIT_TIMEOUT,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {proc.stderr.strip()[-300:]}")
    return proc.stdout


def base_branch(project: dict[str, Any]) -> str:
    meta = project.get("scan_metadata") or {}
    return str(meta.get("base_branch") or project.get("git_branch") or "main")


def resolve_commit(repo: Path, branch: str) -> str:
    """The branch's head: the newer of the local branch and ``origin/<branch>``.

    A developer checkout's local branch can lag far behind origin (life-graph's
    did, 2026-12-04: the first snapshot measured a commit 45 behind), while a
    local-merge project's origin lags behind the local branch. When one contains
    the other the descendant wins; when they diverged, the local branch.
    """
    found: dict[str, str] = {}
    for ref in (branch, f"origin/{branch}"):
        with contextlib.suppress(RuntimeError):
            found[ref] = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").strip()
    local, remote = found.get(branch), found.get(f"origin/{branch}")
    if local and remote and local != remote:
        with contextlib.suppress(RuntimeError):
            git(repo, "merge-base", "--is-ancestor", local, remote)
            return remote
        return local
    head = local or remote
    if head:
        return head
    raise RuntimeError(f"branch {branch!r} not found in {repo}")


def export_tree(repo: Path, commit: str, dest: Path) -> None:
    """``git archive <commit>`` unpacked into *dest* (tracked files only)."""
    archive = dest.parent / "tree.tar"
    with archive.open("wb") as fh:
        proc = subprocess.run(
            ["git", "-C", str(repo), "archive", "--format=tar", commit],
            stdout=fh,
            stderr=subprocess.PIPE,
            timeout=GIT_TIMEOUT,
        )
    if proc.returncode != 0:
        raise RuntimeError(f"git archive failed: {proc.stderr.decode()[-300:]}")
    with tarfile.open(archive) as tar:
        tar.extractall(dest, filter="data")
    archive.unlink()


# ── coverage left by the project's own test runs ───────────


def coverage_pct(repo: Path) -> float | None:
    """Line coverage from a fresh report in the checkout: coverage.xml (Cobertura),
    coverage/coverage-summary.json (istanbul) or coverage/lcov.info. None if none."""
    now = time.time()
    candidates = [
        repo / "coverage.xml",
        repo / "coverage" / "coverage-summary.json",
        repo / "coverage" / "lcov.info",
    ]
    for path in candidates:
        try:
            if not path.is_file() or now - path.stat().st_mtime > COVERAGE_MAX_AGE_DAYS * 86400:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if path.suffix == ".xml":
            m = re.search(r'<coverage[^>]*\sline-rate="([0-9.]+)"', text)
            if m:
                return round(float(m.group(1)) * 100, 2)
        elif path.suffix == ".json":
            import json

            with contextlib.suppress(ValueError, KeyError, TypeError):
                return round(float(json.loads(text)["total"]["lines"]["pct"]), 2)
        else:
            found = sum(int(x) for x in re.findall(r"^LF:(\d+)", text, re.M))
            hit = sum(int(x) for x in re.findall(r"^LH:(\d+)", text, re.M))
            if found:
                return round(hit / found * 100, 2)
    return None


# ── metrics from the probe's output ───────────────────────


def summarise(out: dict[str, Any], cfg: QualityConfig) -> tuple[dict, dict]:
    """(metrics, debt) from a ``snapshot`` probe result."""
    rows = out.get("lizard") or []
    ccn = [r["ccn"] for r in rows]
    lines = out.get("lines") or {}
    over_size = sorted(
        ((p, n) for p, n in lines.items() if (lim := cfg.file_limit(p)) and n > lim),
        key=lambda x: -x[1],
    )
    long_fns = [r for r in rows if r["length"] > cfg.function_lines]
    complex_fns = sorted((r for r in rows if r["ccn"] > cfg.ccn_limit), key=lambda r: -r["ccn"])
    dup = out.get("jscpd") or {}
    metrics: dict[str, Any] = {
        "files": out.get("files"),
        "functions": len(rows),
        "complexity_max": max(ccn, default=0),
        "complexity_total": sum(ccn),
        "complexity_excess": sum(max(0, c - cfg.ccn_limit) for c in ccn),
        "functions_over_ccn": len(complex_fns),
        "functions_over_length": len(long_fns),
        "files_over_size": len(over_size),
        "duplication_pct": round(dup["percentage"], 2)
        if dup.get("percentage") is not None
        else None,
        "duplicated_lines": dup.get("duplicated_lines"),
        "size_offenders": [{"file": p, "lines": n} for p, n in over_size[:10]],
        "most_complex": [
            {"file": r["path"], "line": r["line"], "name": r["name"], "ccn": r["ccn"]}
            for r in complex_fns[:10]
        ],
    }
    debt: dict[str, Any] = {
        "security_patterns": len(out["semgrep"]) if "semgrep" in out else None,
        "secrets": len(out["gitleaks"]) if "gitleaks" in out else None,
        "architecture": len(out["arch"]) if "arch" in out else None,
        "complexity": len(complex_fns),
        "size": len(over_size) + len(long_fns),
        "duplication_clones": dup.get("clones"),
    }
    return metrics, debt


def _lockfiles(tree: Path, dest: Path) -> int:
    n = 0
    for path in tree.rglob("*"):
        rel = path.relative_to(tree)
        if path.name in OSV_FILES and path.is_file() and "node_modules" not in rel.parts:
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            n += 1
    return n


async def _vulnerable_packages(tree: Path, cfg: QualityConfig) -> tuple[int | None, str | None]:
    scan = Path(tempfile.mkdtemp(prefix="lg-quality-osv-"))
    try:
        (scan / "base").mkdir()
        if not _lockfiles(tree, scan / "head"):
            return 0, None
        out = await runner.probe(
            "osv", {"licences": list(cfg.licences)}, tree, scan_dir=scan, network=True,
            timeout=settings.quality_trends_timeout,
        )  # fmt: skip
        return len({(v["package"], v["version"]) for v in out["head"]["vulns"]}), None
    except runner.QualityUnavailableError as exc:
        return None, str(exc)[:300]
    finally:
        shutil.rmtree(scan, ignore_errors=True)


async def measure_tree(tree: Path, cfg: QualityConfig) -> dict[str, Any]:
    """Run the snapshot probe on an exported tree: {"metrics", "debt", "errors"}."""
    job: dict[str, Any] = {"suffixes": list(CODE_SUFFIXES), "exclude": list(cfg.exclude)}

    def read(name: str) -> str | None:
        p = tree / name
        return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else None

    arch = find_arch_config(read, ["x.py", "x.ts"])
    config_dir = Path(tempfile.mkdtemp(prefix="lg-quality-cfg-"))
    try:
        if arch:
            (config_dir / arch["config"]).write_text(arch["text"], encoding="utf-8")
            job["arch"] = {
                "kind": arch["kind"],
                "config": arch["config"],
                "paths": list(cfg.architecture_paths or DEFAULT_ARCH_PATHS),
            }
        out = await runner.probe(
            "snapshot", job, tree, config_dir=config_dir, timeout=settings.quality_trends_timeout
        )
    finally:
        shutil.rmtree(config_dir, ignore_errors=True)
    metrics, debt = summarise(out, cfg)
    errors = dict(out.get("errors") or {})
    debt["vulnerable_packages"], osv_error = await _vulnerable_packages(tree, cfg)
    if osv_error:
        errors["osv"] = osv_error
    return {"metrics": metrics, "debt": debt, "errors": errors}


async def snapshot_project(session_factory, tenant_id: str, project: dict[str, Any]) -> dict:
    """Measure one project now and store the snapshot. Returns the stored row as a dict."""
    repo = Path(project["path"])
    meta = project.get("scan_metadata") or {}
    cfg = from_registry(meta.get("quality_gates"))
    commit = await asyncio.to_thread(resolve_commit, repo, base_branch(project))
    work = Path(tempfile.mkdtemp(prefix="lg-quality-snap-"))
    try:
        tree = work / "tree"
        tree.mkdir()
        await asyncio.to_thread(export_tree, repo, commit, tree)
        measured = await measure_tree(tree, cfg)
        try:
            age = await deps_age.measure(tree)
        except Exception as exc:  # noqa: BLE001 -- one metric never stops the snapshot
            age, measured["errors"]["dependency_age"] = {}, str(exc)[:300]
    finally:
        shutil.rmtree(work, ignore_errors=True)
    metrics = measured["metrics"]
    metrics["coverage_pct"] = coverage_pct(repo)
    metrics["dependency_libyears"] = age.get("libyears")
    metrics["dependencies_outdated"] = age.get("outdated")
    metrics["dependencies_measured"] = age.get("measured")
    metrics["oldest_dependencies"] = age.get("oldest") or []
    row = QualitySnapshot(
        id=uuid.uuid4(),
        tenant_id=tenant_id,
        project_id=uuid.UUID(str(project["id"])),
        commit=commit,
        metrics=metrics,
        debt=measured["debt"],
        errors=measured["errors"],
    )
    async with session_factory() as session:
        session.add(row)
        await session.commit()
        await session.refresh(row)
    return to_dict(row, project.get("name"))


def to_dict(row: QualitySnapshot, project_name: str | None = None) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "project_id": str(row.project_id),
        "project": project_name,
        "taken_at": row.taken_at.isoformat() if row.taken_at else None,
        "commit": row.commit,
        "metrics": row.metrics,
        "debt": row.debt,
        "errors": row.errors,
    }


def regressions(latest: dict[str, Any], previous: dict[str, Any] | None) -> list[str]:
    """What got worse from *previous* to *latest* ('max complexity 31 -> 34')."""
    if not previous:
        return []
    worse = []
    lm, pm = latest.get("metrics") or {}, previous.get("metrics") or {}
    for key, label, direction, threshold in WATCHED:
        now, before = lm.get(key), pm.get(key)
        if now is None or before is None:
            continue
        if (now - before) * direction > threshold:
            worse.append(f"{label} {before} -> {now}")
    ld, pd = latest.get("debt") or {}, previous.get("debt") or {}
    for key in sorted(ld):
        now, before = ld.get(key), pd.get(key)
        if isinstance(now, int) and isinstance(before, int) and now > before:
            worse.append(f"{key.replace('_', ' ')} debt {before} -> {now}")
    return worse


async def recent(session, tenant_id: str, project_id: uuid.UUID, limit: int = 2) -> list[dict]:
    rows = (
        (
            await session.execute(
                select(QualitySnapshot)
                .where(
                    QualitySnapshot.tenant_id == tenant_id,
                    QualitySnapshot.project_id == project_id,
                )
                .order_by(QualitySnapshot.taken_at.desc())
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    return [to_dict(r) for r in rows]


async def project_regressions(session, tenant_id: str) -> list[dict[str, Any]]:
    """For the morning report: each active project whose last snapshot got worse."""
    projects = (
        (
            await session.execute(
                select(Project).where(Project.tenant_id == tenant_id, Project.is_active.is_(True))
            )
        )
        .scalars()
        .all()
    )
    out = []
    for p in projects:
        snaps = await recent(session, tenant_id, p.id, 2)
        if len(snaps) == 2 and (worse := regressions(snaps[0], snaps[1])):
            out.append({"project": p.name, "worse": worse, "taken_at": snaps[0]["taken_at"]})
    return out
