"""ARQ worker settings for Life Graph background tasks.

Run the worker with:
    arq life_graph.workers.settings.WorkerSettings

Or via the Dockerfile:
    CMD ["arq", "life_graph.workers.settings.WorkerSettings"]
"""

from __future__ import annotations

import logging

from arq import cron
from arq.connections import RedisSettings

from life_graph.config import settings
from life_graph.workers import job_codec
from life_graph.workers.live_events import subscribe_live_events, with_heartbeat

logger = logging.getLogger(__name__)


def parse_redis_settings() -> RedisSettings:
    """LIFE_GRAPH_REDIS_URL as ARQ RedisSettings, login and TLS (``rediss://``) included."""
    return RedisSettings.from_dsn(settings.redis_url)


def configure_worker_logging() -> None:
    """Give the worker the API's logging setup, with secrets masked (audit M22).

    The worker never called ``setup_logging``: the root logger had no handler,
    so warnings reached stderr through Python's last-resort handler, INFO was
    dropped, and nothing could mask the Telegram bot token the poller (which
    runs here) may log. Now the root logger gets the same stdout handler,
    format and level as the API, with :class:`SecretMaskFilter` on it.

    ``arq`` configures its own ``arq`` logger and handler before this runs.
    That handler keeps its format and gets the mask too; propagation is
    turned off so each arq line is printed once, not also by the root handler.
    Safe to call more than once.
    """
    from life_graph.core.logging import add_secret_mask, setup_logging

    setup_logging(format=settings.log_format, level=settings.log_level)
    arq_logger = logging.getLogger("arq")
    if arq_logger.handlers:
        arq_logger.propagate = False
        for handler in arq_logger.handlers:
            add_secret_mask(handler)


class WorkerSettings:
    """ARQ worker configuration.

    Defines available task functions and cron schedules.
    The worker runs as a separate process from the API server.
    """

    redis_settings = parse_redis_settings()
    job_serializer = staticmethod(job_codec.dumps)
    job_deserializer = staticmethod(job_codec.loads)

    @staticmethod
    async def on_startup(ctx: dict) -> None:
        """Wire event-bus subscribers that must run in this worker process.

        Scheduled advisory tasks run in THIS worker process; the findings
        bridge must be subscribed here (worker-emitted events don't reach
        web subscribers). Guarded so a subscribe-time failure never crashes
        the whole worker process — ARQ's Worker.run() has no surrounding
        try/except around on_startup other than CancelledError.
        """
        try:
            configure_worker_logging()
        except Exception:
            logger.warning("Worker logging setup failed", exc_info=True)

        try:
            from life_graph.services.findings_bridge import findings_bridge_handler

            findings_bridge_handler.subscribe()
        except Exception:
            logger.warning("Findings bridge not available in worker", exc_info=True)

        # Scheduled persona turns run here: without the tools registered in
        # this process they ran with none. And each finished scheduled ask
        # becomes a notification (services/scheduled_asks.py).
        try:
            from life_graph.services.scheduled_asks import scheduled_ask_results
            from life_graph.tools.load import register_all

            logger.info("Worker agent tools: %d", len(register_all()))
            scheduled_ask_results.subscribe()
        except Exception:
            logger.warning("Agent tools not available in worker", exc_info=True)

        try:
            from life_graph.services.action_proposal_bridge import action_proposal_handler
            from life_graph.services.autonomous_approvals import autonomous_approval_producer

            action_proposal_handler.subscribe()
            autonomous_approval_producer.subscribe()
        except Exception:
            logger.warning("Autonomous action bridges not available in worker", exc_info=True)

        # Dev automation's tick runs here: its notices (a tripped breaker, the
        # morning digest) are delivered by a handler subscribed in this process.
        try:
            from life_graph.services.dev.automation.wiring import notice_handler

            notice_handler.subscribe()
        except Exception:
            logger.warning("Dev automation notices not available in worker", exc_info=True)

        # The daily brief cron runs in THIS process, so its BRIEF_COMPOSED
        # event is only heard by handlers subscribed here.
        try:
            from life_graph.services.notifications.telegram_delivery import (
                telegram_delivery_handler,
            )

            telegram_delivery_handler.subscribe()
        except Exception:
            logger.warning("Telegram brief delivery not available in worker", exc_info=True)

        # The Telegram poller keeps its lease and its getUpdates offset in Redis,
        # and nothing in this process had initialised the shared client — only
        # main.py's lifespan does, and that runs in the API process. Without this
        # the poller would still work but lose its offset on every restart,
        # replaying up to 24 hours of messages each time.
        try:
            from life_graph.storage.redis import init_redis

            await init_redis()
        except Exception:
            logger.warning("Redis not available in worker", exc_info=True)

        # Jobs, watchers and briefs run HERE: send their events to the API's
        # sockets, or every connected client sees an idle worker.
        subscribe_live_events()

        # The poller lives here rather than in the API process on purpose: the
        # API may run several workers behind a reloader, and each one would open
        # a competing getUpdates. Telegram gives each update to exactly one
        # caller, so competing pollers split a conversation rather than
        # duplicating it — a much quieter failure than an outage.
        try:
            from life_graph.integrations.telegram.poller import poller

            if await poller.start():
                logger.info("Telegram poller started")
        except Exception:
            logger.warning("Telegram poller failed to start", exc_info=True)

    @staticmethod
    async def on_shutdown(ctx: dict) -> None:
        """Release the Telegram lease so a replacement can lead immediately."""
        try:
            from life_graph.integrations.telegram.poller import poller

            await poller.stop()
        except Exception:
            logger.warning("Telegram poller shutdown failed", exc_info=True)

    # Import task functions lazily to avoid circular imports
    functions = [
        # Job 1, free LLM offers (also scheduled below).
        "life_graph.workers.llm_offers.run_llm_catalog_diff",
        "life_graph.workers.llm_offers.run_llm_offer_news",
        "life_graph.workers.llm_offers.run_llm_offer_evals",
        # Job 10, tech watch (also scheduled below).
        "life_graph.workers.web_research.run_tech_watch",
        "life_graph.workers.web_research.run_tool_watch",
        "life_graph.workers.tasks.run_tenant_consolidation",
        "life_graph.workers.tasks.run_all_consolidations",
        "life_graph.workers.form_fill.run_all_form_fills",
        "life_graph.workers.tasks.run_tenant_merge_suggestions",
        "life_graph.workers.tasks.run_all_merge_suggestions",
        "life_graph.workers.cleanup.cleanup_memories_tenant",
        "life_graph.workers.cleanup.cleanup_memories_all",
        "life_graph.workers.decay.run_decay_sweep",
        "life_graph.workers.decay.run_all_decay_sweeps",
        "life_graph.workers.embeddings.generate_embeddings_batch",
        "life_graph.workers.reembed.reembed_all",
        "life_graph.integrations.webhook.deliver_webhook",
        "life_graph.workers.tasks.run_all_research",
        "life_graph.workers.tasks.run_nightly_self_heal",
        "life_graph.workers.tasks.run_watchers",
        "life_graph.workers.tasks.run_daily_digest",
        "life_graph.workers.tasks.decay_trust_scores",
        "life_graph.workers.tasks.check_approval_timeouts",
        "life_graph.workers.tasks.sync_dev_task_prs",
        "life_graph.workers.landing.land_fresh_merges",
        "life_graph.workers.tasks.run_skills_bench",
        "life_graph.workers.tasks.poll_pr_feedback",
        "life_graph.workers.tasks.run_nightly_dev_suggestions",
        "life_graph.workers.tasks.learn_project_task",
        "life_graph.workers.tasks.send_approval_escalations",
        "life_graph.workers.tasks.run_daily_brief",
        "life_graph.workers.tasks.run_assistant_daily",
        "life_graph.workers.tasks.failure_pattern_mining",
        "life_graph.workers.tasks.run_nightly_calibration",
        "life_graph.workers.tasks.sync_connectors",
        "life_graph.workers.tasks.purge_connector_items",
        "life_graph.workers.ingest_capture.ingest_capture_text",
        "life_graph.workers.distill.distill_conversation",
        "life_graph.workers.distill.distill_idle_conversations",
        "life_graph.workers.distill_transcript.distill_transcript",
        "life_graph.workers.dev_automation.tick_dev_automation",
        "life_graph.workers.tasks.tick_scheduled_jobs",
        "life_graph.workers.telegram.purge_telegram_pairing_codes",
        "life_graph.workers.capture_sweep.sweep_stuck_captures",
        "life_graph.workers.runtime_health.check_runtime_health",
        "life_graph.workers.model_health.check_resident_model",
        "life_graph.workers.product_health.check_live_products",
        "life_graph.workers.sandbox_images.check_sandbox_images",
        "life_graph.workers.quality.run_quality_trends",
        "life_graph.workers.quality.tick_quality_audits",
        "life_graph.workers.morning_report.send_morning_reports",
        "life_graph.workers.review_lessons.draft_review_lessons",
        "life_graph.workers.episodes.write_daily_episodes",
        "life_graph.workers.claude_code_sessions.close_claude_code_sessions",
        "life_graph.workers.due_notifications.write_due_notifications",
        "life_graph.workers.temporary_chats.purge_temporary_chats",
        "life_graph.workers.nudges.send_nudges",
        "life_graph.workers.memory_check.send_memory_check",
        "life_graph.workers.study_nudge.send_study_nudge",
        "life_graph.workers.watcher_queue.deliver_queued_watcher_notifications",
        "life_graph.workers.memory_map.enrich_memory_map",
        "life_graph.workers.memory_map.pick_still_true",
    ]

    cron_jobs = [
        # Important watcher events that were queued, gathered into one
        # notification held for the daily brief (workers/watcher_queue.py),
        # after that hour's run_watchers (:00) and before the brief.
        cron(
            "life_graph.workers.watcher_queue.deliver_queued_watcher_notifications",
            hour=(settings.brief_hour_utc - 1) % 24,
            minute=40,
            run_at_startup=False,
        ),
        # What the owner said they would do, at the right time (services/nudges.py).
        cron(
            "life_graph.workers.nudges.send_nudges",
            minute={12, 42},
            run_at_startup=False,
        ),
        # Keep or drop what Jarvis noted, just before the brief counts it
        # (services/memory/check.py).
        cron(
            "life_graph.workers.memory_check.send_memory_check",
            hour=(settings.brief_hour_utc - 1) % 24,
            minute=50,
            run_at_startup=False,
        ),
        # "N study cards due", once a day after study_nudge_hour (services/study_nudge.py).
        cron(
            "life_graph.workers.study_nudge.send_study_nudge",
            minute=7,
            run_at_startup=False,
        ),
        # Memory map: areas for new things, named links from new memories, local model
        # only (services/memory_map.py, docs/specs/memory-map.md).
        cron(
            "life_graph.workers.memory_map.enrich_memory_map",
            minute=33,
            run_at_startup=False,
        ),
        # "Still true?" questions, Sunday 07:00 IST (01:30 UTC), owner's choice 2026-12-10
        # (services/still_true.py).
        cron(
            "life_graph.workers.memory_map.pick_still_true",
            weekday=6,
            hour=1,
            minute=30,
            run_at_startup=False,
        ),
        # Temporary chats quiet for a day are deleted (services/temporary_chats.py).
        cron(
            "life_graph.workers.temporary_chats.purge_temporary_chats",
            minute=27,
            run_at_startup=False,
        ),
        # Yesterday's conversation summaries (services/episodes.py); idempotent.
        cron(
            "life_graph.workers.episodes.write_daily_episodes",
            minute=41,
            run_at_startup=False,
        ),
        # Bills, to-dos, expiring documents and timed reminders as phone
        # notifications (services/notifications/due.py); idempotent per item.
        cron(
            "life_graph.workers.due_notifications.write_due_notifications",
            minute={4, 19, 34, 49},
            run_at_startup=False,
        ),
        # Captures left "received" (written outside the API process, or whose
        # handler died) are processed here, at most 3 tries each.
        cron(
            "life_graph.workers.capture_sweep.sweep_stuck_captures",
            minute={7, 22, 37, 52},
            run_at_startup=False,
        ),
        # Dev-task runtime health: runner lock, stale leases, stuck queue,
        # failures, orphan containers, memory (services/dev/runtime_health.py).
        # In this process, not the dev-task worker's, so its death is noticed.
        cron(
            "life_graph.workers.runtime_health.check_runtime_health",
            minute={3, 13, 23, 33, 43, 53},
            run_at_startup=False,
        ),
        # The shared local model server answers? (services/dev/model_health.py)
        # Three failed checks in a row (about 10 minutes) alert the owner once.
        cron(
            "life_graph.workers.model_health.check_resident_model",
            minute=set(range(4, 60, 5)),
            run_at_startup=False,
        ),
        # Live products answer? Two failed checks in a row alert the owner once.
        cron(
            "life_graph.workers.product_health.check_live_products",
            minute=set(range(2, 60, 5)),
            run_at_startup=False,
        ),
        # Sandbox images present? (services/sandbox_images.py). At startup and
        # every 15 minutes; a missing one is rebuilt from its tag's commit, at
        # most once an hour per image -- a build can take minutes.
        cron(
            "life_graph.workers.sandbox_images.check_sandbox_images",
            minute={7, 22, 37, 52},
            run_at_startup=True,
            timeout=3600,
        ),
        # Quality layer 3 (services/dev/quality/trends.py): one whole-repo snapshot
        # per project, before the morning report reads what got worse.
        cron(
            "life_graph.workers.quality.run_quality_trends",
            hour=settings.quality_trends_hour_utc,
            minute=10,
            run_at_startup=False,
            timeout=7200,
        ),
        # Quality layer 4 (services/dev/quality/audit.py): collect finished weekly
        # audits; on the audit day, queue one per project (low priority).
        cron(
            "life_graph.workers.quality.tick_quality_audits",
            minute=17,
            run_at_startup=False,
            timeout=600,
        ),
        # The morning report (services/morning_report): due at
        # morning_report_time owner-local; checked every 5 minutes, once a day.
        cron(
            "life_graph.workers.morning_report.send_morning_reports",
            minute=set(range(1, 60, 5)),
            run_at_startup=False,
            timeout=300,
        ),
        # Review lessons (services/dev/review_lessons.py): repeated review
        # objections / owner rejections on a project become one draft task that
        # updates its AGENTS.md; it lands only by the owner's own approval.
        cron(
            "life_graph.workers.review_lessons.draft_review_lessons",
            hour=5,
            minute=10,
            run_at_startup=False,
            timeout=600,
        ),
        # Ended or idle Claude Code sessions are summarised and consolidated
        # (services/claude_code_sessions.py).
        cron(
            "life_graph.workers.claude_code_sessions.close_claude_code_sessions",
            minute={4, 14, 24, 34, 44, 54},
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.run_all_consolidations",
            hour=3,
            minute=0,
            run_at_startup=False,
        ),
        # After consolidation: memories without a form slot get one
        # (services/form_fill.py).
        cron(
            "life_graph.workers.form_fill.run_all_form_fills",
            hour=3,
            minute=20,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.run_all_merge_suggestions",
            hour=3,
            minute=45,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.decay.run_all_decay_sweeps",
            hour=4,
            minute=0,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.run_all_research",
            weekday=6,
            hour=2,
            minute=0,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.run_nightly_self_heal",
            hour=3,
            minute=30,
            run_at_startup=False,
            # A baseline plus N candidates, each an eval over the held-out
            # cases on the local model — well past the 10-minute default.
            timeout=2 * 60 * 60,
        ),
        # ── Watcher Framework (Era 6) ────────────────────
        cron(
            "life_graph.workers.tasks.run_watchers",
            hour={
                0,
                1,
                2,
                3,
                4,
                5,
                6,
                7,
                8,
                9,
                10,
                11,
                12,
                13,
                14,
                15,
                16,
                17,
                18,
                19,
                20,
                21,
                22,
                23,
            },
            minute=0,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.run_daily_digest",
            hour=8,
            minute=0,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.sync_dev_task_prs",
            minute={0, 15, 30, 45},
            run_at_startup=False,
        ),
        # Not on the quarter hours, when the sync above runs the same retry.
        cron(
            "life_graph.workers.landing.land_fresh_merges",
            minute=set(range(60)) - {0, 15, 30, 45},
            run_at_startup=False,
        ),
        # The skills benchmark (services/skills/bench.py): grade, decide, queue one run.
        cron(
            "life_graph.workers.tasks.run_skills_bench",
            minute={7, 22, 37, 52},
            run_at_startup=False,
        ),
        # ── Phase 4b: PR feedback loop (off unless driver_pr_feedback_enabled) ──
        cron(
            "life_graph.workers.tasks.poll_pr_feedback",
            minute=set(range(2, 60, 5)),
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.run_nightly_dev_suggestions",
            hour=21,
            minute=0,
            run_at_startup=False,
        ),
        # ── Autonomous AI (Era 8) ────────────────────────
        cron(
            "life_graph.workers.tasks.decay_trust_scores",
            hour=5,
            minute=0,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.check_approval_timeouts",
            hour={
                0,
                1,
                2,
                3,
                4,
                5,
                6,
                7,
                8,
                9,
                10,
                11,
                12,
                13,
                14,
                15,
                16,
                17,
                18,
                19,
                20,
                21,
                22,
                23,
            },
            minute={0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55},
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.send_approval_escalations",
            hour={
                0,
                1,
                2,
                3,
                4,
                5,
                6,
                7,
                8,
                9,
                10,
                11,
                12,
                13,
                14,
                15,
                16,
                17,
                18,
                19,
                20,
                21,
                22,
                23,
            },
            minute={0, 30},
            run_at_startup=False,
        ),
        # ── Capture Spine: Daily Brief (Phase G) ─────────
        cron(
            "life_graph.workers.tasks.run_daily_brief",
            hour=settings.brief_hour_utc,
            minute=0,
            run_at_startup=False,
        ),
        # ── Assistant reminders: an hour before the brief, so they are held for it ──
        cron(
            "life_graph.workers.tasks.run_assistant_daily",
            hour=(settings.brief_hour_utc - 1) % 24,
            minute=30,
            run_at_startup=False,
        ),
        # ── Judgment Engine: nightly recalibration ──
        cron(
            "life_graph.workers.tasks.run_nightly_calibration",
            hour=4,
            minute=15,
            run_at_startup=False,
        ),
        # ── Connectors: sync due accounts every 5 min; nightly retention ──
        cron(
            "life_graph.workers.tasks.sync_connectors",
            minute=set(range(0, 60, 5)),
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.tasks.purge_connector_items",
            hour=4,
            minute=40,
            run_at_startup=False,
        ),
        # ── Judgment Engine: Monthly Failure-Pattern Mining (Phase H) ──
        cron(
            "life_graph.workers.tasks.failure_pattern_mining",
            day=1,
            hour=2,
            minute=30,
            run_at_startup=False,
        ),
        # ── Chat distillation: idle sweep every 15 min ──
        cron(
            "life_graph.workers.distill.distill_idle_conversations",
            minute={0, 15, 30, 45},
            run_at_startup=False,
        ),
        # ── Dev automation (services/dev/automation): schedules, intake, digest ──
        cron(
            "life_graph.workers.dev_automation.tick_dev_automation",
            minute=set(range(60)),
            run_at_startup=False,
            timeout=600,
        ),
        # ── Ambient Advisory Roles: scheduler ticker, every minute ──
        cron(
            "life_graph.workers.tasks.tick_scheduled_jobs",
            minute=set(range(60)),
            run_at_startup=False,
        ),
        # ── Job 1, free LLM offers (services/llm/offers.py) ──
        cron(
            "life_graph.workers.llm_offers.run_llm_catalog_diff",
            hour=21,
            minute=30,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.llm_offers.run_llm_offer_news",
            hour={0, 6, 12, 18},
            minute=15,
            run_at_startup=False,
        ),
        cron(
            "life_graph.workers.llm_offers.run_llm_offer_evals",
            minute=45,
            run_at_startup=False,
            timeout=3600,  # one coding benchmark: six tasks, up to ~15 min each
        ),
        # ── Job 10, tech watch (services/web_research.py) ──
        cron(
            "life_graph.workers.web_research.run_tech_watch",
            hour=22,
            minute=0,
            run_at_startup=False,
            timeout=1800,  # two topics, a few reader calls each
        ),
        # Tool watch: GitHub facts of the v2 library's tools, Sunday night so the
        # changes are in Monday's brief (watchers/tool_watch_watcher.py).
        cron(
            "life_graph.workers.web_research.run_tool_watch",
            weekday=6,
            hour=21,
            minute=0,
            run_at_startup=False,
            timeout=1800,  # ~240 GitHub calls, four at a time
        ),
        # ── Telegram bridge: sweep expired pairing codes ──
        cron(
            "life_graph.workers.telegram.purge_telegram_pairing_codes",
            hour=4,
            minute=30,
            run_at_startup=False,
        ),
    ]
    if not settings.worker_cron_enabled:
        # A development copy beside the owner's daily one (config.worker_cron_enabled).
        cron_jobs = []
    # Each job says when it finished or failed (workers/live_events.py).
    cron_jobs = list(map(with_heartbeat, cron_jobs))

    # Worker config
    max_jobs = 5
    job_timeout = 600  # 10 minutes max per job
    retry_jobs = True
    max_tries = 3
