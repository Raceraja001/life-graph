"""Live: a local Ollama coding model completes a real edit through LocalDriver.

qwen2.5-coder:14b writes most of its tool calls as text (task 1c75a735,
2026-12-01); the orchestrator now reads strict text calls back
(agents/text_tool_calls.py) and ``qwen2.5-coder-tools:14b``
(docker/ollama/) asks for proper ``<tool_call>`` blocks. This drives the real
driver, real tools and the real model on a throwaway git repo with one bug.

Opt in -- it loads a 9 GB model and takes a minute or two:

    LIFE_GRAPH_LIVE_OLLAMA_MODEL=ollama_chat/qwen2.5-coder-tools:14b \\
        uv run --extra dev pytest tests/unit/test_local_driver_ollama_live.py -s

Skipped without that variable, or when Ollama is not answering.
"""

from __future__ import annotations

import os
import subprocess
import uuid
from typing import TYPE_CHECKING

import httpx
import pytest

from life_graph.drivers.base import ContextPacket
from life_graph.drivers.local import LocalDriver
from life_graph.services.llm.resilient import only_models
from life_graph.tools.load import register_all

if TYPE_CHECKING:
    from pathlib import Path

MODEL = os.environ.get("LIFE_GRAPH_LIVE_OLLAMA_MODEL", "")
OLLAMA = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")

_STATS = '''"""Small statistics helpers."""


def median(values):
    """Middle value of a sequence of numbers."""
    ordered = sorted(values)
    mid = len(ordered) // 2
    return ordered[mid]
'''


def _ollama_has(model: str) -> bool:
    name = model.split("/", 1)[-1]
    try:
        tags = httpx.get(f"{OLLAMA}/api/tags", timeout=3).json()
    except (httpx.HTTPError, ValueError):
        return False
    return any(m.get("name") == name for m in tags.get("models", []))


pytestmark = pytest.mark.skipif(
    not MODEL or not _ollama_has(MODEL),
    reason="set LIFE_GRAPH_LIVE_OLLAMA_MODEL to a pulled ollama_chat/ model",
)


def _repo(root: Path) -> Path:
    (root / "src").mkdir(parents=True)
    (root / "src" / "stats.py").write_text(_STATS)
    for cmd in (
        ["git", "init", "-q"],
        ["git", "add", "-A"],
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init"],
    ):
        subprocess.run(cmd, cwd=root, check=True)
    return root


async def test_local_model_makes_a_real_edit(tmp_path):
    register_all()
    workdir = _repo(tmp_path / "repo")
    packet = ContextPacket(
        task_id=uuid.uuid4(),
        tenant_id="live-ollama",
        task_type="code",
        instruction=(
            "Fix the bug in src/stats.py: for an even number of values, median() "
            "must return the mean of the two middle values (median([1, 2, 3, 4]) "
            "== 2.5). Odd-length input keeps working as before."
        ),
        persona_system_prompt="You are a careful software engineer.",
        allowed_tools=["code_read", "code_search", "code_list", "code_edit"],
        persona_model=MODEL,
    )
    # Pinned to the one local model: a failure must not fail over to a cloud one.
    with only_models([MODEL]):
        result = await LocalDriver().dispatch(packet, workdir, timeout=600)

    meta = result.metadata or {}
    print(
        f"\nmodel={MODEL} success={result.success} tool_calls={meta.get('tool_calls')} "
        f"recovered={meta.get('recovered_tool_calls')} stop={meta.get('stop_reason')} "
        f"error={result.error}"
    )
    assert result.success, result.error
    assert meta.get("tool_calls", 0) > 0

    namespace: dict = {}
    exec((workdir / "src" / "stats.py").read_text(), namespace)  # noqa: S102 - our fixture
    assert namespace["median"]([1, 2, 3, 4]) == 2.5
    assert namespace["median"]([3, 1, 2]) == 2
