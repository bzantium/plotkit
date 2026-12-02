---
name: plotkit
description: Make charts, diagrams and short looping animations for bzantium.github.io posts and their companion repos with plotkit (github.com/bzantium/plotkit), so every figure has the same look in light and dark mode. Use whenever a chart, graph, plot, timeline, heatmap, box diagram or post cover is needed for a blog post, a repo README or docs/figures, or when an existing figure needs to match the blog's style. Covers which template fits which data, which cover layout and surface fits a post's idea, how render_both writes name.png and name-dark.png, and the dataviz rules every figure follows.
---

# Figures with plotkit

Every chart in a post or a companion repo is drawn with plotkit, never with ad-hoc matplotlib
styling. The package is at `~/project/plotkit` (this skill lives in it) and on GitHub at
https://github.com/bzantium/plotkit. The gallery in its README shows every template in both themes.

## Setup in a project

```bash
uv add "plotkit @ git+https://github.com/bzantium/plotkit@v0.4.0"   # pin a tag
# or, without a pyproject: pip install "git+https://github.com/bzantium/plotkit@v0.4.0"
# covers need v0.3.0 or later; contact_sheet(..., title=) needs v0.4.0. alt=, sizes, context, svg,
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

A post cover is one 1600 x 900 PNG (no dark pair): the post header, the home-page card and the link
preview. Draw it with `pk.cover_canvas` in the post's `cover.py`, starting from the closest layout
in `examples/covers.py` (`gallery/covers/sheet.png` shows all of them).

```python
fig, ax, s = pk.cover_canvas("paper", glow=None)      # s: the surface's colors
...                                                    # the drawing, in s.ink / s.accent / s.accent2 / s.line
pk.cover_message(ax, s, 10, 78, "one page, 101 round trips")  # the one message, not the title
pk.cover_label(ax, s, x, y, "partition 2")             # short labels on what is drawn, if any
pk.save_cover(fig, "img/posts/20261201/cover.png")
pk.contact_sheet(paths, "scratch/covers.png", title="The post's title")  # candidates, then card-size thumbnails with the title
```

The area is 160 x 90 units (1 unit = 10 px); keep text 8 units from the edges.

### No title, one message

The title is always printed next to the cover: above it on the post, beside it on a home-page card,
under it in a LinkedIn, Slack or X preview. Written on the cover too, it is said twice, and the
words take the space the picture needed. So the cover carries no title, no subtitle, no blog name.

A cover with no words at all is often too quiet, though: the reader sees a shape and has to guess.
So the cover carries **one message**, set with `pk.cover_message`: a short line that says what the
drawing shows, the finding in plain words, which the title doesn't already say.

| Title (next to the cover) | Message (on the cover) |
|---|---|
| The Query Behind a Slow Page | one page, 101 round trips |
| Why Our Docker Builds Got Fast | only the top layer rebuilds |
| The Night Our Traffic Spiked | 21 quiet days, one night |

The message:

- **states the finding, usually with its number or contrast** ("38 min to 9.5", "one partition
  took every write"), in at most about eight words, on one or two lines;
- **adds to the title instead of repeating it:** no phrase from the title or subtitle; sharing a
  single word is fine;
- **reads at card size:** 20 pt by default, never under 15 pt, in ink colors; over a busy pattern
  use `box=True`;
- **sits in the composition**, usually in a quiet corner (top left is the common spot) or next to
  the element it describes, inside the 8-unit margin;
- **is a placeholder until the results are final**, like any number in the post.

Other words on the cover are parts of the drawing: labels on drawn things (`partition 2`,
`1 query`), a number with its unit when the number is the picture (`hero_number`, `macro`), or a
literal artifact from the material (`type_only`): an error line, a flag, a log entry. As a budget:
one message plus at most about five labels, none longer than four words. In `hero_number`,
`macro` and `type_only` the big number or line already carries the message, so the message line
can be its caption. `pk.cover_title` stays for large type that is part of the drawing; it is not for
the post's title.

### Find the picture

1. **Write the idea as a relation, not a topic.** "TPU compilers" is a topic. "1 program against
   438" is a relation, and so are "300 of 8,192 tokens do work" and "one shard holds the whole
   queue". Most findings are one of: a ratio, a before and after, one element out of many, a flow
   that jams, a shape that changes, a place where something breaks.
2. **Draw the real object.** Tokens, chips, programs, queues, layers: whatever the post measures,
   drawn as itself. Use the real counts and proportions from the results when they fit in the frame
   (the Gemma cover lights 1 of 27 columns, the measured 300 / 8,192 share). Real proportions make
   the cover specific and honest; schematic ones carry no numbers.
3. **One difference carries the idea.** Everything neutral (`s.line`, `s.ink2`) except the one
   element that breaks the pattern, in `s.accent`: the lit column, the tower, the single block.
   A second accent only for a second side of a comparison.
4. **Pick the layout and the surface** from the table below, then compose.

### Compose without a title block

- **The drawing owns the frame.** No empty half waiting for a title. Scale the subject up until it
  fills the frame with balanced margins, or crosses the edge on purpose.
- **Place the focal point** (the accent element) on a third, or dead center when symmetry is the
  idea (a split, a ring). Quiet space goes on one side, not around everything.
- **Let big things leave the frame.** A tower, a ring, a word cut by the edge reads as "more than
  fits"; that is the point of `macro`, `type_only` and the `panel` example.
- **Keep the accent and every label inside 8 units of the edges**, and the focal point inside the
  middle 80% of the width, where narrow cards may crop.

**Pick the layout from the post's one idea**, not from the last post. Twenty-four layouts in
`examples/covers.py`, all drawn without a title. Their subjects are deliberately spread (databases,
web services, containers, data structures, statistics, version control) so they read as visual
forms, not as topics; redraw the form with the post's own objects:

| The idea is | Layout | Function |
|---|---|---|
| One mechanism that fits in a few cards | the cards across the frame, one different | `panel` |
| One number the reader will repeat (a ratio, a count) | the number fills the cover, a small drawing of what it counts | `hero_number` |
| Two ways of doing the same thing | two halves on two surfaces | `split` |
| A change in behavior across a whole system | full-bleed pattern, one region different | `field` |
| Taking one part (hardware, data structure) apart | technical drawing with dimensions | `blueprint` |
| Things with a physical arrangement (layers, memory, chips) | isometric objects | `isometric` |
| One measurement that should feel big | one element huge, cropped by the frame | `macro` |
| A failure, an error, a flag | a line from the material in oversized type, off the frame | `type_only` |
| A bottleneck, a queue, a choke point | a channel that narrows, a crowd before it, a trickle after | `flow` |
| Time lost between pieces of work (launches, stalls, idle) | lanes of the same work, one solid, the others chopped by gaps | `timeline` |
| A share the reader should count | 100 units, the share filled | `waffle` |
| Routing, dependencies, a call graph | nodes and edges, one path lit | `graph` |
| A detail that only shows up close | a long strip, one stretch magnified | `zoom` |
| Runs that agree, settings that don't matter (or one change that splits them) | many paths ending in one point (or leaving it) | `converge` |
| Before and after, or two sizes | two bars at true scale on one ruler | `ruler` |
| The one that didn't fit (a slow request, a hot chip, a bad run) | a cloud of points and one far away | `outlier` |
| A search over a space, an optimizer, a route around obstacles | topographic lines with one path across | `contour` |
| Tiers that get slower or bigger farther out (memory, network, audience) | rings at growing distance, one body lit | `orbit` |
| What fills a whole (a bundle, a disk, a budget) | areas adding up to the frame, one much bigger | `treemap` |
| A repeating pattern and the one time it broke | stacked traces like a mountain range, one spiking | `ridgeline` |
| Forks, retries, parallel work merging back | git-style branches, one that never merges | `branches` |
| Something that happens on some days (deploys, incidents) | a grid of days, the streak or the gap | `calendar` |
| A long trend told without axes | one vertical stripe per release, colored by a measurement | `stripes` |
| Density, heat or load over an area | halftone dots whose size is the quantity | `halftone` |

The layouts are starting points, not templates to fill. Two can combine (a `zoom` into a
`timeline`, a `ruler` on the `blueprint` surface), and an idea that fits none of them gets its own
drawing in the same spirit: the real object, one accent, no title.

### Ideas by kind of relation

Before drawing, write five or six one-line picture ideas for the post's relation, then draw the
three that differ most. These are prompts for that list, not answers; the post's own objects (its
chips, tokens, programs) always beat a generic shape.

- **A ratio or a count** (12x, 438 programs, 300 of 8,192): the number huge with a small drawing
  of what it counts; units out of a hundred (`waffle`); the same thing cut into that many pieces;
  one lit cell in a grid of the real size; two bars on one ruler.
- **Before and after:** two strips at true scale (`ruler`); the same object drawn twice, once
  crowded and once clean; one shape shrinking along a row; a `split` with the two states.
- **One of many is different:** one card's queue towering (`panel`); one point far from the cloud
  (`outlier`); one region of a pattern behaving differently (`field`); one lit path (`graph`).
- **Where time goes:** lanes with gaps (`timeline`); a stacked strip of the step with one segment
  in accent; a clock face or ring with the share (`macro`).
- **A flow that jams:** a narrowing channel (`flow`); a conveyor of tiles piling up at one station;
  a fan-in of edges into one node.
- **Structure and hardware:** a cutaway with dimensions (`blueprint`); layers lifted apart
  (`isometric`); one unit magnified out of a long row (`zoom`).
- **Agreement or divergence:** many lines meeting (`converge`); the same curves overlapping
  exactly, with one apart.
- **A failure:** the literal error line in oversized type (`type_only`); a bar crossing a limit
  line; a stack that topples off the frame.
- **A search or a trade-off:** a path over terrain (`contour`); a frontier of points with the chosen
  one lit; two weights on a balance.
- **Distance, scale, hierarchy:** rings that spread out (`orbit`); nested boxes; a stack of layers
  (`isometric`); areas that add up (`treemap`).
- **Change over time:** a stripe per release (`stripes`); a day grid (`calendar`); traces stacked by
  day (`ridgeline`); branches and merges (`branches`).
- **Texture and mass:** halftone dots (`halftone`); a field of strokes (`field`); one huge element
  cropped by the frame (`macro`).

**Surfaces** (`pk.SURFACES`, each tested for text contrast): `night` (dark indigo with a glow),
`ink` (near black), `paper` (warm off-white), `mint` (pale teal), `blueprint` (engineering blue
with a grid), `indigo` (saturated brand indigo), `signal` (saturated orange). Any layout works on
any surface. Use the surface's own colors (`s.ink`, `s.ink2`, `s.line`, `s.accent`, `s.accent2`);
`pk.shade(color, amount)` gives lighter or darker faces for 3D shapes.

### Check before showing candidates

- **Swap test:** would this cover fit another post on the blog just as well? Then it draws the
  topic, not the idea. Go back to step 1.
- **Title test:** look at the thumbnails with `title=`. Together, the title and the cover should
  say more than either alone. If the cover only illustrates a word in the title, it adds nothing;
  if the message repeats the title, rewrite the message.
- **Message test:** read only the message and the drawing. A reader who never sees the title should
  still get the finding.
- **Card test:** at thumbnail size, the one difference is still visible. Labels under about 8 pt
  disappear there; don't put information in them.
- **Caption test:** `image_alt` describes the drawing in one sentence, and that sentence states the
  idea.
- **Vary it.** Don't reuse the previous post's layout and surface; look at the blog's latest covers
  first.
- **Show three candidates** that differ in layout and surface, not three versions of one layout, on
  one `contact_sheet(..., title=...)`: it marks them A, B, C, so the user can answer with a letter.
  Say which one you recommend and why, in one line each. The ones not chosen stay in the repo next
  to the chosen one; they often feed the next post's cover.
- **Placeholder numbers say so.** A drawn number that isn't a result is labeled "example".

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
- **Same clock, same scale.** When two things race, they share one clock and one scale (a unit of
  time is the same length on both sides), and both start at frame 0.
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
