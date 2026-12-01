"""plotkit: one matplotlib look for every chart on the blog, in light and dark.

    import plotkit as pk

    def fig():
        t = pk.current()
        f, ax = pk.figure((8, 4.4), title="Throughput by batch size", subtitle="tokens/s")
        ...
        return f

    pk.render_both(fig, "throughput", "figures")   # figures/throughput.png + throughput-dark.png
"""

from .marks import (
    band,
    bar,
    bar_width,
    bare_axes,
    boundaries,
    canvas,
    category_axis,
    colorbar,
    contrast,
    dot,
    figure,
    footer,
    header,
    heatmap,
    is_numeric,
    label_inside,
    legend,
    line,
    new_figure,
    panel_title,
    px,
    range_dot,
    save,
    span,
    stacked_bar,
    style_axes,
    text_on,
    tile,
    value_label,
)
from .render import render, render_both
from .theme import DARK, LIGHT, MONO, SANS, THEMES, Theme, current, get_theme, register_fonts, theme

__version__ = "0.1.0"

__all__ = [
    "DARK", "LIGHT", "MONO", "SANS", "THEMES", "Theme",
    "band", "bar", "bar_width", "bare_axes", "boundaries", "canvas", "category_axis",
    "colorbar", "contrast", "current", "dot", "figure", "footer", "get_theme", "header", "heatmap",
    "is_numeric", "label_inside", "legend", "line", "new_figure", "panel_title", "px", "range_dot", "register_fonts",
    "render", "render_both", "save", "span", "stacked_bar", "style_axes", "text_on", "theme", "tile",
    "value_label",
]  # fmt: skip
