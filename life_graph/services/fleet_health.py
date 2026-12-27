"""Fleet health: a read-only look at every machine on the owner's tailnet.

Used by the ``fleet_health`` tool (tools/fleet_health.py), which ops holds.
Deterministic code only (CHARTER invariant 1): fixed commands, parsed here,
compared against fixed thresholds. Nothing here changes a machine; a fix is
proposed by ops through the command-propose contract and waits for approval.

Each host comes back in one of three states (CHARTER invariant 5):

* ``ok`` — checked, nothing over a threshold;
* ``alert`` — checked, at least one threshold crossed (see ``alerts``);
* ``unknown`` — could not check (offline, SSH needs an approval, timeout).
  This is not a pass.

Hosts:

* **this machine** (race-wsl): /proc/loadavg, /proc/meminfo (RAM and swap),
  the root disk, and the GPU through nvidia-smi.
* **the Windows host** (``fleet_windows_host``, race-home-pc): its RAM
  through powershell.exe, its GPU VRAM through nvidia-smi (WSL sees the
  host's GPU).
* **SSH hosts** (``fleet_ssh_hosts``, e.g. raja-lap): one fixed read-only
  command in batch mode with a short connect timeout.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import socket
from dataclasses import asdict, dataclass, field
from typing import Any

from life_graph.config import settings

# Thresholds. Percent of capacity, except load (per CPU core).
LOAD_PER_CORE_ALERT = 1.5
RAM_USED_ALERT_PCT = 90.0
SWAP_USED_ALERT_PCT = 50.0
VRAM_USED_ALERT_PCT = 95.0
DISK_USED_ALERT_PCT = 90.0

POWERSHELL = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"

# One fixed command for an SSH host: no part of it comes from a model.
SSH_PROBE = "cat /proc/loadavg; echo ---; nproc; echo ---; cat /proc/meminfo; echo ---; df -Pk /"


@dataclass
class HostHealth:
    name: str
    state: str  # ok | alert | unknown
    metrics: dict[str, Any] = field(default_factory=dict)
    alerts: list[str] = field(default_factory=list)
    error: str = ""

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


# ── Parsers (pure, unit-tested) ────────────────────────────


def parse_loadavg(text: str) -> float:
    """The 1-minute load from /proc/loadavg."""
    return float(text.split()[0])


def parse_meminfo(text: str) -> dict[str, float]:
    """RAM and swap use (percent, GiB) from /proc/meminfo."""
    kb: dict[str, int] = {}
    for line in text.splitlines():
        key, _, rest = line.partition(":")
        parts = rest.split()
        if parts and parts[0].isdigit():
            kb[key.strip()] = int(parts[0])
    total = kb.get("MemTotal", 0)
    avail = kb.get("MemAvailable", kb.get("MemFree", 0))
    swap_total = kb.get("SwapTotal", 0)
    swap_free = kb.get("SwapFree", 0)
    out: dict[str, float] = {}
    if total:
        out["ram_total_gb"] = round(total / 1048576, 1)
        out["ram_used_pct"] = round(100 * (total - avail) / total, 1)
    if swap_total:
        out["swap_used_pct"] = round(100 * (swap_total - swap_free) / swap_total, 1)
    return out


def parse_df(text: str) -> float:
    """Used percent of the last line of ``df -P``."""
    line = [ln for ln in text.strip().splitlines() if ln.strip()][-1]
    return float(line.split()[4].rstrip("%"))


def parse_nvidia_smi(text: str) -> dict[str, float]:
    """VRAM use from ``nvidia-smi --query-gpu=memory.used,memory.total
    --format=csv,noheader,nounits`` (first GPU)."""
    used, total = (float(x) for x in text.strip().splitlines()[0].split(",")[:2])
    return {
        "vram_used_gb": round(used / 1024, 1),
        "vram_total_gb": round(total / 1024, 1),
        "vram_used_pct": round(100 * used / total, 1) if total else 0.0,
    }


def parse_windows_memory(text: str) -> dict[str, float]:
    """RAM use from Win32_OperatingSystem as JSON (values in KB)."""
    data = json.loads(text)
    total = float(data["TotalVisibleMemorySize"])
    free = float(data["FreePhysicalMemory"])
    return {
        "ram_total_gb": round(total / 1048576, 1),
        "ram_used_pct": round(100 * (total - free) / total, 1) if total else 0.0,
    }


def parse_ssh_probe(text: str) -> dict[str, float]:
    """The SSH_PROBE output: load, cores, meminfo, df."""
    load_s, cores_s, mem_s, df_s = (s.strip() for s in text.split("---", 3))
    cores = int(cores_s) or 1
    return {
        "load_1m": parse_loadavg(load_s),
        "cpu_cores": cores,
        **parse_meminfo(mem_s),
        "disk_used_pct": parse_df(df_s),
    }


def alerts_for(metrics: dict[str, Any]) -> list[str]:
    """The thresholds *metrics* cross, in plain words."""
    out: list[str] = []
    cores = metrics.get("cpu_cores") or 1
    load = metrics.get("load_1m")
    if load is not None and load / cores >= LOAD_PER_CORE_ALERT:
        out.append(f"high load: {load:.1f} on {cores} cores")
    checks = (
        ("ram_used_pct", RAM_USED_ALERT_PCT, "RAM"),
        ("swap_used_pct", SWAP_USED_ALERT_PCT, "swap"),
        ("vram_used_pct", VRAM_USED_ALERT_PCT, "VRAM"),
        ("disk_used_pct", DISK_USED_ALERT_PCT, "disk"),
    )
    for key, limit, label in checks:
        value = metrics.get(key)
        if value is not None and value >= limit:
            out.append(f"{label} {value:.0f}% used (alert at {limit:.0f}%)")
    return out


def finish(name: str, metrics: dict[str, Any], error: str = "") -> HostHealth:
    """A host's result: unknown with no metrics, else ok/alert by threshold."""
    if not metrics:
        return HostHealth(name, "unknown", error=error or "no data")
    alerts = alerts_for(metrics)
    return HostHealth(name, "alert" if alerts else "ok", metrics, alerts, error)


def parse_ssh_hosts(raw: str) -> list[tuple[str, str]]:
    """``name=user@host,...`` as (name, target) pairs; a bare target names itself."""
    pairs: list[tuple[str, str]] = []
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        name, sep, target = item.partition("=")
        pairs.append((name.strip(), target.strip()) if sep else (item, item))
    return pairs


# ── Probes ────────────────────────────────────────────────


async def _run(argv: list[str], timeout: float) -> str:
    """stdout of *argv*; raises on timeout or a non-zero exit."""
    proc = await asyncio.create_subprocess_exec(
        *argv,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except TimeoutError:
        proc.kill()
        await proc.wait()
        raise TimeoutError(f"timed out after {timeout:g}s") from None
    if proc.returncode != 0:
        msg = err.decode("utf-8", "replace").strip().splitlines()
        raise RuntimeError(msg[-1] if msg else f"exit {proc.returncode}")
    return out.decode("utf-8", "replace")


async def _gpu(timeout: float) -> dict[str, float]:
    if not shutil.which("nvidia-smi"):
        return {}
    try:
        out = await _run(
            [
                "nvidia-smi",
                "--query-gpu=memory.used,memory.total",
                "--format=csv,noheader,nounits",
            ],
            timeout,
        )
        return parse_nvidia_smi(out)
    except Exception:  # best-effort: no GPU reading just leaves the VRAM fields out
        return {}


async def probe_local(timeout: float, *, gpu: bool = True) -> HostHealth:
    """This machine. *gpu* False when the Windows host reports the same GPU."""
    name = settings.fleet_local_name or socket.gethostname()
    metrics: dict[str, Any] = {}
    try:
        with open("/proc/loadavg", encoding="utf-8") as f:
            metrics["load_1m"] = parse_loadavg(f.read())
        metrics["cpu_cores"] = os.cpu_count() or 1
        with open("/proc/meminfo", encoding="utf-8") as f:
            metrics.update(parse_meminfo(f.read()))
        disk = shutil.disk_usage("/")
        metrics["disk_used_pct"] = round(100 * disk.used / disk.total, 1)
    except Exception as exc:
        return finish(name, metrics, f"error: {exc}")
    if gpu:
        metrics.update(await _gpu(timeout))
    return finish(name, metrics)


async def probe_windows(name: str, timeout: float) -> HostHealth:
    metrics: dict[str, Any] = {}
    error = ""
    if os.path.exists(POWERSHELL):
        try:
            out = await _run(
                [
                    POWERSHELL,
                    "-NoProfile",
                    "-Command",
                    "Get-CimInstance Win32_OperatingSystem | Select-Object "
                    "FreePhysicalMemory,TotalVisibleMemorySize | ConvertTo-Json -Compress",
                ],
                timeout,
            )
            metrics.update(parse_windows_memory(out))
        except Exception as exc:
            error = f"RAM: {exc}"
    else:
        error = "RAM: powershell.exe not reachable from here"
    metrics.update(await _gpu(timeout))
    return finish(name, metrics, error)


async def probe_ssh(name: str, target: str, timeout: float) -> HostHealth:
    connect = max(2, int(timeout / 2))
    argv = [
        "ssh",
        "-o",
        "BatchMode=yes",
        "-o",
        f"ConnectTimeout={connect}",
        "-o",
        "StrictHostKeyChecking=accept-new",
        target,
        SSH_PROBE,
    ]
    try:
        return finish(name, parse_ssh_probe(await _run(argv, timeout)))
    except Exception as exc:
        return HostHealth(name, "unknown", error=f"could not check: {exc}")


async def check_fleet() -> dict[str, Any]:
    """Every configured host, checked side by side. Never raises."""
    timeout = settings.fleet_probe_timeout_seconds
    # Under WSL the Windows host owns the GPU: report its VRAM there only.
    probes = [probe_local(timeout, gpu=not settings.fleet_windows_host)]
    if settings.fleet_windows_host:
        probes.append(probe_windows(settings.fleet_windows_host, timeout))
    for name, target in parse_ssh_hosts(settings.fleet_ssh_hosts):
        probes.append(probe_ssh(name, target, timeout))
    results = await asyncio.gather(*probes, return_exceptions=True)
    hosts = [
        r.as_dict()
        if isinstance(r, HostHealth)
        else HostHealth("?", "unknown", error=str(r)).as_dict()
        for r in results
    ]
    states = {h["state"] for h in hosts}
    overall = "alert" if "alert" in states else ("unknown" if "unknown" in states else "ok")
    return {"overall": overall, "hosts": hosts}
