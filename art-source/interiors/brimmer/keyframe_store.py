"""V1 (note 136): the general store key frame in the Brimmer set.

    python3 art-source/interiors/brimmer/keyframe_store.py

Draws the whole `src/content/maps/general-store.json` (31 by 34, 3 row top walls since V0) at
3x in the Brimmer set (`seed.py` PNGs, `render` for the rim, vault and rounded corners), with
the built-ins on the `fixtures` layer's blocks, household furniture from the Brimmer core set,
the human furniture corner (stand and human core pieces), the private rooms in a covering
each, and a human and a Brimmer standing in the shop on the game's ground shadow. The raw set
sheet at 4x on the right. Writes `art-source/build/review/v1-keyframe-store.png`.

Which look a room takes is the ROOMS table (rectangles of floor, inclusive): the shop rooms
timber, the household rooms burrow (owner ruling 1). Floor cells in no room are passages and
take the look in PASSAGES. Coverings follow ruling 2: the parents' and the child's rooms.
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402  (brings the human seed in as `seed`)
import review_shadow as rs  # noqa: E402

_spec = importlib.util.spec_from_file_location("bseed", os.path.join(HERE, "seed.py"))
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)
px, TS = bs.px, bs.TS

MAP = os.path.join(ROOT, "src", "content", "maps", "general-store.json")
COV = os.path.join(ROOT, "art-source", "interiors", "coverings")
OUT = os.path.join(ROOT, "art-source", "build", "review", "v1-keyframe-store.png")
Z = 3

# name, floor rect x0, y0, x1, y1 (inclusive, map tiles), look, covering (wallpaper, floor)
ROOMS = [
    ("shop", (3, 19, 18, 29), "t", None),
    ("shop bay", (19, 24, 22, 29), "t", None),
    ("living room", (10, 11, 22, 15), "b", None),
    ("kitchen", (24, 10, 29, 15), "b", None),
    # Odette and Dorrie: tidy, keeps the books, bakes at night: a calm cream sprig paper and a
    # woven rush floor, homely and neat
    ("parents' bedroom", (3, 7, 8, 15), "b", ("wallpaper-sprig", "floor-rush")),
    # Fitch: sweet toothed, magpie minded, plays on the green: yellow daisies and a chequered
    # game board floor
    ("child's room", (13, 3, 19, 7), "b", ("wallpaper-daisy", "floor-checker")),
]
# floor cells in no room: rect, look, special cells
PASSAGES = [
    ((9, 30, 10, 31), "t"),  # the door notch
    ((9, 32, 9, 32), "t"),  # the exit
    ((15, 16, 16, 18), "t"),  # shop to living room; the step where it meets the burrow
    ((9, 12, 9, 13), "b"),  # the parents' gate
    ((15, 8, 16, 10), "b"),  # the child's gate
    ((23, 13, 23, 14), "b"),  # living room to kitchen
]
STEP = {(15, 16), (16, 16)}

# face strips by column (others plain, alternating); the burrow window only where the mound
# shows one (the outside has two round windows, west and east): the kitchen's is a strip, the
# parents' a `round-window` piece, as their wall is papered
T_STRIPS = {10: "post", 14: "post", 17: "window", 18: "patch", 20: "window", 21: "window"}
B_STRIPS = {26: "window", 11: "patch", 21: "patch"}

# built-ins on the fixtures blocks: picture, tile x, foot row (the cell row the foot stands on)
BUILT = [("shelf-0", 4, 19), ("shelf-2", 5, 19), ("shelf-1", 6, 19), ("shelf-3", 7, 19),
         ("shelf-2", 8, 19), ("shelf-0", 9, 19), ("shelf-3", 11, 19), ("shelf-1", 12, 19),
         ("shelf-2", 13, 19),
         ("counter-left", 4, 21), ("counter-mid", 5, 21), ("counter-mid-b", 6, 21),
         ("counter-scales", 7, 21), ("counter-mid", 8, 21), ("counter-right", 9, 21),
         ("bin-0", 3, 23), ("bin-1", 3, 24), ("bin-2", 3, 25), ("bin-0", 3, 26), ("bin-2", 3, 27),
         ("bin-1", 3, 28),
         ("island-left", 7, 26), ("island-mid", 8, 26), ("island-mid-b", 9, 26),
         ("island-mid", 10, 26), ("island-mid-b", 11, 26), ("island-right", 12, 26),
         ("display", 20, 24), ("display", 21, 27), ("crates", 17, 29),
         ("stand-human", 6, 29),
         ("kcounter", 25, 10), ("ksink", 26, 10), ("kcounter", 27, 10), ("krange", 28, 10),
         ("klarder", 29, 10),
         ("child-bed", 13, 4), ("crates", 18, 7)]
# furniture: style, id, tile x, top row of the footprint (the block's top row)
FURN = [("brimmer", "quilt-bed", 5, 7),  # the stretched 6..7 x 7..10 block: the real bed at its top
        ("brimmer", "favour-shelf", 3, 7), ("brimmer", "burrow-rug", 4, 13),
        ("brimmer", "burrow-plant", 8, 14), ("brimmer", "hat-peg-lamp", 3, 10),
        ("brimmer", "favour-shelf", 16, 3), ("brimmer", "burrow-rug@1", 15, 5),
        ("brimmer", "burrow-chair", 18, 4),
        ("brimmer", "burrow-hearth", 18.5, 11), ("brimmer", "armchair", 13, 13),
        ("brimmer", "armchair", 14, 13), ("brimmer", "burrow-plant", 12, 13),
        ("brimmer", "hat-peg-lamp", 15, 13), ("brimmer", "braided-rug", 12, 13),
        ("brimmer", "round-table", 19.5, 14), ("brimmer", "burrow-chair", 18, 14),
        ("brimmer", "burrow-chair", 22, 14), ("brimmer", "burrow-plant", 10, 11),
        ("brimmer", "round-burrow-table", 26.5, 13), ("brimmer", "burrow-chair", 25, 13),
        ("brimmer", "burrow-chair", 29, 13),
        # the human corner (note 132 S3): the stand above, its pieces beside it
        ("human", "oak-shelf", 3, 29), ("human", "pottery-plant", 5, 29),
        ("human", "rag-rug", 4, 27)]
# wall pieces: style, id, tile x, face bottom row, lift px
WALLP = [("brimmer", "round-window", 4, 6, 10), ("brimmer", "ledger-painting", 12, 10, 12),
         ("brimmer", "brimmer-wall-lamp", 17, 10, 10), ("brimmer", "brimmer-wall-lamp", 22, 10, 10),
         ("brimmer", "brimmer-wall-lamp", 24, 9, 10)]
WEIGHTS = ("a", "b", "c", "a", "b", "c", "d")


def load():
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {la["name"]: la for la in m["layers"]}
    g = np.array(lay["ground"]["data"]).reshape(h, w)
    return g, w, h


def room_of(x, y):
    for r in ROOMS:
        x0, y0, x1, y1 = r[1]
        if x0 <= x <= x1 and y0 <= y <= y1:
            return r
    return None


def passage_of(x, y):
    for rect, look in PASSAGES:
        if rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]:
            return look
    raise ValueError(f"floor cell {x},{y} in no room and no passage")


def shell(g, w, h, tiles):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] == 7 else "F" for x in range(w))
            for y in range(h)]
    cov = {}
    for r in ROOMS:
        if r[3]:
            for n in r[3]:
                cov[n] = px.read_indexed(os.path.join(COV, n + ".png"))

    def info(x, y):
        r = room_of(x, y)
        if r:
            return r[2], (r[1][0], r[1][2]), None
        look = passage_of(x, y)
        special = "door" if (x, y) == (9, 32) else "step" if (x, y) in STEP else None
        return look, None, special

    def face_at(x, y):
        fy = y + 1
        while grid[fy][x] == "W":
            fy += 1
        look = info(x, fy)[0]
        if look == "t":
            return "tface-" + T_STRIPS.get(x, "plain-0" if x % 2 else "plain-1")
        return "bface-" + B_STRIPS.get(x, "plain-0" if x % 2 else "plain-1")

    def floor_at(x, y):
        r = room_of(x, y)
        if r and r[3]:
            b = cov[r[3][1]]
        else:
            look = r[2] if r else passage_of(x, y)
            bx, by = x // 3, y // 3
            hh = (bx * 73856093 ^ by * 19349663 ^ (bx * by * 83492791)) & 0xFFFF
            b = tiles[("quarry-" if look == "b" else "plank-") + WEIGHTS[hh % len(WEIGHTS)]]
        return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]

    def wallpaper_at(x, fy):
        r = room_of(x, fy)
        return cov[r[3][0]] if r and r[3] else None

    return bs.render(grid, info, face_at, floor_at, tiles, wallpaper_at)


def compose(base, tiles, pal, fdefs):
    out = Image.fromarray(px.to_rgba(base, pal), "RGBA")
    stand = []
    for name, tx, row in BUILT:
        im = Image.fromarray(px.to_rgba(tiles[name], pal), "RGBA")
        stand.append((im, tx * TS, (row + 1) * TS, True))
    for style, fid, tx, ty in FURN:
        fid, _, var = fid.partition("@")  # "id@1": the turned variant file, one rug not three
        f = fdefs[fid]
        im = kf.pic(style, fid, pal) if not var else Image.fromarray(
            px.to_rgba(px.read_indexed(os.path.join(kf.FURN, style, f"{fid}-{var}.png")), pal), "RGBA")
        fw, fh = f.get("size", [1, 1])
        if f.get("rug"):
            out.alpha_composite(im, (int(tx * TS), int(ty * TS)))
        else:
            cx = (tx + fw / 2) * TS
            stand.append((im, round(cx - im.width / 2), int((ty + fh) * TS), True))
    for style, fid, tx, row, lift in WALLP:
        im = kf.pic(style, fid, pal)
        out.alpha_composite(im, (tx * TS, (row + 1) * TS - im.height - lift))
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    stand.append((brim, 6 * TS, 21 * TS - 2, False))  # the keeper behind the counter
    stand.append((human, 7 * TS, 24 * TS - 2, False))  # a customer before it
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    return out


def main():
    pal = px.variant_palette("home")
    g, w, h = load()
    tiles = bs.load()
    base = shell(g, w, h, tiles)
    pic = compose(base, tiles, pal, kf.defs())
    sh = Image.fromarray(px.to_rgba(bs.sheet(tiles), pal), "RGBA")
    sh = sh.resize((sh.width * 4, sh.height * 4), Image.NEAREST)
    pw, ph = pic.width * Z, pic.height * Z
    pad, lab = 16, 18
    W = pad + pw + pad + sh.width + pad
    H_ = pad + lab + max(ph, sh.height) + pad
    canvas = Image.new("RGBA", (W, H_), (50, 46, 44, 255))
    d = ImageDraw.Draw(canvas)
    d.text((pad, pad), "General store in the Brimmer set: shop timber, household burrow (3x)",
           fill=(235, 225, 205, 255))
    canvas.alpha_composite(pic.resize((pw, ph), Image.NEAREST), (pad, pad + lab))
    sx = pad + pw + pad
    d.text((sx, pad), "Brimmer set, raw (4x)", fill=(235, 225, 205, 255))
    bg = Image.new("RGBA", sh.size, (122, 108, 94, 255))
    bg.alpha_composite(sh)
    canvas.alpha_composite(bg, (sx, pad + lab))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    canvas.save(OUT)
    print(f"keyframe {os.path.relpath(OUT, ROOT)} {W}x{H_}: {len(ROOMS)} rooms, {len(BUILT)} built-ins, "
          f"{len(FURN)} furniture, {len(WALLP)} wall pieces")


if __name__ == "__main__":
    main()
