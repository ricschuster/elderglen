"""H5 (note 136): the hand draw round on the 14 Brimmer household pieces. Each piece before (H4, read
from git) and after (H5) at 4x with a human and a Brimmer on the ground shadow, then two kitchens with
long pantry runs (the retired burrow, the inn pantry) and a living room as the game composes them at 2x.

    python3 art-source/interiors/brimmer/review_h5.py

Writes `art-source/build/review/h5-hand.png`.
"""
import importlib.util
import json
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

OUT = os.path.join(ROOT, "art-source", "build", "review", "h5-hand.png")
TS = 16
GROUPS = [
    ("shelves", ["pantry-shelf-0", "pantry-shelf-1", "pantry-shelf-2", "sun-shelf", "bookcase-0", "bookcase-1"]),
    ("cabinets", ["dresser", "guest-cabinet", "drawers", "toy-crate", "sun-display"]),
    ("garden", ["potting-bench-0", "potting-bench-1", "garden-shed"]),
]
ROOMS = {"retired burrow kitchen": ("burrow-retired", (2, 0, 20, 8)),
         "inn pantry": ("inn", (28, 5, 40, 13)),
         "retired burrow living room": ("burrow-retired", (7, 9, 22, 20))}  # map, tile rect x0, y0, x1, y1 shown
Z, RZ = 4, 2
BEFORE = "d3f71e6d"  # H4, before the hand draw round


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def piece_cell(pic, human, brim, floor):
    w, h = pic.size
    pad = 3
    W = 16 + pad + w + pad + 16 + 4
    Hh = max(h, 36) + 6
    img = Image.new("RGBA", (W, Hh), floor)
    ground = Hh - 3
    px0 = 16 + pad + 2
    for im, x in ((None, 0),):
        pass
    rs.under(img, px0 + w / 2, ground, rs.prop_size(w), "dirt", 1)
    for who, x in ((human, 1), (brim, 16 + pad + w + pad + 2)):
        rs.under(img, x + who.width / 2, ground, rs.figure_size(), "dirt", 1)
    img.alpha_composite(pic, (px0, ground - h))
    img.alpha_composite(human, (1, ground - human.height))
    img.alpha_composite(brim, (16 + pad + w + pad + 2, ground - brim.height))
    return img


def before(bt, name):
    """The piece as H4 left it, read from git."""
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        f.write(subprocess.run(["git", "show", f"{BEFORE}:{rel}"], cwd=ROOT, check=True,
                               capture_output=True).stdout)
        f.flush()
        return np.array(bt.px.read_indexed(f.name))


def main():
    v2 = mod("rv2", os.path.join(HERE, "review_v2.py"))
    bt = mod("bhouse", os.path.join(HERE, "seed_household.py"))
    pal = bt.px.variant_palette("home")
    tiles = bt.load()
    c = bt.H(3)
    floor = tuple(int(v) for v in pal[c][:3]) + (255,)
    floor = tuple(int(v * 0.8) for v in floor[:3]) + (255,)
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    rows = []
    for label, names in GROUPS:
        cells = []
        for n in names:
            for tag, arr in (("H4", before(bt, n)), ("H5", tiles[n])):
                pic = Image.fromarray(bt.px.to_rgba(arr, pal), "RGBA")
                cells.append((n + " " + tag, piece_cell(pic, human, brim, floor)))
        rows.append((label, cells))
    maxw = 2900
    pad, lab = 10, 14
    placed, y = [], pad
    for label, cells in rows:
        x, rowh = pad, 0
        placed.append(("T", label, pad, y))
        y += lab
        for n, im in cells:
            w, h = im.width * Z, im.height * Z
            if x + w + pad > maxw:
                x, y, rowh = pad, y + rowh + lab + pad, 0
            placed.append(("P", n, x, y, im))
            x += w + pad
            rowh = max(rowh, h)
        y += rowh + lab + pad
    # rooms
    pics = v2.pictures()
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "dump.cjs")
        subprocess.run(["npx", "rolldown", os.path.join(HERE, "..", "dump-rooms.ts"), "-f", "cjs", "-o", js],
                       cwd=ROOT, check=True, capture_output=True)
        rooms = {}
        games = {}
        for label, (m, (x0, y0, x1, y1)) in ROOMS.items():
            if m not in games:
                r = subprocess.run(["node", js], cwd=ROOT, check=True, capture_output=True, text=True,
                                   env={**os.environ, "MAP": m})
                games[m] = v2.game(json.loads(r.stdout), pics)
            rooms[label] = games[m].crop((x0 * TS, y0 * TS, (x1 + 1) * TS, (y1 + 1) * TS))
    placed.append(("T", "two kitchens and a living room in game after the hand draw round, 2x", pad, y))
    y += lab
    x, rowh = pad, 0
    for m, im in rooms.items():
        im = im.resize((im.width * RZ, im.height * RZ), Image.NEAREST)
        if x + im.width + pad > maxw:
            x, y, rowh = pad, y + rowh + pad, 0
        placed.append(("R", m, x, y, im))
        x += im.width + pad
        rowh = max(rowh, im.height)
    H = y + rowh + pad
    out = Image.new("RGBA", (maxw, H), (50, 46, 44, 255))
    dr = ImageDraw.Draw(out)
    for p in placed:
        if p[0] == "T":
            dr.text((p[2], p[3]), p[1], fill=(235, 225, 205, 255))
        elif p[0] == "P":
            im = p[4].resize((p[4].width * Z, p[4].height * Z), Image.NEAREST)
            out.alpha_composite(im, (p[2], p[3] + 0))
            dr.text((p[2], p[3] + im.height + 1), p[1],
                    fill=(235, 225, 205, 255))
        else:
            out.alpha_composite(p[4], (p[2], p[3]))
            dr.text((p[2] + 4, p[3] + 2), p[1], fill=(235, 225, 205, 255))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {maxw}x{H}: {sum(len(n) for _, n in GROUPS)} pieces before and "
          f"after, {len(ROOMS)} rooms")


if __name__ == "__main__":
    main()
