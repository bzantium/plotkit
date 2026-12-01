"""Seed band: mean line over runs with a min-max band, end-labeled."""

import numpy as np

import plotkit as pk
from _common import NOTE, main

NAME = "seed_band"
TITLE = "Seed band"
ALT = "Loss curves over 5 seeds: warmup 2,000 ends lower (2.90 vs 3.33) with a narrower min-max band than warmup 500."
STEPS = np.arange(200, 2001, 20)


def runs(final, k, spread, seed, n=5):
    """n seeds of a decaying loss curve; ``spread`` sets how far seeds wander apart."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        f = final + rng.normal(0, spread)
        amp = 7.5 * (1 + rng.normal(0, 4 * spread))
        wobble = rng.normal(0, 1, STEPS.size).cumsum() * spread * 0.08
        out.append(f + amp * np.exp(-STEPS / k) + wobble * np.exp(-STEPS / 1200))
    return np.array(out)


def make():
    t = pk.current()
    fig, ax = pk.figure(
        (8, 4.6), title="Warmup 2,000 converges lower, with less spread",
        subtitle="Training loss from step 200, mean of 5 seeds (line) and min-max across seeds (band)",
        note=NOTE, right=0.8,
    )  # fmt: skip
    pk.style_axes(ax, "Training loss", "Step", yfmt="{:.1f}", xfmt="{:,.0f}")
    ax.set_xlim(200, 2000)
    ax.set_ylim(2.5, 6.5)
    cfgs = [
        ("Warmup 500", t.orange, runs(3.32, 330, 0.09, 1)),
        ("Warmup 2,000", t.blue, runs(2.86, 380, 0.035, 2)),
    ]
    for lab, c, r in cfgs:
        lo, hi, mean = r.min(0), r.max(0), r.mean(0)
        pk.band(ax, STEPS, lo, hi, c)
        pk.line(ax, STEPS, mean, c, lab, markers=False)
        pk.dot(ax, STEPS[-1], mean[-1], c)
        pk.value_label(ax, f"{mean[-1]:.2f}", (STEPS[-1], mean[-1]), 10, 0, ha="left",
                       va="center", size=9.5)  # fmt: skip
    pk.legend(ax, [(lab, c) for lab, c, _ in cfgs][::-1], kind="line", loc="upper right")
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
