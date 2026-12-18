"""Diagram layouts: twenty-four flat 16:9 layouts on seven surfaces, each a made-up post (Example).

    python examples/layouts.py [OUTDIR]    # gallery/layouts/<name>.png and gallery/layouts/sheet.png

These are diagram forms (a ruler, a waffle, a treemap, a flow) drawn with matplotlib on
``pk.cover_canvas`` and ``pk.SURFACES``. Use them for in-post illustrations, slides and the
*composition* of an idea. They are no longer post covers: a cover is drawn in a finish (riso or
lit) with ``plotkit.cover_raster``; see examples/covers.py. Labels, messages and numbers here are
placeholders, not results; TITLES are made up and only shown under each card in the sheet.
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle, Wedge
from matplotlib.transforms import Affine2D

import plotkit as pk

OUT = pathlib.Path(__file__).resolve().parents[1] / "gallery" / "layouts"


def tag(ax, s, name: str) -> None:
    """Gallery only: says the drawing is a made-up example. A real post's cover has no tag."""
    pk.cover_label(ax, s, 152, 7, f"example | {name}", size=7, ha="right")


def panel():
    """The mechanism in a few cards across the frame. For one mechanism you can show side by side
    (partitions, replicas, workers, stages). Here one hot partition's writes tower out of the frame."""
    fig, ax, s = pk.cover_canvas("paper")
    w, h, y0, busy = 26, 26, 12, 2
    xs = [80 - 2 * 31 + 2.5 + k * 31 for k in range(4)]
    idle = iter([1, 2, 1])  # tiles on the idle cards, left to right; the busy card's tower is below
    for k, cx in enumerate(xs):
        ax.add_patch(FancyBboxPatch((cx, y0), w, h, boxstyle="round,pad=0,rounding_size=2",
                                    facecolor=pk.shade(s.bg, 0.4), edgecolor=s.ink if k == busy else s.line,
                                    lw=1.5 if k == busy else 1, zorder=2))  # fmt: skip
        pk.cover_label(ax, s, cx + w / 2, y0 + 3.5, f"partition {k}", size=9, ha="center",
                       color=s.ink if k == busy else s.ink2)  # fmt: skip
        for i in range(0 if k == busy else next(idle)):
            ax.add_patch(FancyBboxPatch((cx + 3, y0 + 8 + i * 4.4), w - 6, 3.2,
                                        boxstyle="round,pad=0,rounding_size=0.9",
                                        facecolor=pk.shade(s.line, -0.08), lw=0, zorder=3))  # fmt: skip
    # the hot partition's queue: a tower of tiles that leaves the card and the frame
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
    pk.cover_message(ax, s, 10, 78, "one partition took\nevery write")
    tag(ax, s, "panel")
    return fig


def hero_number():
    """One number fills the cover, with its unit as a short label and a small drawing of what it
    counts. For a post whose finding is a ratio or a count the reader will repeat."""
    fig, ax, s = pk.cover_canvas("paper")
    ax.text(6, 46, "9x", fontsize=205, weight="bold", color=s.ink, fontfamily=pk.SANS,
            va="center", ha="left", zorder=2)  # fmt: skip
    pk.cover_message(ax, s, 10, 14, "9x smaller image, same app")
    # what the number counts: the old size as an outline, the new one filled, at true area (1/9)
    side = 36
    ax.add_patch(FancyBboxPatch((112, 24), side, side, boxstyle="round,pad=0,rounding_size=1.5",
                                facecolor="none", edgecolor=s.line, lw=1.4, ls=(0, (3, 2)),
                                zorder=2))  # fmt: skip
    ax.add_patch(FancyBboxPatch((112, 24), side / 3, side / 3, boxstyle="round,pad=0,rounding_size=1",
                                facecolor=s.accent, lw=0, zorder=3))  # fmt: skip
    tag(ax, s, "hero number")
    return fig


def split():
    """Two halves on two surfaces. For a comparison post: the same thing, two ways. One short label
    per half names the side; the drawing carries the difference."""
    fig, ax, s = pk.cover_canvas("ink")
    left = pk.get_surface("indigo")
    ax.add_patch(Rectangle((0, 0), 80, 90, color=left.bg, zorder=0))
    # left: one joined query; right: one small query per row
    ax.add_patch(FancyBboxPatch((20, 21), 40, 40, boxstyle="round,pad=0,rounding_size=2.5",
                                facecolor=left.ink, lw=0, zorder=2))  # fmt: skip
    rng = np.random.default_rng(7)
    for i in range(13):
        for j in range(13):
            if rng.random() < 0.78:
                ax.add_patch(Rectangle((100 + i * 3.1, 21 + j * 3.1), 2.2, 2.2, color=s.accent,
                                       zorder=2, alpha=0.55 + 0.45 * rng.random()))  # fmt: skip
    pk.cover_label(ax, left, 40, 72, "1 query", ha="center", size=13, color=left.ink)
    pk.cover_label(ax, s, 120, 72, "N+1 queries", ha="center", size=13, color=s.ink)
    pk.cover_message(ax, s, 120, 12, "one page, 101 round trips", ha="center", size=15)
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
    pk.cover_message(ax, s, 10, 12, "the same traffic, finally even", box=True)
    tag(ax, s, "field")
    return fig


def blueprint():
    """A technical drawing with dimension lines. For a post that takes one piece of hardware or
    one data structure apart: here a ring buffer, its slots, and where the two pointers are."""
    fig, ax, s = pk.cover_canvas("blueprint", glow=(80, 45))
    pk.cover_grid(ax, s, step=5, major=4)
    cx, cy, r, n = 80, 45, 30, 16
    tail, head = 3, 11  # filled slots run from tail to head
    for k in range(n):
        a0 = 90 - (k + 1) * 360 / n
        full = tail <= k < head
        ax.add_patch(Wedge((cx, cy), r, a0 + 1.2, a0 + 360 / n - 1.2, width=9,
                           facecolor=s.accent if full else "none", edgecolor=s.ink, lw=1.1,
                           zorder=3))  # fmt: skip
    for k, name, col in ((head, "head", s.accent2), (tail, "tail", s.ink)):
        a = math.radians(90 - k * 360 / n)
        x1, y1 = cx + (r + 2) * math.cos(a), cy + (r + 2) * math.sin(a)
        x2, y2 = cx + (r + 12) * math.cos(a), cy + (r + 12) * math.sin(a)
        ax.add_patch(FancyArrowPatch((x2, y2), (x1, y1), arrowstyle="-|>", mutation_scale=10,
                                     color=col, lw=1.3, zorder=4))  # fmt: skip
        pk.cover_label(ax, s, x2 + 2.5 * math.cos(a), y2 + 2.5 * math.sin(a), name, size=10,
                       ha="left" if math.cos(a) >= 0 else "right", color=s.ink)  # fmt: skip
    ax.plot([cx - r, cx + r], [cy - r - 6] * 2, color=s.ink2, lw=0.8, zorder=3)
    for x in (cx - r, cx + r):
        ax.plot([x, x], [cy - r - 7.5, cy - r - 4.5], color=s.ink2, lw=0.8, zorder=3)
    pk.cover_label(ax, s, cx, cy - r - 9.5, "16 slots x 4 KiB", size=10, ha="center", color=s.ink)
    pk.cover_message(ax, s, 10, 78, "head chases tail,\nnothing locks")
    tag(ax, s, "blueprint")
    return fig


def isometric():
    """Objects in isometric view. For layers, stacks, hierarchies: things with an arrangement.
    Here a container image: a big base, a thinner layer of dependencies, the app on top."""
    fig, ax, s = pk.cover_canvas("mint")
    layers = [("base image", 34, 10, s.accent2), ("deps", 21, 8, s.accent), ("app", 10, 5, pk.shade(s.accent, -0.35))]
    y, cx = 11, 68  # the stack and its labels together sit on the center
    for k, (name, w, h, col) in enumerate(layers):
        pk.iso_box(ax, cx, y, w, w, h, top=pk.shade(col, 0.35), left=pk.shade(col, -0.1),
                   right=col)  # fmt: skip
        ly = y + w / 2 + h / 2  # level with the box's right corner
        ax.plot([cx + w * 0.87 + 2, 118], [ly, ly], color=s.ink2, lw=0.7, zorder=4)
        pk.cover_label(ax, s, 119.5, ly, name, size=11, color=s.ink)
        if k + 1 < len(layers):  # center the next, smaller box on this one's top, lifted apart
            y += h + w / 2 - layers[k + 1][1] / 2 + 7
    pk.cover_message(ax, s, 10, 78, "only the top layer\nrebuilds")
    tag(ax, s, "isometric")
    return fig


def macro():
    """One element shown huge and cropped by the frame. For a single measurement (a hit rate, a
    utilization, a share of time) that should feel big."""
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
    pk.cover_message(ax, s, cx, cy - 13, "of reads served from cache", size=15, ha="center", color=s.ink2)
    tag(ax, s, "macro")
    return fig


def type_only():
    """Type as the image: a word or line from the material itself (an error, a flag, a log line),
    oversized and bleeding off the frame. Never the post's title."""
    fig, ax, s = pk.cover_canvas("signal")
    ax.text(-3, -14, "429", fontsize=250, weight="bold", color=s.line, fontfamily=pk.SANS,
            ha="left", va="baseline", zorder=1)  # fmt: skip
    for i, line in enumerate(["GET /search   200   41 ms", "GET /search   200   38 ms",
                              "GET /search   429   rate limited"]):  # fmt: skip
        pk.cover_label(ax, s, 10, 78 - i * 6, line, size=12, color=s.ink2)
    pk.cover_message(ax, s, 10, 52, "every third request, refused")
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
    pk.cover_message(ax, s, 10, 82, "a thousand requests, one lock")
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
    pk.cover_message(ax, s, 94, 73.5, "same work, scattered", size=15)
    tag(ax, s, "timeline")
    return fig


def waffle():
    """A share as units out of a hundred. For a percentage or a fraction the reader should count,
    when a ring or a bar would feel abstract."""
    fig, ax, s = pk.cover_canvas("paper")
    n, c, share = 10, 7.4, 37
    x0, y0 = 62 - n * c / 2, 45 - n * c / 2  # left of center, the message on the right
    for k in range(n * n):
        i, j = k % n, k // n
        on = k < share
        ax.add_patch(FancyBboxPatch((x0 + i * c + 0.6, y0 + (n - 1 - j) * c + 0.6), c - 1.2, c - 1.2,
                                    boxstyle="round,pad=0,rounding_size=1.1",
                                    facecolor=s.accent if on else "none",
                                    edgecolor="none" if on else s.line, lw=1.2,
                                    zorder=2))  # fmt: skip
    pk.cover_message(ax, s, x0 + n * c + 5, y0 + (n - 3.5) * c + c / 2,
                     "37 in 100 requests\ntake the slow path", size=15)  # fmt: skip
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
    pk.cover_message(ax, s, 10, 78, "each job lands on\n2 of 8 workers")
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
    pk.cover_message(ax, s, 10, 80, "one span out of 72")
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
    pk.cover_message(ax, s, 10, 80, "28 runs, one result")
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
    pk.cover_message(ax, s, 150, 80, "38 min to 9.5", ha="right")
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
    pk.cover_message(ax, s, 126, 56, "one request,\n40x the rest", ha="center", va="top")
    tag(ax, s, "outlier")
    return fig


def contour():
    """Topographic lines with one path across them. For a search over settings, an optimizer on a
    loss surface, a route that avoids the peaks: the terrain is the problem, the path the answer."""
    fig, ax, s = pk.cover_canvas("paper")
    x, y = np.meshgrid(np.linspace(0, 160, 320), np.linspace(0, 90, 180))
    z = (np.exp(-(((x - 46) / 26) ** 2 + ((y - 58) / 20) ** 2)) * 1.0
         + np.exp(-(((x - 112) / 22) ** 2 + ((y - 30) / 18) ** 2)) * 0.8
         - np.exp(-(((x - 128) / 16) ** 2 + ((y - 68) / 12) ** 2)) * 0.7)  # fmt: skip
    ax.contour(x, y, z, levels=22, colors=s.line, linewidths=1, zorder=1)
    path_x = np.linspace(14, 128, 80)
    path_y = 20 + 48 * ((path_x - 14) / 114) ** 1.6 + 6 * np.sin(path_x / 11)
    ax.plot(path_x, path_y, color=s.accent, lw=2.4, zorder=3)
    for px, py in zip(path_x[::10], path_y[::10]):
        ax.add_patch(Circle((px, py), 1.1, color=s.accent, lw=0, zorder=4))
    ax.add_patch(Circle((128, 68), 2.2, facecolor=s.bg, edgecolor=s.accent, lw=2, zorder=4))
    pk.cover_message(ax, s, 10, 80, "12 steps to the best setting", box=True)
    tag(ax, s, "contour")
    return fig


def orbit():
    """Rings at growing distance from a center. For tiers that get slower or larger as they move
    out (registers to disk, a region to the far side of the world), or reach and audience."""
    fig, ax, s = pk.cover_canvas("night", glow=(40, 45))
    cx, cy = 22, 45
    radii = [8, 15, 26, 44, 72, 112]  # each ring farther out than a linear step would put it
    for k, r in enumerate(radii):
        ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor=s.line, lw=1.1, zorder=2))
        a = math.radians(30 - k * 6)
        on = k == 4
        ax.add_patch(Circle((cx + r * math.cos(a), cy + r * math.sin(a)), 2.4 if on else 1.4,
                            color=s.accent if on else s.ink2, lw=0, zorder=3))  # fmt: skip
    ax.add_patch(Circle((cx, cy), 3.2, color=s.ink, lw=0, zorder=3))
    pk.cover_message(ax, s, 152, 78, "each hop farther\nthan the last", ha="right")
    tag(ax, s, "orbit")
    return fig


def treemap():
    """Areas that add up to a whole, one of them much bigger. For what fills a bundle, a disk, a
    budget, a step: the area is the share, so the big block needs no number."""
    fig, ax, s = pk.cover_canvas("mint")
    x0, y0, w, h, g = 8, 8, 144, 74, 1.2

    def box(x, y, bw, bh, on=False):
        ax.add_patch(FancyBboxPatch((x + g / 2, y + g / 2), bw - g, bh - g,
                                    boxstyle="round,pad=0,rounding_size=1.2",
                                    facecolor=s.accent if on else pk.shade(s.line, 0.2),
                                    lw=0, zorder=2))  # fmt: skip

    big = w * 0.58
    box(x0, y0, big, h, on=True)  # one dependency, more than half the bundle
    box(x0 + big, y0 + h * 0.55, w * 0.42, h * 0.45)
    box(x0 + big, y0 + h * 0.3, w * 0.42 * 0.6, h * 0.25)
    box(x0 + big + w * 0.42 * 0.6, y0 + h * 0.3, w * 0.42 * 0.4, h * 0.25)
    small = [0.3, 0.25, 0.2, 0.15, 0.1]  # the long tail along the bottom
    for i, f in enumerate(small):
        box(x0 + big + w * 0.42 * sum(small[:i]), y0, w * 0.42 * f, h * 0.3)
    pk.cover_message(ax, s, x0 + 5, y0 + h - 8, "one dependency,\n58% of the bundle", color=s.bg)
    tag(ax, s, "treemap")
    return fig


def ridgeline():
    """Stacked traces, one per day (or run, or host), overlapping like a mountain range. For a
    pattern that repeats with one that breaks it: a daily load curve and the night it spiked."""
    fig, ax, s = pk.cover_canvas("ink")
    xs = np.linspace(14, 146, 300)
    rng = np.random.default_rng(21)
    n = 22
    for k in range(n):
        base = 10 + k * 3.1
        daily = np.exp(-(((xs - 80) / 26) ** 2)) * 7 + rng.normal(0, 0.25, xs.size).cumsum() * 0.05
        spike = k == 7
        if spike:
            daily = daily + np.exp(-(((xs - 118) / 2.5) ** 2)) * 26
        ys = base + np.clip(daily, 0, None)
        z = n - k
        ax.fill_between(xs, base, ys, color=s.bg, lw=0, zorder=z)
        ax.plot(xs, ys, color=s.accent if spike else s.ink2, lw=1.8 if spike else 1.1, zorder=z)
    pk.cover_message(ax, s, 10, 82, "21 quiet days, one night", box=True)
    tag(ax, s, "ridgeline")
    return fig


def branches():
    """Lines that split off and merge back, like a git history. For branches, forks, retries,
    parallel work that has to come together; one branch never makes it back."""
    fig, ax, s = pk.cover_canvas("mint")
    y0 = 45
    ax.plot([8, 152], [y0, y0], color=s.ink, lw=2.4, zorder=2)

    def curve(xa, ya, xb, yb):
        xs = np.linspace(xa, xb, 50)
        t = (xs - xa) / (xb - xa)
        return xs, ya + (yb - ya) * (3 * t**2 - 2 * t**3)

    for xa, xb, off, col, merged in ((18, 70, 18, s.accent2, True), (40, 96, -16, s.ink2, True),
                                     (78, 136, 26, s.ink2, True), (100, 150, -24, s.accent, False)):  # fmt: skip
        xs, ys = curve(xa, y0, xa + 12, y0 + off)
        ax.plot(xs, ys, color=col, lw=2, zorder=2)
        end = xb - 12 if merged else xb
        ax.plot([xa + 12, end], [y0 + off] * 2, color=col, lw=2, zorder=2)
        for cx in np.arange(xa + 16, end, 9):
            ax.add_patch(Circle((cx, y0 + off), 1.5, facecolor=s.bg, edgecolor=col, lw=1.6, zorder=3))
        if merged:
            xs, ys = curve(xb - 12, y0 + off, xb, y0)
            ax.plot(xs, ys, color=col, lw=2, zorder=2)
        else:
            ax.add_patch(Circle((end, y0 + off), 2.2, color=col, lw=0, zorder=3))
    for cx in np.arange(12, 152, 9):
        ax.add_patch(Circle((cx, y0), 1.7, facecolor=s.bg, edgecolor=s.ink, lw=1.8, zorder=3))
    pk.cover_message(ax, s, 10, 80, "three merged, one didn't")
    tag(ax, s, "branches")
    return fig


def calendar():
    """A year of days as a grid of squares. For something that happens on some days (deploys,
    incidents, commits): the streak or the gap is the story."""
    fig, ax, s = pk.cover_canvas("paper")
    cols, big = 26, 5.76  # half a year of weeks, squares big enough to fill the frame
    x0, y0 = 80 - cols * big / 2, 45 - 7 * big / 2
    rng = np.random.default_rng(17)
    for wk in range(cols):
        for d in range(7):
            k = wk * 7 + d
            quiet = 58 <= k < 90  # a month with nothing
            v = 0 if quiet else rng.choice([0, 0, 1, 1, 2, 3])
            col = pk.shade(s.line, 0.3) if v == 0 else pk.shade(s.accent, 0.6 - 0.25 * v)
            ax.add_patch(FancyBboxPatch((x0 + wk * big + 0.5, y0 + (6 - d) * big + 0.5), big - 1, big - 1,
                                        boxstyle="round,pad=0,rounding_size=0.9", facecolor=col,
                                        lw=0, zorder=2))  # fmt: skip
    pk.cover_message(ax, s, 10, 79, "no deploys for a month")
    tag(ax, s, "calendar")
    return fig


def stripes():
    """One vertical stripe per release (or day, or run), colored by a measurement. For a long trend
    told without axes, in the manner of warming stripes: the color drifts, then jumps."""
    fig, ax, s = pk.cover_canvas("ink")
    n = 48
    rng = np.random.default_rng(3)
    vals = np.clip(np.linspace(0.15, 0.55, n) + rng.normal(0, 0.06, n), 0, 1)
    vals[34:] = np.clip(vals[34:] + 0.35, 0, 1)  # the release where it jumped
    cmap = LinearSegmentedColormap.from_list("cool_hot", [pk.shade(s.accent2, -0.1), s.line, s.accent])
    w = 160 / n
    for i, v in enumerate(vals):
        ax.add_patch(Rectangle((i * w, 0), w + 0.05, 90, color=cmap(v), lw=0, zorder=1))
    pk.cover_message(ax, s, 10, 80, "48 releases, one jump", box=True)
    tag(ax, s, "stripes")
    return fig


def halftone():
    """A field of dots whose size carries a quantity. For density, heat, load or attention over an
    area, drawn as print halftone: a soft shape appears out of plain dots."""
    fig, ax, s = pk.cover_canvas("signal")
    step = 3.2
    for x in np.arange(step / 2, 160, step):
        for y in np.arange(step / 2, 90, step):
            d = math.hypot((x - 106) / 46, (y - 46) / 38)
            v = max(0.0, 1 - d) ** 1.2 + 0.08
            r = step * 0.48 * min(v, 1)
            if r > 0.2:
                ax.add_patch(Circle((x, y), r, color=s.ink, lw=0, zorder=2))
    pk.cover_message(ax, s, 10, 45, "most of the load,\none region")
    tag(ax, s, "halftone")
    return fig


TITLES = {  # a made-up post title per example, shown under its card in the gallery sheet
    "panel": "Why Our Writes Piled Up on One Node",
    "hero_number": "Slimming a Container Image",
    "split": "The Query Behind a Slow Page",
    "field": "When the Load Balancer Finally Settled",
    "blueprint": "Building a Lock-Free Ring Buffer",
    "isometric": "Why Our Docker Builds Got Fast",
    "macro": "Our Cache Was Doing Its Job",
    "type_only": "Rate Limits We Didn't Know We Had",
    "flow": "The Single Lock Behind Our Latency",
    "timeline": "Small Tasks, Big Gaps",
    "waffle": "Who Hits the Slow Path",
    "graph": "How Our Scheduler Picks Workers",
    "zoom": "Finding the Slow Span",
    "converge": "Does the Seed Matter?",
    "ruler": "Cutting Our Build Time",
    "outlier": "The Request That Took Forever",
    "contour": "Tuning Without a Grid Search",
    "orbit": "How Far Your Data Travels",
    "treemap": "What's Actually in Our Bundle",
    "ridgeline": "The Night Our Traffic Spiked",
    "branches": "The Branch That Never Merged",
    "calendar": "A Month Without Deploys",
    "stripes": "Forty-Eight Releases of One Benchmark",
    "halftone": "Where the Load Concentrates",
}

LAYOUTS = [panel, hero_number, split, field, blueprint, isometric, macro, type_only,
          flow, timeline, waffle, graph, zoom, converge, ruler, outlier,
          contour, orbit, treemap, ridgeline, branches, calendar, stripes, halftone]


def render_all(out=OUT) -> list[str]:
    out = pathlib.Path(out)
    paths = [pk.save_cover(f(), out / f"{f.__name__}.png") for f in LAYOUTS]
    pk.contact_sheet(paths, out / "sheet.png", cols=4, letters=False,
                     title=[TITLES[f.__name__] for f in LAYOUTS])  # fmt: skip
    return paths


if __name__ == "__main__":
    for p in render_all(sys.argv[1] if len(sys.argv) > 1 else OUT):
        print("wrote", p)
