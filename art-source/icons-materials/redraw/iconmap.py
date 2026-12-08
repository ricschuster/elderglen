"""IR1 helper: build a 16 by 16 indexed icon from a hand-placed role map (note 115, "Icon
drawing rules"). A map is 16 strings of 16 characters; '.' is clear. Roles per icon:

- `O D M L S`: the main part, outline, shadow, mid, light, shine (ramp A).
- `o d m l s`: the second part (ramp B), same order.
- `1 2 3 4 5`: the third part (ramp C), dark to light.
- `6 7 8 9`: the fourth part (ramp E), dark to light.
- `W`: a near white glint (`cream` 4).

A legend gives each ramp with its steps, e.g. `A=("bark", 1, 2, 3, 4, 5)`.
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

REVIEW = os.path.join(ROOT, "art-source", "build", "review")
SLOT = (232, 200, 150, 255)
PAL = px.variant_palette("home")


def legend(A, B=None, C=None, E=None):
    r = {"W": ("cream", 4)}
    for keys, spec in (("ODMLS", A), ("odmls", B), ("12345", C), ("6789", E)):
        if spec:
            ramp, steps = spec[0], spec[1:]
            for k, s in zip(keys, steps):
                r[k] = (ramp, s)
    return r


def build(m, leg):
    assert len(m) == 16, len(m)
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(m):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = px.INDEX_OF[leg[ch]]
    return a


def rgba(a):
    return Image.fromarray(px.to_rgba(a, PAL), "RGBA")


def run(icons, out_dir, review_name):
    """Write the PNGs with --write; always render a 3x and 1x review of the new icons."""
    built = {n: build(m, leg) for n, (m, leg) in icons.items()}
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(out_dir, n + ".png"))
        print("wrote", len(built))
    os.makedirs(REVIEW, exist_ok=True)
    names = list(built)
    per, W = 8, 54
    rows = (len(names) + per - 1) // per
    im = Image.new("RGBA", (per * W + 6, rows * (W + 22) + 6), SLOT)
    for k, n in enumerate(names):
        x, y = 6 + (k % per) * W, 6 + (k // per) * (W + 22)
        g = rgba(built[n])
        im.alpha_composite(g.resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(g, (x + 16, y + W))
    im.save(os.path.join(REVIEW, review_name))
    return built
