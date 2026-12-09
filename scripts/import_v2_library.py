"""Import the v2 library (race-app ``docs/v2/content``) into Life Graph.

The v2 library is the owner's research on agent tools, gathered in race-app:
every tool on the market it looked at (``tools/*.json``), the features it
compares them on (``features.json``), the decided debates (``debates/``),
the best picks per piece (``best.json``), the tools whose news it watches
(``watch.json``) and the last GitHub facts per repository
(``live-facts.json``). It is public tool information, not personal data.

This script copies the parts Life Graph's watchers use into one versioned
file, ``life_graph/services/tool_library/v2-library.json``, read by
``life_graph.services.tool_library``. Run it again to refresh, then commit
the file:

    python scripts/import_v2_library.py            # default source below
    python scripts/import_v2_library.py --source ~/Projects/race-app/docs/v2/content
    python scripts/import_v2_library.py --check    # exit 1 when the file is out of date

The output is stable: the same source gives the same file, so a re-import
with nothing new changes nothing.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "life_graph" / "services" / "tool_library" / "v2-library.json"
DEFAULT_SOURCE = Path.home() / "Projects" / "race-app" / "docs" / "v2" / "content"

TOOL_KEYS = (
    "id",
    "name",
    "type",
    "url",
    "repo",
    "open",
    "licence",
    "price",
    "local",
    "different",
    "weak",
    "checked",
)
FACT_KEYS = ("stars", "licence", "release", "releaseDate", "lastChange", "archived", "checked")


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _folder(path: Path) -> list[Any]:
    """Every .json file in a folder, in name order (``*.example.json`` skipped, as build.ts does)."""
    return [_json(p) for p in sorted(path.glob("*.json")) if not p.name.endswith(".example.json")]


def _source_version(source: Path) -> dict[str, str | None]:
    """The race-app commit that last changed the library, when it is a git checkout."""
    try:
        out = subprocess.run(
            ["git", "-C", str(source), "log", "-1", "--format=%h %cs", "--", "."],
            capture_output=True,
            text=True,
            timeout=20,
            check=True,
        ).stdout.split()
    except (OSError, subprocess.SubprocessError):
        return {"commit": None, "date": None}
    return {"commit": out[0], "date": out[1]} if len(out) == 2 else {"commit": None, "date": None}


def build(source: Path) -> dict[str, Any]:
    """The library as Life Graph keeps it, from the v2 ``content`` folder."""
    facts = _json(source / "live-facts.json")
    deep_cards = {card["id"] for card in _folder(source / "apps")}
    tools = []
    for tool in (t for group in _folder(source / "tools") for t in group):
        row = {k: tool.get(k) for k in TOOL_KEYS}
        row["features"] = sorted(tool.get("features") or {})
        row["deep_card"] = tool["id"] in deep_cards
        fact = facts.get(tool.get("repo") or "")
        row["facts"] = {k: fact.get(k) for k in FACT_KEYS} if fact else None
        tools.append(row)

    features = [
        {
            "id": f["id"],
            "name": f["name"],
            "what": f.get("what"),
            "piece": f.get("piece"),
            "ours": f.get("ours"),
            "ours_why": f.get("oursWhy"),
            "local": f.get("local"),
            "value": f.get("value"),
            "effort": f.get("effort"),
        }
        for f in _json(source / "features.json")
    ]
    debates = [
        {
            "id": d["id"],
            "title": d.get("title"),
            "question": d.get("question"),
            "status": d.get("status"),
            "decision": d.get("decision"),
        }
        for d in sorted(_folder(source / "debates"), key=lambda d: d.get("order", 0))
    ]
    best = [
        {
            "piece": b["piece"],
            "picks": [{k: p.get(k) for k in ("tool", "why", "source")} for p in b["picks"]],
        }
        for b in _json(source / "best.json")
    ]
    watched = [
        {k: w.get(k) for k in ("name", "tool", "watch", "where", "often", "feed")}
        for w in _json(source / "watch.json").get("tools", [])
    ]
    return {
        "source": {"path": "race-app/docs/v2/content", **_source_version(source)},
        "counts": {
            "tools": len(tools),
            "with_repo": sum(1 for t in tools if t["repo"]),
            "deep_cards": sum(1 for t in tools if t["deep_card"]),
            "features": len(features),
            "debates": len(debates),
            "decided": sum(1 for d in debates if d["decision"]),
            "watched": len(watched),
        },
        "tools": tools,
        "features": features,
        "debates": debates,
        "best": best,
        "watched": watched,
    }


def check(library: dict[str, Any]) -> list[str]:
    """Problems that would make the library wrong to use: a repeated id, a link to nothing."""
    problems = []
    ids = [t["id"] for t in library["tools"]]
    problems += [
        f"tool id {i!r} appears twice" for i in sorted({i for i in ids if ids.count(i) > 1})
    ]
    feature_ids = {f["id"] for f in library["features"]}
    for tool in library["tools"]:
        problems += [
            f"tool {tool['id']}: unknown feature {f!r}"
            for f in tool["features"]
            if f not in feature_ids
        ]
    known = set(ids)
    for entry in library["best"]:
        problems += [
            f"best.json: no tool {p['tool']!r}" for p in entry["picks"] if p["tool"] not in known
        ]
    return problems


def render(library: dict[str, Any]) -> str:
    return json.dumps(library, ensure_ascii=False, indent=1) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--check", action="store_true", help="exit 1 if the file is out of date")
    args = parser.parse_args(argv)
    source = args.source.expanduser()
    if not (source / "tools").is_dir():
        print(f"no v2 library at {source}", file=sys.stderr)
        return 2
    library = build(source)
    problems = check(library)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    text = render(library)
    if args.check:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("up to date" if same else f"{OUT.relative_to(ROOT)} is out of date")
        return 0 if same else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    changed = not OUT.exists() or OUT.read_text(encoding="utf-8") != text
    OUT.write_text(text, encoding="utf-8")
    c = library["counts"]
    print(
        f"{'wrote' if changed else 'unchanged'} {OUT.relative_to(ROOT)}: {c['tools']} tools "
        f"({c['with_repo']} on GitHub, {c['deep_cards']} deep cards), {c['features']} features, "
        f"{c['debates']} debates ({c['decided']} decided), {c['watched']} watched for news"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
