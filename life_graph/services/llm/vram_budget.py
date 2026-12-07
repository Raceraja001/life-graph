"""The one resident local model, and the VRAM budget every local pick must fit.

The GPU plan (owner, 2026-12-01). The RTX 5080 has 16 GB. One 14B coder,
qwen2.5-coder:14b, stays loaded in a shared OpenAI-compatible llama-server
(``local_resident_api_base``; Jarvis uses the same server), and every local
caller shares it. Before this, each local coding pick (qwen3:14b,
qwen2.5-coder-tools:14b, gpt-oss:20b, qwen3-coder:30b) asked Ollama for its
own copy next to it. The roughly 6 GB left made each one partly offload and
swap. That caused 10-minute stalls and starved the bge-m3 embedder behind
``/health``.

* **Resident model id.** ``resident/<name>`` (e.g. ``resident/qwen2.5-coder:14b``,
  or ``local:resident/qwen2.5-coder:14b`` as a ladder rung) means "the model
  already loaded on the shared server". :func:`litellm_target` turns it into
  LiteLLM's ``openai/<name>`` with ``api_base=local_resident_api_base``. It
  only names the configured ``local_resident_model``. Any other name is
  refused, because the server would answer with whatever it has loaded.
* **Budget.** ``local_vram_budget_gb`` is how much VRAM Life Graph's local
  LLMs may hold. The resident counts against it once. Any other local model
  must fit in what is left (:func:`room_gb`). A model the registry
  (``local_model_registry.LOCAL_MODEL_REGISTRY``) does not know counts as
  over budget, so unknown models are refused (fail-closed).
  :func:`check` is the gate. The ladder, the tests start rung, triage, the
  review panel, a dispatch's persona model and the compute router call it,
  and every refusal is logged.
* **Panel.** A second panel member must also leave room for the embedder
  (:func:`panel_room_gb`). Otherwise it is skipped.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from life_graph.config import settings
from life_graph.connectors.locality import model_is_local
from life_graph.services.llm.local_model_registry import LOCAL_MODEL_REGISTRY, LocalModelSpec

logger = logging.getLogger(__name__)

RESIDENT_PREFIX = "resident/"
#: The embedder that stays loaded next to the resident (Ollama, D32).
EMBEDDER_MODEL = "bge-m3:latest"
# Provider prefixes that name a model on this machine's Ollama / LM Studio.
_RUNTIME_PREFIXES = ("ollama_chat/", "ollama/", "lm_studio/")
# llama-server does not check a key; LiteLLM's openai/ provider wants one.
_NO_KEY = "sk-no-key-required"


def is_resident(model: str | None) -> bool:
    """Whether *model* is a ``resident/...`` id (the shared, already-loaded model)."""
    return bool(model) and str(model).strip().lower().startswith(RESIDENT_PREFIX)


def resident_configured() -> bool:
    """Whether a shared resident server is set up (``local_resident_api_base``)."""
    return bool((settings.local_resident_api_base or "").strip())


def bare_name(model: str) -> str:
    """``ollama_chat/qwen3:14b`` -> ``qwen3:14b``; a tag-less name gets ``:latest``."""
    name = str(model).strip()
    for prefix in (RESIDENT_PREFIX, *_RUNTIME_PREFIXES):
        if name.lower().startswith(prefix):
            name = name[len(prefix) :]
            break
    if name and ":" not in name:
        name += ":latest"
    return name


def spec_for(model: str) -> LocalModelSpec | None:
    """The registry entry for *model* (any prefix), or None when it is unknown."""
    return LOCAL_MODEL_REGISTRY.get(bare_name(model))


def resident_spec() -> LocalModelSpec | None:
    """The registry entry of the configured resident model."""
    return spec_for(settings.local_resident_model)


def is_thinking(model: str | None) -> bool:
    """Whether *model* is the resident server's thinking alias (``resident/reap48-think``)."""
    return is_resident(model) and str(model).strip().lower().endswith("-think")


def litellm_target(model: str) -> tuple[str, dict[str, str]]:
    """``(litellm_model, extra_kwargs)`` for a call to *model*.

    A resident id becomes ``openai/<name>`` on ``local_resident_api_base``.
    Anything else is returned unchanged with no extra arguments.
    """
    if not is_resident(model):
        return model, {}
    name = str(model).strip()[len(RESIDENT_PREFIX) :]
    return f"openai/{name}", {
        "api_base": settings.local_resident_api_base.rstrip("/"),
        "api_key": _NO_KEY,
    }


def _is_local_pick(model: str) -> bool:
    """Whether the budget applies to *model*: a runtime on this machine.

    A bare Ollama tag (``qwen3:14b``, as the registry and the compute router
    name them) counts. A hosted model (``openrouter/...``, ``claude-cli``) does not.
    """
    m = str(model).strip()
    if is_resident(m) or model_is_local(m):
        return True
    return "/" not in m and (":" in m or bare_name(m) in LOCAL_MODEL_REGISTRY)


def budget_gb() -> float:
    return float(settings.local_vram_budget_gb)


def room_gb() -> float:
    """VRAM a local model other than the resident may take."""
    resident = resident_spec() if resident_configured() else None
    return budget_gb() - (resident.vram_gb if resident else 0.0)


def panel_room_gb() -> float:
    """What a second, distinct panel member may take next to the resident and embedder."""
    embedder = LOCAL_MODEL_REGISTRY.get(EMBEDDER_MODEL)
    return room_gb() - (embedder.vram_gb if embedder else 0.0)


@dataclass(frozen=True)
class VramVerdict:
    """Whether one local model may be picked, and why not."""

    allowed: bool
    model: str
    reason: str = ""
    need_gb: float | None = None
    room_gb: float | None = None


def _refuse(
    model: str, reason: str, where: str, need: float | None, room: float | None
) -> VramVerdict:
    logger.warning("VRAM budget refused %s%s: %s", model, f" for {where}" if where else "", reason)
    return VramVerdict(False, model, reason, need, room)


def check(model: str | None, *, where: str = "", room: float | None = None) -> VramVerdict:
    """Whether *model* fits the local VRAM budget.

    Hosted models are always allowed. The resident needs no room, since it is
    already loaded, but must be the configured one, on a configured server, and
    within the budget itself. Any other local model needs ``vram_gb`` from the
    registry within *room* (default :func:`room_gb`). An unknown model is
    refused. *where* names the caller in the log line and is recorded with
    every refusal.
    """
    m = str(model or "").strip()
    if not m or not _is_local_pick(m):
        return VramVerdict(True, m)
    budget = budget_gb()
    if is_resident(m):
        if not resident_configured():
            return _refuse(
                m, "no shared resident server (local_resident_api_base)", where, None, None
            )
        want = bare_name(settings.local_resident_model)
        think_alias = bare_name(f"{settings.local_resident_model.strip()}-think")
        if bare_name(m) not in (want, think_alias):
            return _refuse(
                m, f"the resident server serves {want}, not {bare_name(m)}", where, None, None
            )
        spec = resident_spec()
        if spec is None:
            return _refuse(
                m, f"{want} is not in the local model registry (unknown VRAM)", where, None, budget
            )
        if spec.vram_gb > budget:
            return _refuse(
                m,
                f"{want} needs {spec.vram_gb:g} GB, over local_vram_budget_gb {budget:g}",
                where,
                spec.vram_gb,
                budget,
            )
        return VramVerdict(True, m, need_gb=0.0, room_gb=budget)
    spec = spec_for(m)
    limit = room_gb() if room is None else room
    if spec is None:
        return _refuse(
            m, "not in the local model registry: unknown VRAM, so over budget", where, None, limit
        )
    if spec.vram_gb > limit:
        beside = (
            f" beside the resident {bare_name(settings.local_resident_model)}"
            if resident_configured()
            else ""
        )
        return _refuse(
            m,
            f"needs {spec.vram_gb:g} GB VRAM, only {max(limit, 0):g} GB free in "
            f"local_vram_budget_gb {budget:g}{beside}",
            where,
            spec.vram_gb,
            limit,
        )
    return VramVerdict(True, m, need_gb=spec.vram_gb, room_gb=limit)


# ── Persona runs (chat, scheduled, delegated) ────────────────


class OverGpuBudgetError(RuntimeError):
    """A persona run's model is over the VRAM budget and nothing may stand in."""


def resident_model_id() -> str | None:
    """``resident/<local_resident_model>`` when a resident server is configured."""
    if not resident_configured():
        return None
    # The server's own alias (e.g. "reap48"), not bare_name()'s "reap48:latest":
    # llama-swap only answers the names it was configured with.
    name = str(settings.local_resident_model).strip()
    for prefix in (RESIDENT_PREFIX, *_RUNTIME_PREFIXES):
        if name.lower().startswith(prefix):
            name = name[len(prefix) :]
            break
    return RESIDENT_PREFIX + name


def persona_run_model(agent_name: str, model: str | None, tools: list[str] | None) -> str | None:
    """The model a persona run may use under the VRAM budget.

    *model* when it fits (a hosted model always does). Over the budget, a
    persona that uses no tools (*tools* is an empty list) runs on the resident
    model instead: it only needs text out, which the resident does reliably.
    One with tools (*tools* None = every tool) is refused with
    :class:`OverGpuBudgetError`: the resident cannot make reliable tool calls,
    and loading its own model would put a second LLM on the GPU.
    """
    verdict = check(model, where=f"persona {agent_name}")
    if verdict.allowed:
        return model
    resident = resident_model_id()
    if tools is not None and not tools and resident and check(resident, where="persona").allowed:
        logger.info("Persona %s: %s is over the VRAM budget; using %s", agent_name, model, resident)
        return resident
    why = (
        "it uses tools, which the resident model cannot call reliably"
        if resident
        else ("no resident model is configured")
    )
    raise OverGpuBudgetError(
        f"model over GPU budget: {agent_name} runs on {model} ({verdict.reason}), and {why}. "
        f"Put {agent_name} on a hosted model, or raise local_vram_budget_gb."
    )
