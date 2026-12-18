"""Cover finishes: the look a cover is printed or lit in, on top of shared shape rules.

A finish is a fixed palette plus a fixed way of making the picture (inks on paper, or light in a
dark room). Shapes and composition are the same in every finish (see the README's "Covers"):
bold filled shapes, no hairlines under 0.4 units, one focal object, 8 units of safe margin.

``riso`` (the default) and its ink sets ``riso-teal`` and ``riso-plum``: risograph print. Three
spot inks on cool gray paper, multiplied where they overlap, solid or halftone, each plate a
little off register, with paper fibre, blotchy coverage and skipped specks. Ink roles:

- ``key``: structure (outlines, grids, the halftone tone of the ground). The darkest ink.
- ``accent``: the one thing that matters. Nothing else gets it.
- ``fill``: a large quiet area (a band, a field, a shadow) that sets the scene.

Extra colors only come from overprints (pink over yellow is red); there is no fourth ink.

``lit``: lit diorama, for ideas that are one object (a tray, a block, a stack). A dark graded
sky, the object built as a small 3D thing in cool low-chroma tones, one low key light with cast
and contact shadows, depth fog, and emissive accents that bloom (a warm ``accent``, a cool
``fill``), with grain and a vignette.

    import plotkit as pk

    press = pk.Press("riso", seed=3)              # paper, plates, misregistration from the seed
    c = press.c                                   # the cover_raster.Canvas (shape helpers)
    press.add("key", c.rect(20, 20, 50, 40, r=2) - c.rect(21.6, 21.6, 46.8, 36.8, r=1.2))
    press.add("fill", press.screen(0.3, "fill") * c.rect(20, 20, 50, 40))
    press.add("accent", c.rect(26, 26, 12, 28, r=1))
    press.save("img/posts/20270101/cover.png")
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

import numpy as np

from . import cover_raster as cr


@dataclass(frozen=True, eq=False)
class Finish:
    """A cover finish: ``kind`` ('riso' or 'lit'), the ``ground`` color, the role colors
    (``key``, ``accent``, ``fill`` and, for lit, more) and the ink names for riso."""

    name: str
    kind: str
    ground: str
    colors: dict = field(default_factory=dict)
    inks: dict = field(default_factory=dict)  # role -> Riso ink name
    note: str = ""

    def __getattr__(self, role):
        colors = object.__getattribute__(self, "colors")
        if role in colors:
            return colors[role]
        raise AttributeError(role)


# Riso ink colors are the published screen approximations of RISO's spot inks.
FINISHES: dict[str, Finish] = {
    f.name: f
    for f in [
        Finish("riso", "riso", "#e8ebec",
               colors={"key": "#0078bf", "accent": "#ff48b0", "fill": "#ffe800"},
               inks={"key": "Blue", "accent": "Fluorescent Pink", "fill": "Yellow"},
               note="The default. Pink over yellow prints red, blue over pink violet."),
        Finish("riso-teal", "riso", "#e8ebec",
               colors={"key": "#00838a", "accent": "#f15060", "fill": "#ffb511"},
               inks={"key": "Teal", "accent": "Bright Red", "fill": "Sunflower"},
               note="Warmer. Red over sunflower prints vermilion, teal over sunflower olive."),
        Finish("riso-plum", "riso", "#e8ebec",
               colors={"key": "#765ba7", "accent": "#ff6c2f", "fill": "#82d8d5"},
               inks={"key": "Purple", "accent": "Orange", "fill": "Mint"},
               note="Cooler and softer. Orange over mint prints a warm gray."),
        Finish("lit", "lit", "#05070f",
               colors={"sky": "#16203d", "haze": "#4060a0", "body": "#2b3a5e",
                       "body_dark": "#141c33", "rim": "#7d93c9", "land_lo": "#0e1d22",
                       "land_hi": "#8fae94", "mist": "#bfe8ff", "side": "#2a2320",
                       "key": "#c8d9c2", "accent": "#ff7a2f", "fill": "#5fd4ff"},
               note="Night: navy sky, cool object, warm orange glow for the one thing."),
        Finish("lit-dawn", "lit", "#071113",
               colors={"sky": "#123a40", "haze": "#3f8a86", "body": "#2c4a4d",
                       "body_dark": "#13272a", "rim": "#9fd3c8", "land_lo": "#10201c",
                       "land_hi": "#a9b88e", "mist": "#e8f4d8", "side": "#2b2418",
                       "key": "#d9e6cf", "accent": "#ffc23d", "fill": "#ff6b8b"},
               note="Dawn: deep teal sky, amber glow for the one thing, rose for the rest."),
    ]
}  # fmt: skip

DEFAULT_FINISH = "riso"
RISO_SETS = tuple(n for n, f in FINISHES.items() if f.kind == "riso")
LIT_SETS = tuple(n for n, f in FINISHES.items() if f.kind == "lit")


def get_finish(finish: str | Finish = DEFAULT_FINISH) -> Finish:
    if isinstance(finish, Finish):
        return finish
    try:
        return FINISHES[finish]
    except KeyError:
        raise ValueError(f"unknown finish {finish!r}; choose from {sorted(FINISHES)}") from None


def pick_finish(recent: Sequence[str] = (), kind: str | None = None) -> str:
    """The finish for the next cover. ``recent`` lists the finishes of the latest covers, newest
    first. ``kind`` is 'riso' or 'lit' (None: the kind of ``DEFAULT_FINISH``). Returns the first
    set of that kind not used by the last two covers, so neighbors on the home page differ."""
    kind = kind or get_finish(DEFAULT_FINISH).kind
    sets = RISO_SETS if kind == "riso" else LIT_SETS
    for name in sets:
        if name not in list(recent)[:2]:
            return name
    return sets[0]


# --- riso ----------------------------------------------------------------------------------------


class Press:
    """A risograph print in a riso finish: add masks to the ``key``, ``accent`` and ``fill``
    plates, then ``print()`` or ``save()``.

    Each plate is printed with multiply in order fill, key, accent, offset by its own
    misregistration (``misregister`` units, direction from the seed; the key plate is the
    reference), with blotchy density (+/- 6%) and 4% of specks where the ink skipped."""

    ORDER = ("fill", "key", "accent")
    ANGLES = {"fill": 0.0, "key": 15.0, "accent": 75.0}

    def __init__(self, finish: str | Finish = DEFAULT_FINISH, seed: int = 0, ss: int = 2,
                 misregister: float = 0.3, density: float = 0.92):  # fmt: skip
        self.finish = get_finish(finish)
        if self.finish.kind != "riso":
            raise ValueError(f"{self.finish.name!r} is not a riso finish")
        self.c = cr.Canvas(self.finish.ground, ss=ss, seed=seed)
        self.density = density
        self.plates = {role: self.c.zeros() for role in self.ORDER}
        rng = self.c.rng("register")
        self.offsets = {"key": (0.0, 0.0)}
        for role in ("fill", "accent"):
            a = rng.uniform(0, 2 * math.pi)
            m = misregister * rng.uniform(0.8, 1.15)
            self.offsets[role] = (m * math.cos(a), m * math.sin(a))
        self.printed = False

    def add(self, role: str, mask) -> np.ndarray:
        """Add ``mask`` to a plate (union). Returns the plate."""
        self.plates[role] = np.maximum(self.plates[role], np.clip(mask, 0, 1))
        return self.plates[role]

    def knockout(self, role: str, *masks) -> np.ndarray:
        """Remove ink from a plate where any of ``masks`` is, so two inks don't overprint there
        (a solid accent stays clean on top of a halftone, for example)."""
        hole = np.zeros_like(self.plates[role])
        for m in masks:
            hole = np.maximum(hole, np.clip(m, 0, 1))
        self.plates[role] = self.plates[role] * (1 - hole)
        return self.plates[role]

    def screen(self, tone, role: str, cell: float = 1.1, gain: float = 1.0) -> np.ndarray:
        """A halftone mask for ``tone`` (scalar or canvas array) at the role's screen angle."""
        return cr.halftone(self.c, tone, self.ANGLES[role], cell, gain)

    def print(self, grain: float = 0.006) -> cr.Canvas:
        if self.printed:
            return self.c
        c = self.c
        c.img += 0.018 * c.noise("fibre", (0.03, 0.13))[..., None]  # paper fibre, along x
        for role in self.ORDER:
            m = self.plates[role]
            if not m.any():
                continue
            m = c.offset(m, *self.offsets[role])
            blot = c.noise(f"blot-{role}", 0.6)
            speck = c.rng(f"speck-{role}").random(m.shape, dtype=np.float32)
            cov = m * np.clip(self.density + 0.06 * blot, 0, 1) * (speck > 0.04)
            c.paint(cov, self.finish.colors[role], 1.0, "multiply")
        c.grain(grain, 0.05)
        self.printed = True
        return c

    def image(self):
        return self.print().image()

    def save(self, path, quality: int = 90) -> str:
        return self.print().save(path, quality)


# --- lit -----------------------------------------------------------------------------------------


class Stage:
    """A lit diorama in the ``lit`` finish: a graded dark sky on ``c``, an emission buffer for
    what glows, helpers for lit boxes and relief blocks, then ``develop()`` adds bloom, grain and
    the vignette.

    The key light comes from the back left, low (``light``, a 3D direction: x right, y back,
    z up), so shadows fall toward the viewer and to the right."""

    def __init__(self, finish: str | Finish = "lit", seed: int = 0, ss: int = 2,
                 glow_at: tuple[float, float] = (80, 70), light=(-0.85, 0.35, 0.42)):  # fmt: skip
        self.finish = f = get_finish(finish)
        if f.kind != "lit":
            raise ValueError(f"{f.name!r} is not a lit finish")
        self.c = c = cr.Canvas(f.ground, ss=ss, seed=seed)
        X, Y = c.grid()
        t = (Y / cr.H)[..., None]
        c.img[:] = cr.mix(f.ground, f.sky, t)
        g = np.exp(-(((X - glow_at[0]) / 70) ** 2 + ((Y - glow_at[1]) / 30) ** 2))[..., None]
        c.img += 0.10 * g * cr.rgb(f.haze)
        self.emission = c.zeros()
        light = np.asarray(light, np.float32)
        self.light = light / np.linalg.norm(light)
        self.developed = False

    def emit(self, mask, strength: float = 1.0) -> None:
        """Mark ``mask`` as glowing (it blooms in ``develop``)."""
        self.emission = np.maximum(self.emission, np.clip(mask, 0, 1) * strength)

    def contact_shadow(self, pts, strength: float = 0.6, blur: float = 1.4) -> None:
        """A soft dark footprint under an object (polygon ``pts`` on the floor)."""
        self.c.paint(self.c.poly(pts, blur=blur), "#000000", strength)

    def face_shade(self, normal) -> float:
        """Brightness 0.25..1.25 of a flat face with ``normal`` under the key light."""
        n = np.asarray(normal, np.float32)
        n /= np.linalg.norm(n)
        return 0.25 + 1.0 * max(float(n @ self.light), 0.0)

    def iso(self, origin=(34.0, 22.0), angle: float = 26.0):
        """A projection ``P(x, y, z) -> (u, v)`` in cover units: x runs right and back, y left and
        back, z up, both floor axes ``angle`` degrees from the horizontal."""
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        ox, oy = origin

        def P(x, y, z):
            return (ox + (x - y) * ca, oy + (x + y) * sa + z)

        return P

    def box(self, P, x, y, z, w, d, h, color=None, rim: float = 0.22, emission: float = 0.0,
            shadow: float = 0.55) -> np.ndarray:  # fmt: skip
        """A box from (x, y, z) to (x + w, y + d, z + h) in the projection ``P``, its three
        visible faces lit by the key light, a bright rim along the top front edges and a contact
        shadow on the floor. Returns the box's mask. ``emission`` makes it glow."""
        c, f = self.c, self.finish
        col = cr.rgb(color or f.body)
        if shadow and z <= 0.01:
            self.contact_shadow([P(x - 0.6, y - 0.6, 0), P(x + w + 0.6, y - 0.6, 0),
                                 P(x + w + 0.6, y + d + 1.8, 0), P(x - 0.6, y + d + 1.8, 0)],
                                shadow)  # fmt: skip
        top = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)]
        front = [P(x, y, z), P(x + w, y, z), P(x + w, y, z + h), P(x, y, z + h)]
        left = [P(x, y, z), P(x, y + d, z), P(x, y + d, z + h), P(x, y, z + h)]
        masks = []
        for pts, n in ((front, (0, -1, 0)), (left, (-1, 0, 0)), (top, (0, 0, 1))):
            m = c.poly(pts)
            c.paint(m, np.clip(col * self.face_shade(n), 0, 1))
            masks.append(m)
        if rim:
            edge = c.line([P(x, y, z + h), P(x + w, y, z + h)], rim) + c.line(
                [P(x, y, z + h), P(x, y + d, z + h)], rim * 0.7)
            c.paint(np.clip(edge, 0, 1), f.rim, 0.85, "screen")
        mask = np.clip(sum(masks), 0, 1)
        if emission:
            self.emit(mask, emission)
        return mask

    def relief(self, height, tex, emission=None, x: float = 6.0, base: float = 8.0,
               width: float = 70.0, depth: float = 78.0, k: float = 0.74, hs: float = 10.0,
               skirt: float = 3.0) -> np.ndarray:  # fmt: skip
        """Draw a relief block: a height field seen from the front and above.

        ``height`` (rows = map y from front to back, 0..1) and ``tex`` (rows, cols, 3 colors)
        cover a map ``width`` x ``depth`` units; ``emission`` (rows, cols) glows. Map row y lands
        at screen height ``base + y * k + height * hs``; columns map to x straight across. Each
        screen pixel shows the nearest visible map row (a per-column ray cast), the front face
        is a soil skirt ``skirt`` units deep. Returns the block's screen mask."""
        c, f = self.c, self.finish
        cols, rows = int(round(width * c.px)), int(round(depth * c.px))
        if height.shape != (rows, cols):
            height = cr.resample(height, (rows, cols))
            tex = np.stack([cr.resample(tex[..., i], (rows, cols)) for i in range(3)], -1)
            if emission is not None:
                emission = cr.resample(emission, (rows, cols))
        if emission is None:
            emission = np.zeros((rows, cols), np.float32)
        proj = base + (np.arange(rows, dtype=np.float32) / c.px)[:, None] * k + height * hs
        cum = np.maximum.accumulate(proj, axis=0)
        X0 = int(round(x * c.px))
        ys = cr.H - (np.arange(c.h, dtype=np.float32) + 0.5) / c.px
        mask = c.zeros()
        s0, s1 = cr.rgb(f.side), cr.rgb(f.side) * 0.4
        for j in range(cols):
            col = X0 + j
            if not 0 <= col < c.w:
                continue
            cc = cum[:, j]
            ft = proj[0, j]
            sel = (ys <= cc[-1]) & (ys >= ft)
            idx = np.clip(np.searchsorted(cc, ys[sel]), 0, rows - 1)
            c.img[sel, col] = tex[idx, j]
            self.emission[sel, col] = np.maximum(self.emission[sel, col], emission[idx, j])
            mask[sel, col] = 1
            fs = (ys < ft) & (ys >= base - skirt)
            if fs.any():
                t = ((ft - ys[fs]) / (ft - base + skirt))[:, None]
                c.img[fs, col] = s0 * (1 - t) + s1 * t
                mask[fs, col] = 1
        return mask

    def develop(self, bloom: float = 1.0, grain: float = 0.018, vignette: float = 0.3) -> cr.Canvas:
        """Bloom what glows (a tight warm pass and a wide cool pass), then grain and vignette."""
        if self.developed:
            return self.c
        c, f = self.c, self.finish
        if bloom and self.emission.any():
            c.bloom(self.emission, cr.mix(f.accent, "#ffffff", 0.15), radius=1.2,
                    strength=0.55 * bloom)  # fmt: skip
            c.bloom(self.emission, f.fill, radius=4.0, strength=0.22 * bloom)
        if grain:
            c.grain(grain)
        if vignette:
            c.vignette(vignette)
        self.developed = True
        return c

    def image(self):
        return self.develop().image()

    def save(self, path, quality: int = 90) -> str:
        return self.develop().save(path, quality)


def light_terrain(stage: Stage, z, cell: float, height: float, shadows: bool = True,
                  exag: float = 1.0) -> np.ndarray:  # fmt: skip
    """Shading 0..~1.2 for a height field under the stage's key light: Lambert, ambient
    occlusion from local height, and cast shadows. ``cell`` is the map size of one row/column in
    units, ``height`` the world height of z = 1."""
    L = stage.light
    gy, gx = np.gradient(np.asarray(z, np.float32) * height * exag, cell)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lam = np.clip(n @ L, 0, 1)
    ao = np.clip(0.8 + 2.2 * (z - cr.gaussian(z, 6.0)), 0.45, 1.1)
    shade = (0.16 + 1.0 * lam**1.2) * ao
    if shadows:
        alt = math.degrees(math.asin(float(L[2])))
        sh = cr.cast_shadow(z, cell, height, toward=(L[0], L[1]), alt=alt, soft=1.2)
        shade = shade * (1 - 0.62 * sh)
    return shade.astype(np.float32)


def union(masks: Iterable) -> np.ndarray:
    """The union (max) of several masks."""
    out = None
    for m in masks:
        out = m if out is None else np.maximum(out, m)
    return out
