#!/usr/bin/env python3
"""The quality gates' in-container driver (services/dev/quality/runner.py).

Runs inside ``docker/verifier-quality`` with the change mounted read-only at
``/work``, the touched files' base versions at ``/base``, the base's
architecture config at ``/lg-config`` and this folder at ``/lg-quality``.
Standard library only. ``probe.py <command> '<job json>'`` prints exactly one
JSON object on stdout; a tool that could not run is reported as
``{"error": ...}``, never as an empty result (the caller fails closed on it).

Commands:
  semgrep   our own rules (rules/) on the touched files, head and base sides
  lizard    per-function complexity and length of the touched files, both sides
  gitleaks  secrets in the touched files (head side; the caller keeps added lines)
  jscpd     clones involving the touched files, in the whole tree at head and base
  arch      import-linter / dependency-cruiser with the base's config, both sides
  osv       vulnerable dependencies and licences of /scan/head and /scan/base
            (the only command that runs with a network)
  snapshot  whole-tree metrics for the nightly quality trend (no diff)
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys

WORK, BASE, CONFIG, RULES = "/work", "/base", "/lg-config", "/lg-quality/rules"
SKIP_DIRS = {
    "node_modules", ".git", "dist", "build", ".venv", "venv", "env", "__pycache__",
    ".next", "coverage", ".mypy_cache", ".ruff_cache", ".pytest_cache", "baselines",
}  # fmt: skip
JSCPD_FORMATS = "python,javascript,typescript,tsx,jsx,kotlin,java,go"
TOOL_TIMEOUT = 240


class ToolError(Exception):
    pass


def run(
    argv: list[str], cwd: str = WORK, timeout: int = TOOL_TIMEOUT, env: dict | None = None
) -> tuple[int, str, str]:
    try:
        p = subprocess.run(
            argv, cwd=cwd, capture_output=True, text=True, timeout=timeout,
            env={**os.environ, **env} if env else None,
        )  # fmt: skip
    except subprocess.TimeoutExpired as e:
        raise ToolError(f"{argv[0]} timed out after {timeout}s") from e
    except OSError as e:
        raise ToolError(f"{argv[0]} could not start: {e}") from e
    return p.returncode, p.stdout, p.stderr[-1500:]


def existing(root: str, files: list[str]) -> list[str]:
    return [f for f in files if os.path.isfile(os.path.join(root, f))]


def fingerprint(root: str, path: str, start: int, end: int) -> str:
    """A hash of the finding's source text, whitespace-free: survives line shifts."""
    try:
        with open(os.path.join(root, path), encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()[start - 1 : end]
    except OSError:
        return ""
    text = "".join("".join(ln.split()) for ln in lines)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


# ── semgrep ───────────────────────────────────────────────


def _semgrep(root: str, targets: list[str]) -> list[dict]:
    if not targets:
        return []
    code, out, err = run(
        ["semgrep", "scan", "--config", RULES, "--json", "--metrics", "off",
         "--disable-version-check", "--quiet", "--timeout", "30", "--no-git-ignore",
         "--scan-unknown-extensions", *targets],
        cwd=root,
    )  # fmt: skip
    if code not in (0, 1):
        raise ToolError(f"semgrep exited {code}: {err}")
    data = json.loads(out or "{}")
    results = []
    for r in data.get("results") or []:
        start, end = r["start"]["line"], r["end"]["line"]
        results.append(
            {
                "rule": r["check_id"].rsplit(".", 1)[-1],
                "path": r["path"].removeprefix("./"),
                "line": start,
                "message": (r.get("extra") or {}).get("message", ""),
                "severity": (r.get("extra") or {}).get("severity", ""),
                "fp": fingerprint(root, r["path"], start, min(end, start + 5)),
            }
        )
    return results


def cmd_semgrep(job: dict) -> dict:
    files = job["files"]
    return {
        "head": _semgrep(WORK, existing(WORK, files)),
        "base": _semgrep(BASE, existing(BASE, files)),
    }


# ── lizard ────────────────────────────────────────────────


def _lizard(root: str, targets: list[str]) -> list[dict]:
    if not targets:
        return []
    code, out, err = run(["lizard", "--csv", "-t", "2", *targets], cwd=root)
    if code != 0 and not out:
        raise ToolError(f"lizard exited {code}: {err}")
    rows = []
    for row in csv.reader(io.StringIO(out)):
        if len(row) < 11 or not row[0].isdigit():
            continue
        rows.append(
            {
                "nloc": int(row[0]), "ccn": int(row[1]), "length": int(row[4]),
                "path": row[6].removeprefix("./"), "name": row[7], "line": int(row[9]),
            }
        )  # fmt: skip
    return rows


def _line_counts(root: str, files: list[str]) -> dict[str, int]:
    counts = {}
    for f in files:
        with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
            counts[f] = sum(1 for _ in fh)
    return counts


def cmd_lizard(job: dict) -> dict:
    files = job["files"]
    head, base = existing(WORK, files), existing(BASE, files)
    return {
        "head": _lizard(WORK, head),
        "base": _lizard(BASE, base),
        "head_lines": _line_counts(WORK, head),
        "base_lines": _line_counts(BASE, base),
    }


# ── gitleaks ──────────────────────────────────────────────


def cmd_gitleaks(job: dict) -> dict:
    scan = "/tmp/gitleaks-scan"
    for f in existing(WORK, job["files"]):
        os.makedirs(os.path.dirname(os.path.join(scan, f)), exist_ok=True)
        shutil.copyfile(os.path.join(WORK, f), os.path.join(scan, f))
    if not os.path.isdir(scan):
        return {"head": []}
    report = "/tmp/gitleaks.json"
    code, _out, err = run(
        ["gitleaks", "dir", scan, "--no-banner", "--redact", "--report-format", "json",
         "--report-path", report, "--exit-code", "0", "--log-level", "error"],
        cwd="/tmp",
    )  # fmt: skip
    if code != 0:
        raise ToolError(f"gitleaks exited {code}: {err}")
    with open(report, encoding="utf-8") as fh:
        data = json.load(fh) or []
    # Never the secret or the line: rule, file and line only.
    return {
        "head": [
            {
                "rule": d.get("RuleID"),
                "path": os.path.relpath(d.get("File", ""), scan),
                "line": d.get("StartLine"),
            }
            for d in data
        ]  # fmt: skip
    }


# ── jscpd ─────────────────────────────────────────────────


def _copy_tree(src: str, dst: str) -> None:
    def ignore(_d: str, names: list[str]) -> set[str]:
        return {n for n in names if n in SKIP_DIRS}

    shutil.copytree(src, dst, ignore=ignore, symlinks=True, dirs_exist_ok=True)


def base_tree(files: list[str]) -> str:
    """The whole tree as it was before the change: head, minus the touched files,
    plus their base versions (a file new in the change is simply absent)."""
    dst = "/tmp/base-tree"
    if os.path.isdir(dst):
        return dst
    _copy_tree(WORK, dst)
    for f in files:
        target = os.path.join(dst, f)
        if os.path.isfile(target):
            os.remove(target)
        if os.path.isfile(os.path.join(BASE, f)):
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(BASE, f), target)
    return dst


def _jscpd(root: str, out_dir: str, ignore: list[str]) -> dict:
    globs = ",".join(["**/" + d + "/**" for d in sorted(SKIP_DIRS)] + ignore)
    code, _out, err = run(
        ["jscpd", "--silent", "--min-lines", "6", "--min-tokens", "70", "--reporters", "json",
         "--output", out_dir, "--format", JSCPD_FORMATS, "--ignore", globs, "."],
        cwd=root,
    )  # fmt: skip
    path = os.path.join(out_dir, "jscpd-report.json")
    if not os.path.isfile(path):
        raise ToolError(f"jscpd wrote no report (exit {code}): {err}")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _clones(report: dict, touched: set[str] | None) -> list[dict]:
    out = []
    for d in report.get("duplicates") or []:
        a, b = d.get("firstFile") or {}, d.get("secondFile") or {}
        pa, pb = a.get("name", "").removeprefix("./"), b.get("name", "").removeprefix("./")
        if touched is not None and pa not in touched and pb not in touched:
            continue
        out.append(
            {"a": pa, "a_start": a.get("start"), "a_end": a.get("end"),
             "b": pb, "b_start": b.get("start"), "b_end": b.get("end"),
             "lines": d.get("lines") or 0}
        )  # fmt: skip
    return out


def cmd_jscpd(job: dict) -> dict:
    touched = set(job["files"])
    ignore = list(job.get("ignore") or [])
    head = _jscpd(WORK, "/tmp/jscpd-head", ignore)
    base = _jscpd(base_tree(job["files"]), "/tmp/jscpd-base", ignore)
    return {"head": _clones(head, touched), "base": _clones(base, touched)}


# ── architecture rules ────────────────────────────────────


def _import_linter(root: str, config: str) -> list[str]:
    # The packages are imported (statically, by grimp) from this side's tree only.
    code, out, err = run(
        ["lint-imports", "--config", config, "--no-cache"],
        cwd=root,
        env={"PYTHONPATH": f"{root}:{root}/src"},
    )
    if code not in (0, 1):
        raise ToolError(f"lint-imports exited {code}: {err or out[-800:]}")
    # Broken contracts list chains as "- a.b -> c.d (l.12)"; the line numbers drop out.
    lines = []
    contract = ""
    for raw in out.splitlines():
        s = raw.strip()
        if s and not s.startswith("-") and not s.startswith("(") and raw == raw.lstrip():
            contract = s
        if s.startswith("- ") and "->" in s:
            chain = s[2:].split(" (l.")[0]
            lines.append(f"{contract}: {chain}")
    return lines


def _depcruise(root: str, config: str, paths: list[str]) -> list[str]:
    targets = [p for p in paths if os.path.exists(os.path.join(root, p))]
    if not targets:
        return []
    code, out, err = run(
        ["depcruise", "--config", config, "--output-type", "json", "--no-progress", *targets],
        cwd=root,
    )
    if not out.strip():
        raise ToolError(f"depcruise exited {code}: {err}")
    data = json.loads(out)
    return [
        f"{v.get('rule', {}).get('name')}: {v.get('from')} -> {v.get('to')}"
        for v in (data.get("summary") or {}).get("violations") or []
    ]


def cmd_arch(job: dict) -> dict:
    kind, config = job["kind"], os.path.join(CONFIG, job["config"])
    if kind == "import-linter":
        return {
            "head": _import_linter(WORK, config),
            "base": _import_linter(base_tree(job["files"]), config),
        }
    paths = job.get("paths") or ["."]
    return {
        "head": _depcruise(WORK, config, paths),
        "base": _depcruise(base_tree(job["files"]), config, paths),
    }


# ── osv-scanner ───────────────────────────────────────────


def _osv(root: str, licences: list[str]) -> dict:
    if not os.path.isdir(root) or not os.listdir(root):
        return {"vulns": [], "licences": []}
    argv = ["osv-scanner", "scan", "source", "-r", "--format", "json", root]
    if licences:
        argv.insert(3, "--licenses=" + ",".join(licences))
    code, out, err = run(argv, cwd="/tmp")
    # 0 clean, 1 findings, 128 no packages found; anything else is the tool failing.
    if code == 128:
        return {"vulns": [], "licences": []}
    if code not in (0, 1):
        raise ToolError(f"osv-scanner exited {code}: {err}")
    data = json.loads(out or "{}")
    vulns, bad = [], []
    for res in data.get("results") or []:
        src = os.path.relpath((res.get("source") or {}).get("path", ""), root)
        for pkg in res.get("packages") or []:
            info = pkg.get("package") or {}
            name, version = info.get("name"), info.get("version")
            for v in pkg.get("vulnerabilities") or []:
                vulns.append({"package": name, "version": version, "id": v.get("id"),
                              "file": src})  # fmt: skip
            for lic in pkg.get("licenses_violations") or pkg.get("licenseViolations") or []:
                bad.append({"package": name, "version": version, "licence": lic, "file": src})
    return {"vulns": vulns, "licences": bad}


def cmd_osv(job: dict) -> dict:
    allow = list(job.get("licences") or [])
    return {"head": _osv("/scan/head", allow), "base": _osv("/scan/base", allow)}


# ── nightly snapshot ──────────────────────────────────────


def _code_files(root: str, suffixes: tuple[str, ...], exclude: list[str]) -> list[str]:
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            rel = os.path.relpath(os.path.join(dirpath, name), root)
            if name.endswith(suffixes) and not any(rel.startswith(x) for x in exclude):
                out.append(rel)
    return sorted(out)


def cmd_snapshot(job: dict) -> dict:
    suffixes = tuple(job["suffixes"])
    exclude = list(job.get("exclude") or [])
    files = _code_files(WORK, suffixes, exclude)
    out: dict = {"files": len(files), "errors": {}}
    steps = {
        "lizard": lambda: _lizard(WORK, files),
        "lines": lambda: _line_counts(WORK, files),
        "semgrep": lambda: _semgrep(WORK, files),
        "jscpd": lambda: _jscpd_stats(exclude),
        "gitleaks": lambda: cmd_gitleaks({"files": files})["head"],
    }
    if job.get("arch"):
        a = job["arch"]
        cfg = os.path.join(CONFIG, a["config"])
        if a["kind"] == "import-linter":
            steps["arch"] = lambda: _import_linter(WORK, cfg)
        else:
            steps["arch"] = lambda: _depcruise(WORK, cfg, a.get("paths") or ["."])
    for name, step in steps.items():
        try:
            out[name] = step()
        except (ToolError, ValueError, OSError) as e:
            out["errors"][name] = str(e)[:500]
    return out


def _jscpd_stats(exclude: list[str]) -> dict:
    report = _jscpd(WORK, "/tmp/jscpd-snap", [x.rstrip("/") + "/**" for x in exclude])
    total = (report.get("statistics") or {}).get("total") or {}
    return {
        "percentage": total.get("percentage"),
        "duplicated_lines": total.get("duplicatedLines"),
        "clones": total.get("clones"),
        "lines": total.get("lines"),
    }


COMMANDS = {
    "semgrep": cmd_semgrep,
    "lizard": cmd_lizard,
    "gitleaks": cmd_gitleaks,
    "jscpd": cmd_jscpd,
    "arch": cmd_arch,
    "osv": cmd_osv,
    "snapshot": cmd_snapshot,
}


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in COMMANDS:
        print(json.dumps({"error": f"usage: probe.py {{{','.join(COMMANDS)}}} '<job json>'"}))
        return 2
    try:
        result = COMMANDS[argv[1]](json.loads(argv[2]))
    except (ToolError, ValueError, OSError, KeyError) as e:
        print(json.dumps({"error": f"{type(e).__name__}: {e}"[:1500]}))
        return 0
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
