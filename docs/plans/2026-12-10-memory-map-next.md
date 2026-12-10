# Memory map: what comes next (plan)

**Status:** Approved (2026-12-10). Owner: "go with suggested" — every **Decide** below takes the
suggested answer: 5 questions, Sunday 07:00, ask again after 6 months; birthdays 14 days ahead,
notified on the day only; plain search first; weekly "map learned" line in the brief: yes; past
events never become memories automatically ("Remember this" button); statement file deleted after
import. Still open: which bank first (Part 6 waits for it). Part 7: port moved to loopback and the
2 old pairings revoked (undo file kept); the "Map" label needs no translation work, because the
other UI languages have no Life labels yet and fall back to English.
Owner, 2026-12-10: "we can plan in-depth points and after planning everything we can do".

Builds on `docs/specs/memory-map.md` (map, areas, named links, questions, coming up, timeline) and
`docs/specs/about-you-questions.md`. Everything runs on the home machine with the local model; no
personal data goes to a cloud model.

Each part says: what the owner sees, what already exists, what is new, the choices the owner makes
(marked **Decide**), and the rough size.

---

## Part 1: "Is this still true?" (weekly check)

**What you see.** Once a week, on Sunday morning, Jarvis gives you up to 5 short questions, for
example "You work at X. Still true?" with three buttons: **Yes** / **No, it ended** / **Changed…**.
They appear in three places: the map's panel (a "Check" list per area), the daily brief, and the
phone app.

- **Yes:** the memory counts as checked today and is not asked again for 6 months.
- **No, it ended:** the memory gets an end date (today, or a month you pick). It stays on the
  timeline and leaves the "Now" map.
- **Changed…:** you type the new fact (e.g. "Now works at Y"). It is saved as a new memory, and the
  old one is marked replaced. Both show on the timeline.

**Which memories.** Facts that can change (job, address, loans, school class, health conditions,
devices) that were not checked or mentioned in the last 6 months. Never fixed facts (birthplace,
names) and never memories that are dated plans. The local model sorts memories into "can change /
fixed" once, and the answer is stored with the memory.

**What exists.** `services/identity.py` `challenge_stale_beliefs` (only for identity-tagged
memories); memory status `superseded`; the map's timeline (AC-7/AC-8); `about_you` questions and
their Save/Skip box on the map.

**New.**
- A small `memory_checks` table: memory id, asked on, answer, answered on.
- A weekly job (Sunday 07:00 local) that picks the questions.
- An API for the three answers. "Changed" goes through the normal capture, so the new fact is
  extracted like any other memory.
- On the map: a "Check" list per area, and a small "✓ checked" mark in the memory panel.
- An `owner_until` date for "No, it ended", kept apart from the model's date guess, and used first.

**Decide.**
1. How many questions a week: 5 (suggested), 3 or 10?
2. Which day and time: Sunday 07:00 (suggested)?
3. After "Yes", ask again in: 6 months (suggested) or 12?

**Size.** About 1 day (API + job + map list), plus a test pass in the browser.

---

## Part 2: Birthdays and other dates that repeat every year

**What you see.** Family birthdays, anniversaries and other yearly dates show as **coming up** on
the person's dot (amber ring) 14 days before, in the daily brief 3 days before and on the day, and
as a phone notification on the morning of the day. Each one shows on the timeline as a small mark
every year.

**Where the dates come from.**
- Your answers to the about-you questions (birthdays of family members are in the bank).
- Any memory that says one ("Mother's birthday is 12 March").
- Contacts, if Google contacts are connected later (`connectors/store.py` `birthdays_between`
  already reads them for the brief).

**What exists.** One-time reminders (`intentions`, `services/reminders.py`); the brief's birthday
lines for contacts; the map's `coming_up` list.

**New.**
- A `yearly_dates` table: thing (entity) id, kind (birthday, anniversary, other), month, day,
  optional year, the memory it came from, and who set it (model or owner).
- The hourly map job reads yearly dates out of new memories (local model, once per memory) and the
  owner can correct or remove them in the panel.
- `coming_up` and the brief include the next date for each one; the phone notification uses the
  existing notification path.
- When the year is known, the brief can say the age ("turns 5").

**Decide.**
4. How early on the map: 14 days (suggested) or 30?
5. Notifications: on the day only (suggested), or also 3 days before for gift planning?

**Size.** About 1 day.

---

## Part 3: Search on the map

**What you see.** A search box at the top of the map. As you type, matching things (names) and
memories (words in the text) are listed. Pick one and the map zooms to it and opens its panel.
Things that do not match fade. Esc clears it.

**What exists.** The page already has all names and memory texts loaded; search on the server
(`api/search.py`) exists for meaning-based search.

**New.**
- Page only: a search over the loaded data (names first, then memory text), so it is instant and
  works offline.
- Optional: an "Ask by meaning" button that uses the server search for questions like "medicines"
  that match no exact word.

**Decide.**
6. Is the plain-word search enough for now, or should the meaning-based button come in the same
   step?

**Size.** Half a day (plain search); half a day more for the meaning button.

---

## Part 4: "What's new" view

**What you see.** A **New** button next to Now / All time. It shows only what came in during the
last 7 days: new memories, new things and new named links are bright, the rest fades. A short list
in the panel reads like "3 new memories · 2 new links · 1 thing moved to Health", each with Undo or
Fix. This is how wrong guesses by the model get caught early.

**What exists.** Every memory, link and area change has a saved time (`created_at`, `updated_at`);
the panel already edits and drops memories and moves things between areas.

**New.**
- The map API also returns when each link and area was set (`created_at` on links,
  `entities.updated_at` with `area_via`).
- Page: a New view (7 days; 30 days on a second click) and its list.
- An optional weekly line in the brief: "This week the map learned 12 things. Look?"

**Decide.**
7. The weekly line in the brief: yes (suggested) or no?

**Size.** Half a day to 1 day.

---

## Part 5: Calendar on the map and timeline

**What you see.** Your calendar events show under **coming up** for the people and places they name,
and as marks on the timeline (future ones to the right of Today). Past events can turn into
memories only if you say so.

**What exists.** The whole calendar connector is built (`docs/specs/connectors.md`, plugin
`plugins/calendar/`): ICS secret link or Google sign-in, sync every few minutes, recurrence, brief
"Today", tools `calendar_events` / `calendar_next`. It only needs your link.

**Owner step.** Google Calendar → Settings → your calendar → "Secret address in iCal format". Paste
it in 3006 → Settings → Calendar & email → Add account → ICS link. It is stored encrypted on this
machine. (Google sign-in also works and is live rather than delayed; the settings card explains
both.)

**New.**
- The map's `coming_up` takes calendar events of the next 30 days and ties each to the things it
  names (same matching as bills).
- The timeline shows them as hollow marks (events, not memories).

**Decide.**
8. Should past events ever become memories (e.g. "Went to Chennai for X")? Suggested: no, not
   automatically; a "Remember this" button on an event instead.

**Size.** Half a day after the link is added.

---

## Part 6: Bank statement into Money

**What you see.** In 3006 → Money, an **Import statement** button. Pick the file your bank gives
you; it shows what it found (transactions, recurring payments such as EMIs, SIPs, insurance and
subscriptions), you tick what is right, and only then is anything saved. On the map, the Money area
gains things like each loan and policy, with "coming up" for the next payment date.

**What exists.** `services/finance/money.py`: CSV statement import with duplicate checks
(`POST /money/import`), categories, budgets, bills from mail.

**New.**
- PDF statements: most Indian banks give PDF. Text is read on this machine (no cloud), then the
  rows are parsed per bank layout; a password-protected PDF asks for its password once and does not
  store it.
- Recurring payment finder: same payee, similar amount, monthly → offered as a recurring bill with
  its next date.
- Confirm screen before saving; an undo for the whole import.

**Owner step.** One statement file (CSV is easiest, PDF is fine) from the bank you use most.

**Decide.**
9. Which bank first? (Each bank's PDF layout is different; one is built and tested at a time.)
10. Keep the statement file after import, or delete it once parsed? Suggested: delete; keep only the
    transactions.

**Size.** 1–2 days for the first bank's PDF; CSV works now.

---

## Part 7: Safety and small items (outside the map)

- **11435 port.** The local model bridge listens on every network (`0.0.0.0:11435`). Change it to
  `127.0.0.1` so only this machine can reach it. The bridge belongs to another session's setup, so
  this needs the owner's yes and a check that nothing on the laptop or phone calls it directly.
  Size: 15 minutes plus a check.
- **Old phone pairings:** remove the 2 unused pairings from October (the emulator and an old pairing
  of the same phone). Needs the owner's yes; removal is logged with an undo file.
- **Map in other languages:** add the menu label "Map" to the other UI languages. 10 minutes.
- **Carried over:** the Python Study cards and the 3 repeating Chat jobs, checked and reported
  separately before any change.

---

## Suggested order

| Step | Part | Why this order | Needs from the owner |
|---|---|---|---|
| 1 | 7: port + small items | Quick safety fix | Yes for the port and the pairings |
| 2 | 1: Still true? | Keeps every later part accurate | Answers 1–3 |
| 3 | 4: What's new | Catches model mistakes early | Answer 7 |
| 4 | 3: Search | Map gets bigger with every step | Answer 6 |
| 5 | 2: Yearly dates | Works best after the family questions are answered | Answers 4–5; answer some about-you questions |
| 6 | 5: Calendar | Ready as soon as the link is added | ICS link; answer 8 |
| 7 | 6: Bank statement | Largest; one bank at a time | A statement file; answers 9–10 |

Each step ships on its own (pull request → checks → release → browser check), and the spec
(`docs/specs/memory-map.md`) gets its acceptance lines as each part is built.

## Not in this plan

- Off-site backup (parked until last, as agreed).
- Hobby data move (around 23 December).
- Anything that sends personal data to a cloud model.
