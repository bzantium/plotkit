"""Dot / range: median dot with a min-max track per category, two series."""

import plotkit as pk
from _common import NOTE, main

NAME = "dot_range"
TITLE = "Dot / range"
ALT = (
    "Dot and range per op: medians are close for both systems; System B's all-reduce ranges from 0.95 to 1.96 ms, much wider than System A's."
)
OPS = ["Attention", "MLP", "Matmul 4k", "All-reduce 64 MB", "LayerNorm"]
# (min, median, max) in ms over 20 runs
SYS_A = [(2.02, 2.11, 2.24), (1.78, 1.84, 1.93), (1.18, 1.21, 1.27), (0.92, 0.98, 1.11), (0.21, 0.23, 0.27)]
SYS_B = [(2.10, 2.26, 2.61), (1.81, 1.90, 2.08), (1.20, 1.24, 1.34), (0.95, 1.18, 1.96), (0.24, 0.31, 0.52)]


def make():
    t = pk.current()
    fig, ax = pk.figure(
        "blog", height=4.4, title="Similar medians, a wider tail on the collective",
        subtitle="Per-op time (ms) over 20 runs for two systems: median (dot) and min-max (track)",
        note=NOTE, left=1.55,
    )  # fmt: skip
    pk.style_axes(ax, None, "Device time (ms)", grid="x", yfmt=None, xfmt="{:.1f}",
                  baseline=False)  # fmt: skip
    ax.set_xlim(0, 2.8)
    pk.category_axis(ax, OPS, axis="y")
    ax.tick_params(axis="y", labelfontfamily=pk.SANS, labelcolor=t.ink, labelsize=pk.fs(9.5))
    for k, (data, c) in enumerate(((SYS_A, t.blue), (SYS_B, t.orange))):
        for i, (lo, mid, hi) in enumerate(data):
            pk.range_dot(ax, i + (k - 0.5) * 0.32, lo, mid, hi, c)
    lo, _, hi = SYS_B[3]
    pk.value_label(ax, f"{lo:.2f}-{hi:.2f} ms", (hi, 3 + 0.16), 8, 0, ha="left", va="center",
                   color=t.ink2)  # fmt: skip
    pk.legend(ax, [("System A", t.blue), ("System B", t.orange)], kind="dot", loc="lower right")
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
