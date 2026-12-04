"""Layer 1 verifiers: security patterns, complexity, duplication, size and
architecture rules, plus the gitleaks and osv-scanner layers of the existing
secrets and dependency checks (services/dev/verifiers.py registers them).

Rules every gate follows:

* only what the change introduces fails (:mod:`.ratchet`); existing debt is
  counted in the evidence, never a failure;
* findings are ``path:line: message`` lines under ``findings``, which the
  bounce hands back to the driver (verifiers.failure_text);
* fail closed: a tool that could not run makes the check inconclusive
  (``None``), never a pass -- except in ``report`` mode, where the gate does
  not gate and says it did not run;
* a change with no code file in it passes at once, with no container.
"""

from __future__ import annotations

import logging
import shutil
import tempfile
from pathlib import Path
from typing import Any

from life_graph.services.dev import sandbox
from life_graph.services.dev.quality import ratchet, runner
from life_graph.services.dev.quality.config import QualityConfig, from_registry
from life_graph.services.dev.quality.runner import QualityUnavailableError

logger = logging.getLogger(__name__)

Result = tuple[bool | None, dict[str, Any]]

HINTS = {
    "security_patterns_diff": "Fix each pattern the way its message says; never silence the "
    "rule. If a finding is a false positive, say so in your summary.",
    "complexity_ratchet": "Split the named functions (extract helpers, return early, use a "
    "lookup table) so none goes over the complexity limit or gets more complex than it was.",
    "duplication_ratchet": "Reuse the existing code the finding points at (import it, or "
    "extract a shared helper) instead of copying it.",
    "size_limits_diff": "Extract helpers or move code into a new sibling module; a file or "
    "function already over its limit may shrink but never grow.",
    "architecture_rules_diff": "Respect the project's layer rules: move the code or invert "
    "the dependency instead of importing across the boundary.",
}


def config(ctx: dict) -> QualityConfig:
    return from_registry(ctx.get("quality_gates"))


def _outcome(gate: str, cfg: QualityConfig, verdict: ratchet.Verdict, checked: int) -> Result:
    evidence: dict[str, Any] = {
        "checked_files": checked,
        "findings": ratchet.render(verdict.findings),
        "summary": verdict.summary,
    }
    if cfg.mode(gate) == "report":
        evidence["report_only"] = True
        return True, evidence
    if verdict.worse:
        evidence["hint"] = HINTS.get(gate, "")
    return not verdict.worse, evidence


def _unavailable(gate: str, cfg: QualityConfig, exc: Exception) -> Result:
    logger.warning("%s could not run: %s", gate, exc)
    evidence = {
        "error": f"{gate} could not run: {exc}"[:600],
        "hint": "The change was not checked. This is an environment problem, "
        "not a fault in the change.",
    }
    if cfg.mode(gate) == "report":
        return True, {**evidence, "report_only": True}
    return None, evidence


async def _with_base(
    gate: str, workdir: Path, ctx: dict, command: str, extra_job: dict | None = None
) -> tuple[QualityConfig, list[str], dict | None, Result | None]:
    """Shared front half: config, touched code files, the probe's head/base result.
    The last item is a finished Result when the gate is off, has nothing to do or failed."""
    cfg = config(ctx)
    if cfg.mode(gate) == "off":
        return cfg, [], None, (True, {"note": f"{gate} is off for this project"})
    change = runner.read_change(workdir)
    files = cfg.code_files(change.touched)
    if not files:
        return cfg, [], None, (True, {"note": "no changed code files"})
    files = files[: runner.MAX_FILES]
    try:
        with runner.BaseSnapshot(workdir, change, files) as base_dir:
            out = await runner.probe(
                command, {"files": files, **(extra_job or {})}, workdir, base_dir=base_dir
            )
    except QualityUnavailableError as exc:
        return cfg, files, None, _unavailable(gate, cfg, exc)
    return cfg, files, out, None


async def security_patterns_diff(workdir: Path, ctx: dict) -> Result:
    """Semgrep (our own rules, probe/rules/) on the touched files: no new pattern."""
    gate = "security_patterns_diff"
    cfg, files, out, done = await _with_base(gate, workdir, ctx, "semgrep")
    if done is not None:
        return done
    verdict = ratchet.security(out["head"], out["base"])
    return _outcome(gate, cfg, verdict, len(files))


async def complexity_ratchet(workdir: Path, ctx: dict) -> Result:
    """lizard: per touched file, the max and the over-limit total of per-function
    cyclomatic complexity may not rise beyond the base."""
    gate = "complexity_ratchet"
    cfg, files, out, done = await _with_base(gate, workdir, ctx, "lizard")
    if done is not None:
        return done
    verdict = ratchet.complexity(out["head"], out["base"], files, cfg.ccn_limit)
    return _outcome(gate, cfg, verdict, len(files))


async def size_limits_diff(workdir: Path, ctx: dict) -> Result:
    """Function and file length limits, for functions and files the change made or grew."""
    gate = "size_limits_diff"
    cfg, files, out, done = await _with_base(gate, workdir, ctx, "lizard")
    if done is not None:
        return done
    verdict = ratchet.size(
        out["head"], out["base"], out["head_lines"], out["base_lines"], files, cfg
    )
    return _outcome(gate, cfg, verdict, len(files))


async def duplication_ratchet(workdir: Path, ctx: dict) -> Result:
    """jscpd over the whole tree at head and base: the touched files' duplicated
    lines may not grow."""
    gate = "duplication_ratchet"
    cfg = config(ctx)
    ignore = [x.rstrip("/") + "/**" for x in cfg.exclude]
    cfg, files, out, done = await _with_base(gate, workdir, ctx, "jscpd", {"ignore": ignore})
    if done is not None:
        return done
    verdict = ratchet.duplication(out["head"], out["base"], files)
    return _outcome(gate, cfg, verdict, len(files))


_PY_ARCH = (".importlinter", "pyproject.toml", "setup.cfg")
_JS_ARCH = (".dependency-cruiser.cjs", ".dependency-cruiser.js", ".dependency-cruiser.json")
_JS_SUFFIXES = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
DEFAULT_ARCH_PATHS = ("src", "apps", "packages", "services", "lib")


def find_arch_config(read_base, files: list[str]) -> dict | None:
    """Which architecture tool and config apply, from the BASE commit's files
    (the agent cannot weaken a rule in the change it is judged by).
    *read_base(name)* returns the base file's text or None."""
    if any(f.endswith(".py") for f in files):
        for name in _PY_ARCH:
            text = read_base(name)
            if text and (name == ".importlinter" or "importlinter" in text):
                return {"kind": "import-linter", "config": name, "text": text}
    if any(f.endswith(_JS_SUFFIXES) for f in files):
        for name in _JS_ARCH:
            text = read_base(name)
            if text:
                return {"kind": "depcruise", "config": name, "text": text}
    return None


async def architecture_rules_diff(workdir: Path, ctx: dict) -> Result:
    """import-linter (Python) or dependency-cruiser (JS/TS) with the base's config:
    no new violation. Passes when the project has no architecture config."""
    gate = "architecture_rules_diff"
    cfg = config(ctx)
    if cfg.mode(gate) == "off":
        return True, {"note": f"{gate} is off for this project"}
    change = runner.read_change(workdir)
    files = cfg.code_files(change.touched)
    if not files:
        return True, {"note": "no changed code files"}

    def read_base(name: str) -> str | None:
        if change.base != "HEAD":
            return None
        try:
            return runner.git_diff_query(workdir, "show", f"HEAD:{name}")
        except runner.DiffUnavailableError:
            return None

    arch = find_arch_config(read_base, files)
    if arch is None:
        return True, {"note": "the project has no architecture config (import-linter or "
                      "dependency-cruiser) at its base commit"}  # fmt: skip
    config_dir = Path(tempfile.mkdtemp(prefix="lg-quality-cfg-"))
    try:
        (config_dir / arch["config"]).write_text(arch["text"], encoding="utf-8")
        job = {
            "files": files[: runner.MAX_FILES],
            "kind": arch["kind"],
            "config": arch["config"],
            "paths": list(cfg.architecture_paths or DEFAULT_ARCH_PATHS),
        }
        with runner.BaseSnapshot(workdir, change, files) as base_dir:
            out = await runner.probe("arch", job, workdir, base_dir=base_dir, config_dir=config_dir)
    except QualityUnavailableError as exc:
        return _unavailable(gate, cfg, exc)
    finally:
        shutil.rmtree(config_dir, ignore_errors=True)
    verdict = ratchet.architecture(out["head"], out["base"])
    result = _outcome(gate, cfg, verdict, len(files))
    result[1]["tool"] = arch["kind"]
    return result


# ── layers of existing checks ─────────────────────────────


async def gitleaks_layer(workdir: Path, ctx: dict) -> Result:
    """gitleaks on the changed files; only findings on added lines count.
    Used by ``no_secrets_in_diff``. Skipped (a pass with a note) when the
    verifier sandbox is off, where that check's own regex layer stands alone."""
    cfg = config(ctx)
    if cfg.mode("secrets_gitleaks") == "off" or not sandbox.enabled():
        return True, {"note": "gitleaks layer not run (off, or no verifier sandbox)"}
    change = runner.read_change(workdir)
    files = [f for f in change.touched if not cfg.excluded(f)][: runner.MAX_FILES]
    if not files:
        return True, {"note": "no changed files"}
    try:
        out = await runner.probe("gitleaks", {"files": files}, workdir)
    except QualityUnavailableError as exc:
        return _unavailable("secrets_gitleaks", cfg, exc)
    new = [
        {"file": f["path"], "line": f["line"], "message": f"looks like a secret ({f['rule']})"}
        for f in out["head"]
        if f.get("line") in change.added.get(f["path"], set())
    ]
    verdict = ratchet.Verdict(
        new, {"new": len(new), "on_unchanged_lines": len(out["head"]) - len(new)}
    )
    return _outcome("secrets_gitleaks", cfg, verdict, len(files))


#: Files osv-scanner reads; a change to any of them runs the dependency layer.
OSV_FILES = frozenset(
    {
        "package.json", "package-lock.json", "bun.lock", "yarn.lock", "pnpm-lock.yaml",
        "requirements.txt", "requirements-dev.txt", "uv.lock", "poetry.lock", "Pipfile.lock",
        "pdm.lock", "go.mod", "go.sum", "Cargo.lock", "gradle.lockfile", "pom.xml",
        "composer.lock", "Gemfile.lock",
    }
)  # fmt: skip
_LOCKFILES = OSV_FILES - {"package.json", "go.mod", "pom.xml"}


async def osv_layer(workdir: Path, ctx: dict) -> Result:
    """osv-scanner on the manifests the change touched (and the lockfiles beside
    them), at head and base: no new vulnerable package, no new licence outside
    the project's allow list. Used by ``no_vulnerable_deps_in_diff``."""
    cfg = config(ctx)
    if cfg.mode("deps_osv") == "off" or not sandbox.enabled():
        return True, {"note": "osv-scanner layer not run (off, or no verifier sandbox)"}
    change = runner.read_change(workdir)
    touched = [f for f in change.touched if Path(f).name in OSV_FILES and not cfg.excluded(f)]
    if not touched:
        return True, {"note": "no dependency manifest changed"}
    dirs = sorted({str(Path(f).parent) for f in touched})
    scan = Path(tempfile.mkdtemp(prefix="lg-quality-osv-"))
    try:
        for d in dirs:
            for name in sorted(_LOCKFILES | {"package.json"}):
                rel = name if d == "." else f"{d}/{name}"
                head_file = workdir / rel
                if head_file.is_file():
                    target = scan / "head" / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(head_file, target)
                if change.base == "HEAD":
                    try:
                        text = runner.git_diff_query(workdir, "show", f"HEAD:{rel}")
                    except runner.DiffUnavailableError:
                        continue
                    target = scan / "base" / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(text, encoding="utf-8")
        (scan / "head").mkdir(exist_ok=True)
        (scan / "base").mkdir(exist_ok=True)
        out = await runner.probe(
            "osv",
            {"licences": list(cfg.licences)},
            workdir,
            scan_dir=scan,
            network=True,
        )
    except QualityUnavailableError as exc:
        return _unavailable("deps_osv", cfg, exc)
    finally:
        shutil.rmtree(scan, ignore_errors=True)
    verdict = ratchet.dependencies(out["head"], out["base"])
    result = _outcome("deps_osv", cfg, verdict, len(touched))
    result[1]["touched"] = touched
    return result
