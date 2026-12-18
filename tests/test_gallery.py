"""Every gallery example renders a non-empty light and dark PNG."""

import importlib
import pathlib
import sys

import pytest

EXAMPLES = pathlib.Path(__file__).resolve().parents[1] / "examples"
sys.path.insert(0, str(EXAMPLES))

import render_all  # noqa: E402

import plotkit as pk  # noqa: E402


@pytest.mark.parametrize("name", render_all.EXAMPLES)
def test_example_renders_both_themes(name, tmp_path):
    mod = importlib.import_module(name)
    paths = list(pk.render_both(mod.make, mod.NAME, tmp_path, alt=mod.ALT))
    assert [pathlib.Path(p).name for p in paths] == [f"{mod.NAME}.png", f"{mod.NAME}-dark.png"]
    for p in map(pathlib.Path, paths):
        data = p.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n", p
        assert len(data) > 10_000, p


def test_every_example_is_listed():
    scripts = {p.stem for p in EXAMPLES.glob("*.py")} - {"_common", "render_all", "covers", "layouts", "finishes", "animation"}
    assert scripts == set(render_all.EXAMPLES)


def test_light_and_dark_differ(tmp_path):
    mod = importlib.import_module("journey")
    rendered = pk.render_both(mod.make, "j", tmp_path, alt="x")
    light, dark = (pathlib.Path(p).read_bytes() for p in rendered)
    assert light != dark


@pytest.mark.parametrize("name", render_all.EXAMPLES)
def test_readme_shows_every_example_with_its_alt(name):
    """The README gallery uses the exact <picture> snippet render_both produces."""
    mod = importlib.import_module(name)
    readme = (EXAMPLES.parent / "README.md").read_text()
    files = (f"{mod.NAME}.png", f"{mod.NAME}-dark.png")
    snippet = pk.Rendered(mod.NAME, " ".join(mod.ALT.split()), files).picture("gallery/")
    assert snippet in readme
