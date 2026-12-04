"""New apps: the design-kit generator, the style gallery and app creation.

One part of :class:`life_graph.config.Settings`; the fields are read as
``LIFE_GRAPH_<NAME>`` like every other setting. See services/design/.
"""

from __future__ import annotations

from pydantic import BaseModel


class DesignSettings(BaseModel):
    """New apps: the design-kit generator, the style gallery and app creation."""

    # The design-kit Node package (design-kit/ in this repository when empty). Its
    # node_modules must be installed (npm ci --ignore-scripts) for kits to generate.
    design_kit_dir: str = ""
    # The Node binary that runs it.
    design_kit_node: str = "node"
    # Seconds one generate request may take (the first one also loads the libraries).
    design_kit_timeout: int = 120
    # Describe-a-style may ask the local resident model for a seed (JSON only, never
    # a cloud model); off, or when it fails, the rule-based reading is used.
    design_describe_llm: bool = True
    # Where "create app" puts a new app when the request names no path: a folder
    # inside tool_fs_roots. Empty = the first tool_fs_roots entry.
    design_new_app_root: str = ""
    # "Create app" (owner only) also gives the app a private GitHub repository with a CI
    # workflow, pushes it, and registers it with pr_mode github. Repositories are always
    # private; there is no setting for public. Off: the app stays local (pr_mode local).
    design_new_app_github: bool = True
    # The GitHub account or organisation for those repositories; empty = gh's signed-in user.
    design_new_app_github_owner: str = ""
