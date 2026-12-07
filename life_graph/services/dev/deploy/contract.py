"""What a repo says about building and running it.

``deploy.json`` at the repo root (optional; without it a Vite-style app is static)::

    {"kind": "server", "build": "npm run build", "start": "node server.js",
     "migrate": "node migrate.js", "migrations": "migrations", "health": "/healthz"}

A server listens on ``PORT`` and keeps its data in ``DATA_DIR``. The commands run only
inside containers; limits, networks and mounts are never taken from the repo.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Any

FILE = "deploy.json"
MAX_BYTES = 10_000
_HEALTH = re.compile(r"^/[A-Za-z0-9._~/-]{0,200}$")
_PATH = re.compile(r"^[A-Za-z0-9._/-]{1,200}$")


class ContractError(ValueError):
    """The repo cannot be deployed as it stands; the message says why."""


@dataclass(frozen=True)
class Contract:
    kind: str = "static"
    build: str | None = "npm run build"
    output: str = "dist"
    start: str | None = None
    migrate: str | None = None
    #: The folder whose changes mean "this release migrates"; unset = every release does.
    migrations: str | None = None
    health: str = "/"

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def parse(raw: dict[str, Any]) -> Contract:
    """A checked contract. Raises :class:`ContractError`."""
    unknown = sorted(set(raw) - set(Contract.__dataclass_fields__))
    if unknown:
        raise ContractError(f"{FILE} has unknown settings: {', '.join(unknown)}")
    for key, value in raw.items():
        if value is not None and not (isinstance(value, str) and 0 < len(value) <= 500):
            raise ContractError(f"{FILE}: {key} must be a short text")
    c = Contract(**raw)
    if c.kind not in ("static", "server"):
        raise ContractError(f"{FILE}: kind must be static or server")
    if c.kind == "server" and not c.start:
        raise ContractError(f"{FILE}: a server needs a start command")
    if c.kind == "static" and (c.start or c.migrate):
        raise ContractError(f"{FILE}: a static app has no start or migrate command")
    if not _HEALTH.match(c.health or ""):
        raise ContractError(f"{FILE}: health must be a path such as /healthz")
    for key in ("output", "migrations"):
        value = getattr(c, key)
        if value is None and key == "migrations":
            continue
        parts = PurePosixPath(value or "").parts
        if not _PATH.match(value or "") or not parts or ".." in parts or parts[0] == "/":
            raise ContractError(f"{FILE}: {key} must be a folder inside the repo")
    return c


def read(src: Path) -> Contract:
    """The contract of the source tree at *src*. Raises :class:`ContractError`."""
    path = src / FILE
    if path.is_symlink():
        raise ContractError(f"{FILE} must be a plain file")
    if path.is_file():
        if path.stat().st_size > MAX_BYTES:
            raise ContractError(f"{FILE} is too large")
        try:
            raw = json.loads(path.read_text("utf-8"))
        except ValueError as exc:
            raise ContractError(f"{FILE} is not valid JSON") from exc
        if not isinstance(raw, dict):
            raise ContractError(f"{FILE} must be an object")
        return parse(raw)
    if not (src / "package.json").is_file():
        raise ContractError(f"no package.json and no {FILE}: nothing says how to run this")
    return Contract()
