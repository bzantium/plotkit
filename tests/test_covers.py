"""Covers: every surface reads, every gallery cover renders at 1600 x 900."""

import importlib
import pathlib
import sys

import pytest
from PIL import Image

import plotkit as pk

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "examples"))
covers = importlib.import_module("covers")


@pytest.mark.parametrize("name", sorted(pk.SURFACES))
def test_surface_text_contrast(name):
    s = pk.SURFACES[name]
    assert pk.contrast(s.ink, s.bg) >= 7, name  # the title
    assert pk.contrast(s.ink2, s.bg) >= 4.5, name  # subtitle and labels


@pytest.mark.parametrize("name", sorted(pk.SURFACES))
def test_surface_accents_show(name):
    s = pk.SURFACES[name]
    assert pk.contrast(s.accent, s.bg) >= 1.8, name
    assert pk.contrast(s.accent2, s.bg) >= 1.8, name


@pytest.mark.parametrize("fn", covers.COVERS, ids=lambda f: f.__name__)
def test_cover_renders_1600x900(fn, tmp_path):
    path = pk.save_cover(fn(), tmp_path / "c.png")
    assert Image.open(path).size == (1600, 900)


def test_unknown_surface():
    with pytest.raises(ValueError, match="paper"):
        pk.cover_canvas("nope")


def test_contact_sheet(tmp_path):
    paths = [pk.save_cover(f(), tmp_path / f"{f.__name__}.png") for f in covers.COVERS[:3]]
    out = pk.contact_sheet(paths, tmp_path / "sheet.png")
    assert Image.open(out).size[0] > 1600
