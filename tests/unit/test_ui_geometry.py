"""ui_geometry verifier, UI recipe and review screenshots (no docker needed).

The end-to-end proof against a fixture app with audit-style problems is
tests/unit/test_ui_geometry_fixture.py (needs the verifier-ui image).
"""

from __future__ import annotations

import base64
import json
import subprocess
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from life_graph.config import settings
from life_graph.drivers.verify_chain import with_kind_checks
from life_graph.services.dev import sandbox, ui_artifacts, ui_geometry, ui_recipe
from life_graph.services.notifications import approval_push

if TYPE_CHECKING:
    from pathlib import Path

PNG = ui_artifacts.PNG_MAGIC + b"\x00" * 32
RECIPE = {
    "dev_command": "node server.cjs . 4321",
    "base_url": "http://127.0.0.1:4321",
    "wait_for": "main",
    "routes": [
        {"name": "home", "path": "/"},
        {"name": "settings", "path": "/s", "files": ["web/settings/**"]},
    ],
    "auth": {"local_storage": {"mode": "{scheme}"}},
}


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    """A git repo with one committed file; tests add changes."""
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "README.md").write_text("x\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-qm", "init")
    return tmp_path


# ── recipe ──


def test_validate_normalises_a_recipe():
    r = ui_recipe.validate(RECIPE)
    assert r["port"] == 4321 and r["base_url"] == "http://127.0.0.1:4321"
    assert [x["name"] for x in r["routes"]] == ["home", "settings"]
    assert r["auth"] == {"local_storage": {"mode": "{scheme}"}, "cookies": []}
    assert ui_recipe.validate(None) is None and ui_recipe.validate({}) is None


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"base_url": "https://example.com:443"}, "base_url"),
        ({"base_url": "http://10.0.0.5:3000"}, "base_url"),
        ({"routes": []}, "routes"),
        ({"dev_command": ""}, "dev_command"),
        ({"extra": 1}, "unknown keys"),
        ({"routes": [{"name": "a", "path": "no-slash"}]}, "start with /"),
        ({"routes": [{"name": "a"}, {"name": "a"}]}, "used twice"),
        ({"routes": [{"name": "a", "steps": [{"eval": "x"}]}]}, "steps"),
        ({"auth": {"token": "x"}}, "auth"),
    ],
)
def test_validate_refuses_bad_recipes(change, message):
    with pytest.raises(ui_recipe.RecipeError, match=message):
        ui_recipe.validate({**RECIPE, **change})


def test_ui_files_by_suffix_or_by_paths():
    files = ["web/App.tsx", "web/app.css", "api/server.py", "web/App.test.tsx", "docs/a.md"]
    assert ui_recipe.ui_files(files) == ["web/App.tsx", "web/app.css"]
    recipe = ui_recipe.validate({**RECIPE, "ui_paths": ["web/**"]})
    assert ui_recipe.ui_files(["web/lib/format.ts", "api/x.ts"], recipe) == ["web/lib/format.ts"]


def test_affected_routes_prefers_mapped_routes_and_keeps_general_ones():
    r = ui_recipe.validate(RECIPE)
    names = [x["name"] for x in ui_recipe.affected_routes(r, ["web/settings/Page.tsx"])]
    assert names == ["settings", "home"]
    assert [x["name"] for x in ui_recipe.affected_routes(r, ["web/other.tsx"])] == ["home"]


def test_ui_review_lines():
    files = ["web/App.tsx"]
    not_checked = ui_recipe.ui_review(files, ["build_ok_diff"], [], None)
    assert not_checked["status"] == "not_checked"
    assert not_checked["line"].startswith("UI not checked: this project has no ui_recipe")
    checked = ui_recipe.ui_review(files, ["ui_geometry"], [], RECIPE)
    assert checked["status"] == "checked" and "390px and 1440px" in checked["line"]
    unverified = ui_recipe.ui_review(files, ["ui_geometry"], ["ui_geometry"], RECIPE)
    assert unverified["status"] == "unverified"
    assert ui_recipe.ui_review(["api/server.py"], [], [], None) is None


# ── chain ──


def test_kind_checks_add_ui_geometry_only_for_ui_diffs_with_a_recipe(repo):
    (repo / "App.tsx").write_text("export const A = 1;\n")
    assert "ui_geometry" in with_kind_checks(["build_ok_diff"], repo, {"ui_recipe": RECIPE})
    assert "ui_geometry" not in with_kind_checks(["build_ok_diff"], repo, {})
    assert "ui_geometry" not in with_kind_checks(["build_ok_diff"], repo)


def test_kind_checks_skip_ui_geometry_for_non_ui_diffs(repo):
    (repo / "server.py").write_text("x = 1\n")
    assert with_kind_checks(["build_ok_diff"], repo, {"ui_recipe": RECIPE}) == ["build_ok_diff"]


def test_a_malformed_recipe_still_adds_the_check_so_it_fails_closed(repo):
    (repo / "App.tsx").write_text("export const A = 1;\n")
    bad = {**RECIPE, "base_url": "https://example.com"}
    assert "ui_geometry" in with_kind_checks([], repo, {"ui_recipe": bad})


# ── verify ──


async def test_non_ui_diff_passes_without_starting_anything(repo, monkeypatch):
    (repo / "server.py").write_text("x = 1\n")

    async def boom(*_a, **_k):
        raise AssertionError("must not run")

    monkeypatch.setattr(sandbox, "run", boom)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is True and "no UI files" in ev["skipped"]


async def test_ui_diff_without_recipe_is_unverified_never_a_pass(repo):
    (repo / "App.tsx").write_text("x\n")
    ok, ev = await ui_geometry.verify(repo, {})
    assert ok is None and "no ui_recipe" in ev["note"]


async def test_ui_diff_with_sandbox_off_is_unverified(repo, monkeypatch):
    monkeypatch.setattr(settings, "verifier_sandbox", "none")
    (repo / "App.tsx").write_text("x\n")
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is None and "docker sandbox" in ev["note"]


async def test_ui_diff_with_a_broken_recipe_is_unverified(repo):
    (repo / "App.tsx").write_text("x\n")
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": {**RECIPE, "routes": []}})
    assert ok is None and "routes" in ev["note"]


def _result(findings, shot=None):
    renders = [
        {
            "route": "home",
            "width": 390,
            "scheme": "dark",
            "findings": [{"route": "home", "viewport": "390px dark", **f} for f in findings],
            "shot": shot,
        }
    ]
    return {"ok": True, "renders": renders}


TAP = {"check": "tap_target", "element": 'button.save "Save"', "size": "31x31px", "detail": "x"}
OLD = {"check": "axe", "element": ".faint", "size": "10x10px", "detail": "color-contrast"}


@pytest.fixture
def docker_on(monkeypatch):
    monkeypatch.setattr(settings, "verifier_sandbox", "docker")


async def test_fails_on_findings_the_change_introduced_and_reports_known_ones(
    repo, monkeypatch, docker_on
):
    (repo / "App.tsx").write_text("x\n")
    calls = []
    shot = base64.b64encode(PNG).decode()

    async def fake_run(workdir, ctx, recipe, plan):
        calls.append(workdir)
        # first call: the change; second: the base commit
        return (_result([TAP, OLD], shot) if len(calls) == 1 else _result([OLD], shot)), ""

    stored = {}

    async def fake_store(tenant, task, shots):
        stored["shots"] = [(s.phase, s.route, s.width, s.scheme) for s in shots]
        return ["a", "b"]

    monkeypatch.setattr(ui_geometry, "run_check", fake_run)
    monkeypatch.setattr(ui_artifacts, "store", fake_store)
    ok, ev = await ui_geometry.verify(
        repo, {"ui_recipe": RECIPE, "tenant_id": "t1", "task_id": "task-1"}
    )
    assert ok is False
    assert 'button.save "Save" (31x31px) on home at 390px dark' in ev["findings"]
    assert "color-contrast" not in ev["findings"]
    assert ev["known_before_change"] == 1 and ev["compared_with_base"] is True
    assert ev["screenshots"] == 2
    assert stored["shots"] == [("before", "home", 390, "dark"), ("after", "home", 390, "dark")]
    assert len(calls) == 2 and calls[1] != repo  # the base was rendered from a checkout
    assert ev["counts"] == {"axe": [1, 1], "tap_target": [0, 1]}


async def test_passes_when_nothing_new(repo, monkeypatch, docker_on):
    (repo / "App.tsx").write_text("x\n")

    async def fake_run(*_a):
        return _result([OLD]), ""

    monkeypatch.setattr(ui_geometry, "run_check", fake_run)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is True and ev["known_before_change"] == 1


async def test_no_result_or_dead_server_is_unverified(repo, monkeypatch, docker_on):
    (repo / "App.tsx").write_text("x\n")

    async def dead(*_a):
        return None, "APP_DID_NOT_START\nboom"

    monkeypatch.setattr(ui_geometry, "run_check", dead)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is None and "did not start" in ev["note"]


async def test_sandbox_unavailable_is_unverified(repo, monkeypatch, docker_on):
    (repo / "App.tsx").write_text("x\n")

    async def gone(*_a):
        raise sandbox.SandboxUnavailableError("image missing")

    monkeypatch.setattr(ui_geometry, "run_check", gone)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is None and "image missing" in ev["note"]


async def test_every_render_failing_is_unverified(repo, monkeypatch, docker_on):
    (repo / "App.tsx").write_text("x\n")
    render_fail = {"check": "render", "element": "/", "size": "", "detail": "timeout"}

    async def fake_run(*_a):
        return _result([render_fail]), ""

    monkeypatch.setattr(ui_geometry, "run_check", fake_run)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is None and "no page could be rendered" in ev["note"]


async def test_run_check_uses_the_ui_image_and_mounts_the_plan(tmp_path, monkeypatch):
    seen = {}

    async def fake_sandbox_run(argv, workdir, **kw):
        seen.update(kw, argv=argv)
        plan_dir = next(host for host, inside in kw["extra_ro"].items() if inside == "/ui-plan")
        seen["plan"] = json.loads((plan_dir / "plan.json").read_text())
        return sandbox.SandboxResult(0, 'UI_CHECK_RESULT {"ok": true, "renders": []}\n', "")

    monkeypatch.setattr(sandbox, "run", fake_sandbox_run)
    recipe = ui_recipe.validate(RECIPE)
    plan = ui_geometry.build_plan(recipe, recipe["routes"], mode="check")
    res, _ = await ui_geometry.run_check(tmp_path, {}, recipe, plan)
    assert res == {"ok": True, "renders": []}
    assert seen["image"] == settings.verifier_sandbox_ui_image
    assert seen["plan"]["widths"] == [390, 1440] and seen["plan"]["schemes"] == ["dark", "light"]
    script = seen["argv"][-1]
    assert "node server.cjs . 4321" in script and "/dev/tcp/127.0.0.1/4321" in script


def test_sandbox_run_honours_the_image_override(tmp_path, monkeypatch):
    seen = {}

    async def fake_exec(argv, timeout, container=None, **_k):
        seen["argv"] = argv
        return sandbox.SandboxResult(0, "ok", "")

    monkeypatch.setattr(sandbox, "_exec", fake_exec)
    import asyncio

    asyncio.run(sandbox.run(["true"], tmp_path, image="img:ui"))
    argv = seen["argv"]
    assert "img:ui" in argv and argv[argv.index("--network") + 1] == "none"
    assert "--read-only" in argv


# ── the base commit (2026-12-01 dogfood: it silently went missing) ──


async def test_the_base_is_a_real_checkout_that_is_removed_afterwards(repo, monkeypatch, docker_on):
    """sandbox_deps asks git whether node_modules/ is ignored: the base must be a
    real checkout (a git archive export had no .git and was refused)."""
    (repo / ".gitignore").write_text("node_modules/\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "ignore")
    (repo / "App.tsx").write_text("changed\n")
    seen = []

    async def fake_run(workdir, ctx, recipe, plan):
        if workdir != repo:
            ignored = subprocess.run(
                ["git", "check-ignore", "-q", "node_modules/"], cwd=workdir
            ).returncode
            seen.append((workdir, ignored, (workdir / "App.tsx").exists()))
        return _result([OLD]), ""

    monkeypatch.setattr(ui_geometry, "run_check", fake_run)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is True and ev["compared_with_base"] is True
    [(base_dir, ignored, has_change)] = seen
    assert ignored == 0 and has_change is False  # git works there; the change is not in it
    assert not base_dir.exists()
    listed = subprocess.run(
        ["git", "worktree", "list"], cwd=repo, capture_output=True, text=True, check=True
    ).stdout
    assert len(listed.strip().splitlines()) == 1


@pytest.mark.parametrize("failure", ["deps", "no_result", "dead", "no_commit"])
async def test_a_base_that_cannot_render_is_unverified_never_all_new(
    repo, monkeypatch, docker_on, failure
):
    """Regression: the base raised DepsUnavailableError, before became None and
    every existing finding counted as new: three UI tasks failed on known problems."""
    (repo / "App.tsx").write_text("x\n")
    calls = []

    async def fake_run(workdir, ctx, recipe, plan):
        calls.append(workdir)
        if len(calls) == 1:
            return _result([TAP, OLD]), ""
        if failure == "deps":
            from life_graph.services.dev.sandbox_deps import DepsUnavailableError

            raise DepsUnavailableError("node_modules/ is not ignored by git")
        if failure == "dead":
            return None, "APP_DID_NOT_START"
        return {"ok": False, "error": "x"}, ""

    if failure == "no_commit":

        def no_base(_w):
            raise ui_geometry.BaseUnavailableError("no commit")

        monkeypatch.setattr(ui_geometry, "base_checkout", no_base)
    monkeypatch.setattr(ui_geometry, "run_check", fake_run)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is None, ev
    assert ev["compared_with_base"] is False
    assert "against the base" in ev["note"] and "findings" not in ev
    assert ev["findings_after_change"] == {"axe": 1, "tap_target": 1}


async def test_a_render_past_the_cap_is_unverified(repo, monkeypatch, docker_on):
    (repo / "App.tsx").write_text("x\n")

    async def fake_run(*_a):
        res = _result([OLD])
        res["renders"][0]["dropped"] = 3
        return res, ""

    monkeypatch.setattr(ui_geometry, "run_check", fake_run)
    ok, ev = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is None and "too many findings" in ev["note"]


# ── matching by stable key and count ──


def _f(key, element="x", check="axe"):
    return {
        "route": "home",
        "viewport": "390px dark",
        "check": check,
        "key": key,
        "element": element,
    }


def test_findings_match_by_stable_key_not_by_their_text():
    before = [_f("axe|color-contrast|main > time", 'time[datetime="2026-12-01T08:00"] "8:00"')]
    after = [_f("axe|color-contrast|main > time", 'time[datetime="2026-12-01T09:12"] "9:12"')]
    introduced, known = ui_geometry.new_findings(after, before)
    assert introduced == [] and len(known) == 1


def test_findings_match_by_count():
    k = "axe|color-contrast|main > li"
    before = [_f(k)] * 8
    assert ui_geometry.new_findings([_f(k)] * 3, before) == ([], [_f(k)] * 3)
    introduced, known = ui_geometry.new_findings([_f(k)] * 9, before)
    assert len(introduced) == 1 and len(known) == 8
    other = _f("tap_target|main > button[type=button]", check="tap_target")
    introduced, _ = ui_geometry.new_findings([*([_f(k)] * 2), other], before)
    assert introduced == [other]


def test_a_changed_landmark_does_not_re_key_what_is_inside_it():
    """Race-app 77cd6288: an id on the sidebar's <aside> made 56 known tap targets new."""
    tap = "tap_target|aside > button[type=button]"
    before = [_f(tap, check="tap_target")] * 3 + [_f("axe|color-contrast|aside > span")]
    after = [_f("tap_target|aside[id=sidebar] > button[type=button]", check="tap_target")] * 3
    after += [_f("axe|color-contrast|aside[id=sidebar] > span")]
    introduced, known = ui_geometry.new_findings(after, before)
    assert introduced == [] and len(known) == 4
    # Still by count, and the rule and check still count: a fourth is new, as is
    # another rule on the same element.
    after += [_f("tap_target|aside[id=sidebar] > button[type=button]", check="tap_target")]
    after += [_f("axe|link-name|aside[id=sidebar] > span")]
    introduced, _ = ui_geometry.new_findings(after, before)
    assert [f["key"] for f in introduced] == [
        "tap_target|aside[id=sidebar] > button[type=button]",
        "axe|link-name|aside[id=sidebar] > span",
    ]


def test_an_exact_match_wins_over_a_loose_one():
    before = [_f("axe|r|main > p"), _f("axe|r|nav > p")]
    after = [_f("axe|r|nav > p"), _f("axe|r|footer > p"), _f("axe|r|aside > p")]
    introduced, known = ui_geometry.new_findings(after, before)
    # nav matches exactly; main's leftover covers one of the moved ones, not both.
    assert len(known) == 2 and len(introduced) == 1


def test_results_without_a_key_fall_back_to_the_element():
    a = {"route": "r", "viewport": "v", "check": "axe", "element": ".faint"}
    assert ui_geometry.new_findings([a], [a]) == ([], [a])


def test_parse_result_and_format():
    out = 'noise\nUI_CHECK_RESULT {"ok": true, "renders": []}\n'
    assert ui_geometry.parse_result(out) == {"ok": True, "renders": []}
    assert ui_geometry.parse_result("nothing") is None
    assert ui_geometry.parse_result("UI_CHECK_RESULT {bad") is None
    f = [
        {"route": "home", "viewport": "390px dark", **TAP},
        {"route": "home", "viewport": "390px light", **TAP},
    ]
    text = ui_geometry.format_findings(f)
    assert text.count("\n") == 0 and "390px dark, 390px light" in text
    assert text.startswith("- tap target too small:")


# ── artifacts ──


def test_decode_png_accepts_only_pngs_within_the_cap():
    assert ui_artifacts.decode_png(base64.b64encode(PNG).decode()) == PNG
    assert ui_artifacts.decode_png(base64.b64encode(b"GIF89a").decode()) is None
    assert ui_artifacts.decode_png("not base64!") is None
    assert ui_artifacts.decode_png(None) is None


class _Row:
    def __init__(self, phase, route="home", scheme="dark", width=390):
        import uuid

        self.id = uuid.uuid4()
        self.phase, self.route, self.scheme, self.width = phase, route, scheme, width
        self.tenant_id, self.task_id = "t1", "task-1"
        self.share_token_hash = None
        self.share_expires_at = None


def test_pairs_line_up_before_and_after():
    b, a = _Row("before"), _Row("after")
    (pair,) = ui_artifacts.pairs([b, a])
    assert pair == {
        "route": "home",
        "width": 390,
        "scheme": "dark",
        "before": str(b.id),
        "after": str(a.id),
    }


async def test_push_image_token_opens_only_that_image_until_it_expires(monkeypatch):
    row = _Row("after")

    async def rows(*_a):
        return [_Row("before"), row]

    monkeypatch.setattr(ui_artifacts, "list_for_task", rows)

    class S:
        async def get(self, _model, pk):
            return row if pk == row.id else None

    now = datetime(2026, 12, 1, tzinfo=UTC)
    aid, token = await ui_artifacts.push_image(S(), "t1", "task-1", timedelta(minutes=30), now=now)
    assert aid == str(row.id) and row.share_token_hash and token not in row.share_token_hash
    assert await ui_artifacts.shared(S(), "t1", aid, token, now=now) is row
    assert await ui_artifacts.shared(S(), "t2", aid, token, now=now) is None
    assert await ui_artifacts.shared(S(), "t1", aid, "wrong", now=now) is None
    later = now + timedelta(minutes=31)
    assert await ui_artifacts.shared(S(), "t1", aid, token, now=later) is None


def test_push_payload_carries_the_image_path():
    p = approval_push.build_payload(
        title="t", body="b", approval_id="a", task_id="k", diff_hash="h", tokens={}, image="/x"
    )
    assert p["image"] == "/x"
    assert "image" not in approval_push.build_payload(
        title="t", body="b", approval_id="a", task_id="k", diff_hash="h", tokens={}
    )
    assert approval_push.image_path("id1", "tok") == "/lg-push/shot/id1?t=tok"


# ── check.cjs's stable keys (node, no browser: plain objects stand in for elements) ──

_KEY_JS = r"""
const { stableKey, consoleKey } = require(process.argv[1]);
const el = (tag, attrs = {}, parent = null, landmark = false) => ({
  tagName: tag.toUpperCase(),
  getAttribute: (a) => (a in attrs ? attrs[a] : null),
  parentElement: parent,
  closest: (_sel) => (landmark ? parent && parent.__self : null),
});
const main = el("main", { id: "content" });
const wrap = { closest: () => main };
const time1 = el("time", { datetime: "2026-12-01T08:00:00Z", "aria-label": "8 am" }, wrap);
const time2 = el("time", { datetime: "2026-12-01T09:12:00Z", "aria-label": "9 am" }, wrap);
const btnA = el("button", { type: "button", id: "r12", "aria-label": "Refresh abc" }, wrap);
const btnB = el("button", { type: "button", id: "r97", "aria-label": "Refresh xyz" }, wrap);
const named = el("input", { name: "email", type: "email", "data-testid": "signup-email" }, null);
console.log(JSON.stringify({
  t1: stableKey(time1), t2: stableKey(time2), b1: stableKey(btnA), b2: stableKey(btnB),
  named: stableKey(named),
  c1: consoleKey("Failed to load http://127.0.0.1:5173/a.js?t=171 (500) at 12:01"),
  c2: consoleKey("Failed to load http://127.0.0.1:5199/a.js?t=999 (500) at 13:44"),
}));
"""


def test_check_keys_leave_out_volatile_values():
    import shutil as _shutil

    node = _shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    out = subprocess.run(
        [node, "-e", _KEY_JS, str(ui_geometry.CHECK_DIR / "check.cjs")],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    ).stdout
    keys = json.loads(out)
    assert keys["t1"] == keys["t2"] == "main[id=content] > time"
    assert keys["b1"] == keys["b2"] == "main[id=content] > button[type=button]"
    assert keys["named"] == "input[data-testid=signup-email][name=email][type=email]"
    assert keys["c1"] == keys["c2"]
