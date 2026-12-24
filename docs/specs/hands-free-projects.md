# Hands-free projects

**Status:** Built 2026-12-24. Off unless `LIFE_GRAPH_DRIVER_HANDS_FREE_PROJECTS` names a project.

## Why

The owner ordered hands-free development, and still had to tap "Open PR", "Update PR" and
"Merge PR" for every change: a model needs 5 merged code changes per project before it may land
one alone, and a clash fix always waited. For a project the owner names, that waiting goes away.

## What it does

- AC-1: In a named project a verified change opens its pull request and merges it without a person.
- AC-2: A clash fix there updates its pull request and merges it the same way.
- AC-3: The track record (`change_policy.kind_record`) is not needed there. Nothing else is waived:
  proof checks, 150 lines / 3 files, protected paths, UI changes (but see AC-16), the owner's autonomy policy with
  its pause switch and daily cap.
- AC-4: A reviewer without objection and complete checks are a must there, whatever the policy says.
- AC-5: These still go to the owner: anything about passwords, keys or sign-in; code that deletes data
  or files; a deleted file; a binary file or link; a clash where one side had removed the file.
  The approval says why (`payload.autonomy.policy_note`).
- AC-6: The list holds project ids and is a machine setting. An agent cannot add a project
  through the API, the registry or a repository, and renaming a project does not carry it over.
- AC-7: Every landing is recorded as `auto: trusted driver` with "hands-free project" in its note, so
  the daily cap and the night report count it.

- AC-8: A clash fix is written down first and pushed after that, so a restart in between leaves an
  "Update PR" to tap. It lands alone only if its pull request was one that could merge by itself: work a
  person was to decide on (an arena racer, an overruled objection, a review stage, anything filed
  before the switch) keeps waiting. So does work landed after a restart, and a watch the owner stopped.
- AC-9: Nothing merges on code it was not checked with. When newer code landed after the checks, the
  watch brings it in and runs every check again (services/dev/pr_watch.py).
- AC-10: In such a project the base branch, test command and sandbox settings are the owner's to
  change, as with `auto_merge` on (kernel/project_registry.py).

- AC-11: `tests_pass`, `diff_coverage` and `change_explained` always run there, whatever the project's
  settings say (drivers/verify_chain.py). In a Bun project `diff_coverage` measures TypeScript with
  the whole suite (services/dev/bun_coverage.py).
- AC-12: A change waits for the owner when no coverage was measured for one of its files (a stylesheet,
  SQL, settings; or Python and TypeScript together), when it removes code with nothing in its place, or
  when Bun cannot tell whether a changed one-line function was called. A removed duplicate is not gone
  (owner, 2026-12-24): one whole TypeScript function that uses only its own names, whose exact copy is in another
  file of the same change, and which the file now imports from there (services/dev/moved_code.py). It
  reads only the diff; what it does not fully understand counts as gone.

- AC-13: One landing at a time. While a change is about to merge by itself, the project's next new task
  waits, at most 15 minutes per change, and says so. Follow-up rounds and rechecks never wait
  (services/dev/landing_hold.py).
- AC-14: A pull request opened in the last hour merges within about a minute of its checks
  turning green (workers/landing.py); older ones on the quarter hour, as before. The jobs that merge and watch pull requests take turns
  (workers/pr_turn.py), so nothing merges beside a change it was not checked with.
- AC-15: A recheck that ran out of tries starts again when newer code lands, at most three times per
  pull request. The owner is told once.

- AC-16: A UI change waits for the owner, except one that only adds web code no screen uses yet
  (owner, 2026-12-24; services/dev/unseen_web.py). Counted from where the branch left the project's own
  branch, every changed file is in the app's `src` folder and is a new TypeScript module (not a component, a
  stylesheet or an `index.ts`) or a `.test`/`.spec` file. No new name can stand in for an existing file, none
  reaches outside its own module (`declare`, `///`), and the app is a plain Vite app whose code names every
  file it loads. Then no existing file can import the new ones. Anything else, a one-line edit of an
  existing web file included, waits as before; so does such a change after a clash fix.

AC-5 looks at words in the diff, so it is a second net and not a proof. That is why this is for
projects where a wrong merge is cheap and can be reverted.

## Switching it on

`LIFE_GRAPH_DRIVER_HANDS_FREE_PROJECTS=<project id>[,<project id>]`, then restart the API, the
worker and the dev runner. Approvals filed before keep waiting for the owner.
