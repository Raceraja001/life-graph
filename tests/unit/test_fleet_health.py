"""services/fleet_health.py: parsers, thresholds and the three host states."""

from __future__ import annotations

import asyncio
import json

from life_graph.config import settings
from life_graph.services import fleet_health as fh
from life_graph.tools import fleet_health as tool

MEMINFO = """MemTotal:       16000000 kB
MemFree:         1000000 kB
MemAvailable:    4000000 kB
SwapTotal:       4000000 kB
SwapFree:        3000000 kB
"""
DF = """Filesystem 1024-blocks Used Available Capacity Mounted on
/dev/sdc 1000000 930000 70000 93% /
"""


def test_parsers() -> None:
    assert fh.parse_loadavg("2.50 1.0 0.5 1/200 300") == 2.5
    mem = fh.parse_meminfo(MEMINFO)
    assert mem["ram_used_pct"] == 75.0
    assert mem["swap_used_pct"] == 25.0
    assert fh.parse_df(DF) == 93.0
    gpu = fh.parse_nvidia_smi("13279, 16303\n")
    assert gpu["vram_used_pct"] == 81.5
    win = fh.parse_windows_memory(
        json.dumps({"FreePhysicalMemory": 2141592, "TotalVisibleMemorySize": 64360796})
    )
    assert win["ram_used_pct"] == 96.7
    probe = fh.parse_ssh_probe(f"0.4 0.3 0.2 1/9 9\n---\n8\n---\n{MEMINFO}---\n{DF}")
    assert probe["cpu_cores"] == 8 and probe["disk_used_pct"] == 93.0


def test_alerts_and_states() -> None:
    calm = {"load_1m": 1.0, "cpu_cores": 8, "ram_used_pct": 50.0, "disk_used_pct": 40.0}
    assert fh.finish("a", calm).state == "ok"
    hot = {
        "load_1m": 20.0,
        "cpu_cores": 8,
        "ram_used_pct": 96.0,
        "swap_used_pct": 80.0,
        "vram_used_pct": 99.0,
        "disk_used_pct": 95.0,
    }
    host = fh.finish("b", hot)
    assert host.state == "alert"
    joined = " ".join(host.alerts)
    for word in ("load", "RAM", "swap", "VRAM", "disk"):
        assert word in joined
    # No data is "could not check", never a pass.
    assert fh.finish("c", {}, "offline").state == "unknown"


def test_ssh_hosts_setting() -> None:
    assert fh.parse_ssh_hosts("raja-lap=u@100.1.2.3, box ,") == [
        ("raja-lap", "u@100.1.2.3"),
        ("box", "box"),
    ]


def test_probe_command_is_fixed_and_read_only() -> None:
    for word in ("rm ", "kill", "prune", "restart", ">", "sudo"):
        assert word not in fh.SSH_PROBE


def test_unreachable_ssh_host_is_unknown(monkeypatch) -> None:
    async def boom(argv, timeout):
        raise TimeoutError("timed out after 1s")

    monkeypatch.setattr(fh, "_run", boom)
    host = asyncio.run(fh.probe_ssh("raja-lap", "u@h", 1))
    assert host.state == "unknown"
    assert "could not check" in host.error
    # Batch mode: never wait on a password or a browser approval.


def test_ssh_uses_batch_mode(monkeypatch) -> None:
    seen: list[list[str]] = []

    async def fake(argv, timeout):
        seen.append(argv)
        return f"0.1 0 0 1/1 1\n---\n4\n---\n{MEMINFO}---\n{DF}"

    monkeypatch.setattr(fh, "_run", fake)
    host = asyncio.run(fh.probe_ssh("lap", "u@h", 4))
    assert "BatchMode=yes" in seen[0]
    assert host.state == "alert"  # disk at 93%


def test_check_fleet_overall(monkeypatch) -> None:
    async def local(timeout, gpu=True):
        return fh.finish("race-wsl", {"ram_used_pct": 10.0})

    async def ssh(name, target, timeout):
        return fh.HostHealth(name, "unknown", error="could not check")

    monkeypatch.setattr(fh, "probe_local", local)
    monkeypatch.setattr(fh, "probe_ssh", ssh)
    monkeypatch.setattr(settings, "fleet_windows_host", "")
    monkeypatch.setattr(settings, "fleet_ssh_hosts", "lap=u@h")
    out = asyncio.run(tool.fleet_health())
    assert out["overall"] == "unknown"
    assert [h["name"] for h in out["hosts"]] == ["race-wsl", "lap"]


def test_fleet_health_is_a_host_tool_and_ambient_read_only() -> None:
    from life_graph.kernel.ambient import AMBIENT_ACTION_READONLY_TOOLS
    from life_graph.kernel.personas import HOST_TOOLS

    assert "fleet_health" in HOST_TOOLS
    assert "fleet_health" in AMBIENT_ACTION_READONLY_TOOLS
