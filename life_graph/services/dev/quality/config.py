"""Per-project quality-gate settings: the registry's ``quality_gates`` key.

Read from the project registry (``scan_metadata.quality_gates``), never from
the worktree the agent controls. Every key is optional::

    {
      "modes": {"size_limits_diff": "report"},   # enforce (default) | report | off
      "ccn_limit": 15,                            # per-function cyclomatic complexity
      "function_lines": 100,                      # per-function length
      "file_lines": {".py": 800, ".ts": 400},     # per suffix; "test" key for tests
      "exclude": ["prototype/", "docs/"],         # path prefixes no gate looks at
      "licences": ["MIT", "Apache-2.0", ...],     # licences a new dependency may have
      "architecture_paths": ["apps", "services"]  # what dependency-cruiser scans
    }

``report`` runs the gate and attaches its findings, but never fails the change:
for a gate that is too noisy on a project to enforce yet.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fnmatch import fnmatch
from typing import Any

#: The Layer 1 gates this package registers (services/dev/verifiers.py).
GATES: tuple[str, ...] = (
    "security_patterns_diff",
    "complexity_ratchet",
    "duplication_ratchet",
    "size_limits_diff",
    "architecture_rules_diff",
)
#: Layers added to existing always-on checks; their mode is configured the same way.
LAYERS: tuple[str, ...] = ("secrets_gitleaks", "deps_osv")
MODES = ("enforce", "report", "off")

#: Languages the gates look at (lizard, semgrep and jscpd all read these).
CODE_SUFFIXES: tuple[str, ...] = (
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".kt", ".java", ".go",
)  # fmt: skip
DEFAULT_FILE_LINES: dict[str, int] = {
    ".py": 800, ".ts": 400, ".tsx": 400, ".js": 400, ".jsx": 400, ".mjs": 400,
    ".cjs": 400, ".kt": 600, ".java": 600, ".go": 600, "test": 600,
}  # fmt: skip
#: Permissive licences plus weak copyleft that a dependency (not copied code) may carry.
DEFAULT_LICENCES: tuple[str, ...] = (
    "MIT", "MIT-0", "BSD-2-Clause", "BSD-3-Clause", "0BSD", "ISC", "Apache-2.0",
    "Unlicense", "CC0-1.0", "Python-2.0", "PSF-2.0", "Zlib", "BlueOak-1.0.0",
    "MPL-2.0", "LGPL-2.1-or-later", "LGPL-3.0-or-later", "CC-BY-4.0", "BSL-1.0",
)  # fmt: skip
#: Never looked at: generated, vendored or fixture code.
ALWAYS_EXCLUDED: tuple[str, ...] = (
    "*/node_modules/*", "node_modules/*", "*.min.js", "*/dist/*", "dist/*", "*/vendor/*",
    "*/migrations/*", "alembic/versions/*", "*/__snapshots__/*", "*.d.ts",
)  # fmt: skip

_TEST_MARKERS = ("/tests/", "/test/", "/__tests__/", "/e2e/")


def is_test_path(path: str) -> bool:
    """Tests and fixtures: complexity/size still apply, security patterns do not."""
    p = "/" + path
    name = p.rsplit("/", 1)[-1]
    return (
        any(m in p for m in _TEST_MARKERS)
        or name.startswith("test_")
        or name.endswith(("_test.py", "conftest.py"))
        or ".test." in name
        or ".spec." in name
    )


@dataclass(frozen=True)
class QualityConfig:
    modes: dict[str, str] = field(default_factory=dict)
    ccn_limit: int = 15
    function_lines: int = 100
    file_lines: dict[str, int] = field(default_factory=lambda: dict(DEFAULT_FILE_LINES))
    exclude: tuple[str, ...] = ()
    licences: tuple[str, ...] = DEFAULT_LICENCES
    architecture_paths: tuple[str, ...] = ()

    def mode(self, gate: str) -> str:
        value = self.modes.get(gate, "enforce")
        return value if value in MODES else "enforce"

    def excluded(self, path: str) -> bool:
        return any(path.startswith(x) for x in self.exclude) or any(
            fnmatch(path, g) for g in ALWAYS_EXCLUDED
        )

    def code_files(self, paths: list[str]) -> list[str]:
        """The changed paths the gates judge: code, not excluded."""
        return sorted(p for p in paths if p.endswith(CODE_SUFFIXES) and not self.excluded(p))

    def file_limit(self, path: str) -> int | None:
        if is_test_path(path) and "test" in self.file_lines:
            return self.file_lines["test"]
        suffix = "." + path.rsplit(".", 1)[-1] if "." in path else ""
        return self.file_lines.get(suffix)


def _int(value: Any, default: int, lo: int, hi: int) -> int:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return default
    return min(max(n, lo), hi)


def from_registry(raw: Any) -> QualityConfig:
    """The project's settings; anything malformed falls back to the default."""
    if not isinstance(raw, dict):
        return QualityConfig()
    modes = {
        k: v
        for k, v in (raw.get("modes") or {}).items()
        if isinstance(k, str) and v in MODES and (k in GATES or k in LAYERS)
    }
    file_lines = dict(DEFAULT_FILE_LINES)
    for k, v in (raw.get("file_lines") or {}).items():
        if isinstance(k, str):
            file_lines[k] = _int(v, file_lines.get(k, 400), 50, 100_000)
    licences = raw.get("licences")
    return QualityConfig(
        modes=modes,
        ccn_limit=_int(raw.get("ccn_limit"), 15, 3, 200),
        function_lines=_int(raw.get("function_lines"), 100, 10, 5000),
        file_lines=file_lines,
        exclude=tuple(str(x) for x in raw.get("exclude") or [] if isinstance(x, str)),
        licences=tuple(str(x) for x in licences)
        if isinstance(licences, list) and licences
        else DEFAULT_LICENCES,
        architecture_paths=tuple(
            str(x) for x in raw.get("architecture_paths") or [] if isinstance(x, str)
        ),
    )


def validate(raw: Any) -> dict[str, Any]:
    """For the registry API: a clean copy, or ValueError naming the problem."""
    if not isinstance(raw, dict):
        raise ValueError("quality_gates must be an object")
    known = {
        "modes", "ccn_limit", "function_lines", "file_lines", "exclude", "licences",
        "architecture_paths",
    }  # fmt: skip
    unknown = sorted(set(raw) - known)
    if unknown:
        raise ValueError(f"quality_gates: unknown keys {unknown}")
    for gate, mode in (raw.get("modes") or {}).items():
        if gate not in GATES and gate not in LAYERS:
            raise ValueError(f"quality_gates.modes: unknown gate {gate!r}")
        if mode not in MODES:
            raise ValueError(f"quality_gates.modes.{gate}: one of {MODES}")
    return dict(raw)
