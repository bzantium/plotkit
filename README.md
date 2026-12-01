# plotkit

Matplotlib figure templates for the charts on [bzantium.github.io](https://bzantium.github.io), so
every figure in every post has the same look in light and dark mode. The look is the one built for
[The Bottleneck Wasn't the Experts](https://bzantium.github.io/posts/gemma4-moe-tpu/): Geist and
Geist Mono, one indigo / orange / teal trio plus a neutral gray, hairline grids, 2px lines, ringed
markers and bars with a rounded data end.

## Install

```bash
pip install git+https://github.com/bzantium/plotkit
```

Python 3.11+, matplotlib and numpy. The Geist fonts ship inside the package; nothing to install.

## Usage

```python
import plotkit as pk

def throughput():
    t = pk.current()                                  # colors of the active theme
    fig, ax = pk.figure((8, 4.4), title="Static shapes double throughput",
                        subtitle="Tokens/s per chip by batch size", note="Mean of 3 runs.")
    pk.style_axes(ax, "Tokens/s"); pk.category_axis(ax, [8, 16, 32, 64], "Batch")
    pk.line(ax, range(4), [890, 1720, 2960, 4120], t.blue, "Static", "4,120")
    pk.line(ax, range(4), [610, 1040, 1690, 2210], t.gray, "Dynamic", "2,210")
    ax.legend(loc="upper left")
    return fig

pk.render_both(throughput, "throughput", "figures")  # throughput.png + throughput-dark.png
```

`pk.theme("light" | "dark")` is a context manager: it sets the active theme and the rcParams it
needs and restores both on exit. Nothing reads environment variables at import time;
`pk.theme()` / `pk.get_theme(None)` fall back to `$PLOTKIT_THEME` only when no name is given.
Figures are pyplot-free (`matplotlib.figure.Figure` on an Agg canvas), so no GUI backend is needed.

### API

| Function | Purpose |
|---|---|
| `theme(name)`, `current()`, `get_theme(name)` | Scope a theme; read the active `Theme` (colors, ramps, colormaps) |
| `render_both(fn, name, outdir)`, `render(...)` | Call a figure function per theme, write `name.png` and `name-dark.png` |
| `figure(size, title=, subtitle=, note=, ...)` | Figure + axes with header, footer and margins in inches |
| `canvas(size, title=, subtitle=)` | Axis-free 100 x 10 drawing area for box / tile diagrams |
| `header`, `footer`, `panel_title` | Title + subtitle, bottom note, quiet small-multiple panel title |
| `style_axes`, `category_axis`, `bare_axes` | Hairline grid, baseline only, mono ticks; even categories; no chrome |
| `bar(..., horizontal=)`, `bar_width(ax, px)` | Bar with a 4px rounded data end and square baseline; px to data units |
| `stacked_bar` | Stacked segments with 2px surface gaps, only the last end rounded |
| `line`, `dot`, `band` | 2px line with 8pt ringed markers and end label; one ringed dot; min-max wash |
| `range_dot` | Median dot on a min-max track |
| `span`, `boundaries` | Timeline rectangles (e.g. XLA programs); step-boundary hairlines |
| `heatmap`, `colorbar` | Sequential single-hue cells with gaps and in-cell values; thin colorbar |
| `tile` | Square box for diagrams (solid, translucent or hatched) |
| `legend(ax, [(label, color)], kind=)` | Square / line / dot swatches, text in ink |
| `value_label`, `label_inside` | Direct label (numbers in Geist Mono); in-fill label drawn only if it fits |
| `text_on(fill)`, `contrast(a, b)` | White or near-black for text on a fill; WCAG contrast ratio |
| `px(ax, n)`, `new_figure`, `save`, `register_fonts` | Pixel lengths, bare figure, 2x PNG save, font registration |

Pixel arguments are 1x pixels at the figure's 100 dpi; PNGs are written at 200 dpi.

## Gallery

All data in the gallery is made up for illustration. Each script in [`examples/`](examples) is short
and renders both themes; `python examples/render_all.py` rebuilds everything into `gallery/`.

### Journey bars ([journey.py](examples/journey.py))
![Horizontal journey bars](gallery/journey.png#gh-light-mode-only)
![Horizontal journey bars](gallery/journey-dark.png#gh-dark-mode-only)

### Before / after grouped bars ([before_after.py](examples/before_after.py))
![Before and after grouped bars](gallery/before_after.png#gh-light-mode-only)
![Before and after grouped bars](gallery/before_after-dark.png#gh-dark-mode-only)

### Small multiples ([small_multiples.py](examples/small_multiples.py))
![Small-multiple panels](gallery/small_multiples.png#gh-light-mode-only)
![Small-multiple panels](gallery/small_multiples-dark.png#gh-dark-mode-only)

### Tile diagram ([tiles.py](examples/tiles.py))
![Box and tile diagram](gallery/tiles.png#gh-light-mode-only)
![Box and tile diagram](gallery/tiles-dark.png#gh-dark-mode-only)

### Line sweep ([line_sweep.py](examples/line_sweep.py))
![Line sweep over sizes](gallery/line_sweep.png#gh-light-mode-only)
![Line sweep over sizes](gallery/line_sweep-dark.png#gh-dark-mode-only)

### Seed band ([seed_band.py](examples/seed_band.py))
![Mean line with min-max band over seeds](gallery/seed_band.png#gh-light-mode-only)
![Mean line with min-max band over seeds](gallery/seed_band-dark.png#gh-dark-mode-only)

### Dot / range ([dot_range.py](examples/dot_range.py))
![Median and min-max per category](gallery/dot_range.png#gh-light-mode-only)
![Median and min-max per category](gallery/dot_range-dark.png#gh-dark-mode-only)

### Stacked bars ([stacked.py](examples/stacked.py))
![Stacked bars with surface gaps](gallery/stacked.png#gh-light-mode-only)
![Stacked bars with surface gaps](gallery/stacked-dark.png#gh-dark-mode-only)

### Slope chart ([slope.py](examples/slope.py))
![Slope chart before to after](gallery/slope.png#gh-light-mode-only)
![Slope chart before to after](gallery/slope-dark.png#gh-dark-mode-only)

### Heatmap ([heatmap.py](examples/heatmap.py))
![Sequential heatmap with colorbar](gallery/heatmap.png#gh-light-mode-only)
![Sequential heatmap with colorbar](gallery/heatmap-dark.png#gh-dark-mode-only)

### Trace timeline ([timeline.py](examples/timeline.py))
![Profiler trace timeline of XLA programs per training step](gallery/timeline.png#gh-light-mode-only)
![Profiler trace timeline of XLA programs per training step](gallery/timeline-dark.png#gh-dark-mode-only)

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
- **Label what was measured.** Footers say where data came from; illustrative data says so.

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

## Claude Code skill

[`.claude/skills/plotkit/SKILL.md`](.claude/skills/plotkit/SKILL.md) tells Claude Code when to use
which template, how `render_both` writes the light/dark pair, and the rules above. Link it into
your user skills with `ln -sfn ~/project/plotkit/.claude/skills/plotkit ~/.claude/skills/plotkit`.

## Development

```bash
uv venv -p 3.12 .venv && uv pip install -p .venv/bin/python -e . pytest
.venv/bin/python -m pytest          # renders every example in both themes, checks theme scoping
.venv/bin/python examples/render_all.py
bash scripts/validate_palettes.sh
```

## License

Code: MIT ([LICENSE](LICENSE)). Fonts in `src/plotkit/fonts/`: Geist and Geist Mono by the Geist
Project Authors, SIL Open Font License 1.1 ([OFL.txt](src/plotkit/fonts/OFL.txt)).
`scripts/validate_palette.js` is copied unmodified from the Claude Code dataviz skill.
