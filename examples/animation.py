"""Animation example: the same three jobs run one after another and pipelined, on one clock.

    python examples/animation.py [OUTDIR]   # gallery/animation/pipeline{,-dark}.{mp4,webm,png}

The pattern to copy: build the figure once, return (fig, update), and move artists in update(i).
Both sides share one clock and one scale, and each stage fills, eased, in its own slot, so the last
frame (the poster) shows where each schedule ends for anyone who doesn't see it move.
"""

from __future__ import annotations

import pathlib
import sys

from matplotlib.patches import Rectangle

import plotkit as pk

OUT = pathlib.Path(__file__).resolve().parents[1] / "gallery" / "animation"
STAGES = ["load", "compute", "store"]
JOBS, STAGE_T, FPU = 3, 4, 3  # jobs, clock units per stage, frames per clock unit


def schedule(pipelined: bool):
    """(job, stage, start, end) in clock units."""
    out = []
    for j in range(JOBS):
        for s in range(len(STAGES)):
            start = (j + s) * STAGE_T if pipelined else (j * len(STAGES) + s) * STAGE_T
            out.append((j, s, start, start + STAGE_T))
    return out


def pipeline():
    t = pk.current()
    fig, ax = pk.canvas("wide", height=4.2, title="Pipelining overlaps the stages of different jobs",
                        subtitle="Three jobs, three stages each, on one clock (example)")  # fmt: skip
    total = max(e for *_, e in schedule(False))
    x0, x1 = 14, 98
    unit = (x1 - x0) / total
    colors = [t.blue, t.aqua, t.gray]  # work keeps its own colors; the accent is not for areas
    rows = []
    for k, (name, piped, y0) in enumerate([("one after another", False, 6.2), ("pipelined", True, 1.6)]):
        ax.text(2, y0 + 2.6, name, fontsize=pk.fs(10), weight="semibold", color=t.ink)
        for s, stage in enumerate(STAGES):
            y = y0 + 1.6 - s * 0.8
            ax.text(x0 - 1, y + 0.3, stage, fontsize=pk.fs(8), color=t.ink2, ha="right", va="center")
            ax.plot([x0, x1], [y + 0.3, y + 0.3], color=t.grid, lw=1, zorder=1)
        boxes = []
        for j, s, start, end in schedule(piped):
            r = Rectangle((x0 + start * unit, y0 + 1.6 - s * 0.8), 0, 0.6, facecolor=colors[j], lw=0,
                          zorder=3)  # fmt: skip
            ax.add_patch(r)
            boxes.append((r, start, end))
        rows.append(boxes)

    def update(i):  # each stage is one beat: it fills, eased, over its own slot on the clock
        for boxes in rows:
            for r, start, end in boxes:
                r.set_width(pk.beat(i, start * FPU, (end - start) * FPU) * (end - start) * unit)

    return fig, update


def render(out=OUT):
    total = max(e for *_, e in schedule(False))
    return pk.animate(pipeline, "pipeline", out, frames=total * FPU + 1, fps=30, hold=1.5,
                      alt="Three three-stage jobs: run one after another they take 36 clock units; "
                          "pipelined, the stages overlap and the same jobs finish in 20 (example)")  # fmt: skip


if __name__ == "__main__":
    for p in render(sys.argv[1] if len(sys.argv) > 1 else OUT):
        print("wrote", p)
