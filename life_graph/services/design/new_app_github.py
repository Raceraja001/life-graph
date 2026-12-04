"""Give a new app a private GitHub repository (services/design/new_app.py, step 7).

With ``design_new_app_github`` on (the default; "create app" is owner-only) the new
app gets, before its first commit, a CI workflow (design-kit/ci/ci.yml: npm ci,
``npm run check``, ``npm run build``; no secrets). After the commit:

1. ``gh repo create <owner>/<slug> --private`` — the visibility is a literal, never
   a setting or a request field: this code cannot make a public repository;
2. read the visibility back; anything but PRIVATE is reported and the repository is
   not used (no push, the app stays ``pr_mode: local``);
3. add ``origin`` as an HTTPS URL (gh's credential helper authenticates it; an SSH
   remote would depend on whichever key the host has) and push ``main``.

Any failure leaves a working local app: the result's note says what went wrong and
the project registers with ``pr_mode: local``. Only a pushed repository registers
with ``pr_mode: github`` and its ``git_url``.
"""

from __future__ import annotations

import logging
import os
import shutil
from dataclasses import dataclass
from pathlib import Path  # noqa: TC003 - used at runtime by write_ci / ci_template

from life_graph.config import settings
from life_graph.services.design import kit

logger = logging.getLogger(__name__)

CI_PATH = ".github/workflows/ci.yml"


@dataclass
class Repo:
    """The outcome: ``url`` when the app was pushed to a private repository, else ``note``."""

    url: str | None = None
    note: str = ""


def ci_template() -> Path:
    return kit.kit_dir() / "ci" / "ci.yml"


def wanted(override: bool | None) -> bool:
    """Whether to create a repository: the request's choice, else the setting."""
    return settings.design_new_app_github if override is None else bool(override)


def write_ci(dest: Path) -> None:
    """Copy the CI workflow into the app (before its first commit)."""
    target = dest / CI_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ci_template(), target)


def _env() -> dict[str, str]:
    # Never wait on a prompt inside the API worker.
    return {**os.environ, "GH_PROMPT_DISABLED": "1", "GIT_TERMINAL_PROMPT": "0"}


async def _owner(run) -> str:
    if settings.design_new_app_github_owner:
        return settings.design_new_app_github_owner
    code, out = await run([settings.driver_gh_bin, "api", "user", "-q", ".login"])
    if code != 0 or not out.strip():
        raise RuntimeError(f"gh is not signed in: {out.strip()[-200:]}")
    return out.strip().splitlines()[-1]


async def create_private_repo(dest: Path, slug: str, description: str, run) -> Repo:
    """Create ``<owner>/<slug>`` as a private repository and push ``main`` to it.

    *run* is ``async (argv) -> (exit code, output)`` running in *dest*.
    """
    gh = settings.driver_gh_bin
    if shutil.which(gh) is None:
        return Repo(note=f"no private GitHub repository: {gh!r} is not installed")
    try:
        owner = await _owner(run)
    except RuntimeError as exc:
        return Repo(note=f"no private GitHub repository: {exc}")
    full = f"{owner}/{slug}"
    code, out = await run(
        [gh, "repo", "create", full, "--private", "--description", description[:300]]
    )
    if code != 0:
        return Repo(note=f"no private GitHub repository: gh repo create {full} failed: "
                         f"{out.strip()[-300:]}")  # fmt: skip
    code, out = await run([gh, "repo", "view", full, "--json", "visibility", "-q", ".visibility"])
    visibility = out.strip().splitlines()[-1].upper() if code == 0 and out.strip() else "UNKNOWN"
    if visibility != "PRIVATE":
        return Repo(note=f"{full} was created but reads back as {visibility}, not PRIVATE: "
                         "nothing was pushed to it; check it on GitHub")  # fmt: skip
    url = f"https://github.com/{full}"
    for argv in (["git", "remote", "add", "origin", f"{url}.git"],
                 ["git", "push", "-q", "-u", "origin", "main"]):  # fmt: skip
        code, out = await run(argv)
        if code != 0:
            return Repo(note=f"private repository {url} created, but {' '.join(argv[:2])} "
                             f"failed: {out.strip()[-300:]}")  # fmt: skip
    return Repo(url=url)


async def publish(dest: Path, slug: str, description: str, run_in, notes: list[str]) -> str | None:
    """Create and push the repository; the URL, or None with a note added to *notes*.

    *run_in* is new_app._run: ``async (argv, cwd, timeout, env) -> (code, output)``.
    """

    async def run(argv: list[str]) -> tuple[int, str]:
        return await run_in(argv, dest, 120, _env())

    repo = await create_private_repo(dest, slug, description, run)
    if repo.note:
        notes.append(repo.note)
        logger.warning("new app %s: %s", dest, repo.note)
    return repo.url
