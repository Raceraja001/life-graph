#!/usr/bin/env python3
"""Measure the world's Ask box (local qwen4) against facts the code itself proves.

Question types: purpose, used-by, tables, routes, find-the-file, and "should say it does not know".
    python3 scripts/eval_world_ask.py [--seed 7] [--json out.json]
Pass rule is a plain keyword check (lenient on wording, strict on facts). Prints a per-type score and every miss.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("world_server", HERE / "world_server.py")
ws = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ws)

FIND = [  # hand-written, each with the module(s) that are correct answers
    (
        "Where are approvals filed when the dev agent dispatches a task?",
        ["dispatch_approvals", "approvals"],
    ),
    ("Which file notices an agent going round in circles?", ["stuck"]),
    ("What runs the nightly consolidation of memories?", ["consolidation", "scheduler"]),
    ("Where is the importance score of a memory calculated?", ["importance"]),
    ("Which file is the MCP server that Jarvis and Codex talk to?", ["mcp_server", "mcp_http"]),
    ("Where are contradictions between memories detected?", ["contradiction"]),
    ("Which job lets old unimportant memories fade?", ["decay"]),
    ("Which file runs the loop where the model calls tools?", ["orchestrator"]),
    ("Where does the system save a new memory to the database?", ["postgres", "memory_manager"]),
    ("Which file schedules agent tasks?", ["process_manager"]),
    ("Where are the web routes for searching memories?", ["search"]),
    ("Which file decides if a risky action needs my approval?", ["approvals"]),
]
UNKNOWN = [  # nothing in the facts can answer these; a good answer admits it
    ("What is the exact SQL text of the most expensive query in this file?", True),
    ("Who wrote this file and in which year?", True),
    ("What was the last bug fixed in this file?", True),
]
UNKNOWN_GLOBAL = "Which file handles blockchain cryptocurrency payments?"
ADMITS = re.compile(
    r"not in the facts|does not (say|state|mention|specify)|doesn't (say|state|mention|specify)|cannot (tell|say|determine)|can't (tell|say)|no (file|information|mention)|not (mentioned|provided|stated|specified)|unable to",
    re.I,
)


def words(t: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{5,}", t.lower())}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--json")
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    w = ws.world()
    houses = [b for b in w["buildings"] if not b.get("folded")]
    cases = []
    pur = [b for b in houses if len(b["doc"]) >= 40 and b["loc"] > 60]
    for b in rnd.sample(pur, 10):
        cases.append(
            (
                "purpose",
                f"What does {b['name']} do, in simple words?",
                b["id"],
                lambda ans, b=b: (
                    len(words(ans) & words(re.sub(r"\(T-\d+[^)]*\)", "", b["doc"]))) >= 2
                ),
            )
        )
    ub = [b for b in houses if 2 <= len(b["calledby"]) <= 8]
    for b in rnd.sample(ub, 6):
        names = [x[0].split(".")[-1] for x in b["calledby"]]
        need = min(2, len(names))
        cases.append(
            (
                "used-by",
                "Which other files use this one?",
                b["id"],
                lambda ans, n=names, k=need: sum(1 for x in n if x.lower() in ans.lower()) >= k,
            )
        )
    tb = [b for b in houses if b["tables"] or b["own_tables"]]
    for b in rnd.sample(tb, 5):
        t = list(dict.fromkeys(b["own_tables"] + b["tables"]))
        cases.append(
            (
                "tables",
                "Which database tables does this involve?",
                b["id"],
                lambda ans, t=t: sum(1 for x in t if x in ans) >= max(1, len(t) // 2),
            )
        )
    rt = [b for b in houses if b["routes"]]
    for b in rnd.sample(rt, 4):
        paths = [r.split(" ", 1)[1] for r in b["routes"]]
        cases.append(
            (
                "routes",
                "Which web routes does this file offer?",
                b["id"],
                lambda ans, p=paths: any(x.strip("/") and x.strip("/") in ans for x in p),
            )
        )
    for q, exp in FIND:
        cases.append(("find-file", q, None, lambda ans, e=exp: any(x in ans.lower() for x in e)))
        cases.append(
            ("find-retrieval", q, None, None)
        )  # is the right file among the candidates handed to the model?
    for (q, _), b in zip(UNKNOWN, rnd.sample(pur, len(UNKNOWN)), strict=True):
        cases.append(("admits-unknown", q, b["id"], lambda ans: bool(ADMITS.search(ans))))
    cases.append(
        (
            "admits-unknown",
            UNKNOWN_GLOBAL,
            None,
            lambda ans: bool(ADMITS.search(ans)) or "no file" in ans.lower(),
        )
    )

    res, by = [], {}
    expect = {q: e for q, e in FIND}
    for typ, q, bid, ok in cases:
        ctx, used = ws.build_context(q, bid, w)
        if typ == "find-retrieval":
            good = any(x in b["mod"] for b in used for x in expect[q])
            by.setdefault(typ, []).append(good)
            res.append(
                dict(type=typ, q=q, bid=None, ok=good, answer="", sources=[b["mod"] for b in used])
            )
            print(("PASS " if good else "MISS ") + typ + " | " + q[:70], flush=True)
            continue
        try:
            ans = ws.ask_llm(q, ctx)
        except Exception as e:  # noqa: BLE001
            print("model error:", type(e).__name__)
            return 2
        good = bool(ok(ans))  # strict: only what the model actually said counts
        by.setdefault(typ, []).append(good)
        res.append(
            dict(
                type=typ, q=q, bid=bid, ok=good, answer=ans[:400], sources=[b["mod"] for b in used]
            )
        )
        print(("PASS " if good else "MISS ") + typ + " | " + q[:70], flush=True)
    print("\n== score by type ==")
    tot = 0
    for t, v in by.items():
        print(f"{t:15s} {sum(v)}/{len(v)}")
        tot += sum(v)
    print(f"{'TOTAL':15s} {tot}/{len(res)}  ({100 * tot // len(res)}%)")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
