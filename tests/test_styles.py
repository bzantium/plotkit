"""The .mplstyle sheets carry the look on their own and agree with the Theme objects."""

import subprocess
import sys

import matplotlib
import pytest
from matplotlib.colors import to_hex

import plotkit as pk


@pytest.mark.parametrize("t", [pk.LIGHT, pk.DARK], ids=lambda t: t.name)
def test_color_sheets_match_theme_fields(t):
    """light/dark.mplstyle (the plain-matplotlib path) say exactly what color_rc(t) says."""
    from plotkit.theme import sheet_rc

    sheet, overlay = sheet_rc(t.name), pk.color_rc(t)
    assert set(sheet) == set(overlay)
    for key, value in overlay.items():
        if key == "axes.prop_cycle":
            got = [to_hex(c) for c in sheet[key].by_key()["color"]]
            assert got == [to_hex(c) for c in value.by_key()["color"]] == list(t.series)
        elif key == "image.cmap":
            assert sheet[key] == f"plotkit_seq_{t.name}" == value
        else:
            v = sheet[key]
            v = v if str(v).startswith("#") else f"#{v}"  # sheets write hex without '#'
            assert to_hex(v) == to_hex(value), key


def test_custom_theme_with_new_name_and_color(tmp_path):
    import dataclasses

    sepia = dataclasses.replace(pk.LIGHT, name="sepia", bg="#fbf6ee", blue="#3b5bdb")
    with pk.theme(sepia) as t:
        assert t is sepia and not t.is_dark
        assert to_hex(matplotlib.rcParams["axes.prop_cycle"].by_key()["color"][0]) == "#3b5bdb"
        assert matplotlib.rcParams["axes.facecolor"] == "#fbf6ee"
    night = dataclasses.replace(pk.DARK, name="night", orange="#ff8800")
    assert night.is_dark and night.suffix == "-night"

    def fig():
        f, ax = pk.figure("blog", title="t")
        pk.line(ax, [0, 1], [0, 1], pk.current().orange, "o", "1")
        return f

    paths = list(pk.render_both(fig, "c", tmp_path, alt="x", themes=(sepia, night)))
    assert [p.rsplit("/", 1)[1] for p in paths] == ["c-sepia.png", "c-night.png"]


def test_theme_applies_base_sheet_and_colors():
    with pk.theme("dark"):
        assert matplotlib.rcParams["axes.grid"] is True
        assert matplotlib.rcParams["axes.spines.top"] is False
        assert matplotlib.rcParams["image.cmap"] == "plotkit_seq_dark"


def test_dotted_style_names_in_fresh_interpreter(tmp_path):
    """plt.style.use("plotkit.light") works without touching the API (fonts come from import)."""
    code = f"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
plt.style.use(["plotkit.base", "plotkit.dark"])
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [2, 1, 3]); ax.imshow([[0, 1], [2, 3]])
fig.savefig(r"{tmp_path / 'x.png'}")
assert font_manager.findfont("Geist", fallback_to_default=False).endswith(".ttf")
assert plt.rcParams["axes.facecolor"] == "#12151d"
print("ok")
"""
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "ok", out.stderr
    assert "findfont" not in out.stderr
