"""Horizontal "journey" bars: one metric after each optimization step (gemma4-moe-tpu style)."""

import plotkit as pk
from _common import NOTE, main

NAME = "journey"
TITLE = "Journey bars"
ALT = (
    "Horizontal bars: throughput rises from 1,180 items/s at the baseline to 4,350 after four changes (3.7x)."
)
STEPS = [
    ("Baseline", 1180, "gray"),
    ("Change A: compile the step", 2410, "blue"),
    ("Change B: lower precision", 3020, "blue"),
    ("Change C: fused kernel", 3870, "blue"),
    ("Change D: batch 16 -> 32", 4350, "blue"),
]


def make():
    t = pk.current()
    base, last = STEPS[0][1], STEPS[-1][1]
    fig, ax = pk.figure(
        "blog", height=3.9, title=f"From {base:,} to {last:,} items/s in four changes",
        subtitle="Throughput (items/s) after each change, applied in order, against the baseline",
        note=NOTE, left=2.75, right=0.3, bottom=0.15,
    )  # fmt: skip
    n = len(STEPS)
    ax.set_ylim(n - 0.5, -0.5)
    ax.set_xlim(0, last * 1.22)
    pk.bare_axes(ax)
    ax.set_xticks([])
    ax.set_yticks(range(n), [s for s, _, _ in STEPS], color=t.ink, fontsize=pk.fs(9.5))
    h = pk.bar_width(ax, 22, "y")
    for i, (_, v, c) in enumerate(STEPS):
        pk.bar(ax, i, v, h, getattr(t, c), horizontal=True)
        gain = "" if i == 0 else f"  {v / base:.1f}x"
        pk.value_label(ax, f"{v:,}{gain}", (v, i), 8, 0, ha="left", va="center", size=9.5)
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
