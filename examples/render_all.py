"""Render every gallery example, light and dark: python examples/render_all.py [OUTDIR]"""

from __future__ import annotations

import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import plotkit as pk  # noqa: E402
from _common import GALLERY  # noqa: E402

EXAMPLES = [
    "journey", "before_after", "small_multiples", "tiles", "line_sweep", "seed_band",
    "dot_range", "stacked", "slope", "heatmap", "timeline",
]  # fmt: skip


def render_all(outdir=GALLERY) -> list[str]:
    paths = []
    for name in EXAMPLES:
        mod = importlib.import_module(name)
        paths += pk.render_both(mod.make, mod.NAME, outdir)
    return paths


if __name__ == "__main__":
    for p in render_all(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else GALLERY):
        print("wrote", p)
