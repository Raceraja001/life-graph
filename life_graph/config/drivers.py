"""Agent drivers and dev tasks: Claude Code / OpenCode, PRs, the sandboxes.

One part of :class:`life_graph.config.Settings`; the fields are read as
``LIFE_GRAPH_<NAME>`` like every other setting.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class DriverSettings(BaseModel):
    """Agent drivers and dev tasks: Claude Code / OpenCode, PRs, the sandboxes."""

    # ── Agent drivers ──────────────────────────────────
    driver_land_verified_work: bool = True
    """Commit a verified dispatch onto an ``lg/task-<id>`` branch.

    The dispatch worktree is detached and removed unconditionally after the
    run, so without this a verified change is deleted and the pipeline
    reports success having landed nothing. Landing never merges, never
    pushes, and never touches the default branch -- it leaves a reviewable
    branch for the approval step."""

    driver_ui_auto_merge: bool = False
    """Let a change that ``ui_geometry`` checked auto-merge (when its project
    has ``auto_merge``). Off until that verifier has a clean track record:
    every UI diff then waits for a person (drivers/dispatcher.ui_needs_person)."""

    drivers_dispatch_endpoint: bool = False
    """Serve ``POST /kernel/drivers/dispatch`` (a test hook, api/drivers.py).

    It runs a whole driver pipeline inside the HTTP request, outside the dev
    runner's lock, concurrency limits and budget check (audit L5). Off: the
    route answers 404. Real work goes through ``POST /kernel/drivers/tasks``."""

    # ── Agent Drivers ───────────────────────────────────
    driver_claude_code_bin: str = "claude"  # Claude Code CLI binary for the claude_code driver
    # Per-dispatch limit for the claude_code driver. The dispatcher's 300s
    # fallback cut a real plan-only run off mid-exploration of this repo;
    # 1200 matches the local driver.
    driver_claude_code_timeout_seconds: int = 1200
    # "oauth" = the personal Claude login; "api_key" = ANTHROPIC_API_KEY under
    # Anthropic's commercial terms, required for a service sold to others.
    # Prefer the env var to this setting for the key.
    driver_claude_code_auth: str = "oauth"
    driver_claude_code_api_key: str = ""
    # The login a SANDBOXED claude_code run uses in oauth mode: a long-lived
    # token from `claude setup-token`, handed to the container as
    # CLAUDE_CODE_OAUTH_TOKEN (by name, never on a command line). It does not
    # refresh, so nothing is copied in and nothing needs writing back.
    # Unset: sandboxed dispatch refuses, unless the legacy copy below is on.
    driver_claude_code_oauth_token: str = ""
    # OpenCode driver (drivers/opencode.py). Unavailable until the binary exists:
    #   npm install --prefix ~/.local/opencode opencode-ai
    # Parked 2026-11-18 (owner): in prod it completed fewer tasks than the local
    # driver (19/46 vs 46/90 over 60 days), it runs on the host with no shell,
    # and its config there was broken. Off: the driver reports unavailable and
    # failed nightly local runs are no longer escalated to it. The code stays;
    # the way back is moving it into the task runtime (ADR follow-up 3).
    driver_opencode_enabled: bool = False
    driver_opencode_bin: str = "opencode"
    # A tool-calling model: qwen2.5-coder:14b writes its tool calls as text (task
    # 1c75a735) and qwen3-coder:30b does not fit the 16 GB GPU (owner, 2026-12-01).
    driver_opencode_model: str = "ollama/gpt-oss:20b"
    driver_opencode_ollama_base: str = "http://localhost:11434/v1"
    driver_opencode_timeout_seconds: int = 1200
    # The host is not sandboxed for this driver, so OpenCode's shell stays
    # denied unless this is set. Tests run in the verifier sandbox regardless.
    driver_opencode_allow_bash: bool = False
    # Qwen Code driver (drivers/qwen_code.py): Qwen's open-source coding CLI
    # (Apache-2.0) on a local OpenAI-compatible model. Install:
    #   npm install --prefix ~/.local/node -g @qwen-code/qwen-code
    # Chosen 2026-12-21 after the harness benchmark (16/16 hard tasks on qwen4,
    # fastest, fewest tokens, no timeouts; OpenCode 15/16, dsh 15/16).
    # Empty api base / model = the resident local model (local_resident_*).
    # A non-local api base makes its runs billed "api" and not budget-exempt.
    driver_qwen_code_enabled: bool = False
    driver_qwen_code_bin: str = "qwen"
    driver_qwen_code_api_base: str = ""
    driver_qwen_code_model: str = ""
    # Only for an endpoint that wants a key; passed as OPENAI_API_KEY, never on argv.
    driver_qwen_code_api_key: str = ""
    driver_qwen_code_timeout_seconds: int = 1200
    # The persona a code task gets when nothing names one: queued and nightly
    # tasks, production fixes, suggestions, the MCP start_dev_task default and
    # a project's nightly_persona / fix_persona default. Was code-fixer-local
    # until 2026-12-21. With driver_qwen_code off, code-fixer-qwen's pin is
    # unavailable and driver selection picks as before (the local driver).
    # Roll back by setting it to code-fixer-local.
    dev_default_code_persona: str = "code-fixer-qwen"
    # Subscription coding CLIs (drivers/codex.py, drivers/gemini.py; spec
    # agent-drivers.md, Phase 3a). Off until the owner opts in: each sends the
    # task and the code to its provider (never memories or preferences), and
    # runs on the host. On, a driver is still unavailable until its binary is
    # found (PATH or ~/.local/node/bin) and it is not signed out (`codex login`;
    # `gemini` once, Login with Google). Codex on the host also needs
    # driver_allow_host_shell: its shell cannot be turned off and its sandbox
    # does not confine reads. driver_codex_sandbox="task" removes that need.
    driver_codex_enabled: bool = False
    driver_codex_bin: str = "codex"
    driver_codex_model: str = ""  # empty = the CLI's own default model
    driver_codex_timeout_seconds: int = 1200
    # Where the codex driver runs. "none": on the host (refused unless
    # driver_allow_host_shell). "task": in the per-task runtime
    # (services/dev/task_runtime.py), as claude_code does -- its own internal
    # network whose only way out is the egress proxy (allowlist below), the
    # worktree and the run's agent-account CODEX_HOME as the only host paths,
    # no LIFE_GRAPH_* or host env. Task mode needs a codex agent account
    # (driver_accounts_enabled, signed in from race-app); it never uses the
    # host's ~/.codex or $CODEX_HOME, and refuses without an account.
    driver_codex_sandbox: Literal["none", "task"] = "none"
    driver_codex_sandbox_image: str = "life-graph-codex-driver:latest"
    driver_codex_sandbox_memory: str = "4g"
    driver_codex_sandbox_cpus: str = "4"
    # What a codex task runtime may reach through its proxy, verified against
    # codex-cli 0.172.0's source (openai/codex @39e7013): chatgpt.com
    # (/backend-api/codex, the ChatGPT-login model endpoint), auth.openai.com
    # (/oauth/token, the token refresh) and api.openai.com (/v1, an API-key
    # account). No package registry, as for claude_code: the project's
    # dependencies are mounted read-only and nothing is installed at run time.
    driver_codex_runtime_egress_allowlist: str = "chatgpt.com,auth.openai.com,api.openai.com"
    driver_gemini_enabled: bool = False
    driver_gemini_bin: str = "gemini"
    driver_gemini_model: str = ""  # empty = the CLI's own default model
    driver_gemini_timeout_seconds: int = 1200
    # Agent accounts (services/agent_accounts; spec agent-drivers.md, Phase 3b):
    # several named logins per CLI, each in its own life-graph-managed home
    # under driver_accounts_home_root, tried in pool order, skipped while
    # cooling down after a rate limit. Off: every driver runs on the host's
    # single login exactly as before and the accounts table is never read.
    # On with no enabled account for a driver: that driver also runs as before.
    driver_accounts_enabled: bool = False
    driver_accounts_home_root: str = "~/.local/share/life-graph/agent-homes"
    # Cooldown after a rate limit that named no reset time.
    driver_accounts_default_cooldown_minutes: int = 15
    # An infra failure of the task runtime's egress (ERR_PROXY_TUNNEL, or the
    # egress proxy refusing an allowlisted host) parks the task this many
    # minutes and retries it once on the same driver (drivers/run_health.py,
    # services/dev/egress_audit.py). 0 = fail as before.
    driver_infra_retry_minutes: int = Field(30, ge=0, le=24 * 60)
    # Read Codex plan windows with `codex app-server` (account/rateLimits/read,
    # no prompt sent) when GET .../limits?refresh=true asks. Off: only the
    # windows the last run reported are shown. Claude is never polled (U4).
    driver_accounts_codex_probe_enabled: bool = False
    # Subscription budget (risk D4, Phase 3b part 2): an unattended run skips
    # a subscription account whose latest plan window (agent_account_limits)
    # is at or above this share of its limit, falling to the next account;
    # every account over it refuses the run as rate_limited until the window
    # resets (which parks the task when the owner's wait_for_reset is on).
    # Only applies with driver_accounts_enabled. 1.0 = never skip.
    driver_accounts_subscription_max_share: float = 0.9
    # continue_task (Phase 3b part 2): keep a dispatch's worktree and CLI
    # session so the owner (or race-app's PR-feedback loop) can continue the
    # task in place. Off: every worktree is removed after its dispatch, as
    # before. On: a kept worktree is removed once its task has no open PR
    # (or pending PR approval) and it is older than driver_continue_keep_hours.
    driver_continue_enabled: bool = False
    driver_continue_keep_hours: int = 24
    # Phase 4b (docs/specs/agent-drivers.md, "Phase 4b"): parallel plans. A plan
    # whose Tasks declare file scopes ("Files: a.py, src/**") runs its
    # non-overlapping tasks at once, at most this many per plan (also bounded by
    # the per-project WIP limit and dev_runner_max_concurrency), each ending on
    # its own branch, then ONE integration task files the single PR approval.
    # 1 = today's sequential, merge-gated fan-out, unchanged.
    driver_team_max_parallel: int = 1
    # Workers at once in a team wave whose every worker runs on a non-local
    # driver (a pinned cloud or subscription CLI: no shared GPU to fight over).
    # 0 = off: driver_team_max_parallel applies to every wave. Above
    # driver_team_max_parallel it also turns parallel plans on; a wave with any
    # local (or not-yet-chosen) worker still runs driver_team_max_parallel at once.
    driver_team_nonlocal_max_parallel: int = Field(0, ge=0, le=4)
    # Team upgrades (docs/specs/agent-drivers.md, "Team upgrades (2026-11-28)"):
    # a team worker that ends failed (or timed out) -- not one that was
    # cancelled -- is retried this many times as a fresh worker on the next
    # escalation rung (same rung when no higher one may run) before the team
    # fails. The other workers keep going meanwhile. 0 = the old behaviour: the
    # first failed worker cancels the rest.
    driver_team_worker_retries: int = Field(1, ge=0, le=3)
    # Steering messages (docs/specs/agent-drivers.md, "Steering messages
    # (2026-11-28)"): the owner's messages to a running task are delivered at
    # the next turn boundary, at most this many extra turns per dispatch (each
    # gated like any other round). 0 = no steering turns (messages sent before
    # the task started still ride in its instruction).
    driver_steer_max_turns: int = Field(2, ge=0, le=5)
    # PR feedback loop (Phase 4b): for a task whose PR is open and whose
    # worktree is kept (driver_continue_enabled), read the PR with gh every
    # poll_minutes and hand new failing checks / review comments / merge
    # conflicts back to the task as one continue_task round, at most
    # max_rounds per PR (then "needs you"). Read-only on GitHub.
    driver_pr_feedback_enabled: bool = False
    driver_pr_feedback_poll_minutes: int = 10
    driver_pr_feedback_max_rounds: int = 3
    driver_pr_feedback_on_failing_checks: bool = True
    driver_pr_feedback_on_review_comments: bool = True
    driver_pr_feedback_on_conflicts: bool = True
    # The clash fix (docs/specs/pr-conflict-fix.md): an open task PR that clashes
    # with newer code gets the newest base merged into its branch by Life Graph;
    # an agent only edits the clashing files, every check runs again, and the
    # owner approves "Update PR #n". Works for every driver (no kept session).
    driver_conflict_fix_enabled: bool = False
    # Project names it is on for, comma separated; empty = every project.
    driver_conflict_fix_projects: str = "sdlc-check"
    # Tries per pull request and base commit, then "needs you".
    driver_conflict_fix_max_tries: int = Field(2, ge=1, le=5)
    # Hands-free projects (docs/specs/hands-free-projects.md): project ids, comma
    # separated. Pull requests and clash fixes there open and merge without the
    # owner once every check and the reviewer passed; no earned trust needed.
    driver_hands_free_projects: str = ""

    def is_hands_free(self, project_id: object) -> bool:
        """Whether the owner made the project with this id hands-free."""
        ids = {p.strip().lower() for p in self.driver_hands_free_projects.split(",")} - {""}
        return bool(project_id) and str(project_id).lower() in ids

    # Arena (Phase 4b): the owner races one instruction on several drivers or
    # accounts and picks the winner. Off: POST /kernel/drivers/arena is 409.
    driver_arena_enabled: bool = False
    # Escalation ladder (docs/specs/agent-drivers.md, "Escalation ladder,
    # starting floor, outcome log (2026-11-28)"): a bounce after failed
    # verification moves one rung UP instead of re-running the same driver.
    # Rungs are "driver[:model]", weakest first; empty = the default
    # local:qwen3:14b -> local:gpt-oss:20b -> claude_code, minus rungs whose
    # driver isn't registered. A pin_required driver (cloud) is never a rung.
    # On by default: local rungs are free, a metered (api-billed) rung is
    # skipped unless driver_escalation_allow_metered, and the top rung is capped
    # below -- so no new dollar spend; a blocked climb bounces as before.
    driver_escalation_enabled: bool = True
    driver_escalation_ladder: str = ""
    # Coding on the local driver (owner decision 2026-12-01, "option 2"). Off:
    # a code task (drivers/dispatcher.CODE_TASK_TYPES) never runs on the local
    # driver: cheapest-first selection and the last-resort fallback skip it, a
    # persona that pins it falls through to selection, and a local ladder rung
    # is refused. Research, analysis and general tasks may still run locally.
    driver_local_coding_enabled: bool = True
    # How much coding starts on the local driver while it is on (owner,
    # 2026-12-04: yes to reap48, in stages). "all": cheapest-first selection,
    # as before. "stage1": only a test-writing task, or a small change (at most
    # driver_local_stage1_max_files named files and an instruction of at most
    # driver_local_stage1_max_chars, no protected path, no recent failure),
    # starts locally; every other code task starts on the next rung (Claude),
    # a local pin included. A local run that fails, or fails its checks,
    # climbs to Claude without the top-rung cap (drivers/ladder_steps.py).
    driver_local_coding_scope: Literal["all", "stage1"] = "all"
    driver_local_stage1_max_files: int = Field(2, ge=1, le=50)
    # No line count is planned before a run, so the instruction's length (harness
    # and team blocks stripped) stands in for "<= ~150 lines planned".
    driver_local_stage1_max_chars: int = Field(600, ge=50, le=20000)
    driver_escalation_allow_metered: bool = False
    # Of a tenant's dispatches today (UTC), the share the ladder or the floor
    # may send to the top rung; the first driver_escalation_top_daily_min a day
    # are always allowed. Protects the one subscription from parking.
    driver_escalation_top_share: float = Field(0.25, ge=0.0, le=1.0)
    driver_escalation_top_daily_min: int = Field(2, ge=0)
    # Starting floor: a task touching a protected path, or whose project +
    # instruction failed within driver_start_floor_failure_days, starts at the
    # top rung (persona pins win; the top-rung cap applies).
    driver_start_floor_enabled: bool = True
    driver_start_floor_failure_days: int = Field(14, ge=1, le=365)
    # A plan approves itself only for a project with auto_approve_plans set,
    # at most this many tasks, and every other rule in services/dev/plan_policy.py.
    auto_plan_max_tasks: int = 3
    # Seconds a project's smoke_command may take after a deploy.
    post_deploy_smoke_timeout: int = 300
    # Idea -> app (services/bootstrap.py): where new apps are created (default:
    # the first tool root), and whether to create a private GitHub repo with gh
    # (off: a local bare repo stands in as origin).
    bootstrap_root: str = ""
    bootstrap_create_github: bool = False
    # Set false on a preview/secondary instance so it never even tries to be
    # the dev-task runner. Without it, the database advisory lock still keeps
    # it from running alongside the real one (services/dev/tasks.py).
    dev_task_runner_enabled: bool = True
    # Where dev tasks execute (services/dev/runner.py). "api": the API process
    # holding the runner lock runs them (an API restart interrupts them).
    # "worker": a separate `python -m life_graph.workers.dev_runner` process
    # holds the lock and runs them; API processes only queue and inspect, so a
    # deploy or API restart no longer cuts a running agent off.
    dev_task_runner_mode: str = "api"
    # Tasks one runner executes at once; at most one of them unattended
    # (queued/nightly work shares one local GPU). Interactive starts may use
    # the rest: 3 keeps two dashboard starts from waiting behind a nightly run.
    dev_runner_max_concurrency: int = 3
    # The runner refreshes properties.lease on each running task this often;
    # a lease older than dev_runner_lease_stale_seconds reads as "not alive".
    dev_runner_heartbeat_seconds: int = 30
    dev_runner_lease_stale_seconds: int = 180
    # How often the runner checks for cancel requests (also woken by NOTIFY).
    dev_runner_cancel_poll_seconds: int = 3
    # On SIGTERM the worker stops claiming and waits this long for running
    # tasks before cancelling them (they are then recovered on the next start).
    dev_runner_drain_seconds: int = 1500
    # Live session events (dev_task_events) are operational, not the study
    # record (agent_run_steps): expired after this many days at runner start.
    dev_task_events_retention_days: int = 14
    # Ceiling for a per-task timeout_seconds given at creation (Stage 4).
    dev_task_max_timeout_seconds: int = 3600
    # Who gets dev-task runtime health alerts (workers/runtime_health.py).
    # Comma-separated tenant ids; empty = every tenant that created a dev
    # task in the last 30 days.
    runtime_health_alert_tenants: str = ""
    # Coding-model outages (services/dev/model_health.py) are also pushed
    # through race-app's gateway, e.g. http://127.0.0.1:4040/api/system/alert
    # with its bearer token. Empty URL = only Life Graph's own notification.
    race_app_alert_url: str = ""
    race_app_alert_token: str = Field("", repr=False)
    # Sandbox image health (services/sandbox_images.py): the worker checks the
    # configured sandbox images exist at startup and every 15 minutes, and
    # /health reports checks.sandbox_images (degraded when one is missing).
    # On 2026-11-29 all four vanished overnight and every sandboxed task failed
    # while /health said healthy. A missing image is rebuilt from the commit
    # its tag names (at most one attempt per image per hour, under a lock);
    # an unparseable tag or a failed build stays degraded and notifies, and
    # never means running without the sandbox.
    sandbox_images_check_enabled: bool = True
    sandbox_images_auto_rebuild: bool = True
    # The life-graph git checkout `git archive <sha>` reads; "" = the one this
    # package runs from.
    sandbox_images_repo_dir: str = ""
    # Check state, rebuild attempts and the lock; "" = ~/.cache/life-graph.
    sandbox_images_state_dir: str = ""
    sandbox_images_build_timeout: int = Field(1800, ge=60)
    # Daily morning report (services/morning_report): at this owner-local time
    # (the automation timezone, else user_timezone) a plain-English report of
    # the last 24 hours is stored and sent as an automation notice
    # (notification, Web Push, Telegram). Tenants: comma-separated, empty =
    # the runtime_health_alert_tenants rule.
    morning_report_enabled: bool = True
    morning_report_time: str = "06:30"
    morning_report_tenants: str = ""
    # Stale agent-PR sweep (services/morning_report/stale_prs.py): an agent's PR
    # (branch lg/*) open longer than this many days, or with red CI, is listed in
    # the morning report. Warn only: nothing is ever closed. 0 turns it off.
    morning_report_stale_pr_days: int = Field(3, ge=0, le=90)
    # External check results (services/morning_report/external.py): one JSON
    # file per check, written by host jobs before the report (race-app's
    # nightly smoke + visual check). "" = ~/.cache/life-graph/checks.
    morning_report_checks_dir: str = ""

    # ── Agent runs: trajectories, review, PRs, sandboxes ──
    # Per-step content cap for recorded agent runs (services/dev/trajectories.py).
    # One whole-file read can be megabytes; the real length is kept alongside.
    trajectory_step_max_chars: int = 16_000
    # Tenants whose agent runs are NOT recorded step by step (consent: a
    # customer may opt out). Comma-separated tenant ids.
    trajectory_opt_out_tenants: str = ""
    # Dissenting cheap-model review before an auto-verified task lands.
    # Off by default — pure LLM overhead until agents run unattended.
    driver_second_opinion_enabled: bool = False
    driver_second_opinion_model: str | None = None  # None = agent_llm_model
    # The second-opinion review before a code change lands unattended
    # (services/dev/change_policy.py). Empty = the free cloud models, else the
    # local agent model; never a paid fallback. Code only leaves the machine.
    change_review_model: str = ""
    driver_pr_agent_bin: str = "pr-agent"  # the PR-Agent CLI backing the reviewer above
    # Two-model review panel on risky diffs (services/dev/review_panel.py):
    # "off" = never runs; "shadow" = runs in the background on risky landing
    # diffs and only records its verdict; "enforce" = an objection or a
    # not-reviewed verdict sends the task to a person (never approves).
    driver_review_panel_mode: Literal["off", "shadow", "enforce"] = "off"
    # Comma-separated local model ids; a non-local id is refused (not called).
    # The panel makes no tool calls, so qwen2.5-coder:14b (fits the GPU) serves
    # here; qwen3-coder:30b (18.6 GB) stopped being a default 2026-12-01.
    driver_review_panel_models: str = "ollama_chat/qwen2.5-coder:14b,ollama_chat/gpt-oss:20b"
    # Per-member time limit; a member that runs out is "not reviewed".
    driver_review_panel_timeout_seconds: float = Field(300.0, gt=0)
    # A diff with more changed lines (added + removed) than this is risky.
    driver_review_panel_min_lines: int = Field(150, ge=0)
    # Draft the PR description from the landed diff (one model call per landed
    # task, best-effort -- falls back to the instruction + agent summary).
    driver_pr_description_enabled: bool = True
    # Give the driver the definitions/callers/callees of symbols its
    # instruction names, from a stdlib-ast graph of the worktree (no model).
    driver_code_context_enabled: bool = True
    # For a "write tests for X" task, also give it X's real source and
    # signature, the conftest fixture names and one sibling test file
    # (services/dev/test_target.py; from the worktree only, no memories).
    driver_test_context_enabled: bool = True
    # For a UI task in a project with a design_system, also give it the
    # project's token names, the components the target uses and one sibling
    # page (services/dev/ui_target.py; worktree + registry only, no memories).
    driver_ui_context_enabled: bool = True
    # Mockup-first (services/dev/ui_mockup.py; race-app ui-design-capability wave 2): a large
    # UI task, a new page, or one the owner asks a mockup for (``mockup_first``) first renders
    # a themed mockup through the project's design system, parks with a ``ui_mockup`` approval
    # (phone + desktop screenshots + the mockup file) and is implemented only once the owner
    # approves it. Projects whose design system cannot export one proceed as before.
    driver_ui_mockup_enabled: bool = True
    # "Large": the instruction names at least this many UI files.
    driver_ui_mockup_min_files: int = Field(3, ge=1, le=50)
    # The experimental Astryx export/import API is pinned: any other CLI version or JSON
    # apiVersion is refused (mockup unavailable), so a patch release cannot change it silently.
    driver_ui_mockup_astryx_version: str = "0.7.17"
    driver_ui_mockup_api_version: int = 1
    # The export + two screenshots in the verifier-ui sandbox.
    driver_ui_mockup_timeout: int = Field(300, ge=30, le=1800)
    # For a UI task in a project with a ui_recipe, run by claude_code in the task
    # runtime: mount the `ui-check` CLI (services/dev/ui_inrun.py) so the agent
    # sees ui_geometry's measured findings while it works. The browser reaches
    # loopback only. Needs a driver image with Chromium (docker/claude-driver).
    driver_ui_check_enabled: bool = True
    # /tmp of a UI task's container: the dev server's build, the base commit and
    # Chromium's profile live there (a size cap; tmpfs uses memory only as filled).
    driver_ui_check_tmp_size: str = "2g"
    # The rung a test-writing task starts on when cheapest-first selection put
    # it on a weaker model of the same driver (drivers/ladder_steps.py). The
    # 2026-11-29 queue: 61 nightly test tasks failed twice on gpt-oss:20b.
    # Empty = off. Not qwen3-coder:30b: it does not fit the 16 GB GPU and
    # stalled ~10 minutes loading (owner, 2026-12-01). gpt-oss:20b until text
    # tool-call recovery lands; then qwen2.5-coder:14b (it writes its tool calls
    # as text today, task 1c75a735).
    driver_tests_start_rung: str = "local:ollama_chat/gpt-oss:20b"
    # Readiness / bug triage gate (services/dev/triage.py, wave 1 item 1):
    # before an unattended intake, night-shift or bug/fix task runs, a local
    # model reproduces the bug with a test that must FAIL on the base commit,
    # or writes 2-5 acceptance criteria; when it cannot, the task is parked
    # with one question for the owner. Triage that cannot run sends the task
    # to a person (never on as if it passed). Local models only.
    driver_triage_enabled: bool = True
    # qwen3:14b (10.4 GB) fits the 16 GB GPU whole: 27s cold, ~1s a call warm.
    # qwen3-coder:30b (18.6 GB) never does: beside the embedder and Jarvis it is
    # reloaded for every call (44-66s measured 2026-12-01) and three night-shift
    # triages timed out at 240s waiting for it (2026-11-30). gpt-oss:20b spends
    # its whole token budget reasoning and returns no JSON.
    driver_triage_model: str = "ollama_chat/qwen3:14b"
    # Loading the model is its own step with its own limit, before any prompt
    # is sent; then each model call has driver_triage_timeout_seconds. Either
    # timing out means triage could not run (unverified, a person decides).
    driver_triage_load_timeout_seconds: float = Field(600.0, gt=0)
    driver_triage_timeout_seconds: float = Field(240.0, gt=0)
    driver_pr_description_model: str | None = None  # None = agent_llm_model
    # The nightly lint source (services/dev/suggestions.lint_findings) never turns
    # these into tasks: comma-separated globs, matched against each path part and
    # the whole relative path. A project's ``nightly_lint_exclude`` adds to them.
    # 2026-12-04: task 107d88ef asked an agent to fix ruff findings in a research
    # script under docs/research/.
    nightly_lint_exclude: str = (
        "docs,research,generated,_generated,*_generated,*.generated.*,"
        "vendor,vendored,third_party,examples,fixtures,snapshots,__snapshots__"
    )
    # GitHub CLI used to push approved task branches and open PRs; it must be
    # logged in (`gh auth login`) as the user this process runs as.
    driver_gh_bin: str = "gh"
    # Post-merge CI check (services/dev/outcomes.check_post_merge_ci): CI jobs
    # whose result never makes a merge commit "broken", comma-separated job
    # names. state-doc only regenerates docs/STATE.md after a merge and loses
    # push races to back-to-back merges; it opened three false reverts
    # (#492-#494, 2026-11-29).
    post_merge_ci_ignored_checks: str = "state-doc"
    # Flaky-CI rerun (services/dev/flaky_ci.py): before a failed CI job costs a
    # PR-feedback round, a revert PR or a stuck auto-merge, re-run just that
    # job when its log matches a known-flaky pattern (npm registry 404/timeout,
    # Postgres shutdown, stale status, runner TLS timeout); at most 3 per head
    # commit, each recorded with its evidence. Unknown failures never rerun.
    driver_flaky_ci_rerun_enabled: bool = True
    # Review lessons (services/dev/review_lessons.py): once a day, a pattern that
    # reviewers or the owner raised on 3+ tasks of a project in 30 days becomes
    # one draft task updating that project's AGENTS.md (or CLAUDE.md). It is a
    # normal task and PR; only the owner may approve it, and it never auto-merges.
    review_lessons_enabled: bool = True
    # Where verifiers execute agent-written code (tests, linters). "none" runs
    # them on the host as this process's user; "docker" runs each check in a
    # locked-down container (life_graph/services/dev/sandbox.py). With "docker",
    # a missing daemon or image makes checks inconclusive, never passing.
    # Only these values: anything else (a typo such as "Docker") stops startup
    # rather than quietly meaning "none" (Stage 0, 2026-11-25).
    verifier_sandbox: Literal["none", "docker"] = "none"
    verifier_sandbox_image: str = "life-graph-verifier:py3.12"
    # Projects whose registry sets sandbox_toolchain=node are checked here
    # instead (docker build -t life-graph-verifier:node22 docker/verifier-node).
    verifier_sandbox_node_image: str = "life-graph-verifier:node22"
    # Projects whose registry sets sandbox_toolchain=jvm (Kotlin, Java, Android
    # with Gradle) are checked here (docker build -t life-graph-verifier:jvm17
    # docker/verifier-jvm). Gradle and the Kotlin compiler need more memory.
    verifier_sandbox_jvm_image: str = "life-graph-verifier:jvm17"
    # The ui_geometry verifier (services/dev/ui_geometry.py) renders a project's
    # pages here: Playwright's Chromium, playwright-core and axe-core, plus Bun
    # (docker build -t life-graph-verifier:ui docker/verifier-ui). Used only for
    # projects with a ui_recipe, on diffs that touch UI files.
    verifier_sandbox_ui_image: str = "life-graph-verifier:ui"
    # The quality gates (services/dev/quality, race-app PRODUCT_AUTOMATION_PLAN layer 1):
    # Semgrep, gitleaks, osv-scanner, lizard, jscpd, import-linter and
    # dependency-cruiser at pinned versions (docker build --label life-graph.keep=true
    # -t life-graph-verifier:quality-<sha> docker/verifier-quality).
    verifier_sandbox_quality_image: str = "life-graph-verifier:quality"
    # Off removes the five quality gates from every chain (the gitleaks and osv layers
    # of the secrets/dependency checks stay, per project via quality_gates.modes).
    verifier_quality_gates_enabled: bool = True
    # Wall-clock cap for one quality-gate container (jscpd reads the whole tree twice).
    verifier_quality_timeout: int = Field(300, ge=30, le=1800)
    # Layer 3: the nightly whole-repo snapshot per project (services/dev/quality/trends.py),
    # at this UTC hour, before the morning report.
    quality_trends_enabled: bool = True
    quality_trends_hour_utc: int = Field(0, ge=0, le=23)
    quality_trends_timeout: int = Field(1200, ge=60, le=7200)
    # Layer 4: the weekly deep audit (services/dev/quality/audit.py): one claude_code
    # task per project per ISO week, queued on this UTC weekday (0 = Monday) from
    # this hour, outside the night shift and only when no other task is waiting.
    quality_audit_enabled: bool = True
    quality_audit_weekday: int = Field(5, ge=0, le=6)
    quality_audit_hour_utc: int = Field(8, ge=0, le=23)
    quality_audit_sample_files: int = Field(12, ge=1, le=60)
    quality_audit_timeout_seconds: int = Field(2400, ge=300, le=7200)
    # How many of an audit's top findings become tasks (through the duplicate guard).
    quality_audit_max_tasks: int = Field(3, ge=0, le=10)
    # Wall-clock cap for one ui_geometry pass (dev server start + every render).
    verifier_ui_timeout: int = Field(600, ge=60, le=3600)
    verifier_sandbox_jvm_memory: str = "6g"
    verifier_sandbox_cache_dir: str = ""  # cached project venvs; "" = ~/.cache/life-graph/...
    verifier_sandbox_memory: str = "4g"
    verifier_sandbox_cpus: str = "4"
    # The host CPU verifier and sandbox containers may take together (2026-12-01:
    # parallel checks of two tasks pushed load to 33 and prod /health stopped
    # answering). 0 = half the host's cores. Each check container gets at most
    # budget / verifier_max_parallel CPUs (and pytest-xdist's "-n auto" that many
    # workers), and at most verifier_max_parallel check containers run at once,
    # host-wide (sandbox.verify_slot: lock files, so every process shares them).
    verifier_cpu_budget: float = Field(0.0, ge=0)
    verifier_max_parallel: int = Field(2, ge=1, le=16)
    # docker --cpu-shares for verifier and sandbox containers (docker's default
    # is 1024; docker-compose gives Postgres and Redis 2048): under contention
    # the data stores, and through them the API, win.
    verifier_sandbox_cpu_shares: int = Field(256, ge=2, le=262144)
    # Cache GC for the bun-*/node-* dependency envs (sandbox.gc_envs): per
    # project and toolchain the newest `keep` stay; older ones are removed once
    # unused for the grace period, never while a setup holds their lock.
    verifier_sandbox_env_keep: int = Field(2, ge=1)
    verifier_sandbox_env_gc_grace_hours: float = Field(24.0, ge=0)
    # The sandbox's setup phase reads agent-edited manifests, so it runs on an
    # internal network whose only way out is the task runtime's egress proxy
    # (driver_runtime_egress_image), relaying only to these hosts on 443 per
    # toolchain, plus the project registry's sandbox_setup_allow hosts. The
    # manifests are also checked first (services/dev/setup_guard.py).
    verifier_setup_egress_python: str = "pypi.org,files.pythonhosted.org"
    verifier_setup_egress_node: str = "registry.npmjs.org"
    # sandbox_toolchain=bun: `bun install` fetches tarballs from the npm registry.
    verifier_setup_egress_bun: str = "registry.npmjs.org"
    # The Gradle wrapper (services.gradle.org redirects to downloads.gradle.org),
    # the plugin portal, Maven Central and Google's Maven (Android).
    verifier_setup_egress_jvm: str = (
        "services.gradle.org,downloads.gradle.org,downloads.gradle-dn.com,"
        "plugins.gradle.org,plugins-artifacts.gradle.org,repo.maven.apache.org,"
        "repo1.maven.org,dl.google.com,maven.google.com"
    )
    # Where the claude_code driver itself executes. "none" runs it on the
    # host as this process's user (scoped only by the CLI's own
    # --allowedTools/--permission-mode). "task" is the per-task runtime below
    # (network allowlisted through a proxy): use it. "docker" was an older
    # container on docker's open default network that skipped the container
    # policy check. It is fenced (owner decision D25, 2026-11-25): the value
    # still loads, but every claude_code dispatch refuses
    # (sandbox_unavailable) and runtime health reports driver_sandbox_fenced.
    # It never falls back to the host.
    # Only these values: before, an unknown one ("Task", "tasks") was not
    # "docker" or "task", so it silently meant host execution (Stage 0,
    # 2026-11-25). Now it stops startup.
    driver_claude_sandbox: Literal["none", "docker", "task"] = "none"
    driver_claude_sandbox_image: str = "life-graph-claude-driver:latest"
    driver_claude_sandbox_memory: str = "4g"
    driver_claude_sandbox_cpus: str = "4"
    # The CLI's own OAuth token file. Only with the legacy flag below is it
    # staged into a throwaway copy for each sandboxed dispatch
    # (life_graph/services/dev/sandbox.py:stage_credentials). Never mounted live.
    driver_claude_code_creds_path: str = "~/.claude/.credentials.json"
    # Legacy: copy the host's login file into each sandboxed run when no
    # driver_claude_code_oauth_token is set. Off because it revokes the host
    # login: if the host's access token has expired, the CLI in the container
    # refreshes it inside the throwaway copy, the refresh token rotates, and
    # the host's copy is dead (prod, 2026-11-19). On only for a throwaway
    # login you do not otherwise use.
    driver_claude_code_allow_staged_login: bool = False

    # ── Per-task execution runtime (services/dev/task_runtime.py) ──
    # driver_claude_sandbox="task" runs the claude_code driver in a per-task
    # runtime: its own internal network whose only way out is a per-task
    # egress proxy allowing just the hosts below, the worktree as the only
    # writable host path (refused unless it sits under the dispatch scratch
    # root), labels for audit and orphan cleanup, an in-container deadline,
    # and every spec checked by sandbox.validate_spec. docker (the older
    # open-network container) is fenced; none is the host. Roll back by
    # pointing driver_claude_sandbox_image at the previous image tag.
    driver_runtime_egress_image: str = "life-graph-sandbox-egress:dev"
    # Hostnames (optionally https://host[:port]) the driver may reach through
    # the proxy. The Claude CLI talks to the API and refreshes its OAuth
    # token; everything else (telemetry, update checks) is switched off.
    driver_runtime_egress_allowlist: str = (
        "api.anthropic.com,console.anthropic.com,platform.claude.com,claude.ai"
    )
    driver_runtime_pids_limit: int = 512
    # Grace between the in-container deadline and the host-side kill.
    driver_runtime_kill_grace_seconds: int = 15
    # Mount the project's cached verifier environment (the same one the
    # verifiers build with sandbox.prepare_env) read-only at /venv in the
    # driver's task runtime, so the agent can run its own tests offline. The
    # egress allowlist is unchanged: nothing is installed at run time.
    # Python toolchain only; needs verifier_sandbox=docker.
    driver_runtime_project_tools: bool = True
    # Where each runtime's internal network gets its subnet. Docker's default
    # address pools hold only ~31 networks and the other stacks on a shared
    # daemon use most of them (2026-11-19: the 12th concurrent runtime failed
    # with "all predefined address pools have been fully subnetted"). An
    # explicit /28 per network from this private range, which nothing else on
    # the host routes (checked 2026-11-19: WSL, docker, Tailscale, the Windows
    # LAN), lifts that ceiling to 4096 without touching the daemon config.
    # Must be RFC1918/private. Empty: docker picks from its default pools.
    driver_runtime_subnet_pool: str = "10.213.0.0/16"
    driver_runtime_subnet_prefix: int = 28

    # ── Host execution (no container) ──
    # With no driver sandbox, a coding CLI's shell runs on the host as this
    # process's user. Off: the claude_code driver's Bash tool is denied on
    # the host (OpenCode's bash already is, driver_opencode_allow_bash).
    # Turning this on is a statement that the host is a disposable dev box.
    # Also on the host, always: WebFetch/WebSearch are denied, and while the
    # shell is denied the CLI runs with --restricted, which keeps its file
    # tools inside the worktree (drivers/claude_code.py:_permission_args).
    # With this on, --restricted is left off (it would remove Bash too).
    driver_allow_host_shell: bool = False
    # Extra variable names a host-run driver CLI may inherit. Host-run
    # drivers otherwise get only PATH/HOME/locale-style variables -- never
    # the API process's database URL, tokens or LIFE_GRAPH_* configuration.
    driver_host_env_passthrough: str = ""
    # With verifier_sandbox="none", checks that EXECUTE the agent's code
    # (pytest, acceptance tests) or a binary found inside the agent's
    # worktree are inconclusive unless this is on: on the host they would run
    # agent-written code as this process's user.
    verifier_allow_host_execution: bool = False

    @property
    def driver_runtime_egress_allowlist_list(self) -> list[str]:
        return [h.strip() for h in self.driver_runtime_egress_allowlist.split(",") if h.strip()]

    @property
    def driver_codex_runtime_egress_allowlist_list(self) -> list[str]:
        raw = self.driver_codex_runtime_egress_allowlist
        return [h.strip() for h in raw.split(",") if h.strip()]

    @property
    def nightly_lint_exclude_list(self) -> list[str]:
        return [g.strip() for g in self.nightly_lint_exclude.split(",") if g.strip()]

    @property
    def driver_host_env_passthrough_list(self) -> list[str]:
        return [n.strip() for n in self.driver_host_env_passthrough.split(",") if n.strip()]

    @property
    def trajectory_opt_out_tenants_list(self) -> list[str]:
        """Tenants opted out of step recording (services/dev/trajectories.py)."""
        return [t.strip() for t in self.trajectory_opt_out_tenants.split(",") if t.strip()]
