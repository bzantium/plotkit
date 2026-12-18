"""Cover gallery: the poster templates (pk.poster), and four real blog covers redrawn with them.

    python examples/covers.py [OUTDIR]     # gallery/covers/<name>.png, sheet.png, compare.jpg

TEMPLATE_EXAMPLES shows each template once with made-up numbers. POSTS redraws four published
covers from the posts' own numbers; ``compare.jpg`` puts each old cover next to its redraw, at
full size and at the 360 px card size.
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import plotkit as pk
from plotkit import poster as ps

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "gallery" / "covers"
sys.path.insert(0, str(ROOT / "examples"))


# --- the four real covers ------------------------------------------------------------------------


def landslide(palette="swiss"):
    """Google's PARDIG Beats NASA's IMERG at Spotting Korean Landslides (2026-12-23).

    The same map twice, the storm as one wide band through both. Left: the 13 cells the rough
    estimate lights, hollow, mostly off the band. Right: the 13 cells the sharp estimate lights,
    solid, along it. Same scene data as the finish study (examples/finishes.py)."""
    import finishes

    d = finishes.landslide_scene()
    cols, rows, cell = finishes.COLS, finishes.ROWS, 8.6
    gw, gh = cols * cell, rows * cell
    gap = 10.0
    right = ps.W - ps.GRID.margin
    origins = [(right - 2 * gw - gap, (ps.H - gh) / 2), (right - gw, (ps.H - gh) / 2)]
    sx, sy = gw / finishes.PW, gh / finishes.PH
    p = ps.get_palette(palette)
    band_color = pk.shade(p.tone, -0.12)  # the storm: a step darker than the quiet tone

    def center(px):  # the storm's center line from the scene, in panel units
        t = px / finishes.PW
        return 8 + 62 * t + 9 * math.sin(t * 5.2)

    rough, sharp = d["lit"]
    fig = ax = None
    for (ox, oy), lit, kind in zip(origins, (rough, sharp), ("hollow", "solid")):
        band = [(ox + px * sx, oy + center(px) * sy) for px in np.linspace(0, finishes.PW, 60)]
        cells = [(c, r) for r in range(rows) for c in range(cols) if lit[r, c]]
        kw = {kind: cells}
        fig = ps.grid(cols, rows, band=band, palette=palette, cell=cell, origin=(ox, oy),
                      band_color=band_color, band_width=10.0, fig=fig, ax=ax, **kw)  # fmt: skip
        ax = fig.axes[0]
    return fig


def moe(palette="bone"):
    """The Bottleneck Wasn't the Experts (2026-11-30): 300 real tokens in a 512-token block and in
    an 8,192-token block, at true scale."""
    return ps.pair(sizes=(512, 8192), load=300, palette=palette)


def programs(palette="cobalt"):
    """Same Math, Different Programs (2026-12-02): one training step cut into 1, 1, 6, 169 and
    444 programs; the 6-program run (torch.compile, 46.9 ms) was the slowest."""
    return ps.slices(counts=(1, 1, 6, 169, 444), accent=2, palette=palette)


def judge(palette="ochre"):
    """A Steadier, Cheaper Judge (2026-12-05): one preference pair asked in both orders. The
    prompted judge reads 0.01 and 0.99; Decision 1 reads 0.795 and 0.822."""
    return ps.dials(readings=((0.01, 0.99), (0.795, 0.822)), palette=palette, accent=1)


POSTS = [  # name, function, post title, the old cover in the blog repo
    ("landslide", landslide, "Google's PARDIG Beats NASA's IMERG at Spotting Korean Landslides",
     "20261223/cover.png"),
    ("moe", moe, "The Bottleneck Wasn't the Experts", "20261130/cover-blocks.png"),
    ("programs", programs, "Same Math, Different Programs: JAX and TorchTPU on a TPU",
     "20261202/cover-programs.png"),
    ("judge", judge, "A Steadier, Cheaper Judge: Gemini Decision 1 on Human Preference Pairs",
     "20261206/cover-dials.png"),
]  # fmt: skip

# --- one example per template (made-up numbers) --------------------------------------------------

TEMPLATE_EXAMPLES = [
    ("crop", lambda: ps.crop(1 / 9, palette="swiss")),
    ("pair", lambda: ps.pair((512, 8192), 300, palette="cobalt")),
    ("bars", lambda: ps.bars((38, 9.5), palette="sage")),
    ("grid", lambda: ps.grid(12, 6, solid=[(c, r) for c in range(7, 10) for r in range(2, 5)],
                             palette="bone", cell=12, origin=(ps.W - 8 - 12 * 12, 9))),
    ("slices", lambda: ps.slices((1, 4, 30, 300), accent=1, palette="swiss")),
    ("dials", lambda: ps.dials(((0.2, 0.9), (0.5, 0.55)), palette="ochre")),
    ("path", lambda: ps.path(28, palette="bone")),
    ("squeeze", lambda: ps.squeeze(palette="swiss")),
    ("lanes", lambda: ps.lanes(palette="bone")),
]  # fmt: skip

# --- sheets --------------------------------------------------------------------------------------


def _font(size, mono=False):
    from matplotlib import font_manager

    try:
        return ImageFont.truetype(
            font_manager.findfont("Geist Mono" if mono else "Geist:bold"), size
        )
    except (OSError, ValueError):  # pragma: no cover
        return ImageFont.load_default()


def compare_sheet(rows, out, full=720, card=360):
    """One row per post: old cover full and card, new cover full and card, with the title."""
    gap, head = 16, 30
    fh, chh = full * 9 // 16, card * 9 // 16
    width = gap * 5 + 2 * (full + card)
    sheet = Image.new("RGB", (width, gap + len(rows) * (fh + head + gap) + 34), (120, 120, 120))
    d = ImageDraw.Draw(sheet)
    d.text((gap, 8), "old (published)", fill="white", font=_font(18))
    d.text((gap * 3 + full + card, 8), "new (pk.poster)", fill="white", font=_font(18))
    for i, (title, old, new) in enumerate(rows):
        y = 34 + gap + i * (fh + head + gap)
        d.text((gap, y + 4), title, fill="white", font=_font(16))
        x = gap
        for src in (old, new):
            im = Image.open(src).convert("RGB")
            sheet.paste(im.resize((full, fh), Image.LANCZOS), (x, y + head))
            sheet.paste(im.resize((card, chh), Image.LANCZOS), (x + full + gap, y + head))
            chk = pk.card_check(im)
            d.text((x + full + gap, y + head + chh + 8), f"card {card} px  {'ok' if chk.ok else 'FAIL'}",
                   fill="white", font=_font(13, True))  # fmt: skip
            x += full + card + 2 * gap
    out = pathlib.Path(out)
    sheet.save(out, quality=88, optimize=True)
    return str(out)


def old_cover(rel: str):
    """The published cover, from a local checkout of the blog (or None)."""
    for base in (
        ROOT.parent / "bzantium.github.io",
        ROOT.parent / "plotkit-design" / "docs" / "cover-study" / "audit" / "src",
    ):
        p = base / "img" / "posts" / rel
        if p.exists():
            return p
        alt = base / rel.replace("/", "_")
        if alt.exists():
            return alt
    return None


def render_all(out=OUT) -> list[str]:
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, fn in TEMPLATE_EXAMPLES:
        paths.append(pk.save_cover(fn(), out / f"template-{name}.png"))
    pk.contact_sheet(paths, out / "sheet.png", cols=3, letters=False,
                     title=[n for n, _ in TEMPLATE_EXAMPLES])  # fmt: skip
    rows = []
    for name, fn, title, old in POSTS:
        p = pk.save_cover(fn(), out / f"post-{name}.png")
        paths.append(p)
        print(name, pk.card_check(p), flush=True)
        o = old_cover(old)
        if o is not None:
            rows.append((title, o, p))
    if rows:
        compare_sheet(rows, out / "compare.jpg")
    return paths


if __name__ == "__main__":
    for p in render_all(sys.argv[1] if len(sys.argv) > 1 else OUT):
        print("wrote", p)
