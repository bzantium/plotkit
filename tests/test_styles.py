"""The .mplstyle sheets carry the look on their own and agree with the Theme objects."""

import subprocess
import sys

import matplotlib
import pytest
from matplotlib.colors import to_hex

import plotkit as pk


@pytest.mark.parametrize("t", [pk.LIGHT, pk.DARK], ids=lambda t: t.name)
def test_style_colors_match_theme(t):
    from plotkit.theme import rc as theme_rc

    rc = theme_rc(t)
    hexes = lambda c: to_hex(c)  # noqa: E731
    assert hexes(rc["axes.facecolor"]) == t.bg == hexes(rc["figure.facecolor"])
    assert hexes(rc["text.color"]) == t.ink
    assert hexes(rc["axes.labelcolor"]) == t.ink2 == hexes(rc["xtick.color"])
    assert hexes(rc["grid.color"]) == t.grid
    assert hexes(rc["axes.edgecolor"]) == t.axis
    cycle = [hexes(c) for c in rc["axes.prop_cycle"].by_key()["color"]]
    assert tuple(cycle) == t.series
    assert rc["image.cmap"] == f"plotkit_seq_{t.name}"


def test_theme_applies_style_sheets():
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
