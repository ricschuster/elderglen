"""P3f5b (note 136): the hand draw round on 13 Brimmer signature pieces, before and after.

    python3 art-source/interiors/brimmer/review_p3f5b.py             # every piece at 4x with people
    python3 art-source/interiors/brimmer/review_p3f5b.py --before    # before (BASE) and after at 4x

Each piece stands on mid plaster on the game ground shadow, a human to its left and a Brimmer to its right.
Writes `art-source/build/review/p3f5b-hand.png`: each piece before (BASE, HEAD at the start of P3f5b) and after
at 4x (`--before` is accepted and is the only mode).
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

BASE = "7fffdc45"  # HEAD at the start of P3f5b
NAMES = ["forge-hearth", "work-stove", "inglenook", "carved-hearth", "cook-hearth", "round-stove", "cook-range",
         "box-bed", "sketch-desk", "staging-bench-0", "staging-bench-1", "window-seat", "floor-cushion"]
Z = 4


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def at_base(bt, name):
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        f.write(subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, check=True,
                               capture_output=True).stdout)
        f.flush()
        return np.array(bt.px.read_indexed(f.name))


def cell(pic, human, brim, floor):
    w, h = pic.size
    pad = 3
    W = 16 + pad + w + pad + 16 + 4
    Hh = max(h, 36) + 6
    img = Image.new("RGBA", (W, Hh), floor)
    ground = Hh - 3
    px0 = 16 + pad + 2
    rs.under(img, px0 + w / 2, ground, rs.prop_size(w), "dirt", 1)
    for who, x in ((human, 1), (brim, 16 + pad + w + pad + 2)):
        rs.under(img, x + who.width / 2, ground, rs.figure_size(), "dirt", 1)
    img.alpha_composite(pic, (px0, ground - h))
    img.alpha_composite(human, (1, ground - human.height))
    img.alpha_composite(brim, (16 + pad + w + pad + 2, ground - brim.height))
    return img


def main():
    bt = mod("bhouse", os.path.join(HERE, "seed_household.py"))
    pal = bt.px.variant_palette("home")
    floor = tuple(int(v * 0.8) for v in pal[bt.H(3)][:3]) + (255,)
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])

    def rgba(arr):
        return Image.fromarray(bt.px.to_rgba(arr, pal), "RGBA")

    def now(n):
        return np.array(bt.px.read_indexed(os.path.join(HERE, n + ".png")))

    cells = []
    out_name = "p3f5b-hand.png"
    for n in NAMES:
        b, a = at_base(bt, n), now(n)
        cells.append((n + " before", cell(rgba(b), human, brim, floor)))
        cells.append((n + " after", cell(rgba(a), human, brim, floor)))
    maxw, pad, lab = 2400, 10, 14
    placed, x, y, rowh = [], pad, pad, 0
    for n, im in cells:
        w, h = im.width * Z, im.height * Z
        if x + w + pad > maxw:
            x, y, rowh = pad, y + rowh + lab + pad, 0
        placed.append((n, x, y, im))
        x += w + pad
        rowh = max(rowh, h)
    H = y + rowh + lab + pad
    out = Image.new("RGBA", (maxw, H), (50, 46, 44, 255))
    dr = ImageDraw.Draw(out)
    for n, x, y, im in placed:
        big = im.resize((im.width * Z, im.height * Z), Image.NEAREST)
        out.alpha_composite(big, (x, y))
        dr.text((x, y + big.height + 1), n, fill=(235, 225, 205, 255))
    path = os.path.join(ROOT, "art-source", "build", "review", out_name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    print(f"wrote {os.path.relpath(path, ROOT)} {maxw}x{H}: {len(cells)} cells")


if __name__ == "__main__":
    main()
