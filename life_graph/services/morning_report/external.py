"""External check results for the morning report: JSON files other tools drop in a folder.

Anything that runs on this host before the report (race-app's nightly live smoke test and
visual check, for example) writes one ``<name>.json`` into ``morning_report_checks_dir``
("" = ``~/.cache/life-graph/checks``)::

    {"name": "race-app live smoke", "ok": true, "summary": "all 12 checks passed",
     "finished_at": "2026-11-30T00:42:00+00:00"}

The report shows each one; a failed check, or one whose last result is older than a day
(the job stopped running), needs the owner. Read-only; a bad file is reported, never fatal.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from life_graph.config import settings

#: A result older than this did not come from last night's run.
STALE_AFTER = timedelta(hours=26)
MAX_FILES = 20
MAX_BYTES = 256 * 1024
TEXT_MAX = 200


def checks_dir() -> Path:
    if settings.morning_report_checks_dir:
        return Path(settings.morning_report_checks_dir).expanduser()
    return Path.home() / ".cache" / "life-graph" / "checks"


def _when(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        at = datetime.fromisoformat(value)
    except ValueError:
        return None
    return at if at.tzinfo else None


def _text(value: Any, fallback: str) -> str:
    out = value.strip() if isinstance(value, str) else ""
    return (out or fallback)[:TEXT_MAX]


def read_one(path: Path, now: datetime) -> dict[str, Any]:
    """``{id, name, ok, stale, summary, finished_at}`` for one result file (id: the file name)."""
    fallback = path.stem
    try:
        if path.stat().st_size > MAX_BYTES:
            raise ValueError("too large")
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("not an object")
    except (OSError, ValueError):
        return {
            "id": fallback,
            "name": fallback,
            "ok": False,
            "stale": False,
            "summary": "its result file could not be read",
            "finished_at": None,
        }
    at = _when(raw.get("finished_at"))
    stale = at is None or now - at > STALE_AFTER
    return {
        "id": fallback,
        "name": _text(raw.get("name"), fallback),
        "ok": raw.get("ok") is True and not stale,
        "stale": stale,
        "summary": _text(raw.get("summary"), "no summary"),
        "finished_at": at.isoformat() if at else None,
    }


def external_check_facts(now: datetime, root: Path | None = None) -> list[dict[str, Any]]:
    """Every ``*.json`` result in the folder, by name. A missing folder means none."""
    folder = root or checks_dir()
    try:
        files = sorted(p for p in folder.glob("*.json") if p.is_file())
    except OSError:
        return []
    return [read_one(p, now) for p in files[:MAX_FILES]]
