"""Project Registry — codebase registration and scanning.

Manages registered project codebases with git info, dependency
detection, file counting, and scan metadata. Provides project
context to agents for project-aware task execution.
"""

from __future__ import annotations

import hashlib
import logging
import os
import subprocess
import uuid
from datetime import UTC, datetime
from hmac import compare_digest
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select, update

from life_graph.config import settings
from life_graph.models.db import Project

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import (
        AsyncSession,
        async_sessionmaker,
    )

logger = logging.getLogger(__name__)


# ── Registration guards ────────────────────────────────────

# scan_metadata keys the user sets (not the scanner); preserved across scans.
#   sandbox_setup         dependency install command for the verifier sandbox
#   sandbox_setup_allow   hosts (and "path") setup may fetch from beyond the toolchain's
#                          package registries: direct URL / VCS / index entries in the
#                          manifests, and the setup's egress (services/dev/setup_guard.py)
#   sandbox_test_command  what tests_pass runs, e.g. "python -m pytest -q tests/unit"
#   sandbox_test_timeout  seconds tests_pass may take
#   sandbox_toolchain     "python" (default), "node", "bun" (Bun workspaces) or "jvm" (Gradle):
#                          which verifier image checks run in
#   sandbox_js_test_runner  "vitest" (default; "bun" on the bun toolchain), "jest" or "bun",
#                          for JS/TS acceptance tests
#   sandbox_start_command, sandbox_app_port, sandbox_e2e_command, sandbox_e2e_timeout
#                          app_e2e_pass: start the app in the sandbox, then drive it
#   ui_recipe             ui_geometry: dev-server command, base URL, routes/states to render
#                          and an auth fixture (services/dev/ui_recipe.py); without one a
#                          UI change's approval says "UI not checked"
#   design_system         a UI task's grounding: kind (astryx/shadcn/storybook/tokens/none),
#                          package, tokens_path, catalogue_path, cli, ui_root
#                          (services/dev/ui_target.py); text for the agent, never run here.
#                          tokens_json: a design kit's DTCG tokens, checked by token_contrast
#   house_rules           the version of the owner's house rules the project follows
#                          (services/design/house_rules.py): sent with every UI task
#   mockup_first          "auto" (default: large UI changes start from a mockup) or "off"
#   quality_gates         the quality gates' settings: per-gate mode (enforce/report/off),
#                          complexity/size limits, excluded paths, allowed licences
#                          (services/dev/quality/config.py)
#   required_checks       verifiers every dev task in this project must pass
#   auto_open_pr          open PRs without approval for drivers proven on this project
#   auto_merge            merge those PRs without approval too, same trust bar — a
#                          separate opt-in: opening is reversible, merging isn't
#   nightly_suggestions   queue nightly dev tasks for failing tests / lint / TODOs
#   nightly_max_tasks     cap on open nightly tasks per project (default 2)
#   nightly_persona       persona that works them (default dev_default_code_persona)
#   nightly_lint_paths    paths the nightly ruff scan covers (default: the whole repo)
#   nightly_lint_exclude  more folders/globs that scan never makes tasks for (added to
#                          settings.nightly_lint_exclude: docs, research, generated, ...)
#   nightly_untested      also queue tests for short public Python functions no test
#                          names (opt-in; services/dev/suggestions.py untested_findings)
#   nightly_untested_paths  paths that scan covers (default: the whole repo)
#   protected_paths       globs an agent change may touch only with a person's review —
#                          never auto-opened or auto-merged (on top of the defaults in
#                          services/dev/change_policy.py: CI, migrations, dependencies, ...)
#   auto_merge_max_lines  most changed lines an agent change may land with unattended (150)
#   auto_merge_max_files  most changed files an agent change may land with unattended (3)
#   diff_coverage_min     share of changed production lines tests must run (0.8; diff_coverage)
#   mutation_min_kill     share of mutants a changed test must catch (0.6; tests_catch_mutants)
#   smoke_command        run after a successful deploy; failing it runs rollback_command
#                          (if set) and queues a fix task (services/dev/production_findings.py)
#   rollback_command      undo a deploy whose smoke check failed
#   fix_persona           persona that works production fix tasks (default dev_default_code_persona)
#   health_url            polled hourly by the app_uptime watcher: status, latency, TLS expiry
#   backup_check_command  run daily by the same watcher; non-zero exit = backups are failing
#   auto_approve_plans    let a small, gap-free, non-sensitive plan from a trusted driver
#                          approve itself (services/dev/plan_policy.py); off by default
#   pr_mode               "github" (default) or "local": a repo with no GitHub remote; approving
#                          a task's PR merges it into the local base branch (services/dev/local_merge.py)
#   base_branch           branch every dev task is cut from (fetched from origin) and PRs
#                          target; unset = whatever the local checkout is on
#   deploy_command        shell command to run after a merge, in the project's repo path
#   deploy_on_merge       file a driver_deploy approval after each merge — a THIRD, separate
#                          opt-in from auto_open_pr/auto_merge, and never trust-auto-approved:
#                          a bad deploy is live in a way a bad merge isn't, so this always
#                          waits for an explicit human click regardless of driver trust
#   product_deploy        previews per branch and owner-approved production releases
#                          (services/dev/deploy/); owner only to turn on.
#                          "previews": previews only, nothing is proposed for production
_USER_META_KEYS = frozenset(
    {
        "sandbox_setup",
        "sandbox_setup_allow",
        "sandbox_test_command",
        "sandbox_test_timeout",
        "sandbox_toolchain",
        "sandbox_js_test_runner",
        "sandbox_start_command",
        "sandbox_app_port",
        "sandbox_e2e_command",
        "sandbox_e2e_timeout",
        "ui_recipe",
        "design_system",
        "house_rules",
        "mockup_first",
        "quality_gates",
        "product_deploy",
        "required_checks",
        "auto_open_pr",
        "auto_merge",
        "nightly_suggestions",
        "nightly_max_tasks",
        "nightly_persona",
        "nightly_lint_paths",
        "nightly_lint_exclude",
        "nightly_untested",
        "nightly_untested_paths",
        "protected_paths",
        "auto_merge_max_lines",
        "auto_merge_max_files",
        "diff_coverage_min",
        "mutation_min_kill",
        "deploy_command",
        "deploy_on_merge",
        "base_branch",
        "pr_mode",
        "auto_approve_plans",
        "smoke_command",
        "rollback_command",
        "fix_persona",
        "health_url",
        "backup_check_command",
    }
)


# ── Host shell commands (audit 2026-11-19, H2) ─────────────

# The settings above that run as a shell on the HOST, as the worker user, in
# the project's directory: deploy/smoke/rollback (services/approvals.py,
# driver_deploy) and the daily backup check (watchers/app_uptime_watcher.py).
# The sandbox_* commands are not here: they only ever run inside the verifier
# container (services/dev/sandbox.py).
HOST_COMMAND_KEYS = frozenset(
    {"deploy_command", "smoke_command", "rollback_command", "backup_check_command"}
)

# scan_metadata[COMMAND_APPROVALS_KEY][field] = {"sha256", "approved_by", "approved_at"}:
# the owner's approval of the exact text of each host command. Written only by
# register/update_settings for an owner-verified caller, never from request
# data, and kept across re-scans.
COMMAND_APPROVALS_KEY = "command_approvals"

OWNER_ONLY_COMMAND_DETAIL = (
    "{fields}: host shell commands can only be set by the owner (an owner API key or a"
    " paired device). Clearing one is allowed with any key."
)


class CommandApprovalError(PermissionError):
    """A host command was set by a caller the server did not verify as the owner."""


def command_sha256(command: str) -> str:
    return hashlib.sha256(command.encode("utf-8")).hexdigest()


def approved_command(meta: dict[str, Any] | None, field: str) -> str | None:
    """*field*'s command, but only if the owner approved this exact text.

    Every executor of a host command goes through here. A command with no
    approval record (set before approvals existed, or written to the database
    directly) or one whose text no longer matches the approved hash returns
    None, and the caller must not run anything.
    """
    meta = meta or {}
    command = meta.get(field)
    if not command or not isinstance(command, str):
        return None
    record = (meta.get(COMMAND_APPROVALS_KEY) or {}).get(field)
    if not isinstance(record, dict):
        return None
    if not compare_digest(str(record.get("sha256") or ""), command_sha256(command)):
        return None
    return command


def unapproved_commands(meta: dict[str, Any] | None) -> list[str]:
    """Host command fields that are set but would not run (no or stale approval)."""
    meta = meta or {}
    return sorted(k for k in HOST_COMMAND_KEYS if meta.get(k) and approved_command(meta, k) is None)


def pinned_command_mismatch(meta: dict[str, Any] | None, payload: dict[str, Any]) -> str | None:
    """Why the commands an approval carries may not run now, or None when they may.

    *payload* holds the command texts and their ``command_sha256`` pins from
    when the approval was filed; *meta* is the project's scan_metadata now.
    Each command in the payload must still match its pin and still be the
    owner-approved command for that field — the approval may be resolved days
    after the project's command changed.
    """
    pins = payload.get("command_sha256") or {}
    for field in sorted(HOST_COMMAND_KEYS):
        command = payload.get(field)
        if not command:
            continue
        pin = str(pins.get(field) or "")
        if not pin or not compare_digest(pin, command_sha256(command)):
            return f"{field} on this approval has no valid approval pin"
        if approved_command(meta, field) != command:
            return f"{field} changed or is no longer owner-approved since this approval was filed"
    return None


def apply_command_settings(
    meta: dict[str, Any], data: dict[str, Any], approved_by: str | None
) -> None:
    """Apply the host command fields in *data* to *meta*, pinning each one set.

    Setting or changing a command needs *approved_by* (the owner-verified
    caller, api/auth.py ``ingress_for``); that write IS the approval, recorded
    against the exact text. Re-sending a command that is already approved is
    a no-op. Clearing one (empty value) is allowed for anyone: it can only stop
    a command from running.

    Raises:
        CommandApprovalError: a command would be set or changed without an
            owner; *meta* is left untouched.
    """
    fields = HOST_COMMAND_KEYS & data.keys()
    changing = sorted(f for f in fields if data[f] and approved_command(meta, f) != data[f])
    if changing and not approved_by:
        raise CommandApprovalError(OWNER_ONLY_COMMAND_DETAIL.format(fields=", ".join(changing)))
    approvals = dict(meta.get(COMMAND_APPROVALS_KEY) or {})
    now = datetime.now(UTC).isoformat()
    for field in fields:
        if not data[field]:
            meta.pop(field, None)
            approvals.pop(field, None)
        elif field in changing:
            meta[field] = data[field]
            approvals[field] = {
                "sha256": command_sha256(data[field]),
                "approved_by": approved_by,
                "approved_at": now,
            }
    if approvals:
        meta[COMMAND_APPROVALS_KEY] = approvals
    else:
        meta.pop(COMMAND_APPROVALS_KEY, None)


def approve_commands(meta: dict[str, Any], approved_by: str) -> dict[str, Any]:
    """*meta* with every host command in it approved as *approved_by* (for seeding/tests)."""
    out = dict(meta)
    apply_command_settings(out, {k: meta[k] for k in HOST_COMMAND_KEYS if meta.get(k)}, approved_by)
    return out


HIDDEN_COMMAND = "[hidden: owner only]"


def redact_commands(project: dict[str, Any]) -> dict[str, Any]:
    """*project* (a registry dict) with host command texts hidden.

    For callers that are not the owner: a deploy or backup command can carry
    a token or a host name. Whether one is set, and its approval record
    (a hash), stay visible.
    """
    meta = project.get("scan_metadata")
    if not isinstance(meta, dict) or not (HOST_COMMAND_KEYS & meta.keys()):
        return project
    hidden = {k: (HIDDEN_COMMAND if k in HOST_COMMAND_KEYS and v else v) for k, v in meta.items()}
    return {**project, "scan_metadata": hidden}


# ── Safety settings (audit 2026-11-19 P0 follow-up to H2) ──

# Every key in _USER_META_KEYS falls in one of three groups. Any caller may
# TIGHTEN a setting; LOOSENING one of group (a) needs the owner (the same
# owner-verified ingress as HOST_COMMAND_KEYS, api/auth.py ``ingress_for``):
#
# (a) loosens a safety gate or widens what agents may do unattended:
#     auto_open_pr, auto_merge, auto_approve_plans, deploy_on_merge,
#       nightly_suggestions, nightly_untested      off -> on
#     auto_merge_max_lines, auto_merge_max_files,
#       nightly_max_tasks                          effective value goes up
#     diff_coverage_min, mutation_min_kill         effective value goes down
#     protected_paths, required_checks             any entry removed
#     sandbox_setup_allow                          any entry added
#     pr_mode                                      becomes "local" (no GitHub PR/CI)
#     nightly_persona, fix_persona                 becomes anything but the default
#     health_url                                   set or changed (the host probes it hourly)
#     ui_recipe                                    changed or cleared once set, while auto_merge
#                                                  is on (it defines what ui_geometry renders;
#                                                  adding the first one only adds a check)
#     base_branch and the settings that define the verifier checks (sandbox_setup,
#       sandbox_test_command, sandbox_start_command, sandbox_e2e_command,
#       sandbox_toolchain, sandbox_js_test_runner): any change while auto_merge
#       is on. They decide where unattended merges land and what "tests pass"
#       means. With auto_merge off a person reviews every merge.
# (b) host shell commands, HOST_COMMAND_KEYS: owner-approved by exact text above.
# (c) harmless (any key, either way): sandbox_test_timeout, sandbox_e2e_timeout,
#     sandbox_app_port, nightly_lint_paths, nightly_lint_exclude, nightly_untested_paths; plus the
#     project's description and git_url (display only).
#
# "Effective" means with the consumer's default filled in, because an empty
# value clears a setting back to that default: clearing auto_merge_max_lines
# when it is 50 raises the cap to the default 150, which loosens.
UNATTENDED_FLAG_KEYS = (
    "auto_open_pr",
    "auto_merge",
    "auto_approve_plans",
    "deploy_on_merge",
    "product_deploy",
    "nightly_suggestions",
    "nightly_untested",
)
UNATTENDED_SCOPED_KEYS = (
    "base_branch",
    "sandbox_setup",
    "sandbox_test_command",
    "sandbox_start_command",
    "sandbox_e2e_command",
    "sandbox_toolchain",
    "sandbox_js_test_runner",
)

OWNER_ONLY_SETTING_DETAIL = (
    "{changes}: loosening a safety setting can only be done by the owner (an owner API"
    " key or a paired device). Tightening it is allowed with any key."
)


class SettingApprovalError(PermissionError):
    """A safety setting would be loosened by a caller not verified as the owner."""


def _defaults() -> dict[str, Any]:
    """The consumers' own defaults, read from them so the two cannot drift."""
    from life_graph.services.dev.change_policy import AUTO_MAX_FILES, AUTO_MAX_LINES
    from life_graph.services.dev.production_findings import DEFAULT_FIX_PERSONA
    from life_graph.services.dev.proof_checks import DIFF_COVERAGE_MIN, MUTATION_MIN_KILL
    from life_graph.services.dev.suggestions import (
        DEFAULT_MAX_TASKS,
        DEFAULT_PERSONA,
        MAX_TASKS_CAP,
    )

    return {
        "auto_merge_max_lines": AUTO_MAX_LINES,
        "auto_merge_max_files": AUTO_MAX_FILES,
        "nightly_max_tasks": DEFAULT_MAX_TASKS,
        "nightly_max_tasks_cap": MAX_TASKS_CAP,
        "diff_coverage_min": DIFF_COVERAGE_MIN,
        "mutation_min_kill": MUTATION_MIN_KILL,
        "nightly_persona": DEFAULT_PERSONA,
        "fix_persona": DEFAULT_FIX_PERSONA,
    }


def _number(value: Any, default: float) -> float:
    """*value* as its consumer reads it (``value or default``); junk reads as the default."""
    try:
        return float(value or default)
    except (TypeError, ValueError):
        return float(default)


def _entries(value: Any) -> set[str]:
    """A list setting as a set of strings (sandbox_setup_allow may be a comma string)."""
    if not value:
        return set()
    if isinstance(value, str):
        value = value.split(",")
    return {str(v).strip() for v in value if str(v).strip()}


def _pr_mode(meta: dict[str, Any]) -> str:
    return "local" if str(meta.get("pr_mode") or "").strip().lower() == "local" else "github"


def settings_after(meta: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
    """*meta* with the user settings in *data* applied (an empty value clears one)."""
    after = dict(meta)
    for key in (_USER_META_KEYS - HOST_COMMAND_KEYS) & data.keys():
        if data[key]:
            after[key] = data[key]
        else:
            after.pop(key, None)
    return after


def loosened_settings(
    meta: dict[str, Any] | None, data: dict[str, Any], project_id: Any = None
) -> list[str]:
    """What applying *data* to *meta* would loosen, one phrase each (empty = nothing).

    Pure: compares the effective value of every group-(a) setting before and
    after. Re-sending a value unchanged loosens nothing, so a form that PATCHes
    every field still works with any key. A hands-free project (*project_id*,
    ``driver_hands_free_projects``) merges unattended whatever its auto_merge says.
    """
    before = dict(meta or {})
    after = settings_after(before, data)
    d = _defaults()
    out: list[str] = []

    for key in UNATTENDED_FLAG_KEYS:
        if after.get(key) and not before.get(key):
            out.append(f"{key} (turning it on)")
    if before.get("product_deploy") == "previews" and after.get("product_deploy") is True:
        out.append("product_deploy (allowing production releases)")
    for key in ("auto_merge_max_lines", "auto_merge_max_files"):
        if _number(after.get(key), d[key]) > _number(before.get(key), d[key]):
            out.append(f"{key} (raising it)")
    cap, default_tasks = d["nightly_max_tasks_cap"], d["nightly_max_tasks"]
    old_tasks = min(_number(before.get("nightly_max_tasks"), default_tasks), cap)
    if min(_number(after.get("nightly_max_tasks"), default_tasks), cap) > old_tasks:
        out.append("nightly_max_tasks (raising it)")
    for key in ("diff_coverage_min", "mutation_min_kill"):
        if _number(after.get(key), d[key]) < _number(before.get(key), d[key]):
            out.append(f"{key} (lowering it)")
    for key in ("protected_paths", "required_checks"):
        removed = sorted(_entries(before.get(key)) - _entries(after.get(key)))
        if removed:
            out.append(f"{key} (removing {', '.join(removed)})")
    allow_key = "sandbox_setup_allow"
    added = sorted(_entries(after.get(allow_key)) - _entries(before.get(allow_key)))
    if added:
        out.append(f"{allow_key} (adding {', '.join(added)})")
    if _pr_mode(after) == "local" and _pr_mode(before) != "local":
        out.append("pr_mode (switching to local)")
    for key in ("nightly_persona", "fix_persona"):
        new = after.get(key) or d[key]
        if new != (before.get(key) or d[key]) and new != d[key]:
            out.append(f"{key} (changing it to {new})")
    if after.get("mockup_first") == "off" and before.get("mockup_first") != "off":
        # The owner's approval of a large UI change's mockup is a review step.
        out.append("mockup_first (turning it off)")
    if (after.get("quality_gates") or {}) != (before.get("quality_gates") or {}):
        # Modes, limits, exclusions and licences decide what the quality gates let
        # through (services/dev/quality/config.py): the owner's call either way.
        out.append("quality_gates (changing the quality gates)")
    if after.get("health_url") and after.get("health_url") != before.get("health_url"):
        out.append("health_url (setting it)")
    if after.get("auto_merge") or settings.is_hands_free(project_id):
        for key in UNATTENDED_SCOPED_KEYS:
            if after.get(key) != before.get(key):
                out.append(f"{key} (changing it while auto_merge is on)")
        if before.get("ui_recipe") and after.get("ui_recipe") != before.get("ui_recipe"):
            out.append("ui_recipe (changing it while auto_merge is on)")
    return out


def check_setting_changes(
    meta: dict[str, Any] | None,
    data: dict[str, Any],
    approved_by: str | None,
    project_id: Any = None,
) -> None:
    """Refuse a non-owner (*approved_by* None) change that loosens any safety setting.

    Raises:
        SettingApprovalError: naming each setting and how it would loosen;
            nothing has been written.
    """
    if approved_by:
        return
    loosened = loosened_settings(meta, data, project_id)
    if loosened:
        raise SettingApprovalError(OWNER_ONLY_SETTING_DETAIL.format(changes="; ".join(loosened)))


def _confined_project_path(path: str) -> str:
    """Resolve a project path under the host-tool guards.

    A registered path is where drivers write code, run git and dispatch
    agents, so registering one is a host-tool action: the tenant must be
    privileged and the path must sit inside ``tool_fs_roots``.

    Raises:
        ValueError: denied, or not an existing directory.
    """
    from life_graph.tools._guards import ToolDeniedError, check_tenant, resolve_in_roots

    try:
        check_tenant("project registration")
        resolved = resolve_in_roots(path, tool_name="project registration")
    except ToolDeniedError as exc:
        raise ValueError(str(exc)) from exc
    if not resolved.is_dir():
        raise ValueError(f"Path does not exist: {path!r}")
    return str(resolved)


async def _provision_uptime(session: Any, tenant_id: str, meta: dict[str, Any]) -> None:
    """A health URL or backup check runs only once the tenant has the watcher's config."""
    if meta.get("health_url") or meta.get("backup_check_command"):
        from life_graph.watchers.provision import ensure_config

        await ensure_config(
            session,
            tenant_id,
            "app_uptime",
            "App uptime",
            "Health, TLS expiry and backups of registered apps (watchers/app_uptime_watcher.py)",
        )


def _user_scan_metadata(data: dict[str, Any], approved_by: str | None = None) -> dict[str, Any]:
    """Returns the user-set scan_metadata keys (such as sandbox_setup) present in the registration data.

    Host commands among them are pinned to *approved_by* (see
    :func:`apply_command_settings`, which raises without one), and a safety
    setting looser than its default needs it too (:func:`check_setting_changes`).
    """
    meta = {k: data[k] for k in _USER_META_KEYS - HOST_COMMAND_KEYS if data.get(k)}
    check_setting_changes({}, meta, approved_by)
    apply_command_settings(
        meta, {k: data[k] for k in HOST_COMMAND_KEYS if data.get(k)}, approved_by
    )
    return meta


# ── Language Detection ─────────────────────────────────────


_LANG_MARKERS: dict[str, tuple[str, str | None]] = {
    "pyproject.toml": ("python", "pyproject.toml"),
    "setup.py": ("python", "setup.py"),
    "requirements.txt": ("python", "requirements.txt"),
    "Pipfile": ("python", "Pipfile"),
    "package.json": ("typescript", "package.json"),
    "tsconfig.json": ("typescript", "package.json"),
    "Cargo.toml": ("rust", "Cargo.toml"),
    "go.mod": ("go", "go.mod"),
    "pom.xml": ("java", "pom.xml"),
    "build.gradle": ("java", "build.gradle"),
    "build.gradle.kts": ("kotlin", "build.gradle.kts"),
    "settings.gradle.kts": ("kotlin", "settings.gradle.kts"),
    "Gemfile": ("ruby", "Gemfile"),
    "mix.exs": ("elixir", "mix.exs"),
}

_FRAMEWORK_MARKERS: dict[str, str] = {
    "fastapi": "fastapi",
    "django": "django",
    "flask": "flask",
    "nextjs": "nextjs",
    "next": "nextjs",
    "nestjs": "nestjs",
    "express": "express",
    "actix": "actix",
    "axum": "axum",
    "gin": "gin",
    "rails": "rails",
    "phoenix": "phoenix",
}

# File extensions to count
_CODE_EXTENSIONS = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".rs",
    ".go",
    ".java",
    ".rb",
    ".ex",
    ".html",
    ".css",
    ".sql",
    ".md",
    ".yaml",
    ".yml",
    ".toml",
    ".json",
}


def detect_language(project_path: str) -> tuple[str | None, str | None]:
    """Detect the primary language and dependency file.

    Scans the project root for known marker files.

    Returns:
        Tuple of (language, dependency_file) or (None, None).
    """
    root = Path(project_path)
    for marker, (lang, dep_file) in _LANG_MARKERS.items():
        if (root / marker).exists():
            return lang, dep_file
    return None, None


def detect_framework(project_path: str) -> str | None:
    """Detect the framework from dependency files.

    Reads pyproject.toml or package.json looking for
    framework keywords.

    Returns:
        Framework name or None.
    """
    root = Path(project_path)

    # Check pyproject.toml
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        try:
            content = pyproject.read_text(
                encoding="utf-8",
                errors="ignore",
            ).lower()
            for keyword, framework in _FRAMEWORK_MARKERS.items():
                if keyword in content:
                    return framework
        except OSError:
            pass

    # Check package.json
    pkg_json = root / "package.json"
    if pkg_json.exists():
        try:
            content = pkg_json.read_text(
                encoding="utf-8",
                errors="ignore",
            ).lower()
            for keyword, framework in _FRAMEWORK_MARKERS.items():
                if keyword in content:
                    return framework
        except OSError:
            pass

    return None


def count_files(project_path: str) -> int:
    """Count code files in a project directory.

    Only counts files with known code extensions,
    ignoring hidden directories, node_modules, __pycache__,
    .git, and virtual environments.

    Returns:
        Number of code files found.
    """
    skip_dirs = {
        ".git",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        ".tox",
        "dist",
        "build",
        ".next",
        ".nuxt",
        "target",
    }
    count = 0
    root = Path(project_path)

    try:
        for _dirpath, dirnames, filenames in os.walk(root):
            # Skip hidden and excluded dirs
            dirnames[:] = [d for d in dirnames if d not in skip_dirs and not d.startswith(".")]
            for f in filenames:
                if Path(f).suffix in _CODE_EXTENSIONS:
                    count += 1
    except OSError:
        pass

    return count


def count_dependencies(
    project_path: str,
    dep_file: str | None,
) -> int:
    """Count dependencies from a dependency file.

    Supports pyproject.toml and package.json.

    Returns:
        Approximate dependency count, or 0.
    """
    if not dep_file:
        return 0

    dep_path = Path(project_path) / dep_file
    if not dep_path.exists():
        return 0

    try:
        content = dep_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        if dep_file == "pyproject.toml":
            # Count lines in [project.dependencies]
            # or [tool.poetry.dependencies]
            count = 0
            in_deps = False
            for line in content.splitlines():
                stripped = line.strip()
                if "dependencies" in stripped and "[" not in stripped:
                    in_deps = True
                    continue
                if in_deps:
                    if stripped.startswith("["):
                        in_deps = False
                    elif stripped and not stripped.startswith("#"):
                        count += 1
            return max(count, 1)

        elif dep_file == "package.json":
            import json

            data = json.loads(content)
            deps = data.get("dependencies", {})
            dev_deps = data.get("devDependencies", {})
            return len(deps) + len(dev_deps)

    except (OSError, ValueError, json.JSONDecodeError):
        pass

    return 0


def get_git_info(
    project_path: str,
) -> tuple[str | None, list[dict[str, str]]]:
    """Get git branch and recent commits.

    Returns:
        Tuple of (branch_name, list of commit dicts).
    """
    branch = None
    commits: list[dict[str, str]] = []

    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            branch = result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass

    try:
        result = subprocess.run(
            [
                "git",
                "log",
                "--oneline",
                "-10",
                "--format=%h|%s|%an|%aI",
            ],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            for line in result.stdout.strip().splitlines():
                parts = line.split("|", 3)
                if len(parts) == 4:
                    commits.append(
                        {
                            "hash": parts[0],
                            "message": parts[1],
                            "author": parts[2],
                            "date": parts[3],
                        }
                    )
    except (OSError, subprocess.TimeoutExpired):
        pass

    return branch, commits


# ── Project Registry Service ──────────────────────────────


class ProjectRegistry:
    """Manages registered project codebases.

    Handles project CRUD, scanning (git, deps, file count),
    and context building for agent system prompts.

    Args:
        session_factory: Async session factory for DB access.
    """

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
    ) -> None:
        self._session_factory = session_factory

    # ── CRUD ──────────────────────────────────────────────

    async def register(
        self,
        tenant_id: str,
        data: dict[str, Any],
        *,
        approved_by: str | None = None,
    ) -> dict[str, Any]:
        """Register a new project and auto-scan it.

        Args:
            tenant_id: Tenant scope.
            data: Project fields (name, path, etc.).
            approved_by: The owner-verified caller, required to set any of
                :data:`HOST_COMMAND_KEYS`.

        Returns:
            Dict of the registered project with scan data.

        Raises:
            ValueError: If name already exists or path invalid.
            CommandApprovalError: A host command without *approved_by*.
            SettingApprovalError: A safety setting looser than its default
                without *approved_by*.
        """
        name = data["name"]
        path = _confined_project_path(data["path"])
        user_meta = _user_scan_metadata(data, approved_by)

        async with self._session_factory() as session:
            # Check uniqueness
            existing = await session.execute(
                select(Project.id).where(
                    Project.tenant_id == tenant_id,
                    Project.name == name,
                )
            )
            if existing.scalar_one_or_none() is not None:
                raise ValueError(f"Project '{name}' already exists")

            # Auto-scan
            lang, dep_file = detect_language(path)
            framework = detect_framework(path)
            file_cnt = count_files(path)
            dep_cnt = count_dependencies(path, dep_file)
            branch, commits = get_git_info(path)
            now = datetime.now(UTC)

            project = Project(
                id=uuid.uuid4(),
                tenant_id=tenant_id,
                name=name,
                path=path,
                description=data.get("description"),
                git_url=data.get("git_url"),
                git_branch=branch,
                language=lang,
                framework=framework,
                dependency_file=dep_file,
                dependency_count=dep_cnt,
                file_count=file_cnt,
                recent_commits=commits,
                scan_metadata=user_meta,
                last_scanned_at=now,
            )
            session.add(project)
            await _provision_uptime(session, tenant_id, user_meta)
            await session.commit()
            await session.refresh(project)

            logger.info(
                "Registered project '%s' (%s/%s, %d files)",
                name,
                lang,
                framework,
                file_cnt,
            )
            return self._project_to_dict(project)

    async def list_all(
        self,
        tenant_id: str,
        *,
        language: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """List all active projects for a tenant.

        Args:
            tenant_id: Tenant scope.
            language: Optional language filter.

        Returns:
            Tuple of (project dicts, total count).
        """
        async with self._session_factory() as session:
            base = select(Project).where(
                Project.tenant_id == tenant_id,
                Project.is_active.is_(True),
            )
            count_base = (
                select(func.count())
                .select_from(Project)
                .where(
                    Project.tenant_id == tenant_id,
                    Project.is_active.is_(True),
                )
            )

            if language:
                base = base.where(
                    Project.language == language,
                )
                count_base = count_base.where(
                    Project.language == language,
                )

            count_result = await session.execute(count_base)
            total = count_result.scalar() or 0

            stmt = base.order_by(
                Project.name.asc(),
            )
            result = await session.execute(stmt)
            projects = [self._project_to_summary(p) for p in result.scalars().all()]
            return projects, total

    async def get_by_id(
        self,
        tenant_id: str,
        project_id: str,
    ) -> dict[str, Any] | None:
        """Get full project details by UUID."""
        async with self._session_factory() as session:
            stmt = select(Project).where(
                Project.id == uuid.UUID(project_id),
                Project.tenant_id == tenant_id,
            )
            result = await session.execute(stmt)
            project = result.scalar_one_or_none()
            if project is None:
                return None
            return self._project_to_dict(project)

    async def scan(
        self,
        tenant_id: str,
        project_id: str,
    ) -> dict[str, Any] | None:
        """Re-scan a project for updated metadata.

        Refreshes git branch, commits, file count,
        dependency count, and framework detection.

        Returns:
            Updated project dict, or None if not found.
        """
        async with self._session_factory() as session:
            stmt = select(Project).where(
                Project.id == uuid.UUID(project_id),
                Project.tenant_id == tenant_id,
            )
            result = await session.execute(stmt)
            project = result.scalar_one_or_none()
            if project is None:
                return None

            path = project.path
            # Settings the user chose live alongside scan output; a re-scan
            # must not erase them.
            kept = {
                k: v
                for k, v in (project.scan_metadata or {}).items()
                if k in _USER_META_KEYS or k == COMMAND_APPROVALS_KEY
            }

        # Run scan outside of DB session
        if not Path(path).is_dir():
            return await self.get_by_id(
                tenant_id,
                project_id,
            )

        lang, dep_file = detect_language(path)
        framework = detect_framework(path)
        file_cnt = count_files(path)
        dep_cnt = count_dependencies(path, dep_file)
        branch, commits = get_git_info(path)
        now = datetime.now(UTC)

        scan_meta = {
            "total_lines": 0,
            "test_files": 0,
            "has_docker": (Path(path) / "Dockerfile").exists()
            or (Path(path) / "docker-compose.yml").exists(),
            "has_ci": any(
                (Path(path) / d).exists()
                for d in [
                    ".github/workflows",
                    ".gitlab-ci.yml",
                    "Jenkinsfile",
                ]
            ),
            **kept,
        }

        values: dict[str, Any] = {
            "language": lang,
            "framework": framework,
            "dependency_file": dep_file,
            "dependency_count": dep_cnt,
            "file_count": file_cnt,
            "git_branch": branch,
            "recent_commits": commits,
            "scan_metadata": scan_meta,
            "last_scanned_at": now,
            "updated_at": now,
        }

        async with self._session_factory() as session:
            await session.execute(
                update(Project)
                .where(
                    Project.id == uuid.UUID(project_id),
                )
                .values(**values)
            )
            await session.commit()

        logger.info(
            "Scanned project %s (%d files, %d deps)",
            project_id,
            file_cnt,
            dep_cnt,
        )
        return await self.get_by_id(
            tenant_id,
            project_id,
        )

    async def update_settings(
        self,
        tenant_id: str,
        project_id: str,
        data: dict[str, Any],
        *,
        approved_by: str | None = None,
    ) -> dict[str, Any] | None:
        """Update user-editable fields: description, git_url, and the verifier
        settings in :data:`_USER_META_KEYS`.

        A verifier setting set to an empty value (``""``, ``[]``, ``0``) clears
        it, falling back to the sandbox default. Setting or changing a host
        command (:data:`HOST_COMMAND_KEYS`) needs *approved_by*, the
        owner-verified caller, and pins the approval to its exact text.

        Returns:
            Updated project dict, or None if not found.

        Raises:
            CommandApprovalError: A host command without *approved_by*;
                nothing is written.
            SettingApprovalError: A safety setting loosened without
                *approved_by* (:func:`loosened_settings`); nothing is written.
        """
        async with self._session_factory() as session:
            project = (
                await session.execute(
                    select(Project).where(
                        Project.id == uuid.UUID(project_id),
                        Project.tenant_id == tenant_id,
                        Project.is_active.is_(True),
                    )
                )
            ).scalar_one_or_none()
            if project is None:
                return None
            meta = dict(project.scan_metadata or {})
            # Before anything is set: a refused command or setting leaves the
            # project as it was.
            check_setting_changes(meta, data, approved_by, project.id)
            apply_command_settings(meta, data, approved_by)
            for field in ("description", "git_url"):
                if field in data:
                    setattr(project, field, data[field])
            if any(k in data for k in _USER_META_KEYS):
                for key in (_USER_META_KEYS - HOST_COMMAND_KEYS) & data.keys():
                    if data[key]:
                        meta[key] = data[key]
                    else:
                        meta.pop(key, None)
                project.scan_metadata = meta
                await _provision_uptime(session, tenant_id, meta)
            project.updated_at = datetime.now(UTC)
            await session.commit()
            await session.refresh(project)
            return self._project_to_dict(project)

    async def delete(
        self,
        tenant_id: str,
        project_id: str,
    ) -> dict[str, Any] | None:
        """Soft-delete a project."""
        project = await self.get_by_id(
            tenant_id,
            project_id,
        )
        if project is None:
            return None

        async with self._session_factory() as session:
            await session.execute(
                update(Project)
                .where(
                    Project.id == uuid.UUID(project_id),
                    Project.tenant_id == tenant_id,
                )
                .values(
                    is_active=False,
                    updated_at=datetime.now(UTC),
                )
            )
            await session.commit()

        return {
            "id": project_id,
            "name": project["name"],
            "message": "Project removed",
        }

    # ── Context Builder ───────────────────────────────────

    async def build_context(
        self,
        tenant_id: str,
        project_id: str,
    ) -> str | None:
        """Build a project context string for agent prompts.

        Returns a formatted context block with project
        metadata for injection into agent system prompts.

        Returns:
            Context string, or None if project not found.
        """
        project = await self.get_by_id(
            tenant_id,
            project_id,
        )
        if project is None:
            return None

        lines = [
            f"## Project: {project['name']}",
            f"- Path: {project['path']}",
        ]
        if project.get("description"):
            lines.append(f"- Description: {project['description']}")
        if project.get("language"):
            lines.append(f"- Language: {project['language']}")
        if project.get("framework"):
            lines.append(f"- Framework: {project['framework']}")
        if project.get("git_branch"):
            lines.append(f"- Branch: {project['git_branch']}")
        lines.append(f"- Files: {project.get('file_count', 0)}")
        lines.append(f"- Dependencies: {project.get('dependency_count', 0)}")

        commits = project.get("recent_commits", [])
        if commits:
            lines.append("- Recent commits:")
            for c in commits[:5]:
                lines.append(f"  - {c['hash']} {c['message']}")

        return "\n".join(lines)

    # ── Helpers ───────────────────────────────────────────

    @staticmethod
    def _project_to_dict(
        project: Project,
    ) -> dict[str, Any]:
        """Convert a Project ORM instance to full dict."""
        return {
            "id": str(project.id),
            "tenant_id": project.tenant_id,
            "name": project.name,
            "path": project.path,
            "description": project.description,
            "git_url": project.git_url,
            "git_branch": project.git_branch,
            "language": project.language,
            "framework": project.framework,
            "dependency_file": project.dependency_file,
            "dependency_count": project.dependency_count,
            "file_count": project.file_count,
            "recent_commits": project.recent_commits or [],
            "scan_metadata": project.scan_metadata or {},
            "last_scanned_at": (
                project.last_scanned_at.isoformat() if project.last_scanned_at else None
            ),
            "is_active": project.is_active,
            "created_at": project.created_at.isoformat(),
            "updated_at": project.updated_at.isoformat(),
        }

    @staticmethod
    def _project_to_summary(
        project: Project,
    ) -> dict[str, Any]:
        """Convert a Project to summary dict for list view."""
        return {
            "id": str(project.id),
            "name": project.name,
            "language": project.language,
            "framework": project.framework,
            "git_branch": project.git_branch,
            "file_count": project.file_count,
            "last_scanned_at": (
                project.last_scanned_at.isoformat() if project.last_scanned_at else None
            ),
        }
