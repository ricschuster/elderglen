"""MK1 (note 136, Q4): should the Brimmer burrow rooms read rounded or square?

    python3 art-source/interiors/brimmer/mockup_mk1.py

Mock-up only, no shape pass. The southern band of `burrow-young.json` (two bedrooms and the
living room, map rows 7 to 16) drawn with its top walls grown to 3 rows, three ways:
A rounded (barrel vault face, ribs, rim corners rounded about one tile), B half round (the
vault and ribs, square rim corners), C square (straight face, upright posts, square rim
corners, as the human cottage set). Same limewash plaster, oak, quarry tile floor, palette and
furniture in all three. The rim is the human set's rule (`seed.rim_colour` from the distance to
the room), so only the room shape differs. Writes art-source/build/review/mk1-burrow-shape.png.
Layout cues were taken from the owner's saved Stardew home references (a wide beveled rim, a
wall face in two bands with a lower wainscot, furniture packed on the walls); nothing copied.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402
import seed  # noqa: E402
from seed import px, TS, I, L, H, O, VOID  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "mk1-burrow-shape.png")
GW, GH = 30, 13  # grid cells: 1 void col each side, void row, 3 top wall rows, 7 floor rows
FLOOR_Y = 4 * TS  # px y where the floor starts
TOP_Y = TS  # px y of the top of the top wall
ROOMS = [(2, 7), (9, 20), (22, 27)]  # floor column spans [x0, x1) in grid cells
PASS = [(8, 6, 1, 2), (21, 6, 1, 2)]  # x, y, w, h cells: doors through the thick walls
EXIT = (14, 11, 2, 1)  # the south exit
R_ROUND = 16
DROP = 18


def R(ramp, s):
    return I(ramp, s)


def drop_at(x, room, vault):
    if not vault:
        return 0
    xl, xr = room[0] * TS, room[1] * TS
    t = abs((x + 0.5 - (xl + xr) / 2) / ((xr - xl) / 2))
    return int(round(DROP * min(t, 1.0) ** 2))


def disk_open(mask, r):
    outside = seed.distance(~mask, r)
    eroded = outside > r
    return seed.distance(eroded, r) <= r


def build(vault, round_corners, posts):
    rng = np.random.default_rng(21)
    h, w = GH * TS, GW * TS
    yy, xx = np.mgrid[0:h, 0:w]
    inside = np.zeros((h, w), bool)
    top = np.full(w, TOP_Y)
    roomof = np.full(w, -1)
    rooms_mask = np.zeros((h, w), bool)
    for ri, rm in enumerate(ROOMS):
        for x in range(rm[0] * TS, rm[1] * TS):
            top[x] = TOP_Y + drop_at(x, rm, vault)
            roomof[x] = ri
            col = (yy[:, x] >= top[x] + 7) & (yy[:, x] < 11 * TS)
            rooms_mask[:, x] = col
    if round_corners:
        rooms_mask = disk_open(rooms_mask, R_ROUND)
    inside |= rooms_mask
    passm = np.zeros((h, w), bool)
    for (cx, cy, cw, ch) in PASS + [EXIT]:
        passm[cy * TS:(cy + ch) * TS, cx * TS:(cx + cw) * TS] = True
    inside |= passm
    out = np.full((h, w), VOID, np.uint8)
    # floor: quarry tile 16 px, a few hundredths of wear
    for ty in range(4, 12):
        for tx in range(GW):
            cell = np.s_[ty * TS:(ty + 1) * TS, tx * TS:(tx + 1) * TS]
            hsh = (tx * 73856093 ^ ty * 19349663) & 0xFFFF
            base = R("roof", 3 if hsh % 3 else 4)
            t = np.full((TS, TS), base, np.uint8)
            t[0, :] = R("roof", 4 if base == R("roof", 3) else 5)
            t[:, 0] = t[0, 0]
            t[15, :] = R("roof", 2)
            t[:, 15] = R("roof", 2)
            r2 = np.random.default_rng(hsh)
            for _ in range(5):
                a, b = int(r2.integers(2, 13)), int(r2.integers(2, 13))
                t[b, a] = R("roof", 2) if r2.random() < 0.5 else R("roof", 5)
            out[cell] = t
    floorpx = inside & (yy >= FLOOR_Y)
    out[~floorpx] = VOID
    # the face: limewash plaster, oak plate under the cap, ribs, oak wainscot foot
    n = 260
    lumps = [(int(rng.integers(0, w)), int(rng.integers(TOP_Y, FLOOR_Y)), int(rng.integers(2, 4)))
             for _ in range(n)]
    face = inside & (yy < FLOOR_Y)
    out[face] = L(5)
    for (lx, ly, lw) in lumps:
        for dx in range(lw):
            if 0 <= lx + dx < w and face[ly, lx + dx]:
                out[ly, lx + dx] = L(4)
        if face[ly - 1, lx] and ly - 1 >= 0:
            out[ly - 1, lx] = L(6)
    for (y, x) in zip(*np.nonzero(face)):
        d = y - top[x]
        if d < 7:
            continue
        if d < 7 + 5:
            out[y, x] = [H(5), H(4), H(4), H(3), O][d - 7]
        elif d < 15:
            out[y, x] = [L(2), L(3), L(4)][d - 12]
        elif vault and d in (28, 29, 30) and y < FLOOR_Y - 14:
            out[y, x] = [H(5), H(4), O][d - 28]
        if y >= FLOOR_Y - 14:  # the oak wainscot
            k = y - (FLOOR_Y - 14)
            if k == 0:
                out[y, x] = H(5)
            elif k == 1:
                out[y, x] = O
            else:
                out[y, x] = H(4) if (x % 12) < 11 else H(2)
                if k == 13:
                    out[y, x] = H(2)
    if posts:
        for ri, rm in enumerate(ROOMS):
            xs = [rm[0] * TS + 2, rm[1] * TS - 8]
            if rm[1] - rm[0] > 8:
                xs += [rm[0] * TS + (rm[1] - rm[0]) * TS // 3 - 2, rm[0] * TS + (rm[1] - rm[0]) * TS * 2 // 3 - 2]
            for px0 in xs:
                for x in range(px0, px0 + 6):
                    for y in range(TOP_Y + 7 + 5, FLOOR_Y):
                        if not face[y, x]:
                            continue
                        c = px0
                        out[y, x] = H(5) if x == c else O if x == c + 5 else H(3) if x == c + 4 else H(4)
    # contact shade on the floor next to anything that is not floor
    near = seed.distance(~floorpx, 2)
    for (y, x) in zip(*np.nonzero(floorpx & (near <= 2))):
        out[y, x] = seed.step_down(out[y, x])
    # passages: dim floor, the south exit an oak sill and the dark
    for (cx, cy, cw, ch) in PASS:
        for y in range(cy * TS, (cy + ch) * TS):
            for x in range(cx * TS, (cx + cw) * TS):
                out[y, x] = seed.step_down(R("roof", 3 if (x // 8 + y // 8) % 2 else 2))
    cx, cy, cw, ch = EXIT
    out[cy * TS:(cy + ch) * TS, cx * TS:(cx + cw) * TS] = R("roof", 1)
    out[cy * TS + 10:cy * TS + 13, cx * TS:(cx + cw) * TS] = H(4)
    out[cy * TS + 13:(cy + ch) * TS, cx * TS:(cx + cw) * TS] = O
    # the rim: the human rule, distance from the room
    d = seed.distance(inside, seed.R + 1)
    rim = ~inside & (d <= seed.R + 0.4)
    for (y, x) in zip(*np.nonzero(rim)):
        out[y, x] = seed.rim_colour(d[y, x])
    return out, top


FURN = {  # grid cells x, y (row of the footprint's top), the map's own 5 and 9 footprints
    "quilt-bed": [(3 + 1, 13 - 5), (22 + 1, 13 - 5)],
    "burrow-hearth": [(13 + 1, 9 - 5)],
    "burrow-rug": [(11 + 1, 12 - 5)],
    "round-burrow-table": [(12 + 1, 12 - 5)],
    "burrow-chair": [(10 + 1, 13 - 5), (14 + 1, 13 - 5)],
    "burrow-plant": [(2 + 1, 10 - 5), (26 + 1, 10 - 5), (9 + 1, 9 - 5)],
    "armchair": [(17 + 1, 11 - 5)],
}
WALL = {"round-window": [(17 + 1), (10 + 1 + 6)], "brimmer-wall-lamp": [(10 + 1)]}


def compose(base, pal, fdefs):
    out = Image.fromarray(px.to_rgba(base, pal), "RGBA")
    stand = []
    for fid, xs in WALL.items():
        im = kf.pic("brimmer", fid, pal)
        for gx in xs[:2] if fid == "round-window" else xs:
            y = FLOOR_Y - im.height - (4 if fid != "round-window" else 6)
            out.alpha_composite(im, (gx * TS, y))
    for fid, spots in FURN.items():
        f = fdefs[fid]
        im = kf.pic("brimmer", fid, pal)
        fw, fh = f.get("size", [1, 1])
        for (gx, gy) in spots:
            if f.get("rug"):
                out.alpha_composite(im, (gx * TS, gy * TS))
            else:
                cx = (gx + fw / 2) * TS
                stand.append((im, round(cx - im.width / 2), (gy + fh) * TS, True))
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    stand.append((human, 10 * TS, 9 * TS - 2, False))
    stand.append((brim, 17 * TS, 10 * TS - 2, False))
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    return out


def main():
    pal = px.variant_palette("home")
    fdefs = kf.defs()
    variants = [("A  Rounded: barrel vault face, ribs, rim corners rounded (about 1 tile)", True, True, False),
                ("B  Half round: vault face and ribs, square rim corners", True, False, False),
                ("C  Square (Stardew): straight face, upright posts, square rim corners", False, False, True)]
    Z = 3
    panels = []
    for (_, vault, rc, posts) in variants:
        base, _ = build(vault, rc, posts)
        panels.append(compose(base, pal, fdefs))
    pw, ph = panels[0].width * Z, panels[0].height * Z
    out_pic = Image.open(os.path.join(ROOT, "art-source", "objects", "burrow-young.png")).convert("RGBA")
    out_pic = out_pic.resize((out_pic.width * 2, out_pic.height * 2), Image.NEAREST)
    pad, lab = 16, 18
    W = pad + pw + pad + out_pic.width + pad
    H_ = pad + 3 * (lab + ph + pad)
    canvas = Image.new("RGBA", (W, H_), (50, 46, 44, 255))
    d = ImageDraw.Draw(canvas)
    for i, ((name, *_), p) in enumerate(zip(variants, panels)):
        y = pad + i * (lab + ph + pad)
        d.text((pad, y), name + " (3x)", fill=(235, 225, 205, 255))
        canvas.alpha_composite(p.resize((pw, ph), Image.NEAREST), (pad, y + lab))
    ox = pad + pw + pad
    d.text((ox, pad), "outside (2x)", fill=(235, 225, 205, 255))
    bg = Image.new("RGBA", out_pic.size, (86, 112, 70, 255))
    bg.alpha_composite(out_pic)
    canvas.alpha_composite(bg, (ox, pad + lab))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    canvas.save(OUT)
    print(f"mk1 {os.path.relpath(OUT, ROOT)} {W}x{H_}")


if __name__ == "__main__":
    main()
