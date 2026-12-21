# Qwen Code becomes the dev agent's default engine (2026-12-21)

The owner asked: "switch the Life Graph dev agent to Qwen Code". This log
records what changed, why, how it was checked, and how to undo it.

## Why Qwen Code

A harness benchmark ran on 2026-12-20, outside this repo, in WSL
`~/harness-bench`. It compared three harnesses on the same local model, qwen4
(Qwen4-35B-A3B on Basalt), on eight hidden-tested, multi-file tasks, each run twice:

| | passed | median | timeouts | tokens per run |
|---|---|---|---|---|
| Qwen Code 0.30.8 | **16/16** | **73 s** | **0** | ~620k |
| DeepSeek Harness (dsh) 0.3.0-rc.4 | 15/16 | 91 s | 2 | ~980k |
| OpenCode 2.5.1 | 15/16 | 108 s | 2 | ~1.77M |

Qwen Code is Apache-2.0.

## What changed (branch `feat/qwen-code-driver`)

- **New driver `qwen_code`** (`life_graph/drivers/qwen_code.py`):
  - Runs `qwen -o stream-json` headless in the task's worktree, on the resident local model. That is `local_resident_api_base` / `local_resident_model`; on this PC it is the Basalt bridge at 127.0.0.1:11435, serving `qwen4`.
  - Billed `local`, and budget-exempt only while the endpoint is local (`drivers/endpoints.py`).
  - **Confinement:**
    - A run-scoped `HOME`: the owner's `~/.qwen` is never read.
    - A run-scoped system settings file, which takes precedence over a workspace `.qwen/settings.json` (checked live). It sets an allowlist of file tools, and excludes the shell, web, agent, worktree, cron, messaging and memory tools. It also turns off hooks, auto-update, telemetry and usage statistics.
    - Approval mode is `auto-edit`, so anything else needs a confirmation that a headless run refuses. Plans run in `plan` mode.
    - Only the `lg_tests` MCP server is allowed.
  - **Tests:** the agent runs tests through the sandbox-only `run_tests` MCP tool. After each round the harness runs the changed tests (`self_check`), continuing the session with `--resume`.
- **Persona `code-fixer-qwen`** (`builtin_personas/23-code-fixer-qwen.md`): the same tools and verifier chain as code-fixer-opencode, pinned to `qwen_code`.
- **New setting `dev_default_code_persona`** (default `code-fixer-qwen`). It replaces the hard-coded `code-fixer-local` defaults for:
  - queued and automation intake tasks;
  - production fixes;
  - nightly suggestions;
  - quality-audit fixes;
  - the default for a task with no assigned persona;
  - the MCP `start_dev_task` default;
  - the default for a project's `nightly_persona` / `fix_persona`.
- **Compute routing:** `code-fixer-qwen` is a local code persona for compute routing. While the owner is active, it yields to the free cloud route or waits, as code-fixer-local does.
- **Fix to an existing bug:** the `run_tests` MCP server was not starting.
  - **Cause:** the shared venv's editable install points at a worktree that was deleted on 2026-12-02 (`.claude/worktrees/dismiss-landed`). Since then, `python -I -m life_graph.tools.run_tests_mcp` has failed with "No module named life_graph.tools". So OpenCode's `run_tests` was unavailable.
  - **Fix:** the server now starts with `-I -c` and puts this process's own package root on the path. That is the prod root in prod, and it is still not the worktree.

## Rollout

- **Fallback when the driver is off:** if `driver_qwen_code_enabled` is false, the pin is unavailable and driver selection picks as before (the local driver). So merging alone does not change engines.
- **The switch:** set `LIFE_GRAPH_DRIVER_QWEN_CODE_ENABLED=true` in the edition's `.env`, then restart the API and worker. That also seeds the new persona.
- **Rollback:** set `LIFE_GRAPH_DEV_DEFAULT_CODE_PERSONA=code-fixer-local` (or set the driver to false), then restart.

## Evidence

- **Unit tests:**
  - 14 new tests in `tests/unit/test_qwen_code_driver.py`.
  - Full unit suite run from /tmp: 10,839 passed. The remaining failures were checked and come from the environment, not this change: `test_github_pr` (local `git push` in temp repos), and `test_about_you` / `test_editions` (paths read relative to the working directory).
- **Live runs:** the real driver class, the real `qwen` 0.30.8 and qwen4 on the bridge, on hard-set tasks graded by their hidden tests. All three passed:

  | task | time | self-check rounds |
  |---|---|---|
  | three-bugs | 103 s | 2 |
  | tax-rounding | 140 s | 3 |
  | credit-notes | 128 s | 2 |

  `run_tests` was connected and used in each.
  - **A first run failed the same three-bugs task.** In that run, the sandbox egress image setting was missing from the test environment, so `run_tests` was unavailable and the model worked blind (125 tool calls, 9M tokens). The verifier chain's `tests_pass` would have bounced that result.
  - **Lesson:** without `run_tests` this engine is much weaker. Keep the verifier images present (they have been pruned before).

## Known limits

- **No shell on the host.** The benchmark runs had a sandboxed shell and these do not, so it is not a like-for-like comparison. Moving the CLI into the per-task runtime, like codex and claude_code, would give it a real shell; that is a follow-up.
- **Token counts include cached input.** Qwen Code reports input tokens with every request's full context, cached reads included, so its token counts are not comparable with the local driver's.
