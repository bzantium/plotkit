"""Cover gallery: eight layouts on seven surfaces, each a made-up post (Example).

    python examples/covers.py [OUTDIR]     # gallery/covers/<name>.png and gallery/covers/sheet.png

Each function draws one layout. Copy the closest one into a post's cover.py and redraw the idea;
the titles and numbers here are placeholders, not results.
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle, Wedge

import plotkit as pk

OUT = pathlib.Path(__file__).resolve().parents[1] / "gallery" / "covers"


def panel():
    """Title left, the mechanism on the right (the Gemma 4 MoE cover). For one mechanism that
    fits in a few cards."""
    fig, ax, s = pk.cover_canvas("night", glow=(118, 50))
    pk.cover_title(ax, s, ["The Bottleneck", "Wasn't the Experts"], sub="Example   |   panel", size=27)
    rng = np.random.default_rng(3)
    for k, (cx, cy) in enumerate([(92, 49), (124, 49), (92, 23), (124, 23)]):
        ax.add_patch(FancyBboxPatch((cx, cy), 29, 22, boxstyle="round,pad=0,rounding_size=2",
                                    facecolor=pk.shade(s.bg, 0.05), edgecolor=s.line, lw=1, zorder=2))
        lit = set(rng.choice(32, 4, replace=False))
        for i in range(32):
            r, c = divmod(i, 8)
            col = (s.accent if i % 2 else s.accent2) if i in lit else s.line
            ax.add_patch(Circle((cx + 3.2 + c * 3.2, cy + 17 - r * 3.6), 0.95, color=col, zorder=3))
        pk.cover_label(ax, s, cx + 2, cy + 2.8, f"chip {k}", size=8)
    return fig


def hero_number():
    """One number fills the cover; the title is the caption. For a post whose finding is a ratio
    or a count the reader will repeat."""
    fig, ax, s = pk.cover_canvas("paper")
    ax.text(4, 42, "12x", fontsize=205, weight="bold", color=s.ink, fontfamily=pk.SANS,
            va="center", ha="left", zorder=2)  # fmt: skip
    ax.add_patch(Rectangle((116, 54), 34, 1.2, color=s.accent, zorder=3))
    pk.cover_title(ax, s, ["Twelve Times", "Fewer", "Compiles"], x=116, y=38, size=20)
    pk.cover_label(ax, s, 116, 12, "Example   |   hero number", size=8)
    return fig


def split():
    """Two halves on two surfaces. For a comparison post: the same thing, two ways."""
    fig, ax, s = pk.cover_canvas("ink")
    left = pk.get_surface("indigo")
    ax.add_patch(Rectangle((0, 0), 80, 90, color=left.bg, zorder=0))
    # left: one fused block; right: many small ones
    ax.add_patch(FancyBboxPatch((22, 26), 36, 36, boxstyle="round,pad=0,rounding_size=2.5",
                                facecolor=left.ink, lw=0, zorder=2))  # fmt: skip
    rng = np.random.default_rng(7)
    for i in range(12):
        for j in range(12):
            if rng.random() < 0.78:
                ax.add_patch(Rectangle((100 + i * 3.1, 26 + j * 3.1), 2.2, 2.2, color=s.accent,
                                       zorder=2, alpha=0.55 + 0.45 * rng.random()))  # fmt: skip
    ax.text(40, 78, "Traced", fontsize=30, weight="bold", color=left.ink, fontfamily=pk.SANS,
            ha="center", va="center")  # fmt: skip
    ax.text(120, 78, "Eager", fontsize=30, weight="bold", color=s.ink, fontfamily=pk.SANS,
            ha="center", va="center")  # fmt: skip
    pk.cover_label(ax, left, 40, 14, "1 program", ha="center", size=10)
    pk.cover_label(ax, s, 120, 14, "many programs", ha="center", size=10)
    pk.cover_label(ax, s, 152, 9, "Example   |   split", ha="right", size=8)
    return fig


def field():
    """A full-bleed pattern where one region behaves differently; title in a corner. For a post
    about a change in behavior across a whole system (shapes settling, load evening out)."""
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
    ax.add_patch(Rectangle((6, 6), 74, 30, color=s.bg, zorder=3))
    pk.cover_title(ax, s, ["When Shapes", "Stop Changing"], sub="Example   |   field", x=10,
                   y=24, size=28)  # fmt: skip
    return fig


def blueprint():
    """A technical drawing with dimension lines. For a post that takes one piece of hardware or
    one data structure apart."""
    fig, ax, s = pk.cover_canvas("blueprint", glow=(110, 45))
    pk.cover_grid(ax, s, step=5, major=4)
    x0, y0, n, c = 82, 16, 8, 7.2
    for i in range(n):
        for j in range(n):
            ax.add_patch(Rectangle((x0 + i * c + 0.9, y0 + j * c + 0.9), c - 1.8, c - 1.8,
                                   facecolor="none", edgecolor=s.ink, lw=1.1, zorder=3))  # fmt: skip
    for j in range(n):  # data flowing in from the left and the top
        y = y0 + j * c + c / 2
        ax.add_patch(FancyArrowPatch((x0 - 9, y), (x0 - 0.5, y), arrowstyle="-|>", mutation_scale=8,
                                     color=s.accent, lw=1.1, zorder=3))  # fmt: skip
    for i in range(n):
        x = x0 + i * c + c / 2
        ax.add_patch(FancyArrowPatch((x, y0 + n * c + 9), (x, y0 + n * c + 0.5), arrowstyle="-|>",
                                     mutation_scale=8, color=s.accent2, lw=1.1, zorder=3))  # fmt: skip
    top = y0 + n * c
    ax.plot([x0 + n * c + 4] * 2, [y0, top], color=s.ink2, lw=0.8, zorder=3)
    for yy in (y0, top):
        ax.plot([x0 + n * c + 2.5, x0 + n * c + 5.5], [yy, yy], color=s.ink2, lw=0.8, zorder=3)
    pk.cover_label(ax, s, x0 + n * c + 6.5, (y0 + top) / 2, "128", size=9, color=s.ink)
    pk.cover_title(ax, s, ["Inside the", "Matrix Unit"], sub="Example   |   blueprint", y=50)
    return fig


def isometric():
    """Objects in isometric view. For layers, memory hierarchies, stacks of chips: things with a
    physical arrangement."""
    fig, ax, s = pk.cover_canvas("mint")
    layers = [("HBM", 26, 8, s.accent2), ("VMEM", 16, 6, s.accent), ("vregs", 8, 4, pk.shade(s.accent, -0.35))]
    y, cx = 10, 122
    for k, (name, w, h, col) in enumerate(layers):
        pk.iso_box(ax, cx, y, w, w, h, top=pk.shade(col, 0.35), left=pk.shade(col, -0.1),
                   right=col)  # fmt: skip
        ly = y + w / 2 + h / 2  # level with the box's right corner
        ax.plot([cx + w * 0.87 + 1.5, 150], [ly, ly], color=s.ink2, lw=0.7, zorder=4)
        pk.cover_label(ax, s, 151, ly, name, size=9, color=s.ink)
        if k + 1 < len(layers):  # center the next, smaller box on this one's top, lifted apart
            y += h + w / 2 - layers[k + 1][1] / 2 + 7
    pk.cover_title(ax, s, ["HBM, VMEM and", "the Space Between"], sub="Example   |   isometric",
                   size=30)  # fmt: skip
    return fig


def macro():
    """One element shown huge and cropped by the frame. For a single measurement (a utilization, a
    share of time) that should feel big."""
    fig, ax, s = pk.cover_canvas("indigo", glow=(130, 45))
    cx, cy, r = 138, 45, 62
    ax.add_patch(Wedge((cx, cy), r, 90 - 0.97 * 360, 90, width=13, color=s.accent, zorder=2))
    ax.add_patch(Wedge((cx, cy), r, 90, 90 + 0.03 * 360, width=13, color=s.line, zorder=2))
    for k in range(0, 100, 5):
        a = math.radians(90 - k * 3.6)
        r1, r2 = r - 16, r - (19 if k % 25 == 0 else 17.5)
        ax.plot([cx + r1 * math.cos(a), cx + r2 * math.cos(a)],
                [cy + r1 * math.sin(a), cy + r2 * math.sin(a)], color=s.ink2, lw=1, zorder=2)  # fmt: skip
    ax.text(cx - 6, cy, "97%", fontsize=60, weight="bold", color=s.ink, fontfamily=pk.SANS,
            ha="right", va="center", zorder=4)  # fmt: skip
    pk.cover_title(ax, s, ["Busy Isn't", "Fast"], sub="Example   |   macro", y=64, size=30)
    return fig


def type_only():
    """Type as the image: one oversized word bleeding off the frame. For a post named after a
    failure, an error or a single word."""
    fig, ax, s = pk.cover_canvas("signal")
    ax.text(-3, -14, "OOM", fontsize=250, weight="bold", color=s.line, fontfamily=pk.SANS,
            ha="left", va="baseline", zorder=1)  # fmt: skip
    pk.cover_title(ax, s, ["Out of Memory", "at Step One"], sub="Example   |   type", x=10, y=74,
                   size=30)  # fmt: skip
    return fig


COVERS = [panel, hero_number, split, field, blueprint, isometric, macro, type_only]


def render_all(out=OUT) -> list[str]:
    out = pathlib.Path(out)
    paths = [pk.save_cover(f(), out / f"{f.__name__}.png") for f in COVERS]
    pk.contact_sheet(paths, out / "sheet.png", cols=2)
    return paths


if __name__ == "__main__":
    for p in render_all(sys.argv[1] if len(sys.argv) > 1 else OUT):
        print("wrote", p)
