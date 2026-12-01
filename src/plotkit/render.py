"""Render one figure function once per theme, and the Markdown/HTML that shows the right one."""

from __future__ import annotations

import html
import pathlib
import urllib.parse
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass

from .marks import save
from .theme import Theme, get_theme, theme


_URL_SAFE = "/:~@!$&'*+,;=%"  # quote() everything else: spaces, parentheses, '#', '?'


def _url(prefix: str, file: str) -> str:
    return urllib.parse.quote(prefix + file, safe=_URL_SAFE)


@dataclass(frozen=True)
class Rendered:
    """The files ``render_both`` wrote, plus snippets that pick light or dark by reader setting.

    Behaves like the tuple of written PNG paths (iterate, index, ``len``). ``dark`` marks which
    of them are dark renders; it is inferred from the ``-dark`` suffix when not given. The
    snippets are built from these files, so they only ever point at what was rendered.
    """

    name: str
    alt: str
    paths: tuple[str, ...]
    svg_paths: tuple[str, ...] = ()
    dark: tuple[bool, ...] = ()

    def __post_init__(self):
        if not self.dark:
            inferred = tuple(pathlib.Path(p).stem.endswith(f"{self.name}-dark") for p in self.paths)
            object.__setattr__(self, "dark", inferred)

    def __iter__(self) -> Iterator[str]:
        return iter(self.paths)

    def __getitem__(self, i):
        return self.paths[i]

    def __len__(self) -> int:
        return len(self.paths)

    def _pair(self, ext: str) -> tuple[str | None, str | None]:
        """File names (light, dark) with extension ``ext``, from the files actually written."""
        files = self.paths if ext == "png" else self.svg_paths
        if not files:
            raise ValueError(f"no .{ext} files were rendered for {self.name!r}")
        names = [pathlib.Path(f).with_suffix(f".{ext}").name for f in files]
        light = next((n for n, d in zip(names, self.dark) if not d), None)
        dark = next((n for n, d in zip(names, self.dark) if d), None)
        return light, dark

    def picture(self, prefix: str = "", ext: str = "png") -> str:
        """``<picture>`` element (GitHub's documented dark-mode method; works in any HTML page).

        ``prefix`` is prepended to the file names, e.g. ``"gallery/"`` or ``"/img/posts/2026/"``
        (URL-escaped); ``ext="svg"`` points at the SVG pair. If only one theme was rendered, the
        result is a plain ``<img>``.
        """
        light, dark = self._pair(ext)
        alt = html.escape(self.alt, quote=True)
        if light is None or dark is None:
            only = html.escape(_url(prefix, light or dark), quote=True)
            return f'<img alt="{alt}" src="{only}">'
        return (
            f'<picture><source media="(prefers-color-scheme: dark)" '
            f'srcset="{html.escape(_url(prefix, dark), quote=True)}">'
            f'<img alt="{alt}" src="{html.escape(_url(prefix, light), quote=True)}"></picture>'
        )

    def markdown(self, prefix: str = "", ext: str = "png") -> str:
        """Markdown images with GitHub's ``#gh-light-mode-only`` / ``#gh-dark-mode-only``.

        One plain image if only one theme was rendered. ``prefix`` is URL-escaped.
        """
        light, dark = self._pair(ext)
        alt = self.alt.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
        if light is None or dark is None:
            return f"![{alt}]({_url(prefix, light or dark)})"
        return (
            f"![{alt}]({_url(prefix, light)}#gh-light-mode-only)\n"
            f"![{alt}]({_url(prefix, dark)}#gh-dark-mode-only)"
        )


def _check_alt(alt: str) -> str:
    if not isinstance(alt, str) or not alt.strip():
        raise ValueError("alt text is required: describe what the figure shows, in one sentence")
    return " ".join(alt.split())


def render(
    fn: Callable, name: str, outdir="figures", theme_name: str | Theme = "light", *,
    context: str | float = "paper", svg: bool = False, **kwargs,
) -> str:  # fmt: skip
    """Call ``fn(**kwargs)`` under one theme and save ``outdir/name<suffix>.png`` (+ ``.svg``).

    Reserved keywords (consumed here, never passed to ``fn``): ``theme_name``, ``context``, ``svg``;
    every other keyword argument goes to ``fn``.
    """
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

    Reserved keywords (consumed here, never passed to ``fn``): ``alt``, ``themes``, ``context``,
    ``svg``; every other keyword argument (e.g. ``size=``) goes to ``fn``. So a figure function
    must not name its own parameters after those four.

    ``svg=True`` also writes deterministic ``name.svg`` / ``name-dark.svg`` (text as paths).
    ``context="talk"`` scales the figure for slides (pair it with ``size="slide"``).
    ``alt`` is required: one sentence saying what the figure shows. The returned ``Rendered``
    gives ``.picture(prefix)`` and ``.markdown(prefix)`` snippets for posts and READMEs.
    """
    alt = _check_alt(alt)
    resolved = [get_theme(th) for th in themes]
    paths = tuple(
        render(fn, name, outdir, th, context=context, svg=svg, **kwargs) for th in resolved
    )
    svgs = tuple(str(pathlib.Path(p).with_suffix(".svg")) for p in paths) if svg else ()
    dark = tuple(th.is_dark for th in resolved)
    return Rendered(name=name, alt=alt, paths=paths, svg_paths=svgs, dark=dark)
