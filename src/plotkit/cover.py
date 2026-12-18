"""Covers: 1600 x 900 post covers drawn with code, on more than one surface.

A cover is one image (no light/dark pair): it is the post header, the home-page card and the
link preview. The drawing area is 160 x 90 units (1 unit = 10 px), origin bottom left.

    import plotkit as pk

    fig, ax, s = pk.cover_canvas("paper")
    pk.cover_title(ax, s, ["Same Math,", "Different Programs"], sub="JAX and TorchTPU")
    ...                                   # the illustration, in s.ink / s.accent / s.accent2
    pk.save_cover(fig, "img/posts/20261201/cover.png")

``SURFACES`` holds the backgrounds. Each is a small palette (background, two text inks, a hairline
color and two accents) checked for contrast in the tests, so any surface can carry any layout.
"""

from __future__ import annotations

import math
import pathlib
import textwrap
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Polygon, Rectangle

from .marks import new_figure
from .theme import MONO, SANS

W, H = 160, 90  # drawing units
COVER_INCHES = (8.0, 4.5)  # 1600 x 900 px at 200 dpi
SAFE = 8  # units of margin that cards and previews never crop


@dataclass(frozen=True)
class Surface:
    """A cover background and the colors that read on it."""

    name: str
    bg: str
    ink: str  # title
    ink2: str  # subtitle, labels
    line: str  # hairlines, empty shapes, grid
    accent: str  # the one thing that matters
    accent2: str  # a second, smaller highlight
    glow: str | None = None  # tint for cover_glow (None: no glow on this surface)
    note: str = ""


SURFACES: dict[str, Surface] = {
    s.name: s
    for s in [
        Surface("night", "#0e1018", "#f2f2f6", "#a9abbd", "#2a2f40", "#e8731c", "#1fae96",
                glow="#2a2c5e", note="Dark indigo with a soft glow."),
        Surface("ink", "#0a0a0c", "#f5f5f7", "#9a9aa4", "#2a2a31", "#2fc4a8", "#e8731c",
                note="Near black, no glow: for fine generative patterns."),
        Surface("paper", "#f3efe6", "#17161c", "#57534b", "#d8d0bf", "#e8731c", "#4f46e5",
                note="Warm off-white: editorial, posters, big numbers."),
        Surface("mint", "#dcf1ec", "#0d2e29", "#365f58", "#b3d9d0", "#0f9d8a", "#4f46e5",
                note="Pale teal: calm diagrams, isometric objects."),
        Surface("blueprint", "#163a7a", "#f4f7ff", "#bccbec", "#3c62a8", "#ffb27a", "#7fe8d4",
                glow="#1f4f9f", note="Engineering drawing: schematics with dimension lines."),
        Surface("indigo", "#4338ca", "#ffffff", "#dcdaff", "#5b52da", "#ffb27a", "#8af0dc",
                glow="#5d55e8", note="Saturated brand indigo: one bold shape."),
        Surface("signal", "#f28a2e", "#0b0b0f", "#2a1404", "#dc7319", "#ffffff", "#0b0b0f",
                note="Saturated orange: loud type, warnings, failures."),
    ]
}  # fmt: skip


def get_surface(surface: str | Surface) -> Surface:
    if isinstance(surface, Surface):
        return surface
    try:
        return SURFACES[surface]
    except KeyError:
        raise ValueError(f"unknown surface {surface!r}; choose from {sorted(SURFACES)}") from None


def cover_canvas(surface: str | Surface = "night", glow: tuple[float, float] | None = None):
    """A 1600 x 900 figure on ``surface``: returns ``(fig, ax, s)``.

    ``ax`` spans the whole figure in 160 x 90 units with no axes drawn. ``glow=(x, y)`` adds the
    surface's soft glow centered there (only on surfaces that define one).
    """
    s = get_surface(surface)
    fig = new_figure(COVER_INCHES)
    fig.patch.set_facecolor(s.bg)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.set_facecolor(s.bg)
    if glow is not None and s.glow:
        cover_glow(ax, s, *glow)
    return fig, ax, s


def cover_glow(ax, s: Surface, x: float, y: float, rx: float = 48, ry: float = 34,
               color: str | None = None) -> None:  # fmt: skip
    """A soft elliptical tint over the background, centered at (x, y)."""
    yy, xx = np.mgrid[0:H:300j, 0:W:540j]
    g = np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2))[..., None]
    base, tint = np.array(to_rgb(s.bg)), np.array(to_rgb(color or s.glow or s.line))
    ax.imshow(base + (tint - base) * g, extent=(0, W, 0, H), origin="lower", zorder=0,
              interpolation="bilinear", aspect="auto")  # fmt: skip


def cover_title(
    ax,
    s: Surface,
    lines: str | Sequence[str],
    sub: str | None = None,
    x: float = 10,
    y: float = 45,
    size: float = 34,
    align: str = "left",
    color: str | None = None,
    leading: float = 1.08,
) -> float:
    """Set large bold type (one string per line) with an optional mono line under it.

    For type that is part of the drawing. Not for the post's title: the title is printed next to the
    cover on the post, on cards and in link previews, so a cover doesn't repeat it.

    ``y`` is the vertical center of the title block. Returns the vertical center of the subtitle (or
    of the last title line), so other elements can be placed under it.
    """
    lines = [lines] if isinstance(lines, str) else list(lines)
    step = size * leading / 3.6  # points -> units (900 px tall, 200 dpi: 1 unit = 3.6 pt)
    top = y + step * (len(lines) - 1) / 2
    for i, line in enumerate(lines):
        ax.text(x, top - i * step, line, fontsize=size, weight="bold", color=color or s.ink,
                fontfamily=SANS, ha=align, va="center", zorder=5)  # fmt: skip
    last = top - (len(lines) - 1) * step
    if not sub:
        return last
    sy = last - step * 0.5 - 4.5
    ax.text(x, sy, sub, fontsize=max(size * 0.3, 9), color=s.ink2, fontfamily=MONO, ha=align,
            va="center", zorder=5)  # fmt: skip
    return sy


def cover_message(ax, s: Surface, x: float, y: float, text: str, size: float = 20, color=None,
                  box: bool = False, **kw) -> None:  # fmt: skip
    """The cover's one message: a short line (or two, split with \\n) that says what the drawing
    shows, such as "1 program against 438". Not the post's title: that is printed next to the cover.

    20 pt (the default; 15 at the least) still reads on a home-page card. ``box`` puts the surface color behind the text, for a message
    set over a busy pattern.
    """
    kw.setdefault("va", "center")
    kw.setdefault("ha", "left")
    if box:
        kw["bbox"] = {"boxstyle": "round,pad=0.5,rounding_size=0.3", "facecolor": s.bg, "lw": 0}
    ax.text(x, y, text, fontsize=size, weight="bold", color=color or s.ink, fontfamily=SANS,
            linespacing=1.2, zorder=6, **kw)  # fmt: skip


def cover_label(ax, s: Surface, x: float, y: float, text: str, size: float = 9, color=None,
                **kw) -> None:  # fmt: skip
    """A small mono label (chip names, axis ticks, dimensions)."""
    kw.setdefault("va", "center")
    ax.text(x, y, text, fontsize=size, color=color or s.ink2, fontfamily=MONO, zorder=5, **kw)


def cover_grid(ax, s: Surface, step: float = 5, major: int = 4, color: str | None = None) -> None:
    """Graph-paper lines over the whole cover: hairlines every ``step``, stronger every ``major``."""
    c = color or s.line
    for i, v in enumerate(np.arange(0, W + 0.01, step)):
        ax.plot([v, v], [0, H], color=c, lw=0.9 if i % major == 0 else 0.35, zorder=1)
    for i, v in enumerate(np.arange(0, H + 0.01, step)):
        ax.plot([0, W], [v, v], color=c, lw=0.9 if i % major == 0 else 0.35, zorder=1)


def iso_box(ax, x: float, y: float, w: float, d: float, h: float, top: str, left: str,
            right: str, edge: str | None = None, zorder: float = 3) -> None:  # fmt: skip
    """An isometric box whose front-bottom corner is at (x, y): width ``w`` goes up-right, depth
    ``d`` goes up-left, height ``h`` goes straight up (30-degree axes)."""
    c, sn = math.cos(math.radians(30)), math.sin(math.radians(30))
    ex, ey = (w * c, w * sn)  # width axis
    dx, dy = (-d * c, d * sn)  # depth axis
    p0 = (x, y)
    p1 = (x + ex, y + ey)
    p3 = (x + dx, y + dy)
    up = lambda p: (p[0], p[1] + h)  # noqa: E731
    p2 = (x + ex + dx, y + ey + dy)
    kw = dict(closed=True, lw=0.8 if edge else 0, edgecolor=edge or "none", zorder=zorder,
              joinstyle="round")  # fmt: skip
    ax.add_patch(Polygon([p0, p1, up(p1), up(p0)], facecolor=right, **kw))
    ax.add_patch(Polygon([p0, p3, up(p3), up(p0)], facecolor=left, **kw))
    ax.add_patch(Polygon([up(p0), up(p1), up(p2), up(p3)], facecolor=top, **kw))


def shade(color: str, amount: float) -> str:
    """Mix ``color`` toward black (amount < 0) or white (amount > 0)."""
    r = np.array(to_rgb(color))
    r = r + (1 - r) * amount if amount > 0 else r * (1 + amount)
    return "#" + "".join(f"{round(v * 255):02x}" for v in np.clip(r, 0, 1))


def save_cover(fig, path) -> str:
    """Write the cover as a 1600 x 900 image (never cropped) and return the path. ``fig`` is a
    matplotlib figure from ``cover_canvas``, or a finished ``Press``, ``Stage`` or
    ``cover_raster.Canvas`` (then ``.jpg`` paths are written as JPEG)."""
    if hasattr(fig, "save") and not hasattr(fig, "savefig"):
        return fig.save(path)
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Fixed bbox and opaque background, whatever savefig.bbox / savefig.transparent say.
    fig.savefig(path, dpi=200, facecolor=fig.get_facecolor(), bbox_inches=fig.bbox_inches,
                transparent=False, metadata={"Software": None})  # fmt: skip
    return str(path)


def contact_sheet(paths: Sequence[str], out, cols: int = 2, thumbs: bool = True,
                  title: str | Sequence[str] | None = None, letters: bool = True) -> str:  # fmt: skip
    """Put cover candidates side by side to compare them, with a row of thumbnails about 390 px
    wide (the size of a home-page card or a link preview) under them when ``thumbs`` is true.

    ``title`` (the post's title) is set under each thumbnail, the way a card or a link preview
    shows it, so you judge the cover next to the words the reader sees with it (a list gives one
    title per cover, as in the gallery). ``letters`` marks
    the candidates A, B, C... so they can be picked by letter.
    """
    import matplotlib.image as mpimg

    imgs = [mpimg.imread(p) for p in paths]
    rows = math.ceil(len(imgs) / cols)
    cell_w, gap = 4.0, 0.12
    thumb_w = 1.95  # inches at 200 dpi: about 390 px, whatever ``cols`` is
    width = max(cols * cell_w + (cols + 1) * gap, 2 * thumb_w + 3 * gap)
    tcols = max(1, int((width - gap) // (thumb_w + gap)))
    trows = math.ceil(len(imgs) / tcols) if thumbs else 0
    # the title under each thumbnail, wrapped to the card's width (two lines at most, as cards clamp)
    titles = [title] * len(imgs) if isinstance(title, str) else list(title or [])

    def wrap(text):
        lines = textwrap.wrap(text, 44)
        if len(lines) > 2:
            lines = [lines[0], lines[1][:41].rstrip() + "..."]
        return lines

    wrapped = [wrap(x) for x in titles]
    cap = 0.12 + 0.13 * max((len(w) for w in wrapped), default=0) if titles else 0.0
    height = rows * (cell_w * 9 / 16 + gap) + gap + trows * (thumb_w * 9 / 16 + cap + gap)
    fig = new_figure((width, height))
    fig.patch.set_facecolor("#808080")
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        x = gap + c * (cell_w + gap)
        y = height - (r + 1) * (cell_w * 9 / 16 + gap)
        a = fig.add_axes((x / width, y / height, cell_w / width, cell_w * 9 / 16 / height))
        a.imshow(im)
        a.axis("off")
        if letters:
            a.text(0.018, 0.965, chr(65 + i), transform=a.transAxes, fontsize=9, weight="bold",
                   color="#16161a", fontfamily=SANS, ha="left", va="top", zorder=10,
                   bbox={"boxstyle": "round,pad=0.35", "facecolor": "#ffffff", "lw": 0})  # fmt: skip
    base = height - rows * (cell_w * 9 / 16 + gap) - gap
    for i, im in enumerate(imgs if thumbs else []):
        r, c = divmod(i, tcols)
        x = gap + c * (thumb_w + gap)
        y = base - (r + 1) * (thumb_w * 9 / 16 + cap + gap) + gap + cap
        a = fig.add_axes((x / width, y / height, thumb_w / width, thumb_w * 9 / 16 / height))
        a.imshow(im)
        a.axis("off")
        if titles:
            fig.patches.append(Rectangle((x / width, (y - cap) / height), thumb_w / width,
                                         cap / height, transform=fig.transFigure,
                                         facecolor="#ffffff", lw=0))  # fmt: skip
            fig.text((x + 0.06) / width, (y - cap / 2) / height, "\n".join(wrapped[i]), fontsize=6.5,
                     weight="bold", color="#16161a", fontfamily=SANS, va="center",
                     linespacing=1.25)  # fmt: skip
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200, facecolor="#808080")
    return str(out)
