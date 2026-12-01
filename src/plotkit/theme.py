"""Themes, fonts and the active-theme context.

Nothing here reads environment variables at import time. The active theme is set with
``with plotkit.theme("dark"): ...`` (or ``plotkit.render_both``), which also scopes the
matplotlib rcParams it changes and restores them on exit.
"""

from __future__ import annotations

import contextlib
import dataclasses
import os
import pathlib
from collections.abc import Iterator
from dataclasses import dataclass, field

import matplotlib
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, ListedColormap

FONTS = pathlib.Path(__file__).with_name("fonts")
SANS = "Geist"
MONO = "Geist Mono"

# Type scale (points). Bold 16pt title, quieter 9pt axes, numbers in Geist Mono.
TITLE_SIZE, TITLE_WEIGHT = 16, "bold"
SUB_SIZE = 10.5
TICK_SIZE = 8.5
LABEL_SIZE = 9
FOOT_SIZE = 7.5
TEXT_SIZE = 9.5
DPI = 200


@dataclass(frozen=True)
class Theme:
    """One surface's colors. ``blue``/``orange``/``aqua`` are the categorical slots, in order."""

    name: str
    bg: str
    ink: str  # primary text, value labels
    ink2: str  # secondary text: subtitles, ticks, axis labels, notes
    grid: str  # hairline gridlines, empty tiles
    axis: str  # baseline / reference lines
    gray: str  # baseline / "before" / "other" role only, always direct-labeled
    blue: str  # slot 1: the story series
    orange: str  # slot 2: the contrast series
    aqua: str  # slot 3
    seq: tuple[str, ...] = field(default=())  # one hue, low -> high (recedes into bg at low)
    div: tuple[str, ...] = field(default=())  # orange arm, gray midpoint, indigo arm
    on_fill: str = "#ffffff"  # text set inside a saturated fill
    scale: float = 1.0  # context scale: 1 for "paper", 1.5 for "talk" (see CONTEXTS)

    @property
    def series(self) -> tuple[str, str, str]:
        """The categorical trio in fixed order. Never cycle past three."""
        return (self.blue, self.orange, self.aqua)

    @property
    def is_dark(self) -> bool:
        """True on a dark surface (judged from ``bg``, so custom themes work too)."""
        r, g, b = matplotlib.colors.to_rgb(self.bg)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.5

    @property
    def suffix(self) -> str:
        """File-name suffix: '' for light, '-dark' for dark, '-<name>' for any other theme."""
        return SUFFIX.get(self.name, f"-{self.name}")

    def seq_cmap(self, name: str = "plotkit_seq") -> LinearSegmentedColormap:
        """Continuous sequential colormap: one hue, low values recede toward the surface."""
        return LinearSegmentedColormap.from_list(name, self.seq)

    def seq_steps(self) -> ListedColormap:
        """Discrete ordinal steps (the ramp's top five, each clears 2:1 on the surface)."""
        return ListedColormap(self.seq[2:], name="plotkit_ord")

    def div_cmap(self, name: str = "plotkit_div") -> LinearSegmentedColormap:
        """Diverging colormap: orange (negative) -> gray midpoint -> indigo (positive)."""
        return LinearSegmentedColormap.from_list(name, self.div)


LIGHT = Theme(
    name="light",
    bg="#ffffff",
    ink="#16161d",
    ink2="#4a4a57",
    grid="#ececf1",
    axis="#d4d4dc",
    gray="#a1a1aa",
    blue="#4f46e5",
    orange="#e8731c",
    aqua="#0f9d8a",
    seq=("#eaedff", "#c5cefd", "#9eaafd", "#7a84f8", "#5c5ceb", "#463bd1", "#32299e"),
    div=(
        "#9b4806", "#d06205", "#ec915b", "#f4c1a5", "#e6e6ec",
        "#c2cafc", "#96a2fc", "#6d74f5", "#4d42e1",
    ),  # fmt: skip
)

DARK = Theme(
    name="dark",
    bg="#12151d",
    ink="#ececf1",
    ink2="#b4b6c3",
    grid="#232733",
    axis="#313646",
    gray="#7d8193",
    blue="#7c7ff5",
    orange="#d97a26",
    aqua="#1fae96",
    seq=("#1d2041", "#2c306a", "#3f439a", "#5458c8", "#6c74e7", "#8c98f8", "#b5bfff"),
    div=(
        "#fca675", "#e37c3a", "#b25d24", "#80421a", "#2c303c",
        "#4449a1", "#6168d9", "#818cf9", "#adb8fe",
    ),  # fmt: skip
)

THEMES: dict[str, Theme] = {"light": LIGHT, "dark": DARK}
# Names used by the gemma4-moe-tpu scripts.
ALIASES = {"brand": "light", "brand_dark": "dark"}
SUFFIX = {"light": "", "dark": "-dark"}

_active: list[Theme] = [LIGHT]

# Contexts (seaborn's style vs context split): the same figure code at a different scale. "paper"
# is the blog; "talk" scales every font, line width, marker, pixel size and margin by 1.5, so a
# figure on the 1.5x-wider "slide" size preset reads as the blog figure enlarged.
CONTEXTS: dict[str, float] = {"paper": 1.0, "talk": 1.5}

# rcParams that a context scales (sizes in points).
_SCALED_RC = [
    "font.size", "axes.titlesize", "axes.labelsize", "xtick.labelsize", "ytick.labelsize",
    "legend.fontsize", "axes.titlepad", "axes.labelpad", "xtick.major.pad", "ytick.major.pad",
    "lines.linewidth", "lines.markersize", "lines.markeredgewidth", "grid.linewidth",
    "axes.linewidth", "patch.linewidth",
]  # fmt: skip


def register_fonts() -> None:
    """Add the packaged Geist / Geist Mono files to matplotlib's font manager (idempotent)."""
    known = {f.fname for f in font_manager.fontManager.ttflist}
    for ttf in sorted(FONTS.glob("*.ttf")):
        if str(ttf) not in known:
            font_manager.fontManager.addfont(str(ttf))


def get_theme(name: str | Theme | None = None) -> Theme:
    """Resolve a theme by name. ``None`` falls back to $PLOTKIT_THEME (optional), then light."""
    if isinstance(name, Theme):
        return name
    if name is None:
        name = os.environ.get("PLOTKIT_THEME", "light")
    name = ALIASES.get(name, name)
    try:
        return THEMES[name]
    except KeyError:
        raise ValueError(f"unknown theme {name!r}; expected one of {sorted(THEMES)}") from None


def current() -> Theme:
    """The active theme (light outside any ``theme()`` block)."""
    return _active[-1]


STYLES = pathlib.Path(__file__).parent  # base.mplstyle, light.mplstyle, dark.mplstyle


def style_names(t: Theme) -> list[str]:
    """Dotted style names for the built-in themes, for plain ``plt.style.use``.

    Only "light" and "dark" have sheets; ``theme()`` itself uses ``plotkit.base`` plus
    ``color_rc(t)``, so custom themes need no sheet.
    """
    if t.name not in ("light", "dark"):
        raise ValueError(f"no style sheet for custom theme {t.name!r}; use plotkit.theme(t)")
    return ["plotkit.base", f"plotkit.{t.name}"]


def color_rc(t: Theme) -> dict:
    """The color rcParams of a theme, built from its fields (what light/dark.mplstyle hold)."""
    return {
        "axes.prop_cycle": matplotlib.cycler(color=list(t.series)),
        "figure.facecolor": t.bg,
        "savefig.facecolor": t.bg,
        "axes.facecolor": t.bg,
        "text.color": t.ink,
        "axes.titlecolor": t.ink,
        "axes.labelcolor": t.ink2,
        "xtick.color": t.ink2,
        "ytick.color": t.ink2,
        "axes.edgecolor": t.axis,
        "grid.color": t.grid,
        "scatter.edgecolors": t.bg,
        "image.cmap": seq_cmap_name(t),
    }


def seq_cmap_name(t: Theme) -> str:
    """Registered name of a theme's sequential colormap (registered on first use).

    Built-in ramps are ``plotkit_seq_light`` / ``plotkit_seq_dark``; a custom ramp gets a name
    with a short content hash, so it never overwrites another theme's.
    """
    import hashlib

    builtin = THEMES.get(t.name)
    name = f"plotkit_seq_{t.name}"
    if builtin is None or builtin.seq != t.seq:
        name += "_" + hashlib.sha1(",".join(t.seq).encode()).hexdigest()[:8]
    if name not in matplotlib.colormaps:
        matplotlib.colormaps.register(t.seq_cmap(name))
    return name


def register_colormaps() -> None:
    """Register ``plotkit_seq_{light,dark}`` and ``plotkit_div_{light,dark}`` (idempotent)."""
    for t in THEMES.values():
        for cmap in (t.seq_cmap(f"plotkit_seq_{t.name}"), t.div_cmap(f"plotkit_div_{t.name}")):
            if cmap.name not in matplotlib.colormaps:
                matplotlib.colormaps.register(cmap)


def sheet_rc(name: str) -> dict:
    """The rcParams in one packaged style sheet ("base", "light" or "dark")."""
    return dict(matplotlib.rc_params_from_file(STYLES / f"{name}.mplstyle",
                                               use_default_template=False))  # fmt: skip


def rc(t: Theme) -> dict:
    """The rcParams ``theme(t)`` sets at paper scale: the base sheet plus the theme's colors."""
    return {**sheet_rc("base"), **color_rc(t)}


def _resolve_context(context: str | float) -> float:
    if isinstance(context, (int, float)) and not isinstance(context, bool):
        return float(context)
    try:
        return CONTEXTS[context]
    except KeyError:
        raise ValueError(f"unknown context {context!r}; expected one of {sorted(CONTEXTS)}") from None


@contextlib.contextmanager
def theme(name: str | Theme | None = "light", context: str | float = "paper") -> Iterator[Theme]:
    """Activate a theme for the block; rcParams and the active theme are restored on exit.

    ``context`` ("paper" or "talk", or a number) scales fonts, line widths, markers and the
    plotkit API's pixel sizes and margins together.

    >>> with theme("dark", context="talk") as t:
    ...     fig = make_figure()
    """
    t = get_theme(name)
    k = _resolve_context(context)
    if k != t.scale:
        t = dataclasses.replace(t, scale=k)
    register_fonts()
    register_colormaps()
    _active.append(t)
    try:
        with matplotlib.style.context("plotkit.base"):
            matplotlib.rcParams.update(color_rc(t))
            if k != 1.0:
                rc = matplotlib.rcParams
                matplotlib.rcParams.update({key: rc[key] * k for key in _SCALED_RC})
            yield t
    finally:
        _active.pop()
