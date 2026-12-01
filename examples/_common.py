"""Shared by the gallery scripts: where PNGs go and a tiny CLI."""

from __future__ import annotations

import pathlib
import sys

import plotkit as pk

GALLERY = pathlib.Path(__file__).resolve().parents[1] / "gallery"
NOTE = "Illustrative data, not a measurement."


def main(make, name: str) -> None:
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else GALLERY
    for path in pk.render_both(make, name, out):
        print("wrote", path)
