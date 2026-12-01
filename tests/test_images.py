"""Pixel comparison of every gallery example, both themes, against tests/baseline/ (pytest-mpl).

    pytest                                   # compares (tests/conftest.py turns on --mpl)
    pytest tests/test_images.py --mpl-generate-path=tests/baseline   # regenerate after a deliberate change

Baselines are saved at 100 dpi to keep the repo small; the gallery is 200 dpi. The comparison
runs under matplotlib's "default" style (pytest-mpl's own default is "classic"), and each figure
is built and drawn inside ``pk.theme`` exactly as ``render_both`` does.
"""

import importlib
import pathlib
import sys

import pytest

pytest.importorskip("pytest_mpl", reason="image comparison needs pytest-mpl (uv sync --group dev)")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "examples"))

import render_all  # noqa: E402

import plotkit as pk  # noqa: E402


@pytest.mark.parametrize("theme_name", ["light", "dark"])
@pytest.mark.parametrize("name", render_all.EXAMPLES)
@pytest.mark.mpl_image_compare(
    baseline_dir="baseline", style="default", tolerance=1, savefig_kwargs={"dpi": 100}
)
def test_image(name, theme_name):
    mod = importlib.import_module(name)
    with pk.theme(theme_name):
        fig = pk.finalize(mod.make())
        fig.canvas.draw()  # tick labels are created at draw time: draw while the theme is active
    return fig
