"""Small-multiple panels: one panel per sequence length, before vs after (README-banner style)."""

import plotkit as pk
from _common import NOTE, main

NAME = "small_multiples"
TITLE = "Small multiples"
ALT = (
    "Four panels by input length: the tuned version's speedup over the baseline grows from 1.1x at 512 tokens to 3.5x at 32,768."
)
SEQ = [512, 2048, 8192, 32768]
BEFORE = [3120, 2480, 1310, 420]
AFTER = [3410, 3150, 2390, 1460]


def make():
    t = pk.current()
    fig, axes = pk.figure(
        "banner", ncols=4, title="The tuned version's lead grows with input length",
        subtitle="Throughput (items/s) of the baseline and the tuned version, one panel per input length", note=NOTE,
        left=0.2, right=0.2, bottom=0.12, top=1.05, wspace=0.14,
    )  # fmt: skip
    pk.legend(
        fig, [("Baseline", t.gray), ("Tuned", t.blue)], loc="upper right",
        bbox_to_anchor=(0.99, 1 - pk.fs(0.62) / fig.get_figheight()), ncol=2, fontsize=8.5,
    )  # fmt: skip
    for ax, s, a, b in zip(axes, SEQ, BEFORE, AFTER):
        pk.bare_axes(ax)
        ax.set_xticks([])
        ax.set_yticks([])
        top = max(BEFORE + AFTER)
        ax.set_xlim(0, top * 1.02)
        ax.set_ylim(2.2, -1.1)
        ax.text(0, -0.75, f"{s:,} tokens", fontsize=pk.fs(9), color=t.ink2, va="center")
        ax.text(top * 1.02, -0.75, f"{b / a:.1f}x", fontsize=pk.fs(11), color=t.ink, va="center",
                ha="right", weight="semibold", fontfamily=pk.MONO)  # fmt: skip
        h = pk.bar_width(ax, 22, "y")
        for y, v, col in ((0.2, a, t.gray), (1.35, b, t.blue)):
            pk.bar(ax, y, v, h, col, horizontal=True)
            if not pk.label_inside(ax, f"{v:,}", 0, v, y, col, ha="left"):
                pk.value_label(ax, f"{v:,}", (v, y), 5, 0, ha="left", va="center", size=8)
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
