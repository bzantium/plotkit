"""Line sweep: x = problem sizes, a few series, legend + end labels, a reference line."""

import plotkit as pk
from _common import NOTE, main

NAME = "line_sweep"
TITLE = "Line sweep"
ALT = "Lines over matrix size: all three systems approach the 918 TFLOP/s peak at large sizes; eager mode trails most at small sizes."
SIZES = [512, 1024, 2048, 4096, 8192]
SERIES = [  # (label, theme slot, TFLOP/s per size)
    ("jax.jit", "blue", [41, 214, 618, 796, 842]),
    ("torch_tpu compiled", "orange", [33, 176, 540, 744, 829]),
    ("torch_tpu eager", "aqua", [9, 61, 236, 452, 610]),
]
PEAK = 918


def make():
    t = pk.current()
    fig, ax = pk.figure(
        "blog", title="Eager dispatch costs most at small matmuls",
        subtitle="bf16 square matmul, TFLOP/s on one v6e chip, by matrix size (N x N x N)",
        note=NOTE, right=1.25,
    )  # fmt: skip
    pk.style_axes(ax, "TFLOP/s")
    pk.category_axis(ax, [f"{s:,}" for s in SIZES], "Matrix size N")
    ax.set_ylim(0, 1000)
    ax.axhline(PEAK, color=t.axis, lw=pk.fs(1), zorder=2)
    pk.value_label(ax, f"v6e peak {PEAK}", (-0.45, PEAK), 0, 4, ha="left", color=t.ink2)
    xs = range(len(SIZES))
    for i, (lab, slot, ys) in enumerate(SERIES):
        pk.line(ax, xs, ys, getattr(t, slot), lab, f"{ys[-1]:,}", z=3 + 2 * (2 - i))
    ax.legend(loc="upper left", bbox_to_anchor=(0, 0.9))
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
