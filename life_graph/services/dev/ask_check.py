"""Whether the model's answer says only what the records say (pure).

race-app docs/specs/PET_BOT.md AC-2. The local model is good at wording and
bad at counting: on the owner's records it once added "sudoku also has one
task merged" to a correct answer. So counts are made here by code, and each
sentence is held against them: the number, what it counts and the project
must all agree. A doubtful answer is dropped; a wrong one must never be shown.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from life_graph.services.dev.ask_facts import Fact

MAX_ANSWER = 600
#: The scope of the counts over every project.
ALL = "all"

KIND_WORDS = {
    "needs": "waits for the owner",
    "running": "running now",
    "waiting": "waiting to start",
    "failed": "failed and still open",
    "closed": "closed after failing",
    "live": "merged",
}
#: How a sentence says each kind.
_SAYS = {
    "needs": r"waiting for you|needs? you|approv|decision|inbox",
    "running": r"running|working|active",
    "waiting": r"waiting to start|queued",
    "failed": r"fail|broke|open",
    "closed": r"closed|fail|dismiss",
    "live": r"merge|went live",
}
_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()  # noqa: SIM905
_COUNTED_ONE = re.compile(
    r"\bone(?= (?:\w+ ){0,2}(?:task|change|failure|merge|approval|release|spec|mockup|thing|item)s?\b)"
)
_QUOTED = re.compile(r"[\"“]([^\"”]{4,})[\"”]")
#: The bot claiming to have acted, which it cannot.
_CLAIMS = re.compile(
    r"\bI(?:'ve| have|'ll| will|'m| am)?\s+(?:just |now |already )?"
    r"(?:approv|reject|retr|merg|cancel|delet|deploy|start|stopp|fix)(?:e|ed|y|ied|ing|\b)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Totals:
    """Exact counts over every fact, by project and kind, and as text for the model."""

    counts: dict[str, dict[str, int]]
    text: str


def _line(counts: dict[str, int], kinds: list[str]) -> str:
    return "; ".join(f"{KIND_WORDS[k]}: {counts[k]}" for k in kinds)


def totals(facts: list[Fact]) -> Totals:
    """Counted before the list is shortened. Waiting decisions name no project."""
    scopes = {ALL: facts}
    for project in sorted({f.project for f in facts if f.project}):
        scopes[project] = [f for f in facts if f.project == project]
    counts = {
        s: {k: sum(f.kind == k for f in rows) for k in KIND_WORDS} for s, rows in scopes.items()
    }
    lines = [f"F0 | totals, last 7 days | {_line(counts[ALL], list(KIND_WORDS))}"]
    for kind, word in (
        ("needs", "waiting for the owner"),
        ("failed", "failed"),
        ("live", "merged"),
    ):
        rows = sorted((f for f in facts if f.kind == kind and f.at), key=lambda f: str(f.at))
        if rows:
            lines.append(f"F0 | newest {word} | {rows[-1].title} | {rows[-1].meta}")
            lines.append(f"F0 | oldest {word} | {rows[0].title} | {rows[0].meta}")
    for scope in list(scopes)[1:]:
        kinds = [k for k in KIND_WORDS if k != "needs"]
        lines.append(f"F0 | totals for {scope}, last 7 days | {_line(counts[scope], kinds)}")
    return Totals(counts, "\n".join(lines))


def _kinds(sentence: str) -> set[str]:
    return {k for k, says in _SAYS.items() if re.search(says, sentence, re.IGNORECASE)}


def _digits(text: str) -> str:
    """Lower case, with "two" and a counting "one" written as digits."""
    out = _COUNTED_ONE.sub("1", text.lower())
    for n, word in enumerate(_WORDS):
        if word != "one":
            out = re.sub(rf"\b{word}\b", str(n), out)
    return out


def _allowed(sentence: str, scopes: list[str], counts: dict[str, dict[str, int]]) -> set[int]:
    """The counts a sentence about *scopes* may state, for the kinds it speaks of."""
    kinds = _kinds(sentence) or set(KIND_WORDS)
    out: set[int] = set()
    for scope in scopes:
        row = counts.get(scope) or dict.fromkeys(KIND_WORDS, 0)
        out |= {row[k] for k in kinds}
        if {"failed", "closed"} <= kinds:
            out.add(row["failed"] + row["closed"])
    return out


def _numbers_hold(sentence: str, allowed: set[int], records: str) -> bool:
    """A time ("3 hours", "17:13") or an id must be in the records; the rest are counts."""
    listed = set(re.findall(r"\d+", records)) | {"7"}
    text = _digits(re.sub(r"\bF\d+\b", "", _QUOTED.sub("", sentence)))
    for m in re.finditer(r"\d+", text):
        rest, before = text[m.end() :], text[: m.start()]
        time = re.match(r"\s*(?:min|h\b|hour|day|:\d)", rest) or before.endswith(":")
        if time or len(m.group()) > 2:
            if m.group() not in listed:
                return False
        elif int(m.group()) not in allowed:
            return False
    return True


def _names_hold(sentence: str, cited: list[Fact], total_text: str) -> bool:
    """A quoted task must be one the answer points at, in the state the sentence gives it."""
    said = _kinds(_QUOTED.sub("", sentence))
    for quoted in _QUOTED.findall(sentence):
        name = quoted.lower().strip(" .,…")
        rows = [f for f in cited if name in f.title.lower()]
        if not rows and name not in total_text.lower():
            return False
        if rows and said and not said & {f.kind for f in rows}:
            return False
    return True


def grounded(
    answer: str, total: Totals, records: str, cited: list[Fact], projects: list[str]
) -> bool:
    """Whether every sentence of *answer* agrees with the records."""
    if not answer.strip() or len(answer) > MAX_ANSWER or _CLAIMS.search(answer):
        return False
    everything = f"{total.text}\n{records}"
    named = [p for p in projects if re.search(rf"\b{re.escape(p)}\b", answer, re.IGNORECASE)]
    if any(p.lower() not in everything.lower() for p in named):
        return False
    for sentence in re.split(r"(?<=[.!?])\s+", answer):
        here = [p for p in named if re.search(rf"\b{re.escape(p)}\b", sentence, re.IGNORECASE)]
        allowed = _allowed(sentence, here or named or [ALL], total.counts)
        if not _numbers_hold(sentence, allowed, everything):
            return False
        if not _names_hold(sentence, cited, total.text):
            return False
    return True
