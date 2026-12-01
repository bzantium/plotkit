"""Profiler-trace timeline: rows = framework modes, rectangles = XLA programs, step boundaries.

Shaped like an XProf trace-viewer view of the TPU "XLA Modules" line for three training steps.
"""

import numpy as np

import plotkit as pk
from _common import NOTE, main

NAME = "timeline"
TITLE = "Trace timeline"
ALT = (
    "Trace timeline: compiled System A runs one program per training step, compiled System B three, and eager System B hundreds of small ones."
)
XMAX = 140  # ms shown


def one_program():
    """One fused train_step program per step."""
    progs, steps, x = [], [], 0.0
    while x + 38 < XMAX:
        steps.append(x)
        progs.append((x, x + 38, "train_step"))
        x += 39.5
    return progs, steps


def three_graphs():
    """Separate forward, backward and optimizer graphs, with host gaps between them."""
    progs, steps, x = [], [], 0.0
    while x + 44 < XMAX:
        steps.append(x)
        for dur, name in ((13, "fwd"), (24, "bwd"), (3, "opt")):
            progs.append((x, x + dur, name))
            x += dur + 1.4
        x += 1.8
    return progs, steps


def per_op(seed=3):
    """Many small per-op programs with dispatch gaps."""
    rng = np.random.default_rng(seed)
    progs, steps, x = [], [], 0.0
    while x + 66 < XMAX:
        steps.append(x)
        end = x + 66
        while x < end - 1.5:
            d = float(rng.choice([0.4, 0.6, 0.9, 1.4, 2.2], p=[0.3, 0.25, 0.2, 0.15, 0.1]))
            progs.append((x, x + d, ""))
            x += d + float(rng.uniform(0.25, 0.8))
        x = end + 0.8
    return progs, steps


def make():
    t = pk.current()
    rows = [
        ("System A, compiled", t.blue, *one_program()),
        ("System B, compiled", t.orange, *three_graphs()),
        ("System B, eager", t.orange, *per_op()),
    ]
    fig, ax = pk.figure(
        "wide", height=3.9, title="One program per step compiled, hundreds in eager mode",
        subtitle="Device programs on one accelerator core over the first 140 ms of training (trace view)",
        note=NOTE + " fwd / bwd / opt: forward, backward and optimizer graphs.", left=1.6, right=1.15, top=1.3, bottom=0.6,
    )  # fmt: skip
    n = len(rows)
    ax.set_ylim(n - 0.45, -0.6)
    ax.set_xlim(0, XMAX)
    pk.style_axes(ax, None, "Time (ms)", grid=None, yfmt=None)
    ax.set_yticks(range(n), [r[0] for r in rows])
    ax.tick_params(axis="y", labelfontfamily=pk.SANS, labelcolor=t.ink, labelsize=pk.fs(9.5), pad=pk.fs(10))
    for i, (_, color, progs, steps) in enumerate(rows):
        pk.boundaries(ax, steps, [f"step {k + 1}" for k in range(len(steps))],
                      ymin=i - 0.42, ymax=i + 0.3)  # fmt: skip
        for a, b, name in progs:
            pk.span(ax, i, a, b, color, thick_px=18)
            if name:
                pk.label_inside(ax, name, a, b, i, color, pad_px=4, size=7.5)
        step_ms = steps[1] - steps[0] if len(steps) > 1 else progs[-1][1]
        ax.annotate(f"{step_ms:.1f} ms/step", (1, i), xycoords=("axes fraction", "data"),
                    xytext=(pk.fs(10), 0), textcoords="offset points", ha="left", va="center",
                    fontsize=pk.fs(9), color=t.ink, fontfamily=pk.MONO)  # fmt: skip
    pk.legend(ax, [("System A program", t.blue), ("System B program", t.orange)],
              loc="lower left", bbox_to_anchor=(0, 1.02), ncol=2, fontsize=9)  # fmt: skip
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
