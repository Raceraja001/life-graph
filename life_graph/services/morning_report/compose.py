"""The morning report's words: facts in, a summary, lines and "needs you" out. Pure.

Each "needs you" entry comes twice: ``needs_you`` (plain text, for Telegram and old clients) and
``needs_you_items`` (same order) with where a tap should go::

    {"kind": "task", "id": "<task id>", "label": "..."}

Kinds: ``task`` (one task's page), ``night_shift`` (the night-shift list, for several failed
tasks), ``breaker`` (automation settings, to reset it), ``keep_sample`` (this week's keep-or-not
sample), ``skills`` (the Skills card: a skill waits for the owner's acknowledgement),
``check`` (a check result; ``id`` is the external check's file name or
``sandbox-images``) and ``pr`` (a stale agent PR; ``id`` is its URL). ``id`` is present only
when there is one.
"""

from __future__ import annotations

from typing import Any

MAX_TITLES = 3

NEED_KINDS = ("task", "night_shift", "breaker", "keep_sample", "check", "pr", "skills")
#: At most this many stale PRs get a "needs you" entry of their own.
MAX_PR_NEEDS = 5


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def _titles(items: list[str]) -> str:
    shown = ", ".join(items[:MAX_TITLES])
    more = len(items) - MAX_TITLES
    return shown + (f" and {more} more" if more > 0 else "")


def _need(kind: str, label: str, target_id: str | None = None) -> dict[str, str]:
    item = {"kind": kind, "label": label}
    if target_id:
        item["id"] = str(target_id)
    return item


def _night_shift(facts: dict[str, Any], lines: list[str], needs: list[dict]) -> None:
    ns = facts["night_shift"]
    unchecked = int(ns.get("failed_checks") or 0)
    why = f" ({unchecked} failed {'its' if unchecked == 1 else 'their'} checks)"
    night = (
        f"Night shift: {ns['merged']} merged, {ns['waiting']} waiting"
        f"{why if unchecked else ''}, "
        f"{ns['failed']} failed, {ns['dismissed']} dismissed"
    )
    extras = []
    if ns.get("no_changes"):
        extras.append(f"{ns['no_changes']} with no changes needed")
    if ns.get("queued"):
        extras.append(f"{ns['queued']} queued")
    lines.append(night + (f" ({', '.join(extras)})." if extras else "."))
    tasks = facts.get("failed_tasks") or []
    failed = [t["title"] for t in tasks]
    if not failed:
        return
    label = f"{_plural(len(failed), 'night-shift task')} failed: {_titles(failed)}."
    if len(tasks) == 1:
        needs.append(_need("task", label, tasks[0]["id"]))
    else:
        needs.append(_need("night_shift", label))


def _questions(questions: list[dict[str, Any]], needs: list[dict]) -> None:
    """A task the triage gate parked with one question: tap through to that task."""
    for q in questions[:MAX_TITLES]:
        needs.append(_need("task", f"{q['title']} asks you: {q['question']}", q["id"]))
    more = len(questions) - MAX_TITLES
    if more > 0:
        needs.append(_need("night_shift", f"{_plural(more, 'more task')} asking you a question."))


def _write_caps(held: list[dict[str, Any]], lines: list[str]) -> None:
    """One line per automated source whose writes the cap held (services/memory/write_guard)."""
    for h in held:
        n = int(h.get("held") or 0)
        lines.append(
            f"Write cap: held {n} {'memory' if n == 1 else 'memories'} from "
            f"{h.get('source')} (cap {h.get('hour')}/hour, {h.get('day')}/day)."
        )


def _breakers(br: dict[str, Any], lines: list[str], needs: list[dict]) -> None:
    if br["tripped"]:
        lines.append(f"Breakers: {_plural(br['tripped'], 'breaker')} tripped.")
    else:
        lines.append("Breakers: none tripped.")
    if br["open"]:
        needs.append(
            _need("breaker", f"Automation paused until you reset it: {_titles(br['open'])}.")
        )


def _models(down: list[dict[str, Any]], lines: list[str], needs: list[dict]) -> None:
    """Coding models that are down now (services/dev/model_health.py)."""
    if not down:
        lines.append("Coding models: working.")
    for m in down:
        since = f" (since {m['since'][:16].replace('T', ' ')} UTC)" if m.get("since") else ""
        lines.append(f"{m['title']}{since}.")
        needs.append(_need("breaker", f"{m['title']}. {m['fix']}", m["key"]))


def _health_checks(checks: list[dict], lines: list[str], needs: list[dict]) -> None:
    if not checks:
        lines.append("Health check: none ran.")
    for c in checks:
        lines.append(f"{c['name']}: {c['outcome']}.")
        if c.get("bad"):
            label = f"{c['name']} {c['outcome']}."
            task_id = c.get("task_id")
            needs.append(_need("task", label, task_id) if task_id else _need("check", label))


def _images(img: dict[str, Any], lines: list[str], needs: list[dict]) -> None:
    status = img["status"]
    if status == "healthy":
        lines.append(f"Sandbox images: all {img['total']} present.")
    elif status == "degraded":
        missing = img.get("missing") or []
        what = f"missing {_titles(missing)}" if missing else "Docker unreachable"
        lines.append(f"Sandbox images: {what}.")
        needs.append(
            _need(
                "check",
                f"Sandbox images {what}; sandboxed dev tasks fail until fixed.",
                "sandbox-images",
            )
        )
    elif status == "disabled":
        lines.append("Sandbox images: no sandbox configured.")
    else:
        lines.append("Sandbox images: not checked.")


def _keep_sample(ks: dict[str, Any], lines: list[str], needs: list[dict]) -> None:
    if not ks["due"]:
        return
    n = ks.get("unanswered") or 0
    lines.append(f"Keep sample: {_plural(n, 'task')} to answer." if n else "Keep sample: due.")
    needs.append(
        _need(
            "keep_sample",
            "This week's keep-or-not sample is ready: answer it in race-app (Settings, Automation).",
        )
    )


def _external(checks: list[dict], lines: list[str], needs: list[dict]) -> None:
    for c in checks:
        if c.get("stale"):
            lines.append(f"{c['name']}: no result in the last day.")
            label = f"{c['name']} did not run last night; check its timer."
            needs.append(_need("check", label, c.get("id")))
        elif c.get("ok"):
            lines.append(f"{c['name']}: {c['summary']}.")
        else:
            lines.append(f"{c['name']}: failed, {c['summary']}.")
            needs.append(_need("check", f"{c['name']} failed: {c['summary']}.", c.get("id")))


def _skills(sk: dict[str, Any], lines: list[str], needs: list[dict]) -> None:
    """Skill status changes in the window, and skills waiting for an acknowledgement."""
    changes = sk.get("changes") or []
    if changes:
        shown = "; ".join(f"{c['skill']} -> {c['to']} ({c['reason']})" for c in changes[:3])
        more = len(changes) - 3
        lines.append(f"Skills: {shown}" + (f" and {more} more." if more > 0 else "."))
    acks = sk.get("acks") or []
    if acks:
        needs.append(
            _need(
                "skills",
                f"{_plural(len(acks), 'skill')} in quarantine to acknowledge: "
                f"{_titles(acks)} (race-app Settings, Skills).",
            )
        )


def _quality(items: list[dict[str, Any]], lines: list[str]) -> None:
    """One line per project whose nightly quality snapshot got worse; nothing when none did."""
    for q in items[:5]:
        worse = q.get("worse") or []
        shown = "; ".join(worse[:3]) + (f" and {len(worse) - 3} more" if len(worse) > 3 else "")
        lines.append(f"Quality: {q.get('project')} got worse: {shown}.")


def _agent_prs(prs: dict[str, Any], lines: list[str], needs: list[dict]) -> None:
    """Stale agent PRs (morning_report/stale_prs.py): a warning, never a close."""
    days = int(prs.get("days") or 0)
    items = prs.get("prs") or []
    if days <= 0:
        return
    if not items:
        lines.append(f"Agent PRs: none open over {days} days or with red CI.")
        return
    old = sum(1 for p in items if p.get("old"))
    red = sum(1 for p in items if p.get("red_ci"))
    parts = []
    if old:
        parts.append(f"{old} open over {days} days")
    if red:
        parts.append(f"{red} with red CI")
    lines.append(f"Agent PRs: {', '.join(parts)}.")
    for p in items[:MAX_PR_NEEDS]:
        why = []
        if p.get("old"):
            why.append(f"open {p.get('age_days')} days")
        if p.get("red_ci"):
            why.append(f"CI red ({', '.join(p['red_ci'])})")
        label = f"PR #{p.get('number')} in {p.get('repo')} {', '.join(why)}: {p.get('title')}"
        needs.append(_need("pr", label[:300], p.get("url") or None))


def _local_coding(lc: dict[str, Any] | None, lines: list[str]) -> None:
    """Code tasks that started locally: how many, landed, climbed to Claude."""
    if not lc:
        return
    n = int(lc.get("started") or 0)
    if not n:
        lines.append("Local coding: no task started locally.")
        return
    text = (
        f"Local coding: {_plural(n, 'task')} started locally, {lc.get('landed', 0)} landed "
        f"({lc.get('landed_locally', 0)} without Claude), {lc.get('climbed', 0)} climbed to Claude"
    )
    waits = int(lc.get("swap_waits") or 0)
    lines.append(text + (f", {_plural(waits, 'swap wait')}." if waits else "."))


def compose(facts: dict[str, Any]) -> dict[str, Any]:
    """``{"summary", "lines", "needs_you", "needs_you_items"}`` for the facts collect() gathered."""
    lines: list[str] = []
    needs: list[dict] = []
    _night_shift(facts, lines, needs)
    _questions(facts.get("questions") or [], needs)
    _breakers(facts["breakers"], lines, needs)
    if "models_down" in facts:
        _models(facts["models_down"], lines, needs)
    _write_caps(facts.get("write_caps") or [], lines)
    _health_checks(facts["health_checks"], lines, needs)
    rel = facts["releases"]
    lines.append(f"Releases: {_titles([r['tag'] for r in rel])}." if rel else "Releases: none.")
    _images(facts["images"], lines, needs)
    _keep_sample(facts["keep_sample"], lines, needs)
    _external(facts.get("external_checks") or [], lines, needs)
    _agent_prs(facts.get("agent_prs") or {}, lines, needs)
    _skills(facts.get("skills") or {}, lines, needs)
    _quality(facts.get("quality") or [], lines)
    _local_coding(facts.get("local_coding"), lines)
    if not needs:
        head = "Nothing needs you."
    elif len(needs) == 1:
        head = "1 thing needs you."
    else:
        head = f"{len(needs)} things need you."
    return {
        "summary": f"{head} {lines[0]}"[:300],
        "lines": lines,
        "needs_you": [n["label"] for n in needs],
        "needs_you_items": needs,
    }
