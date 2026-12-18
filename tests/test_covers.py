"""Surfaces and diagram layouts (matplotlib on pk.cover_canvas): every surface reads, every layout
renders at 1600 x 900. The finished covers (riso, lit) are tested in test_finishes.py."""

import importlib
import pathlib
import sys

import pytest
from PIL import Image

import plotkit as pk

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "examples"))
covers = importlib.import_module("layouts")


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


@pytest.mark.parametrize("fn", covers.LAYOUTS, ids=lambda f: f.__name__)
def test_cover_renders_1600x900(fn, tmp_path):
    path = pk.save_cover(fn(), tmp_path / "c.png")
    assert Image.open(path).size == (1600, 900)


def test_unknown_surface():
    with pytest.raises(ValueError, match="paper"):
        pk.cover_canvas("nope")


def test_contact_sheet(tmp_path):
    paths = [pk.save_cover(f(), tmp_path / f"{f.__name__}.png") for f in covers.LAYOUTS[:3]]
    out = pk.contact_sheet(paths, tmp_path / "sheet.png")
    assert Image.open(out).size[0] > 1600


def test_save_cover_ignores_tight_bbox_rc(tmp_path):
    import matplotlib

    with matplotlib.rc_context({"savefig.bbox": "tight", "savefig.transparent": True}):
        path = pk.save_cover(covers.type_only(), tmp_path / "c.png")  # its type bleeds off the frame
    im = Image.open(path)
    assert im.size == (1600, 900)
    assert im.convert("RGBA").getpixel((800, 450))[3] == 255


@pytest.mark.parametrize("cols", [1, 2, 3])
def test_contact_sheet_thumbs_are_card_size(cols, tmp_path, monkeypatch):
    paths = [pk.save_cover(f(), tmp_path / f"{f.__name__}.png") for f in covers.LAYOUTS[:2]]
    widths = []
    real = __import__("matplotlib.figure", fromlist=["Figure"]).Figure.add_axes

    def spy(self, rect, *a, **k):
        widths.append(rect[2] * self.get_figwidth() * 200)
        return real(self, rect, *a, **k)

    monkeypatch.setattr("matplotlib.figure.Figure.add_axes", spy)
    pk.contact_sheet(paths, tmp_path / "sheet.png", cols=cols)
    assert widths[-1] == pytest.approx(390)


def test_contact_sheet_title_adds_a_caption_row(tmp_path):
    paths = [pk.save_cover(f(), tmp_path / f"{f.__name__}.png") for f in covers.LAYOUTS[:2]]
    plain = Image.open(pk.contact_sheet(paths, tmp_path / "a.png")).size
    titled = Image.open(pk.contact_sheet(paths, tmp_path / "b.png", title="A Post Title")).size
    assert titled[0] == plain[0] and titled[1] > plain[1]
    long = "A Much Longer Post Title That Would Run Past the Edge of One Card Thumbnail " * 2
    longer = Image.open(pk.contact_sheet(paths, tmp_path / "c.png", title=long)).size
    assert longer[0] == plain[0] and longer[1] > titled[1]


def test_cover_message_box_and_size(tmp_path):
    fig, ax, s = pk.cover_canvas("ink")
    pk.cover_message(ax, s, 10, 78, "one page,\nmany round trips", box=True)
    text = ax.texts[-1]
    assert text.get_fontsize() == 20 and text.get_bbox_patch() is not None
    assert Image.open(pk.save_cover(fig, tmp_path / "c.png")).size == (1600, 900)


def test_contact_sheet_takes_one_title_per_cover(tmp_path):
    paths = [pk.save_cover(f(), tmp_path / f"{f.__name__}.png") for f in covers.LAYOUTS[:2]]
    out = pk.contact_sheet(paths, tmp_path / "s.png", title=["First Post", "Second Post"])
    assert Image.open(out).size[0] > 1600
