# Cover design: why the old covers read as machine-made, and the rules that replace them

Written 2026-12-18. Inputs: the 24 layouts in `examples/layouts.py` (`gallery/layouts/sheet.png`),
the eleven most recent blog covers (the audit sheet of the cover study on branch
`cover-design-study`), and the finish study in this PR (`examples/finishes.py`).

## 1. Diagnosis

Looking at the 24 layouts and the drawn blog covers side by side, these are the concrete things
that make them read as "something an AI drew carelessly". Each is visible in more than one cover.

1. **A slide, not a poster.** Every layout is a small chart (bars, a waffle, a dot cloud, a ring)
   set in the middle with a caption in the top left in the same bold sans. That is a slide
   template: content block plus headline. A poster has one shape and the frame.
2. **Centered and symmetric.** The isometric pyramid, the `macro` ring, the `halftone` disc, the
   `orbit`, the `split` halves, the judge's two gauges: the subject sits on the center line with
   even margins all round. Nothing is placed; it is parked.
3. **Timid scale.** The subject fills 40 to 60% of the frame. There is no element several times
   bigger than another, so nothing feels big. Only three layouts (`macro`, `type_only`, `panel`)
   let anything leave the frame.
4. **No grid.** Positions are typed in by eye (`x=10, y=78`, `x=112`), so edges don't line up
   with anything and margins vary from cover to cover.
5. **Uniform line weights.** Most strokes are 0.35 to 1.4 pt matplotlib defaults: hairline grids,
   dashed outlines, thin tick marks. One weight everywhere looks drawn by a plotting library,
   and at a 360 px card those lines vanish.
6. **Filler.** Scattered dots (`flow`, `outlier`), random strokes (`field`), slot ticks, faint
   graph-paper grids, "example" tags: detail that adds texture and no meaning. It is the most
   recognisable trait of generated images: everything is busy at the same level.
7. **Generic glow and gradients.** `night`, `indigo` and `blueprint` add a soft elliptical glow
   behind the subject; the C finish adds bloom. A glow says "tech" without saying anything.
8. **Default shapes.** Rounded-corner `FancyBboxPatch` everywhere, ringed markers, isometric boxes
   with three fixed face shades: the shapes come from the library's defaults, not from a decision.
9. **Colors without a system.** Seven surfaces are background swaps that share the same orange
   and indigo accents; a cover often uses four or five colors at once (the JAX cover: purple, two
   teals, a mid teal, ink). No ground / figure / accent roles.
10. **No negative space by intent.** Empty areas are leftovers around a centered block, not a
   field the composition pushes against.
11. **Many small elements.** The landslide draft has 156 cells, 20 scars, a hillshade and a band;
   the calendar 60 squares in four tones. At card size they average into texture.
12. **Texture as the fix.** The finish study (riso, lit) made the same compositions look printed
   or lit, and the owner's verdict was that they still look alike: material does not rescue a
   composition. Texture stays an option (`plotkit.cover_raster`), not the answer.

The AI photo covers look better only because light and material hide the same problems; a drawn
cover has nothing to hide behind, so the composition has to be good.

## 2. References and what to take from each

| Reference | What it shows | Rule we take |
|---|---|---|
| Josef Muller-Brockmann, *Grid Systems in Graphic Design* (1981) and the Zurich Tonhalle posters (1950s to 70s) | Every element sits on a modular grid; one large geometric form, often cropped, against a flat field; asymmetric balance | A 12-column grid; place on grid lines; asymmetry |
| Swiss / International Typographic Style (Armin Hofmann, *Graphic Design Manual*, 1965) | Reduction to a few elements; contrast of size, of light and dark, of line and plane | Two line weights; extreme scale contrast |
| Bauhaus (Herbert Bayer, Joost Schmidt) | Primary colors used as roles, not decoration; flat planes | Color by role: ground, ink, tone, one accent |
| Josef Albers, *Interaction of Color* (1963), *Homage to the Square* | A color is read through its neighbor; two close tones next to each other vibrate | The quiet `tone` is one step off the ground; palettes as tested pairs |
| Saul Bass (*Anatomy of a Murder*, *Vertigo*, AT&T) | One bold, simple shape that is the whole idea; cut-paper edges | One shape carries the idea |
| Paul Rand (IBM, Westinghouse, *Thoughts on Design*, 1947) | Wit through one unexpected relation; the frame cropping a form | Bold cropping off the edge; one idea |
| Otl Aicher, Munich 1972 pictograms | A strict construction grid, one line weight, units on a module | Repeated units on a module (cells, slices) |
| Ikko Tanaka, *Nihon Buyo* (1981) | A few flat geometric planes, generous empty field, color as the event | Large negative space; flat color planes |
| The Economist covers | One visual metaphor, the image is the headline | One idea per cover, drawn as an object |
| The New Yorker and NYT Opinion illustration (e.g. Christoph Niemann) | A single visual pun with very few marks | Fewer, stronger elements; the idea before the style |

## 3. Rules (as implemented in `plotkit.poster`)

1. **One idea, one shape.** A cover draws one relation (a ratio, one of many, a swing, a
   bottleneck). If an element doesn't carry that relation, it goes.
2. **A grid.** 12 columns and 6 rows inside an 8-unit margin with 2-unit gutters (`poster.GRID`).
   Edges of shapes land on grid lines; only things that bleed off the frame ignore the margin.
3. **Asymmetric placement.** The subject starts on a column line off center (columns 0, 3, 4 or
   8); the rest of the frame is empty ground.
4. **Extreme scale contrast.** The biggest element is at least five times the smallest that
   matters; something is bigger than the frame and is cropped by it (a whole, a tray, columns
   running off top and bottom).
5. **Large negative space.** At least a third of the frame is plain ground, on purpose, on one
   side.
6. **Color system: ground, ink, tone, one accent** (`poster.PALETTES`: swiss, cobalt, bone, ochre,
   sage). The accent is used for one thing. No gradients, no glow, no transparency for effect.
7. **Two line weights.** `FINE` (1.8 pt, about 1 px on a 360 px card) and `BOLD` (5 pt). Shapes
   are filled planes with sharp corners; no rounded boxes, no dashes.
8. **Figure and ground.** Gaps are cut in the ground color (slices, notches), so the ground reads
   as a shape too.
9. **No words** (the blog's rule F10). The picture plus the post's title must carry the idea.
10. **Check at card size.** `pk.card_check` (luminance range, figure contrast, figure area at 360
    px) and a fresh reader with only the card and the title.

## 4. Templates

Nine templates replace the 24 layouts. Each takes the post's real numbers.

| Template | Idea it fits | Replaces (and why) |
|---|---|---|
| `crop` | One amount should feel huge, or a part is tiny next to its whole | `macro`, `hero_number` (a number is a word; the ratio drawn as two areas says it without one), `halftone`, `orbit` (centered, decorative) |
| `pair` | The same contents in two containers of very different size (waste, padding, headroom) | the MoE blocks cover, `split` |
| `bars` | Two or three amounts on one baseline at true scale (before and after) | `ruler` (the ruler and tick labels were the slide part) |
| `grid` | Which cells out of many, a share, where something happens, two selections compared | `waffle`, `calendar`, `field`, `outlier`, `panel`, `stripes`, `treemap` |
| `slices` | The same whole cut into different numbers of pieces | the JAX vs TorchTPU stacks, `isometric` (clip-art boxes) |
| `dials` | How far a reading swings (agreement, stability) | the decision-judge gauges, now standing on the frame edge |
| `path` | One line out of many: a search, convergence, the run that differs | `converge`, `contour`, `ridgeline`, `branches`, `graph` |
| `squeeze` | Many things through one narrow opening | `flow` |
| `lanes` | The same work done in one piece against chopped into pieces (time lost to gaps) | `timeline`, `zoom` |

Dropped: `type_only` (oversized text is a word, which F10 rules out; its idea, "the literal
error", needs words) and `blueprint` (its meaning lived in dimension labels and a graph-paper
glow). The old functions stay in `examples/layouts.py` and the `pk.cover_*` / `pk.SURFACES` API is
unchanged, so older cover scripts still run; they are no longer the starting point for a cover.

## 5. Redrawn covers

`examples/covers.py` redraws four published covers from the posts' numbers: landslide (`grid`:
the storm as one wide band, the sharp estimate's 13 cells solid along it, the rough estimate's 13
hollow off it), Gemma 4 MoE (`pair`: 300 tokens in a 512 and an 8,192 block), JAX vs TorchTPU
(`slices`: 1, 1, 6, 169, 444 programs, the slowest in the accent) and the decision judge (`dials`:
0.01 and 0.99 against 0.795 and 0.822). `gallery/covers/compare.jpg` puts each next to the old one
at full and card size. The blind critique rounds are in section 6.

## 6. Blind critique rounds

Each round, one fresh reader per cover saw only the 360 px card, the full-size image and the post
title, and answered (a) what the cover claims, (b) human designer or AI / careless template, and
why, (c) the one change that would most improve it. Answers are condensed.

### Round 1

| Cover | (a) Claim | (b) Verdict | (c) Change | Fix made |
|---|---|---|---|---|
| landslide | PARDIG cells lie along a ridge; outlined cells unclear | "competent generated or template grid": three marks with no key, the empty left 45% does no work | two matching panels on the same band, one hits, one misses | Two panels, rough estimate hollow (left), sharp estimate solid (right), one band through both |
| MoE | the expert compute is the same in both; the long frame's extra length is the waste | "careless template": broken frame corner, ticks label nothing, the long frame is a void | give the empty part of the long frame a visible fill; fix the corner | outlines drawn as four bars (exact corners); paid-for space in tone; notches as ground cuts |
| JAX | one computation becomes programs of different texture; which column is which unclear | "careless generative template": hairline columns turn to moire on the card, dead left 28% | fewer columns, pieces thick enough for 360 px | pieces capped at a pitch that survives the card; columns widened and moved to the left edge |
| judge | the old judge swings over the whole dial, the new one stays narrow; "cheaper" not shown | "careless template": gauges cut by the frame look misplaced, needles glitch | whole dials on one baseline; accent the steady one | dials whole on one baseline; the post's judge gets the accent face |

### Round 2

| Cover | (a) Claim | (b) Verdict | (c) Change | Fix made |
|---|---|---|---|---|
| landslide | PARDIG flags cells along the whole band; IMERG patchy and hollow | **"made by a person, not by AI"**: restrained palette, hollow vs solid, honest outlier; leans on the two-panel template | make the band read as terrain | none (kept flat on purpose; see below) |
| MoE | the expert cells are empty; reads as two progress bars | "doesn't look AI-generated", but a generic storage-meter; band sits low | fill the small box, make the imbalance the subject | containers made taller (4 rows) |
| JAX | the same work cut different ways | "careless template": stripes read as a flag, empty blue strip on the left | two columns, one per framework | the empty strip removed (columns start at the margin) |
| judge | old judge swings, Gemini reads two close values: steadier | "careless template": the old judge's needles lie flat (looks dead), top half empty, red marks the good judge | raise the needles, center the pair | gauge scale 165 to 15 degrees; dials centered; ochre palette with a cobalt face instead of red |

### Round 3 (last)

| Cover | (a) Claim | (b) Verdict | (c) Change |
|---|---|---|---|
| landslide | PARDIG follows the landslide band, IMERG only partly | **"deliberate, restrained design rather than AI output"**, a little template-like; the left panel also sits near the band | make the IMERG panel visibly miss |
| MoE | one small unit is loaded, the long row of expert cells sits empty | **"looks deliberate rather than careless"**, the off-frame crop "a real choice"; at card size a loading bar | link the small box to the row (a neck) |
| JAX | one piece of math run whole, as a few chunks, or as many thin slices | "careless geometric template": cream columns read as awning stripes | two columns, one per framework |
| judge | the old judge swings wide, Decision 1 holds one high reading: steadier | "a flat vector template rather than AI output"; the right needles fork like a glitch | same needle style, clean gap |

After round 3: the judge's narrow swing is drawn as one wedge in the ground color (no fork).
Not changed, on purpose: the landslide panels show the post's real cells (the rough estimate does
land near the storm, it just catches fewer landslides), and the JAX cover keeps five columns
because the post compares five modes, not two frameworks. Readers stopped calling the landslide,
MoE and judge covers AI-made by rounds 2 and 3; the JAX cover still reads as a pattern and is the
weakest of the four. `slices` fits best when there are two or three counts to compare.
