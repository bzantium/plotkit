"""Slope chart: before -> after per item; one story hue, the rest gray with direct labels."""

import plotkit as pk
from _common import NOTE, main

NAME = "slope"
TITLE = "Slope chart"
ALT = "Slope chart: the MoE model's utilization rises from 22% to 41%, the largest gain of five models."
ROWS = [  # (name, before MFU %, after MFU %, role)
    ("MoE 16B", 22, 41, "blue"),
    ("Llama 8B", 38, 52, "gray"),
    ("Gemma 2B", 31, 35, "gray"),
    ("ViT-L", 45, 47, "gray"),
    ("T5 3B", 27, 30, "gray"),
]


def make():
    t = pk.current()
    fig, ax = pk.figure(
        "narrow", title="The MoE model gained the most",
        subtitle="Model FLOPs utilization (%) on v6e-8,\nbefore and after the sharding rewrite",
        note=NOTE, left=0.75, right=1.55, bottom=0.35, top=1.2,
    )  # fmt: skip
    pk.style_axes(ax, grid=None, yfmt=None, baseline=False)
    ax.set_yticks([])
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(18, 56)
    ax.set_xticks([0, 1], ["Before", "After"])
    ax.tick_params(axis="x", labelfontfamily=pk.SANS, labelcolor=t.ink2, labelsize=pk.fs(9.5))
    ax.xaxis.set_ticks_position("top")
    for name, a, b, role in sorted(ROWS, key=lambda r: r[3] == "blue"):
        c = getattr(t, role)
        pk.line(ax, [0, 1], [a, b], c, z=6 if role == "blue" else 3)
        pk.value_label(ax, f"{a}%", (0, a), -10, 0, ha="right", va="center", size=9)
        pk.value_label(ax, f"{b}%", (1, b), 10, 0, ha="left", va="center", size=9)
        story = role == "blue"
        pk.value_label(ax, name, (1, b), 42, 0, ha="left", va="center", size=9.5,
                       color=t.ink if story else t.ink2, weight="semibold" if story else "normal")  # fmt: skip
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
