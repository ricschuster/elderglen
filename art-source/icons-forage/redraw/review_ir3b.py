"""IR3b review: the nine reworked forage icons, before (the committed PNGs at HEAD) and after (built
from `maps_forage.py`) at 3x on the slot colour, then the after icons on a grass tile and a sand
stand-in at 1x and 2x. Writes art-source/build/review/ir3b-fixes-3x.png.

    python3 art-source/icons-forage/redraw/review_ir3b.py [BEFORE_COMMIT]
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "icons-materials", "redraw"))
from iconmap import PAL, REVIEW, ROOT, SLOT, build, px, rgba  # noqa: E402
from maps_forage import ICONS  # noqa: E402

BEFORE = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
NAMES = ["daffodil", "pearly-shell", "razor-clam", "spice-berry", "bramble-berry", "salmonberry",
         "seaweed", "periwinkle", "pine-nut"]


def old(name):
    raw = subprocess.run(["git", "show", f"{BEFORE}:art-source/icons-forage/forage-{name}.png"], cwd=ROOT,
                         capture_output=True, check=True).stdout
    return rgba(np.array(Image.open(io.BytesIO(raw))))


def grass():
    """The spring grass `full` tile (cell 14 of art/ground/ground-grass-spring.png)."""
    g = Image.open(os.path.join(ROOT, "art", "ground", "ground-grass-spring.png")).convert("RGBA")
    return g.crop((14 * 16, 0, 15 * 16, 16))


def sand():
    """No beach sand tile yet: a speckled `track` stand-in, as in review_ir3.py."""
    rng = np.random.default_rng(3)
    steps = rng.choice([1, 1, 1, 2, 2, 0], size=(16, 16))
    a = np.vectorize(lambda s: px.INDEX_OF[("track", int(s))])(steps).astype(np.uint8)
    return Image.fromarray(px.to_rgba(a, PAL), "RGBA")


items = [(n, old(n), rgba(build(*ICONS["forage-" + n]))) for n in NAMES]
cw, n = 110, len(items)
im = Image.new("RGBA", (n * cw + 8, 6 + 64 + 2 * (12 + 16 + 4 + 32 + 8) + 6), SLOT)
dr = ImageDraw.Draw(im)
for k, (name, a, b) in enumerate(items):
    x = 8 + k * cw
    im.alpha_composite(a.resize((48, 48), Image.NEAREST), (x, 6))
    im.alpha_composite(b.resize((48, 48), Image.NEAREST), (x + 50, 6))
    dr.text((x, 56), name, fill=(60, 30, 20, 255))
y = 72
for label, tile in (("grass", grass()), ("sand", sand())):
    one = Image.new("RGBA", (n * 16 * 2, 16))
    for k, (_, _, b) in enumerate(items):
        for j in (0, 1):  # each icon on two tiles, a gap between neighbours
            one.alpha_composite(tile, ((2 * k + j) * 16, 0))
        one.alpha_composite(b, (2 * k * 16 + 8, 0))
    dr.text((8, y), f"after on {label}, 1x and 2x:", fill=(60, 30, 20, 255))
    im.alpha_composite(one, (8, y + 12))
    im.alpha_composite(one.resize((one.width * 2, 32), Image.NEAREST), (8, y + 32))
    y += 12 + 16 + 4 + 32 + 8
os.makedirs(REVIEW, exist_ok=True)
im.save(os.path.join(REVIEW, "ir3b-fixes-3x.png"))
print("ok")
