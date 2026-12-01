"""Stacked horizontal bars with 2px surface gaps; labels only where they fit."""

import plotkit as pk
from _common import NOTE, main

NAME = "stacked"
TITLE = "Stacked bars"
ALT = (
    "Stacked bars of step time: System C takes 157 ms per step, 47 ms of it host or idle time, against 106 ms for System A."
)
ROWS = ["System A", "System B", "System C"]
# ms per training step: compute, collectives, host / idle
PARTS = [(88, 14, 4), (90, 16, 11), (92, 18, 47)]


def make():
    t = pk.current()
    fig, ax = pk.figure(
        "blog", height=3.6, title="System C spends a third of each step waiting on the host",
        subtitle="Time per training step (ms) for three systems, split by what the device was doing",
        note=NOTE, left=1.6, right=0.6, top=1.25, bottom=0.15,
    )  # fmt: skip
    pk.bare_axes(ax)
    ax.set_xticks([])
    n = len(ROWS)
    ax.set_ylim(n - 0.5, -0.5)
    ax.set_xlim(0, max(map(sum, PARTS)) * 1.1)
    ax.set_yticks(range(n), ROWS, color=t.ink, fontsize=pk.fs(9.5))
    colors = [t.blue, t.orange, t.gray]
    h = pk.bar_width(ax, 24, "y")
    for i, vals in enumerate(PARTS):
        spans = pk.stacked_bar(ax, i, vals, colors, h, horizontal=True)
        for (a, b), v, c in zip(spans, vals, colors):
            pk.label_inside(ax, f"{v}", a, b, i, c)
        pk.value_label(ax, f"{sum(vals)} ms", (sum(vals), i), 8, 0, ha="left", va="center",
                       size=9.5)  # fmt: skip
    pk.legend(
        ax, [("Compute", t.blue), ("Collectives", t.orange), ("Host / idle", t.gray)],
        loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, fontsize=9,
    )  # fmt: skip
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
