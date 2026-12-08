#!/usr/bin/env python3
"""fish-goods-review: art-source/build/review/i10-fish-goods-8x.png, every fish goods icon at 8x on
vellum, labelled, the old painted icon (art/items/items-fish.png at HEAD, or --old <png>)
beside the new PNG, and i10-fish-goods-1x.png: every icon at 1x and 3x on the toolbar slot colour.

    python3 art-source/icons-fish-goods/fish-goods-review.py [--old old-sheet.png]
    python3 art-source/icons-fish-goods/fish-goods-review.py --seed-rev HEAD   # package I10b: i10b-*.png

--seed-rev <git rev> puts the seed PNGs at that revision (left) beside the shape pass PNGs on
disk (right) and writes i10b-fish-goods-8x.png and i10b-fish-goods-1x.png.
"""
import argparse
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--old")
ap.add_argument("--seed-rev")
a = ap.parse_args()
if a.seed_rev:
    old = None
elif a.old:
    old = Image.open(a.old).convert("RGBA")
else:
    raw = subprocess.check_output(["git", "-C", ROOT, "show", "HEAD:art/items/items-fish.png"])
    old = Image.open(io.BytesIO(raw)).convert("RGBA")
allnames = json.load(open(os.path.join(ROOT, "art", "items", "items-fish.json")))["names"]
names = sorted(f[:-4] for f in os.listdir(HERE) if f.startswith("icon-") and f.endswith(".png"))
COLSHEET = old.size[0] // 16 if old is not None else 16
pal = px.variant_palette("home")
COLS, CW, CH = 4, 2 * 16 * 8 + 24, 16 * 8 + 22
VELLUM = (235, 218, 206, 255)
rows = -(-len(names) // COLS)
img = Image.new("RGBA", (COLS * CW, rows * CH), VELLUM)
d = ImageDraw.Draw(img)
for k, n in enumerate(names):
    x, y = (k % COLS) * CW + 8, (k // COLS) * CH + 4
    if a.seed_rev:
        raw = subprocess.check_output(
            ["git", "-C", ROOT, "show", f"{a.seed_rev}:art-source/icons-fish-goods/{n}.png"])
        tmp = os.path.join(HERE, "..", "build", "_seed.png")
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        open(tmp, "wb").write(raw)
        o = Image.fromarray(px.to_rgba(px.read_indexed(tmp), pal), "RGBA")
    else:
        i = allnames.index(n)
        o = old.crop(((i % COLSHEET) * 16, (i // COLSHEET) * 16, (i % COLSHEET) * 16 + 16, (i // COLSHEET) * 16 + 16))
    img.alpha_composite(o.resize((128, 128), Image.NEAREST), (x, y))
    new = Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(HERE, n + ".png")), pal), "RGBA")
    img.alpha_composite(new.resize((128, 128), Image.NEAREST), (x + 136, y))
    d.text((x, y + 130), n.replace("icon-", ""), fill=(60, 40, 30, 255))
out = os.path.join(ROOT, "art-source", "build", "review")
PFX = "i10b" if a.seed_rev else "i10"
os.makedirs(out, exist_ok=True)
img.convert("RGB").save(os.path.join(out, PFX + "-fish-goods-8x.png"))
print("wrote", os.path.join(out, PFX + "-fish-goods-8x.png"), img.size)
SLOT = (207, 191, 165, 255)  # ui-slot.png inner colour (home-ui palette)
c, cols = 8 + 16 + 16 * 3 + 8, 8
one = Image.new("RGBA", (cols * c, -(-len(names) // cols) * 56), SLOT)
for k, n in enumerate(names):
    x, y = (k % cols) * c + 8, (k // cols) * 56 + 4
    ic = Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(HERE, n + ".png")), pal), "RGBA")
    one.alpha_composite(ic, (x, y + 16))
    one.alpha_composite(ic.resize((48, 48), Image.NEAREST), (x + 24, y))
one.convert("RGB").save(os.path.join(out, PFX + "-fish-goods-1x.png"))
print("wrote", os.path.join(out, PFX + "-fish-goods-1x.png"), one.size)
