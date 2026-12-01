---
name: plotkit
description: Make charts and diagrams for bzantium.github.io posts and their companion repos with plotkit (github.com/bzantium/plotkit), so every figure has the same look in light and dark mode. Use whenever a chart, graph, plot, timeline, heatmap or box diagram is needed for a blog post, a repo README or docs/figures, or when an existing figure needs to match the blog's style. Covers which template fits which data, how render_both writes name.png and name-dark.png, and the dataviz rules every figure follows.
---

# Figures with plotkit

Every chart in a post or a companion repo is drawn with plotkit, never with ad-hoc matplotlib
styling. The package is at `~/project/plotkit` (this skill lives in it) and on GitHub at
https://github.com/bzantium/plotkit. The gallery in its README shows every template in both themes.

## Setup in a project

```bash
uv add "plotkit @ git+https://github.com/bzantium/plotkit@v0.1.0"   # pin a tag
# or, without a pyproject: pip install "git+https://github.com/bzantium/plotkit@v0.1.0"
```

Keep figure code in the project (`analysis/plots.py` or similar) reading the project's own results
files (TSV/JSON), never typed-in numbers. Write PNGs to `docs/figures/` (repo) or the blog's
`img/posts/<date>/` (post).

## One figure, two files

```python
import plotkit as pk

def speedup():                                    # a figure function: build and return the figure
    t = pk.current()                              # colors of the active theme (t.blue, t.orange, t.aqua, t.gray)
    fig, ax = pk.figure((8, 4.4), title="What the post claims, as a sentence",
                        subtitle="What is plotted, units, hardware", note="Source: results/x.tsv")
    pk.style_axes(ax, "TFLOP/s")
    pk.category_axis(ax, sizes, "tokens per step")
    pk.line(ax, range(len(sizes)), ys, t.blue, "JAX jit", f"{ys[-1]:.0f}")
    pk.legend(ax, [("JAX jit", t.blue)], kind="line")
    return fig

pk.render_both(speedup, "speedup", "docs/figures")  # speedup.png (light) + speedup-dark.png (dark)
```

`render_both` calls the function once per theme inside `pk.theme("light")` / `pk.theme("dark")`,
so the function must read colors from `pk.current()` at call time, not at import. Embed both:

```markdown
![alt text that says what the chart shows](docs/figures/speedup.png#gh-light-mode-only)
![alt text that says what the chart shows](docs/figures/speedup-dark.png#gh-dark-mode-only)
```

(For the blog's Jekyll markup see the blog-post skill's `references/site.md`.)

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
  footer says where the data came from. Illustrative data says so.
- **Check the output**: open both PNGs and look for clipped text, label collisions and contrast in
  dark mode before using them.

If a new color is ever added, validate it: `bash scripts/validate_palettes.sh` (Node 18+; the
validator checks lightness, chroma, colorblind separation and contrast on both surfaces).
