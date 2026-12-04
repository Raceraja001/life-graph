"""Dependency age for the quality trend: libyears of a project's direct dependencies.

The libyear of one dependency is the time between the release of the version
the project pins and the release of the newest version (0 when it is the
newest). Only direct dependencies are counted: ``[project].dependencies`` with
versions from ``uv.lock`` for Python, and every workspace ``package.json``'s
dependencies with versions from ``bun.lock`` or ``package-lock.json`` for
JS/TS. Release dates come from PyPI's and npm's public JSON; the files are
parsed as data, nothing in the repo runs.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import tomllib
from datetime import datetime
from typing import TYPE_CHECKING, Any

import httpx

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)

MAX_DEPS = 80
CONCURRENCY = 8
TIMEOUT = 15.0
_NAME = re.compile(r"^\s*([A-Za-z0-9_.\-]+)")
_SKIP_DIRS = {"node_modules", ".git", "dist", "build"}


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def python_pins(root: Path) -> dict[str, str]:
    """{direct dependency: version locked in uv.lock}."""
    try:
        project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
        lock = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    direct = {
        _norm(m.group(1))
        for spec in (project.get("project") or {}).get("dependencies") or []
        if (m := _NAME.match(spec))
    }
    return {
        _norm(p["name"]): str(p["version"])
        for p in lock.get("package") or []
        if _norm(p.get("name", "")) in direct and p.get("version")
    }


def _package_jsons(root: Path) -> list[Path]:
    out = []
    for path in root.rglob("package.json"):
        if not _SKIP_DIRS.intersection(path.relative_to(root).parts):
            out.append(path)
    return out[:40]


def _bun_versions(text: str) -> dict[str, str]:
    # bun.lock: "packages": { "<name>": ["<name>@<version>", ...], ... }
    return {
        m.group(1): m.group(2)
        for m in re.finditer(r'"((?:@[^"/]+/)?[^"@]+)": \["(?:@[^"/]+/)?[^"@]+@([^"]+)"', text)
    }


def js_pins(root: Path) -> dict[str, str]:
    """{direct dependency: locked version} across the workspace."""
    names: set[str] = set()
    for pj in _package_jsons(root):
        try:
            data = json.loads(pj.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for key in ("dependencies", "devDependencies"):
            names.update(n for n, v in (data.get(key) or {}).items() if "workspace:" not in str(v))
    locked: dict[str, str] = {}
    if (root / "bun.lock").is_file():
        locked = _bun_versions((root / "bun.lock").read_text(encoding="utf-8"))
    elif (root / "package-lock.json").is_file():
        try:
            pkgs = json.loads((root / "package-lock.json").read_text()).get("packages") or {}
        except (OSError, ValueError):
            pkgs = {}
        locked = {k.removeprefix("node_modules/"): v.get("version", "") for k, v in pkgs.items()}
    return {n: locked[n] for n in sorted(names) if locked.get(n)}


def _when(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


async def _pypi(client: httpx.AsyncClient, name: str, version: str) -> float | None:
    r = await client.get(f"https://pypi.org/pypi/{name}/json")
    if r.status_code != 200:
        return None
    data = r.json()
    releases = data.get("releases") or {}
    latest = (data.get("info") or {}).get("version")

    def released(v: str | None) -> datetime | None:
        files = releases.get(v or "") or []
        return _when(files[0].get("upload_time_iso_8601")) if files else None

    pinned_at, latest_at = released(version), released(latest)
    if pinned_at is None or latest_at is None:
        return None
    return max(0.0, (latest_at - pinned_at).days / 365.25)


async def _npm(client: httpx.AsyncClient, name: str, version: str) -> float | None:
    r = await client.get(f"https://registry.npmjs.org/{name.replace('/', '%2F')}")
    if r.status_code != 200:
        return None
    data = r.json()
    times = data.get("time") or {}
    latest = (data.get("dist-tags") or {}).get("latest")
    pinned_at, latest_at = _when(times.get(version)), _when(times.get(latest))
    if pinned_at is None or latest_at is None:
        return None
    return max(0.0, (latest_at - pinned_at).days / 365.25)


async def measure(root: Path) -> dict[str, Any]:
    """``{"libyears", "outdated", "measured", "oldest": [...]}`` or {} with nothing to measure."""
    jobs = [("pypi", n, v) for n, v in python_pins(root).items()]
    jobs += [("npm", n, v) for n, v in js_pins(root).items()]
    jobs = jobs[:MAX_DEPS]
    if not jobs:
        return {}
    sem = asyncio.Semaphore(CONCURRENCY)
    ages: list[tuple[str, float]] = []
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:

        async def one(kind: str, name: str, version: str) -> None:
            async with sem:
                try:
                    fetch = _pypi if kind == "pypi" else _npm
                    age = await fetch(client, name, version)
                except (httpx.HTTPError, ValueError):
                    return
                if age is not None:
                    ages.append((name, age))

        await asyncio.gather(*(one(*j) for j in jobs))
    ages.sort(key=lambda a: -a[1])
    return {
        "libyears": round(sum(a for _, a in ages), 2),
        "outdated": sum(1 for _, a in ages if a > 0),
        "measured": len(ages),
        "direct": len(jobs),
        "oldest": [{"name": n, "years": round(a, 2)} for n, a in ages[:5] if a > 0],
    }
