---
name: plotkit
description: Make charts and diagrams for bzantium.github.io posts and their companion repos with plotkit (github.com/bzantium/plotkit), so every figure has the same look in light and dark mode. Use whenever a chart, graph, plot, timeline, heatmap, box diagram or post cover is needed for a blog post, a repo README or docs/figures, or when an existing figure needs to match the blog's style. Covers which template fits which data, which cover layout and surface fits a post's idea, how render_both writes name.png and name-dark.png, and the dataviz rules every figure follows.
---

# Figures with plotkit

Every chart in a post or a companion repo is drawn with plotkit, never with ad-hoc matplotlib
styling. The package is at `~/project/plotkit` (this skill lives in it) and on GitHub at
https://github.com/bzantium/plotkit. The gallery in its README shows every template in both themes.

## Setup in a project

```bash
uv add "plotkit @ git+https://github.com/bzantium/plotkit@v0.3.0"   # pin a tag
# or, without a pyproject: pip install "git+https://github.com/bzantium/plotkit@v0.3.0"
# covers need v0.3.0 or later. alt=, sizes, context, svg, callouts and custom themes need
# v0.2.0 or later (on v0.1.0, render_both(..., alt=...) fails). See the README's "Migrating from 0.1.0".
```

Keep figure code in the project (`analysis/plots.py` or similar) reading the project's own results
files (TSV/JSON), never typed-in numbers. Write PNGs to `docs/figures/` (repo) or the blog's
`img/posts/<date>/` (post).

## One figure, two files

```python
import plotkit as pk

def speedup(size="blog"):                         # a figure function: build and return the figure
    t = pk.current()                              # colors of the active theme (t.blue, t.orange, t.aqua, t.gray)
    fig, ax = pk.figure(size, title="What the post claims, as a sentence",
                        subtitle="What is plotted, units, hardware", note="Source: results/x.tsv")
    pk.style_axes(ax, "TFLOP/s")
    pk.category_axis(ax, sizes, "tokens per step")
    pk.line(ax, range(len(sizes)), ys, t.blue, "JAX jit", f"{ys[-1]:.0f}")
    pk.line(ax, range(len(sizes)), zs, t.orange, "TorchTPU", f"{zs[-1]:.0f}")
    pk.legend(ax, [("JAX jit", t.blue), ("TorchTPU", t.orange)], kind="line")
    return fig

r = pk.render_both(speedup, "speedup", "docs/figures",   # speedup.png (light) + speedup-dark.png
                   alt="One sentence saying what the chart shows, with the key numbers.")
print(r.picture("docs/figures/"))                 # paste this where the figure goes
```

`render_both` keeps `alt`, `themes`, `context` and `svg` for itself and passes every other keyword
(such as `size=`) to the figure function, so do not name figure-function parameters after those four.
`render_both` calls the function once per theme inside `pk.theme("light")` / `pk.theme("dark")`,
so the function must read colors from `pk.current()` at call time, not at import. `alt=` is
required. Embed the returned snippet, which follows the reader's light/dark setting on GitHub and
on any HTML page:

```html
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/figures/speedup-dark.png"><img alt="..." src="docs/figures/speedup.png"></picture>
```

`r.markdown(prefix)` gives the GitHub-only pair with `#gh-light-mode-only` / `#gh-dark-mode-only`.
(For the blog's Jekyll markup see the blog-post skill's `references/site.md`.)

Options worth knowing:

- **Sizes**: pass a preset as `size` (not `figsize`, deprecated) to `pk.figure` / `pk.canvas`:
  `"blog"` (1600 px wide, the `pk.figure` default), `"diagram"` (1800 x 680, the `pk.canvas` default),
  `"wide"` (1800), `"banner"` (1800 x 520), `"narrow"` (1280), `"square"`, `"slide"` (2400 x 1350).
  `height=` changes only the height. Keep one width per post so figures line up.
- **Slides**: `pk.render_both(fn, name, out, alt=..., context="talk", size="slide")` gives the same
  figure enlarged 1.5x. In figure code, wrap raw matplotlib sizes with `pk.fs()`
  (`ax.text(..., fontsize=pk.fs(9))`); plotkit functions scale themselves.
- **SVG**: `svg=True` also writes deterministic `name.svg` / `name-dark.svg` (text as paths).
- **End labels**: `pk.line(..., end_label=)` labels are nudged apart automatically when lines end
  close together (with a gray leader); do not offset them by hand. For scattered points,
  `pk.callouts(ax, [(x, y, text)], avoid=(xs, ys))` (needs `plotkit[callouts]`).
- **Plain matplotlib**: `plt.style.use(["plotkit.base", "plotkit.light"])` gives the look without the
  API (no mono ticks, rounded ends or header layout).

## Which template

Start from the closest script in `examples/` and change data and labels.

| Data's job | Template | Example |
|---|---|---|
| A sequence of changes and where each one landed | horizontal journey bars | `examples/journey.py` |
| Before vs after for a few cases | grouped bars, after caps labeled | `examples/before_after.py` |
| The same comparison at several settings (concurrency, size) | small multiples, one panel each | `examples/small_multiples.py` |
| A measure over an ordered x (sizes, steps) for up to 3 series | line sweep | `examples/line_sweep.py` |
| Run-to-run spread (seeds, repeats) | mean line + min-max band | `examples/seed_band.py` |
| Median and range per category | dot / range | `examples/dot_range.py` |
| Parts of a whole per category (time breakdown) | stacked bars with surface gaps | `examples/stacked.py` |
| Rank or value change between two states | slope chart | `examples/slope.py` |
| A value over two categorical axes | sequential heatmap + colorbar | `examples/heatmap.py` |
| What runs when (profiler traces, programs per step) | trace timeline | `examples/timeline.py` |
| A mechanism (tiles, blocks, memory layout) | box / tile diagram on `pk.canvas` | `examples/tiles.py` |

One headline number with no comparison is not a chart: put it in the text or a table.

## Covers

A post cover is one 1600 x 900 PNG (no dark pair): the post header, the home-page card and the link
preview. Draw it with `pk.cover_canvas` in the post's `cover.py`, starting from the closest layout
in `examples/covers.py` (`gallery/covers/sheet.png` shows all of them).

```python
fig, ax, s = pk.cover_canvas("paper", glow=None)      # s: the surface's colors
pk.cover_title(ax, s, ["Same Math,", "Different Programs"], sub="JAX and TorchTPU")
...                                                    # the drawing, in s.ink / s.accent / s.accent2 / s.line
pk.save_cover(fig, "img/posts/20261201/cover.png")
pk.contact_sheet(paths, "scratch/covers.png")          # candidates side by side, plus card-size thumbnails
```

The area is 160 x 90 units (1 unit = 10 px); keep text 8 units from the edges.

**Pick the layout from the post's one idea**, not from the last post:

| The idea is | Layout | Function |
|---|---|---|
| One mechanism that fits in a few cards | title left, mechanism right | `panel` |
| One number the reader will repeat (a ratio, a count) | the number fills the cover | `hero_number` |
| Two ways of doing the same thing | two halves on two surfaces | `split` |
| A change in behavior across a whole system | full-bleed pattern, one region different | `field` |
| Taking one part (hardware, data structure) apart | technical drawing with dimensions | `blueprint` |
| Things with a physical arrangement (layers, memory, chips) | isometric objects | `isometric` |
| One measurement that should feel big | one element huge, cropped by the frame | `macro` |
| A failure, an error, one word | oversized type bleeding off the frame | `type_only` |

**Surfaces** (`pk.SURFACES`, each tested for text contrast): `night` (dark indigo with a glow),
`ink` (near black), `paper` (warm off-white), `mint` (pale teal), `blueprint` (engineering blue
with a grid), `indigo` (saturated brand indigo), `signal` (saturated orange). Any layout works on
any surface. Use the surface's own colors (`s.ink`, `s.ink2`, `s.line`, `s.accent`, `s.accent2`);
`pk.shade(color, amount)` gives lighter or darker faces for 3D shapes.

Rules for covers:

- **One idea, drawn.** The cover shows the post's one idea as a picture, not a chart screenshot,
  not a logo, not the title alone (unless the layout is `type_only` or `hero_number`).
- **Vary it.** Don't reuse the previous post's layout and surface; look at the blog's latest covers
  first.
- **Show two or three candidates that differ in layout and surface**, not three versions of one
  layout, on one `contact_sheet`.
- **Check the thumbnail row** of the sheet: the title and the shape must still read at card size.
  Labels smaller than about 8 pt disappear there; don't put information in them.
- **Placeholder text says so.** A drawn number that isn't a result is labeled "Example".

## Rules (from the dataviz guidance; plotkit's marks already follow them)

- **One y-axis per panel.** Two measures: two panels or an index, never a twin axis.
- **At most three hues per figure**, fixed order: indigo (the story) `t.blue`, orange (the contrast)
  `t.orange`, teal `t.aqua`. Gray `t.gray` is a role (baseline, "before", "other"), always
  direct-labeled; pair it with indigo or orange, not teal (too close).
- **Color follows the entity**: the same system keeps the same color in every figure of a post.
- **Legend for two or more series** plus selective direct labels (line ends, bar caps, the one value
  the story is about). Never a number on every point.
- **Text in ink colors, never series colors.** Inside fills use `pk.text_on(fill)`.
- **Thin marks**: bars <= 24px with a 4px rounded end, 2px lines, >= 8px ringed markers, 2px gaps.
- **Sequential = one hue light to dark**; diverging = orange arm, gray midpoint, indigo arm.
- **Titles state the finding**; the subtitle says what is plotted (units, hardware, settings); the
  footer says where the data came from. Illustrative data says so and uses neutral names
  (System A, Baseline / Tuned); real names belong only on real measurements.
- **Alt text** on every figure says what it shows, with the key numbers.
- **Check the output**: open both PNGs and look for clipped text, label collisions and contrast in
  dark mode before using them.

If a new color is ever added, validate it: `bash scripts/validate_palettes.sh` (Node 18+; the
validator checks lightness, chroma, colorblind separation and contrast on both surfaces).
