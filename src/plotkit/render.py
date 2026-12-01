"""Render one figure function once per theme, and the Markdown/HTML that shows the right one."""

from __future__ import annotations

import html
import pathlib
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass

from .marks import save
from .theme import SUFFIX, Theme, get_theme, theme


@dataclass(frozen=True)
class Rendered:
    """The files ``render_both`` wrote, plus snippets that pick light or dark by reader setting.

    Iterating yields the written paths (light first).
    """

    name: str
    alt: str
    paths: tuple[str, ...]
    svg_paths: tuple[str, ...] = ()

    def __iter__(self) -> Iterator[str]:
        return iter(self.paths)

    def _src(self, prefix: str, theme_name: str, ext: str = "png") -> str:
        return f"{prefix}{self.name}{SUFFIX[theme_name]}.{ext}"

    def picture(self, prefix: str = "", ext: str = "png") -> str:
        """``<picture>`` element (GitHub's documented dark-mode method; works in any HTML page).

        ``prefix`` is prepended to the file names, e.g. ``"gallery/"`` or ``"/img/posts/2026/"``;
        ``ext="svg"`` points at the SVG pair instead.
        """
        alt = html.escape(self.alt, quote=True)
        dark = html.escape(self._src(prefix, "dark", ext), quote=True)
        light = html.escape(self._src(prefix, "light", ext), quote=True)
        return (
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}">'
            f'<img alt="{alt}" src="{light}"></picture>'
        )

    def markdown(self, prefix: str = "") -> str:
        """Two Markdown images with GitHub's ``#gh-light-mode-only`` / ``#gh-dark-mode-only``."""
        alt = self.alt.replace("[", "\\[").replace("]", "\\]")
        return (
            f"![{alt}]({self._src(prefix, 'light')}#gh-light-mode-only)\n"
            f"![{alt}]({self._src(prefix, 'dark')}#gh-dark-mode-only)"
        )


def _check_alt(alt: str) -> str:
    if not isinstance(alt, str) or not alt.strip():
        raise ValueError("alt text is required: describe what the figure shows, in one sentence")
    return " ".join(alt.split())


def render(
    fn: Callable, name: str, outdir="figures", theme_name: str | Theme = "light", *,
    context: str | float = "paper", svg: bool = False, **kwargs,
) -> str:  # fmt: skip
    """Call ``fn(**kwargs)`` under one theme and save ``outdir/name[-dark].png`` (+ ``.svg``)."""
    t = get_theme(theme_name)
    with theme(t, context=context):
        fig = fn(**kwargs)
        return save(fig, pathlib.Path(outdir) / f"{name}{t.suffix}.png", svg=svg)


def render_both(
    fn: Callable,
    name: str,
    outdir="figures",
    *,
    alt: str,
    themes: Sequence[str | Theme] = ("light", "dark"),
    context: str | float = "paper",
    svg: bool = False,
    **kwargs,
) -> Rendered:
    """Write ``name.png`` (light) and ``name-dark.png`` (dark). ``fn`` returns a Figure.

    ``svg=True`` also writes deterministic ``name.svg`` / ``name-dark.svg`` (text as paths).
    ``context="talk"`` scales the figure for slides (pair it with ``size="slide"``).
    ``alt`` is required: one sentence saying what the figure shows. The returned ``Rendered``
    gives ``.picture(prefix)`` and ``.markdown(prefix)`` snippets for posts and READMEs.
    """
    alt = _check_alt(alt)
    paths = tuple(
        render(fn, name, outdir, th, context=context, svg=svg, **kwargs) for th in themes
    )
    svgs = tuple(str(pathlib.Path(p).with_suffix(".svg")) for p in paths) if svg else ()
    return Rendered(name=name, alt=alt, paths=paths, svg_paths=svgs)
