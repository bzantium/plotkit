"""Line sweep: x = problem sizes, a few series, legend + end labels, a reference line."""

import plotkit as pk
from _common import NOTE, main

NAME = "line_sweep"
TITLE = "Line sweep"
ALT = (
    "Lines over matrix size: Systems A and B approach the 900 TFLOP/s peak at large sizes and end close together; System C trails, most at small sizes."
)
SIZES = [512, 1024, 2048, 4096, 8192]
SERIES = [  # (label, theme slot, TFLOP/s per size)
    ("System A", "blue", [41, 214, 618, 796, 842]),
    ("System B", "orange", [33, 176, 540, 738, 816]),
    ("System C", "aqua", [9, 61, 236, 452, 610]),
]
PEAK = 900


def make():
    t = pk.current()
    fig, ax = pk.figure(
        "blog", title="System C trails most at small sizes",
        subtitle="Throughput (TFLOP/s) of three systems on an N x N x N matrix multiply, by N",
        note=NOTE, right=1.25,
    )  # fmt: skip
    pk.style_axes(ax, "TFLOP/s")
    pk.category_axis(ax, [f"{s:,}" for s in SIZES], "Matrix size N")
    ax.set_ylim(0, 1000)
    ax.axhline(PEAK, color=t.axis, lw=pk.fs(1), zorder=2)
    pk.value_label(ax, f"Hardware peak {PEAK}", (-0.45, PEAK), 0, 4, ha="left", color=t.ink2)
    xs = range(len(SIZES))
    for i, (lab, slot, ys) in enumerate(SERIES):
        pk.line(ax, xs, ys, getattr(t, slot), lab, f"{ys[-1]:,}", z=3 + 2 * (2 - i))
    ax.legend(loc="upper left", bbox_to_anchor=(0, 0.9))
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
