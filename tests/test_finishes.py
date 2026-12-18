"""Finishes and the raster compositor: determinism, sizes, palettes, and the card-size check on
every cover in examples/covers.py (drawn at ss=1, half resolution, to keep CI fast)."""

import importlib
import pathlib
import sys

import numpy as np
import pytest
from PIL import Image

import plotkit as pk
from plotkit import cover_raster as cr

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "examples"))
covers = importlib.import_module("finishes")


def _small_riso(seed, ss=1):
    pr = pk.Press("riso", seed=seed, ss=ss)
    c = pr.c
    pr.add("key", np.clip(c.rect(20, 20, 60, 40, r=2) - c.rect(22, 22, 56, 36, r=1), 0, 1))
    pr.add("fill", pr.screen(0.4, "fill") * c.rect(20, 20, 60, 40))
    pr.add("accent", c.rect(30, 30, 20, 20, r=1))
    return pr


def _small_lit(seed, ss=1):
    st = pk.Stage("lit", seed=seed, ss=ss)
    P = st.iso()
    st.box(P, 0, 0, 0, 40, 12, 5)
    st.box(P, 2, 2, 5, 15, 8, 3, color=st.finish.accent, emission=1.0)
    return st


# --- compositor ----------------------------------------------------------------------------------


@pytest.mark.parametrize("make", [_small_riso, _small_lit])
def test_same_seed_same_pixels(make):
    a = np.asarray(make(3).image())
    b = np.asarray(make(3).image())
    assert np.array_equal(a, b)


@pytest.mark.parametrize("make", [_small_riso, _small_lit])
def test_other_seed_other_grain(make):
    a = np.asarray(make(3).image(), np.int16)
    b = np.asarray(make(4).image(), np.int16)
    assert np.abs(a - b).mean() > 0.3


@pytest.mark.parametrize("ss", [1, 2])
def test_canvas_size_and_output(ss, tmp_path):
    c = cr.Canvas("#123456", ss=ss)
    assert c.img.shape == (900 * ss, 1600 * ss, 3)
    png = c.save(tmp_path / "c.png")
    jpg = c.save(tmp_path / "c.jpg")
    assert Image.open(png).size == Image.open(jpg).size == (1600, 900)
    assert Image.open(jpg).format == "JPEG"


def test_save_cover_takes_a_press(tmp_path):
    path = pk.save_cover(_small_riso(1), tmp_path / "c.png")
    assert Image.open(path).size == (1600, 900)


def test_masks_are_in_cover_units():
    c = cr.Canvas(ss=1)
    m = c.rect(10, 20, 30, 40)
    assert m.sum() == pytest.approx(30 * 40 * 100, rel=0.01)  # 100 px per square unit
    assert m[900 - 21 * 10, 11 * 10] == 1 and m[900 - 70 * 10, 50 * 10] == 0  # y up
    thin = c.rects([(10, 10, 0.05, 20)])  # half a pixel wide still covers half a pixel
    assert thin.sum() == pytest.approx(0.5 * 200, rel=0.05)


def test_blend_modes():
    c = cr.Canvas("#808080", ss=1)
    one = c.full(1.0)
    c.paint(one, "#ffffff", mode="multiply")
    assert np.allclose(c.img, 128 / 255, atol=1e-3)  # white ink prints nothing
    c.paint(one, "#000000", mode="screen")
    assert np.allclose(c.img, 128 / 255, atol=1e-3)  # black light adds nothing
    with pytest.raises(ValueError):
        c.paint(one, "#000000", mode="overlay")


def test_gaussian_keeps_mass_and_blurs():
    a = np.zeros((101, 101), np.float32)
    a[50, 50] = 1
    b = cr.gaussian(a, 4)
    assert b.sum() == pytest.approx(1, abs=1e-3)
    assert b[50, 54] == pytest.approx(b[50, 50] * np.exp(-0.5), rel=0.02)


def test_halftone_coverage_matches_tone():
    c = cr.Canvas(ss=1)
    for tone in (0.1, 0.3, 0.5):
        assert cr.halftone(c, tone, angle=15, cell=1.1).mean() == pytest.approx(tone, abs=0.03)
    assert cr.halftone(c, 1.0).mean() > 0.99  # dark tones merge into solid


def test_terrain_is_deterministic_and_normalized():
    a = cr.terrain((60, 80), seed=2)
    assert a.min() == 0 and a.max() == pytest.approx(1)
    assert np.array_equal(a, cr.terrain((60, 80), seed=2))


def test_cast_shadow_falls_away_from_the_light():
    z = np.zeros((40, 80), np.float32)
    z[:, 38:42] = 1  # a wall running north-south
    sh = cr.cast_shadow(z, 1.0, 5.0, toward=(-1, 0), alt=30, soft=0)  # light from the west
    # height 5 at 30 degrees: about 8.7 cells of shadow east of the wall, none to the west
    assert sh[20, 45] > 0.5 and sh[20, 55] == 0 and sh[20, 30] == 0


# --- finishes ------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", [n for n, f in pk.FINISHES.items() if f.kind == "riso"])
def test_riso_inks_read_on_paper(name):
    f = pk.FINISHES[name]
    assert pk.contrast(f.key, f.ground) >= 3.0, name  # structure carries the drawing
    assert pk.contrast(f.accent, f.ground) >= 2.0, name
    assert set(f.inks) == {"key", "accent", "fill"}


@pytest.mark.parametrize("name", [n for n, f in pk.FINISHES.items() if f.kind == "lit"])
def test_lit_glow_reads_on_sky(name):
    f = pk.FINISHES[name]
    assert pk.contrast(f.accent, f.ground) >= 6.0, name
    assert pk.contrast(f.accent, f.sky) >= 4.0, name


def test_default_and_pick_finish():
    assert pk.DEFAULT_FINISH == "riso"
    assert pk.pick_finish() == "riso"
    assert pk.pick_finish(["riso", "lit"]) == "riso-teal"
    assert pk.pick_finish(["riso-teal", "riso"]) == "riso-plum"
    assert pk.pick_finish(["riso"], kind="lit") == "lit"
    assert pk.pick_finish(["lit"], kind="lit") == "lit-dawn"


def test_wrong_finish_kind():
    with pytest.raises(ValueError, match="riso"):
        pk.Press("lit")
    with pytest.raises(ValueError, match="lit"):
        pk.Stage("riso")
    with pytest.raises(ValueError, match="riso-teal"):
        pk.get_finish("nope")


def test_old_surface_api_still_works(tmp_path):
    fig, _ax, s = pk.cover_canvas("paper")
    assert s is pk.SURFACES["paper"] and pk.get_surface("night").name == "night"
    assert Image.open(pk.save_cover(fig, tmp_path / "c.png")).size == (1600, 900)


# --- the card check ------------------------------------------------------------------------------


def test_card_check_fails_a_muddy_cover():
    c = cr.Canvas("#2a3a30", ss=1)
    c.paint(c.rect(40, 30, 80, 30), "#3a4a40")  # a slightly lighter shape on a dark ground
    r = pk.card_check(c)
    assert not r.ok and r.figure_contrast < 40 and "FAIL" in str(r)


def test_card_check_passes_a_clear_cover():
    c = cr.Canvas("#e8ebec", ss=1)
    c.paint(c.rect(30, 20, 100, 50), "#0078bf")
    assert pk.card_check(c).ok


def test_card_check_cli(tmp_path, capsys):
    p = cr.Canvas("#e8ebec", ss=1).save(tmp_path / "blank.png")
    assert cr.main(["check", p]) == 1  # nothing on the paper
    assert "figure_area" in capsys.readouterr().out


@pytest.fixture(scope="module")
def rendered(tmp_path_factory):
    out = tmp_path_factory.mktemp("covers")
    return {name: fn(ss=1, **kw).save(out / f"{name}.png") for name, fn, kw, _ in covers.COVERS}


@pytest.mark.parametrize("name", [c[0] for c in covers.COVERS])
def test_gallery_cover_is_1600x900_and_reads_at_card_size(name, rendered):
    im = Image.open(rendered[name])
    assert im.size == (1600, 900)
    r = pk.card_check(im)
    assert r.ok, f"{name}: {r}"


def test_card_sheet(rendered, tmp_path):
    items = [(p, n) for n, p in list(rendered.items())[:2]]
    out = pk.card_sheet(items, tmp_path / "s.png")
    w, h = Image.open(out).size
    assert w == 18 * 3 + 760 + 360 and h > 2 * 427
