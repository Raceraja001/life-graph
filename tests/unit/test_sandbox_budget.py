"""The verifier resource cap (services/dev/sandbox_budget.py, 2026-12-01).

Load reached 33 on a 16-core host and prod /health stopped answering while two
tasks verified at once: every check of a chain started together, each check
container could take 4 CPUs, and pytest-xdist's ``-n auto`` saw all 16 cores.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from life_graph.config import settings
from life_graph.services.dev import sandbox, sandbox_budget
from life_graph.services.dev.verifiers import HEAVY_CHECKS, VerifierChain


@pytest.fixture
def budget(monkeypatch, tmp_path):
    monkeypatch.setattr(sandbox_budget, "host_cpus", lambda: 16)
    monkeypatch.setattr(settings, "verifier_cpu_budget", 0.0)
    monkeypatch.setattr(settings, "verifier_max_parallel", 2)
    monkeypatch.setattr(settings, "verifier_sandbox_cpus", "4")
    monkeypatch.setattr(settings, "verifier_sandbox_cpu_shares", 256)
    monkeypatch.setattr(settings, "verifier_sandbox_cache_dir", str(tmp_path / "envs"))
    monkeypatch.setattr(sandbox_budget, "SLOT_POLL_SECONDS", 0.01)


def test_budget_defaults_to_half_the_host(budget):
    assert sandbox_budget.cpu_budget() == 8.0
    assert sandbox_budget.container_cpus() == "4"


def test_container_share_never_exceeds_the_budget(budget, monkeypatch):
    monkeypatch.setattr(sandbox_budget, "host_cpus", lambda: 4)
    # half of 4 cores = 2, over 2 slots = 1 CPU each, though the setting says 4
    assert sandbox_budget.container_cpus() == "1"
    monkeypatch.setattr(settings, "verifier_max_parallel", 3)
    assert sandbox_budget.container_cpus() == "0.67"


def test_explicit_budget_and_ceiling(budget, monkeypatch):
    monkeypatch.setattr(settings, "verifier_cpu_budget", 12.0)
    assert sandbox_budget.container_cpus() == "4"  # 12 / 2 = 6, capped by the setting's 4
    assert sandbox_budget.container_cpus("2.5") == "2.5"
    monkeypatch.setattr(settings, "verifier_cpu_budget", 64.0)
    assert sandbox_budget.cpu_budget() == 16.0  # never more than the host has


def test_xdist_workers_follow_the_container(budget):
    assert sandbox_budget.xdist_env("4") == ["-e", "PYTEST_XDIST_AUTO_NUM_WORKERS=4"]
    assert sandbox_budget.xdist_workers("0.67") == 1
    assert sandbox_budget.xdist_workers("bogus") == 1


def test_limits_carry_the_cap_and_the_weight(budget, monkeypatch):
    monkeypatch.setattr(sandbox_budget, "host_cpus", lambda: 4)
    argv = sandbox._limits(memory="4g", cpus="4")
    assert argv[argv.index("--cpus") + 1] == "1"
    assert argv[argv.index("--cpu-shares") + 1] == "256"


async def test_slots_limit_concurrent_check_containers(budget):
    running = 0
    peak = 0

    async def check(i: int) -> None:
        nonlocal running, peak
        async with sandbox_budget.verify_slot(f"c{i}"):
            running += 1
            peak = max(peak, running)
            await asyncio.sleep(0.05)
            running -= 1

    await asyncio.gather(*(check(i) for i in range(6)))
    assert peak == 2


async def test_a_slot_is_free_again_after_an_error(budget, monkeypatch):
    monkeypatch.setattr(settings, "verifier_max_parallel", 1)
    with pytest.raises(RuntimeError):
        async with sandbox_budget.verify_slot():
            raise RuntimeError("boom")
    async with asyncio.timeout(1):
        async with sandbox_budget.verify_slot() as slot:
            assert slot == 0


async def test_foreground_docker_run_waits_for_a_slot(budget, monkeypatch):
    monkeypatch.setattr(settings, "verifier_max_parallel", 1)
    calls: list[str] = []

    async def fake_now(argv, timeout, container, env, on_stdout_line):
        calls.append(argv[1])
        return sandbox.SandboxResult(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(sandbox, "_exec_now", fake_now)
    async with sandbox_budget.verify_slot():
        # The only slot is held: a check container waits, other docker calls do not.
        await sandbox._exec(["docker", "image", "inspect", "x"], timeout=5)
        await sandbox._exec(["docker", "run", "--detach", "img"], timeout=5)
        waiting = asyncio.create_task(sandbox._exec(["docker", "run", "--rm", "img"], timeout=5))
        await asyncio.sleep(0.05)
        assert not waiting.done()
    await asyncio.wait_for(waiting, 1)
    assert calls == ["image", "run", "run"]


async def test_heavy_checks_of_a_chain_never_overlap(tmp_path: Path):
    chain = VerifierChain()
    running: set[str] = set()
    overlaps: list[set[str]] = []
    light_started_during_heavy = False

    def make(name: str):
        async def verifier(workdir, ctx):
            nonlocal light_started_during_heavy
            if name in HEAVY_CHECKS:
                if running & HEAVY_CHECKS:
                    overlaps.append(set(running))
                running.add(name)
                await asyncio.sleep(0.03)
                running.discard(name)
            elif running & HEAVY_CHECKS:
                light_started_during_heavy = True
            return True, {}

        return verifier

    names = ["tests_pass", "tests_reliable", "lint_clean_diff", "tests_catch_mutants"]
    for name in names:
        chain.register(name, make(name))
    results = await chain.run_chain(names, tmp_path, {})
    assert [r.verifier for r in results] == names
    assert all(r.passed for r in results)
    assert overlaps == []
    # the cheap check still ran alongside, not after, the heavy ones
    assert light_started_during_heavy
