"""Themes, fonts and the active-theme context.

Nothing here reads environment variables at import time. The active theme is set with
``with plotkit.theme("dark"): ...`` (or ``plotkit.render_both``), which also scopes the
matplotlib rcParams it changes and restores them on exit.
"""

from __future__ import annotations

import contextlib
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

    @property
    def series(self) -> tuple[str, str, str]:
        """The categorical trio in fixed order. Never cycle past three."""
        return (self.blue, self.orange, self.aqua)

    @property
    def is_dark(self) -> bool:
        return self.name == "dark"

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


def rc(t: Theme) -> dict:
    """The rcParams a theme sets."""
    return {
        "font.family": [SANS],
        "font.size": 10,
        "text.color": t.ink,
        "axes.labelcolor": t.ink2,
        "axes.edgecolor": t.axis,
        "axes.facecolor": t.bg,
        "axes.titlesize": 11,
        "axes.titleweight": "semibold",
        "axes.titlecolor": t.ink,
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
        "axes.labelsize": LABEL_SIZE,
        "axes.prop_cycle": matplotlib.cycler(color=list(t.series)),
        "xtick.color": t.ink2,
        "ytick.color": t.ink2,
        "xtick.labelsize": TICK_SIZE,
        "ytick.labelsize": TICK_SIZE,
        "legend.frameon": False,
        "legend.fontsize": TEXT_SIZE,
        "figure.facecolor": t.bg,
        "savefig.facecolor": t.bg,
        "figure.dpi": 100,
        "savefig.dpi": DPI,
        "svg.fonttype": "none",
        "lines.linewidth": 2,
        "lines.solid_capstyle": "round",
        "lines.solid_joinstyle": "round",
    }


@contextlib.contextmanager
def theme(name: str | Theme | None = "light") -> Iterator[Theme]:
    """Activate a theme for the block; rcParams and the active theme are restored on exit.

    >>> with theme("dark") as t:
    ...     fig = make_figure()
    """
    t = get_theme(name)
    register_fonts()
    _active.append(t)
    try:
        with matplotlib.rc_context(rc(t)):
            yield t
    finally:
        _active.pop()
