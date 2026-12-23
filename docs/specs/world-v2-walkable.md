# World v2 — a walkable 3D town of life-graph — Feature Spec

> **Status: built, waiting for the owner's review.** Decided 2026-12-22/23: the owner asked for a real, game-like 3D world.
> v1 (`docs/world/v1/`) stays as it is. v2 reads the same generated `data.js`, quiz, Ask server, relay and browser notes.

## What it is

A town on an island. Each district is a folder and each house is a real file. Two ways to move: **Fly** (watch from above) and
**Walk** (third person: WASD, Shift, Space, E; a thumb stick on phones). Press E at a door to go inside a file.

| In the world | Meaning (from the code) |
|---|---|
| Floors | One more floor is about twice as many lines; round tower: over 1,400 lines |
| Lit windows | Changed in the last 30 days, more light for more changes (visible at night) |
| Orange awning | The file defines API routes |
| Grey barn | Many small files grouped together |
| Benches, bookshelves inside | Functions, classes (the first 14 in the file) with line numbers |
| Red / blue doors inside | Files that use this one / files it uses (up to 8 each); walking through one goes there |
| Barrels inside | Tables (approximate, as in v1; up to 8) |
| Fire and smoke | A real failure event, for 60 seconds |
| Yellow flag | The owner's note |

**Scenery, not data:** landscape, landmarks, clock time, and people without a name. The page says so.

## Rules

1. The honesty rules of `world-3d-map.md` apply. With no feed, agents say "no live data"; previews are marked SIMULATION.
2. Offline: three.js and its glow passes are vendored; buildings and people are made in code, no downloaded models.
3. Quality drops by itself on slow machines (glow, then shadows). `?q=high|medium|low` fixes it.

## Checked (2026-12-23)

- [x] All 477 front doors reachable on foot; no overlapping houses.
- [x] All 477 interiors build; all 2,834 benches and 2,804 doors reachable.
- [x] Walk, jump, enter, go through a door, leave, walls hold; five tours to the last stop; quiz; search; notes; Ask.
- [x] 60 frames per second at full quality on the RTX 5080 at 1440×860. **Not measured on a laptop or phone.**

## Live events from the worker and the coding agents

The event bus is per process, and only the API sent its events to `/ws`. `life_graph/workers/live_events.py` now forwards those of the
ARQ worker and the dev-task runner through Redis, with the same tenant rules. It takes a production release to go live.

- `driver:steps` (the full content of a coding run) is never forwarded; a payload over 200 KB is left out, the event still goes.
- Cron jobs emitted nothing, so each now reports `worker:job:completed` (at most every 4 minutes per job) or `worker:job:failed`
  (always, including a timeout). They carry a job name and a duration, no tenant's data, and are the only types sent to every tenant.
- A job that catches its own errors and returns normally still counts as finished.

## While you were away

Opens by itself after 30 minutes away (or from the welcome panel): failures first, then what happened, then code changes, with a walk
to each house. A house with a missed failure smokes until the owner presses **Got it**.

- The relay keeps **type, source, time and failed yes/no** of each event for 14 days in `~/.local/state/life-graph-world/events.db`
  (`/history?since=<ms>`). Never any content. A run that ends with `success: false` is marked failed; its event type does not say so.
- **It says what it does not know**: when recording began, every time life-graph could not be heard (also short ones), and when the
  worker was silent for over 11 minutes (it reports every 4, so it or Redis was down). It says "None" only when it heard everything.
- The live feed never waits for the file. If the file is locked, full or missing, `/history` answers "unavailable", not half a list.
  A broken file is set aside as `events.db.corrupt-<time>` and a new one starts.
- **Got it** covers only what was on screen. A tab left open counts as away while it is hidden or the computer sleeps.
- Limits: only the owner's tenant and the shared worker jobs. Agent tasks of the `default` tenant (the daily scout and admin runs) are
  not visible. Code changes are per day, and a house shows only its latest one.

## Permanent plots

Houses were placed by size, so a growing file moved its neighbours. Now each file gets a plot once and keeps it until it is deleted.
`docs/world/plots.seed.json` (committed) is the town as first built; the nightly run adds new files in `docs/world/v1/plots.json`
(not committed). Districts have spare plots and never change size: when one is full, new files stand in its barn. New top-level
folders are built behind the town. A deleted file's plot stays reserved for 30 days, so a file missing for one night comes back
to the same place. A renamed file is a new house. v1 keeps its old layout.

## Not in v2 yet

1. A daily lesson, and recording the owner's decisions on houses.
