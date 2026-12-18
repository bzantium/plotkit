"""Cover gallery: past blog covers redrawn in the two finishes (riso, the default, and lit).

    python examples/finishes.py [OUTDIR]   # gallery/finishes/<name>.jpg and gallery/finishes/sheet.jpg

Each function returns a ``pk.Press`` (riso) or ``pk.Stage`` (lit); ``.save(path)`` writes the
1600 x 900 cover. ``ss=1`` draws at half resolution (the tests use it), ``ss=2`` is the real thing.

The scenes are the blog's own ideas, so the drawings carry no words, as the blog's covers don't:

- landslide (2026-12-23): the same mountains twice, the same true rain band, the same number of
  grid cells lit. Left: cells a rough rain estimate ranks highest (they miss the band). Right:
  a sharp estimate (they follow it and catch more slide scars). The data are made up to match
  the post's shape (8 of 20 scars caught against 13 of 20).
- moe (2026-11-30): the same 300 real tokens in a 512-token block (fills most of it) and in an
  8,192-token block (lost at one end of a tray that runs off the frame), at true scale.
- programs (2026-12-02): five columns of the same height (the same training step), cut into
  1, 1, 6, 169 and 444 programs; the floor shadow of each is its step time; the 6-cut column,
  the slowest, is the accent.
- judge (2026-12-05): one real preference pair asked in both orders. The prompted judge's two
  needles sit at opposite ends of its dial (0.01 and 0.99); Decision 1's sit together (0.795 and
  0.822).
"""

from __future__ import annotations

import math
import pathlib
import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

import plotkit as pk
from plotkit import cover_raster as cr

OUT = pathlib.Path(__file__).resolve().parents[1] / "gallery" / "finishes"

# --- landslide -----------------------------------------------------------------------------------

PW, PH = 70.0, 78.0  # one panel, in cover units
COLS, ROWS, LIT = 7, 8, 13
N = 280  # map cells across a panel (4 per unit)
M = round(N * PH / PW)
LX, LY = (6.0, 84.0), 6.0  # panel origins


@lru_cache(maxsize=1)
def landslide_scene() -> dict:
    """The shared landslide data: height, rain, scars, and which cells each estimate lights."""
    gx, gy = np.meshgrid((np.arange(N) + 0.5) * PW / N, (np.arange(M) + 0.5) * PH / M)
    z = cr.terrain((M, N), seed=7, scales=(34, 15, 7), weights=(1.0, 0.4, 0.08), warp=10,
                   sharp=1.3)  # fmt: skip
    t = gx / PW
    center = 8 + 62 * t + 9 * np.sin(t * 5.2)  # one curving storm band
    rain = np.exp(-(((gy - center) / 7.0) ** 2))
    rain += 0.55 * np.exp(-(((gx - 54) / 9) ** 2 + ((gy - 16) / 5) ** 2))
    rain /= rain.max()
    rng = np.random.default_rng(4)
    p = (rain**1.6 + 0.06).ravel()
    pts: list[tuple[float, float]] = []
    for i in rng.choice(p.size, 400, replace=False, p=p / p.sum()):
        x, y = gx.ravel()[i], gy.ravel()[i]
        if 3 < x < PW - 3 and 3 < y < PH - 3 and all(math.hypot(x - a, y - b) > 6 for a, b in pts):
            pts.append((float(x), float(y)))
        if len(pts) == 20:
            break
    upu = N / PW
    rough = cr.shift(cr.gaussian(rain, 10 * upu), round(-10 * upu), round(6 * upu))
    nz = cr.gaussian(np.random.default_rng(1).standard_normal(rain.shape), 8 * upu)
    rough = rough + 0.5 * rough.std() * nz / nz.std()
    sharp = cr.gaussian(rain, 1.0 * upu)
    cw, ch = PW / COLS, PH / ROWS
    ix = np.minimum((gx / cw).astype(int), COLS - 1)
    iy = np.minimum((gy / ch).astype(int), ROWS - 1)
    cnt = np.bincount((iy * COLS + ix).ravel(), minlength=ROWS * COLS).reshape(ROWS, COLS)
    lits, caught = [], []
    for est in (rough, sharp):
        means = np.zeros((ROWS, COLS))
        np.add.at(means, (iy, ix), est)
        hit = np.zeros(ROWS * COLS, bool)
        hit[np.argsort((means / cnt).ravel())[::-1][:LIT]] = True
        hit = hit.reshape(ROWS, COLS)
        lits.append(hit)
        caught.append([bool(hit[min(int(y / ch), ROWS - 1), min(int(x / cw), COLS - 1)])
                       for x, y in pts])  # fmt: skip
    return dict(z=z, rain=rain.astype(np.float32), pts=pts, lit=lits, caught=caught, cw=cw, ch=ch)


def scar(x, y, L=4.6, angle=-62, w=0.42):
    """A slide scar: narrow at the crown, fanning out downslope."""
    a = math.radians(angle)
    ux, uy, hw = math.cos(a), math.sin(a), L * w
    px, py = -uy, ux
    return [(x - px * hw * 0.35, y - py * hw * 0.35), (x + px * hw * 0.35, y + py * hw * 0.35),
            (x + ux * L * 0.8 + px * hw, y + uy * L * 0.8 + py * hw),
            (x + ux * L * 1.05, y + uy * L * 1.05),
            (x + ux * L * 0.8 - px * hw, y + uy * L * 0.8 - py * hw)]  # fmt: skip


def cell_boxes(hit, ox, oy, cw, ch, inset=0.0):
    return [(ox + i * cw + inset, oy + j * ch + inset, cw - 2 * inset, ch - 2 * inset)
            for j in range(ROWS) for i in range(COLS) if hit[j, i]]  # fmt: skip


def landslide_riso(finish="riso", ss=2, seed=1) -> pk.Press:
    d = landslide_scene()
    pr = pk.Press(finish, seed=seed, ss=ss)
    c = pr.c
    hs = cr.hillshade(d["z"], PW / N, exag=9)
    cw, ch = d["cw"], d["ch"]
    lines, cells, ring, caught, caught_k, missed, missed_k = [], [], [], [], [], [], []
    for side, ox in enumerate(LX):
        tone, m = c.field(0.05 + 0.5 * (1 - hs) ** 1.6, ox, LY, PW, PH)
        pr.add("key", pr.screen(tone, "key") * m)
        rf, _ = c.field(d["rain"], ox, LY, PW, PH)
        pr.add("fill", cr.smoothstep(0.43, 0.47, rf) * m)
        lines += [(ox + i * cw - 0.22, LY, 0.44, PH) for i in range(COLS + 1)]
        lines += [(ox, LY + j * ch - 0.22, PW, 0.44) for j in range(ROWS + 1)]
        cells += cell_boxes(d["lit"][side], ox, LY, cw, ch)
        ring += cell_boxes(d["lit"][side], ox, LY, cw, ch, inset=1.3)
        for (x, y), on in zip(d["pts"], d["caught"][side]):
            (caught if on else missed).append(scar(ox + x, LY + y, 4.6))
            (caught_k if on else missed_k).append(scar(ox + x, LY + y, 5.4))
    cellm, inner = c.rects(cells), c.rects(ring)
    caughtm, caught_km = c.polys(caught), c.polys(caught_k)
    missedm, missed_km = c.polys(missed), c.polys(missed_k)
    # lit cells: a solid accent frame and a light accent screen inside; the key's tone and the
    # band's yellow stay out of the cells and the scars, so the accent prints clean
    pr.knockout("key", cellm, caught_km)
    pr.add("key", c.rects(lines))
    pr.add("key", missedm)
    pr.knockout("fill", missed_km, caught_km)
    pr.add("accent", np.clip(cellm - inner, 0, 1))
    pr.add("accent", pr.screen(0.3, "accent") * inner)
    pr.knockout("accent", caught_km)
    pr.add("accent", caughtm)
    return pr


def landslide_lit(finish="lit", ss=2, seed=3) -> pk.Stage:
    """Two relief blocks under one low key light. The rain band is mist on the land; the lit
    cells are draped on the land as tinted tiles with glowing edges; caught scars glow, missed
    ones are dark. The relief is kept low (``hs``) so the draped grid stays nearly straight."""
    d = landslide_scene()
    st = pk.Stage(finish, seed=seed, ss=ss, glow_at=(80, 80))
    c, f = st.c, st.finish
    z = cr.gaussian(d["z"], 5.0)  # the lit block shows broad forms only: ridges, not creases
    z = (z - z.min()) / (z.max() - z.min())
    cell, height = PW / N, 9.0
    shade = pk.light_terrain(st, z, cell, height)
    cols, rows = int(round(PW * c.px)), int(round(PH * c.px))
    zz = cr.resample(z, (rows, cols))
    sh = np.clip(cr.resample(shade, (rows, cols)), 0, 1.3)[..., None]
    rain = cr.resample(d["rain"], (rows, cols))[..., None]
    land = cr.mix(f.land_lo, f.land_hi, np.clip(zz, 0, 1)[..., None] ** 0.8) * sh
    mist = cr.smoothstep(0.4, 0.7, rain)
    land = land * (1 - 0.5 * mist) + cr.rgb(f.mist) * 0.55 * mist * (0.65 + 0.35 * sh)
    depth = (np.arange(rows, dtype=np.float32) / rows)[:, None, None]
    land = land * (1 - 0.3 * depth) + cr.rgb(f.sky) * 0.3 * depth  # fog toward the back

    def map_mask(polys=(), boxes=()):
        im = Image.new("L", (cols, rows), 0)
        dr = ImageDraw.Draw(im)
        for pts in polys:
            dr.polygon([(x * c.px, rows - y * c.px) for x, y in pts], fill=255)
        for x, y, w, h in boxes:
            dr.rectangle([x * c.px, rows - (y + h) * c.px, (x + w) * c.px - 1, rows - y * c.px - 1],
                         fill=255)  # fmt: skip
        return np.flipud(np.asarray(im, np.float32) / 255)[..., None]

    cw, ch = d["cw"], d["ch"]
    glow = cr.rgb(f.fill)
    for side, ox in enumerate(LX):
        on = [scar(x, y, 5.0) for (x, y), o in zip(d["pts"], d["caught"][side]) if o]
        off = [scar(x, y, 5.0) for (x, y), o in zip(d["pts"], d["caught"][side]) if not o]
        hit, miss = map_mask(on), map_mask(off)
        lit = d["lit"][side]
        tile = map_mask(boxes=cell_boxes(lit, 0, 0, cw, ch, inset=0.3))
        inner = map_mask(boxes=cell_boxes(lit, 0, 0, cw, ch, inset=1.0))
        edge = np.clip(tile - inner, 0, 1)
        tex = land * (1 - 0.35 * inner) + glow * 0.32 * inner  # a cool wash over the cell
        tex = tex * (1 - edge) + cr.mix(f.fill, "#ffffff", 0.35) * edge
        tex = tex * (1 - miss) + cr.rgb("#2a1712") * miss
        tex = tex * (1 - hit) + cr.mix(f.accent, "#ffd9b0", 0.25) * hit
        st.relief(zz, tex, np.maximum(hit[..., 0], 0.5 * edge[..., 0]), x=ox, base=9.0,
                  width=PW, depth=PH, k=0.8, hs=5.0, skirt=3.0)  # fmt: skip
        st.contact_shadow([(ox - 1, 4.4), (ox + PW + 1, 4.4), (ox + PW + 1, 6.6), (ox - 1, 6.6)],
                          0.55, blur=1.2)  # fmt: skip
    return st


# --- MoE -----------------------------------------------------------------------------------------

REAL, SMALL, BIG = 300, 512, 8192


def moe_riso(finish="riso", ss=2, seed=2) -> pk.Press:
    """Two blocks side by side on one baseline: the 512-token block (left) is mostly full; the
    8,192-token block starts at the same height and runs off the frame, the same load at its
    start. Faint marks every 512 tokens show it is sixteen small blocks long."""
    pr = pk.Press(finish, seed=seed, ss=ss)
    c = pr.c
    y, h, tok = 24.0, 42.0, 38.0 / SMALL
    trays = [(10.0, SMALL * tok), (58.0, BIG * tok)]
    for x0, length in trays:
        outer = c.rect(x0, y, length, h, r=2.4)
        inner = c.rect(x0 + 2.2, y + 2.2, length - 4.4, h - 4.4, r=1.2)
        pr.add("key", np.clip(outer - inner, 0, 1))
        pr.add("fill", pr.screen(0.4, "fill") * inner)
        load = c.rect(x0 + 3.6, y + 3.6, REAL * tok, h - 7.2, r=1.0)
        pr.add("accent", load)
        pr.knockout("fill", load)
        if length > 100:  # block marks every 512 tokens in the long one
            marks = [(x0 + k * SMALL * tok - 0.4, y + 2.2, 0.8, h - 4.4) for k in range(1, 16)]
            pr.add("key", c.rects(marks))
    # one shared floor line under both
    pr.add("key", c.rect(4, y - 5.0, 160, 1.2))
    return pr


def moe_lit(finish="lit", ss=2, seed=4) -> pk.Stage:
    """The same two blocks as open trays on one lit table, seen from slightly above and straight
    in front (no isometric skew, so their lengths compare directly). The same glowing load of 300
    tokens sits at the left end of each: it fills most of the small tray and is lost in the long
    one, which runs off the frame. Faint seams every 512 tokens: sixteen small trays long."""
    st = pk.Stage(finish, seed=seed, ss=ss, glow_at=(36, 44))
    c, f = st.c, st.finish
    tok = 38.0 / SMALL  # larger than the riso drawing: the trays are the whole picture
    dep_k, oy = 0.55, 27.0  # map depth runs straight up the screen, foreshortened

    def P(x, y, z):
        return (x, oy + y * dep_k + z)

    depth, wall, load_h, t = 30.0, 6.0, 7.5, 1.4  # t: wall thickness
    X, Y = c.grid()
    # the table: a pool of light under the trays, falling off into the dark
    pool = np.exp(-(((X - 50) / 80) ** 2 + ((Y - 30) / 18) ** 2))
    c.paint(pool, f.haze, 0.35, "screen")
    body = np.clip(cr.rgb(f.body) * 1.35, 0, 1)
    for x0, length in ((10.0, SMALL * tok), (58.0, BIG * tok)):
        x1 = min(x0 + length, 175.0)
        st.contact_shadow([P(x0 - 1.5, -2.5, 0), P(x1 + 1.5, -2.5, 0), P(x1 + 1.5, depth, 0),
                           P(x0 - 1.5, depth, 0)], 0.7, blur=1.8)  # fmt: skip
        # outer back wall (seen above the floor), its top, the inside floor
        c.paint(c.poly([P(x0, depth, 0), P(x1, depth, 0), P(x1, depth, wall), P(x0, depth, wall)]),
                body * 0.9)  # fmt: skip
        c.paint(c.poly([P(x0, depth - t, wall), P(x1, depth - t, wall), P(x1, depth, wall),
                        P(x0, depth, wall)]), body * 1.6)  # fmt: skip
        c.paint(c.poly([P(x0 + t, t, 0.6), P(x1 - t, t, 0.6), P(x1 - t, depth - t, 0.6),
                        P(x0 + t, depth - t, 0.6)]), f.body_dark)  # fmt: skip
        if length > 100:
            for kk in range(1, 16):
                xs = x0 + kk * SMALL * tok
                if xs < x1:
                    c.paint(c.line([P(xs, t, 0.6), P(xs, depth - t, 0.6)], 0.45, caps=False),
                            f.rim, 0.5, "screen")  # fmt: skip
        lx0, lx1 = x0 + t + 0.6, x0 + t + 0.6 + REAL * tok
        spill = c.poly([P(lx1, t, 0.6), P(lx1 + 22, t, 0.6), P(lx1 + 22, depth - t, 0.6),
                        P(lx1, depth - t, 0.6)], blur=4.0)  # fmt: skip
        c.paint(spill, f.accent, 0.28, "screen")
        top = c.poly([P(lx0, t + 0.6, load_h), P(lx1, t + 0.6, load_h),
                      P(lx1, depth - t - 0.6, load_h), P(lx0, depth - t - 0.6, load_h)])
        front = c.poly([P(lx0, t + 0.6, 0.6), P(lx1, t + 0.6, 0.6), P(lx1, t + 0.6, load_h),
                        P(lx0, t + 0.6, load_h)])  # fmt: skip
        side = c.poly([P(lx1, t + 0.6, 0.6), P(lx1, depth - t - 0.6, 0.6),
                       P(lx1, depth - t - 0.6, load_h), P(lx1, t + 0.6, load_h)])
        c.paint(side, cr.mix(f.accent, "#000000", 0.3))
        c.paint(front, f.accent)
        c.paint(top, cr.mix(f.accent, "#fff1de", 0.6))
        st.emit(top, 1.0)
        st.emit(front, 0.8)
        # front wall over the load's foot, lit by the key light, with a bright top edge
        c.paint(c.poly([P(x0, 0, 0), P(x1, 0, 0), P(x1, 0, wall), P(x0, 0, wall)]),
                np.clip(body * st.face_shade((0.0, -1.0, 0.5)), 0, 1))  # fmt: skip
        c.paint(c.poly([P(x0, 0, wall), P(x1, 0, wall), P(x1, t, wall), P(x0, t, wall)]),
                np.clip(body * 2.0, 0, 1))  # fmt: skip
        c.paint(c.line([P(x0, 0, wall), P(x1, 0, wall)], 0.35, caps=False), f.rim, 0.9, "screen")
        # left end wall and its top
        c.paint(c.poly([P(x0, 0, wall), P(x0 + t, t, wall), P(x0 + t, depth - t, wall),
                        P(x0, depth, wall)]), np.clip(body * 2.0, 0, 1))  # fmt: skip
        if x1 < 170:
            c.paint(c.poly([P(x1 - t, t, wall), P(x1, 0, wall), P(x1, depth, wall),
                            P(x1 - t, depth - t, wall)]), np.clip(body * 1.6, 0, 1))  # fmt: skip
    return st


# --- programs (JAX vs TorchTPU) -------------------------------------------------------------------

PROGRAMS = [(1, 12.7), (1, 14.7), (6, 46.9), (169, 23.4), (444, 39.3)]  # programs, ms per step


def programs_riso(finish="riso-teal", ss=2, seed=5) -> pk.Press:
    pr = pk.Press(finish, seed=seed, ss=ss)
    c = pr.c
    floor, top, w, gap = 30.0, 80.0, 14.0, 16.0
    slow = max(range(len(PROGRAMS)), key=lambda i: PROGRAMS[i][1])
    shadow_k = 0.62  # units of shadow per ms
    for i, (n, ms) in enumerate(PROGRAMS):
        x = 13.0 + i * (w + gap)
        # the step time as a shadow along the floor, toward the lower right
        L = ms * shadow_k
        a = math.radians(-28)
        dx, dy = L * math.cos(a), L * math.sin(a)
        sh = c.poly([(x, floor), (x + w, floor), (x + w + dx, floor + dy), (x + dx, floor + dy)])
        pr.add("fill", sh if i == slow else pr.screen(0.55, "fill") * sh)
        col = c.rect(x, floor, w, top - floor)
        pitch = (top - floor) / n
        cut = min(0.9, pitch * 0.42)
        cuts = c.rects([(x - 0.5, floor + k * pitch - cut / 2, w + 1, cut) for k in range(1, n)]) \
            if n > 1 else c.zeros()  # fmt: skip
        body = np.clip(col - cuts, 0, 1)
        pr.add("accent" if i == slow else "key", body)
        pr.knockout("fill", col)
    pr.add("key", c.rect(6, floor - 0.45, 148, 0.9))
    return pr


# --- judge (Gemini Decision 1) --------------------------------------------------------------------

JUDGE = [(0.01, 0.99), (0.795, 0.822)]  # P(response 1 better), asked A-first and B-first


def judge_riso(finish="riso", ss=2, seed=6) -> pk.Press:
    pr = pk.Press(finish, seed=seed, ss=ss)
    c = pr.c
    r, cy = 36.0, 20.0
    for cx, (pa, pb) in zip((42.0, 118.0), JUDGE):
        ang = [180 - 180 * p for p in (pa, pb)]
        # the swing between the two answers, a filled sector
        lo, hi = sorted(ang)
        pts = [(cx, cy)] + [(cx + r * 0.86 * math.cos(math.radians(t)),
                             cy + r * 0.86 * math.sin(math.radians(t)))
                            for t in np.linspace(lo, hi, 64)]  # fmt: skip
        sector = c.poly(pts)
        pr.add("fill", sector)
        pr.add("key", pr.screen(0.18, "key") * sector)
        # dial: a thick arc and ticks every 10%
        pr.add("key", c.arc(cx, cy, r, 0, 180, 2.0))
        ticks = []
        for k in range(11):
            t = math.radians(180 - 18 * k)
            r0 = r - (3.2 if k % 5 == 0 else 2.0)
            ticks.append(c.line([(cx + r0 * math.cos(t), cy + r0 * math.sin(t)),
                                 (cx + (r - 0.6) * math.cos(t), cy + (r - 0.6) * math.sin(t))],
                                0.7, caps=False))  # fmt: skip
        pr.add("key", np.clip(sum(ticks), 0, 1))
        # the two needles: A first in key, B first in accent
        for t, role in zip(ang, ("key", "accent")):
            tr = math.radians(t)
            pr.add(role, c.line([(cx, cy), (cx + (r - 4) * math.cos(tr), cy + (r - 4) * math.sin(tr))],
                                2.0))  # fmt: skip
        hub = c.ellipse(cx, cy, 3.0)
        pr.knockout("fill", hub)
        pr.add("key", hub)
    return pr


# --- gallery -------------------------------------------------------------------------------------

TITLES = {
    "landslide": "Google's PARDIG Beats NASA's IMERG at Spotting Korean Landslides",
    "moe": "The Bottleneck Wasn't the Experts",
    "programs": "Same Math, Different Programs: JAX and TorchTPU on a TPU",
    "judge": "A Steadier, Cheaper Judge: Gemini Decision 1 on Human Preference Pairs",
}

# (file name, function, keyword arguments, concept): the gallery and the tests use this list
COVERS = [
    ("landslide-riso", landslide_riso, {"finish": "riso"}, "landslide"),
    ("landslide-riso-teal", landslide_riso, {"finish": "riso-teal"}, "landslide"),
    ("landslide-riso-plum", landslide_riso, {"finish": "riso-plum"}, "landslide"),
    ("landslide-lit", landslide_lit, {}, "landslide"),
    ("moe-riso", moe_riso, {"finish": "riso"}, "moe"),
    ("moe-riso-teal", moe_riso, {"finish": "riso-teal"}, "moe"),
    ("moe-riso-plum", moe_riso, {"finish": "riso-plum"}, "moe"),
    ("moe-lit", moe_lit, {}, "moe"),
    ("programs-riso-teal", programs_riso, {"finish": "riso-teal"}, "programs"),
    ("judge-riso", judge_riso, {"finish": "riso"}, "judge"),
]


def render_all(out=OUT, ss: int = 2, names=None) -> list[str]:
    out = pathlib.Path(out)
    paths, items = [], []
    for name, fn, kw, concept in COVERS:
        if names and name not in names:
            continue
        p = fn(ss=ss, **kw).save(out / f"{name}.jpg", quality=90)
        print(name, cr.card_check(p), flush=True)
        paths.append(p)
        items.append((p, f"{name}  ({TITLES[concept]})"))
    if not names:
        cr.card_sheet(items, out / "sheet.jpg")
    return paths


if __name__ == "__main__":
    args = sys.argv[1:]
    render_all(args[0] if args else OUT, names=args[1:] or None)
