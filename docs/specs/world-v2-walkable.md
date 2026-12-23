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

## Not in v2 yet

1. **Worker and dev-runner events.** `ws_event_handler` is subscribed only in the API process (`life_graph/main.py`), so jobs and coding
   agents in the other two processes never reach the feed. The page says "API events only". Needs a life-graph change and a release.
2. "While you were away" on opening, a daily lesson, and recording the owner's decisions on houses.
