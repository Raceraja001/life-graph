"""The process's shared service objects, one of each.

Singleton-style providers using ``@lru_cache``, so expensive objects
(stores, LLM clients, extractors, rankers, engines) are created only once
per process lifetime. Route handlers use them with ``Depends()``; services,
workers, tools and connectors call them directly.

Lived in ``life_graph.api.dependencies`` until 2026-11-16. Importing that
ran ``life_graph/api/__init__.py``, so a worker job that only wanted the
store also loaded the FastAPI routers (71 life_graph modules) -- the API
layer was a dependency of the layers below it. That name is now an alias
of this module (same module object), so existing imports, monkeypatches
and ``app.dependency_overrides`` keys keep working.
"""

from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING

from life_graph.core.memory_manager import MemoryManager
from life_graph.core.router import QueryRouter
from life_graph.extraction.pipeline import ExtractionPipeline
from life_graph.scoring.importance import ImportanceTagger
from life_graph.scoring.ranking import RecallRanker
from life_graph.services.context import ContextBuilder
from life_graph.services.contradiction import ContradictionDetector
from life_graph.services.impact import ImpactScorer
from life_graph.services.intentions import IntentionService
from life_graph.services.llm.client import LMStudioClient
from life_graph.services.memory.metamemory import MetamemoryTracker
from life_graph.services.memory.recall import RecallEngine
from life_graph.services.synthesis import SynthesisService
from life_graph.storage.database import async_session
from life_graph.storage.postgres import PostgresMemoryStore


@lru_cache(maxsize=1)
def get_store() -> PostgresMemoryStore:
    """Return the singleton PostgreSQL memory store.

    ``PostgresMemoryStore`` opens its own sessions internally via
    the module-level ``async_session`` factory, so no session argument
    is required here.
    """
    return PostgresMemoryStore()


@lru_cache(maxsize=1)
def get_lm_client() -> LMStudioClient:
    """Return the singleton LM Studio client."""
    return LMStudioClient()


@lru_cache(maxsize=1)
def get_resilient_llm():
    """Singleton resilient LLM wrapper (shared health record)."""
    from life_graph.services.llm.resilient import ResilientLLM

    return ResilientLLM()


@lru_cache(maxsize=1)
def get_extraction_pipeline() -> ExtractionPipeline:
    """Return the singleton extraction pipeline (rules → spaCy → LLM)."""
    from life_graph.config import settings
    from life_graph.extraction.llm import LLMExtractor

    lm_client = get_lm_client() if settings.use_local_llm else None
    # Steer the cloud extraction primary off the configurable cheap-tier model
    # (default: a free OpenRouter model) instead of LLMExtractor's hardcoded
    # gemini default, so a keyless self-host doesn't bench Gemini every cycle.
    llm_extractor = LLMExtractor(lm_client=lm_client, model=settings.llm_model_cheap)
    return ExtractionPipeline(llm_extractor=llm_extractor)


@lru_cache(maxsize=1)
def get_synthesis_service() -> SynthesisService:
    """Return the singleton synthesis service."""
    return SynthesisService(client=get_lm_client())


@lru_cache(maxsize=1)
def get_importance_tagger() -> ImportanceTagger:
    """Return the singleton importance tagger."""
    return ImportanceTagger()


@lru_cache(maxsize=1)
def get_contradiction_detector() -> ContradictionDetector:
    """Return the singleton contradiction detector."""
    return ContradictionDetector(store=get_store())


@lru_cache(maxsize=1)
def get_memory_manager() -> MemoryManager:
    """Return the singleton memory manager (ingestion orchestrator)."""
    return MemoryManager(
        store=get_store(),
        extractor=get_extraction_pipeline(),
        tagger=get_importance_tagger(),
        contradiction_detector=get_contradiction_detector(),
    )


@lru_cache(maxsize=1)
def get_context_builder() -> ContextBuilder:
    """Return the singleton context builder."""
    return ContextBuilder()


@lru_cache(maxsize=1)
def get_ranker() -> RecallRanker:
    """Return the singleton recall ranker."""
    return RecallRanker()


@lru_cache(maxsize=1)
def get_recall_engine() -> RecallEngine:
    """Return the singleton proactive recall engine."""
    return RecallEngine(
        store=get_store(),
        ranker=get_ranker(),
        context_builder=get_context_builder(),
        embedding_service=get_embedding_service(),
    )


@lru_cache(maxsize=1)
def get_intention_service() -> IntentionService:
    """Return the singleton intention service."""
    return IntentionService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_metamemory() -> MetamemoryTracker:
    """Return the singleton metamemory tracker."""
    return MetamemoryTracker(session_factory=async_session)


@lru_cache(maxsize=1)
def get_router() -> QueryRouter:
    """Return the singleton query router (pattern-based, zero LLM)."""
    return QueryRouter()


@lru_cache(maxsize=1)
def get_identity_service():
    """Return the singleton identity service."""
    from life_graph.services.identity import IdentityService

    return IdentityService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_embedding_service():
    """Return the singleton embedding service."""
    from life_graph.config import settings
    from life_graph.services.embeddings import EmbeddingService

    lm_client = get_lm_client() if settings.use_local_llm else None
    return EmbeddingService(lm_client=lm_client)


@lru_cache(maxsize=1)
def get_consolidation_pipeline():
    """Return the singleton consolidation pipeline."""
    from life_graph.jobs.consolidation import ConsolidationPipeline

    return ConsolidationPipeline(
        session_factory=async_session,
        embedding_service=get_embedding_service(),
    )


@lru_cache(maxsize=1)
def get_job_scheduler():
    """Return the singleton job scheduler."""
    from life_graph.jobs.scheduler import JobScheduler

    return JobScheduler(consolidation=get_consolidation_pipeline())


@lru_cache(maxsize=1)
def get_agent_bridge():
    """Return the singleton agent bridge."""
    from life_graph.services.agent_bridge import LifeGraphBridge

    return LifeGraphBridge(
        store=get_store(),
        recall_engine=get_recall_engine(),
        memory_manager=get_memory_manager(),
        intention_service=get_intention_service(),
    )


@lru_cache(maxsize=1)
def get_impact_scorer() -> ImpactScorer:
    """Return the singleton impact scorer service."""
    return ImpactScorer()


@lru_cache(maxsize=1)
def get_micro_consolidator():
    """Return the singleton micro-consolidation service."""
    from life_graph.services.memory.micro_consolidation import MicroConsolidator

    return MicroConsolidator(
        session_factory=async_session,
        embedding_service=get_embedding_service(),
    )


@lru_cache(maxsize=1)
def get_persona_service():
    """Return the singleton persona service."""
    from life_graph.kernel.personas import PersonaService

    return PersonaService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_process_manager():
    """Return the singleton process manager."""
    from life_graph.kernel.process_manager import ProcessManager

    return ProcessManager(
        session_factory=async_session,
        persona_service=get_persona_service(),
    )


@lru_cache(maxsize=1)
def get_chief_router():
    """Return the singleton chief router."""
    from life_graph.kernel.chief_router import ChiefRouter

    return ChiefRouter(
        session_factory=async_session,
        persona_service=get_persona_service(),
        process_manager=get_process_manager(),
    )


@lru_cache(maxsize=1)
def get_scheduler_service():
    """Return the singleton scheduler service."""
    from life_graph.kernel.scheduler import SchedulerService

    return SchedulerService(
        session_factory=async_session,
        process_manager=get_process_manager(),
    )


@lru_cache(maxsize=1)
def get_project_registry():
    """Return the singleton project registry."""
    from life_graph.kernel.project_registry import ProjectRegistry

    return ProjectRegistry(session_factory=async_session)


@lru_cache(maxsize=1)
def get_notification_engine():
    """Return the singleton notification engine."""
    from life_graph.kernel.notification_engine import NotificationEngine

    return NotificationEngine(session_factory=async_session)


@lru_cache(maxsize=1)
def get_preference_store():
    """Return the singleton preference store."""
    from life_graph.services.preference_store import PreferenceStore

    return PreferenceStore(
        session_factory=async_session,
        embedding_service=get_embedding_service(),
    )


@lru_cache(maxsize=1)
def get_evidence_store():
    """Return the singleton evidence store."""
    from life_graph.services.evidence_store import EvidenceStore

    return EvidenceStore(
        session_factory=async_session,
        embedding_service=get_embedding_service(),
    )


@lru_cache(maxsize=1)
def get_multi_model_advisor():
    """Return the singleton multi-model advisor service."""
    from life_graph.config import settings
    from life_graph.services.multi_model_advisor import MultiModelAdvisor

    return MultiModelAdvisor(
        session_factory=async_session,
        openrouter_api_key=settings.openrouter_api_key,
    )


@lru_cache(maxsize=1)
def get_transcript_extractor():
    """Return the singleton transcript extractor service."""
    from life_graph.services.transcript_extractor import TranscriptExtractor

    return TranscriptExtractor(
        session_factory=async_session,
        embedding_service=get_embedding_service(),
    )


@lru_cache(maxsize=1)
def get_research_engine():
    """Return the singleton autonomous research engine."""
    from life_graph.config import settings
    from life_graph.services.research_engine import ResearchEngine

    return ResearchEngine(
        session_factory=async_session,
        preference_store=get_preference_store(),
        evidence_store=get_evidence_store(),
        advisor=get_multi_model_advisor(),
        settings=settings,
    )


# ── Self-Improving Agent (Era 5) ──────────────────────────────


@lru_cache(maxsize=1)
def get_eval_service():
    """Return the singleton eval service."""
    from life_graph.self_improving.eval_service import EvalService

    return EvalService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_prompt_version_service():
    """Return the singleton prompt version service."""
    from life_graph.self_improving.prompt_version_service import PromptVersionService

    return PromptVersionService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_optimizer_service():
    """Return the singleton few-shot prompt optimizer."""
    from life_graph.config import settings
    from life_graph.self_improving.optimizer_service import FewShotOptimizerService

    return FewShotOptimizerService(
        session_factory=async_session,
        eval_service=get_eval_service(),
        prompt_version_service=get_prompt_version_service(),
        settings=settings,
    )


@lru_cache(maxsize=1)
def get_dashboard_service():
    """Return the singleton dashboard service."""
    from life_graph.self_improving.dashboard_service import DashboardService

    return DashboardService(session_factory=async_session)


# ── Watcher Framework (Era 6) ────────────────────────────────


@lru_cache(maxsize=1)
def get_watcher_notification_engine():
    """Return the singleton watcher notification engine."""
    from life_graph.watchers.notification_engine import NotificationEngine

    return NotificationEngine(session_factory=async_session)


@lru_cache(maxsize=1)
def get_digest_generator():
    """Return the singleton digest generator."""
    from life_graph.watchers.digest import DigestGenerator

    return DigestGenerator(
        session_factory=async_session,
        notification_engine=get_watcher_notification_engine(),
    )


# ── Agent Networks (Era 7) ────────────────────────────────────


@lru_cache(maxsize=1)
def get_delegation_engine():
    """Return the singleton delegation engine."""
    from life_graph.services.delegation import DelegationEngine

    return DelegationEngine(session_factory=async_session)


@lru_cache(maxsize=1)
def get_messaging_service():
    """Return the singleton agent messaging service."""
    from life_graph.services.agent_messaging import AgentMessagingService

    return AgentMessagingService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_sync_service():
    """Return the singleton cross-system sync service."""
    from life_graph.services.cross_system_sync import CrossSystemSyncService

    return CrossSystemSyncService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_workflow_engine():
    """Return the singleton workflow engine."""
    from life_graph.services.workflow_engine import WorkflowEngine

    return WorkflowEngine(
        session_factory=async_session,
        delegation_engine=get_delegation_engine(),
    )


@lru_cache(maxsize=1)
def get_shared_context_service():
    """Return the singleton shared context service."""
    from life_graph.services.shared_context import SharedContextService

    return SharedContextService(
        session_factory=async_session,
        embedding_service=get_embedding_service(),
    )


# ── Autonomous AI (Era 8) ────────────────────────────────────


@lru_cache(maxsize=1)
def get_audit_service():
    """Return the singleton audit service."""
    from life_graph.autonomy.audit.service import AuditService

    return AuditService(session_factory=async_session)


@lru_cache(maxsize=1)
def get_approval_service():
    """Return the singleton approval service."""
    from life_graph.autonomy.approvals.service import ApprovalService

    return ApprovalService(
        session_factory=async_session,
        audit_service=get_audit_service(),
    )


@lru_cache(maxsize=1)
def get_autonomy_level_service():
    """Return the singleton autonomy level service."""
    from life_graph.autonomy.levels.service import AutonomyLevelService

    return AutonomyLevelService(
        session_factory=async_session,
        audit_service=get_audit_service(),
    )


@lru_cache(maxsize=1)
def get_autofix_service():
    """Return the singleton autofix pipeline service.

    The safety classifier is constructed per-request inside ``process`` (it needs
    a live session), so it is not injected here.
    """
    from life_graph.autonomy.pipeline.service import AutoFixService

    return AutoFixService(
        session_factory=async_session,
        audit_service=get_audit_service(),
        approval_service=get_approval_service(),
        level_service=get_autonomy_level_service(),
    )


# ── Agent Drivers ────────────────────────────────────────────


@lru_cache(maxsize=1)
def get_task_dispatcher():
    """Return the singleton task dispatcher."""
    from life_graph.core.events import event_bus
    from life_graph.drivers.dispatcher import TaskDispatcher

    return TaskDispatcher(
        session_factory=async_session,
        event_bus=event_bus,
    )


@lru_cache(maxsize=1)
def get_results_loop():
    """Return the singleton results loop."""
    from life_graph.services.results_loop import ResultsLoop

    return ResultsLoop(session_factory=async_session)


# ── Conversation (ask-your-memories chat) ────────────────────


@lru_cache(maxsize=1)
def get_conversation_service():
    """Return the singleton conversation service."""
    from life_graph.services.conversation import ConversationService
    from life_graph.storage.hybrid import HybridQueryEngine

    engine = HybridQueryEngine()
    return ConversationService(async_session, engine, get_synthesis_service())


@lru_cache(maxsize=1)
def get_distillation_service():
    """Return the singleton conversation distiller."""
    from life_graph.services.distillation import ConversationDistiller
    from life_graph.storage.minio_client import MinIOStorage

    return ConversationDistiller(async_session, get_memory_manager(), MinIOStorage(), get_store())


@lru_cache(maxsize=1)
def get_transcript_distiller():
    """Return the singleton transcript distiller."""
    from life_graph.extraction.transcript_parsers import PARSERS
    from life_graph.services.transcript_distiller import TranscriptDistiller
    from life_graph.storage.minio_client import MinIOStorage

    return TranscriptDistiller(
        async_session,
        get_memory_manager(),
        MinIOStorage(),
        get_store(),
        PARSERS,
        get_resilient_llm(),
    )


# ── Shared arq pool ───────────────────────────────────────────
#
# Enqueuing a job used to open a fresh arq Redis pool and close it again at
# each of ten call sites (audit L15): a TCP connect, a handshake and a
# teardown per enqueue. One pool per process and event loop instead, closed
# at API shutdown. Keyed on the loop because a pool belongs to the loop it
# was created on (tests run one loop per test).

if TYPE_CHECKING:
    import asyncio

    from arq.connections import ArqRedis

    from life_graph.services.multimodal import MultiModalService

_arq_pool: ArqRedis | None = None
_arq_pool_loop: asyncio.AbstractEventLoop | None = None
_arq_pool_lock: tuple[asyncio.Lock, asyncio.AbstractEventLoop] | None = None


async def get_arq_pool() -> ArqRedis:
    """The process-wide arq pool for enqueuing jobs, created on first use."""
    import asyncio

    global _arq_pool, _arq_pool_loop, _arq_pool_lock
    loop = asyncio.get_running_loop()
    if _arq_pool is not None and _arq_pool_loop is loop:
        return _arq_pool
    if _arq_pool_lock is None or _arq_pool_lock[1] is not loop:
        _arq_pool_lock = (asyncio.Lock(), loop)
    async with _arq_pool_lock[0]:
        if _arq_pool is not None and _arq_pool_loop is loop:
            return _arq_pool
        # Looked up at call time so tests can patch arq.create_pool. The
        # worker settings import stays local: importing life_graph.workers at
        # module level would make `import life_graph.runtime` load the worker
        # package (tests/unit/test_runtime_module.py).
        from arq import create_pool

        from life_graph.workers import job_codec
        from life_graph.workers.settings import parse_redis_settings

        _arq_pool = await create_pool(
            parse_redis_settings(),
            job_serializer=job_codec.dumps,
            job_deserializer=job_codec.loads,
        )
        _arq_pool_loop = loop
        return _arq_pool


async def close_arq_pool() -> None:
    """Close the shared arq pool (API shutdown). Safe to call when none exists."""
    global _arq_pool, _arq_pool_loop
    pool, _arq_pool, _arq_pool_loop = _arq_pool, None, None
    if pool is not None:
        try:
            await pool.close()
        except Exception:  # noqa: BLE001 - shutdown must carry on
            import logging

            logging.getLogger(__name__).warning("Closing the arq pool failed", exc_info=True)


class MultimodalUnavailableError(RuntimeError):
    """The file-storage client (the minio package) is not installed."""


_multimodal_service: MultiModalService | None = None


def get_multimodal_service() -> MultiModalService:
    """The MultiModalService singleton, built on first use.

    MultimodalUnavailableError without the minio package; the routes answer 503
    (api/multimodal.py, api/jarvis.py).
    """
    global _multimodal_service
    from life_graph.core.events import event_bus
    from life_graph.services.multimodal import MultiModalService
    from life_graph.storage.minio_client import MinIOStorage

    if _multimodal_service is None:
        try:
            minio = MinIOStorage()
        except ImportError as err:
            raise MultimodalUnavailableError(
                "MinIO client (minio package) is not installed"
            ) from err
        _multimodal_service = MultiModalService(
            minio=minio,
            event_bus=event_bus,
            pipeline=get_extraction_pipeline(),
        )
    return _multimodal_service
