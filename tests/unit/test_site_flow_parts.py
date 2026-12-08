"""The site flow's text rules and file handling (services/dev/site), without a database."""

from __future__ import annotations

import io
import json

import pytest

from life_graph.services.dev.site import create, critic, fonts, shots, steps, workspace


def review(score=8, stands=True, serious=False):
    weak = [{"where": "top", "problem": "dull", "fix": "redraw it", "serious": serious}]
    return {"score": score, "stands_beside": stands, "verdict": "v", "good": ["g"],
            "weaknesses": weak}  # fmt: skip


def site_answer(**over):
    site = {
        "name": "N", "audience": "parents", "goal": "visit", "distinctive": "d", "voice": "v",
        "languages": ["Tamil"], "key_page": "visit",
        "pages": [{"slug": "home", "title": "Home", "purpose": "p"},
                  {"slug": "Visit", "title": "Visit", "purpose": "p"}],
        "admired": [{"name": "x", "url": "https://example.org/", "why": "w"},
                    {"name": "bad", "url": "http://10.0.0.1/", "why": "w"}],
    }  # fmt: skip
    return f"```json\n{json.dumps({'site': {**site, **over}})}\n```"


def test_critic_reads_and_decides():
    answer = {"works": {"a": review(), "b": review(5, False, True)}, "ranking": ["a", "b", "z"]}
    got = critic.parse(f"```json\n{json.dumps(answer)}\n```", ["a", "b"])
    assert got["ranking"] == ["a", "b"]
    assert critic.passes(got["works"]["a"])
    assert not critic.passes(got["works"]["b"])
    assert "SERIOUS. top: dull Fix: redraw it" in critic.fixes(got["works"]["b"])
    with pytest.raises(critic.CriticFormatError):
        critic.parse("no json", ["a"])
    with pytest.raises(critic.CriticFormatError):
        critic.parse(json.dumps(answer), ["a", "b", "c"])


def test_a_picture_for_the_critic_says_what_it_shows():
    image = pytest.importorskip("PIL.Image")
    plain = io.BytesIO()
    image.new("RGB", (390, 844), "white").save(plain, "JPEG")
    got = image.open(io.BytesIO(critic.labelled(plain.getvalue(), "WORK a - home-390-1")))
    assert got.size == (390, 884)
    assert got.getpixel((380, 10))[0] < 120


def test_brief_keeps_only_https_sites_and_needs_a_key_page():
    got = steps.read_site(site_answer())
    assert [a["name"] for a in got["admired"]] == ["x"]
    with pytest.raises(ValueError, match="key_page"):
        steps.read_site(site_answer(key_page="home"))
    with pytest.raises(ValueError, match="goal"):
        steps.read_site(site_answer(goal=""))


def test_copy_refuses_links_and_leaves_secrets(tmp_path):
    src, dest = tmp_path / "src", tmp_path / "dest"
    (src / "node_modules").mkdir(parents=True)
    (src / "node_modules" / "x.js").write_text("x")
    (src / ".env").write_text("S=1")
    (src / "index.html").write_text("hi")
    workspace.copy_plain(src, dest)
    assert [p.name for p in dest.rglob("*")] == ["index.html"]
    (src / "passwd").symlink_to("/etc/passwd")
    with pytest.raises(workspace.WorkspaceError):
        workspace.copy_plain(src, dest)


def test_single_file_holds_everything_local_and_nothing_outside(tmp_path):
    (tmp_path / "secret.png").write_bytes(b"secret")
    root = tmp_path / "site"
    (root / "fonts").mkdir(parents=True)
    (root / "fonts" / "f.woff2").write_bytes(b"font")
    (root / "fonts" / "fonts.css").write_text("@font-face{src:url(f.woff2)}")
    (root / "s.css").write_text('@import "fonts/fonts.css";\nb{background:url(p.svg#x)}')
    (root / "p.svg").write_text("<svg/>")
    (root / "m.js").write_text("let a = 1")
    (root / "index.html").write_text(
        '<link rel="stylesheet" href="s.css"><script src="m.js" defer></script>'
        '<img src="p.svg"><img src="../secret.png"><a href="#x">x</a>'
    )
    html = shots.single_file(root).decode()
    assert "data:font/woff2;base64,Zm9udA==" in html
    assert html.count("data:image/svg+xml") == 2
    assert 'src="data:text/javascript;base64,' in html
    assert 'src="../secret.png"' in html
    assert 'href="#x"' in html


def test_problems_are_named():
    page = {"id": "home", "width": 390, "shots": [], "errors": [], "failed": [], "bytes": 3_000_000,
            "broken": ["/x"], "axe": ["Contrast"], "facts": {"overflow": 9, "images": []}}  # fmt: skip
    text = "\n".join(shots.problems([page]))
    for part in ("3.0 MB", "link goes nowhere: /x", "sideways by 9px", "accessibility: Contrast"):
        assert part in text


def test_fonts_keep_latin_and_tamil_only():
    sheet = "".join(
        f"@font-face {{ font-family: 'X'; src: url(./files/x-{s}-wght-normal.woff2) format('w'); }}"
        for s in ("latin", "latin-ext", "tamil", "cyrillic")
    )
    files = {f"x-{s}-wght-normal.woff2": b"f" for s in ("latin", "latin-ext", "tamil", "cyrillic")}
    css, used = fonts.faces({"index.css": sheet.encode(), **files}, variable=True)
    assert used == {"x-latin-wght-normal.woff2", "x-tamil-wght-normal.woff2"}
    assert "url(x-tamil-wght-normal.woff2)" in css


def test_default_name():
    assert create.default_name("A website for a school in a town") == "Website for a school"
