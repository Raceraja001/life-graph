"""Which verifiers a dispatch runs: the default diff-scoped chain, the checks
that are always on, the caller > persona > default precedence, and whether a
dispatch runs only on local models (split out of dispatcher.py, 2026-10-25)."""

from __future__ import annotations

from life_graph.config import settings
from life_graph.drivers.endpoints import is_local_endpoint, qwen_code_api_base
from life_graph.services.dev import hands_free, ui_recipe
from life_graph.services.dev.change_policy import CODE_PROOF_CHECKS, classify
from life_graph.services.dev.quality.config import GATES, from_registry
from life_graph.services.dev.verifiers import DiffUnavailableError, _changed_files

# Diff-scoped on purpose: the whole-repo variants lint every file in the
# project, so on any codebase with pre-existing debt they fail on files the
# agent never touched. That is not a verdict on the change — it bounced the
# task once (a wasted frontier call) and then escalated to needs_human, every
# time, forever. A verifier chain judges the diff; a persona may ask for
# something stricter via its own verifier_chain.
#
# no_secrets_in_diff and no_vulnerable_deps_in_diff are in the default
# chain, not opt-in like most other checks — see _ALWAYS_ON_CHECKS below,
# which is what actually guarantees they run even for a persona that picks
# its own chain; listed here too so the default chain reads as complete on
# its own.
#
# names_resolve and fixtures_resolve (services/dev/resolve_checks.py) catch
# what ruff cannot: an import of a name that does not exist (the 2026-11-28
# night-shift failure) and a fixture no conftest defines. Both pass at once
# without changed Python files, and skip non-Python projects.
DEFAULT_VERIFY_CHAIN = [
    "build_ok_diff",
    "lint_clean_diff",
    "names_resolve",
    "fixtures_resolve",
    "no_secrets_in_diff",
    "no_vulnerable_deps_in_diff",
]

# A change that touches only tests carries no production code for
# diff_coverage or change_explained to judge, so it used to land on the trust
# record alone. It must prove the tests themselves: they pass five runs in a
# row and they catch deliberate bugs in the code they test (review council
# 2026-11-29, after TestGen-LLM). Added to the chain once the diff is known
# (with_kind_checks) and required by change_policy.auto_gate.
TESTS_PROOF_CHECKS = ("tests_reliable", "tests_catch_mutants")

# Appended unconditionally in _with_required_checks, after persona/caller
# resolution — a persona picking its own verifier_chain (personas.py has
# several) opts out of the default chain, but must not thereby opt out of
# these. Unlike required_checks these are not project-configurable: there
# is no legitimate reason for any project to dispatch without them.
#
# no_vulnerable_deps_in_diff self-gates (a real pass, not a no-op) unless
# the diff touches a dependency manifest, so it costs nothing on the
# overwhelming majority of dispatches that never touch one.
#
# no_test_weakening likewise passes at once unless an existing test changed.
_ALWAYS_ON_CHECKS = ("no_secrets_in_diff", "no_vulnerable_deps_in_diff", "no_test_weakening")


def quality_checks(project_context: dict) -> list[str]:
    """The quality gates (services/dev/quality, layer 1) this project runs: every
    gate whose mode is not ``off`` (``report`` still runs, it just never fails).
    Read from the registry via the packet's project context, like required_checks.
    They pass at once on a change with no code file, so a plan costs nothing.

    Only with the verifier sandbox on: the tools exist only in its image, as the
    UI check exists only with a recipe. A host without the sandbox runs no agent
    code in its checks at all (verifiers.host_execution_allowed)."""
    if not settings.verifier_quality_gates_enabled or settings.verifier_sandbox != "docker":
        return []
    cfg = from_registry(project_context.get("quality_gates"))
    return [g for g in GATES if cfg.mode(g) != "off"]


_LOCAL_MODEL_PREFIXES = ("ollama/", "ollama_chat/")


def _is_local_model(model: str | None) -> bool:
    return bool(model) and model.lower().startswith(_LOCAL_MODEL_PREFIXES)


def runs_on_local_model(driver_name: str, persona_model: str | None) -> bool:
    """True when every model this dispatch could call runs on this machine.

    The Governor's monthly cap is for paid API spend (the user, 2026-10-18:
    "budget cap only for api"). A local run cannot spend money, but it is
    only local if nothing it may fall back to is a paid model, so the agent
    fallback model and the whole fallback chain must be local too. Decided
    from the models, not cost_per_task(): the local driver reports $0 even
    when its persona model is an API model.
    """
    if driver_name == "cloud":
        # Not local, but just as unable to spend: the cloud driver refuses a
        # model that isn't free and fails over only to free ones
        # (drivers/cloud.py).
        from life_graph.services.llm.compute_router import is_free_cloud_model

        return is_free_cloud_model(persona_model)
    if driver_name == "qwen_code":
        # One endpoint, no fallback: local when the endpoint is (drivers/qwen_code.py).
        return is_local_endpoint(qwen_code_api_base())
    if driver_name == "opencode":
        models = [settings.driver_opencode_model]
    elif driver_name == "local":
        models = [
            persona_model or settings.agent_llm_model,
            settings.agent_fallback_model,
            *settings.llm_fallback_chain_list,
        ]
    else:
        return False  # claude_code and the rest call paid APIs
    return all(_is_local_model(m) for m in models if m)


def _with_required_checks(
    chain: list[str], project_context: dict, project_id: object = None
) -> list[str]:
    """Append the project's required checks (e.g. tests_pass), plus the
    always-on checks, that *chain* lacks.

    A project can require checks for all of its tasks on top of whatever the
    caller or persona asked for. Read from the registry via the packet's
    project context, never from the worktree the agent controls.
    """
    required = [
        *(project_context.get("required_checks") or []),
        # What change_policy.auto_gate asks of code that lands without a person: there
        # it would otherwise never land, for want of a setting.
        *(("tests_pass", *CODE_PROOF_CHECKS) if hands_free.on(project_id) else ()),
        *_ALWAYS_ON_CHECKS,
        *quality_checks(project_context),
    ]
    return [*chain, *(c for c in dict.fromkeys(required) if c not in chain)]


UI_CHECK = "ui_geometry"


def with_kind_checks(chain: list[str], workdir, project_context: dict | None = None) -> list[str]:
    """*chain* plus the checks the kind of change calls for:

    * TESTS_PROOF_CHECKS when the worktree's change touches only tests;
    * ``ui_geometry`` when it touches UI files and the project has a
      ``ui_recipe`` (services/dev/ui_recipe.py). Without a recipe nothing is
      added: the approval says "UI not checked" instead (dispatch_approvals).
      A recipe that is set but malformed still adds it, so the check reports
      the UI unverified rather than letting the change pass unchecked.

    Decided from the diff, after the driver ran: the chain is picked before
    anyone knows what the change will be. A diff that cannot be read leaves
    the chain as it is: every diff-scoped check in it then fails closed.
    """
    if workdir is None:
        return list(chain)
    try:
        files = [f.relative_to(workdir).as_posix() for f in _changed_files(workdir)]
    except (DiffUnavailableError, OSError, ValueError):
        return list(chain)
    if not files:
        return list(chain)
    out = list(chain)
    if classify(files) == "tests":
        out += [c for c in TESTS_PROOF_CHECKS if c not in out]
    raw_recipe = (project_context or {}).get("ui_recipe")
    if raw_recipe and UI_CHECK not in out:
        recipe, error = ui_recipe.safe_recipe(raw_recipe)
        if ui_recipe.ui_files(files, recipe) or (error and ui_recipe.ui_files(files)):
            out.append(UI_CHECK)
    return out


def _resolve_verify_chain(caller_chain: list[str] | None, persona) -> list[str]:
    """Precedence: explicit caller argument > persona's own chain > default."""
    if caller_chain is not None:
        return list(caller_chain)
    persona_chain = getattr(persona, "verifier_chain", None) if persona is not None else None
    if persona_chain:
        return list(persona_chain)
    return list(DEFAULT_VERIFY_CHAIN)
