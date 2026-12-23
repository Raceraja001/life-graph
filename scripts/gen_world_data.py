#!/usr/bin/env python3
"""Generate docs/world/v1/data.js: the real structure of life_graph for the 3D world.

Everything here is read from the code (AST imports, line counts, table names,
route decorators). Nothing is hand-drawn. Re-run after merges:
    python3 scripts/gen_world_data.py
"""

from __future__ import annotations

import ast
import datetime
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "life_graph"
OUT = ROOT / "docs" / "world" / "v1" / "data.js"
PLOTS_SEED = ROOT / "docs" / "world" / "plots.seed.json"
SKIP_PARTS = {"__pycache__", "tests", "test", "static", "templates"}
GONE_DAYS = 30  # how long a deleted file keeps its plot
MAX_BUILDINGS = 64  # per district; the rest are folded into one "others" block

# Real agents (people). Each is anchored to the file that implements it.
AGENTS = [
    ("Orchestrator", "life_graph/agents/orchestrator.py", "plans and drives agent runs"),
    ("Stuck detector", "life_graph/agents/stuck.py", "notices an agent making no progress"),
    ("Condenser", "life_graph/agents/condenser.py", "shrinks long agent context"),
    ("Dev runner", "life_graph/workers/dev_runner.py", "runs dev-agent tasks"),
    ("Dev automation", "life_graph/workers/dev_automation.py", "dev-agent automation"),
    ("Scheduler", "life_graph/jobs/scheduler.py", "ARQ cron: nightly consolidation, decay"),
    ("Approver", "life_graph/services/approvals.py", "holds actions until the owner approves"),
    ("Watcher", "life_graph/watchers/framework.py", "server/app/tech watchers"),
    ("MCP desk", "life_graph/mcp_server.py", "Jarvis / Codex / Claude call in here"),
    ("Kill switch", "life_graph/autonomy/kill_switch.py", "emergency stop for autonomy"),
]

# Guided tours: hand-picked order + plain-words "why". Every step must be a real module; each hop is
# checked against the real import graph and labelled (import / http / none) so a tour cannot invent links.
TOURS = [
    (
        "store",
        "A memory is stored",
        "Follow one memory from the front door to the database.",
        [
            (
                "api.memories",
                "The front door. A client sends POST /memories/ and the request lands here.",
            ),
            (
                "core.memory_manager",
                "The decision-maker. It runs the whole ingestion and calls the helpers below.",
            ),
            (
                "extraction.pipeline",
                "Understands the text: pulls out people, places, facts (regex first, then spaCy, then the LLM).",
                "core.memory_manager",
            ),
            (
                "scoring.importance",
                "Gives the memory an importance score, mostly by rules, so it can be ranked later.",
                "core.memory_manager",
            ),
            (
                "services.contradiction",
                "Checks whether the new memory contradicts something already known.",
                "core.memory_manager",
            ),
            (
                "storage.postgres",
                "Writes the memory to PostgreSQL (rows plus a vector for meaning-search).",
                "core.memory_manager",
            ),
        ],
    ),
    (
        "recall",
        "A memory is recalled",
        "How an AI client asks 'what do I know about X?' and gets an answer.",
        [
            (
                "mcp_server",
                "Jarvis, Codex or Claude call tools here. It forwards the request over HTTP (not an import).",
            ),
            ("api.search", "The search and recall routes: POST /search/ and /search/recall."),
            (
                "services.memory.recall",
                "The recall engine: finds and ranks the memories worth surfacing.",
            ),
            (
                "storage.postgres",
                "Where the candidate memories are read from, by meaning and by keyword.",
            ),
        ],
    ),
    (
        "night",
        "The nightly sleep",
        "What life-graph does while you sleep: consolidate and forget.",
        [
            (
                "jobs.scheduler",
                "The clock for the sleep cycle. It fires the nightly consolidation.",
            ),
            (
                "jobs.consolidation",
                "The brain-inspired 'sleep cycle': merges and strengthens related memories.",
                "jobs.scheduler",
            ),
            (
                "workers.settings",
                "The background worker's timetable: names every job and when it runs (a second clock).",
                "",
            ),
            (
                "workers.decay",
                "The forgetting sweep: lets unimportant memories fade.",
                "workers.settings",
            ),
        ],
    ),
    (
        "agent",
        "An agent runs, and may get stuck",
        "How agent runs are scheduled, driven, and watched.",
        [
            ("kernel.process_manager", "The core task scheduler: decides which agent task runs."),
            (
                "agents.orchestrator",
                "The loop: model thinks, calls a tool, reads the result, thinks again.",
            ),
            (
                "agents.stuck",
                "Watches the loop and notices when the agent goes round in circles.",
                "agents.orchestrator",
            ),
        ],
    ),
    (
        "approve",
        "A risky action waits for you",
        "How dev-agent work asks for your approval before it goes ahead.",
        [
            (
                "drivers.dispatch_approvals",
                "When a dispatched task needs review or a merge, it files an approval here.",
            ),
            (
                "services.approvals",
                "The shared human-in-the-loop queue: everything waiting for your yes or no.",
            ),
            (
                "api.approvals",
                "The routes the dashboard and phone app read to show you the pending approvals.",
            ),
        ],
    ),
]


RECENT_DAYS = 30
HISTORY_DAYS = 120


def git_activity() -> dict[str, dict]:
    """path -> {rc: commits in the last RECENT_DAYS, last: date of newest commit, msg: its subject}."""
    try:
        out = subprocess.run(
            [
                "git",
                "log",
                f"--since={HISTORY_DAYS}.days",
                "--name-only",
                "--format=@@%cs|%s",
                "--",
                "life_graph",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        print("warn: git history unavailable; no activity data", file=sys.stderr)
        return {}
    cutoff = (datetime.date.today() - datetime.timedelta(days=RECENT_DAYS)).isoformat()
    act: dict[str, dict] = {}
    day = msg = ""
    for line in out.splitlines():
        if line.startswith("@@"):
            day, _, msg = line[2:].partition("|")
        elif line.strip():
            a = act.setdefault(
                line.strip(), dict(rc=0, last=day, msg=msg[:110])
            )  # newest commit comes first
            if day >= cutoff:
                a["rc"] += 1
    return act


def py_files() -> list[Path]:
    out = []
    for p in sorted(PKG.rglob("*.py")):
        rel = p.relative_to(PKG).parts
        if SKIP_PARTS & set(rel) or p.name.startswith("test_") or p.name == "conftest.py":
            continue
        out.append(p)
    return out


def modname(p: Path) -> str:
    parts = list(p.relative_to(ROOT).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def district_of(p: Path) -> str:
    rel = p.relative_to(PKG).parts
    return rel[0] if len(rel) > 1 else "(root)"


def load_plots() -> dict[str, dict]:
    """Where every house stands: ``{district: {"cols", "rows", "added", "slots": {module: slot}, "gone"}}``.

    The committed file is the town as first built; the copy next to data.js (not committed) adds what later
    nights brought. Losing that copy moves only the houses it added.
    """
    for f in (OUT.with_name("plots.json"), PLOTS_SEED):
        try:
            plots = json.loads(f.read_text())
            if isinstance(plots, dict) and all(
                isinstance(p["slots"], dict)
                and isinstance(p["gone"], dict)
                and p["added"] >= 0
                and p["cols"] * p["rows"] > 0
                for p in plots.values()
            ):
                return plots
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return {}


def settle(
    plots: dict[str, dict], d: str, ms: list[str], today: str = "", new_town: bool = False
) -> tuple[list[str], list[str]]:
    """Split a district's files (largest first) into houses and the shared barn, and give each a plot for good.

    A district never changes its size, so nothing in the town ever moves. When it is full, new files go to
    the barn. A deleted file's plot stays reserved for GONE_DAYS (it may only be missing for a night).
    """
    today = today or datetime.date.today().isoformat()
    barn = f"{d}.*"
    if d not in plots:
        n = min(len(ms), MAX_BUILDINGS + 1)
        cols = max(2, math.ceil(math.sqrt(n * 1.9)))
        room = n + 1 if n > MAX_BUILDINGS else n + max(2, n // 5)  # room to grow, and for a barn
        # districts added later stand in their own rows behind the town, in the order they came
        added = 0 if new_town else 1 + max((p["added"] for p in plots.values()), default=0)
        plots[d] = dict(cols=cols, rows=math.ceil(room / cols), slots={}, gone={}, added=added)
    p = plots[d]
    slots, gone, size = p["slots"], p["gone"], p["cols"] * p["rows"]
    here = set(ms)
    for m in slots:
        if m != barn and m not in here:
            gone.setdefault(m, today)
    for m in list(gone):
        age = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(gone[m])).days
        if m in here:
            del gone[m]
        elif age > GONE_DAYS:
            del gone[m], slots[m]

    def give(m: str) -> bool:
        taken = set(slots.values())
        after = max(taken, default=-1) + 1
        free = [*range(after, size), *(s for s in range(after) if s not in taken)]
        if not free:
            return False
        slots[m] = free[0]
        return True

    keep = {m for m in ms if m in slots}
    for m in ms:
        # one plot stays free for the barn until there is one
        spare = size - len(slots) - (barn not in slots)
        if m not in slots and len(keep) < MAX_BUILDINGS and spare > 0 and give(m):
            keep.add(m)
    rest = [m for m in ms if m not in keep]
    if rest and barn not in slots:
        give(barn)
    if rest and len(ms) <= MAX_BUILDINGS:
        print(f"note: district {d} is full; {len(rest)} file(s) stand in its barn", file=sys.stderr)
    return [m for m in ms if m in keep], rest


def main() -> int:
    files = py_files()
    activity = git_activity()
    mods = {modname(p): p for p in files}
    info: dict[str, dict] = {}
    imports: dict[str, set[str]] = defaultdict(set)
    tables: dict[str, list[str]] = defaultdict(list)  # module -> table names it defines
    cls_tables: dict[str, set[str]] = defaultdict(set)  # class name -> tables (ORM models)
    from_names: dict[str, list[str]] = defaultdict(list)  # module -> class names imported by name

    for p in files:
        src = p.read_text(errors="replace")
        m = modname(p)
        loc = src.count("\n") + 1
        doc, defs, routes = "", [], []
        try:
            tree = ast.parse(src)
        except SyntaxError:
            tree = None
        if tree is not None:
            d = ast.get_docstring(tree) or ""
            doc = d.strip().split("\n")[0][:140]
            for n in tree.body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    defs.append(
                        [n.name, n.lineno, "class" if isinstance(n, ast.ClassDef) else "fn"]
                    )
            for n in ast.walk(tree):
                if isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                    subs = [
                        f"{n.module}.{a.name}" for a in n.names if f"{n.module}.{a.name}" in mods
                    ]
                    for sm in subs:
                        if sm != m:
                            imports[m].add(sm)
                    # the package/module itself counts only if a plain name is imported from it
                    if (len(subs) < len(n.names)) and n.module in mods and n.module != m:
                        imports[m].add(n.module)
                    from_names[m] += [a.name for a in n.names]
                elif isinstance(n, ast.Import):
                    for a in n.names:
                        if a.name in mods and a.name != m:
                            imports[m].add(a.name)
            for n in tree.body:
                if isinstance(n, ast.ClassDef):
                    for st in n.body:
                        tgt = val = None
                        if isinstance(st, ast.Assign) and len(st.targets) == 1:
                            tgt, val = st.targets[0], st.value
                        elif isinstance(st, ast.AnnAssign):
                            tgt, val = st.target, st.value
                        if (
                            isinstance(tgt, ast.Name)
                            and tgt.id == "__tablename__"
                            and isinstance(val, ast.Constant)
                        ):
                            tables[m].append(str(val.value))
                            cls_tables[n.name].add(str(val.value))
        pre = re.search(r'APIRouter\([^)]*prefix\s*=\s*["\']([^"\']*)', src)
        prefix = pre.group(1) if pre else ""
        for mt in re.finditer(
            r'@\w+\.(get|post|put|patch|delete|websocket)\(\s*["\']([^"\']*)', src
        ):
            routes.append(f"{mt.group(1).upper()} {prefix}{mt.group(2)}")
        info[m] = dict(
            path=str(p.relative_to(ROOT)),
            district=district_of(p),
            loc=loc,
            doc=doc,
            defs=defs[:14],
            routes=routes[:12],
            nroutes=len(routes),
        )

    imported_by: dict[str, set[str]] = defaultdict(set)
    for a, bs in imports.items():
        for b in bs:
            imported_by[b].add(a)

    # districts
    dist: dict[str, list[str]] = defaultdict(list)
    for m, i in info.items():
        dist[i["district"]].append(m)

    districts, buildings, mod_ids, blocks = [], [], {}, []
    plots = load_plots()
    new_town = not plots
    list_cap = 40
    for d, ms in sorted(dist.items()):
        ms.sort(key=lambda m: -info[m]["loc"])
        keep, rest = settle(plots, d, ms, new_town=new_town)
        districts.append(
            dict(
                id=d,
                loc=sum(info[m]["loc"] for m in ms),
                files=len(ms),
            )
        )
        for m in keep:
            mod_ids[m] = len(buildings)
            buildings.append(None)
            blocks.append((mod_ids[m], d, [m]))
        if rest:
            bid = len(buildings)
            buildings.append(None)
            for m in rest:
                mod_ids[m] = bid
            blocks.append((bid, d, rest))

    def links(mods_in: list[str], rel: dict[str, set[str]]) -> tuple[list, int]:
        inside = set(mods_in)
        seen = {}
        for m in mods_in:
            for o in rel.get(m, ()):
                if o not in inside:
                    seen[o] = mod_ids[o]
        out = [[o.replace("life_graph.", ""), bid] for o, bid in sorted(seen.items())]
        return out[:list_cap], len(out)

    def act_of(ms: list[str]) -> dict:
        hits = [activity[info[m]["path"]] for m in ms if info[m]["path"] in activity]
        if not hits:
            return dict(rc=0, nch=0, last="", msg="")
        top = max(hits, key=lambda h: h["last"])
        # a grouped block is coloured by its busiest file; nch = how many of its files changed recently
        return dict(
            rc=max(h["rc"] for h in hits),
            nch=sum(1 for h in hits if h["rc"]),
            last=top["last"],
            msg=top["msg"],
        )

    for bid, d, ms in blocks:
        calls, ncalls = links(ms, imports)
        calledby, ncalledby = links(ms, imported_by)
        touched = sorted(
            {t for m in ms for nm in from_names.get(m, ()) for t in cls_tables.get(nm, ())}
        )
        own = sorted({t for m in ms for t in tables.get(m, ())})
        if len(ms) == 1:
            m = ms[0]
            i = info[m]
            buildings[bid] = dict(
                id=bid,
                mod=m,
                d=d,
                name=m.split(".")[-1] if not m.endswith("__init__") else d,
                path=i["path"],
                loc=i["loc"],
                doc=i["doc"],
                defs=i["defs"],
                routes=i["routes"],
                nroutes=i["nroutes"],
                own_tables=own,
                tables=[t for t in touched if t not in own][:24],
                calls=calls,
                calledby=calledby,
                ncalls=ncalls,
                ncalledby=ncalledby,
                **act_of(ms),
            )
        else:
            buildings[bid] = dict(
                id=bid,
                mod=f"{d}.*",
                d=d,
                name=f"+{len(ms)} more",
                path=f"life_graph/{d}/",
                loc=sum(info[m]["loc"] for m in ms),
                doc=f"{len(ms)} smaller files in {d}/ (grouped into one block)",
                defs=[],
                routes=[],
                nroutes=sum(info[m]["nroutes"] for m in ms),
                own_tables=own,
                tables=[t for t in touched if t not in own][:24],
                calls=calls,
                calledby=calledby,
                ncalls=ncalls,
                ncalledby=ncalledby,
                folded=[m.replace("life_graph.", "") for m in ms],
                **act_of(ms),
            )

    for b in buildings:
        slots = plots[b["d"]]["slots"]
        b["slot"] = slots[b["mod"]] if b["mod"] in slots else slots[f"{b['d']}.*"]

    # district roads: both directions merged (an import count, not traffic)
    e_d = defaultdict(int)
    for a, bs in imports.items():
        for b in bs:
            da, db = info[a]["district"], info[b]["district"]
            if da != db:
                e_d[tuple(sorted((da, db)))] += 1
    n_links = sum(len(v) for v in imports.values())

    tours_out = []
    for tid, title, intro, steps in TOURS:
        out, prev, idx = [], None, {}
        for st in steps:
            mod, why = st[0], st[1]
            par = st[2] if len(st) > 2 else prev
            full = "life_graph." + mod
            if full not in mod_ids:
                print(f"warn: tour '{tid}' step missing: {mod}", file=sys.stderr)
                continue
            link, frm = "start", None
            if par is not None and par in idx:
                pf = "life_graph." + par
                frm = idx[par]
                if full in imports.get(pf, ()) or pf in imports.get(full, ()):
                    link = "import"
                elif mod == "api.search" and par == "mcp_server":
                    link = "http"
                elif f"life_graph.{mod}" in (ROOT / info[pf]["path"]).read_text(errors="replace"):
                    link = "named"  # referenced by its dotted name in a string (e.g. a job list)
                else:
                    link = "none"
                    print(
                        f"note: tour '{tid}': {par} -> {mod} has no direct import", file=sys.stderr
                    )
            idx[mod] = len(out)
            out.append(dict(b=mod_ids[full], why=why, link=link, frm=frm))
            prev = mod
        tours_out.append(dict(id=tid, title=title, intro=intro, steps=out))

    agents = []
    for name, path, role in AGENTS:
        m = modname(ROOT / path)
        if m in mod_ids:
            agents.append(dict(name=name, path=path, role=role, b=mod_ids[m]))
        else:
            print(f"warn: agent anchor missing: {path}", file=sys.stderr)

    all_tables = sorted({t for ts in tables.values() for t in ts})
    data = dict(
        # also districts that no longer exist: their ground stays, so the others do not move
        plots={d: [p["cols"], p["rows"], p["added"]] for d, p in sorted(plots.items())},
        generated=__import__("datetime").date.today().isoformat(),
        totals=dict(
            loc=sum(i["loc"] for i in info.values()), files=len(info), tables=len(all_tables)
        ),
        recent_days=RECENT_DAYS,
        districts=districts,
        buildings=buildings,
        dedges=[[a, b, w] for (a, b), w in sorted(e_d.items())],
        agents=agents,
        tables=all_tables,
        tours=tours_out,
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_name(OUT.name + ".tmp")  # atomic: a reader never sees a half-written file
    tmp.write_text("window.WORLD = " + json.dumps(data, separators=(",", ":")) + ";\n")
    tmp.replace(OUT)
    mine = OUT.with_name("plots.json")
    tmp = mine.with_name("plots.json.tmp")
    tmp.write_text(json.dumps(plots, indent=1, sort_keys=True) + "\n")
    tmp.replace(mine)
    print(
        f"wrote {OUT}: {len(districts)} districts, {len(buildings)} buildings, "
        f"{n_links} links, {len(agents)} agents, {len(all_tables)} tables, {data['totals']['loc']} LOC"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
