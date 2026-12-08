"""IR4b2 review: before (the PNGs at commit 55c24fd8, the IR4b state, or a commit given as the
argument) and after (built from the specs) at 3x on the slot colour for the six fish redrawn in
IR4b2, then all 52 after icons in one strip at 1x and 2x. Writes
art-source/build/review/ir4b2-fixes-3x.png.

    python3 art-source/icons-fish/redraw/review_ir4b2.py [commit]
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw_fish import build  # noqa: E402
from iconmap import REVIEW, ROOT, SLOT, rgba  # noqa: E402

BEFORE = sys.argv[1] if len(sys.argv) > 1 else "55c24fd8"
SIX = ["tallow-eel", "moonmirror", "sunk-boot-loach", "still-water-gar", "sardine", "hush"]


def old(n, rev=BEFORE):
    raw = subprocess.run(["git", "show", f"{rev}:art-source/icons-fish/icon-fish-{n}.png"], cwd=ROOT,
                         capture_output=True, check=True).stdout
    return np.array(Image.open(io.BytesIO(raw)))


built = build()
cw, ch = 110, 64
strip_w = 26 * 18
im = Image.new("RGBA", (max(len(SIX) * cw + 8, strip_w * 2 + 16), ch + 6 + 2 * (16 + 32 + 22) + 8), SLOT)
dr = ImageDraw.Draw(im)
for k, name in enumerate(SIX):
    x, y = 8 + k * cw, 6
    im.alpha_composite(rgba(old(name)).resize((48, 48), Image.NEAREST), (x, y))
    im.alpha_composite(rgba(built[name]).resize((48, 48), Image.NEAREST), (x + 50, y))
    dr.text((x, y + 49), name, fill=(60, 30, 20, 255))
y = ch + 10
dr.text((8, y), "before, after; all 52 after icons at 1x and 2x (alphabetical, two rows of 26):", fill=(60, 30, 20, 255))
names = list(built)
for r in range(2):
    one = Image.new("RGBA", (strip_w, 16))
    for k, n in enumerate(names[r * 26:(r + 1) * 26]):
        one.alpha_composite(rgba(built[n]), (k * 18, 0))
    yy = y + 14 + r * 70
    im.alpha_composite(one, (8, yy))
    im.alpha_composite(one.resize((strip_w * 2, 32), Image.NEAREST), (8, yy + 20))
im.save(os.path.join(REVIEW, "ir4b2-fixes-3x.png"))
print("ok")
