"""Render one figure function once per theme."""

from __future__ import annotations

import pathlib
from collections.abc import Callable, Sequence

from .marks import save
from .theme import SUFFIX, get_theme, theme


def render(fn: Callable, name: str, outdir="figures", theme_name: str = "light", **kwargs) -> str:
    """Call ``fn(**kwargs)`` under one theme and save ``outdir/name[-dark].png``."""
    t = get_theme(theme_name)
    with theme(t):
        fig = fn(**kwargs)
        return save(fig, pathlib.Path(outdir) / f"{name}{SUFFIX[t.name]}.png")


def render_both(
    fn: Callable, name: str, outdir="figures", themes: Sequence[str] = ("light", "dark"), **kwargs
) -> list[str]:
    """Write ``name.png`` (light) and ``name-dark.png`` (dark). ``fn`` returns a Figure."""
    return [render(fn, name, outdir, th, **kwargs) for th in themes]
