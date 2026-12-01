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
