# The five groups of life-graph

> Step 1 of making life-graph easier to look after (owner's decision, 2026-12-09):
> **draw the borders inside the code.** Nothing has moved. Every piece of code, every
> table and every API route now says which group it belongs to, and an automatic check
> stops new code from crossing a border. Numbers below are from 2026-12-09.

## Why

life-graph grew into one big program that does five different jobs. When one job
reaches into another's insides, a change in one place breaks something far away, and
the program can't be split later. Naming the groups and counting the crossings shows
how big the separation work is, and stops it growing while we do it.

## The groups

| Group | In plain words | Examples |
|---|---|---|
| **life** | The personal assistant | memory, chat with Jarvis, the brief and morning report, Gmail/calendar/bills, money, study cards, documents, reminders, the phone app, capture, your profile |
| **factory** | Building software | dev tasks, coding agents (Claude Code, Codex…), sandboxes, design, skills, sites, product releases, code quality |
| **watch** | Keeping up with the world | tech watch, web research, feature ideas, page monitors, free LLM offers, the tool watch, the tech radar |
| **hobby** | Lore, atlas, the Sangam world, creative studio | **no code in life-graph**. Only its 4 tables sit in the same database, written by moolam-chronicles |
| **base** | What all of them share | log-in and tenants, approvals, notifications, choosing a model, the scheduler, the audit log, settings, the database connection, the agent loop, the app's start-up wiring |

## The rules: who may use whom

| A group… | may use | why |
|---|---|---|
| base | nothing else | everything stands on it, so it must not lean on anything |
| life | base | the assistant must keep working if the factory is switched off |
| factory | base | so it can become its own program later |
| watch | base, plus **reading** your memories through a narrow door (memory search) | watch files its findings in its own tables; it may look things up in your library but not reach into chat or the brief. Today it doesn't use the door at all |
| hobby | base | its own world |

Results still reach you across groups. They go through base: an event, a notification,
the approvals feed, or a shared interface. One group doesn't call another's insides.

**The switchboard.** A few files plug every group together: app start-up (`main.py`),
the shared service list (`runtime.py`), the job list, the model and settings
re-exports. They belong to base and are allowed to see everything. That is their
job. They are listed under `wiring` in the map.

## Where it lives and what the check does

- **The map** is `docs/architecture/groups.yaml`. It gives a group to every module under `life_graph/`,
  to every table (both database schemas) and to every API router. A whole folder gets one line
  only when all of it belongs together. Mixed folders (`services/`, `api/`, `workers/`…) list
  every file, so a new file there has no group until someone gives it one.
- **Today's crossings** are in `docs/architecture/border-allowlist.txt`. Each line is
  "this file imports that one", with a one-line reason.
- **The check** is `tests/unit/test_code_groups.py`, run in CI. The logic is in `scripts/code_groups.py`. It fails when:
  1. a module, table or router has no group;
  2. a new import crosses a border that isn't on the list;
  3. a listed crossing has gone but is still on the list. Strike it off with
     `python scripts/code_groups.py --prune-allowlist`. The list can only get shorter.

`python scripts/code_groups.py` prints the numbers below at any time.

## The numbers (2026-12-09)

| Group | Python lines | Modules | Tables in the code | Tables in the live DB | Live rows |
|---|---:|---:|---:|---:|---:|
| life | 81,455 | 249 | 39 | 57¹ | 32,228 |
| factory | 74,183 | 237 | 24 | 24 | 19,131 |
| base | 52,741 | 214 | 41 | 42² | 5,080 |
| watch | 5,351 | 27 | 7 | 7 | 858 |
| hobby | 0 | 0 | 0 | 4 | 38,231 |
| **total** | **213,730** | **727** | **111** | **134** | **95,528** |

¹ Plus the 18 tables of the memory knowledge graph (Apache AGE).
² Plus `alembic_version`.

Rows were counted read-only on prod, in both schemas (`public` and `life_graph`). The biggest tables:
`capture_events` 18.6k and `memories` 5.9k (life), `agent_run_steps` 13k and `dev_task_events`
5.2k (factory), `rag_chunks` 29.9k and the lore nodes and edges at 3.5k and 3.8k (hobby).

### Border crossings: the size of the separation work

149 crossings. Each one is one file using one other file, or one table, in a group it shouldn't.

| From → to | Crossings |
|---|---:|
| base → factory | 46 |
| base → life | 39 |
| life → factory | 30 |
| factory → life | 15 |
| life → watch | 7 |
| watch → life | 6 |
| base → watch | 3 |
| factory → watch | 2 |
| watch → factory | 1 |

**The three biggest tangles**

1. **The approvals feed calls everyone directly** (`services/approvals.py`, 28 crossings).
   When you approve a dev task, base itself merges the PR, runs the deploy flow and
   records the outcome, using 20 factory files. It also approves memory merges and
   prompt versions from life. The fix: each group registers its own "what happens when
   this is approved" handler with base.
2. **The kernel runs Jarvis's chat** (`api/admin.py` 15, `api/kernel.py` 8, `kernel/process_manager.py` 6).
   Base runs chat turns with memory, sources and traces, and the admin routes mix tenant
   housekeeping with memory admin. The fix: the chat turn and memory admin move into life,
   and base only starts runs.
3. **The morning report reads dev work directly** (`services/morning_report/` 17, plus the brief
   and the phone's Today screen, 4 more). The fix: factory publishes a short "what the
   factory did" summary through base, and life just shows it.

Also worth knowing: `projects` (the codebase registry) is factory's table, but approvals,
autonomy and persona context in base all read it. The skill distiller (factory) stores its
recipes as memories (life).

## Where this differs from the first cut, and why

- **Memory store and knowledge graph → life**, not base (`storage/postgres.py`, `hybrid.py`,
  `graph.py`, `protocol.py`). They are the memory itself. The database connection, Redis and
  MinIO stay in base.
- **`evals/` and `self_improving/` → life**, not factory. They measure and improve *memory*
  extraction and recall, not software building.
- **`workers.py` → base and `worker_templates.py` → watch**, not factory. The workers are small
  LLM helpers that only watch and the web-search tool use, and the templates are the
  researcher, topic reader and offer reader.
- **Browser errand → life.** It is a job done *for you* (form filling from the vault). The
  sandboxed browser and its egress proxy stay in factory. The errand using that sandbox is
  one of the counted crossings.
- **`claude_code_sessions` and the transcript watcher → life.** They turn your AI chats and
  coding sessions into memory.
- **The watcher framework → base.** Watchers belong to several groups: uptime and code quality
  are factory, the tech radar and page monitors are watch, transcripts are life. Only the
  frame they run in is shared.
- **Moved into base because everything needs them:** `services/lead.py` (which model and
  tools a run gets: LLM routing), `connectors/locality.py` (does this run stay on the
  machine: the privacy rule), phone-token log-in (`services/devices.py`), and
  `drivers/host_exec.py` (stopping a process).
- **`compute_router` stays in base** with the rest of `services/llm`. `llm/offers.py` and
  `model_eval.py` are watch.
- **`kernel/project_registry.py` → factory.** It is the registry of codebases.
- **Hobby has no code here.** Lore, atlas and Sangam live in moolam-chronicles. Only its 4
  tables (`lore_nodes`, `lore_edges`, `rag_chunks`, `ingestion_catalog`) share life-graph's
  database. They are the biggest by rows.

## Suggested order for the later moves

1. **Hobby.** No code to move: give its 4 tables their own schema or database. Low risk,
   and it takes the largest row count out of life-graph's database.
2. **Watch.** Small (27 modules, 5k lines) with few crossings (19 either way). A cheap
   practice run for the method before the big one.
3. **Factory.** Untangle the approvals feed first (tangle 1), then the morning report
   (tangle 3). After that factory can stand alone.
4. **Life and base** stay together as the assistant. Tangle 2 is cleaned up inside them.
