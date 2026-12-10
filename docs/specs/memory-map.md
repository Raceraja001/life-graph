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
- AC-3 (next) An API returns the map for a tenant: entities with area and memory ids, active
  memories, named links; and lets the owner set an entity's area, merge two entities, or hide one.
- AC-4 (next) New memories get areas and named links from the local model as part of ingest.

## Known limit

Folding two entities in a tenant move can make two identical links; the unique index then refuses
the move and it rolls back. Rare; fix if it happens.
