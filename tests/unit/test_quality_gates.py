"""Quality gates, layer 1 (services/dev/quality): config, ratchets, gate outcomes.

The pure parts run everywhere. ``test_planted_problems_*`` run the real tools in
the quality image on tests/fixtures/quality/planted (one planted problem per
gate) and are skipped unless ``LIFE_GRAPH_TEST_QUALITY_IMAGE`` names a built image.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from life_graph.services.dev.quality import config, gates, ratchet, runner
from life_graph.services.dev.quality.runner import QualityUnavailableError

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "quality" / "planted"


# ── config ────────────────────────────────────────────────


def test_config_defaults_and_modes():
    cfg = config.from_registry({"modes": {"size_limits_diff": "report", "bogus": "off"}})
    assert cfg.mode("size_limits_diff") == "report"
    assert cfg.mode("complexity_ratchet") == "enforce"
    assert "bogus" not in cfg.modes
    assert config.from_registry(None).ccn_limit == 15
    assert config.from_registry({"ccn_limit": "nope"}).ccn_limit == 15
    assert config.from_registry({"ccn_limit": 1}).ccn_limit == 3  # clamped


def test_config_code_files_and_limits():
    cfg = config.from_registry({"exclude": ["prototype/"], "file_lines": {".py": 500}})
    files = ["a.py", "b.md", "prototype/x.ts", "node_modules/y.js", "c.d.ts", "web/d.tsx"]
    assert cfg.code_files(files) == ["a.py", "web/d.tsx"]
    assert cfg.file_limit("a.py") == 500
    assert cfg.file_limit("web/d.test.ts") == 600
    assert cfg.file_limit("README") is None


def test_config_validate_names_the_problem():
    with pytest.raises(ValueError, match="unknown keys"):
        config.validate({"nope": 1})
    with pytest.raises(ValueError, match="unknown gate"):
        config.validate({"modes": {"x": "off"}})
    with pytest.raises(ValueError, match="one of"):
        config.validate({"modes": {"complexity_ratchet": "maybe"}})
    assert config.validate({"modes": {"secrets_gitleaks": "report"}})


@pytest.mark.parametrize(
    ("path", "is_test"),
    [
        ("tests/unit/test_a.py", True),
        ("app/conftest.py", True),
        ("web/src/a.test.tsx", True),
        ("e2e/flow.ts", True),
        ("app/latest.py", False),
    ],
)
def test_is_test_path(path, is_test):
    assert config.is_test_path(path) is is_test


# ── ratchets (pure) ───────────────────────────────────────


def _sg(path, fp, line=1, rule="lg-py-shell-true"):
    return {"rule": rule, "path": path, "line": line, "message": "m", "fp": fp}


def test_security_only_new_findings_fail_and_moves_do_not():
    base = [_sg("a.py", "x", 10)]
    moved = ratchet.security([_sg("a.py", "x", 40)], base)
    assert not moved.worse
    new = ratchet.security([_sg("a.py", "x", 40), _sg("a.py", "y", 50)], base)
    assert [f["line"] for f in new.findings] == [50]
    assert not ratchet.security([_sg("tests/test_a.py", "z")], []).worse


def _fn(path, name, ccn=1, length=5, line=1):
    return {"path": path, "name": name, "ccn": ccn, "length": length, "nloc": length, "line": line}


def test_complexity_ratchet_debt_is_not_a_failure():
    base = [_fn("a.py", "old", ccn=30)]
    same = ratchet.complexity([_fn("a.py", "old", ccn=30), _fn("a.py", "n", 3)], base, ["a.py"], 15)
    assert not same.worse
    assert same.summary["existing_excess"] == 15
    better = ratchet.complexity([_fn("a.py", "old", ccn=20)], base, ["a.py"], 15)
    assert not better.worse


def test_complexity_ratchet_fails_new_or_worse_functions():
    worse = ratchet.complexity([_fn("a.py", "old", ccn=31)], [_fn("a.py", "old", 30)], ["a.py"], 15)
    assert worse.worse and "was 30" in worse.findings[0]["message"]
    new = ratchet.complexity([_fn("b.py", "f", ccn=16, line=7)], [], ["b.py"], 15)
    assert new.findings[0]["line"] == 7 and "new" in new.findings[0]["message"]


def test_size_function_and_file_growth():
    cfg = config.from_registry({"function_lines": 50, "file_lines": {".py": 100}})
    head = [_fn("a.py", "long", length=60)]
    v = ratchet.size(
        head, [_fn("a.py", "long", length=60)], {"a.py": 150}, {"a.py": 160}, ["a.py"], cfg
    )
    assert not v.worse  # an over-limit function unchanged, an over-limit file shrank
    v = ratchet.size(
        head, [_fn("a.py", "long", length=55)], {"a.py": 170}, {"a.py": 160}, ["a.py"], cfg
    )
    assert len(v.findings) == 2
    assert any("file is 170 lines" in f["message"] for f in v.findings)


def _clone(a, b, lines=10):
    return {"a": a, "a_start": 1, "a_end": lines, "b": b, "b_start": 5, "b_end": 5 + lines,
            "lines": lines}  # fmt: skip


def test_duplication_ratchet():
    base = [_clone("a.py", "x.py")]
    assert not ratchet.duplication([_clone("a.py", "x.py")], base, ["a.py"]).worse
    v = ratchet.duplication([_clone("a.py", "x.py"), _clone("y.py", "a.py", 8)], base, ["a.py"])
    assert v.worse and v.summary["files_worse"] == ["a.py"]
    assert any("duplicate y.py" in f["message"] for f in v.findings)


def test_architecture_and_dependencies():
    v = ratchet.architecture(["c: a -> b", "c: a -> b"], ["c: a -> b"])
    assert len(v.findings) == 1
    head = {
        "vulns": [{"package": "django", "version": "3.2.0", "id": "PYSEC-1", "file": "r.txt"}],
        "licences": [
            {"package": "idna", "version": "3", "licence": "non-standard", "file": "r.txt"},
            {"package": "gpl", "version": "1", "licence": "GPL-3.0", "file": "r.txt"},
        ],
    }
    v = ratchet.dependencies(head, {"vulns": [], "licences": []})
    assert len(v.findings) == 2  # the vulnerability and GPL; the unknown licence is counted only
    assert v.summary["licence_unknown_head"] == 1
    assert not ratchet.dependencies(head, head).worse


def test_render_caps_findings():
    lines = ratchet.render([{"file": "a", "line": i, "message": "m"} for i in range(1, 30)])
    assert lines[0] == "a:1: m" and lines[-1] == "... and 9 more"


# ── gate outcomes (probe mocked) ──────────────────────────


@pytest.fixture
def change(monkeypatch):
    ch = runner.Change(base="HEAD", touched=["app/x.py"], added={"app/x.py": {3}})
    monkeypatch.setattr(runner, "read_change", lambda _w: ch)
    monkeypatch.setattr(runner, "write_base_files", lambda *a, **k: None)
    return ch


def _probe(result=None, error=None):
    async def fake(command, job, workdir, **kwargs):
        if error:
            raise QualityUnavailableError(error)
        return result

    return fake


async def test_gate_fails_with_file_line_findings_and_hint(change, monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "probe", _probe({"head": [_sg("app/x.py", "n", 3)], "base": []}))
    passed, ev = await gates.security_patterns_diff(tmp_path, {})
    assert passed is False
    assert ev["findings"][0].startswith("app/x.py:3: ")
    assert ev["hint"]


async def test_report_mode_never_fails(change, monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "probe", _probe({"head": [_sg("app/x.py", "n", 3)], "base": []}))
    ctx = {"quality_gates": {"modes": {"security_patterns_diff": "report"}}}
    passed, ev = await gates.security_patterns_diff(tmp_path, ctx)
    assert passed is True and ev["report_only"] and ev["findings"]


async def test_unavailable_tool_is_inconclusive_not_a_pass(change, monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "probe", _probe(error="image missing"))
    passed, ev = await gates.complexity_ratchet(tmp_path, {})
    assert passed is None and "image missing" in ev["error"]
    ctx = {"quality_gates": {"modes": {"complexity_ratchet": "report"}}}
    passed, ev = await gates.complexity_ratchet(tmp_path, ctx)
    assert passed is True and ev["report_only"]


async def test_off_and_no_code_files_pass_without_a_container(monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "probe", _probe(error="must not run"))
    monkeypatch.setattr(runner, "read_change", lambda _w: runner.Change("HEAD", ["README.md"]))
    assert (await gates.duplication_ratchet(tmp_path, {}))[0] is True
    ctx = {"quality_gates": {"modes": {"size_limits_diff": "off"}}}
    assert (await gates.size_limits_diff(tmp_path, ctx))[0] is True


def test_architecture_config_comes_from_the_base():
    base = {"pyproject.toml": "[tool.importlinter]\nroot_package='a'"}
    arch = gates.find_arch_config(base.get, ["a/x.py"])
    assert arch and arch["kind"] == "import-linter"
    js = gates.find_arch_config({".dependency-cruiser.cjs": "module.exports={}"}.get, ["a.ts"])
    assert js and js["kind"] == "depcruise"
    assert gates.find_arch_config({}.get, ["a.py"]) is None


async def test_gitleaks_layer_keeps_only_added_lines(change, monkeypatch, tmp_path):
    from life_graph.services.dev import sandbox

    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    found = {"head": [{"rule": "stripe", "path": "app/x.py", "line": 3},
                      {"rule": "stripe", "path": "app/x.py", "line": 9}]}  # fmt: skip
    monkeypatch.setattr(runner, "probe", _probe(found))
    passed, ev = await gates.gitleaks_layer(tmp_path, {})
    assert passed is False and ev["findings"] == ["app/x.py:3: looks like a secret (stripe)"]


async def test_gitleaks_layer_skipped_without_sandbox(change, tmp_path, monkeypatch):
    from life_graph.services.dev import sandbox

    monkeypatch.setattr(sandbox, "enabled", lambda: False)
    passed, ev = await gates.gitleaks_layer(tmp_path, {})
    assert passed is True and "not run" in ev["note"]


async def test_no_secrets_check_combines_regex_and_gitleaks(monkeypatch, tmp_path):
    from life_graph.services.dev import verifiers

    monkeypatch.setattr(verifiers, "_changed_files", lambda _w: [])

    async def leaks(_w, _c):
        return False, {"findings": ["app/x.py:3: looks like a secret (stripe)"]}

    monkeypatch.setattr(gates, "gitleaks_layer", leaks)
    passed, ev = await verifiers._verify_no_secrets_in_diff(tmp_path, {})
    assert passed is False and ev["findings"] == ["app/x.py:3: looks like a secret (stripe)"]

    async def blind(_w, _c):
        return None, {"error": "image missing"}

    monkeypatch.setattr(gates, "gitleaks_layer", blind)
    passed, _ev = await verifiers._verify_no_secrets_in_diff(tmp_path, {})
    assert passed is None  # fail closed


async def test_vulnerable_deps_check_adds_the_osv_layer(monkeypatch, tmp_path):
    from life_graph.services.dev import verifiers

    async def pip_ok(_w, _c):
        return True, {"note": "no dependency manifest changed", "touched": []}

    async def osv_bad(_w, _c):
        return False, {"findings": ["package.json: lodash 4.17.15 has known vulnerability X"]}

    monkeypatch.setattr(verifiers, "_pip_audit_layer", pip_ok)
    monkeypatch.setattr(gates, "osv_layer", osv_bad)
    passed, ev = await verifiers._verify_no_vulnerable_deps_in_diff(tmp_path, {})
    assert passed is False and "lodash" in ev["findings"][0]


def test_chain_adds_quality_gates_unless_off(monkeypatch):
    from life_graph.config import settings
    from life_graph.drivers import verify_chain

    monkeypatch.setattr(settings, "verifier_sandbox", "docker")
    chain = verify_chain._with_required_checks(["build_ok_diff"], {})
    assert set(config.GATES) <= set(chain)
    ctx = {"quality_gates": {"modes": {"duplication_ratchet": "off"}}}
    assert "duplication_ratchet" not in verify_chain._with_required_checks([], ctx)


def test_quality_gates_are_registered():
    from life_graph.services.dev.verifiers import verifier_chain

    assert set(config.GATES) <= verifier_chain.names


# ── the real tools, on the planted fixture ────────────────

IMAGE = os.environ.get("LIFE_GRAPH_TEST_QUALITY_IMAGE", "")
needs_image = pytest.mark.skipif(
    not IMAGE or shutil.which("docker") is None, reason="LIFE_GRAPH_TEST_QUALITY_IMAGE not set"
)


@pytest.fixture
def planted_repo(tmp_path, monkeypatch):
    from life_graph.config import settings

    repo = tmp_path / "repo"
    shutil.copytree(FIXTURES / "base", repo)
    git = ["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t"]
    subprocess.run([*git, "init", "-q"], cwd=repo, check=True)
    subprocess.run([*git, "add", "-A"], cwd=repo, check=True)
    subprocess.run([*git, "commit", "-qm", "base"], cwd=repo, check=True)
    shutil.copytree(FIXTURES / "head", repo, dirs_exist_ok=True)
    # Built at run time so no credential-shaped string is ever committed.
    key = "sk_" + "live_" + "4eC39HqLyjWDarjtT1zdp7dc" + "Q1x2W3e4R5t6"
    (repo / "app" / "settings.py").write_text(f'PAYMENTS_KEY = "{key}"\n')
    monkeypatch.setattr(settings, "verifier_sandbox", "docker")
    monkeypatch.setattr(settings, "verifier_sandbox_quality_image", IMAGE)
    return repo


@needs_image
@pytest.mark.parametrize(
    ("gate", "expect"),
    [
        ("security_patterns_diff", "lg-py-shell-true"),
        ("complexity_ratchet", "grade has cyclomatic complexity 21"),
        ("duplication_ratchet", "duplicate app/api/routes.py"),
        ("size_limits_diff", "grade is"),
        ("architecture_rules_diff", "app.core.rules -> app.api.routes"),
    ],
)
async def test_planted_problems_fail_their_gate(planted_repo, gate, expect):
    ctx = {"quality_gates": {"function_lines": 30}}
    passed, ev = await getattr(gates, gate)(planted_repo, ctx)
    assert passed is False, ev
    assert any(expect in f for f in ev["findings"]), ev["findings"]


@needs_image
async def test_planted_secret_fails_gitleaks(planted_repo):
    passed, ev = await gates.gitleaks_layer(planted_repo, {})
    assert passed is False and ev["findings"][0].startswith("app/settings.py:1:")


def test_read_change_handles_paths_git_quotes(tmp_path):
    git = ["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t"]
    subprocess.run([*git, "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "café.py").write_text("x = 1\n")
    (tmp_path / "plain.py").write_text("y = 1\n")
    subprocess.run([*git, "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run([*git, "commit", "-qm", "c"], cwd=tmp_path, check=True)
    (tmp_path / "café.py").write_text("x = 1\nz = 2\n")
    (tmp_path / "naïve new.py").write_text("a = 1\n")
    change = runner.read_change(tmp_path)
    assert change.touched == ["café.py", "naïve new.py"]
    assert change.added["café.py"] == {2}
    assert change.at_base == {"café.py"}
