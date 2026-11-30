"""The morning report's words: facts in, a summary, lines and "needs you" out. Pure."""

from __future__ import annotations

from typing import Any

MAX_TITLES = 3


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def _titles(items: list[str]) -> str:
    shown = ", ".join(items[:MAX_TITLES])
    more = len(items) - MAX_TITLES
    return shown + (f" and {more} more" if more > 0 else "")


def _night_shift(facts: dict[str, Any], lines: list[str], needs: list[str]) -> None:
    ns = facts["night_shift"]
    night = (
        f"Night shift: {ns['merged']} merged, {ns['waiting']} waiting, "
        f"{ns['failed']} failed, {ns['dismissed']} dismissed"
    )
    extras = []
    if ns.get("no_changes"):
        extras.append(f"{ns['no_changes']} with no changes needed")
    if ns.get("queued"):
        extras.append(f"{ns['queued']} queued")
    lines.append(night + (f" ({', '.join(extras)})." if extras else "."))
    failed = facts.get("failed_titles") or []
    if failed:
        needs.append(f"{_plural(len(failed), 'night-shift task')} failed: {_titles(failed)}.")


def _breakers(br: dict[str, Any], lines: list[str], needs: list[str]) -> None:
    if br["tripped"]:
        lines.append(f"Breakers: {_plural(br['tripped'], 'breaker')} tripped.")
    else:
        lines.append("Breakers: none tripped.")
    if br["open"]:
        needs.append(f"Automation paused until you reset it: {_titles(br['open'])}.")


def _health_checks(checks: list[dict], lines: list[str], needs: list[str]) -> None:
    if not checks:
        lines.append("Health check: none ran.")
    for c in checks:
        lines.append(f"{c['name']}: {c['outcome']}.")
        if c.get("bad"):
            needs.append(f"{c['name']} {c['outcome']}.")


def _images(img: dict[str, Any], lines: list[str], needs: list[str]) -> None:
    status = img["status"]
    if status == "healthy":
        lines.append(f"Sandbox images: all {img['total']} present.")
    elif status == "degraded":
        missing = img.get("missing") or []
        what = f"missing {_titles(missing)}" if missing else "Docker unreachable"
        lines.append(f"Sandbox images: {what}.")
        needs.append(f"Sandbox images {what}; sandboxed dev tasks fail until fixed.")
    elif status == "disabled":
        lines.append("Sandbox images: no sandbox configured.")
    else:
        lines.append("Sandbox images: not checked.")


def _keep_sample(ks: dict[str, Any], lines: list[str], needs: list[str]) -> None:
    if not ks["due"]:
        return
    n = ks.get("unanswered") or 0
    lines.append(f"Keep sample: {_plural(n, 'task')} to answer." if n else "Keep sample: due.")
    needs.append(
        "This week's keep-or-not sample is ready: answer it in race-app (Settings, Automation)."
    )


def _external(checks: list[dict], lines: list[str], needs: list[str]) -> None:
    for c in checks:
        if c.get("stale"):
            lines.append(f"{c['name']}: no result in the last day.")
            needs.append(f"{c['name']} did not run last night; check its timer.")
        elif c.get("ok"):
            lines.append(f"{c['name']}: {c['summary']}.")
        else:
            lines.append(f"{c['name']}: failed, {c['summary']}.")
            needs.append(f"{c['name']} failed: {c['summary']}.")


def compose(facts: dict[str, Any]) -> dict[str, Any]:
    """``{"summary", "lines", "needs_you"}`` for the facts collect() gathered."""
    lines: list[str] = []
    needs: list[str] = []
    _night_shift(facts, lines, needs)
    _breakers(facts["breakers"], lines, needs)
    _health_checks(facts["health_checks"], lines, needs)
    rel = facts["releases"]
    lines.append(f"Releases: {_titles([r['tag'] for r in rel])}." if rel else "Releases: none.")
    _images(facts["images"], lines, needs)
    _keep_sample(facts["keep_sample"], lines, needs)
    _external(facts.get("external_checks") or [], lines, needs)
    if not needs:
        head = "Nothing needs you."
    elif len(needs) == 1:
        head = "1 thing needs you."
    else:
        head = f"{len(needs)} things need you."
    return {"summary": f"{head} {lines[0]}"[:300], "lines": lines, "needs_you": needs}
