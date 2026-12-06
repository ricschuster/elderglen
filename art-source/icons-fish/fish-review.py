#!/usr/bin/env python3
"""fish-review: art-source/build/review/i3-fish-8x.png, every fish icon (or --only ids, --out name) at 8x on vellum,
labelled, the old painted picture (the session branch's art/items/items-fish.png, or
--old <png>) beside the new PNG.

    python3 art-source/icons-fish/fish-review.py [--old old-sheet.png]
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
ap.add_argument("--only", default="")
ap.add_argument("--out", default="i3-fish-8x.png")
ap.add_argument("--rev", default="build/fanout-2026-12-05")
a = ap.parse_args()
if a.old:
    old = Image.open(a.old).convert("RGBA")
else:
    raw = subprocess.check_output(
        ["git", "-C", ROOT, "show", a.rev + ":art/items/items-fish.png"])
    old = Image.open(io.BytesIO(raw)).convert("RGBA")
sheet_names = json.load(open(os.path.join(ROOT, "art", "items", "items-fish.json")))["names"]
names = sorted(f[:-4] for f in os.listdir(HERE) if f.startswith("icon-fish-") and f.endswith(".png"))
if a.only:
    keep = set("icon-fish-" + k for k in a.only.split(","))
    names = [n for n in names if n in keep]
pal = px.variant_palette("home")
COLS, CW, CH = 6, 2 * 16 * 8 + 24, 16 * 8 + 22
VELLUM = (235, 218, 206, 255)
rows = -(-len(names) // COLS)
img = Image.new("RGBA", (COLS * CW, rows * CH), VELLUM)
d = ImageDraw.Draw(img)
for k, n in enumerate(names):
    x, y = (k % COLS) * CW + 8, (k // COLS) * CH + 4
    j = sheet_names.index(n)
    o = old.crop(((j % 16) * 16, (j // 16) * 16, (j % 16) * 16 + 16, (j // 16) * 16 + 16))
    img.alpha_composite(o.resize((128, 128), Image.NEAREST), (x, y))
    new = Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(HERE, n + ".png")), pal), "RGBA")
    img.alpha_composite(new.resize((128, 128), Image.NEAREST), (x + 136, y))
    d.text((x, y + 130), n.replace("icon-fish-", ""), fill=(60, 40, 30, 255))
out = os.path.join(ROOT, "art-source", "build", "review")
os.makedirs(out, exist_ok=True)
img.convert("RGB").save(os.path.join(out, a.out))
print("wrote", os.path.join(out, a.out), img.size)
