"""Horizontal "journey" bars: one metric after each optimization step (gemma4-moe-tpu style)."""

import plotkit as pk
from _common import NOTE, main

NAME = "journey"
TITLE = "Journey bars"
ALT = "Horizontal bars: tokens/s per chip rises from 1,180 at the baseline to 4,350 after four optimization steps (3.7x)."
STEPS = [
    ("Baseline: eager PyTorch on TPU", 1180, "gray"),
    ("torch.compile, static shapes", 2410, "blue"),
    ("bf16 params, fp32 master weights", 3020, "blue"),
    ("Fused attention kernel", 3870, "blue"),
    ("Per-chip batch 16 -> 32", 4350, "blue"),
]


def make():
    t = pk.current()
    base, last = STEPS[0][1], STEPS[-1][1]
    fig, ax = pk.figure(
        "blog", height=3.9, title=f"From {base:,} to {last:,} tokens/s per chip",
        subtitle="Training throughput after each step, one v6e chip, 1B-parameter decoder, seq 2,048",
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
