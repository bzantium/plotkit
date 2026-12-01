"""Shared by the gallery scripts: where PNGs go and a tiny CLI."""

from __future__ import annotations

import pathlib
import sys

import plotkit as pk

GALLERY = pathlib.Path(__file__).resolve().parents[1] / "gallery"
NOTE = "Illustrative data, not a measurement."


def main(make, name: str, alt: str) -> None:
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else GALLERY
    rendered = pk.render_both(make, name, out, alt=alt)
    for path in rendered:
        print("wrote", path)
    print(rendered.picture("gallery/"))
