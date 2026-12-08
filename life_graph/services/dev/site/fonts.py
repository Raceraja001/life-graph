"""Fetch Google Fonts families as files, so a design never asks a font server for anything.

They come from npm's @fontsource packages (the same source new apps use), read as plain
archives: nothing is installed or run.
"""

from __future__ import annotations

import io
import logging
import re
import tarfile
from typing import TYPE_CHECKING

import httpx

from life_graph.services.design.gallery import fontsource_package

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)

REGISTRY = "https://registry.npmjs.org"
SUBSETS = ("latin", "tamil")
MAX_BYTES = 40_000_000
_FACE = re.compile(r"@font-face\s*\{[^}]*\}")
_WOFF2 = re.compile(r"url\(\./files/([\w.-]+\.woff2)\)")
_VARIABLE = ("index.css", "wght-italic.css")
_STATIC = ("400.css", "400-italic.css", "700.css")


async def _package(client: httpx.AsyncClient, name: str) -> dict[str, bytes] | None:
    """The package's css and woff2 files by name, or None when there is no such package."""
    meta = await client.get(f"{REGISTRY}/{name.replace('/', '%2F')}/latest")
    if meta.status_code == 404:
        return None
    meta.raise_for_status()
    url = str(meta.json()["dist"]["tarball"])
    if not url.startswith(f"{REGISTRY}/"):
        return None
    archive = await client.get(url)
    archive.raise_for_status()
    if len(archive.content) > MAX_BYTES:
        return None
    files: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(archive.content), mode="r:gz") as tar:
        for member in tar:
            rel = member.name.removeprefix("package/")
            if member.isfile() and re.fullmatch(r"(files/)?[\w.-]+\.(css|woff2)", rel):
                handle = tar.extractfile(member)
                files[rel.removeprefix("files/")] = handle.read() if handle else b""
    return files


def faces(files: dict[str, bytes], variable: bool) -> tuple[str, set[str]]:
    """The @font-face rules worth keeping, and the font files they use."""
    css, used = [], set()
    for sheet in _VARIABLE if variable else _STATIC:
        for face in _FACE.findall(files.get(sheet, b"").decode("utf-8", "replace")):
            found = _WOFF2.search(face)
            if not found or found[1] not in files:
                continue
            if not any(f"-{s}-" in found[1] and f"-{s}-ext-" not in found[1] for s in SUBSETS):
                continue
            used.add(found[1])
            css.append(re.sub(r"src:[^;]*;", f"src: url({found[1]}) format('woff2');", face))
    return "\n".join(css), used


async def add(families: list[str], dest: Path) -> list[str]:
    """Write the families and ``fonts.css`` to *dest*; the families that could not be had."""
    dest.mkdir(parents=True, exist_ok=True)
    sheets, missing = [], []
    async with httpx.AsyncClient(timeout=60, follow_redirects=False) as client:
        for family in families:
            static = fontsource_package(family)
            css = ""
            for name in (static.replace("@fontsource/", "@fontsource-variable/"), static):
                try:
                    files = await _package(client, name)
                except (httpx.HTTPError, tarfile.TarError, KeyError, ValueError) as exc:
                    logger.warning("font package %s: %s", name, exc)
                    continue
                css, used = faces(files or {}, name != static)
                for f in used:
                    (dest / f).write_bytes((files or {})[f])
                if css:
                    break
            if css:
                sheets.append(f"/* {family} */\n{css}")
            else:
                missing.append(family)
    (dest / "fonts.css").write_text("\n".join(sheets) + "\n", encoding="utf-8")
    return missing
