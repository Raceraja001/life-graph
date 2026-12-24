"""Which web changes no screen can show yet (docs/specs/hands-free-projects.md, AC-16)."""

from __future__ import annotations

import json
import subprocess
from types import SimpleNamespace

import pytest

from life_graph.config import settings
from life_graph.drivers.dispatcher import TaskDispatcher
from life_graph.services.dev.unseen_web import only_adds_unused

WEB = "apps/web/src"
PACKAGE = {
    "dependencies": {"react": "1"},
    "devDependencies": {"vite": "6", "@vitejs/plugin-react": "4"},
}
BASE = {
    "package.json": "{}",
    "apps/web/package.json": json.dumps(PACKAGE),
    f"{WEB}/main.tsx": 'import { a } from "./lib/a";\nconst V = lazy(() => import("./View"));\n',
    f"{WEB}/lib/a.ts": "export const a = 1;\n",
    f"{WEB}/lib/a.test.ts": "import {};\n",
    f"{WEB}/lib/Menu.tsx": "export const Menu = 1;\n",
    f"{WEB}/lib/parts/index.ts": "export const p = 1;\n",
    "apps/web/public/sw.js": "importScripts(name); const u = import.meta.url;\n",
    "scripts/list.ts": "readdirSync('.');\n",
}
MODULE = {f"{WEB}/lib/pet.ts": "export const pet = 1;\n"}


def _git(repo, *args):
    who = ["-c", "user.name=t", "-c", "user.email=t@t"]
    out = subprocess.run(["git", "-C", str(repo), *who, *args], check=True, capture_output=True)
    return out.stdout.decode().strip()


def _commit(repo, files):
    for name, text in files.items():
        path = repo / name
        if text is None:
            path.unlink()
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "x")
    return _git(repo, "rev-parse", "HEAD")


async def _ask(repo, change, base=None):
    _git(repo, "init", "-q")
    first = _commit(repo, {**BASE, **(base or {})})
    _git(repo, "update-ref", "refs/remotes/origin/main", first)
    return await only_adds_unused(str(repo), "main", _commit(repo, change))


@pytest.mark.parametrize(
    "extra",
    [
        {},
        {f"{WEB}/lib/pet.test.ts": "import {};\n"},
        {f"{WEB}/lib/a.test.ts": "import {};\n//\n"},
        {f"{WEB}/lib/petArt.ts": 'import { pet } from "./pet";\n'},
        {f"{WEB}/x.test.ts": "import {};\nconst u = new URL(href);\n"},
        {f"{WEB}/lib/pet.test.ts": '/// <reference types="bun" />\nimport {};\n'},
    ],
)
async def test_a_new_module_nothing_imports_is_not_seen(tmp_path, extra):
    assert await _ask(tmp_path, {**MODULE, **extra}) is True


@pytest.mark.parametrize(
    "change",
    [
        {f"{WEB}/lib/a.ts": "export const a = 2;\n"},  # an existing file
        {**MODULE, f"{WEB}/main.tsx": 'import "./lib/pet";\n'},  # it is used at once
        {**MODULE, "services/gateway/x.py": "x = 1\n"},
        {**MODULE, "README.md": "x\n"},
        {
            **MODULE,
            "apps/web/vite.config.ts": "export default {};\n",
        },  # found by its name
        {**MODULE, f"{WEB}/lib/a.test.ts": None},  # a deleted test
        {f"{WEB}/lib/Pet.tsx": "export const Pet = 1;\n"},
        {f"{WEB}/styles/pet.css": "a{}\n"},
        {f"{WEB}/x.config.ts": "export const x = 1;\n"},
        {**MODULE, "apps/web/public/x.test.js": "x\n"},  # copied into the built app as it is
        {**MODULE, "apps/web/public/x.test.ts": "import {};\n"},
        {**MODULE, f"{WEB}/lib/x_test.ts": "import {};\n", f"{WEB}/lib/x_test.tsx": "import {};\n"},
        {
            f"{WEB}/lib/pet.ts": "export const p = 1;\ndeclare global { interface Window { z: any } }\n"
        },
        {f"{WEB}/lib/pet.ts": "const p = 1;\n"},  # a script: its names are everyone's
        {**MODULE, f"{WEB}/lib/x.test.ts": '/// <reference types="x" />\nimport {};\n'},
        {f"{WEB}/lib/pet.ts": "/*\nexport const p = 1;\n*/\ninterface Window {\n  zz: any;\n}\n"},
        {f"{WEB}/lib/pet.ts": 'import("./a");\nvar anything: any;\n'},
        {f"{WEB}/lib/pet.ts": '/// <reference types="bun" />\nexport const p = 1;\n'},
        {f"{WEB}/node_modules/react.ts": "export const p = 1;\n"},
        {f"{WEB}/env.d.ts": "declare const x: 1;\n"},
        {f"{WEB}/pets/index.ts": "export const p = 1;\n"},
        {f"{WEB}/lib/pet.test.ts": "import {};\n"},  # no module at all
        {f"{WEB}/lib/menu.ts": "export const Menu = 2;\n"},  # would be found before Menu.tsx
        {f"{WEB}/lib/parts.ts": "export const p = 2;\n"},  # would be found before parts/index.ts
        {"tools/x.ts": "export const x = 1;\n"},  # not in a Vite app
    ],
)
async def test_everything_else_waits(tmp_path, change):
    assert await _ask(tmp_path, change) is False


@pytest.mark.parametrize(
    "code",
    [
        'const all = import.meta.glob("./lib/*.ts");',
        "const one = import(`./lib/${name}.ts`);",
        "const one = import(name);",
        "const one = import(/* @vite-ignore */ name);",
        "const one = import(\n  name\n);",
        'const all = require.context("./lib");',
        "const one = import (name);",
        "const one = import/**/(`./lib/${name}.ts`);",
        "const one = import\n(`./lib/${name}.ts`);",
        'import { helper } from "./lib/a.test";',
        'const one = import("./lib/" + name + ".ts");',
        "const files = readdirSync(dir);",
        "const w = new Worker(new URL(`./lib/${n}.ts`, import.meta.url));",
    ],
)
async def test_an_app_that_loads_files_it_does_not_name_waits(tmp_path, code):
    assert await _ask(tmp_path, MODULE, {f"{WEB}/load.ts": f"{code}\n"}) is False


@pytest.mark.parametrize(
    "extra",
    ["next", "vite-plugin-pages", "@tanstack/router-plugin", "tailwindcss", "@vitejs/plugin-rsc"],
)
async def test_an_app_whose_tools_pick_files_up_waits(tmp_path, extra):
    package = {**PACKAGE, "dependencies": {extra: "1"}}
    assert await _ask(tmp_path, MODULE, {"apps/web/package.json": json.dumps(package)}) is False


async def test_not_a_vite_app_or_unreadable_waits(tmp_path):
    assert await _ask(tmp_path, MODULE, {"apps/web/package.json": "[1]"}) is False


async def test_git_that_cannot_answer_waits(tmp_path):
    assert await only_adds_unused(str(tmp_path / "gone"), "HEAD", "x") is False
    assert await only_adds_unused(str(tmp_path), None, "x") is False


@pytest.mark.parametrize(
    ("free", "unused", "look"), [(True, True, False), (True, False, True), (False, True, True)]
)
async def test_only_a_hands_free_project_skips_the_look(monkeypatch, free, unused, look):
    from life_graph.drivers import dispatcher

    async def answer(*_a):
        return unused

    monkeypatch.setattr(settings, "driver_ui_auto_merge", False)
    monkeypatch.setattr(dispatcher.unseen_web, "only_adds_unused", answer)
    run = SimpleNamespace(
        verify_chain=["ui_geometry"],
        verifier_results=[],
        worktree_origin="/x",
        packet=SimpleNamespace(project_context={"base_branch": "main"}),
    )
    assert await TaskDispatcher._screen_to_look_at(run, "lg/task-x", free) is look


async def test_what_an_agent_committed_on_the_way_counts(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", _commit(tmp_path, BASE))
    _commit(tmp_path, {f"{WEB}/main.tsx": 'import "./lib/pet";\n'})
    assert await only_adds_unused(str(tmp_path), "main", _commit(tmp_path, MODULE)) is False


async def test_a_module_next_to_a_file_named_like_a_test_waits(tmp_path):
    base = {f"{WEB}/ab_test.tsx": "export const a = 1;\n"}
    change = {**MODULE, f"{WEB}/ab_test.ts": "export const a = 2;\n"}
    assert await _ask(tmp_path, change, base) is False


@pytest.mark.parametrize(
    "base",
    [
        {"package.json": json.dumps({"devDependencies": {"vite-plugin-pages": "1"}})},
        {"tools/vite.shared.ts": 'export const all = import.meta.glob("../apps/**");\n'},
    ],
)
async def test_what_the_whole_repository_shares_counts(tmp_path, base):
    assert await _ask(tmp_path, MODULE, base) is False
