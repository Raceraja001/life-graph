"""Agent skills: the catalog, mounting into the sandbox, the benchmark.

One part of :class:`life_graph.config.Settings`; the fields are read as
``LIFE_GRAPH_<NAME>`` like every other setting. See services/skills/.
"""

from __future__ import annotations

from pydantic import BaseModel


class SkillSettings(BaseModel):
    """Agent skills: the catalog, mounting into the sandbox, the benchmark."""

    # The global off-switch: no skill is mounted into any agent run when off
    # (each skill also has its own, skill_catalog.mount_enabled).
    skills_mount_enabled: bool = True
    # A skill's files may total at most this many bytes; intake refuses more.
    skills_max_bytes: int = 20_000
    # The benchmark scheduler (services/skills/bench.py, every 15 minutes).
    skills_bench_enabled: bool = True
    # At most this many benchmark runs per arm (a skill or the baseline) per ISO week,
    # and in all per week. Outside the night shift's own budget.
    skills_bench_runs_per_skill_week: int = 8
    skills_bench_runs_week_cap: int = 40
    # The night shift, in UTC hours [start, end): no benchmark run is queued in it,
    # nor while a night-shift task is still open. Default 21:00-03:00 UTC
    # (nightly suggestions are queued at 21:00).
    skills_bench_night_start_hour: int = 21
    skills_bench_night_end_hour: int = 3
    # The project the suite runs against (a registered project's name).
    skills_bench_project: str = "race-app"
    # Each run's agent timeout (seconds).
    skills_bench_timeout_seconds: int = 1800
