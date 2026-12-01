"""Render every gallery example, light and dark.

    python examples/render_all.py [OUTDIR]       # writes PNGs
    python examples/render_all.py --snippets     # also prints the README <picture> snippets
    python examples/render_all.py --readme       # also rewrites the README gallery section
"""

from __future__ import annotations

import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import plotkit as pk  # noqa: E402
from _common import GALLERY  # noqa: E402

EXAMPLES = [
    "journey", "before_after", "small_multiples", "tiles", "line_sweep", "seed_band",
    "dot_range", "stacked", "slope", "heatmap", "timeline",
]  # fmt: skip


def render_all(outdir=GALLERY) -> list[pk.Rendered]:
    out = []
    for name in EXAMPLES:
        mod = importlib.import_module(name)
        out.append(pk.render_both(mod.make, mod.NAME, outdir, alt=mod.ALT))
    return out


START, END = "<!-- gallery:start -->", "<!-- gallery:end -->"


def gallery_markdown(rendered: list[pk.Rendered]) -> str:
    parts = []
    for r in rendered:
        mod = importlib.import_module(r.name)
        parts.append(f"### {mod.TITLE} ([{r.name}.py](examples/{r.name}.py))\n\n{r.picture('gallery/')}")
    return "\n\n".join(parts)


def write_readme(rendered: list[pk.Rendered]) -> None:
    readme = pathlib.Path(__file__).resolve().parents[1] / "README.md"
    text = readme.read_text()
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{START}\n{gallery_markdown(rendered)}\n{END}{tail}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rendered = render_all(pathlib.Path(args[0]) if args else GALLERY)
    for r in rendered:
        print("wrote", *r.paths)
        if "--snippets" in sys.argv:
            print(r.picture("gallery/"))
    if "--readme" in sys.argv:
        write_readme(rendered)
        print("updated README.md gallery")
