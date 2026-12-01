"""Figure chrome (header, footer, axes) and marks (bars, lines, bands, spans, tiles).

Every function reads colors from the active theme (``plotkit.current()``), so a figure function
written once renders correctly inside ``with plotkit.theme("dark"):``.

Pixel arguments (``px``) are 1x pixels at the figure's 100 dpi; the PNG is saved at 2x (200 dpi).
Pixel-to-data conversion uses the axes' current limits and position, so set limits and margins
before drawing bars or spans. Linear axes only.
"""

from __future__ import annotations

import re
import warnings
from collections.abc import Callable, Sequence

import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path
from matplotlib.text import Text
from matplotlib.ticker import FuncFormatter

from .theme import (
    FOOT_SIZE,
    MONO,
    SUB_SIZE,
    TEXT_SIZE,
    TITLE_SIZE,
    TITLE_WEIGHT,
    current,
)

# Header geometry, inches from the top edge.
TITLE_TOP = 0.11
SUB_GAP = 0.34
SUB_LINE = 0.2
FOOT_BOTTOM = 0.08

def S() -> float:
    """The active context's scale (1 for "paper", 1.5 for "talk")."""
    return current().scale


def fs(points: float) -> float:
    """A paper-context size in points (font size, offset, line width), scaled for the context.

    Use it for raw matplotlib calls in figure code (``fontsize=pk.fs(9)``); plotkit's own functions
    already scale what they are given.
    """
    return points * S()


pt = fs  # alias for line widths and offsets


_UNITS = re.compile(r"(?<![A-Za-z])(ms|us|µs|ns|s|K|M|B|GB|MB|TB|x|×)(?![A-Za-z])")
_NUM_CHARS = set("0123456789 ,.+-\u2212~%()/–")


def is_numeric(text: str) -> bool:
    """True for labels like '4,937', '+58%', '2.4x', '4,937  +58%', '0.95-1.96 ms'.

    Such labels are set in Geist Mono; anything with words stays in Geist.
    """
    text = str(text)
    rest = _UNITS.sub("", text)
    return any(ch.isdigit() for ch in text) and set(rest) <= _NUM_CHARS


# ---------------------------------------------------------------- figure chrome
def header_height(subtitle: str | None) -> float:
    """Inches the header occupies from the top edge (title + subtitle lines)."""
    if not subtitle:
        return (TITLE_TOP + 0.30) * S()
    return (TITLE_TOP + SUB_GAP + SUB_LINE * (subtitle.count("\n") + 1)) * S()


def header(fig, title: str, subtitle: str | None = None) -> None:
    """Bold 16pt title and a 10.5pt secondary-ink subtitle, flush left at the top."""
    t = current()
    h = fig.get_figheight()
    fig.text(
        0.012, 1 - TITLE_TOP * S() / h, title, ha="left", va="top",
        fontsize=fs(TITLE_SIZE), weight=TITLE_WEIGHT, color=t.ink,
    )  # fmt: skip
    if subtitle:
        fig.text(
            0.012, 1 - (TITLE_TOP + SUB_GAP) * S() / h, subtitle, ha="left", va="top",
            fontsize=fs(SUB_SIZE), color=t.ink2, linespacing=1.2,
        )  # fmt: skip


def footer(fig, note: str) -> None:
    """A 7.5pt note (source, method, caveat) at the bottom-left."""
    t = current()
    fig.text(
        0.012, FOOT_BOTTOM * S() / fig.get_figheight(), note, ha="left", va="bottom",
        fontsize=fs(FOOT_SIZE), color=t.ink2, alpha=0.85,
    )  # fmt: skip


TALK_MIN_WIDTH = 12.0  # inches: a scaled-up context needs a scaled-up canvas ("slide")


def _check_context_width(width: float) -> None:
    k = S()
    if k > 1 and width < TALK_MIN_WIDTH:
        warnings.warn(
            f"context scale {k:g} on a {width:g}in-wide figure: text and margins grow {k:g}x but "
            f"the canvas does not, so labels may collide. Use size='slide' (or >= "
            f"{TALK_MIN_WIDTH:g}in) with context='talk'.",
            UserWarning,
            stacklevel=3,
        )


def new_figure(figsize: tuple[float, float]) -> Figure:
    """A pyplot-free Figure on an Agg canvas (no GUI backend, nothing to close)."""
    fig = Figure(figsize=figsize)
    FigureCanvasAgg(fig)
    return fig


# Named output sizes, in inches at the figure's 100 dpi. PNGs are saved at 200 dpi, so "blog" is
# always 1,600 px wide: figures from different posts line up in the same content column.
SIZES: dict[str, tuple[float, float]] = {
    "blog": (8.0, 4.6),  # 1600 x 920 px: the default content-width chart
    "wide": (9.0, 4.6),  # 1800 x 920 px: timelines, diagrams, many categories
    "banner": (9.0, 2.6),  # 1800 x 520 px: README banners, one-row small multiples
    "diagram": (9.0, 3.4),  # 1800 x 680 px: box / tile diagrams on pk.canvas (its default)
    "narrow": (6.4, 4.8),  # 1280 x 960 px: slope charts, two-column layouts
    "square": (6.4, 6.4),  # 1280 x 1280 px: social cards, matrices
    "slide": (12.0, 6.75),  # 2400 x 1350 px, 16:9: use with context="talk" (1.5x the blog)
}


def resolve_size(
    size: str | tuple[float, float] = "blog", height: float | None = None
) -> tuple[float, float]:
    """``(width, height)`` in inches from a preset name or a tuple; ``height`` overrides only the
    height, so the width (what lines figures up) stays fixed."""
    if isinstance(size, str):
        try:
            w, h = SIZES[size]
        except KeyError:
            raise ValueError(f"unknown size {size!r}; expected one of {sorted(SIZES)}") from None
    else:
        w, h = size
    return (float(w), float(height if height is not None else h))


def size_px(size: str | tuple[float, float] = "blog", height: float | None = None, dpi: int = 200):
    """Pixel size of a saved PNG for a preset (default 2x DPI)."""
    w, h = resolve_size(size, height)
    return round(w * dpi), round(h * dpi)


def _deprecated_figsize(size, figsize):
    if figsize is None:
        return size
    warnings.warn(
        "figsize= was renamed size= in plotkit 0.2 (it also takes a preset name such as "
        "'blog'); figsize= will be removed in 0.3",
        DeprecationWarning,
        stacklevel=3,
    )
    return figsize


def figure(
    size: str | tuple[float, float] = "blog",
    *,
    figsize: tuple[float, float] | None = None,
    height: float | None = None,
    title: str,
    subtitle: str | None = None,
    note: str | None = None,
    nrows: int = 1,
    ncols: int = 1,
    left: float = 0.85,
    right: float = 0.6,
    top: float | None = None,
    bottom: float = 0.75,
    wspace: float = 0.25,
    hspace: float = 0.45,
    **subplot_kw,
):
    """Figure + axes with header/footer and margins in inches.

    ``size`` is a preset from ``SIZES`` ("blog", "wide", "banner", "narrow", "square") or a
    ``(width, height)`` tuple in inches; ``height`` overrides the preset's height only.
    ``top`` defaults to the header height plus 0.35in (room for a panel title or legend).
    Returns ``(fig, ax)`` for one panel, ``(fig, axes)`` otherwise.
    """
    w, h = figsize = resolve_size(_deprecated_figsize(size, figsize), height)
    _check_context_width(w)
    fig = new_figure(figsize)
    axes = fig.subplots(nrows, ncols, squeeze=False, **subplot_kw)
    k = S()  # margins are paper-context inches; a talk figure scales them with its text
    left, right, bottom = left * k, right * k, bottom * k
    top_in = header_height(subtitle) + 0.35 * k if top is None else top * k
    bottom_in = bottom + (0.22 * k if note else 0)
    fig.subplots_adjust(
        left=left / w, right=1 - right / w, top=1 - top_in / h, bottom=bottom_in / h,
        wspace=wspace, hspace=hspace,
    )  # fmt: skip
    header(fig, title, subtitle)
    if note:
        footer(fig, note)
    if nrows == ncols == 1:
        return fig, axes[0, 0]
    return fig, axes if nrows > 1 and ncols > 1 else axes.ravel()


def canvas(
    size: str | tuple[float, float] = "diagram", *, height: float | None = None, title: str,
    subtitle: str | None = None, bottom: float = 0.2,
    figsize: tuple[float, float] | None = None,
):  # fmt: skip
    """An axis-free 100 x 10 drawing area under a header, for box / tile diagrams.

    ``size`` is a preset (default "diagram", 9 x 3.4in) or a tuple; ``height`` overrides only
    the height, as in ``figure``.
    """
    w, h = figsize = resolve_size(_deprecated_figsize(size, figsize), height)
    _check_context_width(w)
    fig = new_figure(figsize)
    top = header_height(subtitle) + 0.2 * S()
    bottom = bottom * S()
    ax = fig.add_axes([0.012, bottom / h, 0.976, 1 - (top + bottom) / h])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.axis("off")
    header(fig, title, subtitle)
    return fig, ax


def _fmt(fmt: str | Callable | None):
    if fmt is None or callable(fmt) and not isinstance(fmt, str):
        return fmt
    return lambda v, _: fmt.format(v)


def style_axes(
    ax,
    ylabel: str | None = None,
    xlabel: str | None = None,
    *,
    grid: str | None = "y",
    yfmt: str | Callable | None = "{:,.0f}",
    xfmt: str | Callable | None = None,
    baseline: bool = True,
) -> None:
    """Hairline grid on one axis, no spines but the baseline, no tick marks, mono tick labels."""
    t = current()
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_visible(baseline)
    ax.spines["bottom"].set_color(t.axis)
    ax.tick_params(axis="both", length=0, pad=fs(6), labelfontfamily=MONO)
    ax.grid(False)
    if grid:
        ax.grid(axis=grid, color=t.grid, linewidth=fs(1), linestyle="-")
    ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel(ylabel, color=t.ink2, labelpad=fs(8))
    if xlabel:
        ax.set_xlabel(xlabel, color=t.ink2, labelpad=fs(6))
    if yfmt is not None:
        ax.yaxis.set_major_formatter(FuncFormatter(_fmt(yfmt)))
    if xfmt is not None:
        ax.xaxis.set_major_formatter(FuncFormatter(_fmt(xfmt)))


def bare_axes(ax) -> None:
    """Remove every spine and tick (for bar lists and timelines that label rows directly)."""
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.grid(False)
    ax.tick_params(length=0, pad=fs(8))


def category_axis(ax, labels: Sequence, label: str | None = None, axis: str = "x") -> None:
    """Evenly spaced categories at 0..n-1 with half-step padding (e.g. batch sizes)."""
    t = current()
    n = len(labels)
    if axis == "x":
        ax.set_xticks(range(n), [str(v) for v in labels])
        ax.set_xlim(-0.5, n - 0.5)
        if label:
            ax.set_xlabel(label, color=t.ink2, labelpad=fs(6))
    else:
        ax.set_yticks(range(n), [str(v) for v in labels])
        ax.set_ylim(n - 0.5, -0.5)
        if label:
            ax.set_ylabel(label, color=t.ink2, labelpad=fs(8))


def panel_title(ax, text: str) -> None:
    """A quiet left-aligned panel title for small multiples."""
    ax.set_title(text, color=current().ink2, fontsize=fs(10), weight="normal")


def legend(ax, entries: Sequence[tuple], kind: str = "square", **kw):
    """Legend from ``(label, color)`` pairs. ``kind``: square (bars/fills), line, or dot.

    An entry may carry a third item, a dict of Line2D overrides (e.g. ``{"alpha": 0.55}``).
    Text stays in ink; the swatch carries identity. A numeric ``fontsize`` is context-scaled.
    """
    handles = []
    for entry in entries:
        lab, color, extra = (*entry, {})[:3]
        if kind == "line":
            props = dict(color=color, lw=fs(2), solid_capstyle="round")
        elif kind == "dot":
            props = dict(marker="o", ls="", color=color, markersize=fs(8),
                         markeredgecolor=current().bg, markeredgewidth=fs(1.5))  # fmt: skip
        else:
            props = dict(marker="s", ls="", color=color, markersize=fs(8),
                         markeredgewidth=fs(1))  # fmt: skip
        handles.append(Line2D([], [], label=lab, **{**props, **extra}))
    if isinstance(kw.get("fontsize"), (int, float)):
        kw["fontsize"] = fs(kw["fontsize"])
    kw.setdefault("handletextpad", 0.4 if kind != "line" else 0.6)
    kw.setdefault("handlelength", 1.4 if kind == "line" else 1.0)
    return ax.legend(handles=handles, **kw)


def value_label(
    ax, text: str, xy: tuple[float, float], dx: float = 0, dy: float = 4,
    *, ha: str = "center", va: str = "bottom", size: float = 8, color: str | None = None,
    weight: str = "normal", **kw,
):  # fmt: skip
    """A small direct label offset by (dx, dy) points; numbers are set in Geist Mono."""
    if is_numeric(text):
        kw.setdefault("fontfamily", MONO)
    return ax.annotate(
        text, xy, xytext=(fs(dx), fs(dy)), textcoords="offset points", ha=ha, va=va,
        fontsize=fs(size), color=color or current().ink, weight=weight, **kw,
    )  # fmt: skip


SVG_RC = {
    "svg.hashsalt": "plotkit",  # fixed ids for clip paths and glyphs: same input, same bytes
    "svg.fonttype": "path",  # readers will not have Geist installed: outline the glyphs
}


def save(fig, path, dpi: int = 200, *, svg: bool = False) -> str:
    """Write a PNG at 2x (and, with ``svg=True``, a deterministic SVG next to it); close the figure.

    The SVG has text converted to paths, fixed element ids and no date metadata, so re-rendering
    unchanged figures gives byte-identical files (clean diffs in a repo).
    """
    import pathlib

    import matplotlib

    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    finalize(fig)
    fig.savefig(path, dpi=dpi, facecolor=current().bg)
    if svg:
        with matplotlib.rc_context(SVG_RC):
            fig.savefig(path.with_suffix(".svg"), format="svg", facecolor=current().bg,
                        metadata={"Date": None})  # fmt: skip
    if plt.fignum_exists(fig.number if hasattr(fig, "number") else -1):
        plt.close(fig)
    return str(path)


def _luminance(color: str) -> float:
    from matplotlib.colors import to_rgb

    c = np.array(to_rgb(color))
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio between two colors."""
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def text_on(fill: str) -> str:
    """White or near-black, whichever reads better on ``fill`` (same pair in both modes)."""
    return "#ffffff" if contrast("#ffffff", fill) >= contrast("#16161d", fill) else "#16161d"


def label_inside(
    ax, text: str, start: float, end: float, pos: float, fill: str, *,
    horizontal: bool = True, pad_px: float = 6, size: float = 8, ha: str = "left",
) -> bool:  # fmt: skip
    """Print ``text`` inside a bar/segment/span from ``start`` to ``end`` only if it fits.

    Measures the rendered text first; a label that would not clear ``pad_px`` on both sides is
    not drawn (returns False) so the caller can put it outside or leave it to the legend.
    """
    if horizontal:
        x = start + px(ax, pad_px, "x") if ha == "left" else (start + end) / 2
        xy = (x, pos)
    else:
        xy = (pos, (start + end) / 2)
    kw = {"fontfamily": MONO} if is_numeric(text) else {}
    tt = ax.text(*xy, text, ha=ha if horizontal else "center", va="center", fontsize=fs(size),
                 color=text_on(fill), zorder=10, **kw)  # fmt: skip
    bb = tt.get_window_extent(ax.figure.canvas.get_renderer())
    room = abs(end - start) / _raw_px(ax, 1, "x" if horizontal else "y")
    need = (bb.width if horizontal else bb.height) + 2 * pad_px * S()
    if need > room:
        tt.remove()
        return False
    return True


# ---------------------------------------------------------------- pixel helpers
def _raw_px(ax, n: float, axis: str = "x") -> float:
    inv = ax.transData.inverted()
    (x0, y0), (x1, y1) = inv.transform([(0, 0), (n, n)])
    return abs(x1 - x0) if axis == "x" else abs(y1 - y0)


def px(ax, n: float, axis: str = "x") -> float:
    """Length in data units of ``n`` paper-context 1x pixels along an axis (context-scaled)."""
    return _raw_px(ax, n * S(), axis)


def _px_scale(ax) -> tuple[float, float]:
    return _raw_px(ax, 1, "x"), _raw_px(ax, 1, "y")


_K = 0.5523  # cubic Bezier quarter-circle constant
_CORNERS = {
    "top": "tl tr", "bottom": "bl br", "right": "tr br", "left": "tl bl", "all": "tl tr br bl",
}  # fmt: skip


def _round_rect_path(x0, y0, w, h, rx, ry, corners: set[str]) -> Path:
    """Closed path of a rectangle whose listed corners ('tl','tr','br','bl') are rounded."""
    x1, y1 = x0 + w, y0 + h

    def r(c):
        return (rx, ry) if c in corners else (0.0, 0.0)

    (bl_x, bl_y), (br_x, br_y), (tr_x, tr_y), (tl_x, tl_y) = r("bl"), r("br"), r("tr"), r("tl")
    v = [(x0 + bl_x, y0), (x1 - br_x, y0)]
    c = [Path.MOVETO, Path.LINETO]
    v += [(x1 - br_x + _K * br_x, y0), (x1, y0 + br_y - _K * br_y), (x1, y0 + br_y)]
    v += [(x1, y1 - tr_y)]
    v += [(x1, y1 - tr_y + _K * tr_y), (x1 - tr_x + _K * tr_x, y1), (x1 - tr_x, y1)]
    v += [(x0 + tl_x, y1)]
    v += [(x0 + tl_x - _K * tl_x, y1), (x0, y1 - tl_y + _K * tl_y), (x0, y1 - tl_y)]
    v += [(x0, y0 + bl_y)]
    v += [(x0, y0 + bl_y - _K * bl_y), (x0 + bl_x - _K * bl_x, y0), (x0 + bl_x, y0)]
    c += [Path.CURVE4] * 3 + [Path.LINETO] + [Path.CURVE4] * 3 + [Path.LINETO]
    c += [Path.CURVE4] * 3 + [Path.LINETO] + [Path.CURVE4] * 3
    v.append((x0 + bl_x, y0))
    c.append(Path.CLOSEPOLY)
    return Path(v, c)


def _rounded(ax, x0, y0, w, h, color, end: str | None, radius_px: float, z: float, **kw):
    """One patch: a rectangle with one rounded end ('top'|'bottom'|'left'|'right'|'all'|None).

    Ends are in data terms ('top' = the larger-y end), so inverted axes need no special case.

    Drawn as a single path so the rounded and square parts never seam or snap apart.
    """
    if w <= 0 or h <= 0:
        return
    sx, sy = _px_scale(ax)
    r_px = min(radius_px * S(), (w / sx) / 2, (h / sy) / 2)
    corners = set(_CORNERS[end].split()) if end and r_px > 0.2 else set()
    path = _round_rect_path(x0, y0, w, h, r_px * sx, r_px * sy, corners)
    ax.add_patch(PathPatch(path, facecolor=color, edgecolor="none", lw=0, zorder=z, **kw))


# ---------------------------------------------------------------- marks
def bar(
    ax, x: float, h: float, width: float, color: str, *, bottom: float = 0,
    horizontal: bool = False, radius_px: float = 4, z: float = 3,
):  # fmt: skip
    """A bar with a 4px rounded data end and a square baseline (negative ``h`` grows down/left).

    Vertical: ``x`` is the center, ``width`` in x data units. Horizontal: ``x`` is the row
    center on y, ``width`` the thickness in y data units, ``h`` the length along x.
    """
    if h == 0:
        return
    lo, length = (bottom, h) if h > 0 else (bottom + h, -h)
    if horizontal:
        end = "right" if h > 0 else "left"
        _rounded(ax, lo, x - width / 2, length, width, color, end, radius_px, z)
    else:
        end = "top" if h > 0 else "bottom"
        _rounded(ax, x - width / 2, lo, width, length, color, end, radius_px, z)


def bar_width(ax, px_thick: float = 22, axis: str = "x") -> float:
    """Data-unit thickness for a bar ``px_thick`` pixels thick (cap bars at 24px)."""
    return px(ax, px_thick, axis)


def stacked_bar(
    ax, x: float, values: Sequence[float], colors: Sequence[str], width: float, *,
    horizontal: bool = False, gap_px: float = 2, radius_px: float = 4, z: float = 3,
) -> list[tuple[float, float]]:  # fmt: skip
    """Positive segments stacked from 0 with a 2px surface gap between them.

    Only the last segment's data end is rounded. Returns each segment's (start, end) in data
    units, for placing labels.
    """
    gap = px(ax, gap_px, "x" if horizontal else "y")
    spans, start = [], 0.0
    nonzero = [i for i, v in enumerate(values) if v > 0]
    for i, (v, c) in enumerate(zip(values, colors)):
        if v <= 0:
            continue
        last = i == nonzero[-1]
        length = v if last else max(v - gap, 0)
        if horizontal:
            _rounded(ax, start, x - width / 2, length, width, c, "right" if last else None,
                     radius_px, z)  # fmt: skip
        else:
            _rounded(ax, x - width / 2, start, width, length, c, "top" if last else None,
                     radius_px, z)  # fmt: skip
        spans.append((start, start + length))
        start += v
    return spans


def line(
    ax, xs: Sequence[float], ys: Sequence[float | None], color: str, label: str | None = None,
    end_label: str | None = None, *, markers: bool = True, z: float = 3, end_dx: float = 10,
    end_dy: float = 0,
):  # fmt: skip
    """2px line with 8pt markers ringed in the surface color, and an optional end label."""
    t = current()
    pts = [(x, y) for x, y in zip(xs, ys) if _finite(x) and _finite(y)]  # None, NaN, inf: gaps
    if not pts:
        return
    px_, py_ = zip(*pts)
    ax.plot(px_, py_, color=color, lw=fs(2), solid_capstyle="round", solid_joinstyle="round",
            zorder=z, label=label)  # fmt: skip
    if markers:
        ax.scatter(px_, py_, s=fs(8) ** 2, color=color, edgecolor=t.bg, linewidth=fs(2),
                   zorder=z + 1, clip_on=False)  # fmt: skip
    if end_label:
        end_label_at(ax, end_label, (px_[-1], py_[-1]), end_dx, end_dy)


def _finite(v) -> bool:
    try:
        return v is not None and bool(np.isfinite(float(v)))
    except (TypeError, ValueError):
        return False


def end_label_at(ax, text: str, xy: tuple[float, float], dx: float = 10, dy: float = 0):
    """A line-end label in ink. ``spread_labels`` (run by ``save``) keeps neighbors apart.

    Each label gets a hairline leader that is shown only if the label had to move. Returns the
    annotation, or None (nothing drawn) when ``xy`` is not finite.
    """
    if not (_finite(xy[0]) and _finite(xy[1])):
        return None
    t = current()
    ann = value_label(
        ax, text, xy, dx, dy, ha="left", va="center", size=TEXT_SIZE,
        arrowprops=dict(arrowstyle="-", color=t.gray, lw=fs(0.75), shrinkA=fs(1), shrinkB=fs(6)),
    )  # fmt: skip
    ann.arrow_patch.set_visible(False)
    ann._plotkit_end = (fs(dx), fs(dy))  # points, as placed
    return ann


def _isotonic(r: list[float]) -> list[float]:
    """Pool-adjacent-violators: the nondecreasing sequence closest to ``r`` in least squares."""
    blocks: list[list[float]] = []  # [mean, weight]
    for v in r:
        blocks.append([v, 1.0])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            (m1, w1), (m2, w2) = blocks[-2], blocks[-1]
            blocks[-2:] = [[(m1 * w1 + m2 * w2) / (w1 + w2), w1 + w2]]
    out: list[float] = []
    for m, w in blocks:
        out += [m] * int(w)
    return out


def spread_positions(targets: Sequence[float], gap: float) -> list[float]:
    """Positions closest to ``targets`` (least squares) with neighbors at least ``gap`` apart.

    Exact solution of the min-distance problem matplotx's ``line_labels`` solves: sort, subtract
    ``i * gap``, take the isotonic regression, add ``i * gap`` back. Returned in input order.
    """
    order = sorted(range(len(targets)), key=lambda i: targets[i])
    r = [targets[i] - k * gap for k, i in enumerate(order)]
    q = _isotonic(r)
    out = [0.0] * len(targets)
    for k, i in enumerate(order):
        out[i] = q[k] + k * gap
    return out


def _x_groups(ax, anns, to_pt: float, col_gap: float) -> list[list]:
    """Group labels into columns: sort by anchor x and split where neighbors are more than
    ``col_gap`` points apart (so labels 0.02 data units apart always share a column)."""
    pts = []
    for a in anns:
        x_px, y_px = ax.transData.transform(a.xy)
        pts.append((x_px * to_pt, a, y_px * to_pt))
    pts.sort(key=lambda p: p[0])
    groups: list[list] = []
    last_x = None
    for x, a, y in pts:
        if last_x is None or x - last_x > col_gap:
            groups.append([])
        groups[-1].append((a, y))
        last_x = x
    return groups


def spread_labels(
    fig, *, gap: float | None = None, leader_min: float = 2.0, col_gap: float = 24.0
) -> None:
    """Nudge line-end labels apart so neighbors are at least one text height apart.

    Works per axes on labels made by ``line(..., end_label=)`` / ``end_label_at``. Labels form a
    column when their anchors are within ``col_gap`` points of the previous one along x.
    ``gap`` is in points (default: the tallest rendered label box). Labels that moved more
    than ``leader_min`` points get their leader. Idempotent; ``save`` calls it.
    """
    for ax in fig.axes:
        anns = [a for a in ax.texts if hasattr(a, "_plotkit_end")]
        anns = [a for a in anns if np.isfinite(ax.transData.transform(a.xy)).all()]
        if len(anns) < 2:
            continue
        to_pt = 72 / fig.dpi
        for group in _x_groups(ax, anns, to_pt, col_gap):
            if len(group) < 2:
                continue
            if gap is None:
                r = fig.canvas.get_renderer()
                g = max(Text.get_window_extent(a, r).height for a, _ in group) * to_pt
            else:
                g = gap
            targets = [y + a._plotkit_end[1] for a, y in group]
            placed = spread_positions(targets, g)
            for (a, y), p_ in zip(group, placed):
                dx, dy0 = a._plotkit_end
                a.xyann = (dx, p_ - y)
                a.arrow_patch.set_visible(abs(p_ - y - dy0) > leader_min)


def finalize(fig):
    """Layout-dependent passes to run once a figure is complete (``save`` does this)."""
    spread_labels(fig)
    return fig


def dot(ax, x: float, y: float, color: str, *, size: float = 8, z: float = 5):
    """A single ringed marker ``size`` points across (default 8).

    In 0.1, ``size`` was the scatter area (default 64); values above 24 are still read that way,
    with a DeprecationWarning.
    """
    if size > 24:
        warnings.warn(
            "dot(size=) is now the marker diameter in points (default 8), not the scatter area; "
            f"reading {size:g} as an area ({size ** 0.5:g}pt). This fallback goes away in 0.3",
            DeprecationWarning,
            stacklevel=2,
        )
        size = size**0.5
    ax.scatter([x], [y], s=fs(size) ** 2, color=color, edgecolor=current().bg, linewidth=fs(2),
               zorder=z, clip_on=False)  # fmt: skip


def band(ax, xs, lo, hi, color: str, *, alpha: float = 0.14, z: float = 2):
    """A min-max (or CI) band: the series hue as a light wash, no edge."""
    ax.fill_between(xs, lo, hi, color=color, alpha=alpha, lw=0, zorder=z)


def range_dot(
    ax, pos: float, lo: float, mid: float, hi: float, color: str, *, horizontal: bool = True,
    thick_px: float = 6, alpha: float | None = None, z: float = 3,
):  # fmt: skip
    """A min-max range as a thin rounded track in a wash of the hue, the median as a ringed dot.

    The wash is 35% on light surfaces and 55% on dark ones, where a lighter wash disappears.
    """
    if alpha is None:
        alpha = 0.55 if current().is_dark else 0.35
    if horizontal:
        w = px(ax, thick_px, "y")
        _rounded(ax, lo, pos - w / 2, hi - lo, w, color, "all", thick_px / 2, z, alpha=alpha)
        dot(ax, mid, pos, color, z=z + 1)
    else:
        w = px(ax, thick_px, "x")
        _rounded(ax, pos - w / 2, lo, w, hi - lo, color, "all", thick_px / 2, z, alpha=alpha)
        dot(ax, pos, mid, color, z=z + 1)


def span(
    ax, row: float, start: float, end: float, color: str, *, thick_px: float = 16,
    gap_px: float = 1, radius_px: float = 2, alpha: float = 1.0, z: float = 3,
):  # fmt: skip
    """A timeline rectangle on row ``row`` from ``start`` to ``end`` (e.g. one XLA program).

    A ``gap_px`` surface gap is cut from the right so back-to-back spans stay distinct.
    """
    h = px(ax, thick_px, "y")
    gap = px(ax, gap_px, "x")
    w = end - start
    if w > 2 * gap:
        w -= gap
    _rounded(ax, start, row - h / 2, w, h, color, "all", radius_px, z, alpha=alpha)


def boundaries(
    ax, xs: Sequence[float], labels: Sequence[str] | None = None, *,
    ymin: float | None = None, ymax: float | None = None,
) -> None:  # fmt: skip
    """Vertical hairlines (e.g. training-step boundaries) with optional small labels.

    Without ``ymin``/``ymax`` the lines span the axes and labels sit above the plot. With them
    (data units) the lines span one row band and labels sit just past ``ymin``'s edge.
    """
    t = current()
    for i, x in enumerate(xs):
        if ymin is None:
            ax.axvline(x, color=t.axis, lw=fs(1), zorder=1)
            anchor, coords = (x, 1), ("data", "axes fraction")
        else:
            ax.vlines(x, ymin, ymax, color=t.axis, lw=fs(1), zorder=1)
            anchor, coords = (x, ymin), "data"
        if labels and i < len(labels) and labels[i]:
            up = ymin is None or ax.yaxis_inverted()
            ax.annotate(
                labels[i], anchor, xycoords=coords, xytext=(fs(3), fs(2) if up else -fs(2)),
                textcoords="offset points", ha="left", va="bottom" if up else "top",
                fontsize=fs(7.5), color=t.ink2,
            )  # fmt: skip


def tile(ax, x, y, w, h, color, *, alpha: float = 1.0, hatch: str | None = None, z: float = 3):
    """A square-cornered box for diagrams; ``hatch`` draws an outlined, hatched tile instead."""
    ax.add_patch(
        Rectangle(
            (x, y), w, h, facecolor="none" if hatch else color, alpha=alpha,
            edgecolor=color if hatch else "none", hatch=hatch, lw=fs(1) if hatch else 0, zorder=z,
        )
    )  # fmt: skip


def heatmap(
    ax, data, xlabels: Sequence, ylabels: Sequence, *, cmap=None, vmin=None, vmax=None,
    fmt: str | None = "{:.0f}", gap_px: float = 2,
):  # fmt: skip
    """Cells in a sequential single-hue map with 2px surface gaps and in-cell values.

    In-cell text is white or near-black by the cell's luminance (the one place text sits on a
    fill). Returns the mappable for ``colorbar``.
    """
    t = current()
    data = np.asarray(data, dtype=float)
    cmap = cmap or t.seq_cmap()
    m = ax.pcolormesh(
        data, cmap=cmap, vmin=vmin, vmax=vmax, edgecolors=t.bg, linewidth=fs(gap_px * 0.72),
    )  # fmt: skip
    ax.set_xticks(np.arange(data.shape[1]) + 0.5, [str(v) for v in xlabels])
    ax.set_yticks(np.arange(data.shape[0]) + 0.5, [str(v) for v in ylabels])
    ax.set_xlim(0, data.shape[1])
    ax.set_ylim(data.shape[0], 0)
    ax.grid(False)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, pad=fs(6), labelfontfamily=MONO)
    if fmt:
        from matplotlib.colors import to_hex

        for (i, j), v in np.ndenumerate(data):
            ax.text(
                j + 0.5, i + 0.5, fmt.format(v), ha="center", va="center", fontsize=fs(8),
                fontfamily=MONO, color=text_on(to_hex(cmap(m.norm(v)))),
            )  # fmt: skip
    return m


def colorbar(fig, mappable, ax, label: str | None = None, *, fmt: str = "{:,.0f}", **kw):
    """A thin colorbar with no outline and mono tick labels."""
    t = current()
    kw.setdefault("fraction", 0.035)
    kw.setdefault("pad", 0.03)
    cb = fig.colorbar(mappable, ax=ax, **kw)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0, pad=fs(4), labelfontfamily=MONO, colors=t.ink2)
    cb.ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt.format(v)))
    if label:
        cb.set_label(label, color=t.ink2, labelpad=fs(8))
    return cb


def callouts(
    ax, points: Sequence[tuple[float, float, str]], *, avoid=None, size: float = 8.5,
    **adjust_kw,
):  # fmt: skip
    """Label scattered marks (scatter points, dot/range medians) without overlaps.

    Places each ``(x, y, text)`` label in ink next to its point, then lets adjustText move the
    labels off each other and off ``avoid`` (an ``(xs, ys)`` pair: the other marks), with thin
    gray leaders where a label had to travel. Optional dependency:
    ``pip install "plotkit[callouts]"``. For line ends use ``line(..., end_label=)`` instead
    (deterministic, no extra dependency). Returns the text artists.
    """
    try:
        from adjustText import adjust_text
    except ImportError as e:  # pragma: no cover - exercised only without the extra
        raise ImportError('pk.callouts needs adjustText: pip install "plotkit[callouts]"') from e
    t = current()
    texts = []
    for x, y, s in points:
        kw = {"fontfamily": MONO} if is_numeric(s) else {}
        texts.append(ax.text(x, y, s, fontsize=fs(size), color=t.ink, zorder=10, ha="left",
                             va="bottom", **kw))  # fmt: skip
    tx, ty = [p[0] for p in points], [p[1] for p in points]
    ox, oy = (list(avoid[0]), list(avoid[1])) if avoid is not None else ([], [])
    adjust_kw.setdefault("arrowprops", dict(arrowstyle="-", color=t.gray, lw=fs(0.75)))
    adjust_kw.setdefault("expand", (1.3, 1.6))
    adjust_kw.setdefault("min_arrow_len", fs(8))
    adjust_text(texts, ax=ax, target_x=tx, target_y=ty, x=tx + ox, y=ty + oy, **adjust_kw)
    return texts
