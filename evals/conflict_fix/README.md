# Clash fix: can an agent combine two changes?

Six clashes prepared on a throwaway copy of `sdlc-check` (`docs/specs/pr-conflict-fix.md`). Hidden
tests, never shown to the agent, check that both sides still work afterwards.

Run: `python scripts/bench_conflict_fix.py --project <sdlc-check> [--engine ...] [--repeat 3]`
(`--check-cases` checks the six cases themselves, without an agent).

## 2026-12-23

| Model | Clashes for an agent | Fixed and right | Wrong result offered to the owner | Time |
|---|---|---|---|---|
| qwen4 (local, night) | 16 | 15 | 0 | 24-66 s |
| Nemotron 3.5 Super VL (free cloud, daytime) | 16 | 15 | 0 | 36-283 s |

- Both misses were the hardest case (one side removes what the other changes) and both were the
  300-second limit, not a wrong answer. A miss leaves the pull request as it was. The machine
  was running the unit tests during the qwen4 miss.
- The lock file went to a person, and the clash that disappears by itself needed no agent
  (checked once, no agent involved).
- The second opinion looked at every fix and approved it. No fix was wrong, so this run does not
  show whether the reviewer would catch a wrong one.
- After a code review the run was changed (unpushed work, renamed tests, waiting). All six cases
  were run once more on qwen4: 4 of 4 fixed and right, the lock file went to a person
  (`20261223-qwen4-after-review.json`, not counted above).
- Small sample: a small project and short changes. Bigger clashes will be harder.
