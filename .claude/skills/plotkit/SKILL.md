---
name: plotkit
description: Make charts, diagrams and short looping animations for bzantium.github.io posts and their companion repos with plotkit (github.com/bzantium/plotkit), so every figure has the same look in light and dark mode. Use whenever a chart, graph, plot, timeline, heatmap, box diagram or post cover is needed for a blog post, a repo README or docs/figures, or when an existing figure needs to match the blog's style. Covers which template fits which data, which poster template fits a cover's idea (crop, pair, bars, grid, slices, dials, path, squeeze, lanes) and how to check it at card size, how render_both writes name.png and name-dark.png, and the dataviz rules every figure follows.
---

# Figures with plotkit

Every chart in a post or a companion repo is drawn with plotkit, never with ad-hoc matplotlib
styling. The package is at `~/project/plotkit` (this skill lives in it) and on GitHub at
https://github.com/bzantium/plotkit. The gallery in its README shows every template in both themes.

## Setup in a project

```bash
uv add "plotkit @ git+https://github.com/bzantium/plotkit@v0.5.0"   # pin a tag
# or, without a pyproject: pip install "git+https://github.com/bzantium/plotkit@v0.5.0"
# poster covers, card_check and the optional finishes (Press, Stage, cover_raster) need v0.5.0; contact_sheet(..., title=) v0.4.0. alt=, sizes, context, svg,
# callouts and custom themes need v0.2.0 or later (on v0.1.0, render_both(..., alt=...) fails). See the README's "Migrating from 0.1.0".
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

A post cover is one 1600 x 900 image (no dark pair): the post header, the home-page card and the
link preview. This section is how to draw one. What a blog post's cover must be (no words, the
post's one idea, how many candidates, unlike the recent covers) is the blog's policy and lives in
the blog-post skill's `references/site.md` "Cover image"; read it first and follow it.

Build a cover like a poster, not a slide, with `pk.poster`. Why, and what made the older covers
read as machine-made (centered chart plus caption, default hairlines and rounded boxes, filler
dots, glow, timid scale, no grid), is in plotkit's `docs/cover-design.md`.
`gallery/covers/sheet.png` shows the templates; `gallery/covers/compare.jpg` four published covers
old and new.

### Pick the template for the idea

Write the idea as a relation first ("300 of 8,192 tokens do work", not "MoE kernels"), then take
the template that draws that relation, with the post's real numbers:

| Template | The idea it fits |
|---|---|
| `crop(ratio)` | one amount should feel huge, or a part is tiny next to its whole |
| `pair(sizes, load)` | the same contents in two containers of very different size (waste, padding, headroom) |
| `bars(values)` | two or three amounts at true scale on one baseline (before and after) |
| `grid(cols, rows, solid, hollow, band)` | which cells out of many; a share; where something happens; two selections against one pattern (call twice with `fig=`, `ax=` for two panels) |
| `slices(counts)` | the same whole cut into different numbers of pieces; best with two or three counts |
| `dials(readings)` | how far a reading swings: agreement against disagreement, stability |
| `path(n)` | one line out of many: a search, convergence, the run that differs |
| `squeeze(n)` | many things through one narrow opening |
| `lanes(pieces)` | the same work in one piece against chopped into pieces |

```python
import plotkit as pk

fig = pk.poster.pair(sizes=(512, 8192), load=300, palette="bone")
pk.save_cover(fig, "img/posts/20270101/cover.png")
print(pk.card_check("img/posts/20270101/cover.png"))
```

Palettes (`pk.poster.PALETTES`): `swiss`, `cobalt`, `bone`, `ochre`, `sage`, each with roles
`ground`, `ink`, `tone` (one quiet step off the ground) and `accent`. Change the palette from the
last two covers. Start from `examples/covers.py` (the four redrawn posts) when a template is close
but not exact; draw anything new on `pk.poster.canvas(palette)`.

### The rules every cover keeps

- **One idea, one shape** that carries it. Cut every element that doesn't (no filler dots, no
  decorative strokes, no "texture").
- **On the grid**: `pk.poster.GRID` (12 columns, 6 rows, margin 8, gutter 2; `x(col)`, `y(row)`,
  `w(n)`, `h(n)`). Edges land on grid lines; only what bleeds off the frame ignores the margin.
- **Asymmetric**: the subject starts on a column line off center; leave a large plain field on one
  side on purpose (at least a third of the frame).
- **Extreme scale contrast**: the biggest element at least five times the smallest that matters;
  let something big run off the frame.
- **Color by role**: ground, ink, tone, one accent used for one thing. No gradients, glow or
  transparency for effect.
- **Two line weights**: `pk.poster.FINE` (1.8 pt) and `BOLD` (5 pt). Sharp filled rectangles
  (`box`, `outline`), no rounded boxes, no dashes, no hairlines.
- **Figure and ground**: cut gaps in the ground color so the ground reads as a shape too.
- **True proportions** from the results.
- **No words** on the cover.

### Check before showing candidates

- **Card check:** `pk.card_check(path)` (or `python -m plotkit.cover_raster check path`) must be
  `ok`: luminance range, figure contrast and figure area at 360 px wide (metric and thresholds in
  the plotkit README and `docs/cards.md`). A fail means the subject melts into the ground at card
  size: make it bigger or raise the value contrast.
- **Blind critique:** give a fresh agent only the 360 px card, the full image and the post's title;
  ask (a) what the cover claims, (b) whether it looks designed by a person or generated, and why,
  (c) the one change that would most improve it. Fix and repeat, at most three rounds.
- **Swap test:** would this cover fit another post just as well? Then it draws the topic, not
  the idea.
- **Review sheet:** `pk.card_sheet([(path, label), ...], out)` shows each candidate next to its
  360 px card with the scores; `pk.contact_sheet(paths, out, title=...)` marks candidates A, B, C.
- **Placeholder numbers say so**, and `image_alt` states the idea in one sentence.

### Optional: printed and lit finishes

`plotkit.cover_raster` with `pk.Press` (risograph: `riso`, `riso-teal`, `riso-plum`) and `pk.Stage`
(lit diorama: `lit`, `lit-dawn`) can render a composition as print or as a lit object
(`examples/finishes.py`). Texture never fixes a weak composition: use a finish only on a cover
that already works flat, and keep the rules above.

### Older API: surfaces and layouts

`pk.cover_canvas`, `pk.SURFACES`, `pk.cover_label`, `pk.cover_message`, `pk.cover_title`,
`pk.iso_box` and `pk.shade` still work (older cover scripts call them). Use them for flat
16:9 illustrations inside a post and for slides, starting from `examples/layouts.py`
(`gallery/layouts/sheet.png`), not for new post covers.

## Animations

A figure can move when **change over time is the point**: a schedule filling up, data making round
trips, a queue growing, a kernel walking a block, two strategies racing on one clock. Then one
looping animation replaces a before/after pair and shows the mechanism itself. If the idea is a
comparison of end states, a static figure is better; don't animate for decoration.

```python
def program_race():
    fig, ax = pk.canvas("wide", title="...", subtitle="... (schematic)")
    ...                                  # draw everything once, keep handles to what moves
    def update(i):                       # frame i of `frames`: move, grow, recolor, show
        bar.set_width(i * unit)
    return fig, update

a = pk.animate(program_race, "program_race", "docs/figures", frames=160, fps=30, hold=2.0,
               alt="What the last frame shows, with the key numbers")
a.html("/img/posts/20261202/")           # the blog markup (or the blog's anim.html include)
a.markdown("docs/figures/")              # READMEs get the poster: GitHub doesn't play video inline
```

`pk.animate` renders each theme frame by frame through ffmpeg (needed on PATH) to a silent MP4
(H.264) and WebM (VP9), and saves the **last frame as the poster**, `name.png` / `name-dark.png`.
`examples/animation.py` is the pattern to copy. Helpers: `pk.ease(x, kind)`, `pk.beat(i, start,
length, kind)` (eased progress of one step) and `pk.mix(a, b, x)` (a color between two).

### Make it look designed, not plotted

A good explainer animation looks like the static figure *coming to life*: the diagram's own parts
change state (fill, draw on, light up, gray out), in a clear order, with eased motion, then rest.
It never looks like a separate object flying over a chart. These rules come from the research on
animated transitions (Heer and Robertson: stage complex changes, keep transitions simple and only
as long as needed, keep graphics valid mid-transition), from product motion systems (Material:
easing that slows into rest; movement should guide attention) and from diagram practice (position
is memory: don't move what the reader is tracking).

**Animate the diagram's own parts.** No dots, balls, sprites or arrows flying around. Show a
process as state changes of elements that are already in the static figure:

| What happens | How to show it |
|---|---|
| work is done | the tile fills left to right in its own color (start from a 20% tint of it) |
| data moves | the arrow that carries it draws on along its path, then settles to ink |
| an overhead happens (launch, sync, wait) | the element lights up in the accent, then fades back |
| something is skipped or dropped | it fades to the grid color, staggered left to right |
| a counter grows | the number ticks in place (labels never move) |
| a clock or sweep runs | a bar grows at constant speed, the only linear motion |

**One accent, on what's happening now.** The accent (orange) marks the step that is running and
nothing else; it settles to the figure's colors within about 0.2 s of the step ending, so the end
state has the static figure's palette. Use it on thin things (an arrow being drawn, a tick, a 1.5 pt
sweep line), never on a big area. Work keeps its own color.

**Ease everything but clocks.** `pk.ease(x, "inout")` for things moving or filling on screen,
`"out"` for things that appear or settle, `"in"` for things that leave, `"linear"` only for a clock
or a constant-speed sweep. Linear motion of a shape looks mechanical; easing is most of what makes
motion look designed.

**Script it in beats.** Write the animation as a list of steps, each with a start and a length in
frames, and drive every artist with `pk.beat(i, start, length)`. One beat runs at a time per side;
0.3 to 0.8 s per beat; a short rest (0.1 to 0.2 s) between unrelated beats. Stagger a group (blocks
graying out, bars rising) by 2 to 3 frames per item, in reading order, so it reads as one gesture.

**Stillness is the frame.** Titles, axes, labels, legends and containers never move or fade; the
layout is identical in every frame (`pk.animate` refuses a figure that changes size). Only the
thing being explained changes.

**Loop without a seam.** The loop is: the motion, `hold` (1.5 to 2 s) on the finished figure, then
`fade` (0.5 s) cross-fading back to the first frame. Start from a calm, mostly empty state so the
cross-fade reads as a reset, not a glitch.

**Same clock, same scale.** When two things race, they share one clock and one scale (a unit of
time is the same length on both sides), and both start at frame 0. Don't add a time bar whose
ratio overstates a measurement (a 16x bar for a 5x speedup); show work, or say "schematic".

**Check frames, not just the video.** Before shipping, pull three stills (`ffmpeg -ss 0.5`,
the middle, the poster) and look at them: every frame should be a sensible figure on its own,
with no clipped label, no half-drawn artifact (zero-width patches need `lw=0`), and no orange left
over at the end.

Rules:

- **The last frame is the figure.** Link previews, readers who ask for reduced motion and READMEs see
  only the poster, so the end state must hold the conclusion: an elapsed-time bar that stops, a
  final count, a finished schedule. Nothing essential may appear only mid-motion.
- **Short and calm:** 4 to 10 seconds of motion, 30 fps, a speed you can follow without rewinding.
- **Schematic says so.** Durations that are not measured are marked "(schematic)" in the subtitle;
  measured ones follow the data rules like any chart.
- **Keep it light:** flat diagrams come out around 100 KB per video; anything over 2 MB is too busy
  or too long.
- **Alt text describes the end state** and the motion in one sentence ("... finishes first;
  three programs ... finish later").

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
