# The World — a 3D map of life-graph that teaches the owner the code — Feature Spec

> **Status: Built (v1)** — written after the build, at the owner's request to document it the way the rest of
> life-graph is documented. Decisions below were the owner's, made in conversation on 2026-12-22.
>
> Built: the generator (`scripts/gen_world_data.py`), the server with the Ask box (`scripts/world_server.py`),
> the live-event relay (`scripts/world_relay.py`), the page (`docs/world/v1/`), four guided tours plus one
> approvals tour, the change-heat view, the Ask-quality eval (`scripts/eval_world_ask.py`), unit tests
> (`tests/unit/test_world_tools.py`), and four systemd user units.
>
> Also built 2026-12-22: a **quiz** (`docs/world/v1/quiz.js`) — questions from the real code and the owner's notes,
> wrong answers come back more often, progress in the browser. Tested so no question gives away its answer.
>
> Not built: test/risk colouring, a PR panel, durable (non-browser) notes,
> character/asset packs, a mobile layout.

> **Purpose**: Make life-graph *the owner's own* project, not "some AI built one". The owner reads code but does
> not write it, and the code is ~217,000 lines. The world turns the real structure into a village they can walk,
> question and watch: districts are folders, houses are files, people are agents.

## Owner decisions (2026-12-22)

| Decision | Choice |
|---|---|
| Look | Design 1, low-poly village (mockups in `docs/world/*.html`) |
| Direction | A map that teaches the code, inside life-graph; not a separate product |
| First version | Read-only: watch, ask, learn. Giving orders to agents from the world is later, and agent commands stay in a sandbox |
| Assistant | Local qwen4 for everyday questions. Claude only on an explicit button press, which is **not built** |
| Live data | Dedicated relay key; the production restart that adding it needs was approved |

## Honesty rules (the world must never lie)

1. **Structure comes from the code**: AST imports, physical line counts, `__tablename__` (also annotated), route
   decorators with their router prefix, git history. Nothing is hand-drawn.
2. **Hand-written parts are labelled**: agent roles, tour wording and the event→person table. Their *anchors* are
   checked against the code each time the generator runs.
3. **Tours cannot invent links**: every hop must be an import, an HTTP call (declared), or a dotted name in a list;
   anything else is reported by the generator and rejected by `test_every_tour_step_exists_and_hops_are_real`.
4. **No invented state**: with no feed, people say "no live data". A status turns "quiet for 5+ min" or "feed lost"
   instead of staying current. The "Preview an alert" button and `?selftest=1` are loudly marked SIMULATION.
5. **Roads are import counts, not traffic.** Height is lines on a log scale. A grey block groups many small files.

## What the owner sees

- **The map.** 24 districts, 477 houses (the 64 largest files per district, the rest grouped), 114 tables in the
  data. Click a house for purpose, size, first functions with line numbers, routes, tables (approximate:
  defined here, or used via imported model classes), what uses it, what it uses, change history, and a note box.
- **Tours** (`?tour=store`): store, recall, nightly sleep, agent run, risky action waits. Camera flies, others fade.
- **Ask box**: a question about the selected house, or the whole code. Local qwen4 answers from the generated facts
  plus the first 90 lines of the file, names the houses it used, and says it may be wrong.
- **What changed**: houses coloured by git commits in the last 30 days; the panel shows the latest PR title.
- **Live**: real life-graph events move the matching person; failures turn them red for 60 s.
- **Quiz me**: multiple-choice questions generated from the code (which file does this, which folder, who imports it,
  which file a tour hands over to, and "which file is your note about"). Docstrings and tour text are masked so a
  question never contains its own answer (`test_quiz_questions_are_well_formed_and_never_leak_the_answer`).

## Architecture

```
code + git ──gen_world_data.py──► data.js ─┐
                                           ├─► page (three.js, offline, vendored)
life-graph /ws ──► world_relay.py ──SSE────┘      │ POST /ask
   (dedicated key)  {type,ts,src} only            ▼
                                        world_server.py ──► qwen4 on 127.0.0.1:11435 (no key)
```

Services (systemd user units, all bound to the tailnet IP, none to all interfaces):
`life-graph-world` :8497, `life-graph-world-relay` :8498, and `life-graph-world-data.timer` (04:30 UTC nightly).
The mic needs HTTPS, so `tailscale serve` (tailnet only) also serves the pages at :8496 and the relay at :8496`/feed`;
the relay answers to that name through `--also-host`.
Each unit sees only the files it needs (`ProtectHome=tmpfs` + `BindReadOnlyPaths`); the file server cannot see
the relay key.

## Security model

- **Relay key.** A dedicated service key, bound to tenant `raja` only, stored mode 600 in
  `~/.config/life-graph-world/relay.key`, never printed or logged. Added to `LIFE_GRAPH_SERVICE_API_KEYS` and the
  digest to `LIFE_GRAPH_SERVICE_KEY_TENANTS` in the production `.env` (backup `.env.bak-20261222-world-relay`).
  **It is not read-only** — life-graph has no read-only scope; a service key can call every endpoint. Revoke by
  removing both entries and restarting `life-graph.service`.
- **Content never leaves the relay.** On `/events` and `/history` only `{type, ts, src}` is forwarded; the payload is dropped (tested).
- **Jobs by number and title (2027-01-02, owner's yes).** `/jobs` lists recent coding jobs and what waits for the
  owner; `/jobs/<id>` gives one job's steps. The relay reads them from life-graph's own API (the events alone do not
  say which job they belong to, and a merge by rule sends none). Out go only: number, title, project, times, and
  results from a fixed list of words. Instructions, output, errors, notes and code are dropped (tested). Nothing in
  life-graph itself changed.
- **Relay HTTP**: refuses a wrong `Host` (DNS rebinding) and a foreign `Origin`, max 20 stream clients, 10 s request
  timeout, 30 s write timeout.
- **Ask server**: only integer house ids (bool rejected), 4 KB request cap, one question at a time, excerpts only
  from `.py` files under `life_graph/` that the generated data lists. The model has no tools and no network.
- **Known leftover**: the production `.env` sits on the Windows drive and shows as world-readable (pre-existing).

## Measured quality (2026-12-22, `scripts/eval_world_ask.py`, seed 7, qwen4)

| Question type | Result |
|---|---|
| What does X do (docstring words) | 10/10 |
| Who uses X | 6/6 |
| Which tables | 5/5 |
| Which routes | 4/4 |
| Find the file for a described job | 11/12 (answer text only) |
| Admits when the facts don't say | 4/4 |
| **Retrieval**: right file among the candidates for find-the-file | **8/12** |

Caveats: small sample; lenient keyword pass rule; the find-the-file questions were also the ones used to tune
retrieval, so 8/12 is optimistic. The model often names the right file from neighbouring files' lists even when
retrieval missed it, which is fragile.

Retrieval history: plain substring 5/12 → stemmed, weighted keywords 8/12 (**adopted**) → keyword + bge-m3
embedding hybrid 8/12 (**not adopted**: more moving parts, no gain). Embedding-only was also 8/12 with different
misses, so a smarter combination might still help.

## Acceptance (all met 2026-12-22)

- [x] Offline page, no console errors, no layout overflow (`jarvis_visual_audit`).
- [x] Generated data matches the code for sampled modules; folded blocks and package modules link correctly.
- [x] Each tour hop is verified against real imports.
- [x] Relay: fake life-graph socket carries secret text; none appears in the SSE output; small and large frames parse.
- [x] Services restart on failure and at boot; sandbox verified through `/proc/<pid>/root`.
- [x] **A real life-graph event seen end to end** — 2026-12-22 ~11:50, `capture:received` appeared in the relay's
      `/status` counts, content stripped. (Which person it lands on is still the guess in `SRC_OWNER`/`EVENT_OWNER`.)

## Open items

1. Prove the live path with a real event (above).
2. Retrieval for whole-code questions (8/12). Try query rewriting or a reranker before more infrastructure.
3. Event→person mapping is now by source component first (`SRC_OWNER`), then type (`EVENT_OWNER`); both are still guesses to tune against real events.
4. Notes live in the browser's localStorage; durable storage needs the owner's say (life-library rule).
5. Layout: agent labels overlap within a district; roads cross houses; fixed 350 px side panel.
6. Learning features still open: test/risk colouring, PR panel. (Quizzes are built; their progress lives in the browser like notes.)
7. A "Deep answer (Claude)" button, on explicit press only, if the local model proves insufficient.
