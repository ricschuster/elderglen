"""IR4a2 review: before (the PNGs at origin/main, or a commit given as the argument) and after
the IR4a version (commit 4a8754aa) and after (built from the specs) per fish at 3x on the slot
colour, then the after icons in a row at 1x and 2x. Writes art-source/build/review/ir4a2-fish-3x.png.

    python3 art-source/icons-fish/redraw/review_ir4a.py [commit]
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

BEFORE = sys.argv[1] if len(sys.argv) > 1 else "origin/main"


IR4A = "4a8754aa"


def old(n, rev=BEFORE):
    raw = subprocess.run(["git", "show", f"{rev}:art-source/icons-fish/icon-fish-{n}.png"], cwd=ROOT,
                         capture_output=True, check=True).stdout
    return np.array(Image.open(io.BytesIO(raw)))


built = build()
items = [(n, old(n), old(n, IR4A), a) for n, a in built.items()]
per, cw, ch = 6, 160, 64
rows = (len(items) + per - 1) // per
strip_w = len(items) * 18
im = Image.new("RGBA", (max(per * cw + 8, strip_w * 2 + 16), rows * ch + 6 + 16 + 32 + 30), SLOT)
dr = ImageDraw.Draw(im)
for k, (name, a, m, b) in enumerate(items):
    x, y = 8 + (k % per) * cw, 6 + (k // per) * ch
    im.alpha_composite(rgba(a).resize((48, 48), Image.NEAREST), (x, y))
    im.alpha_composite(rgba(m).resize((48, 48), Image.NEAREST), (x + 50, y))
    im.alpha_composite(rgba(b).resize((48, 48), Image.NEAREST), (x + 100, y))
    dr.text((x, y + 49), name, fill=(60, 30, 20, 255))
y = rows * ch + 10
one = Image.new("RGBA", (strip_w, 16))
for k, (_, _, _, b) in enumerate(items):
    one.alpha_composite(rgba(b), (k * 18, 0))
dr.text((8, y), "before, IR4a, after; after at 1x and 2x:", fill=(60, 30, 20, 255))
im.alpha_composite(one, (8, y + 12))
im.alpha_composite(one.resize((strip_w * 2, 32), Image.NEAREST), (8, y + 30))
im.save(os.path.join(REVIEW, "ir4a2-fish-3x.png"))
print("ok")
