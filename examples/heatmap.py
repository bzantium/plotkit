"""Heatmap: one-hue sequential map, 2px cell gaps, in-cell values, a thin colorbar."""

import numpy as np

import plotkit as pk
from _common import NOTE, main

NAME = "heatmap"
TITLE = "Heatmap"
ALT = "Heatmap of throughput by batch size and sequence length: throughput grows with batch up to about 32 and falls with sequence length."
BATCH = [1, 8, 16, 32, 64, 128]
SEQ = [512, 1024, 2048, 4096, 8192]


def data():
    b = np.log2(BATCH)[None, :]
    s = np.log2(SEQ)[:, None] - 9
    return np.round(0.62 - 0.03 * s + 4.6 * (1 - np.exp(-b / 2.4)) * (1 - 0.11 * s) - 0.02 * s * b, 1)


def make():
    fig, ax = pk.figure(
        "blog", height=4.4, title="Throughput saturates past batch 32",
        subtitle="Decode throughput per chip (thousand tokens/s) by batch size and sequence length",
        note=NOTE, left=0.95, right=0.3,
    )  # fmt: skip
    m = pk.heatmap(ax, data(), BATCH, [f"{s:,}" for s in SEQ], vmin=0, fmt="{:.1f}")
    ax.set_xlabel("Batch size", color=pk.current().ink2, labelpad=6)
    ax.set_ylabel("Sequence length", color=pk.current().ink2, labelpad=8)
    pk.colorbar(fig, m, ax, "K tokens/s", fmt="{:.0f}")
    return fig


if __name__ == "__main__":
    main(make, NAME, ALT)
