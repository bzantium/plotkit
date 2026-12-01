"""Before / after grouped bars with cap labels and a 2px gap between neighbors."""

import plotkit as pk
from _common import NOTE, main

NAME = "before_after"
TITLE = "Before / after grouped bars"
ALT = "Grouped bars: static shapes beat dynamic shapes at every batch size, from +46% at batch 8 to +86% at batch 64."
BATCH = [8, 16, 32, 64]
BEFORE = [610, 1040, 1690, 2210]
AFTER = [890, 1720, 2960, 4120]


def make():
    t = pk.current()
    fig, ax = pk.figure(
        (8, 4.6), title="Static shapes nearly double throughput at batch 64",
        subtitle="Tokens/s per chip before and after padding every batch to a fixed length",
        note=NOTE,
    )  # fmt: skip
    pk.style_axes(ax, "Tokens/s per chip")
    pk.category_axis(ax, BATCH, "Per-chip batch")
    ax.set_ylim(0, 4600)
    w, gap = pk.bar_width(ax, 22), pk.bar_width(ax, 2)
    rows = [("Dynamic shapes", BEFORE, t.gray), ("Static shapes", AFTER, t.blue)]
    for j, (_, vals, color) in enumerate(rows):
        off = (j - 0.5) * (w + gap)
        for i, v in enumerate(vals):
            pk.bar(ax, i + off, v, w, color)
    # Label selectively: the "after" cap carries its value and the change; the axis carries the rest.
    for i, (a, b) in enumerate(zip(BEFORE, AFTER)):
        x = i + 0.5 * (w + gap)
        pk.value_label(ax, f"{b:,}", (x, b))
        pk.value_label(ax, f"+{100 * (b / a - 1):.0f}%", (x, b), 0, 16, color=t.ink2)
    pk.legend(ax, [(lab, c) for lab, _, c in rows], loc="upper left")
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
