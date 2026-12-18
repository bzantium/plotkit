"""plotkit: one matplotlib look for every chart on the blog, in light and dark.

    import plotkit as pk

    def fig():
        t = pk.current()
        f, ax = pk.figure((8, 4.4), title="Throughput by batch size", subtitle="tokens/s")
        ...
        return f

    r = pk.render_both(fig, "throughput", "figures", alt="Throughput doubles with static shapes.")
    print(r.picture("figures/"))   # <picture> that follows the reader's light/dark setting
"""

from .marks import (
    band,
    bar,
    bar_width,
    bare_axes,
    boundaries,
    callouts,
    canvas,
    category_axis,
    colorbar,
    contrast,
    dot,
    end_label_at,
    figure,
    fs,
    finalize,
    footer,
    header,
    heatmap,
    is_numeric,
    label_inside,
    legend,
    line,
    new_figure,
    panel_title,
    SIZES,
    pt,
    px,
    resolve_size,
    size_px,
    range_dot,
    save,
    span,
    spread_labels,
    spread_positions,
    stacked_bar,
    style_axes,
    text_on,
    tile,
    value_label,
)
from .animate import Animated, animate, beat, ease, mix, render_animation
from .cover import (
    SURFACES,
    Surface,
    contact_sheet,
    cover_canvas,
    cover_glow,
    cover_grid,
    cover_label,
    cover_message,
    cover_title,
    get_surface,
    iso_box,
    save_cover,
    shade,
)
from . import cover_raster, poster
from .cover_raster import CARD_THRESHOLDS, CardCheck, card_check, card_sheet
from .finishes import (
    DEFAULT_FINISH,
    FINISHES,
    Finish,
    Press,
    Stage,
    get_finish,
    light_terrain,
    pick_finish,
)
from .render import Rendered, render, render_both
from .theme import (
    CONTEXTS,
    DARK,
    LIGHT,
    MONO,
    SANS,
    THEMES,
    Theme,
    color_rc,
    current,
    get_theme,
    register_colormaps,
    register_fonts,
    style_names,
    theme,
)

# Importing plotkit (also what plt.style.use("plotkit.light") does) makes the packaged fonts and
# colormaps available to matplotlib. No rcParams change until a style or theme() is applied.
register_fonts()
register_colormaps()

__version__ = "0.5.0"

__all__ = [
    "CARD_THRESHOLDS", "CardCheck", "DEFAULT_FINISH", "FINISHES", "Finish", "Press", "Stage",
    "card_check", "card_sheet", "cover_raster", "poster", "get_finish", "light_terrain", "pick_finish",
    "Animated", "animate", "beat", "ease", "mix", "render_animation",
    "CONTEXTS", "DARK", "LIGHT", "SIZES", "MONO", "SANS", "SURFACES", "THEMES", "Rendered",
    "Surface", "Theme", "contact_sheet", "cover_canvas", "cover_glow", "cover_grid", "cover_label",
    "cover_message", "cover_title", "get_surface", "iso_box", "save_cover", "shade",
    "band", "bar", "bar_width", "bare_axes", "boundaries", "callouts", "canvas", "category_axis",
    "color_rc", "colorbar", "contrast", "current", "dot", "end_label_at", "finalize", "figure", "footer", "fs", "get_theme", "header", "heatmap",
    "is_numeric", "label_inside", "legend", "line", "new_figure", "panel_title", "pt", "px", "range_dot", "register_fonts",
    "register_colormaps", "resolve_size", "size_px", "render", "render_both", "save", "span", "spread_labels", "spread_positions", "stacked_bar", "style_axes", "style_names", "text_on", "theme", "tile",
    "value_label",
]  # fmt: skip
