"""services/design/contrast.py: WCAG ratios, the kit's role pairs, and the two verifiers."""

from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import pytest

from life_graph.services.design import contrast

ROOT = Path(__file__).resolve().parents[2]


def test_ratio_matches_wcag_reference_values():
    assert contrast.contrast_ratio("#ffffff", "#000000") == 21.0
    assert contrast.contrast_ratio("#777777", "#777777") == 1.0
    # WCAG's own example of a pass at the limit: #767676 on white is 4.54:1.
    assert contrast.contrast_ratio("#767676", "#ffffff") == 4.54
    assert contrast.contrast_ratio("#fff", "#000") == 21.0
    with pytest.raises(ValueError):
        contrast.contrast_ratio("red", "#000000")


def test_pairs_are_the_generators_pairs():
    data = json.loads((ROOT / "design-kit" / "src" / "pairs.json").read_text())
    assert [tuple(p) for p in data["pairs"]] == list(contrast.PAIRS)
    assert data["thresholds"] == contrast.THRESHOLDS


def _tokens(**overrides):
    roles = {fg: "#111111" for fg, _, _ in contrast.PAIRS} | {
        bg: "#ffffff" for _, bg, _ in contrast.PAIRS
    }
    # "primary" and "destructive" are both a foreground (on background) and a background.
    roles |= {"primary": "#1d4ed8", "destructive": "#b91c1c", "sidebar-primary": "#1d4ed8"}
    roles |= {"primary-foreground": "#ffffff", "destructive-foreground": "#ffffff"}
    roles |= {"sidebar-primary-foreground": "#ffffff"}
    roles |= overrides
    return {"color": {"light": {k: {"$type": "color", "$value": v} for k, v in roles.items()}}}


def test_check_tokens_passes_a_good_palette_and_names_a_failing_pair():
    assert contrast.check_tokens(_tokens())["passed"] is True
    bad = contrast.check_tokens(_tokens(**{"muted-foreground": "#bbbbbb"}))
    assert bad["passed"] is False
    assert {(f["fg"], f["bg"]) for f in bad["failing"]} == {
        ("muted-foreground", "muted"),
        ("muted-foreground", "background"),
        ("muted-foreground", "card"),
    }
    assert all(f["mode"] == "light" and f["ratio"] < 4.5 for f in bad["failing"])


def test_check_tokens_fails_a_missing_role_and_an_empty_file():
    tokens = _tokens()
    del tokens["color"]["light"]["ring"]
    result = contrast.check_tokens(tokens)
    assert not result["passed"]
    assert any(f["fg"] == "ring" and f["problem"] for f in result["failing"])
    assert contrast.check_tokens({})["passed"] is False


@pytest.mark.parametrize(
    ("line", "kinds"),
    [
        ('<div className="bg-blue-500 p-4">', ["tailwind palette class"]),
        ('<p className="text-white">', ["tailwind palette class"]),
        ("  color: #fff;", ["hex"]),
        ("  background: rgb(1 2 3);", ["colour function"]),
        ("  border-color: oklch(0.5 0.1 200);", ["colour function"]),
        ('<div className="bg-[#123456]">', ["hex"]),
        ('<div className="bg-primary text-primary-foreground hover:bg-primary-10">', []),
        ('<div className="bg-neutral-3 border-neutral-6 text-neutral-12">', []),
        ("<p>&#123; is a brace</p>", []),
        ("// a comment about #fff and bg-red-500", []),
        ("  color: var(--muted-foreground);", []),
    ],
)
def test_raw_colours(line, kinds):
    assert contrast.raw_colours(line) == kinds


def test_raw_colour_findings_skip_the_generated_folder_tests_and_non_ui_files():
    added = {
        "src/design/theme.css": [(1, "--primary: #123456;")],
        "src/App.tsx": [(3, 'className="text-red-600"'), (4, 'className="text-destructive"')],
        "src/App.test.tsx": [(1, "#ffffff")],
        "README.md": [(1, "#ffffff")],
    }
    ds = {"tokens_json": "src/design/tokens.json"}
    findings = contrast.raw_colour_findings(added, contrast.exempt_dir(ds))
    assert findings == [{"file": "src/App.tsx", "line": 3, "kind": "tailwind palette class"}]


def _ctx():
    return {"design_system": {"kind": "shadcn", "tokens_json": "src/design/tokens.json"}}


def test_token_contrast_verifier(tmp_path):
    run = contrast.verify_token_contrast
    passed, evidence = asyncio.run(run(tmp_path, {"design_system": {"kind": "shadcn"}}))
    assert passed is None and "tokens_json" in evidence["error"]  # inconclusive
    passed, evidence = asyncio.run(run(tmp_path, _ctx()))
    assert passed is False and "does not exist" in evidence["error"]
    (tmp_path / "src/design").mkdir(parents=True)
    (tmp_path / "src/design/tokens.json").write_text(json.dumps(_tokens()))
    passed, evidence = asyncio.run(run(tmp_path, _ctx()))
    assert passed is True
    assert evidence["pairs_checked"] == len(contrast.PAIRS) and evidence["modes"] == ["light"]
    (tmp_path / "src/design/tokens.json").write_text(json.dumps(_tokens(ring="#eeeeee")))
    passed, evidence = asyncio.run(run(tmp_path, _ctx()))
    assert passed is False and evidence["failing"][0]["fg"] == "ring" and evidence["hint"]


def test_token_contrast_refuses_a_file_outside_the_project(tmp_path):
    ctx = {"design_system": {"kind": "shadcn", "tokens_json": "src/tokens.json"}}
    (tmp_path / "src").mkdir()
    outside = tmp_path.parent / f"{tmp_path.name}-outside.json"
    outside.write_text(json.dumps(_tokens()))
    (tmp_path / "src/tokens.json").symlink_to(outside)
    passed, evidence = asyncio.run(contrast.verify_token_contrast(tmp_path, ctx))
    assert passed is False and "outside" in evidence["error"]


def _git(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
        capture_output=True,
    )  # fmt: skip


def test_no_raw_colors_verifier_judges_added_lines_only(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/App.tsx").write_text('const old = "#abcdef"\n')
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "base")
    run = contrast.verify_no_raw_colors
    passed, _ = asyncio.run(run(tmp_path, _ctx()))
    assert passed is True  # the old literal is not this change's
    (tmp_path / "src/App.tsx").write_text('const old = "#abcdef"\nconst ok = "bg-card"\n')
    assert asyncio.run(run(tmp_path, _ctx()))[0] is True
    (tmp_path / "src/New.tsx").write_text('export const x = "bg-sky-500"\n')
    passed, evidence = asyncio.run(run(tmp_path, _ctx()))
    assert passed is False
    assert evidence["findings"] == [
        {"file": "src/New.tsx", "line": 1, "kind": "tailwind palette class"}
    ]


def test_both_verifiers_are_registered():
    from life_graph.services.dev.verifiers import verifier_chain

    assert {"token_contrast", "no_raw_colors"} <= verifier_chain.names
