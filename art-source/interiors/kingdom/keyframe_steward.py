"""V6f, V6g, V6i, V6j (note 136, V6 ruling 4): the Outpost steward's rooms key frame, a Brimmer home in stone.

    python3 art-source/interiors/kingdom/keyframe_steward.py

Draws the whole `src/content/maps/outpost-rooms.json` (19 by 21, 3 row top walls) at 3x: the kingdom
stone outer walls and worn flags (`seed.py` PNGs), Brimmer timber (sitting room) and plaster (bedroom)
faces on the inner partitions with a plaster pier where one meets the stone (`seed_steward.py`),
Brimmer plank and rush floors in the sitting room and bedroom, built-ins on the `fixtures` blocks
(Brimmer kitchen, pantry, hearth, the ledger desk), Brimmer core furniture, windows with night glass,
built-in lamps that light up at dusk (round dithered glow), and a human and a Brimmer on the game's
ground shadow. Writes `art-source/build/review/v6j-steward-3x.png`, `v6j-steward-dusk-3x.png` and
`v6j-set-8x.png` (not committed).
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
import keyframe_outpost as ko  # noqa: E402
import review_shadow as rs  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ks = ko.ks
bs = _load("bseed", os.path.join("..", "brimmer", "seed.py"))
st = _load("sseed", "seed_steward.py")
PARTS = ("part-cap-a", "part-cap-b", "part-cap-c", "part-sill", "part-leaf", "hang-stitch", "kcounter-open",
         "kcounter-latch", "face-pier-s", "mat-rush-steward")
px, TS = ks.px, ks.TS

MAP = os.path.join(ROOT, "src", "content", "maps", "outpost-rooms.json")
COV = os.path.join(ROOT, "art-source", "interiors", "coverings")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
Z = 3
WALL, DOOR_GID = 7, 9

# rooms (floor rects, inclusive tile cells) and what each takes
SIT = (1, 11, 10, 16)  # the sitting room: Brimmer timber panelling, plank floor
BED = (12, 11, 17, 16)  # Cuthbert's bedroom: Brimmer plaster, a rush mat floor (neat, plain, a reeve's)
WINDOWS = [3, 8, 14]  # north face columns with a window (kitchen, kitchen, pantry)
ARCH_X = {}  # the north wall keeps plain stone and windows; the arches stay on the post room


def inr(r, x, y):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


# built-ins: picture, tile x, foot row (the cell row the foot stands on)
BUILT = [("klarder", 1, 3), ("kcounter", 2, 3), ("ksink", 3, 3), ("kcounter-latch", 4, 3), ("krange", 5, 3),
         ("kcounter", 6, 3), ("kcounter", 7, 3), ("kcounter-open", 8, 3), ("kcounter", 9, 3), ("klarder", 10, 3),
         ("crock-shelf-a", 12, 3), ("pantry-shelf-0", 13, 3), ("bin-0", 14, 3), ("crock-shelf-b", 15, 3),
         ("pantry-shelf-1", 16, 3),
         ("sack-stack", 15, 6),
         ("bookcase-0", 1, 11), ("bookcase-1", 2, 11), ("bookcase-0", 3, 11),
         ("inglenook", 7, 11),
         ("ledger-desk", 2, 14),
         ("shelf-0", 13, 11), ("shelf-1", 14, 11)]
# furniture: style, id, tile x, top row of the footprint
FURN = [("brimmer", "round-table", 2, 5), ("brimmer", "burrow-chair", 1, 5), ("brimmer", "burrow-chair", 4, 5),
        ("brimmer", "burrow-chair", 3, 7), ("brimmer", "burrow-plant", 10, 4),
        ("brimmer", "burrow-chair", 2, 15), ("brimmer", "burrow-rug", 5, 15),
        ("brimmer", "armchair", 7, 14), ("brimmer", "hat-peg-lamp", 8, 14), ("brimmer", "armchair", 9, 14),
        ("brimmer", "burrow-plant", 10, 16),
        ("brimmer", "quilt-bed", 15, 11), ("brimmer", "braided-rug", 13, 14), ("brimmer", "favour-shelf", 13, 14),
        ("brimmer", "burrow-plant", 12, 16)]
FURN = [f for f in FURN if not (f[1] == "favour-shelf")]
# wall pieces: style, id, tile x, face bottom row, lift px
WALLP = [("kingdom", "window", 3, 2, 16), ("kingdom", "window", 8, 2, 16), ("kingdom", "window", 14, 2, 16),
         ("brimmer", "ledger-painting", 4, 10, 14), ("steward", "hang-stitch", 15.5, 10, 14),
         ("brimmer", "brimmer-wall-lamp", 6, 2, 14), ("brimmer", "brimmer-wall-lamp", 12, 2, 14),
         ("brimmer", "brimmer-wall-lamp", 9, 10, 14), ("brimmer", "brimmer-wall-lamp", 12, 10, 14)]


def load():
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {la["name"]: la for la in m["layers"]}
    return np.array(lay["ground"]["data"]).reshape(h, w), w, h


def tiles_all():
    t = dict(bs.load())
    t.update(ks.load())
    t.update(st.load())
    for n in PARTS:
        t[n] = px.read_indexed(os.path.join(HERE, n + ".png"))
    for n, _, _ in BUILT:  # Brimmer built-ins the set sheet does not list: read their PNGs as they are
        if n not in t:
            t[n] = px.read_indexed(os.path.join(ROOT, "art-source", "interiors", "brimmer", n + ".png"))
    return t


# hand placed wear on the flags and soot by the oven (bitmaps at explicit pixel x, y, flag tones only)
WEAR = [("p", 84, 276), ("q", 92, 290), ("p", 86, 262), ("q", 80, 298), ("p", 90, 304), ("q", 84, 250),  # passage south
        ("p", 86, 154), ("q", 92, 142), ("p", 84, 128), ("q", 90, 102), ("p", 82, 88),  # the kitchen door
        ("s", 72, 70), ("t", 84, 76), ("p", 88, 72), ("t", 100, 70), ("s", 78, 82)]  # the range front
SOOT = [(83, 66), (84, 66), (85, 67), (90, 67), (91, 66), (87, 69), (94, 68), (82, 70), (95, 71)]


def wear(base):
    for name, x0, y0 in WEAR:
        for dy, row in enumerate(ko.BLOTS[name]):
            for dx, c in enumerate(row):
                y, x = y0 + dy, x0 + dx
                if c == "x" and base[y, x] in (ko.K3, ko.K4):
                    base[y, x] = ko.CR2
    for x, y in SOOT:
        if base[y, x] in (ko.K3, ko.K4):
            base[y, x] = ko.K2


# V6j hand placed marks (explicit pixels, one ramp step; walls, oak, plaster and flags only, never the figures)
CHIPS = [(24, 20), (25, 20), (25, 21), (60, 28), (61, 28), (60, 29), (118, 18), (119, 19), (118, 19), (150, 30),
         (151, 30), (151, 31), (172, 24), (173, 24), (211, 27), (212, 27), (212, 28), (232, 21), (233, 22),
         (258, 30), (259, 30), (276, 19), (277, 20), (277, 19)]  # dark chips in the north stone
SPALL = [(23, 20), (24, 19), (59, 27), (117, 18), (149, 29), (171, 23), (210, 26), (231, 20), (257, 29), (275, 18)]
SOOT_UP = [(87, 23), (88, 22), (87, 21), (87, 19), (88, 18), (86, 17), (87, 16),  # above the range
           (133, 154), (133, 152), (134, 150), (133, 148), (133, 146), (132, 143),  # above the hearth
           (146, 154), (147, 153), (146, 151), (147, 149), (146, 147)]
RING = [(54, 69), (55, 68), (56, 68), (57, 68), (58, 69), (58, 70), (57, 71), (56, 71), (55, 71), (54, 70),
        (60, 73), (53, 72)]  # a water ring and two drips on the flags by the basin
PLASTER = [(200, 140), (201, 141), (232, 150), (233, 150), (219, 146), (260, 144), (261, 144), (261, 145),
           (214, 172), (216, 173), (219, 172), (222, 173)]  # chips and a scuff at the foot of the bedroom plaster
OAK_PATH = [(124, 214), (127, 215), (131, 213), (135, 215), (139, 214), (143, 216), (148, 214), (152, 215),
            (156, 213), (160, 215), (60, 189), (61, 190), (62, 190), (44, 232), (46, 233), (50, 232)]  # scuffs
RAMPS = ((65, 69), (70, 74), (175, 179))


def _ramp(v):
    for lo, hi in RAMPS:
        if lo <= v <= hi:
            return lo, hi
    return None


def marks(base):
    def step(pts_, d, n=1):
        for x, y in pts_:
            r = _ramp(int(base[y, x]))
            if r:
                base[y, x] = min(max(int(base[y, x]) + d * n, r[0]), r[1])
    step(CHIPS, -1)
    step(SPALL, 1)
    step(SOOT_UP, -1, 2)
    step(RING, -1)
    step(PLASTER, -1)
    step(OAK_PATH, 1)


def shell(g, w, h, tiles):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] == WALL else "F" for x in range(w)) for y in range(h)]
    cov = tiles["mat-rush-steward"]

    def face_at(x, y):
        fy = y + 1
        while grid[fy][x] == "W":
            fy += 1
        if fy == 3:  # the stone north wall of the kitchen and pantry
            if x in WINDOWS:
                return "face-window"
            return "face-plain-%d" % ((x * 5) % 3)
        if x == 11:  # where the plaster pier meets the north wall; below, the pier in the Brimmer wall
            return "face-pier" if fy == 3 else "face-pier-s"
        if fy == 11 and inr(SIT, x, 11):
            return "tface-post" if x in (4, 7, 10) else "tface-plain-%d" % (x % 2)
        if fy == 11 and inr(BED, x, 11):
            return "bface-patch" if x == 16 else "bface-plain-%d" % (x % 2)
        return "face-plain-%d" % ((x * 5 + y // 4) % 3)

    def floor_at(x, y):
        if inr(SIT, x, y):
            hh = (x // 3 * 73856093 ^ y // 3 * 19349663) & 0xFFFF
            b = tiles["plank-" + "abcd"[hh % 4]]
            x = x + (y // 3) * 2 + hh % 3  # stagger the seams and nail pairs from block to block
        elif inr(BED, x, y):
            b = cov
        elif x == 11 and y in (13, 14):  # the doorway: plank floor on the sitting side, rush on the bedroom side
            pl, rs_ = tiles["plank-a"], cov
            return np.concatenate([pl[(y % 3) * TS:(y % 3 + 1) * TS, 0:8], rs_[(y % 3) * TS:(y % 3 + 1) * TS, 8:16]], 1)
        else:
            by = y // 3
            xx = x + by % 3
            b = tiles["flag-" + "abcd"[ko.pick(xx // 3, by)]]
            x = xx
        return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]

    door = {(5, 19)}
    out, pils = ks.render(grid, face_at, floor_at, tiles, door)
    # the partition at column 11 (note 136, V6g): hand drawn oak caps with post joints, a doorway sill
    # and a low gate leaf (the bedroom is gated, note 86); the wall rows 8 to 10 keep the plaster pier face
    def paste(y, x, pic, solid=True):
        hh, ww = pic.shape
        reg = out[y:y + hh, x:x + ww]
        m = np.ones(pic.shape, bool) if solid else pic != 0
        reg[m] = pic[m]

    for y, k in ((6, "b"), (7, "a"), (11, "c"), (12, "a"), (15, "a"), (16, "b")):
        paste(y * TS, 11 * TS, tiles["part-cap-" + k])
    paste(TS, 11 * TS, tiles["face-pier"])  # the north pier: plaster meeting the stone wall (rows 1 to 3)
    out[8 * TS:8 * TS + 7, 11 * TS:12 * TS] = out[8 * TS:8 * TS + 7, 12 * TS:13 * TS]  # the wall top as its neighbour
    paste(8 * TS + 7, 11 * TS, tiles["face-pier-s"][7:])  # the pier's plaster face in the wall rows 8 to 10
    paste(13 * TS, 11 * TS, tiles["part-sill"], solid=False)
    paste(13 * TS, 11 * TS + 6, tiles["part-leaf"], solid=False)  # half open in the doorway, hinged on the north post
    out[0:TS, 11 * TS:12 * TS] = out[0:TS, 10 * TS:11 * TS]  # the wall top over the pier: no hole
    for y in range(17, h):  # the south passage flags: one step darker, to match the room flags
        for x in range(w):
            if grid[y][x] == "F":
                c = out[y * TS:(y + 1) * TS, x * TS:(x + 1) * TS]
                src = c.copy()  # one step down on the whole ramp, joints included, so the joints stay irregular
                for v in (ko.K2, ko.K3, ko.K4):
                    c[src == v] = v - 1
    wear(out)
    marks(out)
    return out, pils


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def fpic(style, stem, pal, dim=None):
    """A furniture picture by file stem, from the Brimmer core set (or the human set for keepsakes)."""
    p = os.path.join(kf.FURN, style, stem + ".png")
    a = px.read_indexed(p)
    return rgba(dim(a) if dim else a, pal)


def darken(out, pal, f):
    """The unlit room at dusk: every pixel scaled by f, snapped to the palette (the void stays)."""
    a = np.asarray(out).copy()
    colours = np.array([c[:3] for c in pal], float)
    void = np.array(pal[ks.VOID][:3], float)
    m = (a[..., 3] > 0) & (np.abs(a[..., :3].astype(float) - void).sum(-1) > 0)
    mix = a[..., :3][m].astype(float) * f
    idx = np.abs(mix[:, None, :] - colours[None]).sum(-1).argmin(1)
    a[..., :3][m] = colours[idx].astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


def wash(out, pal, centres, floor):
    """V6j: a smooth round pool like the Outpost's: solid warm tint steps inside, an ordered dither only in
    a thin outer band. Only on `floor` pixels (the bare floor and wall base), never over furniture."""
    a = np.asarray(out).copy()
    colours = np.array([c[:3] for c in pal], float)
    warm = np.array((238, 196, 104), float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    thr = ko.BAYER[yy % 8, xx % 8]
    for cx, cy, rad in centres:
        d = np.hypot(xx - cx, (yy - cy - 4) * 1.1) / rad
        band = np.clip((1 - d) / 0.22, 0, 1)  # 1 inside, falling to 0 over the outer fifth
        m = floor & (d < 1) & ((d < 0.78) | (band * 0.9 > thr))
        t = np.where(d < 0.42, 0.5, np.where(d < 0.78, 0.34, 0.2))[m][:, None]
        mix = a[..., :3][m].astype(float) * (1 - t) + warm * t
        idx = np.abs(mix[:, None, :] - colours[None]).sum(-1).argmin(1)
        a[..., :3][m] = colours[idx].astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


def compose(base, tiles, pal, fdefs, dusk=False):
    def dim(a):  # at dusk everything but the lit pictures and the people steps one ramp step down
        return np.vectorize(ks.step_down)(a).astype(np.uint8) if dusk else a

    out = rgba(dim(base), pal)
    out.alpha_composite(rgba(dim(tiles["doorway"]), pal), (5 * TS, 19 * TS))
    floor_layer = np.asarray(out).copy()
    stand, glow = [], []
    for name, tx, row in BUILT:
        stand.append((rgba(dim(tiles[name]), pal), tx * TS, (row + 1) * TS, True))
    for style, fid, tx, ty in FURN:
        f = fdefs[fid]
        fw, fh = f.get("size", [1, 1])
        on = dusk and f.get("light")
        im = fpic(style, fid + ("-0-lit" if on else "-0"), pal, None if on else dim)
        if f.get("rug"):
            out.alpha_composite(im, (int(tx * TS), int(ty * TS)))
        else:
            x = round((tx + fw / 2) * TS - im.width / 2)
            stand.append((im, x, int((ty + fh) * TS), True))
            if on:
                glow.append((x + im.width / 2, (ty + fh) * TS - im.height + 10, 32))
    for style, fid, tx, row, lift in WALLP:
        if style == "steward":
            im = rgba(dim(tiles[fid]), pal)
        elif style == "kingdom":
            im = rgba(tiles[fid + ("-night" if dusk else "")], pal)
        elif "window" in fid:
            im = fpic(style, fid + ("-0-night" if dusk else "-0") if not fid.endswith("-0") else
                      fid + ("-night" if dusk else ""), pal)
        else:
            on = dusk and fid == "brimmer-wall-lamp"
            im = fpic(style, fid + ("-0-lit" if on else "-0"), pal, None if on else dim)
            if on:
                glow.append((tx * TS + 8, (row + 1) * TS - im.height - lift + 12, 26))
        out.alpha_composite(im, (int(tx * TS), (row + 1) * TS - im.height - lift))
    human = kf.person("human-m", ["hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-side-part-front"])
    brim = ko.sage_coat(pal)
    stand.append((human, 5 * TS + 8, 13 * TS - 2, False))  # a caller in the sitting room
    stand.append((brim, 5 * TS + 8, 6 * TS - 2, False))  # Cuthbert in the kitchen
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        if dusk:  # the floor is darker at dusk, so the shadow goes down with it (a second pass of the same oval)
            rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    if dusk:
        cur = np.asarray(out)
        floor = (cur == floor_layer).all(-1) & (cur[..., 3] > 0)
        void = np.array(pal[ks.VOID][:3])
        floor &= (np.abs(cur[..., :3].astype(int) - void).sum(-1) > 0)
        darken(out, pal, 0.85)
        wash(out, pal, glow, floor)
        for style, fid, tx, row, lift in WALLP:
            if fid == "brimmer-wall-lamp":  # the lit lamps on top of the glow
                im = fpic(style, fid + "-0-lit", pal)
                out.alpha_composite(im, (tx * TS, (row + 1) * TS - im.height - lift))
    return out


def framed(pic, title):
    pw, ph = pic.width * Z, pic.height * Z
    pad, lab = 16, 18
    canvas = Image.new("RGBA", (pad + pw + pad, pad + lab + ph + pad), (50, 46, 44, 255))
    ImageDraw.Draw(canvas).text((pad, pad), title, fill=(235, 225, 205, 255))
    canvas.alpha_composite(pic.resize((pw, ph), Image.NEAREST), (pad, pad + lab))
    return canvas


def main():
    pal = px.variant_palette("home")
    g, w, h = load()
    tiles = tiles_all()
    base, _ = shell(g, w, h, tiles)
    day = compose(base.copy(), tiles, pal, kf.defs())
    os.makedirs(REVIEW, exist_ok=True)
    framed(day, "Outpost steward's rooms: a Brimmer home in kingdom stone, V6j (3x)").save(
        os.path.join(REVIEW, "v6j-steward-3x.png"))
    dusk = compose(base.copy(), tiles, pal, kf.defs(), dusk=True)
    framed(dusk, "Steward's rooms at dusk: lamps lit, night glass, V6j (3x)").save(
        os.path.join(REVIEW, "v6j-steward-dusk-3x.png"))
    names = ("face-pier", "face-pier-s", "ledger-desk", "crock-shelf-a", "crock-shelf-b", "sack-stack", "part-cap-a",
             "part-cap-b", "part-cap-c", "part-sill", "part-leaf", "hang-stitch", "kcounter-open", "kcounter-latch",
             "mat-rush-steward")
    wd = sum(tiles[n].shape[1] + 2 for n in names) + 2
    sh = np.zeros((52, wd), np.uint8)
    x = 2
    for n in names:
        t = tiles[n]
        sh[2:2 + t.shape[0], x:x + t.shape[1]] = t
        x += t.shape[1] + 2
    im = rgba(sh, pal)
    bg = Image.new("RGBA", (im.width, im.height + 10), (122, 108, 94, 255))
    bg.alpha_composite(im, (0, 10))
    big = bg.resize((bg.width * 8, bg.height * 8), Image.NEAREST)
    ImageDraw.Draw(big).text((8, 6), "V6j: steward's rooms pieces (8x)", fill=(235, 225, 205, 255))
    big.save(os.path.join(REVIEW, "v6j-set-8x.png"))
    for label, pic in (("day", day), ("dusk", dusk)):
        q = grey(pic, pal)
        print(f"{label} grey p5/p25/p50/p75/p95: " + " / ".join(f"{v:.0f}" for v in q))
    print("v6j key frames written to art-source/build/review")


def grey(pic, pal):
    a = np.asarray(pic).astype(float)
    void = np.array(pal[ks.VOID][:3], float)
    m = (a[..., 3] > 0) & (np.abs(a[..., :3] - void).sum(-1) > 0)
    g = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    return np.percentile(g[m], [5, 25, 50, 75, 95])


if __name__ == "__main__":
    main()
