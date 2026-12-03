# Autonomous App Development — Roadmap Spec

> **Status: Built (2026-10-14).** Phases 0–4. Phase 5 (Bun workspaces): sandbox side built
> 2026-11-28, agent side in progress. The user handed this over to build end to
> end ("you can decide and complete these… third party info needed means, use
> stubs"). Each item records what was built and what is stubbed.

## Goal

Take an application from idea → plan → code → verification → merge → deploy →
monitoring → fix, with a human needed only for real decisions:
- disagreements;
- deploys;
- spending more money.

The pipeline already worked for one Python project, but only under close
watch. On 2026-10-13 a human had to rescue it from:
- restarts killing tasks;
- a stale backend;
- a preview server stealing tasks;
- an unpushed base branch;
- an exhausted budget;
- a Python-only verifier.

## Constraints kept

- **Budget:** the $10 monthly cap is not raised; that spends the user's
  money. The free local driver and in-session work carry the load.
- **Pilot project:** the real product (uzhavu) is not the pilot, because
  agent PRs would land on a live product's repo. A fixture app in
  `tests/fixtures/apps/` stands in, and uzhavu can opt in later through
  project settings.
- **Third parties are stubbed behind settings:** a GitHub repo for new apps,
  a deploy target, an Anthropic API key and OpenCode's binary. Code paths are
  real and tested with fakes, and switching on is configuration.

## Phases

### Phase 0 — The pipeline survives on its own — BUILT (ee77965)
1. **Restart safety.**
   - The API runs without `--reload` by default (`DEV_RELOAD=1` opts in).
   - `scripts/restart-api.sh` restarts only once no dev task is running.
   - A task interrupted by a restart is re-queued once instead of failed.
2. **Pinned base branch.** Setting `base_branch` on a project means:
   - each dispatch fetches `origin/<base>` and cuts its worktree from it,
     not from whatever the local checkout is on;
   - the PR targets that same branch.
3. **CI on agent PRs.** CI runs on pull requests into any branch, not just
   master. The merge gate already requires every reported check to pass.

### Phase 1 — Verify applications, not just Python — BUILT
4. **Node sandbox.** A `node:22` verifier image; `acceptance_tests_pass`
   resolves JS/TS test refs (`path.test.ts::name`) to vitest or jest.
5. **End-to-end verifier `app_e2e_pass`.** It starts the app in the sandbox
   (`sandbox_start_command`), waits for its port, then runs the e2e command
   (Playwright or plain HTTP checks) against it.
6. **Pilot fixture app** with unit and e2e tests, exercised by an
   integration test.
6b. **Rendered-UI checks (2026-12-01, race-app `docs/research/2026-12-01-ui-design-capability`).**
   - `ui_geometry` (`services/dev/ui_geometry.py`): for a diff touching UI files in a project
     with a `ui_recipe`, starts the dev server inside the `verifier-ui` image (Playwright's
     Chromium, axe-core as an unmodified dependency; `--network none`, the browser reaches only
     the server on loopback), renders the affected routes at 390px and 1440px in dark and light,
     and fails on overflow, off-screen elements, tap targets under 44px on the phone, clipped
     text, axe serious/critical issues and console errors that the change introduced (the base
     commit is rendered too; its problems are "known"). Anything that stops it running on a UI
     diff is inconclusive, never a pass. Proven on `tests/fixtures/ui_geometry`.
   - `ui_recipe` (registry): dev-server command, loopback base URL, routes and states (clicks),
     auth fixture. Without one, a UI change's approval says "UI not checked" (`payload.ui_check`).
   - Phone before/after screenshots are kept in `dev_task_artifacts`
     (`GET /kernel/drivers/tasks/{id}/screenshots`); the approval push carries the "after" one as
     its `image` through a short-lived token (`GET /push/shots/{id}?t=`).
   - Design-quality rules (2026-12-03, race-app `docs/research/2026-12-03-new-app-design-decision.md`,
     wave 2 item 1): 28 of Impeccable's 62 deterministic rules (pbakaus/impeccable@33b3a1724d,
     Apache-2.0, reimplemented in `ui_check/quality.cjs`; THIRD_PARTY_NOTICES) plus three of our
     own (off-scale-spacing, focus-not-visible, motion-without-reduced-motion), measured in the
     same render and compared base-vs-head like the rest (`design:<rule>` findings). Each rule is
     `enforce`, `report` or `off` per project (`ui_check/quality.py`): a design-kit app
     (`house_rules` or `design_system.tokens_json`) enforces all but the advisory and noisy
     ones, every other project only reports; `ui_recipe.quality` (`default`, `rules`,
     `tokens_json`) overrides. The token rules read the kit's `tokens.json` scale and are off
     without it. Report-only findings go to `evidence.design_report` and to `ui-check` as notes;
     they never fail. Proven on `tests/fixtures/ui_geometry/design` (one planted page per rule).
     Report-only on race-app main `c71b817` (5 routes x 4 viewports): tiny-text 106,
     undersized-ui-text 86, flat-type-hierarchy 16, side-tab 12, nested-cards 8,
     focus-not-visible 2, line-length 2, all others 0. The first three are noisy on that
     deliberately dense UI and stay report-only by default (`quality.NOISY`, with the reason).
     off-scale-spacing is enforced on kits from design-kit v2 up (`quality.KIT_SINCE`, read
     from the tokens file's version): v1's starter components used Tailwind's 12px and 10px
     steps, which the Open Props scale does not have, so v2 moved the components onto scale
     steps (4/8/16px) instead of adding non-Open-Props values to the scale. A v1 kit only
     reports it. Proven on habit-tracker (kit regenerated at v2): 0 off-scale findings.
   - `design_system` (registry) grounds UI tasks: the dispatcher appends the project's token
     names, the components the target uses and one sibling page (`services/dev/ui_target.py`),
     within the test-target budget, from the worktree and registry only.
6c. **Mockup-first for larger UI tasks (2026-12-02, same research, wave 2).**
   - Step 4m (`drivers/mockup_step.py`, after triage): a UI task that names
     `driver_ui_mockup_min_files`+ UI files, is a new page or redesign, asks for a mockup, or
     was created with `mockup_first: true` (`POST /kernel/drivers/tasks`) first runs the driver
     on one mockup page under `<ui_root>/mockups/`, built from the real components it changes
     with sample data and wrapped in the project's `design_system.frame_path` (its theme).
   - `services/dev/ui_mockup.py` exports it with the project's own Astryx CLI
     (`astryx experimental export`, pinned to `driver_ui_mockup_astryx_version` and JSON
     `apiVersion` `driver_ui_mockup_api_version`; anything else is refused) and screenshots it
     at 390px and 1440px in the `verifier-ui` sandbox (`ui_check/mockup.cjs`, no network,
     worktree read-only). The HTML and PNGs are `dev_task_artifacts` (kinds `mockup_html`,
     `mockup`; `GET /kernel/drivers/tasks/{id}/mockup[/{artifact}]`, the HTML served under a
     sandbox CSP). The task parks (`park.reason = "ui_mockup"`) on a `ui_mockup` approval.
   - Only the owner decides it (`services/approvals.OWNER_ONLY_KINDS`, 403 for a delegate). A
     reject needs a reason (422 without): the first sends the task back for one revision with
     that reason, the second dismisses it (`services/dev/ui_mockup_decision.py`).
   - Approved: the next run gets the mockup's source back from the exported file
     (`astryx experimental import`, `ui_check/mockup_import.cjs`, which also flags hand edits)
     and its landmarks in the packet; `ui_geometry` compares the phone renders with the
     mockup's headings and controls (`mockup_match`, a hint on the PR approval, never a gate).
   - The path follows `design_system.kind`: the above is the Astryx path. Every other kind
     (2026-12-03, first for the shadcn starter apps of `POST /design/apps`) takes the *preview*
     path (`services/dev/ui_mockup_preview.py`): the agent writes one static preview page in
     the project with its own components and tokens; life-graph adds a throwaway HTML page
     and entry next to the app's own (`index.html` copied, so its head and colour-scheme
     script stay; the entry imports the app entry's stylesheets and mounts the page). The
     project's `ui_recipe` dev server renders it through `ui_check/check.cjs` at 390/1440px,
     dark and light (full-page shots, `shot_widths`), with every `ui_geometry` check and axe
     colour contrast on it, plus `token_contrast` on the kit's tokens; the findings go on the
     approval (`payload.checks`, detail), never a gate. The approval is the same `ui_mockup`
     (owner only, one revision, then dismissed); `payload.screenshots` stays the dark
     phone/desktop pair for the card and `screenshots_all` adds light. No HTML file is stored.
     The worktree is reset after the round; once approved, the page is put back as the
     build's reference and removed before verification and again before landing
     (`_drop_mockup_reference`). React apps with a Vite-style `index.html` entry only, so far.
   - A project with neither path (no design system, a preview project without a `ui_recipe`
     or a React `index.html` entry) records "mockup unavailable: <why>" and the task
     proceeds as before; so does a mockup run or render that fails.

### Phase 2 — Engines and hands-off approvals — BUILT
7. **OpenCode driver.** `opencode run` headless **on the host** (bash denied, allowlisted
   env; tests run in the verifier sandbox; not yet in the task runtime); unavailable
   until the binary is installed, then compared on the scorecards.
8. **Auto-approval policy for plans.**
   - A small plan (at most `auto_plan_max_tasks` tasks, touching no
     sensitive paths) from a driver with an established record approves
     itself.
   - Deploys and dissent never do.
9. **Planner rules.** No verification-only tasks; generated docs are
   regenerated inside the task that changes the code.

### Phase 3 — Close the loop — BUILT
10. **Post-deploy smoke check and rollback.** A `smoke_command` runs after
    `deploy_command`; on failure `rollback_command` runs and a finding is
    filed.
11. **Production findings become dev tasks.** A failing health or smoke
    check files a fix task as a suggestion (an approval), deduplicated per
    finding.

### Phase 4 — Idea to app, commercial readiness — BUILT
12. **Bootstrap.**
    - `POST /kernel/drivers/projects/bootstrap` scaffolds a new app from a
      local template, `git init`s it and registers it as a project.
    - It optionally starts a plan-only task from the idea.
    - Creating the GitHub remote is stubbed (a local bare repo).
13. **Commercial switches.**
    - **Auth:** `driver_claude_code_auth = oauth | api_key`. The API-key
      mode passes `ANTHROPIC_API_KEY` (by name) into the driver container instead of the
      personal login.
    - **Recording consent:** a per-tenant opt-out for step recording.
    - **Isolation:** per-tenant scratch and worktree directories. Process isolation is
      `driver_claude_sandbox` (`task` = the per-task runtime,
      `docs/design/adr-secure-task-runtime.md`); a worktree alone isolates files only.

### Phase 5 — Bun workspaces in the sandbox — sandbox side BUILT (2026-11-28); agent side in progress

Decision record: race-app `docs/research/2026-11-28-bun-sandbox/04-decision.md` (extend life-graph's
own sandbox; experiment 2c). A project on `sandbox_toolchain: bun` is checked in the Node verifier
image, which carries a Bun binary pinned by digest (the same pin as the driver image; a unit test
keeps them equal). Code: `services/dev/sandbox.py` (`prepare_bun_env`, `run(deps=…)`,
`_bind_violations`, `gc_envs`), `sandbox_bun.py` (workspace globs, ready check),
`sandbox_deps.py` (`deps_mounts` → `DepsPlan`), `setup_guard.py` (bun manifests),
`verifiers.py` (bun branches).

14. **Manifests-only install.** The root `package.json`'s `workspaces` globs (an array or
    `{packages: […]}`) expand to the manifest list: root `package.json`, `bun.lock`/`bun.lockb`,
    every workspace `package.json`. They are copied on the host into a `.partial-` directory at
    their relative paths; the setup container sees only that directory, on an internal network
    whose only way out is the egress proxy (`verifier_setup_egress_bun`, default
    `registry.npmjs.org`, plus `sandbox_setup_allow`). Default setup:
    `bun install --frozen-lockfile --ignore-scripts`; install scripts never run
    (`npm_config_ignore_scripts=true`) unless `sandbox_setup_allow` lists `scripts`. Key:
    `"bun-" + _env_key(image, setup + scripts flag, expanded manifests)`.
    - GIVEN a workspace glob with `..`, an absolute path, `~`/`$`, or a symlinked workspace
      directory WHEN setup is prepared THEN it is refused and every check is inconclusive.
    - GIVEN a dependency from GitHub, a tarball URL, another registry or a path outside the repo
      (in any workspace `package.json` or in `bun.lock`), or a `bun.lockb` without `bun.lock`
      WHEN setup is prepared THEN it is refused before docker runs.
    - GIVEN the default setup and no lockfile WHEN setup is prepared THEN it is refused.
15. **Ready check before publish.** After the install `bun --version` must print a version, the root
    `node_modules` must exist and every workspace with dependencies must resolve them (its own
    `node_modules`, or each package hoisted into the root one).
    - GIVEN an install that exits 0 but left a workspace without its `node_modules` WHEN setup
      finishes THEN nothing is renamed into place and the check is inconclusive, never a pass.
16. **Mount plan.** `deps_mounts(ctx, worktree)` returns `None` for other toolchains; for `bun` a
    `DepsPlan`: one read-only mount per `node_modules` in the env at `/work/<ws>/node_modules`
    (root first), `path_prepend=("/work/node_modules/.bin",)`,
    `env={"BUN_INSTALL_CACHE_DIR": "/tmp/.bun", "DO_NOT_TRACK": "1"}`, and the mountpoints it
    pre-created (`mkdir`) in the worktree.
    - GIVEN `git check-ignore` does not ignore a mountpoint (or the worktree is not a git
      checkout) WHEN the plan is made THEN it is refused (`DepsUnavailableError`) before any
      directory is created.
    - GIVEN a mountpoint that already exists as a symlink or a file WHEN the plan is made THEN it
      is refused.
    - GIVEN a plan WHEN it is made THEN `git status` in the worktree is unchanged.
17. **Checks in place.** `tests_pass` runs `bun test` (or `sandbox_test_command`) on the read-only
    `/work` with the plan's mounts, `--network none`, read-only root, non-root, no `/tmp` copy.
    `acceptance_tests_pass` runs bound JS/TS tests with `bun test ./<file> -t <name>`
    (`sandbox_js_test_runner` defaults to `bun` there) and needs at least one `N pass` when a
    name is bound; `app_e2e_pass` uses the same plan. Lint stays as for Node (ruff only).
    - GIVEN setup fails or is refused WHEN any of these checks runs THEN it is inconclusive.
18. **Bind rule.** A read-only bind may come from a finished env (a direct child of the cache
    root) or from a `node_modules` directory inside a finished `bun-`/`node-` env; never a
    `.partial-` or `.gc-` path, never through a symlink or `..`, never writable.
19. **Cache GC.** Each published `bun-`/`node-` env has a `<key>.lg-meta.json` sidecar naming the
    repositories (git common dir, hashed) that used it; its mtime is the last use. Per project
    and toolchain the newest `verifier_sandbox_env_keep` (2) stay; older ones are removed once
    unused for `verifier_sandbox_env_gc_grace_hours` (24), never while their setup lock is held
    (renamed to `.gc-` first). Runs after every publish.
20. **Agent side** (in progress): the claude_code driver mounts the same `DepsPlan` read-only in the
    task runtime (`drivers/claude_code.py`, `task_runtime.py`).

Tests: `tests/unit/test_bun_sandbox.py`; the opt-in real-docker run
`LIFE_GRAPH_DOCKER_SMOKE=1 pytest tests/unit/test_bun_sandbox_smoke.py` (fixture
`tests/fixtures/bun_workspace`: install through the egress proxy, mounts, `bun test` on a
read-only `/work` with no network). Out of scope: Playwright/e2e browsers; tools that write
beside the project (Vite `node_modules/.vite`, Next `.next`) may need cache-dir overrides.

## What is stubbed, and how to switch it on

Every third-party piece is behind a setting or registry key. The code path is
real and tested; turning a piece on is configuration.

| Piece | Default (stub) | Switch on |
|---|---|---|
| GitHub repo for a new app | local bare repo under `<root>/.lg-remotes/` | `LIFE_GRAPH_BOOTSTRAP_CREATE_GITHUB=true` (uses `gh repo create --private`), or later `git remote set-url origin …` |
| Deploy target | none: `deploy_command` is the operator's own script | set `deploy_command`, `smoke_command`, `rollback_command`, `deploy_on_merge` on the project |
| External monitors (uptime, Sentry, …) | none | point them at `POST /kernel/drivers/projects/{id}/findings` |
| Anthropic API (commercial use) | personal Claude login (`oauth`) | `LIFE_GRAPH_DRIVER_CLAUDE_CODE_AUTH=api_key` + `ANTHROPIC_API_KEY` |
| OpenCode | installed at `~/.local/opencode` on this machine | `LIFE_GRAPH_DRIVER_OPENCODE_BIN`, `…_MODEL` (any `provider/model`) |
| Playwright for e2e | plain HTTP checks (`node tests/e2e/smoke.mjs`) | an image with browsers (`LIFE_GRAPH_VERIFIER_SANDBOX_NODE_IMAGE`) and a Playwright `sandbox_e2e_command` |

Opt-ins that are deliberately **off** until a person turns them on per project:
- `auto_approve_plans`;
- `auto_open_pr`;
- `auto_merge`;
- `deploy_on_merge`.

Deploys are never auto-approved. The $10 monthly budget cap was not raised.

## Where the build differs from the text above

These differences were found while building:
- **CI itself was the first casualty.** Every CI run since 2026-10-03 had died pulling MinIO. Fixing that exposed further problems:
  - SQLAlchemy 2.1 changed a bare `postgresql://` URL's default driver;
  - migration 043 broke on any fresh database;
  - 18 integration tests were stale.

  The integration suite had never run in CI before 2026-10-14; it now passes there, 603 tests.
- **`start.sh` recorded a wrapper's pid.** Its `(cd … && nohup … &)` recorded a wrapper subshell's pid and held the caller's pipe. Both scripts now `exec` uvicorn.
- **Node checks run in a `/tmp` copy of the worktree.** vitest, jest, Vite and Next write caches next to the project, and the worktree mount stays read-only.
- **vitest and jest exit 0 when `-t` matches nothing.** A bound JS test must therefore show at least one passing test.
- **OpenCode waits on an open stdin.** The driver closes it. Its `external_directory: deny` held when the model tried to write outside the worktree.
- **Plan fan-out overwrote the reviewer's note.** Plan fan-out and the deploy result overwrote the approval's reviewer note; they now append to it.
