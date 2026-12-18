# plotkit

Matplotlib figure templates for the charts on [bzantium.github.io](https://bzantium.github.io), so
every figure in every post has the same look in light and dark mode. The look is the one built for
[The Bottleneck Wasn't the Experts](https://bzantium.github.io/posts/gemma4-moe-tpu/): Geist and
Geist Mono, one indigo / orange / teal trio plus a neutral gray, hairline grids, 2px lines, ringed
markers and bars with a rounded data end.

## Install

```bash
pip install "git+https://github.com/bzantium/plotkit@v0.5.0"   # pin a tag
```

Python 3.11+, matplotlib, numpy and Pillow (already a matplotlib dependency). The Geist fonts ship inside the package; nothing to install.
`pip install "plotkit[callouts] @ git+https://github.com/bzantium/plotkit"` adds adjustText for
`pk.callouts`.

## Usage

```python
import plotkit as pk

def throughput(size="blog"):
    t = pk.current()                                  # colors of the active theme
    fig, ax = pk.figure(size, title="Tuned nearly doubles the baseline",
                        subtitle="Throughput (items/s) by batch size", note="Mean of 3 runs.")
    pk.style_axes(ax, "Items/s"); pk.category_axis(ax, [8, 16, 32, 64], "Batch size")
    pk.line(ax, range(4), [890, 1720, 2960, 4120], t.blue, "Tuned", "4,120")
    pk.line(ax, range(4), [610, 1040, 1690, 2210], t.gray, "Baseline", "2,210")
    pk.legend(ax, [("Tuned", t.blue), ("Baseline", t.gray)], kind="line", loc="upper left")
    return fig

r = pk.render_both(throughput, "throughput", "figures",   # throughput.png + throughput-dark.png
                   alt="Tuned reaches 4,120 items/s at batch 64, the baseline 2,210.")
print(r.picture("/img/posts/2026/"))   # <picture> snippet for the post
```

`render_both` requires `alt`, one sentence saying what the figure shows. It returns a `Rendered`
whose `.picture(prefix)` is GitHub's documented dark-mode markup (also works on any HTML page):

```html
<picture><source media="(prefers-color-scheme: dark)" srcset="figures/throughput-dark.png"><img alt="..." src="figures/throughput.png"></picture>
```

and whose `.markdown(prefix)` is the two-image variant with `#gh-light-mode-only` /
`#gh-dark-mode-only` fragments (GitHub only).

`pk.theme("light" | "dark")` is a context manager: it sets the active theme and the rcParams it
needs and restores both on exit. Nothing reads environment variables at import time;
`pk.theme()` / `pk.get_theme(None)` fall back to `$PLOTKIT_THEME` only when no name is given.
Figures are pyplot-free (`matplotlib.figure.Figure` on an Agg canvas), so no GUI backend is needed.

Keyword arguments of `render_both` go to the figure function, except four it reserves for itself:
`alt`, `themes`, `context` and `svg` (`render` reserves `theme_name`, `context` and `svg`). Do not
give a figure function parameters with those names. `themes=` takes names or `Theme` objects; a
custom theme writes `name-<theme name>.png`.

### Output sizes

Figures from different posts line up because they share a width. `pk.figure(size=...)` and
`pk.canvas(size=...)` take a preset (pixels as saved, at 2x):

| Preset | Inches | PNG pixels | For |
|---|---|---|---|
| `blog` (default) | 8.0 x 4.6 | 1600 x 920 | a chart in the post's content column |
| `wide` | 9.0 x 4.6 | 1800 x 920 | timelines, diagrams, many categories |
| `banner` | 9.0 x 2.6 | 1800 x 520 | README banners, one-row small multiples |
| `diagram` | 9.0 x 3.4 | 1800 x 680 | box / tile diagrams (`pk.canvas` default) |
| `narrow` | 6.4 x 4.8 | 1280 x 960 | slope charts, side-by-side layouts |
| `square` | 6.4 x 6.4 | 1280 x 1280 | social cards, matrices |
| `slide` | 12.0 x 6.75 | 2400 x 1350 | 16:9 slides, with `context="talk"` |

`height=` changes only the height (`pk.figure("blog", height=3.9, ...)`), so the width stays
fixed; a `(width, height)` tuple in inches still works. Saving never crops (`bbox` is not
`"tight"`), so the pixel size is exactly the preset's (matplotlib 3.8 truncates some heights
to one pixel less, e.g. 919 instead of 920).

### SVG

`render_both(..., svg=True)` (or `pk.save(fig, path, svg=True)`) also writes `name.svg` and
`name-dark.svg`. Glyphs are outlined (`svg.fonttype: path`, since readers will not have Geist),
element ids come from a fixed `svg.hashsalt`, and the date metadata is dropped, so re-rendering an
unchanged figure gives byte-identical files and clean diffs. `Rendered.picture(prefix, ext="svg")`
embeds the SVG pair.

### Context: paper or talk

Style (light/dark) and context (how big) are separate, as in seaborn. `context="talk"` scales every
font, line width, marker, pixel size and margin by 1.5, so the same figure function on the 1.5x
wider `slide` preset gives the blog figure enlarged for a projector:

```python
pk.render_both(throughput, "throughput-talk", "slides", alt="...", context="talk", size="slide")
with pk.theme("dark", context="talk"): ...     # or scope it yourself; "paper" is the default
```

Extra keyword arguments of `render_both` go to the figure function, so `size="slide"` reaches
`throughput(size=...)` above, which hands it to `pk.figure`. Sizes given
to plotkit functions are paper sizes and scale automatically; for raw matplotlib calls in figure
code, wrap points with `pk.fs()` (`ax.text(..., fontsize=pk.fs(9))`).

### Without the API: style sheets

The look also ships as three matplotlib style sheets in the package (matplotlib's dotted names,
like SciencePlots): `plotkit.base` (type, grid, spines, ticks, line widths) plus one color sheet,
`plotkit.light` or `plotkit.dark`.

```python
import matplotlib.pyplot as plt
plt.style.use(["plotkit.base", "plotkit.light"])   # importing plotkit registers Geist + colormaps
fig, ax = plt.subplots()
ax.plot([8, 16, 32, 64], [890, 1720, 2960, 4120], marker="o", label="tuned")
```

List `plotkit.base` first: the color sheets set only colors, so `plotkit.light` alone keeps
matplotlib's default font and sizes. `pk.theme()` applies `plotkit.base` plus the same colors built
from the `Theme` object (so a custom theme with other colors or another name needs no sheet; a
test keeps the light/dark sheets identical to the built-in themes). What a style sheet cannot express stays in the Python
API: Geist Mono tick labels and numbers, rounded bar ends, 2px surface gaps, end-label spacing, the
header/footer layout and the `<picture>` output. Sequential colormaps are registered as
`plotkit_seq_light` / `plotkit_seq_dark` (the sheets' `image.cmap`) and diverging ones as
`plotkit_div_light` / `plotkit_div_dark`.

### API

| Function | Purpose |
|---|---|
| `theme(name, context=)`, `current()`, `get_theme(name)` | Scope a theme (applies `plotkit.base` + `plotkit.<name>`, scaled by `context`); read the active `Theme` (colors, ramps, colormaps, `scale`) |
| `fs(points)` / `pt`, `CONTEXTS` | A paper-context size scaled for the active context; the context scales |
| `style_names(theme)`, `color_rc(theme)`, `register_colormaps()` | Dotted sheet names for light/dark; the color rcParams of any `Theme`; register the plotkit colormaps |
| `render_both(fn, name, outdir, alt=, themes=, context=, svg=)`, `render(...)` | Call a figure function per theme, write `name.png` and `name-dark.png`; returns `Rendered` (indexable paths plus `.picture()` / `.markdown()` snippets built from the written files) |
| `figure(size, height=, title=, subtitle=, note=, ...)` | Figure + axes at a size preset, with header, footer and margins in inches |
| `SIZES`, `resolve_size`, `size_px` | The presets; inches and saved pixels for a preset |
| `canvas(size, height=, title=, subtitle=)` | Axis-free 100 x 10 drawing area for box / tile diagrams (default preset `diagram`) |
| `header`, `footer`, `panel_title` | Title + subtitle, bottom note, quiet small-multiple panel title |
| `style_axes`, `category_axis`, `bare_axes` | Hairline grid, baseline only, mono ticks; even categories; no chrome |
| `bar(..., horizontal=)`, `bar_width(ax, px)` | Bar with a 4px rounded data end and square baseline; px to data units |
| `stacked_bar` | Stacked segments with 2px surface gaps, only the last end rounded |
| `line`, `dot`, `band` | 2px line with 8pt ringed markers and end label; one ringed dot; min-max wash |
| `end_label_at`, `spread_labels(fig)`, `finalize(fig)` | Line-end label in ink; nudge end labels apart (run by `save`); all layout passes |
| `range_dot` | Median dot on a min-max track |
| `span`, `boundaries` | Timeline rectangles (e.g. XLA programs); step-boundary hairlines |
| `heatmap`, `colorbar` | Sequential single-hue cells with gaps and in-cell values; thin colorbar |
| `tile` | Square box for diagrams (solid, translucent or hatched) |
| `legend(ax, [(label, color)], kind=)` | Square / line / dot swatches, text in ink |
| `value_label`, `label_inside` | Direct label (numbers in Geist Mono); in-fill label drawn only if it fits |
| `callouts(ax, [(x, y, text)], avoid=)` | Non-overlapping labels for scattered marks via [adjustText](https://github.com/Phlya/adjustText) (optional: `pip install "plotkit[callouts]"`) |
| `text_on(fill)`, `contrast(a, b)` | White or near-black for text on a fill; WCAG contrast ratio |
| `px(ax, n)`, `new_figure`, `save(fig, path, svg=)`, `register_fonts` | Pixel lengths, bare figure, 2x PNG save (plus deterministic SVG), font registration |

Pixel arguments are 1x pixels at the figure's 100 dpi; PNGs are written at 200 dpi.

## Changes in 0.5.0

- **Covers have finishes.** `pk.Press` (riso, the default) and `pk.Stage` (lit) on top of the new
  `plotkit.cover_raster` compositor, with `pk.FINISHES`, `pk.pick_finish`, `pk.card_check` and
  `pk.card_sheet`. Pillow is now a declared dependency (matplotlib already required it).
- **Nothing was removed.** `cover_canvas`, `SURFACES`, `Surface`, `get_surface`, `cover_*`,
  `iso_box`, `shade`, `save_cover` and `contact_sheet` behave as before; `save_cover` also takes a
  `Press`, `Stage` or `Canvas`.
- **`examples/covers.py` is now `examples/layouts.py`** (gallery in `gallery/layouts/`);
  `examples/covers.py` holds the finish covers.

## Migrating from 0.1.0

- **`render_both` needs `alt=`**, one sentence saying what the figure shows; without it the call
  raises `TypeError`.
- **`render_both` returns a `Rendered`**, not a list. It still iterates, indexes and has `len()`
  over the written PNG paths, and adds `.picture()`, `.markdown()` and `.svg_paths`.
- **`figsize=` is now `size=`** in `pk.figure` and `pk.canvas`, and also takes a preset name
  (`"blog"`, `"wide"`, ...). A positional `(width, height)` tuple works as before; `figsize=` still
  works with a `DeprecationWarning` until 0.3. `pk.canvas` defaults to the `"diagram"` preset
  (9 x 3.4in, the old default).
- **`pk.dot(size=)` is the diameter in points** (default 8); in 0.1 it was the scatter area
  (default 64). Values above 24 are still read as an area, with a `DeprecationWarning`.
- **`pk.theme()` now applies the `plotkit.base` style sheet**, so raw matplotlib calls inside it
  change too: a hairline y-grid is on, the top/right/left spines and tick marks are off, Geist is
  the font, lines are 2pt, the default figure size is 8 x 4.6in and `savefig.dpi` is 200. Call
  `ax.grid(False)` or `pk.bare_axes(ax)` where you do not want that.
- **Reserved keywords**: `render_both` consumes `alt`, `themes`, `context` and `svg`, and `render`
  consumes `theme_name`, `context` and `svg`; figure functions cannot take parameters with those
  names. Everything else is forwarded.
- **Line-end labels move** when lines end close together (`spread_labels`, run by `save`); an
  explicit `end_dy=` is the starting position, not a guarantee.
- The gallery examples use neutral names (System A, Baseline / Tuned); file names are unchanged.

## Gallery

All data in the gallery is made up for illustration. Each script in [`examples/`](examples) is short
and renders both themes; `python examples/render_all.py --readme` rebuilds everything into
`gallery/` and rewrites this section. Each figure is embedded with the `<picture>` snippet that
`render_both` returns, so it follows the reader's light or dark setting and carries its alt text.

<!-- gallery:start -->
### Journey bars ([journey.py](examples/journey.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/journey-dark.png"><img alt="Horizontal bars: throughput rises from 1,180 items/s at the baseline to 4,350 after four changes (3.7x)." src="gallery/journey.png"></picture>

### Before / after grouped bars ([before_after.py](examples/before_after.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/before_after-dark.png"><img alt="Grouped bars: the tuned version beats the baseline at every batch size, from +46% at batch 8 to +86% at batch 64." src="gallery/before_after.png"></picture>

### Small multiples ([small_multiples.py](examples/small_multiples.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/small_multiples-dark.png"><img alt="Four panels by input length: the tuned version&#x27;s speedup over the baseline grows from 1.1x at 512 tokens to 3.5x at 32,768." src="gallery/small_multiples.png"></picture>

### Tile diagram ([tiles.py](examples/tiles.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/tiles-dark.png"><img alt="Tile diagram: padding four sequences to 512-token rows computes 2,048 tokens; packing them back to back computes 1,536, one row fewer." src="gallery/tiles.png"></picture>

### Line sweep ([line_sweep.py](examples/line_sweep.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/line_sweep-dark.png"><img alt="Lines over matrix size: Systems A and B approach the 900 TFLOP/s peak at large sizes and end close together; System C trails, most at small sizes." src="gallery/line_sweep.png"></picture>

### Seed band ([seed_band.py](examples/seed_band.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/seed_band-dark.png"><img alt="Loss curves over 5 seeds: Config B ends lower (2.90 vs 3.33) with a narrower min-max band than Config A." src="gallery/seed_band.png"></picture>

### Dot / range ([dot_range.py](examples/dot_range.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/dot_range-dark.png"><img alt="Dot and range per op: medians are close for both systems; System B&#x27;s all-reduce ranges from 0.95 to 1.96 ms, much wider than System A&#x27;s." src="gallery/dot_range.png"></picture>

### Stacked bars ([stacked.py](examples/stacked.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/stacked-dark.png"><img alt="Stacked bars of step time: System C takes 157 ms per step, 47 ms of it host or idle time, against 106 ms for System A." src="gallery/stacked.png"></picture>

### Slope chart ([slope.py](examples/slope.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/slope-dark.png"><img alt="Slope chart: Workload A&#x27;s utilization rises from 22% to 41%, the largest gain of five workloads." src="gallery/slope.png"></picture>

### Heatmap ([heatmap.py](examples/heatmap.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/heatmap-dark.png"><img alt="Heatmap of throughput by batch size and sequence length: throughput rises steeply up to batch 8 and slowly after; from batch 8 up, 8,192-token sequences get about half the throughput of 512-token ones." src="gallery/heatmap.png"></picture>

### Trace timeline ([timeline.py](examples/timeline.py))

<picture><source media="(prefers-color-scheme: dark)" srcset="gallery/timeline-dark.png"><img alt="Trace timeline: compiled System A runs one program per training step, compiled System B three, and eager System B hundreds of small ones." src="gallery/timeline.png"></picture>
<!-- gallery:end -->

## Covers

A post cover is one 1600 x 900 image (no dark pair): the post header, the home-page card and the
link preview. Since 0.5.0 covers are drawn in a **finish** with `plotkit.cover_raster`, a small
numpy + Pillow compositor that works at 2x (3200 x 1800) and gives what matplotlib patches can't:
inks that multiply where they overlap, light that blooms, halftone dots, plates off register, paper
and film grain. Everything random comes from a seed, so a cover script always draws the same pixels.

![Ten covers in the two finishes, each at full size next to its 360 px card with its card-check scores](gallery/covers/sheet.jpg)

### Finishes

| Finish | Look | Palette (`pk.FINISHES`) |
|---|---|---|
| `riso` (default) | Risograph print: three spot inks multiplied on cool gray paper `#e8ebec`, solid or halftone, each plate 0.25 to 0.35 units off register, paper fibre, blotchy ink, 4% skipped specks | key Blue `#0078bf`, accent Fluorescent Pink `#ff48b0`, fill Yellow `#ffe800` |
| `riso-teal` | the same print, warmer | key Teal `#00838a`, accent Bright Red `#f15060`, fill Sunflower `#ffb511` |
| `riso-plum` | the same print, cooler and softer | key Purple `#765ba7`, accent Orange `#ff6c2f`, fill Mint `#82d8d5` |
| `lit` | Lit diorama, for ideas that are one object: dark graded sky, the object in cool low-chroma tones, one low key light from the back left, cast and contact shadows, depth fog, emissive accents with a tight warm and a wide cool bloom, 1.8% grain, vignette | sky `#05070f` to `#16203d`, body `#2b3a5e`, glow `#ff7a2f`, second glow `#5fd4ff` |
| `lit-dawn` | the same, deep teal sky | sky `#071113` to `#123a40`, glow `#ffc23d`, second glow `#ff6b8b` |

Ink roles in riso: **key** carries structure (outlines, grids, the halftone tone of a ground) and is
the darkest ink; **accent** marks the one thing that matters and nothing else; **fill** is a large
quiet area (a band, a field, a shadow). Extra colors only come from overprints, never a fourth ink.
Where two inks must not mix (a solid accent over a halftone), knock the lower plate out.
`pk.pick_finish(recent)` returns the first ink set not used by the last two covers, so neighbors on
the home page differ (`kind="lit"` for the lit sets).

**Shapes and composition (both finishes):** bold filled shapes, no line under 0.4 units (0.9 px
on a 360 px card); one focal object or contrast; objects compared side by side on one baseline at
true scale; big things may leave the frame; 8 units of margin for anything that matters.

```python
import plotkit as pk

pr = pk.Press("riso", seed=3)                       # paper, three plates, misregistration from the seed
c = pr.c                                            # pk.cover_raster.Canvas: masks in 160 x 90 units, y up
pr.add("key", c.rect(10, 24, 30, 42, r=2.4) - c.rect(12.2, 26.2, 25.6, 37.6, r=1.2))
pr.add("fill", pr.screen(0.4, "fill") * c.rect(12, 26, 26, 38))   # halftone at the ink's angle
pr.add("accent", c.rect(14, 28, 18, 34, r=1))
pr.knockout("fill", c.rect(14, 28, 18, 34))
pr.save("img/posts/20270101/cover.png")             # or pk.save_cover(pr, path); .jpg is ~10x smaller

st = pk.Stage("lit", seed=4)                        # graded sky, key light, emission buffer
P = st.iso()                                        # or any projection P(x, y, z) -> (u, v)
st.box(P, 0, 0, 0, 40, 12, 5)                       # three lit faces, rim highlight, contact shadow
st.box(P, 2, 2, 5, 15, 8, 3, color=st.finish.accent, emission=1.0)   # glows in develop()
st.save("cover.jpg")                                # develop: bloom, grain, vignette
```

`Stage.relief(height, tex, ...)` draws a height field as a lit block (a per-column ray cast with a
soil skirt); `pk.light_terrain` shades one with Lambert light, ambient occlusion and cast shadows;
`cover_raster.terrain` makes domain-warped mountains whose smallest ridges stay readable at card
size. [examples/covers.py](examples/covers.py) redraws four past blog covers this way (landslide
in three ink sets and lit, Gemma 4 MoE in three ink sets and lit, JAX vs TorchTPU, the decision
judge):

```bash
python examples/covers.py      # gallery/covers/<name>.jpg and gallery/covers/sheet.jpg
```

### The card check

`pk.card_check(cover)` shrinks a cover to 360 px wide, blurs it 1.5 px and measures, in CIELAB:
`lum_range` (L* 98th minus 2nd percentile, at least 35), `figure_contrast` (95th percentile Delta E
from the median color, at least 40) and `figure_area` (% of the card more than Delta E 30 from the
ground, at least 4). The thresholds come from the scores of the covers that did and didn't read at
card size in the 2026-12-18 study; [docs/cards.md](docs/cards.md) has the table. `pk.card_sheet(items,
out)` lays covers out at full size next to their exact 360 px card with the scores, and
`python -m plotkit.cover_raster check cover.png` runs the check from the shell (exit 1 on a fail).
The tests run it on every gallery cover.

### Compositor API (`plotkit.cover_raster`)

| Function | Purpose |
|---|---|
| `Canvas(bg, ss=2, seed=0)` | Float RGB image in cover units; `ss=1` composes at 1600 x 900 (drafts, tests) |
| `.rect`, `.rects`, `.poly`, `.polys`, `.ellipse`, `.line`, `.arc`, `.field` | Anti-aliased masks (`blur=` in units); `.field` stretches a 2D array over a box |
| `.paint(mask, color, alpha, mode)` | `normal`, `multiply` (ink), `screen` (light), `add` |
| `.bloom`, `.grain`, `.vignette`, `.offset`, `.noise(tag)`, `.rng(tag)` | Light spill, grain, darkened corners, mask shift, seeded noise per layer |
| `.image()`, `.save(path, quality=)` | 1600 x 900 PIL image; PNG or JPEG / WebP by suffix |
| `halftone(c, tone, angle, cell)` | Area-true AM dots, merging to solid above 78% |
| `gaussian`, `resample`, `shift`, `sample`, `smoothstep`, `mix`, `rgb` | numpy helpers (FFT blur, bicubic resize, edge-clamped shift, bilinear lookup) |
| `terrain`, `hillshade`, `cast_shadow` | Height fields for relief covers |
| `card_check`, `CardCheck`, `CARD_THRESHOLDS`, `card_sheet` | The card-size check and the review sheet (also at `pk.`) |

### Surfaces and diagram layouts

`pk.cover_canvas`, `pk.SURFACES` (`night`, `ink`, `paper`, `mint`, `blueprint`, `indigo`,
`signal`), `pk.cover_label`, `pk.cover_message`, `pk.iso_box`, `pk.save_cover` and
`pk.contact_sheet` are unchanged, so older cover scripts still run. They now serve flat matplotlib
diagrams: [examples/layouts.py](examples/layouts.py) (formerly `examples/covers.py`) has twenty-four
diagram layouts, each a made-up post (`panel`, `hero_number`, `split`, `field`, `blueprint`,
`isometric`, `macro`, `type_only`, `flow`, `timeline`, `waffle`, `graph`, `zoom`, `converge`,
`ruler`, `outlier`, `contour`, `orbit`, `treemap`, `ridgeline`, `branches`, `calendar`, `stripes`,
`halftone`). Use them for in-post illustrations and slides, and as composition ideas for a cover.

```bash
python examples/layouts.py     # gallery/layouts/<layout>.png and gallery/layouts/sheet.png
```

![Twenty-four diagram layouts on seven surfaces, with card thumbnails under made-up post titles](gallery/layouts/sheet.png)

## Animations

`pk.animate(fn, name, outdir, alt=..., frames=...)` renders a short looping animation per theme:
`name.mp4` (H.264), `name.webm` (VP9) and `name.png`, the last frame, which is the poster and the
still for READMEs, link previews and readers who ask for reduced motion. `fn` returns
`(fig, update)`: build the figure once, then `update(i)` moves the artists for frame `i`. Needs
ffmpeg on PATH. [examples/animation.py](examples/animation.py) races the same jobs run one after
another and pipelined on one clock:

```bash
python examples/animation.py   # gallery/animation/pipeline{,-dark}.{mp4,webm,png}
```

![Three three-stage jobs: run one after another they take 36 clock units; pipelined, the stages overlap and the same jobs finish in 20 (example)](gallery/animation/pipeline.png)

## Design rules

- **One y-axis per panel.** Two measures means two panels or an index, never a second axis.
- **At most three hues per figure**, in fixed order: indigo (the story), orange (the contrast), teal.
  Gray is a role, not a fourth hue: baseline, "before" or "other", and always direct-labeled.
- **Legend for two or more series**, plus selective direct labels (line ends, bar caps, the one value
  the story is about). Never a number on every point.
- **Text wears ink, never a series color.** The swatch, line or dot beside it carries identity. Text
  inside a fill is white or near-black, whichever has more contrast (`text_on`).
- **Thin marks.** Bars at most 24px thick with a 4px rounded data end and a square baseline; 2px
  lines; markers at least 8px with a 2px surface-colored ring; 2px surface gaps between touching
  fills; hairline solid gridlines; no spines except the baseline.
- **Sequential = one hue, light to dark** (on dark surfaces, low values recede into the surface).
  **Diverging = two hues with a gray midpoint** (orange arm, gray, indigo arm).
- **Numbers in Geist Mono**, words in Geist. Bold 16pt title, 10.5pt subtitle, 8.5-9pt axes.
- **Line-end labels never collide and never take the series color.** Converging ends are nudged
  apart by at least one text height, with a thin gray leader back to the point; past about four
  converging series, use small multiples instead.
- **Every figure has alt text** saying what it shows (`render_both` requires it) and ships light and
  dark twins behind one `<picture>`.
- **Fixed widths.** Use a size preset so figures line up across posts; scale with `context`, not by
  resizing the image.
- **Label what was measured.** Footers say where data came from; illustrative data says so, and uses
  neutral names (System A, Baseline / Tuned) so it never reads as a claim.

## Palette validation

Checked with the dataviz palette validator (`scripts/validate_palette.js`); rerun with
`bash scripts/validate_palettes.sh` (needs Node 18+). Surfaces: light `#ffffff`, dark `#12151d`.

| Palette | Mode | Result |
|---|---|---|
| Categorical `#4f46e5 #e8731c #0f9d8a` | light, all pairs | **PASS** all checks. Worst CVD ΔE 12.4 (teal-orange, protan), normal-vision ΔE 26.1, all >= 3:1 |
| Categorical `#7c7ff5 #d97a26 #1fae96` | dark, all pairs | **PASS** all checks. Worst CVD ΔE 13.5 (teal-orange, deutan), normal-vision ΔE 23.0, all >= 3:1 |
| Gray + indigo (baseline pair) `#a1a1aa #4f46e5` | light | Gray FAILs chroma floor (C 0.013) and is 2.56:1 on white (WARN). Pair separation PASS: CVD ΔE 26.1, normal ΔE 29.6 |
| Gray + indigo `#7d8193 #7c7ff5` | dark | Gray FAILs chroma floor (C 0.028). Pair separation PASS: CVD ΔE 15.3, normal ΔE 15.1; >= 3:1 |
| Trio + gray, all pairs | light | Chroma FAIL (gray); teal-gray FAILs CVD (ΔE 5.7) and normal-vision (14.4); gray 2.56:1 WARN |
| Trio + gray, all pairs | dark | Chroma FAIL (gray); teal-gray CVD WARN (7.2) and normal-vision FAIL (14.3) |
| Sequential, 7 steps | light / dark | Monotone, ΔL >= 0.06, one hue (spread 2° / 1°) PASS; lightest step 1.16:1 FAIL |
| Sequential, steps 3-7 (`seq_steps()`) | light / dark | **PASS** all ordinal checks (end step 2.18:1 / 2.16:1) |
| Diverging arms (orange, indigo), 4 steps each | light | Monotone, ΔL, one hue PASS; pale end 1.61:1 / 1.60:1 FAIL |
| Diverging arms (orange, indigo), 4 steps each | dark | **PASS** all ordinal checks (end step 2.36:1) |

What the failures mean, and why they stay:

- **Gray fails the chroma floor by design.** It is the neutral baseline role, not a series hue; a
  colorful "gray" would stop reading as "before" or "other". It is never the only identity cue: gray
  marks are always direct-labeled, and in light mode its 2.56:1 contrast is the reason.
- **Gray next to teal is too close** (CVD ΔE 5.7 light, normal-vision ~14 in both modes). Pair gray
  with indigo or orange. If a figure needs gray and teal together, direct-label both and keep them
  apart (never adjacent segments or neighboring bars).
- **The full sequential ramp and the diverging arms fail the light-end contrast floor** because their
  lightest steps mean "near zero" (or "near the midpoint") and are meant to recede into the surface on
  a continuous heatmap. The 2:1 floor applies to discrete ordinal marks; use `Theme.seq_steps()`,
  which passes, for those.

## Prior art

plotkit borrows ideas, not code, from these projects:

- [SciencePlots](https://github.com/garrettj403/SciencePlots): themes shipped as `.mplstyle` files
  inside a package and loaded by dotted name.
- [matplotx](https://github.com/nschloe/matplotx): `line_labels`, the min-distance placement of line
  end labels that `spread_labels` solves exactly.
- [aquarel](https://github.com/lgienapp/aquarel): a theme as a context manager that restores
  matplotlib's state on exit.
- [seaborn](https://seaborn.pydata.org/tutorial/aesthetics.html): the split between style (how it
  looks) and context (how big it is), here `theme(...)` vs `context=`.
- [pytest-mpl](https://pytest-mpl.readthedocs.io): baseline image comparison and the HTML summary.
- [bbplot](https://github.com/bbc/bbplot): the BBC's `finalise_plot`, which exports at fixed sizes
  so charts line up across articles.
- [tueplots](https://github.com/pnkraemer/tueplots): figure sizes derived from the target layout.
- [adjustText](https://github.com/Phlya/adjustText): the optional engine behind `pk.callouts`.

## Claude Code skill

[`.claude/skills/plotkit/SKILL.md`](.claude/skills/plotkit/SKILL.md) tells Claude Code when to use
which template, how `render_both` writes the light/dark pair, and the rules above. Link it into
your user skills with `ln -sfn ~/project/plotkit/.claude/skills/plotkit ~/.claude/skills/plotkit`.

## Development

```bash
uv sync --group dev                       # .venv with plotkit, pytest, pytest-mpl, pinned matplotlib
uv run pytest                             # render tests, theme scoping, and image comparison
uv run python examples/render_all.py --readme
uv run python examples/covers.py           # cover gallery (finishes) and review sheet
uv run python examples/layouts.py          # diagram layouts and their sheet
bash scripts/validate_palettes.sh         # needs Node 18+
```

Every example is compared pixel by pixel, in both themes, against `tests/baseline/` with
[pytest-mpl](https://pytest-mpl.readthedocs.io) (RMS tolerance 1, matplotlib's `default` style,
100 dpi). After a deliberate visual change, regenerate and commit the baselines with the PNGs:

```bash
uv run pytest tests/test_images.py --mpl-generate-path=tests/baseline
```

CI (`.github/workflows/tests.yml`, read-only permissions, on pull requests and pushes to `main`)
runs two jobs: Python 3.12 with the pinned matplotlib and the image comparison (uploading the
pytest-mpl HTML summary as the `mpl-results` artifact when it fails), and Python 3.11 with
matplotlib 3.8, the oldest supported, without pytest-mpl. Image comparison turns on only when
pytest-mpl is installed (`tests/conftest.py`), so plain `pytest` works without it and just skips
the image tests. matplotlib is pinned in the `dev` group because text rasterization can shift
between releases.

## License

Code: MIT ([LICENSE](LICENSE)). Fonts in `src/plotkit/fonts/`: Geist and Geist Mono by the Geist
Project Authors, SIL Open Font License 1.1 ([OFL.txt](src/plotkit/fonts/OFL.txt)).
`scripts/validate_palette.js` is copied unmodified from the Claude Code dataviz skill.
