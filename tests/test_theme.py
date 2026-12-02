"""Theme switching is scoped: rcParams and the active theme are restored on exit."""

import matplotlib
import pytest

import plotkit as pk


def _snapshot():
    keys = ["font.family", "text.color", "axes.facecolor", "figure.facecolor", "xtick.color",
            "axes.prop_cycle", "savefig.dpi"]  # fmt: skip
    return {k: matplotlib.rcParams[k] for k in keys}


def test_theme_restores_rcparams():
    before = _snapshot()
    with pk.theme("dark") as t:
        assert t is pk.DARK
        assert pk.current() is pk.DARK
        assert matplotlib.rcParams["axes.facecolor"] == pk.DARK.bg
        assert matplotlib.rcParams["font.family"] == ["Geist"]
    assert _snapshot() == before
    assert pk.current() is pk.LIGHT


def test_nested_themes():
    with pk.theme("dark"):
        with pk.theme("light"):
            assert matplotlib.rcParams["figure.facecolor"] == pk.LIGHT.bg
        assert pk.current() is pk.DARK
        assert matplotlib.rcParams["figure.facecolor"] == pk.DARK.bg


def test_restored_after_exception():
    before = _snapshot()
    with pytest.raises(RuntimeError):
        with pk.theme("dark"):
            raise RuntimeError
    assert _snapshot() == before
    assert pk.current() is pk.LIGHT


def test_render_both_restores_rcparams(tmp_path):
    before = _snapshot()

    def fig():
        f, ax = pk.figure((4, 3), title="t")
        pk.bar(ax, 0, 1, 0.3, pk.current().blue)
        return f

    pk.render_both(fig, "x", tmp_path, alt="A bar.")
    assert _snapshot() == before


def test_aliases_and_env(monkeypatch):
    assert pk.get_theme("brand_dark") is pk.DARK
    monkeypatch.setenv("PLOTKIT_THEME", "dark")
    assert pk.get_theme(None) is pk.DARK
    with pytest.raises(ValueError):
        pk.get_theme("sepia")


def test_fonts_registered():
    from matplotlib import font_manager

    pk.register_fonts()
    names = {f.name for f in font_manager.fontManager.ttflist}
    assert {"Geist", "Geist Mono"} <= names


def test_numeric_labels():
    for s in ["4,937", "+58%", "2.4x", "4,937  +58%", "106 ms", "0.95-1.96 ms"]:
        assert pk.is_numeric(s), s
    for s in ["fwd", "Step 2", "JAX jit"]:
        assert not pk.is_numeric(s), s


def test_text_on_picks_readable_ink():
    for t in (pk.LIGHT, pk.DARK):
        for c in t.series + (t.gray,):
            assert pk.contrast(pk.text_on(c), c) >= 4.5, (t.name, c)


def test_render_both_requires_alt(tmp_path):
    with pytest.raises(TypeError):
        pk.render_both(lambda: None, "x", tmp_path)
    with pytest.raises(ValueError):
        pk.render_both(lambda: None, "x", tmp_path, alt="  ")


def test_snippets():
    r = pk.Rendered("fig", 'Bars "A" & [B]', ("fig.png", "fig-dark.png"))
    assert r.picture("img/") == (
        '<picture><source media="(prefers-color-scheme: dark)" srcset="img/fig-dark.png">'
        '<img alt="Bars &quot;A&quot; &amp; [B]" src="img/fig.png"></picture>'
    )
    assert r.markdown() == (
        '![Bars "A" & \\[B\\]](fig.png#gh-light-mode-only)\n'
        '![Bars "A" & \\[B\\]](fig-dark.png#gh-dark-mode-only)'
    )
    assert list(r) == ["fig.png", "fig-dark.png"]


def test_end_labels_spread_apart_and_stay_ink(tmp_path):
    with pk.theme("light") as t:
        fig, ax = pk.figure((6, 4), title="t")
        ax.set_xlim(0, 2)
        ax.set_ylim(0, 100)
        for y, c in ((50, t.blue), (50.5, t.orange), (51, t.aqua), (10, t.gray)):
            pk.line(ax, [0, 1], [0, y], c, end_label=f"{y}")
        pk.spread_labels(fig)
        anns = [a for a in ax.texts if hasattr(a, "_plotkit_end")]
        fig.canvas.draw()
        from matplotlib.text import Text

        boxes = sorted((Text.get_window_extent(a) for a in anns[:3]), key=lambda b: b.y0)
        for lo, hi in zip(boxes, boxes[1:]):
            assert hi.y0 >= lo.y1 - 1  # no overlap (1px antialias slack)
        assert all(a.get_color() == t.ink for a in anns)
        assert anns[3].xyann[1] == 0 and not anns[3].arrow_patch.get_visible()
        assert any(a.arrow_patch.get_visible() for a in anns[:3])


@pytest.mark.parametrize("size", sorted(pk.SIZES))
def test_size_presets_give_fixed_pixels(size, tmp_path):
    from matplotlib import image

    def fig():
        f, ax = pk.figure(size, title="A long title that does not change the canvas size")
        ax.set_ylabel("a very long y label " * 3)
        return f

    path = pk.render(fig, "s", tmp_path)
    h, w = image.imread(path).shape[:2]
    if tuple(int(v) for v in matplotlib.__version__.split(".")[:2]) >= (3, 11):
        assert (w, h) == pk.size_px(size)
    else:  # matplotlib 3.8 truncates e.g. 4.6in x 200dpi = 919.999... to 919 instead of rounding
        ew, eh = pk.size_px(size)
        assert ew - 1 <= w <= ew and eh - 1 <= h <= eh


def test_height_override_keeps_width():
    assert pk.resolve_size("blog", 3.9) == (8.0, 3.9)
    assert pk.size_px("wide", 3.9) == (1800, 780)
    assert pk.resolve_size((5, 2)) == (5.0, 2.0)
    with pytest.raises(ValueError):
        pk.resolve_size("poster")


def test_talk_context_scales_and_restores():
    before = _snapshot()
    base_font = matplotlib.rcParams["font.size"]
    with pk.theme("dark", context="talk") as t:
        assert t.scale == 1.5 and t.name == "dark" and t.is_dark
        assert matplotlib.rcParams["axes.facecolor"] == pk.DARK.bg
        with pk.theme("light"):
            assert pk.fs(10) == 10
        assert pk.fs(10) == 15
        fig, ax = pk.figure("slide", title="Title")
        assert fig.texts[0].get_fontsize() == 24  # 16pt title x 1.5
        assert matplotlib.rcParams["lines.linewidth"] == 3
    assert _snapshot() == before
    assert matplotlib.rcParams["font.size"] == base_font
    with pytest.raises(ValueError):
        with pk.theme("light", context="poster"):
            pass


def test_talk_slide_is_the_blog_figure_enlarged(tmp_path):
    """Header geometry and margins scale with the text, so layout fractions match."""

    def fig(size):
        f, ax = pk.figure(size, title="t", subtitle="s", note="n")
        return f

    with pk.theme("light"):
        paper = fig("blog").axes[0].get_position().bounds
    with pk.theme("light", context="talk"):
        talk = fig("slide").axes[0].get_position().bounds
    blog_w, slide_w = pk.SIZES["blog"][0], pk.SIZES["slide"][0]
    assert slide_w == 1.5 * blog_w
    assert talk[0] == pytest.approx(paper[0]) and talk[2] == pytest.approx(paper[2])


def test_svg_export_is_deterministic(tmp_path):
    import sys

    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "examples"))
    import timeline

    a = pk.render_both(timeline.make, "t", tmp_path / "a", alt="x", svg=True)
    b = pk.render_both(timeline.make, "t", tmp_path / "b", alt="x", svg=True)
    assert [p.rsplit("/", 1)[1] for p in a.svg_paths] == ["t.svg", "t-dark.svg"]
    for pa, pb in zip(a.svg_paths, b.svg_paths):
        da, db = open(pa, "rb").read(), open(pb, "rb").read()
        assert da == db
        assert b"<dc:date>" not in da
        assert b"<text" not in da and b"font-family" not in da  # glyphs are paths
    assert 'srcset="t-dark.svg"' in a.picture(ext="svg")


def test_callouts_do_not_overlap():
    pytest.importorskip("adjustText")
    from matplotlib.text import Text

    with pk.theme("light") as t:
        fig, ax = pk.figure("blog", title="t")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        pts = [(5, 5, "alpha 1.2"), (5.1, 5.1, "beta 3.4"), (5.2, 4.9, "gamma 5.6")]
        for x, y, _ in pts:
            pk.dot(ax, x, y, t.blue)
        texts = pk.callouts(ax, pts)
        fig.canvas.draw()
        boxes = [Text.get_window_extent(tx) for tx in texts]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                assert not a.overlaps(b)
        assert all(tx.get_color() == t.ink for tx in texts)


def test_nan_and_inf_do_not_crash_save(tmp_path):
    import math

    def fig():
        t = pk.current()
        f, ax = pk.figure("blog", title="t")
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 10)
        pk.line(ax, [0, 1, 2, 3], [1, 2, 3, math.nan], t.blue, "a", "nan end")
        pk.line(ax, [0, 1, 2, 3], [1, math.inf, 3, 4], t.orange, "b", "4")
        pk.line(ax, [0, 1, 2, 3], [math.nan] * 4, t.aqua, "c", "never")
        assert pk.end_label_at(ax, "x", (math.nan, 1)) is None
        a = pk.end_label_at(ax, "y", (3, 4))
        a.xy = (3, math.nan)  # a label whose anchor went bad after creation is skipped
        return f

    pk.render_both(fig, "nan", tmp_path, alt="x")


@pytest.mark.parametrize("x0", [0.5 + k * 0.0125 for k in range(8)])
def test_end_labels_close_in_x_share_a_column(x0):
    """Ends 0.02 apart in x must be spread wherever they fall (no fixed column boundaries)."""
    from matplotlib.text import Text

    with pk.theme("light") as t:
        fig, ax = pk.figure("blog", title="t")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 100)
        pk.line(ax, [0, x0], [0, 50], t.blue, end_label="50.0")
        pk.line(ax, [0, x0 + 0.02], [0, 50.5], t.orange, end_label="50.5")
        pk.spread_labels(fig)
        fig.canvas.draw()
        a, b = sorted((Text.get_window_extent(x) for x in ax.texts if hasattr(x, "_plotkit_end")),
                      key=lambda bb: bb.y0)  # fmt: skip
        assert b.y0 >= a.y1 - 0.5  # stacked, at most touching


def test_canvas_honors_preset_height():
    with pk.theme("light"):
        assert tuple(pk.canvas(title="t")[0].get_size_inches()) == pk.SIZES["diagram"]
        assert tuple(pk.canvas("square", title="t")[0].get_size_inches()) == pk.SIZES["square"]
        assert tuple(pk.canvas("wide", height=3.9, title="t")[0].get_size_inches()) == (9.0, 3.9)


def test_rendered_snippets_follow_what_was_rendered(tmp_path):
    def fig():
        return pk.figure("blog", title="t")[0]

    only_dark = pk.render_both(fig, "f", tmp_path, alt="A chart", themes=("dark",))
    assert len(only_dark) == 1 and only_dark[0].endswith("f-dark.png")
    assert only_dark.picture() == '<img alt="A chart" src="f-dark.png">'
    assert only_dark.markdown() == "![A chart](f-dark.png)"
    with pytest.raises(ValueError):
        only_dark.picture(ext="svg")  # no SVG was rendered

    both = pk.render_both(fig, "f", tmp_path, alt="A [chart]", svg=True)
    assert both[0].endswith("f.png") and both[-1].endswith("f-dark.png") and len(both) == 2
    assert both.markdown("my figs (1)/", ext="svg") == (
        "![A \\[chart\\]](my%20figs%20%281%29/f.svg#gh-light-mode-only)\n"
        "![A \\[chart\\]](my%20figs%20%281%29/f-dark.svg#gh-dark-mode-only)"
    )
    assert 'srcset="a%20b/f-dark.png"' in both.picture("a b/")
    assert 'src="x%22%3E%3Cimg/f.png"' in both.picture('x"><img/')  # prefix stays inside src


def test_talk_context_warns_on_narrow_figures():
    import warnings

    with pk.theme("light", context="talk"):
        with pytest.warns(UserWarning, match="size='slide'"):
            pk.figure("blog", title="t")
        with pytest.warns(UserWarning):
            pk.canvas(title="t")
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            pk.figure("slide", title="t")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pk.theme("light"):
            pk.figure("blog", title="t")


def test_deprecated_figsize_and_dot_area():
    with pk.theme("light"):
        with pytest.warns(DeprecationWarning, match="size="):
            fig, ax = pk.figure(figsize=(5, 3), title="t")
        assert tuple(fig.get_size_inches()) == (5.0, 3.0)
        with pytest.warns(DeprecationWarning):
            assert tuple(pk.canvas(figsize=(6, 2), title="t")[0].get_size_inches()) == (6.0, 2.0)
        with pytest.warns(DeprecationWarning, match="diameter"):
            pk.dot(ax, 0, 0, "#000000", size=64)
        assert ax.collections[-1].get_sizes()[0] == pytest.approx(64)


def test_version():
    import importlib.metadata

    assert pk.__version__ == "0.4.0" == importlib.metadata.version("plotkit")
