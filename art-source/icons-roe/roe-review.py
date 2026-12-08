#!/usr/bin/env python3
"""roe-review: art-source/build/review/i11-roe-8x.png (12 sample fish, old placeholder (HEAD sheet)
beside the new roe and aged roe at 8x, plus the two untinted bases) and i11-roe-1x.png (all 124 at
1x and 3x on the toolbar slot colour).

    python3 art-source/icons-roe/roe-review.py [--old old-sheet.png]
    python3 art-source/icons-roe/roe-review.py --seed-rev b524c8ac --prefix i11b   # package I11b

--seed-rev <git rev> puts the icon and base PNGs at that revision (left, the I11 structure pass)
beside the current ones (right) instead of the old sheet; --prefix names the output files.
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
ap.add_argument("--prefix", default="i11")
a = ap.parse_args()
if a.seed_rev:
    old = None
elif a.old:
    old = Image.open(a.old).convert("RGBA")
else:
    raw = subprocess.check_output(["git", "-C", ROOT, "show", "HEAD:art/items/items-fish.png"])
    old = Image.open(io.BytesIO(raw)).convert("RGBA")
allnames = json.load(open(os.path.join(ROOT, "art", "items", "items-fish.json")))["names"]
pal = px.variant_palette("home")
cols_sheet = old.size[0] // 16 if old else 0
SAMPLE = ["arctic-char", "carp", "catfish", "cod", "crab", "deepglow", "fernfin", "herring",
          "marsh-clam", "salmon", "valley-king", "velvet-koi"]
fishes = sorted(f[len("icon-roe-"):-4] for f in os.listdir(HERE) if f.startswith("icon-roe-"))


def load(p):
    return Image.fromarray(px.to_rgba(px.read_indexed(p), pal), "RGBA")


def atrev(name):
    raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{a.seed_rev}:art-source/icons-roe/{name}.png"])
    return Image.fromarray(px.to_rgba(px.read_indexed(io.BytesIO(raw)), pal), "RGBA")


def oldcell(key):
    if a.seed_rev:
        return atrev(key)
    i = allnames.index(key)
    return old.crop(((i % cols_sheet) * 16, (i // cols_sheet) * 16, (i % cols_sheet) * 16 + 16, (i // cols_sheet) * 16 + 16))


VELLUM = (235, 218, 206, 255)
CW, CH, COLS = 4 * 136 + 8, 150, 3
rows = -(-len(SAMPLE) // COLS) + 1
img = Image.new("RGBA", (COLS * CW, rows * CH), VELLUM)
d = ImageDraw.Draw(img)
for k, f in enumerate(SAMPLE):
    x, y = (k % COLS) * CW + 8, (k // COLS) * CH + 4
    for j, (key, im) in enumerate([("icon-roe-" + f, oldcell("icon-roe-" + f)),
                                   ("icon-roe-" + f, load(os.path.join(HERE, f"icon-roe-{f}.png"))),
                                   ("icon-aged-roe-" + f, oldcell("icon-aged-roe-" + f)),
                                   ("icon-aged-roe-" + f, load(os.path.join(HERE, f"icon-aged-roe-{f}.png")))]):
        img.alpha_composite(im.resize((128, 128), Image.NEAREST), (x + j * 136, y))
    d.text((x, y + 130), f"{f}: {'I11' if a.seed_rev else 'old'} roe, new roe, {'I11' if a.seed_rev else 'old'} aged, new aged", fill=(60, 40, 30, 255))
y = (rows - 1) * CH + 4
bases = [(n, load(os.path.join(HERE, n + ".png"))) for n in ["base-roe", "base-aged-roe"]]
if a.seed_rev:
    bases = [(n + " I11", atrev(n)) for n in ["base-roe", "base-aged-roe"]] + bases
for j, (n, im) in enumerate(bases):
    img.alpha_composite(im.resize((128, 128), Image.NEAREST), (8 + j * 136, y))
    d.text((8 + j * 136, y + 130), n, fill=(60, 40, 30, 255))
out = os.path.join(ROOT, "art-source", "build", "review")
os.makedirs(out, exist_ok=True)
img.convert("RGB").save(os.path.join(out, f"{a.prefix}-roe-8x.png"))
print("wrote", os.path.join(out, f"{a.prefix}-roe-8x.png"), img.size)
SLOT = (207, 191, 165, 255)
names = [f"icon-{k}-{f}" for f in fishes for k in ("roe", "aged-roe")]
c, cols = 8 + 16 + 16 * 3 + 8, 8
one = Image.new("RGBA", (cols * c, -(-len(names) // cols) * 56), SLOT)
for k, n in enumerate(names):
    x, yy = (k % cols) * c + 8, (k // cols) * 56 + 4
    ic = load(os.path.join(HERE, n + ".png"))
    one.alpha_composite(ic, (x, yy + 16))
    one.alpha_composite(ic.resize((48, 48), Image.NEAREST), (x + 24, yy))
one.convert("RGB").save(os.path.join(out, f"{a.prefix}-roe-1x.png"))
print("wrote", os.path.join(out, f"{a.prefix}-roe-1x.png"), one.size, len(names))
