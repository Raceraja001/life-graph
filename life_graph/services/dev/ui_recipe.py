"""A project's UI recipe: how to start it and which pages to render.

Read from the project registry (``scan_metadata["ui_recipe"]``), never from
the worktree, which the agent controls. The ``ui_geometry`` verifier
(services/dev/ui_geometry.py) renders the recipe's routes; a project without
one gets "UI not checked" on the approval of a change that touches UI files
(race-app docs/research/2026-12-01-ui-design-capability, wave 1 item 2).

Shape (every key but ``dev_command``, ``base_url`` and ``routes`` optional)::

    {
      "dev_command": "bun run --cwd apps/web preview -- --port 4199",
      "base_url": "http://127.0.0.1:4199",
      "wait_for": ".orca-shell",               # the app has rendered
      "routes": [                              # pages and states to render
        {"name": "home", "path": "/?demo=1"},
        {"name": "settings", "path": "/?demo=1",
         "steps": [{"click": "role=button[name='Settings']"}],
         "files": ["apps/web/src/components/settings/**"]},
      ],
      "auth": {                                # the auth fixture
        "local_storage": {"theme": "{scheme}"},
        "cookies": [{"name": "session", "value": "fixture"}],
      },
      "ui_paths": ["apps/web/src/**"],         # what counts as a UI file
      "allow": [".marquee"],                   # selectors exempt from geometry checks
      "settle_ms": 500,
      "timeout": 600,
    }

``base_url`` must be plain http on the container's loopback: the check runs
with no network, so the dev server is the only thing the page can reach.
Auth fixture values are stored in the registry in clear, so they must be
fixtures (a demo session, a colour mode), never real credentials.
``{scheme}`` in a value is replaced by the colour scheme being rendered.
"""

from __future__ import annotations

from fnmatch import fnmatch
from typing import Any
from urllib.parse import urlsplit

#: Changed files with these suffixes are UI files when the recipe names no ui_paths.
UI_SUFFIXES = (
    ".tsx",
    ".jsx",
    ".vue",
    ".svelte",
    ".astro",
    ".css",
    ".scss",
    ".sass",
    ".less",
    ".html",
)
MAX_ROUTES = 10
MAX_STEPS = 10
#: Routes rendered for screenshots (before/after, phone width).
MAX_SHOT_ROUTES = 3
_STEP_KEYS = frozenset({"click", "wait_for", "press", "fill", "value", "wait"})
_LOOPBACK = frozenset({"127.0.0.1", "localhost", "[::1]", "::1"})


class RecipeError(ValueError):
    """The registry's ui_recipe is malformed; the message says what is wrong."""


def _text(value: Any, field: str, limit: int, *, required: bool = False) -> str | None:
    if value is None or value == "":
        if required:
            raise RecipeError(f"ui_recipe.{field} is required")
        return None
    if not isinstance(value, str) or len(value) > limit or "\x00" in value:
        raise RecipeError(f"ui_recipe.{field} must be text of at most {limit} characters")
    return value


def _str_list(value: Any, field: str, limit: int = 30) -> list[str]:
    if value in (None, ""):
        return []
    if not isinstance(value, list) or len(value) > limit:
        raise RecipeError(f"ui_recipe.{field} must be a list of at most {limit} strings")
    return [_text(v, field, 300, required=True) or "" for v in value]


def _steps(value: Any, where: str) -> list[dict[str, Any]]:
    if value in (None, ""):
        return []
    if not isinstance(value, list) or len(value) > MAX_STEPS:
        raise RecipeError(f"{where}.steps must be a list of at most {MAX_STEPS} steps")
    out = []
    for step in value:
        if not isinstance(step, dict) or not step or set(step) - _STEP_KEYS:
            raise RecipeError(f"{where}.steps: each step is one of {sorted(_STEP_KEYS)}")
        clean: dict[str, Any] = {}
        for key, val in step.items():
            if key == "wait":
                if not isinstance(val, int | float) or not 0 <= val <= 5000:
                    raise RecipeError(f"{where}.steps: wait is 0-5000 ms")
                clean[key] = int(val)
            else:
                clean[key] = _text(val, f"{where}.steps.{key}", 300, required=True)
        out.append(clean)
    return out


def _auth(value: Any) -> dict[str, Any]:
    if value in (None, ""):
        return {"local_storage": {}, "cookies": []}
    if not isinstance(value, dict) or set(value) - {"local_storage", "cookies"}:
        raise RecipeError("ui_recipe.auth has only local_storage and cookies")
    storage = value.get("local_storage") or {}
    if not isinstance(storage, dict) or len(storage) > 20:
        raise RecipeError("ui_recipe.auth.local_storage must map at most 20 keys to text")
    clean_storage = {
        str(_text(k, "auth.local_storage key", 200, required=True)): _text(
            v, "auth.local_storage value", 2000
        )
        or ""
        for k, v in storage.items()
    }
    cookies = value.get("cookies") or []
    if not isinstance(cookies, list) or len(cookies) > 10:
        raise RecipeError("ui_recipe.auth.cookies must be a list of at most 10 cookies")
    clean_cookies = []
    for c in cookies:
        if not isinstance(c, dict) or set(c) - {"name", "value"}:
            raise RecipeError("ui_recipe.auth.cookies: each is {name, value}")
        clean_cookies.append(
            {
                "name": _text(c.get("name"), "auth.cookies.name", 200, required=True),
                "value": _text(c.get("value"), "auth.cookies.value", 2000) or "",
            }
        )
    return {"local_storage": clean_storage, "cookies": clean_cookies}


def validate(raw: Any) -> dict[str, Any] | None:
    """The recipe, checked and normalised; None when the project has none.

    Raises:
        RecipeError: it is set but malformed (the registry API refuses it; a
            verifier reading a bad stored one reports the check unverified).
    """
    if raw in (None, "", {}):
        return None
    if not isinstance(raw, dict):
        raise RecipeError("ui_recipe must be an object")
    known = {
        "dev_command",
        "base_url",
        "wait_for",
        "routes",
        "auth",
        "ui_paths",
        "allow",
        "settle_ms",
        "timeout",
        "quality",
    }
    extra = set(raw) - known
    if extra:
        raise RecipeError(f"ui_recipe has unknown keys: {', '.join(sorted(extra))}")
    base_url = _text(raw.get("base_url"), "base_url", 200, required=True) or ""
    parts = urlsplit(base_url)
    if parts.scheme != "http" or parts.hostname not in _LOOPBACK or not parts.port:
        raise RecipeError(
            "ui_recipe.base_url must be http://127.0.0.1:<port> (the check has no network)"
        )
    routes_raw = raw.get("routes")
    if not isinstance(routes_raw, list) or not 1 <= len(routes_raw) <= MAX_ROUTES:
        raise RecipeError(f"ui_recipe.routes must list 1-{MAX_ROUTES} routes")
    routes, names = [], set()
    for i, r in enumerate(routes_raw):
        if not isinstance(r, dict):
            raise RecipeError(f"ui_recipe.routes[{i}] must be an object")
        extra = set(r) - {"name", "path", "steps", "wait_for", "files"}
        if extra:
            raise RecipeError(f"ui_recipe.routes[{i}] has unknown keys: {', '.join(sorted(extra))}")
        name = _text(r.get("name"), f"routes[{i}].name", 60, required=True) or ""
        if name in names:
            raise RecipeError(f"ui_recipe.routes: the name {name!r} is used twice")
        names.add(name)
        path = _text(r.get("path"), f"routes[{i}].path", 500) or "/"
        if not path.startswith("/"):
            raise RecipeError(f"ui_recipe.routes[{i}].path must start with /")
        routes.append(
            {
                "name": name,
                "path": path,
                "steps": _steps(r.get("steps"), f"ui_recipe.routes[{i}]"),
                "wait_for": _text(r.get("wait_for"), f"routes[{i}].wait_for", 300),
                "files": _str_list(r.get("files"), f"routes[{i}].files"),
            }
        )
    settle = raw.get("settle_ms", 500)
    timeout = raw.get("timeout", 0)
    if not isinstance(settle, int) or not 0 <= settle <= 5000:
        raise RecipeError("ui_recipe.settle_ms is 0-5000")
    if not isinstance(timeout, int) or not (timeout == 0 or 60 <= timeout <= 3600):
        raise RecipeError("ui_recipe.timeout is 60-3600 seconds")
    return {
        "dev_command": _text(raw.get("dev_command"), "dev_command", 1000, required=True),
        "base_url": base_url.rstrip("/"),
        "port": parts.port,
        "wait_for": _text(raw.get("wait_for"), "wait_for", 300),
        "routes": routes,
        "auth": _auth(raw.get("auth")),
        "ui_paths": _str_list(raw.get("ui_paths"), "ui_paths"),
        "allow": _str_list(raw.get("allow"), "allow"),
        "settle_ms": settle,
        "timeout": timeout,
        "quality": _quality(raw.get("quality")),
    }


_QUALITY_MODES = ("enforce", "report", "off")


def _quality(raw: Any) -> dict[str, Any] | None:
    """``ui_recipe.quality``: the design-quality rules' modes for this project
    (ui_check/quality.py). ``{"default": mode, "rules": {rule id: mode}, "tokens_json":
    path, "kit": bool}``, every key optional; a mode is enforce, report or off. ``kit``
    (written by the in-run stage, quality.staged) says the project is a design-kit app."""
    if raw in (None, {}):
        return None
    if not isinstance(raw, dict):
        raise RecipeError("ui_recipe.quality must be an object")
    extra = set(raw) - {"default", "rules", "tokens_json", "kit"}
    if extra:
        raise RecipeError(f"ui_recipe.quality has unknown keys: {', '.join(sorted(extra))}")
    default = raw.get("default")
    if default is not None and default not in _QUALITY_MODES:
        raise RecipeError("ui_recipe.quality.default is enforce, report or off")
    rules = {} if raw.get("rules") is None else raw.get("rules")
    if not isinstance(rules, dict) or len(rules) > 100:
        raise RecipeError("ui_recipe.quality.rules must map rule ids to modes")
    for rule, mode in rules.items():
        if not isinstance(rule, str) or not rule or len(rule) > 60 or mode not in _QUALITY_MODES:
            raise RecipeError(f"ui_recipe.quality.rules[{rule!r}] must be enforce, report or off")
    tokens = _text(raw.get("tokens_json"), "quality.tokens_json", 300)
    if tokens and (tokens.startswith("/") or ".." in tokens.split("/")):
        raise RecipeError("ui_recipe.quality.tokens_json must be a path inside the project")
    out: dict[str, Any] = {"default": default, "rules": dict(rules), "tokens_json": tokens}
    if "kit" in raw:
        if not isinstance(raw["kit"], bool):
            raise RecipeError("ui_recipe.quality.kit must be true or false")
        out["kit"] = raw["kit"]
    return out


def _matches(path: str, globs: list[str]) -> bool:
    return any(fnmatch(path, g) or fnmatch(path, g.rstrip("/*") + "/*") for g in globs)


def ui_files(files: list[str], recipe: dict[str, Any] | None = None) -> list[str]:
    """The changed *files* that are UI: under the recipe's ``ui_paths`` when it
    names any, else by suffix (components, styles, templates)."""
    paths = (recipe or {}).get("ui_paths") or []
    out = []
    for f in files:
        rel = f.replace("\\", "/")
        if paths:
            if _matches(rel, paths) and not _is_test(rel):
                out.append(rel)
        elif rel.lower().endswith(UI_SUFFIXES) and not _is_test(rel):
            out.append(rel)
    return out


def _is_test(rel: str) -> bool:
    name = rel.rsplit("/", 1)[-1].lower()
    return (
        ".test." in name
        or ".spec." in name
        or ".stories." in name
        or "/__tests__/" in f"/{rel}"
        or rel.startswith(("e2e/", "tests/", "test/"))
    )


def affected_routes(recipe: dict[str, Any], changed_ui: list[str]) -> list[dict[str, Any]]:
    """The routes a change can affect: those whose ``files`` globs match a
    changed UI file, plus every route that names no files. When nothing
    matches at all, every route (a change nobody mapped is rendered everywhere)."""
    routes = recipe["routes"]
    hit = [r for r in routes if r["files"] and any(_matches(f, r["files"]) for f in changed_ui)]
    general = [r for r in routes if not r["files"]]
    chosen = hit + general
    return chosen or list(routes)


def safe_recipe(raw: Any) -> tuple[dict[str, Any] | None, str | None]:
    """``(recipe, None)``, ``(None, None)`` without one, ``(None, error)`` when malformed."""
    try:
        return validate(raw), None
    except RecipeError as exc:
        return None, str(exc)


UI_CHECKED = "checked"
UI_NOT_CHECKED = "not_checked"
UI_UNVERIFIED = "unverified"


def ui_review(
    files: list[str],
    checks: list[str] | None,
    unverifiable: list[str] | None,
    raw_recipe: Any,
) -> dict[str, Any] | None:
    """What a change's approval says about its UI: None when it touches no UI file.

    ``status`` is ``checked`` (ui_geometry ran and passed), ``unverified`` (it
    could not run) or ``not_checked`` (the project has no ui_recipe, so nothing
    rendered the pages). ``line`` is the sentence for the approval's detail.
    """
    recipe, error = safe_recipe(raw_recipe)
    changed = ui_files(files, recipe)
    if not changed:
        return None
    count = f"{len(changed)} UI file{'s' if len(changed) != 1 else ''} changed"
    if "ui_geometry" in (unverifiable or []):
        return {
            "status": UI_UNVERIFIED,
            "ui_files": changed[:10],
            "line": f"UI unverified: the UI check could not run ({count}). "
            "Look at the pages yourself before approving.",
        }
    if "ui_geometry" in (checks or []):
        return {
            "status": UI_CHECKED,
            "ui_files": changed[:10],
            "line": f"UI checked ({count}): rendered at 390px and 1440px, dark and light, "
            "with no new layout or accessibility problems. Before/after phone screenshots "
            "are attached.",
        }
    why = f"its ui_recipe is invalid ({error})" if error else "this project has no ui_recipe"
    return {
        "status": UI_NOT_CHECKED,
        "ui_files": changed[:10],
        "line": f"UI not checked: {why}, so nothing rendered these pages ({count}).",
    }
