"""Screenshots for the site flow, taken by shoot.cjs in the UI verifier image.

Our own pages are served inside the container, which has no network. Admired public sites
are opened through the runtime's egress proxy, which refuses every private address; that
browser has no host folder but its output and no secret.
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import re
import shutil
import uuid
from pathlib import Path
from typing import Any

from life_graph.config import settings
from life_graph.services.dev import sandbox
from life_graph.services.dev.deploy import host
from life_graph.services.dev.task_runtime import runtime

SCRIPT = Path(__file__).with_name("shoot.cjs")
WIDTHS = (390, 1440)
MAX_PAGE_BYTES = 2_000_000
_MARK = "SITE_SHOTS "


class ShotError(Exception):
    """No pictures could be taken; the message says why."""


async def _shoot(
    plan: dict[str, Any], out: Path, mounts: list[str], network: str, name: str
) -> list[dict[str, Any]]:
    out.mkdir(parents=True, exist_ok=True)
    tools = out.parent / f".shoot-{uuid.uuid4().hex[:8]}"
    tools.mkdir()
    try:
        shutil.copyfile(SCRIPT, tools / "shoot.cjs")
        (tools / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        code, text = await host.run(
            ["docker", "run", "--rm", "--name", name, "--network", network, "--read-only",
             "--tmpfs", "/tmp:rw,size=1g", "--cap-drop", "ALL",
             "--security-opt", "no-new-privileges", "--pids-limit", "512", "--memory", "2g",
             "--cpus", "2", "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
             "-v", f"{tools}:/tools:ro", "-v", f"{out}:/out", *mounts, "--entrypoint", "node",
             settings.verifier_sandbox_ui_image, "/tools/shoot.cjs", "/tools/plan.json"],
            timeout=600,
        )  # fmt: skip
    finally:
        shutil.rmtree(tools, ignore_errors=True)
    line = next((ln for ln in text.splitlines() if ln.startswith(_MARK)), None)
    if line is None:
        await host.remove_container(name)
        raise ShotError(f"the pages could not be photographed (exit {code}): {text[-300:]}")
    return json.loads(line[len(_MARK) :])["pages"]


async def own_pages(
    root: Path, pages: list[dict[str, str]], out: Path, positions: int = 5
) -> list[dict[str, Any]]:
    """Photograph and check pages (``{id, path}``) of the static folder *root*."""
    plan = {"root": "/site", "axe": True, "positions": positions, "widths": WIDTHS, "pages": pages}
    name = f"lg-site-shots-{uuid.uuid4().hex[:12]}"
    return await _shoot(plan, out, ["-v", f"{root}:/site:ro"], "none", name)


async def public_sites(sites: list[dict[str, str]], out: Path) -> list[dict[str, Any]]:
    """Photograph public sites (``{id, url}``)."""
    try:
        async with runtime.public_web() as egress:
            plan = {"positions": 3, "widths": WIDTHS, "pages": sites, "proxy": egress.proxy_url}
            return await _shoot(plan, out, [], egress.network, egress.container)
    except sandbox.SandboxUnavailableError as exc:
        raise ShotError(str(exc)) from exc


def usable(page: dict[str, Any]) -> bool:
    """Did a public site really open (not an error, a block page or an empty one)?"""
    text = int((page.get("facts") or {}).get("text") or 0)
    return bool(page["shots"]) and page.get("status") == 200 and text > 400


def problems(pages: list[dict[str, Any]]) -> list[str]:
    """What the checks found on our own pages, in plain words ([] = nothing)."""
    out: list[str] = []
    for p in pages:
        at = f"{p['id']} at {p['width']}px"
        facts = p.get("facts") or {}
        if p.get("error"):
            out.append(f"{at}: {p['error']}")
        out += [f"{at}: script error: {e}" for e in p.get("errors", [])[:3]]
        out += [f"{at}: did not load: {f}" for f in sorted(set(p.get("failed", [])))[:5]]
        out += [f"{at}: link goes nowhere: {b}" for b in p.get("broken", [])[:10]]
        out += [f"{at}: picture missing: {i}" for i in facts.get("images", [])[:5]]
        out += [f"{at}: accessibility: {a}" for a in p.get("axe", [])[:6]]
        if facts.get("overflow", 0) > 1:
            out.append(f"{at}: the page scrolls sideways by {facts['overflow']}px")
        if p.get("bytes", 0) > MAX_PAGE_BYTES:
            out.append(f"{at}: the page weighs {p['bytes'] / 1e6:.1f} MB (limit 2 MB)")
    return out


_CSS_LINK = re.compile(r"<link\b[^>]*\brel=[\"']?stylesheet[^>]*>", re.I)
_ATTR = re.compile(r"\b(href|src)=(\"[^\"]*\"|'[^']*')", re.I)
_SCRIPT = re.compile(r"<script\b([^>]*)\bsrc=(\"[^\"]*\"|'[^']*')([^>]*)>\s*</script>", re.I)
_URL = re.compile(r"url\(\s*([\"']?)([^\"')]+)\1\s*\)")
_IMPORT = re.compile(r"@import\s+(?:url\()?\s*[\"']?([^\"')\s;]+)[\"']?\s*\)?\s*;")


def _local(root: Path, base: Path, ref: str) -> Path | None:
    ref = ref.split("#")[0].split("?")[0]
    if not ref or ":" in ref or ref.startswith("//"):
        return None
    path = ((root / ref.lstrip("/")) if ref.startswith("/") else (base / ref)).resolve()
    return path if path.is_relative_to(root.resolve()) and path.is_file() else None


def _data(path: Path) -> str:
    kind = "font/woff2" if path.suffix == ".woff2" else mimetypes.guess_type(path.name)[0]
    body = base64.b64encode(path.read_bytes()).decode()
    return f"data:{kind or 'application/octet-stream'};base64,{body}"


def _css(root: Path, sheet: Path, depth: int = 0) -> str:
    def imported(m: re.Match) -> str:
        path = _local(root, sheet.parent, m[1])
        return _css(root, path, depth + 1) if path and depth < 4 else ""

    text = _IMPORT.sub(imported, sheet.read_text("utf-8", "replace"))
    return _inline_urls(root, sheet.parent, text)


def _inline_urls(root: Path, base: Path, css: str) -> str:
    def swap(m: re.Match) -> str:
        path = _local(root, base, m[2])
        return f'url("{_data(path)}")' if path else m[0]

    return _URL.sub(swap, css)


def single_file(root: Path, page: str = "index.html") -> bytes:
    """The page with its styles, scripts, fonts and pictures inside it, for a live preview."""
    file = root / page
    html = file.read_text("utf-8", "replace")

    def sheet(m: re.Match) -> str:
        href = next((v[1:-1] for k, v in _ATTR.findall(m[0]) if k.lower() == "href"), "")
        path = _local(root, file.parent, href)
        return f"<style>{_css(root, path)}</style>" if path else m[0]

    def script(m: re.Match) -> str:
        path = _local(root, file.parent, m[2][1:-1])
        if path is None:
            return m[0]
        # An inline script never waits for the page (defer), so it goes in as a data URL.
        body = base64.b64encode(path.read_bytes()).decode()
        return f'<script{m[1]}src="data:text/javascript;base64,{body}"{m[3]}></script>'

    def picture(m: re.Match) -> str:
        path = _local(root, file.parent, m[2][1:-1])
        if path is None or path.suffix in (".html", ".css", ".js", ".mjs"):
            return m[0]
        return f'{m[1]}="{_data(path)}"'

    def style(m: re.Match) -> str:
        return m[1] + _inline_urls(root, file.parent, m[2]) + m[3]

    html = re.sub(r"(<style\b[^>]*>)(.*?)(</style>)", style, html, flags=re.S | re.I)
    html = _CSS_LINK.sub(sheet, html)
    html = _SCRIPT.sub(script, html)
    return _ATTR.sub(picture, html).encode("utf-8")
