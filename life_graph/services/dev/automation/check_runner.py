"""Runs a scheduled job's success-check command in the verifier sandbox.

The command runs as ``sh -c <command>`` on the project's checkout, mounted
read-only, with no network, the verifier's limits and host-wide slots
(services/dev/sandbox.py, sandbox_budget.py). A Python project gets its cached
dependency env (the registry's ``sandbox_setup``, as the verifiers use it);
anything else runs in the plain verifier image. Without the docker sandbox the
check is inconclusive: a schedule's command never runs on the host.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from life_graph.services.dev import sandbox

logger = logging.getLogger(__name__)

OUTPUT_TAIL = 2000


class SandboxChecker:
    """:class:`~life_graph.services.dev.automation.ports.SuccessChecker` over the sandbox."""

    async def run(
        self, tenant_id: str, project: dict[str, Any], command: str, timeout: int
    ) -> tuple[bool | None, str]:
        if not sandbox.enabled():
            return None, "the success check needs the docker verifier sandbox"
        path = Path(str(project.get("path") or ""))
        if not path.is_dir():
            return None, f"the project checkout {path} is not on this machine"
        meta = project.get("scan_metadata") or {}
        try:
            venv = None
            if (meta.get("sandbox_toolchain") or "python") == "python" and meta.get(
                "sandbox_setup"
            ):
                venv = await sandbox.prepare_env(
                    path, meta.get("sandbox_setup"), allow=meta.get("sandbox_setup_allow")
                )
            res = await sandbox.run(["sh", "-c", command], path, venv=venv, timeout=timeout)
        except sandbox.SandboxUnavailableError as exc:
            return None, str(exc)
        output = f"{res.stdout}\n{res.stderr}".strip()[-OUTPUT_TAIL:]
        return res.returncode == 0, output
