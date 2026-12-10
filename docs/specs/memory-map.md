# Memory map

The owner sees their memories and how the people and things in them connect (owner, 2026-12-10:
"I need to see the memories and their connections visually"). Designs: life-graph-ui
`docs/mockups/memory-map/` versions A–E; the owner chose the direction of **E** (a DAG: you → life
area → thing → memory, rings or layers) with Graphify's graph view as the reference.

## Data (migration 081)

- **Area** — `entities.area`: `family`, `health`, `money`, `places`, `work`, `projects`, `tools`,
  `hobby`, `about_you` or `hidden`. `entities.area_via` is `model` (the local model's guess) or
  `owner` (chosen by the owner). A model run never changes an `owner` area.
- **Same thing, two names** — `entities.canonical_id` (migration 057). The map shows only the
  canonical entity, with the memories of all its names.
- **Named links** — `entity_relations`: subject —relation→ object, read out of one memory by the
  local model, with the memory's id ("mother" —takes→ "Telmisartan 40mg"). A link whose memory is
  deleted goes with it (ON DELETE CASCADE). When memories are not active, the map ignores their links.

## Acceptance

- AC-1 Migration 081 adds `entities.area`, `entities.area_via` and `entity_relations`; up, down and
  up again run clean on Postgres.
- AC-2 `entity_relations` is classified MOVE in `scripts/move_tenant_data.py`, and its three ids are
  repointed when memories or entities are folded.
- AC-3 `GET /api/v1/memory-map` returns active memories, things (canonical, not hidden) with area
  and memory ids, and named links; `PATCH /memory-map/entities/{id}` `{area}` sets an owner area
  (`hidden` takes it off the map); `POST /memory-map/entities/{id}/merge` `{into}` says two names
  are one thing (no loops, never into itself). `services/memory_map.py`, `api/memory_map.py`.
- AC-4 Hourly at :33 the worker (`workers/memory_map.py`) gives things with no area an area and reads
  named links out of active memories not read yet (`properties.map_links_read`), with the local
  model only (`chat_local_only`). An owner area is never changed. A memory is left unread when the
  model gives no reply, and tried again next hour.
- AC-5 The page: life-graph-ui `/memories/map` (Life → Memories → Map), version E.
- AC-6 (owner, 2026-12-10, map step 5) The map also returns `questions` (open about-you questions
  with their area; the bank is seeded on first load) and `coming_up` (bills due from mail, in Money;
  pending time reminders), each tied to the things it names (`things`). The page answers a question
  through `/interview/{id}/answer`, drops a memory through `POST /memories/{id}/reject`, and corrects
  one through `PATCH /memory-map/memories/{id}` `{content}`: the vector is made again from the new
  words, and the memory's named links are dropped so the hourly job reads it again.

Tests: `tests/integration/test_memory_map_pg.py`.

## Known limit

Folding two entities in a tenant move can make two identical links; the unique index then refuses
the move and it rolls back. Rare; fix if it happens.

## Timeline (owner, 2026-12-10)

- AC-7 Each memory on the map carries `date` (saved), `from` and `until` (when its fact was true)
  and `status`. Replaced (`superseded`) memories are included and end when the memory that replaced
  them was saved, so the page can show the map as it was on any day.
- AC-8 The hourly job reads `from`/`until` out of each active memory once (local model; YYYY,
  YYYY-MM or YYYY-MM-DD; null when the memory gives no time) into `properties.map_when`. It never
  writes `valid_from`/`valid_until`, which recall uses: a wrong guess only moves a tick on the map.
  Correcting a memory clears its dates so they are read again.


## Still true? (owner, 2026-12-10; plan docs/plans/2026-12-10-memory-map-next.md part 1)

- AC-9 Hourly, the local model marks each active memory once as a fact that can change or a fixed
  one (`properties.map_changes`). Every Sunday 07:00 IST the worker tops the open "still true?"
  questions up to 5 (interview questions, origin `still_true`, 7-day expiry): changeable facts saved
  30+ days ago, not a future plan, not ended, not confirmed in the last 6 months, not asked in the
  last 60 days, oldest first. Answers (`/interview/{id}/answer`, so the brief, the phone and the map
  all work): "yes" sets `properties.map_checked`; "ended"/"no" (optionally "ended 2026-03") sets
  `properties.owner_until` and `valid_until` (the owner's word, so recall may use it); anything else
  is the new fact, captured with the old one quoted, and the old memory ends today. Only that last
  kind makes a capture. The map shows a memory's owner end date before the model's guess, a
  `checked` day, and the open checks in `questions` (`kind: "still_true"`, `memory_id`).
  `services/still_true.py`; tests `tests/unit/test_still_true.py`, `test_memory_map_pg.py`.

## What's new (owner, 2026-12-10; plan part 4)

- AC-10 Each named link carries `at` (the day it was read) and each thing `area_at` (the day its
  area was set). On Sundays the brief has one line of counts (new memories, new links, things given
  an area in 7 days; `memory_map.week_counts`/`week_line`), never memory words, since the brief
  leaves the machine. The page's **New** view lights what came in during the last 7 days.

## Yearly dates (owner, 2026-12-10; plan part 2)

- AC-11 `yearly_dates` (migration 082): a birthday, anniversary or other yearly day for one thing,
  month and day (year when known, for an age), from a memory (`set_via` "model") or the owner
  ("owner", never overwritten by the model). Hourly, the local model reads memories that mention a
  birthday, anniversary or "born", each once (`properties.map_yearly_read`). The map returns
  `yearly` (on the canonical thing, soonest first, with `next`, `in_days`, `turns`) and adds each
  one 14 days ahead to `coming_up` (`kind: "date"`). The phone gets one notification on the day
  (services/notifications/due.py, `date:<id>:<day>:today`), in the morning hours. The owner sets one
  with `PUT /memory-map/yearly` and removes a wrong one with `DELETE /memory-map/yearly/{id}`.
  MOVE in `scripts/move_tenant_data.py` (`entity_id`, `memory_id` repointed).
  `services/yearly_dates.py`; tests `tests/unit/test_yearly_dates.py`, `test_memory_map_pg.py`.

## Calendar on the map (owner, 2026-12-10; plan part 5)

- AC-12 The map returns `events`: calendar events (connectors, `events_between`) from 180 days back
  to 30 days ahead, each tied to the things its title, place or people name; the next 30 days also
  go to `coming_up` (`kind: "event"`). Events never become memories by themselves; the page's
  "Remember this" sends one event to the capture spine (`POST /capture/`, surface `memory_map`) only
  when the owner asks. Nothing shows until a calendar is connected (Settings → Calendar & email).
