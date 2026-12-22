# Life Graph — the world (v1, village look)

A read-only 3D map of the life-graph code. Districts = folders in `life_graph/`, houses = files
(height = lines, log scale), grey blocks = many small files grouped, people = agents, roads = how many
imports connect two districts (not live traffic).

- Regenerate after code changes: `python3 scripts/gen_world_data.py` (writes `data.js`)
- Run: `python3 scripts/world_server.py --host <tailnet-ip> --port 8497`, open `/v1/index.html` (no internet needed; three.js is in `vendor/`). Refuses to bind all interfaces.
- Ask box: `POST /ask` builds facts (from `data.js`) + an excerpt of the real file and asks the local qwen4 model on loopback (`127.0.0.1:11435`, no key). Answers can be wrong; it says so and links the source houses.
- Tours: 4 guided flows (store, recall, night, agent, approve) defined in `scripts/gen_world_data.py`; each hop is checked against the real imports and labelled import / HTTP / named-by-string / no direct link. Deep link: `?tour=store&step=2`.
- Deep link: `index.html?open=drivers.dispatch_approvals`
- Live events (optional): `index.html?live=<SSE url>` — events `{type, ts, data}`; which agent owns which
  event type is the editable `EVENT_OWNER` table in `world.js`. Nothing is shown as live without a feed.
- `?selftest=1` and the "Preview an alert" button use FAKE events and say so on screen.
- Your notes are stored in the browser (localStorage); "Export my notes" saves them as JSON.

Honesty rules: structure comes from the code (AST imports, line counts, `__tablename__`, route decorators).
Agent roles are written by hand in `scripts/gen_world_data.py` (the files they point to are real).
