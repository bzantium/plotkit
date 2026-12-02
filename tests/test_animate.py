"""pk.animate: per-theme videos plus a poster of the last frame, and the snippets."""

import shutil
import subprocess

import pytest

import plotkit as pk

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")


def _moving_dot():
    fig, ax = pk.canvas("diagram", title="A dot crosses the frame")
    (dot,) = ax.plot([0], [5], "o", color=pk.current().blue)

    def update(i):
        dot.set_data([i * 10], [5])

    return fig, update


def _frames(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                          "-show_entries", "stream=nb_read_frames,width,height", "-of", "csv=p=0",
                          str(path)], capture_output=True, text=True, check=True).stdout  # fmt: skip
    w, h, n = (int(x) for x in out.strip().split(","))
    return w, h, n


def test_animate_writes_both_themes(tmp_path):
    a = pk.animate(_moving_dot, "dot", tmp_path, alt="A dot moves from left to right", frames=6,
                   fps=10, hold=0.5, fade=0.3)  # fmt: skip
    assert len(a) == 6 and a.dark == (False, True)
    names = sorted(p.split("/")[-1] for p in a)
    assert names == ["dot-dark.mp4", "dot-dark.png", "dot-dark.webm", "dot.mp4", "dot.png", "dot.webm"]
    w, h, n = _frames(tmp_path / "dot.mp4")
    assert w % 2 == 0 and h % 2 == 0
    assert n == 6 + 5 + 3  # the frames, half a second of the last one, the fade back


def test_snippets(tmp_path):
    a = pk.animate(_moving_dot, "dot", tmp_path, alt="A dot moves", frames=2, fps=10, hold=0)
    html = a.html("/img/x/")
    assert html.count("<video") == 2 and 'class="only-dark"' in html and "autoplay" not in html
    assert html.index("dot.webm") < html.index("dot.mp4")  # webm offered first
    assert 'poster="/img/x/dot-dark.png"' in html
    assert a.markdown("gallery/").splitlines() == [
        "![A dot moves](gallery/dot.png#gh-light-mode-only)",
        "![A dot moves](gallery/dot-dark.png#gh-dark-mode-only)",
    ]


def test_needs_alt_and_frames(tmp_path):
    with pytest.raises(ValueError, match="alt"):
        pk.animate(_moving_dot, "dot", tmp_path, alt=" ", frames=4)
    with pytest.raises(ValueError, match="2 frames"):
        pk.animate(_moving_dot, "dot", tmp_path, alt="x", frames=1)


def test_example_animation_renders(tmp_path):
    import pathlib
    import sys

    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "examples"))
    import animation

    monkey = animation.FPU
    animation.FPU = 1  # fewer frames, same pattern
    try:
        a = animation.render(tmp_path)
    finally:
        animation.FPU = monkey
    assert len(a) == 6


def test_easing():
    assert pk.ease(0) == 0 and pk.ease(1) == 1 and pk.ease(0.5) == 0.5
    assert pk.ease(0.25, "out") > 0.25 > pk.ease(0.25, "in")
    assert pk.beat(5, 10, 10) == 0 and pk.beat(25, 10, 10) == 1
    assert pk.mix("#000000", "#ffffff", 0.5) == (0.5, 0.5, 0.5)
    with pytest.raises(ValueError):
        pk.ease(0.5, "bounce")
