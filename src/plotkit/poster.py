"""Poster covers: a small design system for post covers, after the Swiss poster.

A cover here is built like a poster, not like a slide: a 12-column grid, one idea, one shape that
carries it at a scale that feels too big, the frame cropping it, a large empty field, three colors
plus one accent, two line weights. ``docs/cover-design.md`` gives the reasons and references.

    import plotkit as pk

    fig = pk.poster.pair(sizes=(512, 8192), load=300, palette="swiss")
    pk.save_cover(fig, "img/posts/20270101/cover.png")

Each template takes the post's real numbers and returns a 1600 x 900 matplotlib figure with no
words on it. For a drawing no template fits, start from ``canvas()`` and keep to the same parts:
``Grid`` for placement, ``PALETTES`` for color, ``FINE`` / ``BOLD`` for lines.

Templates and the idea each fits:

- ``crop``: one quantity should feel huge, or a part is tiny next to its whole (a ratio).
- ``pair``: the same contents in two containers of very different size (waste, padding, headroom).
- ``bars``: two or three amounts on one baseline at true scale (before and after).
- ``grid``: which cells out of many, and whether they follow a pattern (one of many, a share,
  where something happens, two selections compared).
- ``slices``: the same whole cut into different numbers of pieces (fragmentation, program counts).
- ``dials``: how far a reading swings (agreement against disagreement, stability).
- ``path``: one line out of many (a search, convergence, the run that differs).
- ``squeeze``: many things through one narrow opening (a bottleneck, a lock, a queue).
- ``lanes``: the same work done solid against done in chopped pieces (time lost to gaps).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle, Wedge

from .marks import new_figure

W, H = 160, 90
COVER_INCHES = (8.0, 4.5)  # 1600 x 900 at 200 dpi
PT = 3.6  # points per cover unit (900 px tall at 200 dpi)

# Two line weights, nothing in between. FINE is the thinnest line that still shows on a 360 px
# card (about 1 px there); BOLD carries a drawing's outline.
FINE = 1.8
BOLD = 5.0


@dataclass(frozen=True)
class Palette:
    """Ground, ink (the drawing), tone (a quiet shape a step off the ground, for big areas that
    should be felt, not seen) and accent (the one thing; used once per cover)."""

    name: str
    ground: str
    ink: str
    tone: str
    accent: str
    note: str = ""


PALETTES: dict[str, Palette] = {
    p.name: p
    for p in [
        Palette("swiss", "#eeece5", "#151515", "#d3cfc4", "#e2321f",
                note="Off-white, black, signal red. The default: Muller-Brockmann posters."),
        Palette("cobalt", "#1f3fa3", "#f2eee3", "#3452b2", "#ffcc2e",
                note="A cobalt field, bone ink, one yellow. Bauhaus primaries, one at a time."),
        Palette("bone", "#151412", "#ebe5d6", "#2f2d29", "#ff5b22",
                note="Near black, bone, vermilion. For dark covers without glow."),
        Palette("ochre", "#e3a43a", "#17130e", "#cf9230", "#1d3b9a",
                note="Ochre field, black, deep blue. An Albers pair: warm ground, cool accent."),
        Palette("sage", "#d5dac9", "#1b2620", "#bcc3ae", "#d9402a",
                note="Gray-green paper, green-black, red. Quiet, editorial."),
    ]
}  # fmt: skip


def get_palette(palette: str | Palette = "swiss") -> Palette:
    if isinstance(palette, Palette):
        return palette
    try:
        return PALETTES[palette]
    except KeyError:
        raise ValueError(f"unknown palette {palette!r}; choose from {sorted(PALETTES)}") from None


@dataclass(frozen=True)
class Grid:
    """A 12-column, 6-row grid in cover units with an 8-unit margin and 2-unit gutters.

    ``x(i)`` is the left edge of column i (0..12; 12 is the right margin), ``y(j)`` the bottom edge
    of row j counted from the bottom, ``w(n)`` / ``h(n)`` the width / height of n columns / rows
    including the gutters between them. Things that bleed off the frame ignore the margin on that
    side; everything else starts and ends on these lines."""

    cols: int = 12
    rows: int = 6
    margin: float = 8.0
    gutter: float = 2.0

    @property
    def cw(self) -> float:
        return (W - 2 * self.margin - (self.cols - 1) * self.gutter) / self.cols

    @property
    def rh(self) -> float:
        return (H - 2 * self.margin - (self.rows - 1) * self.gutter) / self.rows

    def x(self, i: float) -> float:
        return self.margin + i * (self.cw + self.gutter) - (self.gutter if i >= self.cols else 0)

    def y(self, j: float) -> float:
        return self.margin + j * (self.rh + self.gutter) - (self.gutter if j >= self.rows else 0)

    def w(self, n: float) -> float:
        return n * self.cw + (n - 1) * self.gutter

    def h(self, n: float) -> float:
        return n * self.rh + (n - 1) * self.gutter


GRID = Grid()


def canvas(palette: str | Palette = "swiss"):
    """A 1600 x 900 figure on the palette's ground: returns ``(fig, ax, p)`` with ``ax`` spanning
    the frame in 160 x 90 units. No glow, no gradient."""
    p = get_palette(palette)
    fig = new_figure(COVER_INCHES)
    fig.patch.set_facecolor(p.ground)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.set_facecolor(p.ground)
    return fig, ax, p


def box(ax, x, y, w, h, color, z=2, lw=0.0, edge=None):
    """A sharp rectangle: filled with ``color`` (or 'none'), outlined with ``edge`` at ``lw`` pt."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=edge or "none", lw=lw,
                           joinstyle="miter", zorder=z))  # fmt: skip


def outline(ax, x, y, w, h, color, lw=BOLD, z=3):
    """A rectangle outline drawn as four filled bars inside the box (``lw`` in points), so corners
    are exact and outlines line up with fills, also where the box runs off the frame."""
    t = lw / PT
    for bx, by, bw, bh in ((x, y, w, t), (x, y + h - t, w, t), (x, y, t, h), (x + w - t, y, t, h)):
        box(ax, bx, by, bw, bh, color, z=z)


# --- templates -----------------------------------------------------------------------------------


def crop(ratio: float = 1 / 9, palette="swiss", side: float = 128.0):
    """A whole far bigger than the frame, cropped at the top and right, and its part in the
    accent at true area in the corner the eye starts from. ``ratio`` is part / whole by area."""
    fig, ax, p = canvas(palette)
    g = GRID
    x0, y0 = g.x(4), g.y(0)
    box(ax, x0, y0, side, side, p.tone, z=1)
    ax.plot([x0, x0, x0 + side], [y0 + side, y0, y0], color=p.ink, lw=BOLD,
            solid_joinstyle="miter", zorder=3)  # fmt: skip
    s = side * math.sqrt(ratio)
    box(ax, x0, y0, s, s, p.accent, z=2)
    return fig


def pair(sizes: Sequence[float] = (512, 8192), load: float = 300, palette="swiss",
         small_len: float | None = None, marks: bool = True, waste: bool = True):  # fmt: skip
    """The same load in two containers at true scale, side by side on one baseline: the small one
    nearly full, the large one running off the frame. ``waste`` fills the rest of each container
    in tone (space that is paid for but empty); ``marks`` cuts the large one every ``sizes[0]``
    with a ground-colored line, so its length reads as so many small ones."""
    fig, ax, p = canvas(palette)
    g = GRID
    small, large = sizes
    small_len = small_len or g.w(3)
    k = small_len / small
    y, h = g.y(1), g.h(4)
    t = BOLD / PT
    inset = t + 1.2
    for x0, size in ((g.x(0), small), (g.x(3), large)):
        length = size * k
        if waste:
            box(ax, x0 + inset, y + inset, length - 2 * inset, h - 2 * inset, p.tone, z=1)
        box(ax, x0 + inset, y + inset, load * k - inset, h - 2 * inset, p.accent, z=2)
        if marks and size > small:
            for m in range(1, int(size // small)):
                xm = x0 + m * small * k
                if xm > W:
                    break
                box(ax, xm - 0.7, y + inset, 1.4, h - 2 * inset, p.ground, z=2)
        outline(ax, x0, y, length, h, p.ink)
    return fig


def bars(values: Sequence[float] = (38, 9.5), palette="swiss", accent: int = 1):
    """Two or three amounts as thick bars on one baseline at true scale, the longest cropped by
    nothing: the scale is the point. ``accent`` is the bar that carries the finding."""
    fig, ax, p = canvas(palette)
    g = GRID
    k = (W - g.x(0)) / max(values) * 0.98
    n = len(values)
    h = g.h(1) * 1.4
    gap = (g.h(5) - n * h) / max(n - 1, 1)
    for i, v in enumerate(values):
        y = g.y(5) + g.rh - (i + 1) * h - i * gap
        box(ax, 0, y, g.x(0) + v * k, h, p.accent if i == accent else p.ink)
    return fig


def grid(cols: int, rows: int, solid=(), hollow=(), band=None, palette="swiss",
         cell: float = 11.0, origin: tuple[float, float] | None = None, band_width: float = 13.0,
         band_color: str | None = None, ax=None, fig=None):  # fmt: skip
    """A grid of cells as quiet dots; ``solid`` cells (col, row) in the accent, ``hollow`` cells as
    ink outlines, and an optional ``band``, a list of (x, y) points in cover units drawn as one
    wide tone stroke behind the grid (a storm, a trend, a path the cells should follow). Pass
    ``fig`` and ``ax`` from an earlier call (``grid(...).axes[0]``) to set two grids side by side."""
    if ax is None:
        fig, ax, p = canvas(palette)
    else:
        p = get_palette(palette)
    ox, oy = origin or (W - GRID.margin - cols * cell, (H - rows * cell) / 2)
    if band is not None:
        bx, by = zip(*band)
        ax.plot(bx, by, color=band_color or p.tone, lw=band_width * PT, solid_capstyle="butt",
                zorder=1)  # fmt: skip
    for c in range(cols):
        for r in range(rows):
            ax.add_patch(Circle((ox + (c + 0.5) * cell, oy + (r + 0.5) * cell), 0.5,
                                color=p.ink, lw=0, zorder=2))  # fmt: skip
    pad = 0.8
    for c, r in solid:
        box(
            ax,
            ox + c * cell + pad,
            oy + r * cell + pad,
            cell - 2 * pad,
            cell - 2 * pad,
            p.accent,
            z=3,
        )
    for c, r in hollow:
        outline(ax, ox + c * cell + pad, oy + r * cell + pad, cell - 2 * pad, cell - 2 * pad, p.ink,
                lw=FINE * 1.6, z=4)  # fmt: skip
    return fig


def slices(counts: Sequence[int] = (1, 1, 6, 169, 444), accent: int = 2, palette="swiss",
           width: float | None = None, start: int = 0, min_piece: float = 4.0):  # fmt: skip
    """Columns of the same height (the same whole) that run off the top and bottom of the frame,
    each cut into ``counts[i]`` pieces by ground-colored gaps. Fine cuts turn a column into a
    tone; one column in the accent."""
    fig, ax, p = canvas(palette)
    g = GRID
    n = len(counts)
    width = width or g.cw * 1.6
    span = g.x(12) - g.x(start)
    step = (span - width) / (n - 1)
    top, bottom = H + 1, -1
    for i, cnt in enumerate(counts):
        x = g.x(start) + i * step
        color = p.accent if i == accent else p.ink
        box(ax, x, bottom, width, top - bottom, color, z=2)
        # pieces thinner than ``min_piece`` would turn to moire on a card: past that count the
        # column is drawn at the finest pitch that survives (it reads as "many", not as a count)
        drawn = min(cnt, int((top - bottom) / min_piece))
        pitch = (top - bottom) / drawn
        cut = min(1.6, pitch * 0.42)
        for kk in range(1, drawn):
            box(ax, x - 0.2, bottom + kk * pitch - cut / 2, width + 0.4, cut, p.ground, z=3)
    return fig


def dials(readings: Sequence[Sequence[float]] = ((0.01, 0.99), (0.795, 0.822)), palette="swiss",
          accent: int = 1, radius: float = 30.0, sweep: tuple[float, float] = (165.0, 15.0)):  # fmt: skip
    """Half dials on one baseline, set right of center, one per reader. Each reading (0..1, left
    to right) is a needle on a scale that runs from ``sweep[0]`` to ``sweep[1]`` degrees, so the
    extremes stand off the baseline as on a real gauge. The swing between a reader's needles is a
    tone wedge; the ``accent`` dial (the one the post is about) has its whole face in the accent
    and its swing as one wedge in the ground color, so the eye lands on it."""
    fig, ax, p = canvas(palette)
    n = len(readings)
    g = GRID
    base = (H - radius) / 2
    gap = 2 * g.gutter + g.cw
    centers = [W - g.margin - radius - (n - 1 - i) * (2 * radius + gap) for i in range(n)]
    t = BOLD / PT
    for i, (cx, rs) in enumerate(zip(centers, readings)):
        hero = i == accent
        angles = [sweep[0] + (sweep[1] - sweep[0]) * v for v in rs]
        if hero:
            ax.add_patch(Wedge((cx, base), radius, 0, 180, color=p.accent, lw=0, zorder=1))
        else:
            ax.add_patch(Wedge((cx, base), radius, min(angles), max(angles), color=p.tone, lw=0,
                               zorder=1))  # fmt: skip
        ax.add_patch(Wedge((cx, base), radius, 0, 180, width=t, color=p.ink, lw=0, zorder=2))
        box(ax, cx - radius, base - t, 2 * radius, t, p.ink, z=2)
        if hero:  # the narrow swing as one ground-colored wedge, so close needles don't fork
            r_ = radius - t - 1.0
            lo, hi = min(angles), max(angles)
            pad = math.degrees(BOLD / PT / 2 / r_)
            ax.add_patch(Wedge((cx, base), r_, lo - pad, hi + pad, color=p.ground, lw=0, zorder=3))
            angles = []
        for a in angles:
            r_ = radius - t - 1.0
            ax.plot([cx, cx + r_ * math.cos(math.radians(a))], [base, base + r_ * math.sin(math.radians(a))],
                    color=p.ground if hero else p.ink, lw=BOLD, solid_capstyle="butt", zorder=3)  # fmt: skip
        ax.add_patch(Circle((cx, base), 3.0, color=p.ink, lw=0, zorder=4))
    return fig


def path(n: int = 28, palette="swiss", seed: int = 3, diverge: bool = False):
    """Many quiet lines entering from the left edge and one line in the accent. Converging (they
    meet at one point on a grid line) or, with ``diverge=True``, all agreeing but one."""
    fig, ax, p = canvas(palette)
    g = GRID
    rng = np.random.default_rng(seed)
    xs = np.linspace(-2, g.x(9), 200)
    end = (g.x(9), g.y(2))
    t = (xs - xs[0]) / (xs[-1] - xs[0])
    ease = 1 - (1 - t) ** 3
    for i in range(n):
        y0 = rng.uniform(4, 86)
        wob = rng.uniform(1, 4) * np.sin(t * rng.uniform(2, 5) * math.pi + rng.uniform(0, 6))
        ys = y0 + (end[1] - y0) * ease + wob * (1 - ease)
        if diverge and i == 0:
            ys = end[1] + (ys - end[1]) * 0 + np.where(t > 0.55, (t - 0.55) ** 2 * 160, 0)
        ax.plot(xs, ys, color=p.accent if i == 0 else p.ink, lw=BOLD if i == 0 else FINE,
                zorder=3 if i == 0 else 2, solid_capstyle="butt")  # fmt: skip
    ax.plot([end[0], W + 2], [end[1], end[1]], color=p.accent if not diverge else p.ink, lw=BOLD,
            zorder=2, solid_capstyle="butt")  # fmt: skip
    return fig


def squeeze(n: int = 260, through: int = 7, palette="swiss", seed: int = 5):
    """A crowd of units pressed against a wall with one narrow opening; a few units past it; the
    one in the opening in the accent."""
    fig, ax, p = canvas(palette)
    g = GRID
    wall_x, gap_y, gap = g.x(7), H / 2, 5.0
    rng = np.random.default_rng(seed)
    u = 2.6
    placed = 0
    for c in range(int(wall_x // u)):
        x = wall_x - (c + 1) * u
        density = math.exp(-c / 9)
        for r in range(int(H // u)):
            if rng.random() < 0.25 + 0.75 * density and placed < n:
                box(ax, x + 0.3, r * u + 0.3, u - 0.6, u - 0.6, p.ink, z=2)
                placed += 1
    box(ax, wall_x, -1, 7.0, gap_y - gap / 2 + 1, p.tone, z=3)
    box(ax, wall_x, gap_y + gap / 2, 7.0, H - gap_y - gap / 2 + 1, p.tone, z=3)
    box(ax, wall_x + 2.2, gap_y - u / 2 + 0.3, u - 0.6, u - 0.6, p.accent, z=4)
    for i in range(through):
        x = wall_x + 18 + i * (W - wall_x - 22) / through + rng.uniform(-3, 3)
        y = gap_y + rng.uniform(-14, 14)
        box(ax, x, y, u - 0.6, u - 0.6, p.ink, z=2)
    return fig


def lanes(pieces: Sequence[int] = (1, 7, 22, 60), palette="swiss", seed: int = 2):
    """The same amount of work per lane, done in one piece (the accent) or in more and more pieces
    with gaps between them; lanes run off the right edge."""
    fig, ax, p = canvas(palette)
    g = GRID
    rng = np.random.default_rng(seed)
    work = W - g.x(2)
    h = g.h(1)
    for i, n in enumerate(pieces):
        y = g.y(4) - i * (h + g.gutter * 2.5) + g.rh - h
        if n == 1:
            box(ax, g.x(2), y, work + 2, h, p.accent)
            continue
        sizes = rng.dirichlet(np.ones(n) * 3) * work * 0.55
        gaps = rng.dirichlet(np.ones(n) * 2) * work * 0.45
        x = g.x(2)
        for s_, gp in zip(sizes, gaps):
            box(ax, x, y, max(s_, 0.6), h, p.ink)
            x += s_ + gp
    return fig


TEMPLATES = (crop, pair, bars, grid, slices, dials, path, squeeze, lanes)


def polygon(ax, pts, color, z=2):
    ax.add_patch(Polygon(pts, closed=True, facecolor=color, lw=0, zorder=z))
