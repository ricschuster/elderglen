#!/usr/bin/env python3
"""tools-review: art-source/build/review/i1-tools-8x.png, every tool icon at 8x on vellum,
labelled, the old painted icon (art/items/items-tools.png at HEAD, or --old <png>) beside
the new PNG.

    python3 art-source/icons-tools/tools-review.py [--old old-sheet.png]
    python3 art-source/icons-tools/tools-review.py --seed-rev wp/tool-icons

--seed-rev <git rev> (package I1b) puts the seed PNGs at that revision (left) beside the
shape pass PNGs on disk (right) and writes i1b-tools-8x.png, plus i1b-tools-1x.png: every
icon at 1x and 3x on the toolbar slot colour.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--old")
ap.add_argument("--seed-rev")
ap.add_argument("--prefix")
a = ap.parse_args()
if a.seed_rev:
    import io
    old = None
elif a.old:
    old = Image.open(a.old).convert("RGBA")
else:
    import io
    raw = subprocess.check_output(["git", "-C", ROOT, "show", "HEAD:art/items/items-tools.png"])
    old = Image.open(io.BytesIO(raw)).convert("RGBA")
names = json.load(open(os.path.join(ROOT, "art", "items", "items-tools.json")))["names"]
pal = px.variant_palette("home")
Z, COLS, CW, CH = 8, 6, 2 * 16 * 8 + 24, 16 * 8 + 22
VELLUM = (235, 218, 206, 255)
rows = -(-len(names) // COLS)
img = Image.new("RGBA", (COLS * CW, rows * CH), VELLUM)
d = ImageDraw.Draw(img)
for k, n in enumerate(names):
    x, y = (k % COLS) * CW + 8, (k // COLS) * CH + 4
    if a.seed_rev:
        raw = subprocess.check_output(
            ["git", "-C", ROOT, "show", f"{a.seed_rev}:art-source/icons-tools/{n}.png"])
        tmp = os.path.join(HERE, "..", "build", "_seed.png")
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        open(tmp, "wb").write(raw)
        o = Image.fromarray(px.to_rgba(px.read_indexed(tmp), pal), "RGBA")
    else:
        o = old.crop(((k % 16) * 16, (k // 16) * 16, (k % 16) * 16 + 16, (k // 16) * 16 + 16))
    img.alpha_composite(o.resize((128, 128), Image.NEAREST), (x, y))
    new = Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(HERE, n + ".png")), pal), "RGBA")
    img.alpha_composite(new.resize((128, 128), Image.NEAREST), (x + 136, y))
    d.text((x, y + 130), n.replace("icon-", ""), fill=(60, 40, 30, 255))
out = os.path.join(ROOT, "art-source", "build", "review")
os.makedirs(out, exist_ok=True)
PFX = a.prefix or ("i1b" if a.seed_rev else "i1")
name = PFX + "-tools-8x.png"
img.convert("RGB").save(os.path.join(out, name))
print("wrote", os.path.join(out, name), img.size)
if a.seed_rev:
    SLOT = (207, 191, 165, 255)  # ui-slot.png inner colour (home-ui palette)
    c = 8 + 16 + 16 * 3 + 8
    cols = 8
    one = Image.new("RGBA", (cols * c, -(-len(names) // cols) * 56), SLOT)
    for k, n in enumerate(names):
        x, y = (k % cols) * c + 8, (k // cols) * 56 + 4
        ic = Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(HERE, n + ".png")), pal), "RGBA")
        one.alpha_composite(ic, (x, y + 16))
        one.alpha_composite(ic.resize((48, 48), Image.NEAREST), (x + 24, y))
    one.convert("RGB").save(os.path.join(out, PFX + "-tools-1x.png"))
    print("wrote", os.path.join(out, PFX + "-tools-1x.png"), one.size)
