"""IR2 review: before (commit 62adf63b) and after per crop icon at 3x on the slot colour, and a
1x strip of the new row. Writes art-source/build/review/ir2-crops-3x.png.

    python3 art-source/crops/redraw/review_ir2.py
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "icons-materials", "redraw"))
from iconmap import REVIEW, ROOT, SLOT, rgba  # noqa: E402

BEFORE = "62adf63b"
folder = os.path.join(ROOT, "art-source", "crops")


def old(f):
    raw = subprocess.run(["git", "show", f"{BEFORE}:art-source/crops/{f}"], cwd=ROOT, capture_output=True, check=True).stdout
    return np.array(Image.open(io.BytesIO(raw)))


items = [(f[5:-4], old(f), np.array(Image.open(os.path.join(folder, f))))
         for f in sorted(os.listdir(folder)) if f.startswith("icon-") and f.endswith(".png")]
per, cw, ch = 6, 110, 64
rows = (len(items) + per - 1) // per
im = Image.new("RGBA", (per * cw + 8, rows * ch + 60), SLOT)
dr = ImageDraw.Draw(im)
for k, (name, a, b) in enumerate(items):
    x, y = 8 + (k % per) * cw, 6 + (k // per) * ch
    im.alpha_composite(rgba(a).resize((48, 48), Image.NEAREST), (x, y))
    im.alpha_composite(rgba(b).resize((48, 48), Image.NEAREST), (x + 50, y))
    dr.text((x, y + 49), name, fill=(60, 30, 20, 255))
y = rows * ch + 12
dr.text((8, y), "new, 1x:", fill=(60, 30, 20, 255))
for k, (_, _, b) in enumerate(items):
    im.alpha_composite(rgba(b), (8 + k * 18, y + 16))
im.save(os.path.join(REVIEW, "ir2-crops-3x.png"))
print("ok")
