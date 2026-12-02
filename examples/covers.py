"""Cover gallery: sixteen layouts on seven surfaces, each a made-up post (Example).

    python examples/covers.py [OUTDIR]     # gallery/covers/<name>.png and gallery/covers/sheet.png

Each function draws one layout. Copy the closest one into a post's cover.py and redraw the idea;
the labels and numbers here are placeholders, not results. No cover carries the post's title: the
title is printed next to the cover on the post, on cards and in link previews.
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle, Wedge
from matplotlib.transforms import Affine2D

import plotkit as pk

OUT = pathlib.Path(__file__).resolve().parents[1] / "gallery" / "covers"


def tag(ax, s, name: str) -> None:
    """Gallery only: says the drawing is a made-up example. A real post's cover has no tag."""
    pk.cover_label(ax, s, 152, 7, f"example | {name}", size=7, ha="right")


def panel():
    """The mechanism in a few cards across the frame. For one mechanism you can show side by side
    (shards, chips, workers, stages). Here one card's queue towers out of the frame."""
    fig, ax, s = pk.cover_canvas("paper")
    w, h, y0, busy = 26, 26, 12, 2
    xs = [80 - 2 * 31 + 2.5 + k * 31 for k in range(4)]
    idle = iter([1, 2, 1])  # tiles on the idle cards, left to right; the busy card's tower is below
    for k, cx in enumerate(xs):
        ax.add_patch(FancyBboxPatch((cx, y0), w, h, boxstyle="round,pad=0,rounding_size=2",
                                    facecolor=pk.shade(s.bg, 0.4), edgecolor=s.ink if k == busy else s.line,
                                    lw=1.5 if k == busy else 1, zorder=2))  # fmt: skip
        pk.cover_label(ax, s, cx + w / 2, y0 + 3.5, f"shard {k}", size=9, ha="center",
                       color=s.ink if k == busy else s.ink2)  # fmt: skip
        for i in range(0 if k == busy else next(idle)):
            ax.add_patch(FancyBboxPatch((cx + 3, y0 + 8 + i * 4.4), w - 6, 3.2,
                                        boxstyle="round,pad=0,rounding_size=0.9",
                                        facecolor=pk.shade(s.line, -0.08), lw=0, zorder=3))  # fmt: skip
    # the busy shard's queue: a tower of tiles that leaves the card and the frame
    cx = xs[busy] + w / 2
    n = 20
    for i in range(n):
        t = i / (n - 1)
        y = y0 + 8 + i * 4.2
        dx = 4 * math.sin(i * 0.55) * t  # the tower sways more as it climbs
        rot = 7 * math.sin(i * 0.9 + 1) * t
        tile = FancyBboxPatch((cx - 10 + dx, y), 20, 3.2, boxstyle="round,pad=0,rounding_size=0.9",
                              facecolor=pk.shade(s.accent, 0.5 * t), lw=0, zorder=4)  # fmt: skip
        tile.set_transform(Affine2D().rotate_deg_around(cx + dx, y + 1.6, rot) + ax.transData)
        ax.add_patch(tile)
    tag(ax, s, "panel")
    return fig


def hero_number():
    """One number fills the cover, with its unit as a short label and a small drawing of what it
    counts. For a post whose finding is a ratio or a count the reader will repeat."""
    fig, ax, s = pk.cover_canvas("paper")
    ax.text(6, 46, "12x", fontsize=205, weight="bold", color=s.ink, fontfamily=pk.SANS,
            va="center", ha="left", zorder=2)  # fmt: skip
    pk.cover_label(ax, s, 10, 14, "fewer compiles", size=14, color=s.ink2)
    # what the number counts: twelve compiles before, one after
    for i in range(12):
        x = 117 + (i % 4) * 8
        y = 66 - (i // 4) * 8
        ax.add_patch(FancyBboxPatch((x, y), 5.5, 5.5, boxstyle="round,pad=0,rounding_size=0.8",
                                    facecolor="none", edgecolor=s.line, lw=1.2, zorder=2))  # fmt: skip
    ax.add_patch(FancyArrowPatch((131.75, 47), (131.75, 33), arrowstyle="-|>", mutation_scale=10,
                                 color=s.ink2, lw=1.1, zorder=2))  # fmt: skip
    ax.add_patch(FancyBboxPatch((128, 20), 7.5, 7.5, boxstyle="round,pad=0,rounding_size=1",
                                facecolor=s.accent, lw=0, zorder=2))  # fmt: skip
    tag(ax, s, "hero number")
    return fig


def split():
    """Two halves on two surfaces. For a comparison post: the same thing, two ways. One short label
    per half names the side; the drawing carries the difference."""
    fig, ax, s = pk.cover_canvas("ink")
    left = pk.get_surface("indigo")
    ax.add_patch(Rectangle((0, 0), 80, 90, color=left.bg, zorder=0))
    # left: one fused block; right: many small ones
    ax.add_patch(FancyBboxPatch((20, 21), 40, 40, boxstyle="round,pad=0,rounding_size=2.5",
                                facecolor=left.ink, lw=0, zorder=2))  # fmt: skip
    rng = np.random.default_rng(7)
    for i in range(13):
        for j in range(13):
            if rng.random() < 0.78:
                ax.add_patch(Rectangle((100 + i * 3.1, 21 + j * 3.1), 2.2, 2.2, color=s.accent,
                                       zorder=2, alpha=0.55 + 0.45 * rng.random()))  # fmt: skip
    pk.cover_label(ax, left, 40, 72, "1 program", ha="center", size=13, color=left.ink)
    pk.cover_label(ax, s, 120, 72, "132 programs", ha="center", size=13, color=s.ink)
    tag(ax, s, "split")
    return fig


def field():
    """A full-bleed pattern where one region behaves differently. For a post about a change in
    behavior across a whole system (shapes settling, load evening out)."""
    fig, ax, s = pk.cover_canvas("ink")
    rng = np.random.default_rng(11)
    for x in np.arange(4, 160, 4):
        for y in np.arange(4, 90, 4):
            calm = x > 70 + 12 * math.sin(y / 14)
            a = 0.0 if calm else rng.normal(0, 0.9)
            L = 1.5
            col = s.accent if calm else s.line
            ax.plot([x - L * math.cos(a), x + L * math.cos(a)], [y - L * math.sin(a), y + L * math.sin(a)],
                    color=col, lw=1.6 if calm else 1.2, solid_capstyle="round", zorder=2)  # fmt: skip
    tag(ax, s, "field")
    return fig


def blueprint():
    """A technical drawing with dimension lines. For a post that takes one piece of hardware or
    one data structure apart."""
    fig, ax, s = pk.cover_canvas("blueprint", glow=(80, 45))
    pk.cover_grid(ax, s, step=5, major=4)
    n, c = 8, 7.6
    x0, y0 = 80 - n * c / 2, 45 - n * c / 2 - 4
    for i in range(n):
        for j in range(n):
            ax.add_patch(Rectangle((x0 + i * c + 0.9, y0 + j * c + 0.9), c - 1.8, c - 1.8,
                                   facecolor="none", edgecolor=s.ink, lw=1.1, zorder=3))  # fmt: skip
    for j in range(n):  # data flowing in from the left and the top
        y = y0 + j * c + c / 2
        ax.add_patch(FancyArrowPatch((x0 - 12, y), (x0 - 0.5, y), arrowstyle="-|>", mutation_scale=8,
                                     color=s.accent, lw=1.1, zorder=3))  # fmt: skip
    for i in range(n):
        x = x0 + i * c + c / 2
        ax.add_patch(FancyArrowPatch((x, y0 + n * c + 12), (x, y0 + n * c + 0.5), arrowstyle="-|>",
                                     mutation_scale=8, color=s.accent2, lw=1.1, zorder=3))  # fmt: skip
    top, right = y0 + n * c, x0 + n * c
    ax.plot([right + 5] * 2, [y0, top], color=s.ink2, lw=0.8, zorder=3)
    ax.plot([x0, right], [y0 - 5] * 2, color=s.ink2, lw=0.8, zorder=3)
    for yy in (y0, top):
        ax.plot([right + 3.5, right + 6.5], [yy, yy], color=s.ink2, lw=0.8, zorder=3)
    for xx in (x0, right):
        ax.plot([xx, xx], [y0 - 6.5, y0 - 3.5], color=s.ink2, lw=0.8, zorder=3)
    pk.cover_label(ax, s, right + 7.5, (y0 + top) / 2, "128", size=10, color=s.ink)
    pk.cover_label(ax, s, (x0 + right) / 2, y0 - 8.5, "128", size=10, color=s.ink, ha="center")
    tag(ax, s, "blueprint")
    return fig


def isometric():
    """Objects in isometric view. For layers, memory hierarchies, stacks of chips: things with a
    physical arrangement."""
    fig, ax, s = pk.cover_canvas("mint")
    layers = [("HBM", 34, 10, s.accent2), ("VMEM", 21, 8, s.accent), ("vregs", 10, 5, pk.shade(s.accent, -0.35))]
    y, cx = 11, 68  # the stack and its labels together sit on the center
    for k, (name, w, h, col) in enumerate(layers):
        pk.iso_box(ax, cx, y, w, w, h, top=pk.shade(col, 0.35), left=pk.shade(col, -0.1),
                   right=col)  # fmt: skip
        ly = y + w / 2 + h / 2  # level with the box's right corner
        ax.plot([cx + w * 0.87 + 2, 118], [ly, ly], color=s.ink2, lw=0.7, zorder=4)
        pk.cover_label(ax, s, 119.5, ly, name, size=11, color=s.ink)
        if k + 1 < len(layers):  # center the next, smaller box on this one's top, lifted apart
            y += h + w / 2 - layers[k + 1][1] / 2 + 7
    tag(ax, s, "isometric")
    return fig


def macro():
    """One element shown huge and cropped by the frame. For a single measurement (a utilization, a
    share of time) that should feel big."""
    fig, ax, s = pk.cover_canvas("night", glow=(110, 45))
    cx, cy, r = 112, 45, 70
    ax.add_patch(Wedge((cx, cy), r, 90 - 0.97 * 360, 90, width=15, color=s.accent, zorder=2))
    ax.add_patch(Wedge((cx, cy), r, 90, 90 + 0.03 * 360, width=15, color=s.line, zorder=2))
    for k in range(0, 100, 5):
        a = math.radians(90 - k * 3.6)
        r1, r2 = r - 18, r - (21.5 if k % 25 == 0 else 20)
        ax.plot([cx + r1 * math.cos(a), cx + r2 * math.cos(a)],
                [cy + r1 * math.sin(a), cy + r2 * math.sin(a)], color=s.ink2, lw=1, zorder=2)  # fmt: skip
    ax.text(cx, cy + 3, "97%", fontsize=72, weight="bold", color=s.ink, fontfamily=pk.SANS,
            ha="center", va="center", zorder=4)  # fmt: skip
    pk.cover_label(ax, s, cx, cy - 12, "of the step, busy", size=12, ha="center")
    tag(ax, s, "macro")
    return fig


def type_only():
    """Type as the image: a word or line from the material itself (an error, a flag, a log line),
    oversized and bleeding off the frame. Never the post's title."""
    fig, ax, s = pk.cover_canvas("signal")
    ax.text(-3, -14, "OOM", fontsize=250, weight="bold", color=s.line, fontfamily=pk.SANS,
            ha="left", va="baseline", zorder=1)  # fmt: skip
    for i, line in enumerate(["step 0   compile   ok", "step 0   allocate  17.2G / 16.0G",
                              "RESOURCE_EXHAUSTED"]):  # fmt: skip
        pk.cover_label(ax, s, 10, 78 - i * 6, line, size=12, color=s.ink if i == 2 else s.ink2)
    tag(ax, s, "type")
    return fig


def flow():
    """Things moving through a channel that narrows. For a bottleneck, a queue, a choke point:
    the crowd before the gate and the trickle after it carry the idea."""
    fig, ax, s = pk.cover_canvas("mint")
    xs = np.linspace(0, 160, 400)
    half = 24 - 19 * np.exp(-(((xs - 86) / 9) ** 2))  # the channel's half width
    ax.fill_between(xs, 45 + half, 92, color=pk.shade(s.line, -0.05), lw=0, zorder=1)
    ax.fill_between(xs, -2, 45 - half, color=pk.shade(s.line, -0.05), lw=0, zorder=1)
    gate = np.abs(xs - 86) < 9
    for sign in (1, -1):
        ax.plot(xs, 45 + sign * half, color=s.ink2, lw=1, zorder=2)
        ax.plot(xs[gate], 45 + sign * half[gate], color=s.accent, lw=2.4, zorder=3)
    rng = np.random.default_rng(5)
    for _ in range(900):  # backed up before the gate: dense, packed against it
        x = 86 - 10 - rng.exponential(22)
        if x < -2:
            continue
        h = 24 - 19 * math.exp(-(((x - 86) / 9) ** 2)) - 1.6
        ax.add_patch(Circle((x, 45 + rng.uniform(-h, h)), 0.9, color=s.ink2, alpha=0.75, lw=0,
                            zorder=2))  # fmt: skip
    for _ in range(24):  # through it: a thin line of them, spreading out
        x = rng.uniform(80, 158)
        h = 24 - 19 * math.exp(-(((x - 86) / 9) ** 2)) - 1.6
        ax.add_patch(Circle((x, 45 + rng.uniform(-h, h) * 0.6), 0.9, color=s.accent, lw=0,
                            zorder=3))  # fmt: skip
    tag(ax, s, "flow")
    return fig


def timeline():
    """Lanes of work over time, where the gaps are the story. For launch overhead, idle time,
    stalls: one lane runs solid, the others are chopped up by the same work split apart."""
    fig, ax, s = pk.cover_canvas("ink")
    x0, x1, lane, gap_y = 8, 152, 7, 4
    rng = np.random.default_rng(2)
    for k, pieces in enumerate([1, 6, 24, 70, 160]):
        y = 70 - k * (lane + gap_y)
        work = (x1 - x0) * 0.55  # the same amount of work in every lane
        if pieces == 1:
            ax.add_patch(FancyBboxPatch((x0, y), work, lane, boxstyle="round,pad=0,rounding_size=1",
                                        facecolor=s.accent, lw=0, zorder=2))  # fmt: skip
            continue
        gaps = rng.uniform(0.4, 1.6, pieces - 1)
        gaps *= ((x1 - x0) - work) * min(1, pieces / 70) / gaps.sum()  # more pieces, more gap
        sizes = rng.uniform(0.5, 1.5, pieces)
        sizes *= work / sizes.sum()
        x = x0
        for i in range(pieces):
            ax.add_patch(Rectangle((x, y), sizes[i], lane, color=s.ink2, alpha=0.85, lw=0,
                                   zorder=2))  # fmt: skip
            x += sizes[i] + (gaps[i] if i < pieces - 1 else 0)
    ax.plot([x0, x1], [12, 12], color=s.line, lw=1, zorder=1)
    for x in np.linspace(x0, x1, 9):
        ax.plot([x, x], [11, 13], color=s.line, lw=1, zorder=1)
    tag(ax, s, "timeline")
    return fig


def waffle():
    """A share as units out of a hundred. For a percentage or a fraction the reader should count,
    when a ring or a bar would feel abstract."""
    fig, ax, s = pk.cover_canvas("paper")
    n, c, share = 10, 7.4, 37
    x0, y0 = 80 - n * c / 2, 45 - n * c / 2
    for k in range(n * n):
        i, j = k % n, k // n
        on = k < share
        ax.add_patch(FancyBboxPatch((x0 + i * c + 0.6, y0 + (n - 1 - j) * c + 0.6), c - 1.2, c - 1.2,
                                    boxstyle="round,pad=0,rounding_size=1.1",
                                    facecolor=s.accent if on else "none",
                                    edgecolor="none" if on else s.line, lw=1.2,
                                    zorder=2))  # fmt: skip
    pk.cover_label(ax, s, x0 + n * c + 5, y0 + (n - 4) * c + c / 2, "37 of 100", size=12,
                   color=s.ink)  # fmt: skip
    tag(ax, s, "waffle")
    return fig


def graph():
    """Nodes and edges with one path lit. For routing, dependencies, a call graph: a router and its
    experts, a scheduler and its workers, the one path that mattered."""
    fig, ax, s = pk.cover_canvas("night", glow=(40, 45))
    src = (34, 45)
    dst = [(122, 12 + k * 9.4) for k in range(8)]
    lit = {2, 5}
    for k, (x, y) in enumerate(dst):
        on = k in lit
        xs = np.linspace(src[0], x, 60)
        t = (xs - src[0]) / (x - src[0])
        ys = src[1] + (y - src[1]) * (3 * t**2 - 2 * t**3)  # an S-curve, flat at both ends
        ax.plot(xs, ys, color=s.accent if on else s.line, lw=2.4 if on else 1.2, zorder=3 if on else 2)
        ax.add_patch(FancyBboxPatch((x, y - 3), 16, 6, boxstyle="round,pad=0,rounding_size=1.5",
                                    facecolor=s.accent if on else s.bg,
                                    edgecolor=s.accent if on else s.line, lw=1.2,
                                    zorder=4))  # fmt: skip
    ax.add_patch(Circle(src, 6, facecolor=s.ink, lw=0, zorder=4))
    for k in range(7):  # tokens waiting at the router
        ax.add_patch(Circle((12 + k * 2.6, 45), 0.9, color=s.ink2, lw=0, zorder=4))
    tag(ax, s, "graph")
    return fig


def zoom():
    """A long strip of small parts with one stretch magnified. For a detail that only shows up
    close: one slow kernel in a trace, one bad row in a table, one layer out of many."""
    fig, ax, s = pk.cover_canvas("blueprint", glow=(80, 60))
    pk.cover_grid(ax, s, step=5, major=4)
    n, x0, y0, c = 72, 8, 14, 2.0
    hot = 41
    for i in range(n):
        ax.add_patch(Rectangle((x0 + i * c + 0.25, y0), c - 0.5, 6,
                               color=s.accent if i == hot else s.line, lw=0, zorder=3))  # fmt: skip
    lo, hi = 37, 46  # the magnified stretch
    ax.add_patch(Rectangle((x0 + lo * c - 0.5, y0 - 1.5), (hi - lo) * c + 1, 9, facecolor="none",
                           edgecolor=s.ink, lw=1, zorder=4))  # fmt: skip
    bx0, bx1, by = 30, 130, 36
    big = (bx1 - bx0) / (hi - lo)
    for i in range(lo, hi):
        hgt = 34 if i == hot else 18 + 6 * math.sin(i * 1.7)
        ax.add_patch(Rectangle((bx0 + (i - lo) * big + 1, by), big - 2, hgt,
                               facecolor=s.accent if i == hot else "none",
                               edgecolor=s.accent if i == hot else s.ink, lw=1.1,
                               zorder=4))  # fmt: skip
    for xa, xb in ((x0 + lo * c - 0.5, bx0), (x0 + hi * c + 0.5, bx1)):
        ax.plot([xa, xb], [y0 + 7.5, by], color=s.ink2, lw=0.8, ls=(0, (2, 2)), zorder=3)
    tag(ax, s, "zoom")
    return fig


def converge():
    """Many paths that end in the same place (or start in one and spread). For runs that agree, a
    loss that converges, settings that don't matter; or, reversed, for one change that splits them."""
    fig, ax, s = pk.cover_canvas("indigo", glow=(130, 45))
    xs = np.linspace(8, 140, 200)
    rng = np.random.default_rng(9)
    for k in range(28):
        start = rng.uniform(8, 82)
        wob = rng.uniform(1, 4)
        t = (xs - xs[0]) / (xs[-1] - xs[0])
        ys = 45 + (start - 45) * (1 - t) ** 2.2 + wob * np.sin(xs / rng.uniform(5, 9)) * (1 - t)
        ax.plot(xs, ys, color=s.line if k else s.accent, lw=1.1 if k else 2.6,
                alpha=0.9 if k else 1, zorder=3 if k == 0 else 2)  # fmt: skip
    ax.add_patch(Circle((140, 45), 2.2, color=s.ink, lw=0, zorder=4))
    tag(ax, s, "converge")
    return fig


def ruler():
    """Two lengths at true scale on one ruler. For before and after, or two sizes: drawn to scale,
    the difference needs no number."""
    fig, ax, s = pk.cover_canvas("signal")
    x0, unit = 10, 140 / 40  # the ruler runs 0..40 (example units)
    ax.plot([x0, x0 + 40 * unit], [20, 20], color=s.ink, lw=1.2, zorder=3)
    for v in range(41):
        h = 4 if v % 10 == 0 else (2.5 if v % 5 == 0 else 1.5)
        ax.plot([x0 + v * unit] * 2, [20, 20 + h], color=s.ink, lw=1, zorder=3)
        if v % 10 == 0:
            pk.cover_label(ax, s, x0 + v * unit, 14, f"{v}", size=10, ha="center", color=s.ink)
    for y, length, col, name in ((58, 38.0, s.ink, "before"), (40, 9.5, s.accent, "after")):
        ax.add_patch(FancyBboxPatch((x0, y), length * unit, 10, boxstyle="round,pad=0,rounding_size=1.5",
                                    facecolor=col, lw=0, zorder=2))  # fmt: skip
        pk.cover_label(ax, s, x0, y + 14, name, size=11, color=s.ink)
    tag(ax, s, "ruler")
    return fig


def outlier():
    """A cloud of similar points and one far from it. For the run that didn't fit, the request that
    took 40 times longer, the chip that ran hot."""
    fig, ax, s = pk.cover_canvas("ink")
    rng = np.random.default_rng(13)
    pts = rng.normal(0, 1, (420, 2)) * [13, 9] + [52, 40]
    for x, y in pts:
        ax.add_patch(Circle((x, y), 0.85, color=s.ink2, alpha=0.6, lw=0, zorder=2))
    ox, oy = 128, 68
    ax.add_patch(Circle((ox, oy), 1.6, color=s.accent, lw=0, zorder=3))
    for r, a in ((4.5, 0.8), (8, 0.45), (12, 0.2)):
        ax.add_patch(Circle((ox, oy), r, facecolor="none", edgecolor=s.accent, alpha=a, lw=1,
                            zorder=3))  # fmt: skip
    tag(ax, s, "outlier")
    return fig


COVERS = [panel, hero_number, split, field, blueprint, isometric, macro, type_only,
          flow, timeline, waffle, graph, zoom, converge, ruler, outlier]


def render_all(out=OUT) -> list[str]:
    out = pathlib.Path(out)
    paths = [pk.save_cover(f(), out / f"{f.__name__}.png") for f in COVERS]
    pk.contact_sheet(paths, out / "sheet.png", cols=4, thumbs=False, letters=False)
    return paths


if __name__ == "__main__":
    for p in render_all(sys.argv[1] if len(sys.argv) > 1 else OUT):
        print("wrote", p)
