"""V4a (note 136, V4): the healer key frame in the elf set.

    python3 art-source/interiors/elf/keyframe_healer.py

Draws the whole `src/content/maps/healer.json` (22 by 29, 3 row top walls since V0) at 3x in
the elf set (`seed.py` PNGs, `render` for the rims, the arches and the ribs), with the built-ins
on the `fixtures` layer's blocks, Aurelle's own rooms furnished from the elf core set (note
130), the elf furniture corner (the grown arch stand), and a human and a Brimmer standing in it
on the game's ground shadow. Writes `art-source/build/review/v4d2-healer-3x.png` and the raw set
at 8x as `v4d2-set-8x.png`.

One look for the whole building (ruling 1), so no room table: every floor cell takes the pale
boards. Reed mats lie on the ward's and the waiting room's rug cells (ruling 2); the living
area and the bedroom take the elf leaf rug.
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

_spec = importlib.util.spec_from_file_location("eseed", os.path.join(HERE, "seed.py"))
es = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(es)
px, TS = es.px, es.TS

MAP = os.path.join(ROOT, "src", "content", "maps", "healer.json")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
Z = 3
DOOR = {(5, 27)}

# face strips by column (others plain, alternating)
FACES = {1: "vine", 6: "patch", 10: "vine", 14: "patch", 18: "vine", 20: "vine"}

# built-ins on the fixtures blocks: picture, tile x, foot row (the cell row the foot stands on)
BUILT = [("kcounter", 1, 3), ("ksink", 2, 3), ("kcounter", 3, 3), ("kstove", 4, 3), ("kcounter", 5, 3),
         ("kcounter", 6, 3), ("klarder", 7, 3),
         ("herb-shelf-0", 9, 3), ("herb-shelf-1", 10, 3), ("herb-shelf-2", 11, 3),
         ("herb-rack", 11, 4), ("herb-rack", 11, 5), ("herb-rack", 11, 6),
         ("remedy-shelf-0", 2, 19), ("herb-shelf-1", 3, 19), ("remedy-shelf-1", 4, 19),
         ("linen-shelf", 5, 19), ("remedy-shelf-0", 6, 19), ("herb-shelf-2", 7, 19),
         ("counter-left", 3, 21), ("counter-mid", 4, 21), ("counter-mid-b", 5, 21), ("counter-right", 6, 21),
         ("plant-stand", 9, 22),
         ("linen-shelf", 12, 15), ("remedy-shelf-1", 13, 15), ("herb-shelf-0", 14, 15), ("herb-shelf-1", 15, 15),
         ("remedy-shelf-0", 16, 15), ("remedy-shelf-1", 17, 15), ("herb-shelf-2", 18, 15),
         ("remedy-shelf-0", 19, 15), ("linen-shelf", 20, 15),
         # the stretched 2 by 4 bed blocks take the bed at their top (as the Brimmer bed block)
         ("ward-bed", 13, 17), ("ward-bed-b", 19, 17), ("ward-bed-b", 13, 24), ("ward-bed", 19, 24),
         ("willow-screen", 17, 17), ("willow-screen", 17, 24),
         ("stand-elf", 3, 24)]
MATS = [("reed-mat", 15, 21), ("reed-runner", 4, 23)]
# furniture: style, id, tile x, top row of the footprint
FURN = [("elf", "curved-table", 1, 5), ("elf", "grown-chair", 3, 6),
        ("elf", "grown-bed", 13, 5), ("elf", "curved-shelf", 17, 5), ("elf", "leaf-rug", 15, 8),
        ("elf", "moonpetal-lamp", 15, 5), ("elf", "potted-fern", 18, 10),
        ("elf", "grown-hearth", 5.5, 10), ("elf", "window-bench", 3, 13), ("elf", "window-bench", 5, 13),
        ("elf", "leaf-rug", 4.5, 14), ("elf", "potted-fern", 2, 10), ("elf", "moonpetal-lamp", 9, 10),
        ("elf", "curved-table", 8, 12), ("elf", "living-vine", 10, 15),
        ("elf", "window-bench", 1, 24), ("elf", "window-bench", 8, 24),
        # the elf corner beside the stand (note 132 S3)
        ("elf", "potted-fern", 4, 24)]
# wall pieces: (style or None for the set), id, tile x, face bottom row, lift px
WALLP = [(None, "window", 9, 9, 6), (None, "window", 10, 9, 6), (None, "window", 16, 4, 6),
         (None, "window", 10, 18, 6), (None, "window", 1, 18, 6), (None, "window", 2, 2, 12),
         ("elf", "elf-wall-lamp", 12, 4, 8), ("elf", "elf-wall-lamp", 8, 9, 8),
         ("elf", "bark-painting", 18, 4, 8), ("elf", "woven-screen-window", 3, 9, 8)]
WEIGHTS = ("a", "b", "c", "a", "b", "c", "d")
# elf set variants of approved furniture drawn in this folder (V4d1: the warm stone hearth with a
# timber mantel; the approved `furniture/elf/grown-hearth-0.png` is left as it is)
SETVAR = {"grown-hearth": "hearth-healer"}


def load():
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {la["name"]: la for la in m["layers"]}
    g = np.array(lay["ground"]["data"]).reshape(h, w)
    return g, w, h


def shell(g, w, h, tiles):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] == 7 else "F" for x in range(w)) for y in range(h)]

    def face_at(x, y):
        return "face-" + FACES.get(x, "plain-0" if x % 2 else "plain-1")

    def floor_at(x, y):
        bx, by = x // 3, y // 3
        hh = (bx * 73856093 ^ by * 19349663 ^ (bx * by * 83492791)) & 0xFFFF
        b = tiles["board-" + WEIGHTS[hh % len(WEIGHTS)]]
        return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]

    shelves = {(tx, row) for name, tx, row in BUILT if "shelf" in name}

    def plain(fy, x0, n):  # a face run with tall shelves standing in front of it (V4d1 fix 5)
        return any((x, fy) in shelves for x in range(x0, x0 + n))

    return es.render(grid, face_at, floor_at, tiles, DOOR, plain)


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def pools(base):
    """V4d2 (review fix 9): a pale lit pool on the floor under each window by day, a flattened
    ellipse of floor pixels one ramp step lighter (cream or thatch ramps only, seams stay)."""
    base = base.copy()
    for style, fid, tx, row, lift in WALLP:
        if style is not None or fid != "window":
            continue
        cx, cy = (tx + 0.5) * TS, (row + 1) * TS + 5
        for y in range(int(cy) - 5, int(cy) + 6):
            for x in range(int(cx) - 11, int(cx) + 12):
                if not (0 <= y < base.shape[0] and 0 <= x < base.shape[1]):
                    continue
                r2 = ((x + 0.5 - cx) / 10.0) ** 2 + ((y + 0.5 - cy) / 4.5) ** 2
                if r2 > 1 or (r2 > 0.45 and (x + y) % 2):  # a dithered soft edge
                    continue
                i = base[y, x]
                if px.RAMP_OF[i] in ("cream", "thatch") and px.STEP_OF[i] >= 2:
                    base[y, x] = es.lit(i)
    return base


def compose(base, tiles, pal, fdefs, night=False):
    out = rgba(base if night else pools(base), pal)
    for name, tx, ty in MATS:
        out.alpha_composite(rgba(tiles[name], pal), (tx * TS, ty * TS))
    stand = []
    for name, tx, row in BUILT:
        im = rgba(tiles[name], pal)
        stand.append((im, tx * TS, (row + 1) * TS, True))
    for style, fid, tx, ty in FURN:
        f = fdefs[fid]
        im = rgba(px.read_indexed(os.path.join(HERE, SETVAR[fid] + ".png")), pal) if fid in SETVAR \
            else kf.pic(style, fid, pal)
        fw, fh = f.get("size") or [1, 1]
        if f.get("rug"):
            out.alpha_composite(im, (int(tx * TS), int(ty * TS)))
        else:
            cx = (tx + fw / 2) * TS
            stand.append((im, round(cx - im.width / 2), int((ty + fh) * TS), True))
    for style, fid, tx, row, lift in WALLP:
        im = rgba(tiles[fid + ("-night" if night else "")], pal) if style is None else kf.pic(style, fid, pal)
        out.alpha_composite(im, (tx * TS, (row + 1) * TS - im.height - lift))
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    stand.append((human, 4 * TS, 23 * TS - 2, False))  # a caller at the counter
    stand.append((brim, 15 * TS, 21 * TS - 2, False))  # a visitor in the ward aisle
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    return out


def main():
    pal = px.variant_palette("home")
    g, w, h = load()
    tiles = es.load()
    base = shell(g, w, h, tiles)
    pic = compose(base, tiles, pal, kf.defs())
    pw, ph = pic.width * Z, pic.height * Z
    pad, lab = 16, 18
    canvas = Image.new("RGBA", (pad + pw + pad, pad + lab + ph + pad), (50, 46, 44, 255))
    d = ImageDraw.Draw(canvas)
    d.text((pad, pad), "Healer in the elf set: one grown look, V4d2 (3x)", fill=(235, 225, 205, 255))
    canvas.alpha_composite(pic.resize((pw, ph), Image.NEAREST), (pad, pad + lab))
    os.makedirs(REVIEW, exist_ok=True)
    out = os.path.join(REVIEW, "v4d2-healer-3x.png")
    canvas.save(out)
    sh = rgba(es.sheet(tiles), pal)
    bg = Image.new("RGBA", sh.size, (122, 108, 94, 255))
    bg.alpha_composite(sh)
    bg.resize((sh.width * 8, sh.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v4d2-set-8x.png"))
    print(f"keyframe {os.path.relpath(out, ROOT)} {canvas.width}x{canvas.height}: {len(BUILT)} built-ins, "
          f"{len(FURN)} furniture, {len(WALLP)} wall pieces; set sheet {sh.width}x{sh.height} at 8x")


if __name__ == "__main__":
    main()
