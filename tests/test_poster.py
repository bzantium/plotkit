"""Poster covers: palettes hold their roles, the grid adds up, every template and redrawn post
renders 1600 x 900 with no words and passes the card check."""

import importlib
import pathlib
import sys

import pytest
from PIL import Image

import plotkit as pk
from plotkit import poster as ps

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "examples"))
covers = importlib.import_module("covers")


@pytest.mark.parametrize("name", sorted(ps.PALETTES))
def test_palette_roles(name):
    p = ps.PALETTES[name]
    assert pk.contrast(p.ink, p.ground) >= 7, name  # the drawing
    assert pk.contrast(p.accent, p.ground) >= 3, name  # the one thing pops
    assert 1.1 <= pk.contrast(p.tone, p.ground) <= 1.6, name  # quiet: felt, not seen


def test_grid_adds_up():
    g = ps.GRID
    assert g.x(0) == g.margin and g.x(12) == pytest.approx(ps.W - g.margin)
    assert g.y(6) == pytest.approx(ps.H - g.margin)
    assert g.w(12) == pytest.approx(ps.W - 2 * g.margin)
    assert g.x(3) + g.w(3) + g.gutter == pytest.approx(g.x(6))


def test_unknown_palette():
    with pytest.raises(ValueError, match="swiss"):
        ps.get_palette("nope")


CASES = [(f"template-{n}", fn) for n, fn in covers.TEMPLATE_EXAMPLES] + [
    (f"post-{n}", fn) for n, fn, _, _ in covers.POSTS
]


@pytest.mark.parametrize("name,fn", CASES, ids=[c[0] for c in CASES])
def test_cover_is_wordless_and_reads_at_card_size(name, fn, tmp_path):
    fig = fn()
    assert not any(ax.texts for ax in fig.axes) and not fig.texts, name  # F10: no words
    path = pk.save_cover(fig, tmp_path / "c.png")
    assert Image.open(path).size == (1600, 900)
    r = pk.card_check(path)
    assert r.ok, f"{name}: {r}"


def test_outline_corners_are_exact():
    _, ax, p = ps.canvas("swiss")
    ps.outline(ax, 10, 10, 50, 30, p.ink)
    assert len(ax.patches) == 4  # four bars, no stroked path whose joins can miss
