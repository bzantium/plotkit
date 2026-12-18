# The card-size check

`pk.card_check(cover)` (also `python -m plotkit.cover_raster check COVER...`) answers one question:
does the picture still read when the cover is a 360 px wide card, the size of a phone home-page
card or a link preview? It is a guard against two failures seen in the 2026-12-18 cover study:
the all-midtone cover (everything the same middle tone, nothing stands out) and the subject that
melts into its ground at card size.

## Metric

The cover is shrunk to 360 px wide (Lanczos), blurred by 1.5 px (so what is left is shapes, not
grain or halftone dots) and converted to CIELAB (D65). Then:

| Score | Definition | Fails below |
|---|---|---|
| `lum_range` | L* at the 98th percentile minus L* at the 2nd | 35 |
| `figure_contrast` | 95th percentile of Delta E 1976 between each pixel and the median Lab color (the ground) | 40 |
| `figure_area` | % of pixels with Delta E > 30 from the ground | 4 |

`figure_contrast` uses color difference, not luminance, on purpose: a riso yellow on gray paper
has almost no luminance contrast but stands out clearly, and a dull green-on-green map has some
luminance range but no figure.

## Where the thresholds come from

Scores of the study's samples and of the covers it audited (`plotkit-design` branch
`cover-design-study`, `docs/cover-study/`). The six direction samples (A, B and C, landslide and
MoE) were the ones judged to read at card size; the thresholds sit under all six and above the
drawn covers that did not read.

| Cover | lum_range | figure_contrast | figure_area % | check |
|---|---|---|---|---|
| study A flat, landslide | 66.5 | 61.8 | 16.4 | ok |
| study B riso, landslide | 41.5 | 79.9 | 19.9 | ok |
| study C lit, landslide | 65.4 | 44.3 | 10.7 | ok |
| study A flat, MoE | 51.3 | 102.4 | 12.8 | ok |
| study B riso, MoE | 48.1 | 81.7 | 19.3 | ok |
| study C lit, MoE | 75.7 | 50.2 | 5.7 | ok |
| 11-30 Gemma 4 MoE (drawn, blueprint chart) | 33.3 | 24.9 | 2.8 | fail |
| 12-02 JAX vs TorchTPU (drawn) | 52.9 | 51.0 | 23.7 | ok |
| 12-05 decision judge (drawn, gauges) | 38.0 | 23.7 | 3.9 | fail |
| 12-23 landslide draft (drawn, dull green) | 55.0 | 37.0 | 9.8 | fail |
| 12-09 Seoul (generated art) | 41.6 | 53.2 | 19.9 | ok |
| 12-13 agentic RL (drawn) | 56.7 | 35.6 | 11.7 | fail |
| 12-16 4-bit formats (AI photo) | 83.1 | 44.8 | 34.4 | ok |
| 12-17 label review (AI photo) | 72.4 | 37.8 | 15.9 | fail |
| 12-18 Lyria album (AI print) | 65.1 | 38.2 | 39.0 | fail |
| 12-19 outliers rotation (AI photo) | 80.3 | 49.0 | 6.1 | ok |
| 12-22 int4 kernel (AI photo) | 64.0 | 32.4 | 6.8 | fail |

The check is tuned for drawn covers (flat posters and the riso and lit finishes). Photographs with a soft, busy ground
(film strips, a loom, a lit facade) score lower on `figure_contrast` even when they read well,
because their "ground" is not one color; don't use it to judge AI photos.

A number is not a reading test. The gallery's review also shows each card to a fresh reader with
only the post's title, and records what they think the cover claims.

## The gallery covers

Poster covers (`examples/covers.py`, the four redrawn posts), at full resolution:

| Cover | lum_range | figure_contrast | figure_area % |
|---|---|---|---|
| post-landslide | 43.1 | 45.0 | 8.5 |
| post-moe | 60.1 | 95.4 | 16.6 |
| post-programs | 63.5 | 122.5 | 40.0 |
| post-judge | 47.0 | 124.3 | 13.2 |

`tests/test_poster.py` checks every template example and redrawn post. The blind critique rounds
on the poster covers are in `docs/cover-design.md`.

Finish covers (`examples/finishes.py`, optional finishes):

| Cover | lum_range | figure_contrast | figure_area % |
|---|---|---|---|
| landslide-riso | 42.8 | 77.7 | 20.2 |
| landslide-riso-teal | 45.3 | 69.9 | 18.5 |
| landslide-riso-plum | 44.8 | 42.0 | 11.2 |
| landslide-lit | 62.7 | 47.9 | 13.2 |
| moe-riso | 37.7 | 74.2 | 39.1 |
| moe-riso-teal | 38.5 | 65.3 | 30.9 |
| moe-riso-plum | 39.4 | 70.0 | 17.6 |
| moe-lit | 82.5 | 60.4 | 8.1 |
| programs-riso-teal | 43.4 | 51.4 | 24.7 |
| judge-riso | 36.1 | 78.3 | 15.3 |

`tests/test_finishes.py` renders every finish cover at half resolution and fails if any of them
fails the check.

## Fresh-reader answers on the finish covers (2026-12-18)

Each gallery card was shown at 360 px with only its post's title to a fresh agent that had seen
nothing else, asked what the cover claims. Short form of the answers:

| Cover | What the reader said the cover claims | Confidence |
|---|---|---|
| judge-riso | the old judge's verdict swings across the whole dial, Decision 1's needles stay together: steadier | medium ("cheaper" not shown, which dial is which not labeled) |
| programs-riso-teal | same height (same math) but one is cut into many pieces and casts a longer footprint (time or overhead) | medium (five bars for two frameworks puzzled it) |
| moe-lit | the same glowing block fills a short tray but only the first of many segments of a long one: mostly idle capacity, the slowdown isn't the experts' compute | medium-low |
| moe-riso | the pink part stays the same, the yellow part grows and makes it slow | medium |
| moe-riso-teal | the red block stays the same, the yellow part grows: the cost is elsewhere | medium |
| moe-riso-plum | the experts mostly sit empty or padded: the cost is wasted capacity, not expert compute | low-medium |
| landslide-riso | two rainfall products flag cells; the right one follows the band, the left clusters | medium-low |
| landslide-riso-teal | the right map (PARDIG) flags cells along the corridor, the left (IMERG) misses most | medium |
| landslide-riso-plum | right map PARDIG, its flags line up better with where landslides happened | medium |
| landslide-lit | the right map's tiles cover more of the landslides than the left's | low-medium |

Every reader got the comparison; none could tell which panel or dial is which product without a
label, which is expected on a no-words cover. The landslide answers are after one revision: the
first round (rough estimate offset 7 units, 7 cells shared by both panels) mostly said "the two
panels look almost the same", so the rough estimate now sits 10 units off the band (5 shared
cells; still 8 of 20 scars caught against 13 of 20).
