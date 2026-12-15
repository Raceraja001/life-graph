# life-graph: direction

> **Draft, 2026-12-15, for the owner to correct.** Only the owner changes this file.
> `CHARTER.md` says what life-graph *is* and its rules. This file says what we are doing *now*.
> Every spec, PR or task starts with the three lines in "How work is checked" at the bottom.
> If a request goes against a line here, say which line, and ask which one wins.

## Direction now: refine, don't rebuild (owner, 2026-12-15)
life-graph is **the memory** for everything else (12-08, 12-15), and **the backend for race-app** (11-27). It already does almost everything a personal assistant needs: memory, reminders, bills, money, the calendar, mail, the morning brief, coding jobs and approvals. The list is in personal-assistant `design/capability-map.html`.
- Work makes what exists reliable, used and callable by other apps (uzhavu's AI Assistant module, race-app).
- No new subsystems.

## Decided

| Date | Decision |
|---|---|
| 11-27 | life-graph is the only backend; race-app is its cockpit |
| 11-29 | **Measure before building:** teams, router and council are frozen. Stop adding team or council features. A weekly "keep or not?" sample of merged work |
| 12-01 | Local coding model: qwen2.5-coder:14b everywhere (never the 30B) |
| 12-08 | life-graph stays as the memory |
| 12-09 | Change what exists, don't build new |
| 12-09 | Separate into 5 groups (life, factory, watch, hobby, base). Menu sections done. Hobby data move after the borders have held about 2 weeks |
| 12-09 | Tech watch reads with the local model |
| 12-10 | Memory clean-up and the memory map (3006 /memories/map); life-library facts imported (113 active memories) |
| 12-10 | Memory map next steps (plan PR #598): still-true check, what's new, search, yearly dates, calendar, then **bank import (waiting for the owner to name the bank)** |
| 12-11 | Codex driver on (prod, owner's OK). Gemini skipped (needs a paid licence) |
| 12-11 | The owner approves every prod release |
| 12-15 | **life-graph powers uzhavu's "AI Assistant" module** (subscribed separately): one life-graph tenant per uzhavu person (CHARTER rules 4 and 6), open-world knowledge. uzhavu keeps its own memory for in-platform work. The personal-assistant project is paused |

## Not doing now
- New subsystems or big features. Teams and council stay frozen (11-29).
- The twin architecture (draft PR #604, 12-11) and the Factory/Radar system design (race-app PR #34): drafts only, not building.
- Moving the hobby data before the ~2-week border check.
- Deleting code without the owner's yes.

## Open: owner to confirm
1. **Serving uzhavu users:** a service key allowed every `uz-*` tenant but never `raja` (today keys list their tenants by name). Local models only for personal data (rule 7), while qwen4 has one slot. And how should the module call it: turn on the HTTP MCP (`LIFE_GRAPH_MCP_HTTP_ENABLED`) or use the REST API with a key for the AI engine only? Reminders have no "create" route yet, only the chat tool `reminder_set`.
2. **Bank import:** which bank?
3. **Drafts PR #604 (twin) and race-app PR #34 (system design):** close them, or keep them as reference?
4. **Monday brief / weekly brief:** expected to exist? None was found in the API on 12-15.

## How work is checked
Every spec, PR description or task starts with:
- **Serves:** which line above it carries out;
- **Exists already?:** what was checked in life-graph (and the other repos), and where;
- **Refine or new?:** if new, stop and ask the owner first.
