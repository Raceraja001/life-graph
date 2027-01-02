"""Read a web page's text for an agent or a research job.

Two readers, picked by ``settings.web_reader``:

- ``plain`` (default): :func:`safe_fetch.fetch` and tags stripped — one HTTP
  request, no JavaScript.
- ``blood``: Blood Browser (context-dot-dev/blood-browser) renders the page,
  JavaScript included, and returns Markdown. It runs in a throwaway container:
  read-only, non-root, no capabilities, 512 MB, none of our folders, on the
  ``lg-webreader`` Docker network, whose firewall (deploy/webreader) lets it
  reach the public internet only. If it fails or returns nothing, the page is
  read the plain way instead.

Either way :func:`safe_fetch.check_url` runs first, so a URL that points at
a private address is refused before any reader sees it. Hosts in
``fetch_allow_hosts`` (self-hosted services on the LAN) are always read the
plain way: the Blood box cannot reach them by design.

Every read can be logged as one JSON line (``settings.web_reader_log``) so the
2027-01 trial can compare the two readers.
"""

from __future__ import annotations

import asyncio
import html
import json
import logging
import re
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from urllib.parse import urlsplit

from life_graph.config import settings
from life_graph.services import safe_fetch

logger = logging.getLogger(__name__)

MAX_OUTPUT_BYTES = 2_000_000
MIN_TEXT_CHARS = 40  # less than this from Blood counts as "returned nothing"
_SCRIPTS = re.compile(r"<(script|style|noscript)[^>]*>.*?</\1>", re.DOTALL | re.IGNORECASE)
_TAGS = re.compile(r"<[^>]+>")


def page_text(markup: str) -> str:
    """Readable text of an HTML page: scripts and styles dropped, tags stripped."""
    clean = _SCRIPTS.sub(" ", markup)
    clean = _TAGS.sub(" ", clean)
    return re.sub(r"\s+", " ", html.unescape(clean)).strip()


@dataclass
class PageText:
    url: str
    text: str
    reader: str  # "blood" | "plain"
    fell_back: bool = False
    content_type: str = ""


def blood_command(url: str) -> list[str]:
    """The ``docker run`` line for one page (no shell; the URL is one argument)."""
    return [
        "docker",
        "run",
        "--rm",
        "-i",
        "--read-only",
        "--tmpfs",
        "/tmp",
        "--tmpfs",
        "/home/reader",
        "--memory",
        "512m",
        "--pids-limit",
        "256",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--network",
        settings.web_reader_network,
        settings.web_reader_image,
        "markdown",
        "--",
        url,
    ]


async def _read_blood(url: str) -> str:
    """Blood Browser's Markdown for ``url``; raises on any failure."""
    proc = await asyncio.create_subprocess_exec(
        *blood_command(url),
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), settings.web_reader_timeout_s)
    except TimeoutError:
        proc.kill()
        await proc.wait()
        raise RuntimeError(f"blood timed out after {settings.web_reader_timeout_s}s") from None
    if proc.returncode != 0:
        tail = err.decode("utf-8", "replace").strip().splitlines()[-1:] or ["no message"]
        raise RuntimeError(f"blood exit {proc.returncode}: {tail[0][:200]}")
    text = out[:MAX_OUTPUT_BYTES].decode("utf-8", "replace").strip()
    if len(text) < MIN_TEXT_CHARS:
        raise RuntimeError("blood returned no text")
    return text


async def _read_plain(url: str) -> tuple[str, str, str]:
    page = await safe_fetch.fetch(url)
    return page.url, page_text(page.text), page.content_type


def _log(entry: dict) -> None:
    path = settings.web_reader_log
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        logger.warning("web_reader: could not write %s", path, exc_info=True)


async def read(url: str) -> PageText:
    """The page's text. Raises FetchBlockedError for a refused URL and httpx
    errors when the plain read fails."""
    await safe_fetch.check_url(url)
    host = (urlsplit(url).hostname or "").lower()
    use_blood = settings.web_reader == "blood" and host not in safe_fetch._allowed_hosts()
    started = time.monotonic()
    entry: dict = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "host": host}
    blood_error = None
    if use_blood:
        try:
            text = await _read_blood(url)
            entry.update(
                reader="blood",
                ok=True,
                ms=int((time.monotonic() - started) * 1000),
                chars=len(text),
            )
            _log(entry)
            return PageText(url=url, text=text, reader="blood")
        except Exception as exc:  # noqa: BLE001 - any Blood failure falls back to plain
            blood_error = str(exc)[:200]
            logger.info("web_reader: blood failed for %s (%s), reading plain", host, blood_error)
    try:
        final, text, ctype = await _read_plain(url)
    except Exception as exc:
        entry.update(
            reader="plain",
            ok=False,
            ms=int((time.monotonic() - started) * 1000),
            error=type(exc).__name__,
            fell_back=use_blood,
            blood_error=blood_error,
        )
        _log(entry)
        raise
    entry.update(
        reader="plain",
        ok=True,
        ms=int((time.monotonic() - started) * 1000),
        chars=len(text),
        fell_back=use_blood,
        blood_error=blood_error,
    )
    _log(entry)
    return PageText(url=final, text=text, reader="plain", fell_back=use_blood, content_type=ctype)
