"""IR3 review: before (commit b25f5b10) and after per forage icon at 3x on the slot colour, then
the new icons lying on a grass tile and on a sand tile at 1x and 2x (they are also the pickups
in the world). Writes art-source/build/review/ir3-forage-3x.png.

The game has no beach sand tile yet, so the sand is a speckled `track` ramp stand-in.

    python3 art-source/icons-forage/redraw/review_ir3.py
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "icons-materials", "redraw"))
from iconmap import PAL, REVIEW, ROOT, SLOT, px, rgba  # noqa: E402

BEFORE = "b25f5b10"
folder = os.path.join(ROOT, "art-source", "icons-forage")


def old(f):
    raw = subprocess.run(["git", "show", f"{BEFORE}:art-source/icons-forage/{f}"], cwd=ROOT, capture_output=True, check=True).stdout
    return np.array(Image.open(io.BytesIO(raw)))


def grass():
    """The spring grass `full` tile (cell 14 of art/ground/ground-grass-spring.png)."""
    g = Image.open(os.path.join(ROOT, "art", "ground", "ground-grass-spring.png")).convert("RGBA")
    return g.crop((14 * 16, 0, 15 * 16, 16))


def sand():
    rng = np.random.default_rng(3)
    steps = rng.choice([1, 1, 1, 2, 2, 0], size=(16, 16))
    a = np.vectorize(lambda s: px.INDEX_OF[("track", int(s))])(steps).astype(np.uint8)
    return Image.fromarray(px.to_rgba(a, PAL), "RGBA")


items = [(f[7:-4], old(f), np.array(Image.open(os.path.join(folder, f))))
         for f in sorted(os.listdir(folder)) if f.startswith("forage-") and f.endswith(".png")]
per, cw, ch = 7, 110, 64
rows = (len(items) + per - 1) // per
n = len(items)
strip_w = n * 16
im = Image.new("RGBA", (max(per * cw + 8, strip_w * 2 + 16), rows * ch + 6 + 2 * (16 + 32 + 20) + 20), SLOT)
dr = ImageDraw.Draw(im)
for k, (name, a, b) in enumerate(items):
    x, y = 8 + (k % per) * cw, 6 + (k // per) * ch
    im.alpha_composite(rgba(a).resize((48, 48), Image.NEAREST), (x, y))
    im.alpha_composite(rgba(b).resize((48, 48), Image.NEAREST), (x + 50, y))
    dr.text((x, y + 49), name, fill=(60, 30, 20, 255))
y = rows * ch + 10
for label, tile in (("grass", grass()), ("sand", sand())):
    one = Image.new("RGBA", (strip_w, 16))
    for k, (_, _, b) in enumerate(items):
        one.alpha_composite(tile, (k * 16, 0))
        one.alpha_composite(rgba(b), (k * 16, 0))
    dr.text((8, y), f"new on {label}, 1x and 2x:", fill=(60, 30, 20, 255))
    im.alpha_composite(one, (8, y + 12))
    im.alpha_composite(one.resize((strip_w * 2, 32), Image.NEAREST), (8, y + 30))
    y += 16 + 32 + 20
im.save(os.path.join(REVIEW, "ir3-forage-3x.png"))
print("ok")
