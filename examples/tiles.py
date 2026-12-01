"""Box / tile diagram: padded vs packed sequences in 512-token rows (gemma4-moe-tpu style)."""

from matplotlib.lines import Line2D

import plotkit as pk
from _common import main

NAME = "tiles"
TITLE = "Tile diagram"
ALT = "Tile diagram: padding four sequences to 512-token rows computes 2,048 tokens; packing them back to back computes 1,536, one row fewer."
LENS = [300, 180, 460, 120]  # one batch, four sequences
ROW = 512


def make():
    t = pk.current()
    fig, ax = pk.canvas(
        "wide", height=3.9, title="Packing four sequences saves a whole row of compute",
        subtitle="Four sequences (1,060 tokens) in 512-token rows; illustrative lengths",
        bottom=0.45,
    )  # fmt: skip
    s = 92 / (len(LENS) * ROW)
    # Padded: each sequence owns a row.
    y = 6.4
    ax.text(4, y + 2.25, "Padded: one 512-token row per sequence", fontsize=9.5, color=t.ink,
            va="bottom")  # fmt: skip
    ax.text(96, y + 2.25, "2,048 computed, 48% padding", fontsize=9, color=t.ink2,
            va="bottom", ha="right")  # fmt: skip
    for i, n in enumerate(LENS):
        x = 4 + i * ROW * s
        pk.tile(ax, x, y, ROW * s - 0.4, 1.9, t.gray, alpha=0.55)
        pk.tile(ax, x, y, n * s, 1.9, t.blue)
    # Packed: back to back, rows still 512 wide.
    y = 1.5
    ax.text(4, y + 2.25, "Packed: sequences back to back", fontsize=9.5, color=t.ink,
            va="bottom")  # fmt: skip
    ax.text(96, y + 2.25, "1,536 computed, 3 rows instead of 4", fontsize=9, color=t.ink2,
            va="bottom", ha="right")  # fmt: skip
    total = sum(LENS)
    for r in range(len(LENS)):
        x = 4 + r * ROW * s
        used = r * ROW < total
        pk.tile(ax, x, y, ROW * s - 0.4, 1.9, t.gray if used else t.grid,
                alpha=0.55 if used else 1.0)  # fmt: skip
    start = 0
    for n in LENS:  # one block per sequence, split at row edges, 2px gaps between sequences
        a, b = start, start + n
        cut = a
        while cut < b:
            edge = min(b, (cut // ROW + 1) * ROW)
            width = (edge - cut) * s - (0.4 if edge % ROW == 0 else 0.0)
            pk.tile(ax, 4 + cut * s, y, width, 1.9, t.blue)
            if edge == b and edge % ROW:  # a 2px surface gap between packed sequences
                pk.tile(ax, 4 + edge * s - 0.25, y, 0.25, 1.9, t.bg, z=4)
            cut = edge
        start = b
    handles = [
        Line2D([], [], marker="s", ls="", color=t.blue, markersize=9, label="real tokens"),
        Line2D([], [], marker="s", ls="", color=t.gray, alpha=0.55, markersize=9,
               label="computed, then masked"),
        Line2D([], [], marker="s", ls="", color=t.grid, markersize=9, label="not computed"),
    ]  # fmt: skip
    ax.legend(handles=handles, loc="upper right", bbox_to_anchor=(1.0, 0.02), ncol=3,
              fontsize=8.5, handletextpad=0.3)  # fmt: skip
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
