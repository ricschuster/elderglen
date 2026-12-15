"""V5b1 (note 136, V5): the library key frame in the dwarf set.

    python3 art-source/interiors/dwarf/keyframe_library.py

Draws the whole `src/content/maps/library.json` (35 by 34, 3 row top walls) at 3x in the dwarf
set (`seed.py` PNGs, `render` for the rims and the pilasters), with the built-ins on the
`fixtures` layer's blocks, Dunmar's rooms furnished from the dwarf core set (note 130), the
dwarf furniture stand in the nook, brass lamps on the pilasters, and a human and a Brimmer on the
game's ground shadow. Writes `art-source/build/review/v5d1-library-3x.png` (day), a dusk variant
`v5d1-library-dusk-3x.png` (every pixel one ramp step down, the lamps and hearths lit, night
glass) and the raw set at 8x as `v5d1-set-8x.png`.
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
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

_spec = importlib.util.spec_from_file_location("dseed", os.path.join(HERE, "seed.py"))
ds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ds)
px, TS = ds.px, ds.TS

MAP = os.path.join(ROOT, "src", "content", "maps", "library.json")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
Z = 3
WALL, DOOR_GID = 7, 9
FACES = {3: "carved", 13: "carved", 24: "carved", 31: "carved", 9: "carved"}

HALLW = ["shelf-books-0", "shelf-scrolls", "shelf-books-1", "shelf-ledgers", "shelf-books-0", "shelf-books-1",
         "shelf-scrolls"]
STACKS = ["stack-books-0", "stack-ledgers", "stack-books-1", "stack-scrolls"]

# built-ins: picture, tile x, foot row (the cell row the foot stands on)
BUILT = []
for i, x in enumerate(list(range(6, 19)) + list(range(21, 26))):  # the hall's north wall
    BUILT.append((HALLW[(i * 3 + x) % len(HALLW)], x, 18))
for i, x in enumerate(list(range(8, 14)) + list(range(18, 24))):  # the two free standing blocks
    BUILT.append((STACKS[(i + x // 3) % len(STACKS)], x, 22))
for i, x in enumerate(range(8, 12)):
    BUILT.append((STACKS[(i + 2) % len(STACKS)], x, 26))
BUILT += [("counter-left", 18, 26), ("counter-mid", 19, 26), ("counter-mid-b", 20, 26), ("counter-mid", 21, 26),
          ("counter-right", 22, 26), ("display-case", 24, 25), ("reading-table", 8, 29),
          # the nook: a case run on the west side seen end on, a book chest, the stand
          ("shelf-side", 1, 22), ("shelf-side", 1, 23), ("shelf-side", 1, 24), ("shelf-side", 1, 25),
          ("low-shelf", 2, 25), ("low-shelf", 3, 25), ("low-shelf", 4, 25), ("stand-dwarf", 2, 24),
          # the flat: pantry, kitchen, bedroom shelves
          ("pantry-shelf-0", 7, 3), ("pantry-shelf-1", 8, 3), ("pantry-shelf-0", 9, 3), ("pantry-shelf-1", 10, 3),
          ("pantry-shelf-0", 11, 3), ("pantry-shelf-1", 7, 5), ("pantry-shelf-0", 8, 5),
          ("kcounter", 7, 9), ("ksink", 8, 9), ("kstove", 11, 9), ("kcounter", 12, 9), ("klarder", 13, 9),
          ("shelf-books-1", 32, 9), ("shelf-ledgers", 33, 9)]
HEARTHS = [("hearth", 3, 20), ("hearth-wide", 20, 10)]  # (picture, tile x, foot row)
RUGS = [("rug-hall", 14, 24), ("rug-room", 2, 23), ("rug-long", 18, 13), ("rug-room", 30, 12)]
# furniture from the dwarf core set: id, tile x, top row of the footprint
FURN = [("stone-chair", 1, 20), ("stone-chair", 2, 20), ("stone-chair", 7, 28.5), ("stone-chair", 12, 28.5),
        ("slab-table", 9.5, 11), ("stone-chair", 8.5, 11.5), ("stone-chair", 11.5, 11.5),
        ("stone-chair", 17, 12), ("stone-chair", 20, 12), ("cave-moss-plant", 16, 10), ("forge-lamp", 18.5, 12),
        ("stone-bed", 29, 9), ("forge-lamp", 28, 9), ("iron-shelf", 28, 13), ("cave-moss-plant", 33, 13)]
# wall pieces: (style or None for the set), id, tile x, face bottom row, lift px
WALLP = [(None, "window", 17, 9, 8), (None, "window", 25, 9, 8), (None, "window", 12, 8, 14),
         (None, "window", 28, 8, 8),
         ("dwarf", "rune-painting", 23, 9, 8), ("dwarf", "dwarf-wall-lamp", 31, 8, 8),
         ("dwarf", "rune-painting", 1, 19, 10)]
FLAGS = ("a", "b", "c", "a", "b", "d")


def load():
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {la["name"]: la for la in m["layers"]}
    g = np.array(lay["ground"]["data"]).reshape(h, w)
    return g, w, h


def shell(g, w, h, tiles):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] == WALL else "F" for x in range(w)) for y in range(h)]
    door = {(x, y) for y in range(h) for x in range(w) if g[y, x] == DOOR_GID}

    def face_at(x, y):
        return "face-" + FACES.get(x, "plain-0" if x % 2 else "plain-1")

    def floor_at(x, y):
        bx, by = x // 3, y // 3
        hh = (bx * 73856093 ^ by * 19349663 ^ (bx * by * 83492791)) & 0xFFFF
        b = tiles["flag-" + FLAGS[hh % len(FLAGS)]]
        return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]

    return ds.render(grid, face_at, floor_at, tiles, door)


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def lamps(pils):
    """The pilaster lamps: one on every pilaster that stands inside a run (not the room corners),
    hung high above the wall cases. (px centre, face floor row)."""
    runs = {}
    for c, fy in pils:
        runs.setdefault(fy, []).append(c)
    out = []
    for c, fy in pils:
        cs = sorted(x for x in runs[fy])
        # inner pilasters only: skip a pilaster at a room corner (a run end)
        lo = max([x for x in cs if x < c], default=None)
        hi = min([x for x in cs if x > c], default=None)
        if lo is None or hi is None or c - lo > 6 * TS or hi - c > 6 * TS:
            continue
        out.append((c, fy))
    return out


# V5d1: interior set variants of approved furniture, used in this key frame only (the approved
# `furniture/dwarf/slab-table-0.png` is left as it is)
SETVAR = {"slab-table": "slab-table-library"}


def compose(base, tiles, pal, fdefs, pils, dusk=False):
    if dusk:
        base = np.vectorize(ds.step_down)(base).astype(np.uint8)
    out = rgba(base, pal)

    def dim(a):  # at dusk everything but the lit pictures steps one ramp step down
        return np.vectorize(ds.step_down)(a).astype(np.uint8) if dusk else a

    for name, tx, ty in RUGS:
        out.alpha_composite(rgba(dim(tiles[name]), pal), (tx * TS, ty * TS))
    for style, fid, tx, row, lift in WALLP:
        if style is None:
            im = rgba(tiles[fid + ("-night" if dusk else "")], pal)  # the night glass is already dark
        else:
            p = os.path.join(ROOT, "art-source", "furniture", style, fid + "-0" + ("-lit" if dusk else "") + ".png")
            if not os.path.exists(p):
                p = os.path.join(ROOT, "art-source", "furniture", style, fid + "-0.png")
            im = rgba(px.read_indexed(p), pal)
        out.alpha_composite(im, (tx * TS, (row + 1) * TS - im.height - lift))
    stand = []
    for name, tx, row in BUILT:
        stand.append((rgba(dim(tiles[name]), pal), tx * TS, (row + 1) * TS, True))
    for name, tx, row in HEARTHS:
        stand.append((rgba(tiles[name + ("-lit" if dusk else "")], pal), tx * TS, (row + 1) * TS, True))
    for fid, tx, ty in FURN:
        f = fdefs[fid]
        src = os.path.join(HERE, SETVAR[fid] + ".png") if fid in SETVAR else \
            os.path.join(ROOT, "art-source", "furniture", "dwarf", fid + "-0.png")
        im = rgba(dim(px.read_indexed(src)), pal)
        if dusk and fdefs[fid].get("light"):
            p = os.path.join(ROOT, "art-source", "furniture", "dwarf", fid + "-0-lit.png")
            if os.path.exists(p):
                im = rgba(px.read_indexed(p), pal)
        fw, fh = f.get("size") or [1, 1]
        cx = (tx + fw / 2) * TS
        stand.append((im, round(cx - im.width / 2), int((ty + fh) * TS), True))
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    stand.append((human, 19 * TS, 28 * TS - 2, False))  # a caller at the counter
    stand.append((brim, 15 * TS, 23 * TS - 2, False))  # a Brimmer reader in the hall aisle
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    for c, fy in lamps(pils):  # the brass lamps hang over the case tops, centred on the pilaster
        im = rgba(tiles["lamp-lit" if dusk else "lamp"], pal)
        out.alpha_composite(im, (c - 8, (fy - 3) * TS + 14))
    return out


def framed(pic, title):
    pw, ph = pic.width * Z, pic.height * Z
    pad, lab = 16, 18
    canvas = Image.new("RGBA", (pad + pw + pad, pad + lab + ph + pad), (50, 46, 44, 255))
    ImageDraw.Draw(canvas).text((pad, pad), title, fill=(235, 225, 205, 255))
    canvas.alpha_composite(pic.resize((pw, ph), Image.NEAREST), (pad, pad + lab))
    return canvas


def median_grey(pic, pal):
    a = np.asarray(pic).astype(float)
    void = np.array(pal[ds.VOID][:3], float)
    lit_ = (a[..., 3] > 0) & (np.abs(a[..., :3] - void).sum(-1) > 0)  # leave the void out
    g = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    return float(np.median(g[lit_])), float(np.percentile(g[lit_], 25)), float(np.percentile(g[lit_], 75))


def main():
    pal = px.variant_palette("home")
    g, w, h = load()
    tiles = ds.load()
    base, pils = shell(g, w, h, tiles)
    fdefs = kf.defs()
    day = compose(base, tiles, pal, fdefs, pils)
    dusk = compose(base, tiles, pal, fdefs, pils, dusk=True)
    os.makedirs(REVIEW, exist_ok=True)
    out = os.path.join(REVIEW, "v5d1-library-3x.png")
    framed(day, "Library in the dwarf set, V5d1 (3x)").save(out)
    framed(dusk, "Library at dusk: lamps and hearths lit, night glass, V5d1 (3x)").save(
        os.path.join(REVIEW, "v5d1-library-dusk-3x.png"))
    sh = rgba(ds.sheet(tiles), pal)
    bg = Image.new("RGBA", sh.size, (122, 108, 94, 255))
    bg.alpha_composite(sh)
    bg.resize((sh.width * 8, sh.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v5d1-set-8x.png"))
    med, q1, q3 = median_grey(day, pal)
    print(f"keyframe {os.path.relpath(out, ROOT)}: {len(BUILT)} built-ins, {len(FURN)} furniture, "
          f"{len(WALLP)} wall pieces, {len(lamps(pils))} pilaster lamps; median grey {med:.0f} "
          f"(quartiles {q1:.0f} to {q3:.0f})")


if __name__ == "__main__":
    main()
