"""``ui-check``: the project's measured UI findings, inside the agent's run.

race-app docs/research/2026-12-02-ui-capability-r2, wave 1 item 3. The
``ui_geometry`` verifier measures a UI change only after the agent is done; a
finding then costs a whole bounce. This CLI gives the agent the same
measurements while it works, from the same pieces: the project's registry UI
recipe (its dev server and routes), ``check.cjs`` and :mod:`findings`.

It runs inside the claude_code task container (docker/claude-driver), where
the task runtime mounts, read-only at ``/lg-ui-check``: this file,
``findings.py``, ``ui_recipe.py``, ``check.cjs`` and ``recipe.json`` (the
registry's recipe, never the worktree's). Standard library only.

    ui-check                    the routes the worktree's changes touch
    ui-check inbox settings     the named routes
    ui-check --aria '.card'     + an ARIA snapshot (with boxes) of the first match
    ui-check --shot             + phone screenshots in .ui-check/ (open them with Read)

* **Dev server.** Started from the recipe on the first call and kept running;
  restarted when the worktree changed since it started (a build-and-preview
  recipe serves a stale build otherwise).
* **Known vs new.** Problems that were already on the commit the task started
  from are "known" (``findings.new_findings``), exactly as the verifier
  judges them. The base is rendered once per route from ``git archive HEAD``
  (or taken from a render made before any UI file changed) and cached.
* **Loopback only.** Its processes get no proxy variables; check.cjs starts
  Chromium with no proxy and resolver rules for localhost only, and a route
  guard aborts every request that is not to loopback. Refused hosts are
  printed.
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:  # run as a script with python -I: its own dir only
    sys.path.insert(0, str(HERE))

try:  # in the repository
    from life_graph.services.dev import ui_recipe
    from life_graph.services.dev.ui_check import findings, quality
except ImportError:  # in the container: the staged copies next to this file
    import findings  # type: ignore[no-redef]
    import quality  # type: ignore[no-redef]
    import ui_recipe  # type: ignore[no-redef]

WORK = Path(os.environ.get("UI_CHECK_WORK", "/work"))
STATE = Path(os.environ.get("UI_CHECK_STATE", "/tmp/ui-check"))
STAGE = Path(os.environ.get("UI_CHECK_STAGE", str(HERE)))
NODE = os.environ.get("UI_CHECK_NODE", "/usr/local/bin/node")
SHOT_DIR = ".ui-check"
SHOT_MARK = ".lg-ui-check"
WIDTHS = (390, 1440)
SCHEMES = ("dark", "light")
START_WAIT_S = 180
CHECK_TIMEOUT_S = 420
_PROXY_VARS = ("http_proxy", "https_proxy", "all_proxy", "no_proxy", "ftp_proxy")


def clean_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    """This process's environment without any proxy variable (either spelling)."""
    env = {k: v for k, v in os.environ.items() if k.lower() not in _PROXY_VARS}
    env.update(extra or {})
    return env


def _git(*args: str, cwd: Path | None = None) -> str:
    proc = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", *args],
        cwd=str(cwd or WORK),
        capture_output=True,
        text=True,
        timeout=120,
        env=clean_env(),
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {proc.stderr.strip()[-200:]}")
    return proc.stdout


def changed_files() -> list[str]:
    """Files the worktree changed against HEAD (tracked and new), shots excluded."""
    out = _git("status", "--porcelain=v1", "-z", "--untracked-files=all")
    files: list[str] = []
    parts = out.split("\0")
    i = 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        status, path = entry[:2], entry[3:]
        if status[0] in "RC":
            i += 1  # the rename's source path follows
        if not path.startswith(f"{SHOT_DIR}/"):
            files.append(path)
    return files


def fingerprint(files: list[str]) -> str:
    """What the worktree looks like now: the changed paths with their size and mtime."""
    h = hashlib.sha256()
    for rel in sorted(files):
        try:
            st = (WORK / rel).stat()
            h.update(f"{rel}\0{st.st_size}\0{st.st_mtime_ns}\0".encode())
        except OSError:
            h.update(f"{rel}\0gone\0".encode())
    return h.hexdigest()[:16]


# ── the dev server ─────────────────────────────────────────


def _port_open(port: int) -> bool:
    with contextlib.closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _server_state() -> dict[str, Any]:
    try:
        return json.loads((STATE / "server.json").read_text())
    except (OSError, ValueError):
        return {}


def stop_server() -> None:
    state = _server_state()
    pgid = state.get("pgid")
    if pgid:
        for sig, wait in ((signal.SIGTERM, 5.0), (signal.SIGKILL, 2.0)):
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(int(pgid), sig)
            deadline = time.monotonic() + wait
            while time.monotonic() < deadline:
                try:
                    os.killpg(int(pgid), 0)
                except (ProcessLookupError, PermissionError):
                    break
                time.sleep(0.1)
    with contextlib.suppress(OSError):
        (STATE / "server.json").unlink()


def start_server(recipe: dict[str, Any], tree: Path, label: str) -> None:
    """Start the recipe's dev command in *tree* (its own session: it outlives this call)."""
    port = int(recipe["port"])
    stop_server()
    for _ in range(50):
        if not _port_open(port):
            break
        time.sleep(0.1)
    if _port_open(port):
        raise RuntimeError(
            f"port {port} is already taken by something ui-check did not start; stop it first"
        )
    log = STATE / "app.log"
    script = (
        f"export PORT={port}\nmkdir -p /tmp/ui-home\n"
        f"cd {json.dumps(str(tree))} || exit 1\n({recipe['dev_command']})\n"
    )
    with log.open("wb") as fh:
        proc = subprocess.Popen(
            ["bash", "-c", script],
            cwd=str(tree),
            stdin=subprocess.DEVNULL,
            stdout=fh,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            env=clean_env({"PORT": str(port)}),
        )
    (STATE / "server.json").write_text(
        json.dumps({"pid": proc.pid, "pgid": proc.pid, "tree": label})
    )
    deadline = time.monotonic() + START_WAIT_S
    while time.monotonic() < deadline:
        if _port_open(port):
            return
        if proc.poll() is not None:
            break
        time.sleep(0.5)
    tail = log.read_text(errors="replace")[-1500:] if log.exists() else ""
    stop_server()
    raise RuntimeError(f"the dev server did not start ({label}):\n{tail}")


def ensure_head_server(recipe: dict[str, Any], files: list[str]) -> None:
    """The worktree's server, (re)started when the worktree changed since it started."""
    state = _server_state()
    want = f"head:{fingerprint(files)}"
    alive = state.get("pgid") and _alive(int(state["pgid"]))
    if alive and state.get("tree") == want and _port_open(int(recipe["port"])):
        return
    start_server(recipe, WORK, want)


def _alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except (ProcessLookupError, PermissionError):
        return False
    return True


# ── the base commit ───────────────────────────────────────


def _node_modules_dirs() -> list[str]:
    """The worktree's node_modules directories (the dependency mounts), relative."""
    out: list[str] = []
    for dirpath, dirnames, _ in os.walk(WORK):
        rel = Path(dirpath).relative_to(WORK)
        if len(rel.parts) > 4:
            dirnames[:] = []
            continue
        if "node_modules" in dirnames:
            out.append((rel / "node_modules").as_posix())
        dirnames[:] = [d for d in dirnames if d not in ("node_modules", ".git", SHOT_DIR)]
    return out


def base_tree() -> Path:
    """The commit the task started from, unpacked under STATE (once), with the
    worktree's dependency directories linked in."""
    tree = STATE / "base-tree"
    done = STATE / "base-tree.ok"
    if done.exists():
        return tree
    shutil.rmtree(tree, ignore_errors=True)
    tree.mkdir(parents=True)
    archive = subprocess.Popen(
        ["git", "-c", "core.fsmonitor=false", "archive", "HEAD"],
        cwd=str(WORK),
        stdout=subprocess.PIPE,
        env=clean_env(),
    )
    untar = subprocess.run(
        ["tar", "-x", "-C", str(tree)], stdin=archive.stdout, capture_output=True, timeout=300
    )
    archive.wait(timeout=300)
    if archive.returncode != 0 or untar.returncode != 0:
        raise RuntimeError(f"could not unpack the base commit: {untar.stderr.decode()[-200:]}")
    for rel in _node_modules_dirs():
        link = tree / rel
        if link.parent.is_dir() and not link.exists():
            link.symlink_to(WORK / rel)
    done.write_text("ok")
    return tree


def _base_cache() -> dict[str, Any]:
    try:
        return json.loads((STATE / "base.json").read_text())
    except (OSError, ValueError):
        return {}


def _save_base(cache: dict[str, Any]) -> None:
    (STATE / "base.json").write_text(json.dumps(cache))


# ── one render pass ───────────────────────────────────────


def build_plan(
    recipe: dict[str, Any],
    routes: list[dict[str, Any]],
    *,
    shots: bool = False,
    aria: str | None = None,
    design: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """The plan for check.cjs: the verifier's widths, schemes and checks."""
    return {
        "base_url": recipe["base_url"],
        "wait_for": recipe.get("wait_for"),
        "routes": [
            {"name": r["name"], "path": r["path"], "steps": r["steps"], "wait_for": r["wait_for"]}
            for r in routes
        ],
        "widths": list(WIDTHS),
        "schemes": list(SCHEMES),
        "local_storage": recipe["auth"]["local_storage"],
        "cookies": recipe["auth"]["cookies"],
        "allow": recipe.get("allow") or [],
        "settle_ms": recipe.get("settle_ms", 500),
        "shots": shots,
        "mode": "check",
        "quality": design or {"rules": [], "scale": {}},
        **({"aria": aria} if aria else {}),
    }


def run_check(plan: dict[str, Any]) -> dict[str, Any]:
    """Run check.cjs once against the server on loopback; its parsed result."""
    plan_file = STATE / "plan.json"
    plan_file.write_text(json.dumps(plan))
    env = clean_env(
        {
            "UI_CHECK_PLAN_FILE": str(plan_file),
            "NODE_PATH": os.environ.get("UI_CHECK_NODE_PATH", "/opt/ui-check/node_modules"),
            "PLAYWRIGHT_BROWSERS_PATH": os.environ.get(
                "PLAYWRIGHT_BROWSERS_PATH", "/ms-playwright"
            ),
        }
    )
    proc = subprocess.run(
        [NODE, str(STAGE / "check.cjs")],
        cwd=str(STATE),
        capture_output=True,
        text=True,
        timeout=CHECK_TIMEOUT_S,
        env=env,
    )
    result = findings.parse_result(proc.stdout)
    if result is None or not result.get("ok"):
        why = (result or {}).get("error") or (proc.stderr or proc.stdout).strip()[-800:]
        raise RuntimeError(f"the render produced no result: {why}")
    return result


def design_modes(recipe: dict[str, Any]) -> tuple[dict[str, str], dict[str, Any]]:
    """``(each design rule's mode, check.cjs's quality plan)``: the staged recipe's modes
    (ui_inrun resolved them), the kit's scale read from the worktree."""
    cfg = recipe.get("quality") or {}
    scale = quality.read_scale(WORK, cfg.get("tokens_json"))
    modes = quality.resolve(cfg, kit=False, scale=scale)
    return modes, quality.plan_part(modes, scale)


def _render_base(recipe: dict[str, Any], routes: list[dict[str, Any]]) -> None:
    """Render *routes* on the base commit into the cache (the head server is stopped)."""
    tree = base_tree()
    start_server(recipe, tree, "base")
    try:
        result = run_check(build_plan(recipe, routes, design=design_modes(recipe)[1]))
    finally:
        stop_server()
    cache = _base_cache()
    for r in routes:
        cache[r["name"]] = [f for f in findings.findings_of(result) if f.get("route") == r["name"]]
    _save_base(cache)


# ── output ────────────────────────────────────────────────


def _counts(items: list[dict[str, Any]]) -> str:
    c = findings.counts_by_check(items)
    return ", ".join(f"{findings.check_label(k)} {n}" for k, n in c.items())


def write_shots(result: dict[str, Any]) -> list[str]:
    """The phone screenshots as PNGs under .ui-check/ in the worktree (replaced each call)."""
    import base64

    folder = WORK / SHOT_DIR
    shutil.rmtree(folder, ignore_errors=True)
    out: list[str] = []
    for r in result.get("renders") or []:
        if not r.get("shot"):
            continue
        folder.mkdir(exist_ok=True)
        (folder / SHOT_MARK).write_text("written by ui-check; removed before review\n")
        name = f"{r['route']}-{r['width']}-{r['scheme']}.png"
        (folder / name).write_bytes(base64.b64decode(r["shot"]))
        out.append(f"{SHOT_DIR}/{name}")
    return out


def report(
    routes: list[str],
    introduced: list[dict[str, Any]],
    known: list[dict[str, Any]],
    *,
    compared: bool,
    blocked: list[str],
    shots: list[str],
    aria: list[tuple[str, str]],
    seconds: float,
    memory_peak: int | None = None,
    design_report: list[dict[str, Any]] | None = None,
) -> str:
    lines = [
        f"ui-check: {', '.join(routes)} at {' and '.join(f'{w}px' for w in WIDTHS)}, "
        f"{' and '.join(SCHEMES)} ({seconds:.0f}s"
        + (f", container memory peak {memory_peak / 2**30:.1f} GB" if memory_peak else "")
        + ")"
    ]
    if introduced:
        head = "New since the task started" if compared else "Findings"
        lines.append(f"{head} -- fix these ({len(introduced)}):")
        lines.append(findings.format_findings(introduced))
    else:
        lines.append(
            "No new layout or accessibility problems on these routes."
            if compared
            else "No layout or accessibility problems on these routes."
        )
    if design_report:
        lines.append(
            f"Design-quality notes, report-only for this project (fix them when it is cheap; "
            f"they do not block the change) ({len(design_report)}):"
        )
        lines.append(findings.format_findings(design_report, 15))
    if known:
        lines.append(
            f"Known before this task, not yours to fix unless the task asks ({len(known)}): "
            f"{_counts(known)}"
        )
    if blocked:
        lines.append(
            "The browser refused requests that were not to the dev server: "
            + ", ".join(sorted(set(blocked))[:10])
        )
    if shots:
        lines.append("Screenshots (open with Read; removed before review): " + ", ".join(shots))
    for label, text in aria:
        lines.append(f"ARIA snapshot ({label}):\n{text}")
    return "\n".join(lines)


def _log_call(entry: dict[str, Any]) -> None:
    with contextlib.suppress(OSError), (STATE / "calls.jsonl").open("a") as fh:
        fh.write(json.dumps(entry) + "\n")


def _memory_peak() -> int | None:
    """The container's peak memory so far (cgroup v2), in bytes."""
    for name in ("memory.peak", "memory.max_usage_in_bytes"):
        with contextlib.suppress(OSError, ValueError):
            return int(Path("/sys/fs/cgroup", name).read_text().strip())
    return None


# ── main ──────────────────────────────────────────────────


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="ui-check",
        description="Render this project's pages and print measured layout and "
        "accessibility findings (the same checks as the ui_geometry review).",
    )
    p.add_argument("routes", nargs="*", help="route names (default: the routes your changes touch)")
    p.add_argument(
        "--aria", metavar="SELECTOR", help="ARIA snapshot (with boxes) of the first match"
    )
    p.add_argument("--shot", action="store_true", help="phone screenshots into .ui-check/")
    p.add_argument("--list", action="store_true", help="list the routes and exit")
    # The claude CLI's Stop hook (drivers/claude_code.py), not for the agent.
    p.add_argument("--stop-gate", action="store_true", help=argparse.SUPPRESS)
    return p.parse_args(argv)


GATE_MESSAGE = (
    "Not finished yet: your change touches UI files ({files}) and `ui-check` has not "
    "checked it in its current state. Run `ui-check` now (Bash, 10-minute timeout), fix "
    "every finding it marks new, then finish and say in your summary what it reported."
)


def _checked_fingerprints() -> set[str]:
    out: set[str] = set()
    with contextlib.suppress(OSError):
        for line in (STATE / "calls.jsonl").read_text().splitlines():
            with contextlib.suppress(ValueError, AttributeError):
                fp = json.loads(line).get("fingerprint")
                if fp:
                    out.add(str(fp))
    return out


def stop_gate(recipe: dict[str, Any], hook_input: str) -> int:
    """The claude CLI's Stop hook: exit 2 (with the reason on stderr, which the CLI
    hands back to the agent) while the worktree's UI change has not been through
    ui-check in its current state; 0 otherwise. Asks once: a stop that a hook already
    sent back (``stop_hook_active``) is let through, so it can never loop."""
    try:
        data = json.loads(hook_input or "{}")
    except ValueError:
        data = {}
    if isinstance(data, dict) and data.get("stop_hook_active"):
        return 0
    try:
        files = changed_files()
    except (RuntimeError, OSError, subprocess.SubprocessError):
        return 0
    changed_ui = ui_recipe.ui_files(files, recipe)
    if not changed_ui or fingerprint(files) in _checked_fingerprints():
        return 0
    print(GATE_MESSAGE.format(files=", ".join(changed_ui[:3])), file=sys.stderr)
    return 2


def load_recipe() -> dict[str, Any]:
    raw = json.loads((STAGE / "recipe.json").read_text())
    recipe = ui_recipe.validate(raw)
    if recipe is None:
        raise RuntimeError("this project has no UI recipe")
    return recipe


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    started = time.monotonic()
    try:
        recipe = load_recipe()
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ui-check is not available here: {exc}")
        return 2
    if args.stop_gate:
        return stop_gate(recipe, sys.stdin.read())
    names = [r["name"] for r in recipe["routes"]]
    if args.list:
        print("Routes: " + ", ".join(names))
        return 0
    unknown = [n for n in args.routes if n not in names]
    if unknown:
        print(f"Unknown route(s): {', '.join(unknown)}. Routes: {', '.join(names)}")
        return 2
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            return _run(args, recipe, names, started)
        except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
            print(f"ui-check failed: {exc}")
            return 1


def _run(args: argparse.Namespace, recipe: dict[str, Any], names: list[str], started: float) -> int:
    files = changed_files()
    changed_ui = ui_recipe.ui_files(files, recipe)
    if args.routes:
        routes = [r for r in recipe["routes"] if r["name"] in args.routes]
    elif changed_ui:
        routes = ui_recipe.affected_routes(recipe, changed_ui)
    else:
        print(
            "No UI file changed yet, so no route is affected. Name routes to check them "
            f"now: ui-check {names[0]}  (routes: {', '.join(names)})"
        )
        return 0
    cache = _base_cache()
    # Nothing UI changed yet: this render is the base itself.
    pristine = not changed_ui
    missing = [r for r in routes if r["name"] not in cache]
    compared = True
    if missing and not pristine:
        try:
            _render_base(recipe, missing)
        except RuntimeError as exc:
            compared = False
            print(f"(the base commit could not be rendered, so nothing is marked known: {exc})")
        cache = _base_cache()
    ensure_head_server(recipe, files)
    modes, design = design_modes(recipe)
    result = run_check(build_plan(recipe, routes, shots=args.shot, aria=args.aria, design=design))
    after = findings.findings_of(result)
    if pristine:
        for r in routes:
            cache.setdefault(r["name"], [f for f in after if f.get("route") == r["name"]])
        _save_base(cache)
    before = [f for r in routes for f in cache.get(r["name"], [])] if compared else []
    introduced, known = findings.new_findings(after, before) if compared else (after, [])
    capped = quality.design_dropped(result)
    introduced, design_report = quality.split(introduced, modes, downgraded=capped)
    renders = result.get("renders") or []
    blocked = [h for r in renders for h in r.get("blocked") or []]
    shots = write_shots(result) if args.shot else []
    aria = [
        (f"{args.aria} on {r['route']} at {r['width']}px {r['scheme']}", str(r["aria"]))
        for r in renders
        if r.get("aria")
    ]
    seconds = time.monotonic() - started
    peak = _memory_peak()
    print(
        report(
            [r["name"] for r in routes],
            introduced,
            known,
            compared=compared,
            blocked=blocked,
            shots=shots,
            aria=aria,
            seconds=seconds,
            memory_peak=peak,
            design_report=design_report,
        )
    )
    _log_call(
        {
            "at": time.time(),
            "routes": [r["name"] for r in routes],
            "seconds": round(seconds, 1),
            "new": len(introduced),
            "design_report": len(design_report),
            "known": len(known),
            "blocked": len(blocked),
            "fingerprint": fingerprint(files),
            "memory_peak": peak,
        }
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
