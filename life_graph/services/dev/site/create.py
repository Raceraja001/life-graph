"""A new website's private repository and project (reuses services/design/new_app.py)."""

from __future__ import annotations

import asyncio
import re
import shutil
from pathlib import Path
from typing import Any

from life_graph.runtime import get_project_registry
from life_graph.services.design import new_app, new_app_github


def default_name(sentence: str) -> str:
    """ "A website for a school in ..." -> "Website for a school"."""
    words = re.findall(r"[\w'-]+", sentence)
    if words and words[0].lower() in ("a", "an", "the"):
        words = words[1:]
    return " ".join(words[:4]).capitalize()[:60] or "New website"


async def create(
    tenant_id: str, name: str, sentence: str, approved_by: str | None
) -> tuple[dict[str, Any], list[str]]:
    """``(project, notes)``. Raises :class:`new_app.NewAppError` with nothing left behind.

    No preview or release is switched on here: that stays the owner's setting.
    """
    slug = new_app.slugify(name)
    dest = Path(new_app.default_root()) / slug
    if dest.exists():
        raise new_app.NewAppError(f"{dest.name} already exists: give the site another name")
    notes: list[str] = []
    dest.mkdir()
    try:
        new_app.write_files(
            dest,
            {
                "README.md": f"# {name}\n\n{sentence}\n",
                ".gitignore": "node_modules/\n.env*\nlook/\n",
            },
        )
        await new_app._commit(dest, name)
    except Exception:
        await asyncio.to_thread(shutil.rmtree, dest, True)
        raise
    url = None
    if new_app_github.wanted(None):
        url = await new_app_github.publish(dest, slug, name, new_app._run, notes)
    fields = {
        "name": name, "path": str(dest), "description": sentence[:300], "base_branch": "main",
        "sandbox_toolchain": "node", "pr_mode": "github" if url else "local",
        **({"git_url": url} if url else {}),
    }  # fmt: skip
    try:
        project = await get_project_registry().register(tenant_id, fields, approved_by=approved_by)
    except ValueError as exc:
        raise new_app.NewAppError(f"the site's folder was made but not registered: {exc}") from exc
    return project, notes
