---
name: plotkit
description: Make charts, diagrams and short looping animations for bzantium.github.io posts and their companion repos with plotkit (github.com/bzantium/plotkit), so every figure has the same look in light and dark mode. Use whenever a chart, graph, plot, timeline, heatmap, box diagram or post cover is needed for a blog post, a repo README or docs/figures, or when an existing figure needs to match the blog's style. Covers which template fits which data, how to draw a post cover in a finish (riso print by default, lit diorama for one-object ideas) and check it at card size, how render_both writes name.png and name-dark.png, and the dataviz rules every figure follows.
---

# Figures with plotkit

Every chart in a post or a companion repo is drawn with plotkit, never with ad-hoc matplotlib
styling. The package is at `~/project/plotkit` (this skill lives in it) and on GitHub at
https://github.com/bzantium/plotkit. The gallery in its README shows every template in both themes.

## Setup in a project

```bash
uv add "plotkit @ git+https://github.com/bzantium/plotkit@v0.5.0"   # pin a tag
# or, without a pyproject: pip install "git+https://github.com/bzantium/plotkit@v0.5.0"
# finishes (Press, Stage, cover_raster, card_check) need v0.5.0; contact_sheet(..., title=) v0.4.0. alt=, sizes, context, svg,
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

Draw covers in a **finish** with `plotkit.cover_raster`, not with `pk.cover_canvas` (that is now for
flat diagrams). Start from the closest function in `examples/covers.py`; `gallery/covers/sheet.jpg`
shows them all at full and card size.

### Pick the finish

- **`riso`, the default.** Risograph print: three spot inks on cool gray paper, multiplied where
  they overlap, solid or halftone, plates slightly off register, paper grain. Ink sets `riso`
  (blue, fluorescent pink, yellow), `riso-teal` (teal, bright red, sunflower), `riso-plum`
  (purple, orange, mint). `pk.pick_finish(recent)` gives the first set not used by the last two
  covers. Fits maps, grids, ratios, any idea drawn as flat shapes.
- **`lit`, for an idea that is one object** (a tray, a block, a stack, a relief): dark sky, the
  object built in 3D in cool tones under one low key light, the one thing glowing warm. `lit-dawn`
  is the alternative palette. Costs more drawing; use it when an object carries the idea.

### Draw it

```python
import plotkit as pk

pr = pk.Press(pk.pick_finish(["riso"]), seed=3)    # or "riso"; the seed fixes grain and misregistration
c = pr.c                                           # masks in 160 x 90 units, y up: c.rect, c.rects, c.poly(s), c.line, c.arc, c.ellipse, c.field
pr.add("key", outline)                             # structure: outlines, grids, halftone ground (pr.screen(tone, "key") * mask)
pr.add("fill", band)                               # one quiet area
pr.add("accent", the_one_thing)                    # nothing else gets the accent
pr.knockout("fill", the_one_thing)                 # keep the accent clean over other inks
pr.save("img/posts/20270101/cover.png")

st = pk.Stage("lit", seed=4)
P = st.iso()                                       # or your own P(x, y, z) -> (u, v); front-on views compare lengths best
st.box(P, x, y, z, w, d, h, emission=0)            # lit faces, rim, contact shadow; emission=1 to glow
st.relief(height, tex, emission, x=..., base=...)  # a height field as a lit block (pk.light_terrain for shading)
st.save("cover.png")                               # bloom, grain, vignette
```

Draft with `ss=1` (4x faster), save the final with the default `ss=2`. Each mask is a numpy array,
so combine them with `np.maximum`, `-`, `*` and clip.

### Shapes and composition (both finishes)

- **One focal contrast.** The whole picture builds one comparison or one odd element; cut every
  element that doesn't serve it. A reader should be able to say what differs in one breath.
- **Compare on one baseline, at true scale, same framing.** Two things being compared sit side by
  side (or one above the other) with the same start, the same height, the same view. No isometric
  skew when lengths are the point.
- **Bold shapes.** Filled areas over lines; no line under 0.4 units, no detail under about 2 units
  (that is under 5 px on a 360 px card). Halftone cells 0.9 units or more.
- **Value contrast between subject and ground.** In riso the accent sits on paper or a light
  screen, never on a dark halftone; in lit the subject glows and the room stays dark.
- **The drawing owns the frame**: no empty half waiting for a title. Big things may leave the frame
  on purpose (a tray that runs off the edge reads as "more than fits"). Keep the focal point inside
  the middle 80% of the width and everything that matters 8 units from the edges.
- **Real proportions** from the results when they fit (300 of 8,192 tokens drawn as 300 of 8,192).

### Find the picture

1. **Write the idea as a relation, not a topic.** "TPU compilers" is a topic. "1 program against
   438" is a relation, and so are "300 of 8,192 tokens do work" and "one shard holds the whole
   queue". Most findings are one of: a ratio, a before and after, one element out of many, a flow
   that jams, a shape that changes, a place where something breaks.
2. **Draw the real object.** Tokens, chips, programs, queues, maps: whatever the post measures,
   drawn as itself, with the real counts and proportions.
3. **One difference carries the idea**, in the accent (riso) or the glow (lit). A second color only
   for the second side of a comparison.
4. **Pick the finish**, then compose with the rules above.

Composition ideas by kind of relation (the forms are drawn as flat diagrams in
`examples/layouts.py`; redraw the form with the post's own objects in a finish):

- **A ratio or a count:** one lit cell in a grid of the real size; two containers at true scale,
  the same load in each; units out of a hundred.
- **Before and after:** the same object drawn twice on one baseline, once crowded and once clean.
- **One of many is different:** one column, card or point in the accent among neutral ones.
- **Where time goes:** lanes with gaps; a shadow or trail whose length is the time.
- **A flow that jams:** a narrowing channel, a pile-up at one station.
- **Structure and hardware:** layers lifted apart, a cutaway, one unit magnified out of a row.
- **Agreement or divergence:** needles or lines together against needles or lines apart.
- **A search or a trade-off:** a path over terrain; two weights on a balance.

### Check before showing candidates

- **Card check:** `pk.card_check(path)` (or `python -m plotkit.cover_raster check path`) must be
  `ok`: luminance range, figure contrast and figure area at 360 px wide (metric and thresholds in
  the plotkit README and `docs/cards.md`). A fail means the subject melts into the ground at card
  size: raise the value contrast or make the subject bigger, don't just raise saturation.
- **Fresh reader:** show only the 360 px card and the post's title to someone (or a fresh agent)
  who hasn't seen the post, ask what the cover claims. If they can't say, simplify the picture.
- **Swap test:** would this cover fit another post just as well? Then it draws the topic, not
  the idea.
- **Review sheet:** `pk.card_sheet([(path, label), ...], out)` shows each candidate at full size
  next to its exact 360 px card with the scores; `pk.contact_sheet(paths, out, title=...)` marks
  candidates A, B, C with card thumbnails under the post's title.
- **Placeholder numbers say so**, and `image_alt` states the idea in one sentence.

### Diagram layouts and surfaces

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
