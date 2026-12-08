"""IR5 review: before (the PNGs at origin/main, or a commit given as the argument) and after
(built from the specs) at 3x on the slot colour for the 18 fish goods and shellfish, then the
after icons in one strip at 1x and 2x, with the forage shells (cockle, pearly shell, spiral shell,
periwinkle) beside them at 1x for comparison. Writes art-source/build/review/ir5-fishgoods-3x.png.

    python3 art-source/icons-fish-goods/redraw/review_ir5.py [commit]
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw_goods import build  # noqa: E402
from iconmap import REVIEW, ROOT, SLOT, px, rgba  # noqa: E402

BEFORE = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
FORAGE = ["cockleshell", "pearly-shell", "spiral-shell", "periwinkle"]


def old(n, rev=BEFORE):
    raw = subprocess.run(["git", "show", f"{rev}:art-source/icons-fish-goods/icon-{n}.png"], cwd=ROOT,
                         capture_output=True, check=True).stdout
    return np.array(Image.open(io.BytesIO(raw)))


built = build()
names = list(built)
per, cw, ch = 6, 112, 66
rows = (len(names) + per - 1) // per
strip_w = (len(names) + len(FORAGE) + 1) * 18
H = rows * ch + 8 + 14 + 16 + 6 + 32 + 8
im = Image.new("RGBA", (max(per * cw + 8, strip_w * 2 + 16), H), SLOT)
dr = ImageDraw.Draw(im)
for k, n in enumerate(names):
    x, y = 8 + (k % per) * cw, 6 + (k // per) * ch
    im.alpha_composite(rgba(old(n)).resize((48, 48), Image.NEAREST), (x, y))
    im.alpha_composite(rgba(built[n]).resize((48, 48), Image.NEAREST), (x + 50, y))
    dr.text((x, y + 49), n, fill=(60, 30, 20, 255))
y = rows * ch + 8
dr.text((8, y), "after at 1x and 2x, then the forage shells (cockle, pearly, spiral, periwinkle):", fill=(60, 30, 20, 255))
one = Image.new("RGBA", (strip_w, 16))
for k, n in enumerate(names):
    one.alpha_composite(rgba(built[n]), (k * 18, 0))
for k, n in enumerate(FORAGE):
    one.alpha_composite(rgba(px.read_indexed(os.path.join(ROOT, "art-source", "icons-forage", f"forage-{n}.png"))),
                        ((len(names) + 1 + k) * 18, 0))
im.alpha_composite(one, (8, y + 14))
im.alpha_composite(one.resize((strip_w * 2, 32), Image.NEAREST), (8, y + 36))
im.save(os.path.join(REVIEW, "ir5-fishgoods-3x.png"))
print("ok")
