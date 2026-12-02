"""Short looping animations for posts: one figure function, rendered per theme to MP4 + WebM
(silent, loopable) and a poster PNG of the last frame.

Use an animation only when change over time is the point (a schedule, a queue, a kernel walking a
block). The poster is the figure for anyone who doesn't see it move (link previews, readers who
ask for reduced motion, a README), so the last frame must hold the conclusion on its own.
"""

from __future__ import annotations

import html
import pathlib
import shutil
import subprocess
import urllib.parse
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np

from .marks import finalize
from .theme import Theme, current, get_theme, theme

_URL_SAFE = "/:~@!$&'*+,;=%"
_CODECS = {
    # flat diagrams compress well; these settings keep a 6 s loop at 1800 px well under 2 MB
    "mp4": ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "26",
            "-movflags", "+faststart", "-tune", "animation"],
    "webm": ["-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-crf", "36", "-b:v", "0",
             "-row-mt", "1", "-deadline", "good"],
}  # fmt: skip


def ease(x: float, kind: str = "inout") -> float:
    """Eased progress for ``x`` in [0, 1] (clipped). ``"inout"`` (cubic) for things that move on
    screen, ``"out"`` for things that arrive or appear, ``"in"`` for things that leave, ``"linear"``
    only for a continuous process (a clock, a sweep at constant speed)."""
    x = min(1.0, max(0.0, float(x)))
    if kind == "linear":
        return x
    if kind == "out":
        return 1 - (1 - x) ** 3
    if kind == "in":
        return x**3
    if kind == "inout":
        return 4 * x**3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
    raise ValueError(f"unknown easing {kind!r}; use inout, out, in or linear")


def beat(i: float, start: float, length: float, kind: str = "inout") -> float:
    """Eased progress of a step that starts at frame ``start`` and lasts ``length`` frames:
    0 before it, 1 after it. Script an animation as a list of beats."""
    return ease((i - start) / length if length > 0 else float(i >= start), kind)


def mix(a: str, b: str, x: float) -> tuple[float, float, float]:
    """The color ``x`` of the way from ``a`` to ``b`` (for a glow that fades, a tile that fills)."""
    from matplotlib.colors import to_rgb

    ca, cb = np.array(to_rgb(a)), np.array(to_rgb(b))
    return tuple(ca + (cb - ca) * min(1.0, max(0.0, x)))


def _url(prefix: str, file: str) -> str:
    return urllib.parse.quote(prefix + file, safe=_URL_SAFE)


@dataclass(frozen=True)
class Animated:
    """What ``animate`` wrote: per theme a poster PNG and the videos, plus snippets.

    Behaves like the tuple of every written path. ``posters`` and ``videos`` are per theme, in the
    order of ``themes``; ``dark`` marks the dark ones.
    """

    name: str
    alt: str
    posters: tuple[str, ...]
    videos: tuple[tuple[str, ...], ...]
    dark: tuple[bool, ...]

    def __iter__(self) -> Iterator[str]:
        for poster, vids in zip(self.posters, self.videos):
            yield poster
            yield from vids

    def __len__(self) -> int:
        return len(self.posters) + sum(len(v) for v in self.videos)

    def _video(self, i: int, prefix: str) -> str:
        poster = pathlib.Path(self.posters[i]).name
        sources = "".join(
            f'<source src="{html.escape(_url(prefix, pathlib.Path(v).name), quote=True)}" '
            f'type="video/{pathlib.Path(v).suffix[1:]}">'
            for v in sorted(self.videos[i], key=lambda v: not v.endswith(".webm"))  # webm first
        )
        alt = html.escape(self.alt, quote=True)
        return (
            f'<video data-anim muted loop playsinline preload="none" aria-label="{alt}" '
            f'poster="{html.escape(_url(prefix, poster), quote=True)}">{sources}</video>'
        )

    def html(self, prefix: str = "") -> str:
        """The bzantium.github.io markup: one ``<video>`` per theme, each in a ``only-light`` or
        ``only-dark`` span, ``muted loop playsinline``, no ``autoplay`` (the site's script plays
        the visible one while it is on screen, and leaves the poster for reduced motion)."""
        parts = []
        for i, d in enumerate(self.dark):
            parts.append(f'<span class="only-{"dark" if d else "light"}">{self._video(i, prefix)}</span>')
        if len(parts) == 1:
            return self._video(0, prefix)
        return "".join(parts)

    def markdown(self, prefix: str = "") -> str:
        """The posters as GitHub Markdown (READMEs don't play video inline): the last frame,
        light and dark."""
        alt = self.alt.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
        names = [pathlib.Path(p).name for p in self.posters]
        light = next((n for n, d in zip(names, self.dark) if not d), None)
        dark = next((n for n, d in zip(names, self.dark) if d), None)
        if light is None or dark is None:
            return f"![{alt}]({_url(prefix, light or dark)})"
        return (
            f"![{alt}]({_url(prefix, light)}#gh-light-mode-only)\n"
            f"![{alt}]({_url(prefix, dark)}#gh-dark-mode-only)"
        )


def _encoders(path_base: pathlib.Path, w: int, h: int, fps: int, formats: Sequence[str]):
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise RuntimeError("animate needs ffmpeg on PATH (apt install ffmpeg / brew install ffmpeg)")
    procs = []
    for fmt in formats:
        out = path_base.parent / f"{path_base.name}.{fmt}"  # not with_suffix: names may have dots
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
               "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-an", *_CODECS[fmt], str(out)]  # fmt: skip
        procs.append((out, subprocess.Popen(cmd, stdin=subprocess.PIPE)))
    return procs


def _write(procs, data: bytes) -> None:
    for _, p in procs:
        if p.poll() is None:
            try:
                p.stdin.write(data)
            except BrokenPipeError:  # this encoder died; its exit code is reported at the end
                pass


def render_animation(
    fn: Callable, name: str, outdir="figures", theme_name: str | Theme = "light", *,
    frames: int, fps: int = 30, hold: float = 1.5, fade: float = 0.5,
    context: str | float = "paper", formats: Sequence[str] = ("mp4", "webm"), dpi: int = 200,
    **kwargs,
) -> tuple[str, tuple[str, ...]]:  # fmt: skip
    """One theme: ``fn(**kwargs)`` returns ``(fig, update)``; ``update(i)`` sets the figure to
    frame ``i`` of ``frames``. Writes the videos and ``name<suffix>.png`` (the last frame, the
    exact pixels of the video's last frame), and returns ``(poster, videos)``. ``hold`` seconds
    of the last frame end each loop, then ``fade`` seconds cross-fade back to the first frame, so
    the loop has no visible seam."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    unknown = [f for f in formats if f not in _CODECS]
    if unknown:
        raise ValueError(f"unknown format {unknown[0]!r}; use {sorted(_CODECS)}")
    t = get_theme(theme_name)
    base = pathlib.Path(outdir) / f"{name}{t.suffix}"
    base.parent.mkdir(parents=True, exist_ok=True)
    with theme(t, context=context):
        fig, update = fn(**kwargs)
        try:
            canvas = FigureCanvasAgg(fig)
            fig.set_dpi(dpi)
            fig.patch.set_facecolor(current().bg)
            update(0)
            finalize(fig)  # once, on the first frame: labels don't move between frames

            def grab():
                canvas.draw()
                return np.asarray(canvas.buffer_rgba()).copy()

            first = last = grab()  # the size comes from the rendered buffer itself
            h, w = first.shape[:2]
            procs = _encoders(base, w, h, fps, formats)
            try:
                for i in range(frames):
                    if i:
                        update(i)
                        last = grab()
                    if last.shape != first.shape:
                        raise RuntimeError("the figure changed size between frames; keep it fixed")
                    _write(procs, last.tobytes())
                for _ in range(round(hold * fps)):
                    _write(procs, last.tobytes())
                n_fade = round(fade * fps)
                a, b = last.astype(np.float32), first.astype(np.float32)
                for k in range(1, n_fade + 1):
                    x = ease(k / (n_fade + 1), "inout")
                    _write(procs, (a + (b - a) * x).round().astype(np.uint8).tobytes())
            finally:
                for _, p in procs:
                    try:
                        p.stdin.close()
                    except BrokenPipeError:
                        pass
                codes = [p.wait() for _, p in procs]
            if any(codes):
                raise RuntimeError(f"ffmpeg failed while writing {base}: exit codes {codes}")
            poster = base.parent / f"{base.name}.png"
            plt.imsave(poster, last)  # the video's last frame, pixel for pixel
        finally:
            plt.close(fig)
    return str(poster), tuple(str(out) for out, _ in procs)


def animate(
    fn: Callable, name: str, outdir="figures", *, alt: str, frames: int, fps: int = 30,
    hold: float = 1.5, fade: float = 0.5, themes: Sequence[str | Theme] = ("light", "dark"),
    context: str | float = "paper", formats: Sequence[str] = ("mp4", "webm"), **kwargs,
) -> Animated:  # fmt: skip
    """Write ``name.mp4``/``.webm``/``.png`` (light) and ``name-dark.*`` (dark).

    ``fn(**kwargs)`` returns ``(fig, update)``: build the figure once, then ``update(i)`` moves
    the artists to frame ``i`` (``0 <= i < frames``); the figure's size must not change. The loop
    is ``frames / fps`` seconds, ``hold`` seconds on the last frame (also the poster), and a
    ``fade`` back to the first frame. Script it with ``pk.beat`` and ``pk.ease`` (see the skill).
    ``alt`` is required and should state what the last frame shows.
    """
    if not isinstance(alt, str) or not alt.strip():
        raise ValueError("alt text is required: describe what the animation shows, in one sentence")
    if frames < 2:
        raise ValueError("an animation needs at least 2 frames")
    resolved = [get_theme(th) for th in themes]
    if not resolved:
        raise ValueError("themes is empty: render at least one theme")
    opts = {"frames": frames, "fps": fps, "hold": hold, "fade": fade, "context": context,
            "formats": formats}
    out = [render_animation(fn, name, outdir, th, **opts, **kwargs) for th in resolved]
    return Animated(name=name, alt=" ".join(alt.split()), posters=tuple(p for p, _ in out),
                    videos=tuple(v for _, v in out), dark=tuple(th.is_dark for th in resolved))  # fmt: skip
