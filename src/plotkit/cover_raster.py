"""cover_raster: a small raster compositor for covers (numpy + Pillow, no other dependency).

matplotlib draws flat vector patches. A cover that should look printed or lit needs what patches
can't give: inks that multiply where they overlap, light that adds up and blooms, halftone dots,
plates printed a little off register, paper and film grain. This module composes in float RGB at
2x (3200 x 1800 by default) and downsamples to the 1600 x 900 cover.

Coordinates are the cover's: 160 x 90 units, origin bottom left, y up (1 unit = 10 px of the
final cover). Every shape helper returns a *mask* (a float array the size of the canvas, 0..1,
anti-aliased); ``Canvas.paint`` puts a color through a mask with a blend mode.

    from plotkit import cover_raster as cr

    c = cr.Canvas("#e8ebec", seed=3)
    dots = cr.halftone(c, c.full(0.3), angle=15, cell=1.1) * c.rect(20, 20, 60, 40)
    c.paint(dots, "#0078bf", mode="multiply")
    c.grain(0.02)
    c.save("cover.png")

Everything random (grain, ink blotches, misregistration) comes from the canvas ``seed``, so the
same code and seed give the same pixels.

``card_check`` measures a finished cover at card size (360 px wide); see its docstring for the
metric and thresholds.
"""

from __future__ import annotations

import math
import pathlib
import zlib
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw

W, H = 160, 90  # cover units
OUT = (1600, 900)  # final cover size in px
CARD_WIDTH = 360  # phone card / link preview width the check renders at


# --- colors and arrays -------------------------------------------------------------------------


def rgb(color) -> np.ndarray:
    """'#rrggbb' (or an RGB triple in 0..1) as a float32 array."""
    if isinstance(color, str):
        c = color.lstrip("#")
        return np.array([int(c[i : i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.asarray(color, np.float32)


def mix(a, b, t):
    """Linear mix of two colors (hex or arrays); ``t`` may be an array with a trailing axis."""
    return rgb(a) * (1 - np.asarray(t, np.float32)) + rgb(b) * np.asarray(t, np.float32)


def gaussian(a, sigma: float) -> np.ndarray:
    """Gaussian blur of a 2D (or HxWxC) array, ``sigma`` in pixels, reflected edges.

    Done in the frequency domain, so a wide bloom costs the same as a narrow one."""
    a = np.asarray(a, np.float32)
    if sigma <= 0:
        return a
    p = int(min(max(a.shape[:2]) - 1, math.ceil(3 * sigma)))
    pad = [(p, p), (p, p)] + [(0, 0)] * (a.ndim - 2)
    b = np.pad(a, pad, mode="reflect")
    h, w = b.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    k = np.exp(-2 * (math.pi * sigma) ** 2 * (fy**2 + fx**2)).astype(np.float32)
    if a.ndim == 3:
        k = k[..., None]
    out = np.fft.irfft2(np.fft.rfft2(b, axes=(0, 1)) * k, s=(h, w), axes=(0, 1))
    return out[p : p + a.shape[0], p : p + a.shape[1]].astype(np.float32)


def resample(a, shape: tuple[int, int], smooth: bool = True) -> np.ndarray:
    """Resize a 2D float array to ``shape`` (rows, cols): bicubic, or nearest with smooth=False."""
    im = Image.fromarray(np.asarray(a, np.float32), "F")
    out = im.resize((shape[1], shape[0]), Image.BICUBIC if smooth else Image.NEAREST)
    return np.asarray(out, np.float32)


def shift(a, dy: int, dx: int) -> np.ndarray:
    """Shift a 2D array by whole pixels, repeating the edge (no wrap-around)."""
    h, w = a.shape[:2]
    iy = np.clip(np.arange(h) - dy, 0, h - 1)
    ix = np.clip(np.arange(w) - dx, 0, w - 1)
    return a[iy][:, ix]


def smoothstep(e0: float, e1: float, x):
    t = np.clip((np.asarray(x, np.float32) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# --- the canvas ----------------------------------------------------------------------------------


class Canvas:
    """A float RGB image in cover units. ``ss`` is the supersampling factor (2: compose at
    3200 x 1800, the default; 1: compose at 1600 x 900, about 4x faster, for tests and drafts)."""

    def __init__(self, bg="#000000", ss: int = 2, seed: int = 0):
        self.ss = int(ss)
        self.px = 10 * self.ss  # pixels per unit
        self.w, self.h = W * self.px, H * self.px
        self.seed = int(seed)
        self.img = np.empty((self.h, self.w, 3), np.float32)
        self.img[:] = rgb(bg)
        self._grid = None

    # randomness: one stream per tag, so adding a layer never changes another layer's noise
    def rng(self, tag: str) -> np.random.Generator:
        return np.random.default_rng([self.seed, zlib.crc32(tag.encode())])

    def noise(self, tag: str, sigma: float | tuple[float, float] = 0.0) -> np.ndarray:
        """Unit-variance noise the size of the canvas, blurred by ``sigma`` units (a pair gives
        (y, x) for directional fibre)."""
        n = self.rng(tag).standard_normal((self.h, self.w)).astype(np.float32)
        if sigma:
            sy, sx = (sigma, sigma) if np.isscalar(sigma) else sigma
            if sy == sx:
                n = gaussian(n, sy * self.px)
            else:  # anisotropic: blur rows and columns separately
                n = gaussian(n, sx * self.px) if sx else n
                n = gaussian(n.T, sy * self.px).T if sy else n
            n /= n.std() + 1e-6
        return n

    # coordinates
    def xy(self, x: float, y: float) -> tuple[float, float]:
        return x * self.px, (H - y) * self.px

    def grid(self) -> tuple[np.ndarray, np.ndarray]:
        """Unit coordinates (X, Y) of every pixel center, y up."""
        if self._grid is None:
            xs = ((np.arange(self.w) + 0.5) / self.px).astype(np.float32)
            ys = (H - (np.arange(self.h) + 0.5) / self.px).astype(np.float32)
            self._grid = np.meshgrid(xs, ys)
        return self._grid

    def zeros(self) -> np.ndarray:
        return np.zeros((self.h, self.w), np.float32)

    def full(self, v: float) -> np.ndarray:
        return np.full((self.h, self.w), v, np.float32)

    # masks
    def _mask(self, draw, blur: float) -> np.ndarray:
        # PIL fills at canvas size; with the canvas at 2x, edges come out clean after the
        # final downsample.
        m = Image.new("L", (self.w, self.h), 0)
        draw(ImageDraw.Draw(m))
        a = np.asarray(m, np.float32) / 255
        return gaussian(a, blur * self.px) if blur else a

    def poly(self, pts, blur: float = 0.0) -> np.ndarray:
        return self.polys([pts], blur)

    def polys(self, list_of_pts, blur: float = 0.0) -> np.ndarray:
        def draw(d):
            for pts in list_of_pts:
                d.polygon([self.xy(*p) for p in pts], fill=255)

        return self._mask(draw, blur)

    def rect(self, x, y, w, h, r: float = 0.0, blur: float = 0.0) -> np.ndarray:
        return self.rects([(x, y, w, h)], r, blur)

    def rects(self, boxes, r: float = 0.0, blur: float = 0.0) -> np.ndarray:
        """Many (x, y, w, h) boxes in one mask (much faster than combining single rects).
        Square boxes get exact area coverage, so a box thinner than a pixel still shows."""
        if not r:
            out = self.zeros()
            for x, y, w, h in boxes:
                X0, Y1 = self.xy(x, y)
                X1, Y0 = self.xy(x + w, y + h)
                c0, c1 = max(int(math.floor(X0)), 0), min(int(math.ceil(X1)), self.w)
                r0, r1 = max(int(math.floor(Y0)), 0), min(int(math.ceil(Y1)), self.h)
                if c1 <= c0 or r1 <= r0:
                    continue
                cx = np.arange(c0, c1, dtype=np.float32)
                ry = np.arange(r0, r1, dtype=np.float32)
                fx = np.clip(np.minimum(cx + 1, X1) - np.maximum(cx, X0), 0, 1)
                fy = np.clip(np.minimum(ry + 1, Y1) - np.maximum(ry, Y0), 0, 1)
                np.maximum(out[r0:r1, c0:c1], fy[:, None] * fx[None, :], out=out[r0:r1, c0:c1])
            return gaussian(out, blur * self.px) if blur else out

        def draw(d):
            for x, y, w, h in boxes:
                x0, y1 = self.xy(x, y)
                x1, y0 = self.xy(x + w, y + h)
                if r:
                    d.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=r * self.px, fill=255)
                else:
                    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=255)

        return self._mask(draw, blur)

    def ellipse(self, cx, cy, rx, ry=None, blur: float = 0.0) -> np.ndarray:
        ry = rx if ry is None else ry

        def draw(d):
            x0, y0 = self.xy(cx - rx, cy + ry)
            x1, y1 = self.xy(cx + rx, cy - ry)
            d.ellipse([x0, y0, x1, y1], fill=255)

        return self._mask(draw, blur)

    def line(self, pts, width: float, blur: float = 0.0, caps: bool = True) -> np.ndarray:
        """A polyline ``width`` units wide with round joints (and round caps)."""

        def draw(d):
            d.line([self.xy(*p) for p in pts], fill=255, width=max(1, round(width * self.px)),
                   joint="curve")  # fmt: skip
            if caps:
                rr = width * self.px / 2
                for p in (pts[0], pts[-1]):
                    X, Y = self.xy(*p)
                    d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=255)

        return self._mask(draw, blur)

    def arc(self, cx, cy, r, a0, a1, width: float, blur: float = 0.0, steps: int = 90):
        """A circular arc from angle ``a0`` to ``a1`` (degrees, counterclockwise from +x)."""
        t = np.radians(np.linspace(a0, a1, steps))
        return self.line(list(zip(cx + r * np.cos(t), cy + r * np.sin(t))), width, blur)

    def field(self, arr, x, y, w, h, smooth: bool = True) -> tuple[np.ndarray, np.ndarray]:
        """Stretch a 2D array (row 0 = bottom) over the unit box (x, y, w, h). Returns the
        canvas-sized array and the mask of where it lands."""
        out, m = self.zeros(), self.zeros()
        X0, Y1 = (int(round(v)) for v in self.xy(x, y))
        X1, Y0 = (int(round(v)) for v in self.xy(x + w, y + h))
        z = resample(np.flipud(np.asarray(arr, np.float32)), (Y1 - Y0, X1 - X0), smooth)
        ys, xs = slice(max(Y0, 0), min(Y1, self.h)), slice(max(X0, 0), min(X1, self.w))
        out[ys, xs] = z[ys.start - Y0 : ys.stop - Y0, xs.start - X0 : xs.stop - X0]
        m[ys, xs] = 1
        return out, m

    def offset(self, mask, dx: float, dy: float) -> np.ndarray:
        """The mask moved by (dx, dy) units (whole pixels)."""
        return shift(mask, -round(dy * self.px), round(dx * self.px))

    # painting
    def paint(self, mask, color, alpha: float = 1.0, mode: str = "normal") -> Canvas:
        """Composite ``color`` (hex, RGB, or an HxWx3 array) through ``mask``.

        Modes: ``normal``; ``multiply`` (ink on paper: overlaps darken, white is a no-op);
        ``screen`` (light: overlaps brighten, black is a no-op); ``add`` (emission)."""
        c = rgb(color) if isinstance(color, str) else np.asarray(color, np.float32)
        if c.ndim == 1:
            c = c[None, None, :]
        a = (np.clip(mask, 0, 1) * alpha)[..., None]
        base = self.img
        if mode == "normal":
            top = c
        elif mode == "multiply":
            top = base * c
        elif mode == "screen":
            top = 1 - (1 - base) * (1 - c)
        elif mode == "add":
            top = base + c
        else:
            raise ValueError(f"unknown blend mode {mode!r}")
        self.img = base * (1 - a) + top * a
        return self

    def bloom(self, mask, color, radius: float = 2.0, strength: float = 0.8) -> Canvas:
        """Light spilling from ``mask``: a blur ``radius`` units wide, screened on."""
        g = gaussian(np.clip(mask, 0, 1), radius * self.px)
        return self.paint(np.clip(g, 0, 1), color, strength, "screen")

    def grain(self, amount: float = 0.02, size: float = 0.08, tag: str = "grain") -> Canvas:
        """Film or paper grain: ``amount`` is the standard deviation in 0..1 RGB (0.02 = 2%)."""
        self.img = self.img + amount * self.noise(tag, size)[..., None]
        return self

    def vignette(self, strength: float = 0.25) -> Canvas:
        X, Y = self.grid()
        d = ((X - W / 2) / (W / 2)) ** 2 + ((Y - H / 2) / (H / 2)) ** 2
        self.img *= (1 - strength * np.clip(d, 0, 2) / 2)[..., None]
        return self

    # output
    def image(self) -> Image.Image:
        """The finished 1600 x 900 cover as a PIL image."""
        a = (np.clip(self.img, 0, 1) * 255 + 0.5).astype(np.uint8)
        im = Image.fromarray(a)
        return im if im.size == OUT else im.resize(OUT, Image.LANCZOS)

    def save(self, path, quality: int = 90) -> str:
        """Write the 1600 x 900 cover. ``.png`` (lossless) or ``.jpg`` / ``.webp`` (``quality``):
        grain makes PNG covers 2-3 MB, a JPEG at 90 is about a tenth of that and looks the same."""
        path = pathlib.Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        im = self.image()
        if path.suffix.lower() in (".jpg", ".jpeg", ".webp"):
            im.save(path, quality=quality, optimize=True)
        else:
            im.save(path, optimize=True)
        return str(path)


def halftone(c: Canvas, tone, angle: float = 15, cell: float = 1.1, gain: float = 1.0):
    """Amplitude-modulated dots: ``tone`` (canvas-sized or scalar, 0..1 ink coverage) becomes an
    ink mask on a screen of ``cell`` units, rotated ``angle`` degrees, with area-true dot sizes.

    Use a different angle per ink (15, 45, 75 are the classic ones) so overprinted screens make a
    rosette instead of a moire. Keep ``cell`` at 0.9 units or more: finer dots turn to flat gray
    at card size."""
    X, Y = c.grid()
    a = math.radians(angle)
    u = (X * math.cos(a) + Y * math.sin(a)) / cell
    v = (-X * math.sin(a) + Y * math.cos(a)) / cell
    d = np.sqrt((u - np.round(u)) ** 2 + (v - np.round(v)) ** 2)  # 0 at a dot center
    tone = np.broadcast_to(np.asarray(tone, np.float32), X.shape)
    r = np.sqrt(np.clip(tone * gain, 0, 1) / math.pi)
    edge = 1.2 / (cell * c.px)  # about one pixel of anti-aliasing
    # past 78% coverage the dots merge: fade to solid so dark tones aren't a grid of holes
    solid = smoothstep(0.78, 0.95, tone * gain)
    return np.maximum(np.clip((r - d) / edge + 0.5, 0, 1), solid).astype(np.float32)


# --- height fields (for relief and terrain) ------------------------------------------------------


def sample(a, yy, xx) -> np.ndarray:
    """Bilinear lookup of 2D array ``a`` at fractional (row, col) positions, edges clamped."""
    h, w = a.shape
    yy = np.clip(yy, 0, h - 1.001)
    xx = np.clip(xx, 0, w - 1.001)
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = yy - y0, xx - x0
    top = a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx
    bot = a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx
    return (top * (1 - fy) + bot * fy).astype(np.float32)


def terrain(shape: tuple[int, int], seed: int = 7, scales=(40, 18, 8), weights=(1.0, 0.5, 0.14),
            warp: float = 10.0, ridged: bool = True, sharp: float = 1.0) -> np.ndarray:  # fmt: skip
    """A 0..1 mountain height field of ``shape`` (rows, cols): ridged noise at a few ``scales``
    (blur widths in cells), with domain warping so ridges curve like real ones instead of
    sitting on a grid. Keep the smallest scale near 2 cover units: finer ridges turn to mush at
    card size. ``sharp`` > 1 narrows the ridge crests (alpine), < 1 rounds them (hills)."""
    rng = np.random.default_rng(seed)
    h, w = shape
    wy = gaussian(rng.standard_normal(shape), max(scales) * 0.8)
    wx = gaussian(rng.standard_normal(shape), max(scales) * 0.8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yy = yy + warp * wy / (wy.std() + 1e-6)
    xx = xx + warp * wx / (wx.std() + 1e-6)
    z = np.zeros(shape, np.float32)
    for sc, wt in zip(scales, weights):
        n = gaussian(rng.standard_normal(shape), sc)
        n = sample(n / (n.std() + 1e-6), yy, xx)
        z += wt * ((1 - np.minimum(np.abs(n), 1)) ** sharp if ridged else n)
    return (z - z.min()) / (z.max() - z.min() + 1e-9)


def hillshade(z, cell: float, az: float = 315, alt: float = 38, exag: float = 7.0) -> np.ndarray:
    """Lambert shading 0..1 of height field ``z`` (rows = y up) with cells ``cell`` units apart,
    lit from azimuth ``az`` (degrees clockwise from north) at elevation ``alt``."""
    gy, gx = np.gradient(np.asarray(z, np.float32) * exag, cell)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    a, e = math.radians(az), math.radians(alt)
    return np.clip(np.sin(e) * np.sin(slope) + np.cos(e) * np.cos(slope) * np.cos(a - aspect), 0, 1)


def cast_shadow(z, cell: float, height: float, toward=(-0.92, 0.38), alt: float = 24.0,
                steps: int = 80, soft: float = 1.0) -> np.ndarray:  # fmt: skip
    """1 where the height field shades itself (0 = lit), for a light coming from direction
    ``toward`` (map x, y; unit-ish) at elevation ``alt`` degrees. ``height`` is the world height
    of z = 1 in the same units as ``cell``. Marches each cell toward the light and checks whether
    terrain rises above the ray. ``soft`` blurs the edge (in cells)."""
    z = np.asarray(z, np.float32) * height
    d = np.asarray(toward, np.float32)
    d /= np.linalg.norm(d)
    rise = math.tan(math.radians(alt)) * cell
    sh = np.zeros_like(z)
    for s in range(1, steps + 1):
        dy, dx = int(round(s * d[1])), int(round(s * d[0]))
        ahead = shift(z, -dy, -dx)  # value at (r + dy, c + dx)
        dist = math.hypot(dx, dy)
        sh = np.maximum(sh, np.clip((ahead - z - dist * rise) / (0.5 * height + 1e-6) * 6, 0, 1))
    return gaussian(sh, soft) if soft else sh


# --- the card-size check -------------------------------------------------------------------------


def _lab(rgb8: np.ndarray) -> np.ndarray:
    """sRGB (0..255) to CIELAB (D65)."""
    a = rgb8 / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], -1)  # fmt: skip


# Thresholds, set from the cover study of 2026-12-18 (docs/cards.md lists every score):
# the six direction samples that read at card size scored lum_range 41-76, figure_contrast 44-102,
# figure_area 5.7-20%; the covers that did not (the dull landslide draft, the 11-30 and 12-05
# chart covers) scored figure_contrast 24-37 or figure_area under 4%.
CARD_THRESHOLDS = {"lum_range": 35.0, "figure_contrast": 40.0, "figure_area": 4.0}


@dataclass
class CardCheck:
    """What a cover looks like at card size. See ``card_check``."""

    lum_range: float
    figure_contrast: float
    figure_area: float
    thresholds: dict = field(default_factory=lambda: dict(CARD_THRESHOLDS))

    @property
    def failures(self) -> list[str]:
        return [f"{k} {getattr(self, k):.1f} < {v:g}" for k, v in self.thresholds.items()
                if getattr(self, k) < v]  # fmt: skip

    @property
    def ok(self) -> bool:
        return not self.failures

    def __str__(self) -> str:
        s = (f"lum_range {self.lum_range:.1f}, figure_contrast {self.figure_contrast:.1f}, "
             f"figure_area {self.figure_area:.1f}%")  # fmt: skip
        return s + ("" if self.ok else "  FAIL: " + "; ".join(self.failures))


def card_check(cover, width: int = CARD_WIDTH, thresholds: dict | None = None) -> CardCheck:
    """Shrink a cover (path, PIL image or Canvas) to ``width`` px, the size of a phone card or a
    link preview, and measure whether its picture still reads there.

    The card is blurred by 1.5 px first (what survives as a shape, not as grain or halftone dots)
    and converted to CIELAB. Then:

    - ``lum_range``: L* at the 98th minus L* at the 2nd percentile (0..100). Low means every
      tone sits in the middle: the muddy, all-midtone look. Covers that read score 41 to 76.
    - ``figure_contrast``: the 95th percentile of the color difference (Delta E 1976) between each
      pixel and the cover's median color, its ground. How far the strongest 5% of the picture
      stands from the ground, in hue as well as lightness (a yellow ink on gray paper has almost
      no luminance contrast but a large Delta E). Below about 40 the subject melts into the ground.
    - ``figure_area``: the share (%) of the card that differs from the ground by Delta E > 30.
      Under 4% the subject is a speck at card size.

    ``.ok`` is true when all three reach ``thresholds`` (default ``CARD_THRESHOLDS``)."""
    if isinstance(cover, Canvas):
        im = cover.image()
    elif isinstance(cover, Image.Image):
        im = cover
    else:
        im = Image.open(cover)
    im = im.convert("RGB")
    im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
    a = np.clip(gaussian(np.asarray(im, np.float32), 1.5), 0, 255).astype(np.float64)
    lab = _lab(a)
    L = lab[..., 0]
    ground = np.median(lab.reshape(-1, 3), axis=0)
    de = np.linalg.norm(lab - ground, axis=-1)
    return CardCheck(
        lum_range=float(np.percentile(L, 98) - np.percentile(L, 2)),
        figure_contrast=float(np.percentile(de, 95)),
        figure_area=float((de > 30).mean() * 100),
        thresholds=dict(thresholds or CARD_THRESHOLDS),
    )


def card_sheet(items, out, full: int = 760, card: int = CARD_WIDTH, bg=(120, 120, 120)) -> str:
    """A review sheet: one row per cover, the cover at ``full`` px wide next to the exact
    ``card``-px card, with its label and ``card_check`` scores. ``items``: (path or Canvas, label)."""
    from PIL import ImageFont

    try:
        from matplotlib import font_manager

        font = ImageFont.truetype(font_manager.findfont("Geist:bold"), 17)
        small = ImageFont.truetype(font_manager.findfont("Geist Mono"), 13)
    except (OSError, ValueError):  # pragma: no cover - fonts missing
        font = small = ImageFont.load_default()
    gap, head = 18, 30
    fh, chh = full * 9 // 16, card * 9 // 16
    sheet = Image.new("RGB", (gap * 3 + full + card, gap + len(items) * (fh + head + gap)), bg)
    d = ImageDraw.Draw(sheet)
    for i, (src, label) in enumerate(items):
        im = src.image() if isinstance(src, Canvas) else Image.open(src).convert("RGB")
        y = gap + i * (fh + head + gap)
        d.text((gap, y + 4), label, fill=(255, 255, 255), font=font)
        sheet.paste(im.resize((full, fh), Image.LANCZOS), (gap, y + head))
        x2 = gap * 2 + full
        sheet.paste(im.resize((card, chh), Image.LANCZOS), (x2, y + head))
        chk = card_check(im)
        lines = [f"card {card} px", f"lum range   {chk.lum_range:5.1f}",
                 f"fig contrast{chk.figure_contrast:6.1f}", f"fig area    {chk.figure_area:5.1f}%",
                 "ok" if chk.ok else "FAIL"]  # fmt: skip
        for k, t in enumerate(lines):
            d.text((x2, y + head + chh + 10 + k * 17), t, fill=(255, 255, 255), font=small)
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".jpg", ".jpeg"):
        sheet.save(out, quality=88, optimize=True)
    else:
        sheet.save(out, optimize=True)
    return str(out)


def main(argv=None) -> int:
    """``python -m plotkit.cover_raster check cover.png ...``: print card scores, exit 1 on a fail."""
    import sys

    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] != "check" or len(args) < 2:
        print("usage: python -m plotkit.cover_raster check COVER [COVER ...]")
        return 2
    bad = 0
    for p in args[1:]:
        r = card_check(p)
        bad += not r.ok
        print(f"{p}: {r}")
    return 1 if bad else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
