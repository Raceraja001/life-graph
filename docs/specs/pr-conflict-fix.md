# Fixing a clash between two pull requests: Feature Spec

> **Status: Draft, waiting for the owner.** Nothing here is built. Written 2026-12-23 after a
> live test on `sdlc-check`.

## In short

Two agents work at the same time and change the same lines. The first pull request is merged. The
second one now clashes and cannot be merged. Today it stays stuck until a person fixes it.

With this change, Life Graph fixes the clash itself:

1. It notices that an open pull request clashes.
2. It brings the newest code into the task's branch. Git marks the lines that clash.
3. If any lines clash, a fresh agent run fixes only those.
4. All the checks and the reviewer run again.
5. You approve the update, as you approve everything else. Then you merge.

If it cannot fix the clash, it tells you and changes nothing.

## Why

Measured on 2026-12-23: pull requests #3 (renewals) and #4 (lending fix) both added tests at the
same place in `tests/test_desk.py`. After #4 was merged, #3 was refused, which is right, and then
nothing more happened. The existing hand-back (`driver_pr_feedback_enabled`, Phase 4b in
[agent-drivers.md](agent-drivers.md)) was tried and stopped at once, for three reasons:

- `qwen_code` cannot continue a finished session: its home directory is deleted after each run.
  The free cloud models run on a driver that cannot either.
- The hand-back asks the agent to run `git merge`. These agents may edit files, not run git.
- The watch stopped **without telling anyone**.

Starting the task again from the newest code did work (55 seconds, all checks passed). That is
the fallback today, but it throws away reviewed work and somebody has to notice.

## Rules

**US-1 A clash is found.**
- **AC-1.1** GIVEN an open pull request of a dev task WHEN GitHub reports `CONFLICTING` THEN a
  clash fix starts within one check (`driver_pr_feedback_poll_minutes`, 10 minutes). "Not known
  yet" is not a clash; it is looked at again on the next check.
- **AC-1.2** It works for every driver, with or without a kept session or worktree: the fix
  starts in a **new** worktree at the head of the task's branch.
- **AC-1.3** GIVEN the pull request's head is not the commit Life Graph verified (somebody pushed
  to it) THEN nothing is changed and the owner is told.

**US-2 Life Graph does the merge; the agent only edits.**
- **AC-2.1** Life Graph fetches the base branch and merges it into the branch, in the worktree.
  The agent never runs git.
- **AC-2.2** GIVEN the merge has no clash after all THEN no agent runs; the checks do.
- **AC-2.3** GIVEN clashing lines WHEN the agent runs THEN it gets the original task, the list of
  clashing files, and one instruction: keep what both sides meant.
- **AC-2.4** GIVEN the agent changed a file that did not clash THEN the fix is refused, except a
  test file the task had already changed.
- **AC-2.5** GIVEN a clash marker is left in any file THEN the fix is refused.
- **AC-2.6** A clash in a lock file, a migration or a binary file is not given to an agent. The
  owner is told.

**US-3 Nothing gets in unchecked.**
- **AC-3.1** The full check chain and the second opinion run again. They judge the task's change
  against the **newest** base, so the other pull request's work is not counted as this task's.
- **AC-3.2** No test from either side may disappear (`no_test_weakening`, against both sides).
- **AC-3.3** The result is a normal merge commit on the same branch. Never a force-push, never a
  second pull request.
- **AC-3.4** Nothing is pushed until the owner approves "Update PR #n". The old "Merge PR #n"
  approval is closed with the reason "replaced by the clash fix", so it cannot be tapped by
  mistake.

**US-4 It stops, and says so.**
- **AC-4.1** At most 2 tries per pull request and base commit. After that the watch is
  `needs_you`.
- **AC-4.2** **Every** time a watch stops without the pull request being merged or closed, the
  owner gets one message with the pull request and the reason in plain words. This also covers
  today's silent stops (`resume_unsupported`, `no_workdir`).
- **AC-4.3** The kill switch, the budget and the routing rules apply as for any unattended task:
  a free cloud model in the daytime, qwen4 at night.
- **AC-4.4** GIVEN a fix fails THEN the branch, the pull request and the base are exactly as
  before.

**US-5 The Approvals page shows it.**
- **AC-5.1** A clashing pull request says "Clashes with newer code. Life Graph is fixing it." in
  place of the Merge button, or "Needs you" with the reason.
- **AC-5.2** "Update PR #n" shows only what the fix changed, not the whole pull request again.

## How

| Part | Change |
|---|---|
| `services/dev/pr_watch.py` | Discovery no longer needs a kept worktree. A clash goes to the new fix; failing checks and review comments still go to `continue_task`. Every stop tells the owner. |
| `services/dev/conflict_fix.py` (new) | Worktree at the branch head, merge, sort the clashing files, brief, marker check, tries. |
| `drivers/dispatcher.py` | A run that starts from a prepared worktree and uses the merged base commit for the checks. The steering code already runs an agent without a session in a prepared worktree; reuse that. |
| `services/dev/github_pr.py` | Push a merge commit onto the existing branch, pinned to the verified commit, as today. |
| `services/approvals.py` | "Update PR", and closing the approval it replaces. |
| Life Graph UI | The two texts in US-5. |

No new table: `pr_watches` already holds the state, the rounds and the reason.
New setting: `driver_conflict_fix_enabled`, off until the test below passes.

## Test before it is switched on

1. Unit tests for each AC, with real git repositories in a temporary folder.
2. **Six clashes prepared on purpose** in `sdlc-check`: both sides add tests in one place (the
   real case), both change one function, one side renames what the other uses, one side deletes
   what the other changed, a lock file, and a clash that disappears by itself. Hidden tests check
   that both sides still work.
3. Run them on qwen4 and on the free daytime model.
   **Pass:** no wrong result reaches an approval, and at least 3 of the 4 clashes meant for an
   agent are fixed.

## Not included

- Merging without the owner. That stays with the existing trust rules.
- Two changes that merge without a clash but break each other. The checks on the newest base catch
  this for a clashing pull request; for the others it needs its own step ("test again before
  merging").
- Avoiding clashes by not starting two tasks on the same files. A good next step, and cheaper than
  fixing them.

## Decisions for the owner

1. **Should the fix start by itself?** Suggested: **yes**. It costs nothing on free models and
   qwen4, and nothing is pushed without your approval. The other choice is a "Fix the clash" button.
2. **Which projects?** Suggested: `sdlc-check` first, then every project where agents may open
   pull requests.
