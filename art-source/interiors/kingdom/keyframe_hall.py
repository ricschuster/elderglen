"""V6q4 (note 136, V6 rulings 1 to 3): the restored village hall key frame in the kingdom stone set.

    python3 art-source/interiors/kingdom/keyframe_hall.py

Draws the whole `src/content/maps/hall.json` (48 by 25, 3 row top walls) restored, at 3x: the kingdom
stone shell (frozen `face-*`), worn flags in the main room and corridors, and an own floor, hangings and
built-ins per room (ruling 3): rush and green in the Foragers' Shelf, slate and azure in the Larder,
warm boards and the big hearth in the Hearth, dressed flags, a rich rug and maroon and gold in the Last
Seat. The hub: the plaque with six marks over the hearth, the tank right of it, the Guests' Board in its
corridor alcove; a scroll at every scroll marker; a room reward object in each room (`seed_hall.py`).
Windows with night glass, lamps lit at dusk with the round pool, a human and a Brimmer on the game's
ground shadow. V6q4: a seamless runner, bay lamps, solid piers, the hand placed marks (`marks-v6q6.json`).
Writes `art-source/build/review/v6q13-hall-3x.png`, `v6q13-hall-dusk-3x.png` and
`v6q13-set-8x.png` (not committed). The map is not changed.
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
sys.path.insert(0, HERE)
import keyframe_farmhouse as kf  # noqa: E402
import keyframe_outpost as ko  # noqa: E402
import keyframe_steward as kw  # noqa: E402
import review_shadow as rs  # noqa: E402

ks = ko.ks
_spec = importlib.util.spec_from_file_location("hseed_hall", os.path.join(HERE, "seed_hall.py"))
sh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sh)
px, TS = ks.px, ks.TS
INT = os.path.join(ROOT, "art-source", "interiors")
MAP = os.path.join(ROOT, "src", "content", "maps", "hall.json")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
WALL, SCROLL_GID, DOOR_GID = 7, 11, 9

# rooms (inclusive floor cells) and their floors (ruling 3); V6q2: the T plan, 56 by 37
HEA = (1, 7, 7, 16)  # Hearth: warm boards
SEAT = (46, 7, 52, 16)  # The Last Seat: dressed flags (the dwarf's finer cut), a rich rug
FOR = (10, 21, 18, 28)  # Foragers' Shelf: rush, green
LAR = (35, 21, 43, 28)  # Larder: slate
FLOORS = [(FOR, "floor-hall-rush"), (HEA, "floor-hall-planks"), (LAR, "floor-hall-slate"), (SEAT, "floor-seat")]
BAY_SCROLLS = {(21, 21), (32, 21)}  # the tank and Guests' Board scroll markers sit on bay floor, not in a wall
ARCHES = {(14, 6): "l", (15, 6): "m", (16, 6): "r", (38, 6): "l", (39, 6): "m", (40, 6): "r"}
WINDOWS = {(11, 6), (19, 6), (33, 6), (42, 6), (17, 21)}  # (column, floor row below): north back walls only
# the hearth bay: floor 23..30 on rows 3..5, centred on the door line (x 25..28, centre 432)
BX = 432


def ground(fy, off=0):
    return fy * TS + off


# wall pieces: name, px x, px y (top)
WALLP = [
    ("hang-hearth", 18, 7 * TS - 22), ("scroll-hearth", 64, 6 * TS + 10),
    ("banner-seat", 736, 7 * TS - 22), ("banner-seat", 768, 7 * TS - 22), ("scroll-seat", 784, 6 * TS + 10),
    ("hang-forager", 196, 21 * TS - 22), ("scroll-forager", 224, 20 * TS + 10),
    ("hang-larder", 650, 21 * TS - 22), ("scroll-larder", 624, 20 * TS + 10),
    ("chimney-breast", BX - 48, 0), ("banner-hall", 21 * TS, 6 * TS - 38),
    ("tank", 21 * TS - 10, 296), ("scroll-water", 21 * TS, 22 * TS + 2),
    ("guests-board", 32 * TS - 16, 304), ("scroll-guests", 32 * TS, 21 * TS),
    ("hang-stitch", 19 * TS, 24 * TS - 38),
]
LATE = [("plaque", BX - 44, 7)]  # over the hearth's hood: mounted on the chimney breast
WINP = [(c * TS, fy * TS - 32) for c, fy in sorted(WINDOWS)]
LAMPS = [(42, 7 * TS - 18), (812, 7 * TS - 18), (184, 21 * TS - 18), (600, 21 * TS - 18), (352, 6 * TS - 18),
         (496, 6 * TS - 18), (8 * TS, 11 * TS - 18, 16), (44 * TS, 11 * TS - 18),
         # V6q4: built-in lamps on the two bay piers, with their own pools on the entry hall floor
         (312, 304, 0, (372, 344, 40, 32)), (536, 304, 0, (494, 344, 40, 32))]
DOOR_POOL = (432, 508, 58, 34, 0.9)  # V6q4: a pool by the door at dusk
# V6q6: marks, benches, loaves and mugs, cushions
MARKS = os.path.join(HERE, "marks-v6q6.json")
# rugs: name, px x, px y
RUGS = [("kingdom/mat-rush", 48, 150), ("rug-seat", 752, 160), ("mat-stall", 258, 104), ("kingdom/mat-rush-steward", 58, 188), ("kingdom/mat-rush-steward", 610, 384)]
RUNNER = (416, 256, 33 * TS)  # the runner: x, top y, bottom y (door to the great hall, 96 px copies, cropped)
# standing: name, px x, foot row
BUILT = [
    ("herb-shelf-hall", 160, 22), ("reward-forager", 248, 21), ("brimmer/trestle-table", 200, 25),
    ("brimmer/potting-bench-0", 264, 28), ("elf/plant-stand", 284, 23),
    ("dwarf/hearth-wide-lit", 80, 7), ("brimmer/settle-2", 24, 10), ("settle-b", 90, 10),
    ("brimmer/log-rack-low", 20, 16), ("reward-hearth", 90, 16),
    ("brimmer/klarder", 560, 22), ("kingdom/crock-shelf-a", 684, 22), ("kingdom/crock-shelf-b", 582, 22),
    ("brimmer/cask-stack", 668, 28), ("kingdom/sack-stack", 564, 28), ("reward-larder", 620, 26),
    ("brimmer/trestle-table", 600, 24), ("kingdom/crates-a", 672, 23),
    ("high-seat", 744, 7), ("reward-seat", 816, 9), ("elf/plant-stand", 740, 16), ("elf/plant-stand-flip", 828, 16),
    ("kingdom/crates-c", 192, 6), ("kingdom/crates-c", 20, 14), ("brimmer/potting-bench-0", 82, 14),
    ("kingdom/crates-c", 632, 28), ("dwarf/hearth-lit", BX - 16, 3), ("reward-water", 21 * TS, 24),
    ("ledger-stand", 576, 6), ("herb-stall", 272, 6), ("reward-guests", 32 * TS, 23),
    # entry hall: the benches turned against the west and east walls (V6q8, rows 26 to 29), a ladder and a crate stack by the bays (aisle x 400 to 464 clear)
    ("bench-w", 352, 29), ("bench-b-e", 484, 29), ("ladder", 352, 22), ("kingdom/crates-a", 480, 22),
    # the great hall's open floor: hub counters on the south wall, planters, a lectern and a pennant pole
    ("counter-hub-a", 272, 17), ("counter-hub-b", 528, 17), ("elf/plant-stand", 256, 17),
    ("elf/plant-stand-flip", 592, 17), ("lectern", 464, 16), ("pennant-pole", 492, 16), ("brimmer/settle-2", 616, 7),
]
LIT = {"dwarf/hearth-wide-lit": 44, "dwarf/hearth-lit": 34}  # lit built-ins and their pool radius
# the Long Table (V6q2): bench row 10, table rows 11 and 12, bench row 13, a stool at each end; flat, no ground shadow
LT = (14 * TS, 10 * TS)


RECESS = {(14, 6): "bench", (38, 6): "shelf"}  # V6q2: the arches on the great hall's back wall


def long_table(t):
    """V6q2: the Long Table pieces laid on the map's rect 14,11,26,2 with benches and end stools: (name, x, y)."""
    x0, y = LT
    out = []
    # V6q7: which variant goes where, written out (two or three drawn variants of each middle piece)
    BENCH_M2 = {0: {2, 5, 8, 12, 14, 17, 22, 24}, 3: {1, 6, 7, 11, 13, 18, 20, 23}}
    for r, pre in ((0, "long-bench-n-"), (3, "long-bench-")):
        for i in range(26):
            k = "l" if i == 0 else "r" if i == 25 else "ml" if i % 6 == 3 else "m2" if i in BENCH_M2[r] else "m"
            out.append((pre + k, x0 + i * TS, y + r * TS))
    out.append(("long-table-l", x0, y + TS))
    for j, k in enumerate(("ml", "mc", "m", "m2", "ml2", "mc2", "m3", "mc", "m2", "ml2", "m3")):
        out.append(("long-table-" + k, x0 + (2 + 2 * j) * TS, y + TS))
    out.append(("long-table-r", x0 + 24 * TS, y + TS))
    out.append(("long-stool", 13 * TS, 11 * TS))
    out.append(("long-stool", 40 * TS, 12 * TS))
    return out


def fill_recesses(out, t):
    """V6q2: the black arch recesses get a back wall, a lintel shadow and a thing (statue, pot, bundle, jars, bench)."""
    for (xl, fy), name in RECESS.items():
        r = pic("recess-" + name, t)
        y0, x0 = (fy - 3) * TS + 22, xl * TS
        for dy in range(r.shape[0]):
            for dx in range(r.shape[1]):
                if out[y0 + dy, x0 + dx] == px.INDEX_OF[("stone", 0)] and r[dy, dx]:
                    out[y0 + dy, x0 + dx] = r[dy, dx]


def seat_inlay(out):
    """V6q2: a gold line inlaid round the Last Seat floor, two pixels in from the walls."""
    gold = px.INDEX_OF[("gold", 2)]
    x0, y0, x1, y1 = SEAT[0] * TS + 2, SEAT[1] * TS + 2, (SEAT[2] + 1) * TS - 3, (SEAT[3] + 1) * TS - 3
    out[y0, x0:x1 + 1] = gold
    out[y1, x0:x1 + 1] = gold
    out[y0:y1 + 1, x0] = gold
    out[y0:y1 + 1, x1] = gold


def inr(r, x, y):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


def load():
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {la["name"]: la for la in m["layers"]}
    return np.array(lay["ground"]["data"]).reshape(h, w), w, h


def pic(name, t):
    if name in t:
        return t[name]
    if name.startswith("cov/"):
        p = os.path.join(INT, "coverings", name[4:] + ".png")
    else:
        p = os.path.join(INT, *name.split("/")) + ".png" if "/" in name else os.path.join(HERE, name + ".png")
    t[name] = px.read_indexed(p)
    return t[name]


def tiles_all():
    t = dict(ks.load())
    t.update(sh.load())
    t["runner-v"] = px.read_indexed(os.path.join(HERE, "runner-v7.png"))  # V6q7 (V6n2: upright, symmetric, flat light
    rv = t["runner-v"]  # V6q6: the tan and brown dashes read as holes; the body takes its neighbour's thread
    for y in range(rv.shape[0]):
        for x in range(5, 27):
            if rv[y, x] and px.RAMP_OF[rv[y, x]] == "bark":
                rv[y, x] = rv[y, x - 2]
    t["elf/plant-stand-flip"] = pic("elf/plant-stand", t)[:, ::-1].copy()
    return t


def shell(g, w, h, t):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] in (WALL, SCROLL_GID) and (x, y) not in BAY_SCROLLS else "F"
                   for x in range(w))
            for y in range(h)]
    door = {(x, y) for y in range(h) for x in range(w) if g[y, x] == DOOR_GID}

    def face_at(x, y):
        fy = y + 1
        while grid[fy][x] == "W":
            fy += 1
        if (x, fy) in ARCHES:
            return "face-arch-" + ARCHES[(x, fy)]
        if (x, fy) in WINDOWS:
            return "face-window"
        return "face-plain-%d" % ((x * 5 + fy // 4) % 3)

    def cut(b, x, y):
        return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]

    def floor_at(x, y):
        for r, name in FLOORS:
            if inr(r, x, y):
                if name.endswith("-"):  # the dressed flags: a layout per block, no neighbour repeat
                    return cut(pic(name + "abcd"[ko.pick(x // 3 + 40, y // 3)], t), x, y)
                if name == "floor-seat":  # V6q2: a chequer of two dressed stones, 16 px cells
                    return pic(name, t)[(y % 2) * TS:(y % 2 + 1) * TS, (x % 2) * TS:(x % 2 + 1) * TS]
                b = pic(name, t)  # V6n2: flipped per 3 by 3 block, so the 48 px grid does not show
                v = ko.pick(x // 3 + 11, y // 3 + 5)
                if v & 1:
                    b = b[:, ::-1]
                if v & 2:
                    b = b[::-1]
                return cut(b, x, y)
        by = y // 3
        xx = x + by % 3  # the running bond of the Outpost
        return cut(t["flag-" + "abcd"[ko.pick(xx // 3, by)]], xx, y)

    out, _ = ks.render(grid, face_at, floor_at, t, door)
    wear_rooms(out, t)
    fill_piers(out, t)
    apply_marks(out, json.load(open(MARKS)))
    fill_recesses(out, t)
    seat_inlay(out)
    return out


WEAR_ROOMS = [("p", 70, 150), ("q", 90, 130), ("s", 100, 170), ("t", 40, 200), ("s", 56, 110), ("t", 100, 230),
              ("p", 770, 150), ("q", 790, 130), ("s", 800, 170), ("t", 760, 200), ("s", 780, 110), ("t", 820, 230),
              ("p", 210, 400), ("q", 230, 380), ("s", 250, 410), ("t", 190, 430), ("s", 260, 350), ("t", 280, 440),
              ("p", 600, 400), ("q", 640, 380), ("s", 660, 420), ("t", 580, 440), ("s", 620, 350)]
HALL_WEAR = [("s", 300, 250), ("t", 330, 262), ("s", 530, 250), ("t", 560, 264), ("p", 380, 300), ("q", 470, 330),
             ("p", 410, 480), ("q", 436, 440), ("s", 416, 400), ("t", 430, 350), ("p", 390, 140), ("q", 440, 120),
             ("s", 300, 120), ("t", 560, 110)]


def stepup(i):
    return px.INDEX_OF.get((px.RAMP_OF[i], px.STEP_OF[i] + 1), i) if i else i


def wear_rooms(out, t):
    """V6n2: hand placed scuffs on the room floors (a step lighter, only on the room's own floor cells) and
    in the main room under the new tables and by the door."""
    # V6q6: the pale room scuffs are gone (cream stains on wood); only the dark hall wear remains
    for name, x0, y0 in HALL_WEAR:
        for dy, row in enumerate(ko.BLOTS[name]):
            for dx, c in enumerate(row):
                if c == "x" and out[y0 + dy, x0 + dx] in (ko.K3, ko.K4):
                    out[y0 + dy, x0 + dx] = ko.CR2


def table_things(t, pal, dim):
    """V6q4: red seat cushions on the benches, a loaf or a mug on the cloth (hand drawn 4 to 8 px sprites)."""
    E, R1, R2, R3, G2, B1, B2, C1 = (0, px.INDEX_OF[("cloth", 3)], px.INDEX_OF[("cloth", 2)], px.INDEX_OF[("cloth", 1)],
                                   px.INDEX_OF[("gold", 2)], px.INDEX_OF[("bark", 2)], px.INDEX_OF[("bark", 1)],
                                   px.INDEX_OF[("cream", 3)])
    R0 = px.INDEX_OF.get(("cloth", 4), R1)
    cushion = np.array([[R1] * 6, [R2] * 6, [R3] * 6], np.uint8)  # V6q6: 6 wide, on the seat top
    loaf = np.array([[0, B1, B1, B1, B1, 0], [B1, B1, G2, B1, G2, B1], [B2, B2, B2, B2, B2, B2]], np.uint8)
    mug = np.array([[C1, C1, C1, 0], [C1, B2, C1, C1], [C1, C1, C1, C1], [C1, C1, C1, 0]], np.uint8)
    out = []
    x0, y = LT
    for i in (3, 9, 15, 21):
        pass  # V6q6: the 6 px cushions still read as red tape on the seat, so they are dropped
    for i in (5, 11, 17, 23):
        out.append((rgba(dim(loaf), pal), x0 + i * TS + 3, y + TS + 5))
    for i in (7, 13, 19, 4):
        out.append((rgba(dim(mug), pal), x0 + i * TS + 5, y + TS + 5))
    return out


def apply_marks(a, marks, ox=0, oy=0):
    """V6q4: the hand placed marks (explicit pixels [x, y, op]) on an indexed array: u lighter, d darker,
    k a crack (stone 1), s soot (two steps darker); floors, walls and flags only (never the void)."""
    for x, y, op in marks:
        x, y = x - ox, y - oy
        if not (0 <= y < a.shape[0] and 0 <= x < a.shape[1]):
            continue
        i = int(a[y, x])
        if not i or px.RAMP_OF[i] in ("void", "gold", "cloth"):
            continue
        r, s = px.RAMP_OF[i], px.STEP_OF[i]
        if op == "k":
            a[y, x] = px.INDEX_OF.get((r, 1), i) if r == "stone" else i
        else:
            a[y, x] = px.INDEX_OF.get((r, s + {"u": 1, "d": -1, "s": -2}[op]), i)
    return a


def fill_piers(out, t):
    """V6q4: the two black pockets in the bay piers become solid wall (the plain face, a lintel shadow on top)."""
    for x0 in (311, 535):
        a, b = pic("face-plain-1", t), pic("face-plain-2", t)
        blk = np.concatenate([a[3:44, :16], b[3:44, :2]], 1).copy()
        blk[:2] = [[px.INDEX_OF.get((px.RAMP_OF[v], max(0, px.STEP_OF[v] - 1)), v) if v else v for v in row] for row in blk[:2]]
        out[295:336, x0:x0 + 18] = blk


def edged(a):
    """V6q6: a dark 1 px edge round a rush mat, so it reads as a rug and not as the herringbone floor."""
    a = a.copy()
    on = a > 0
    p = np.pad(on, 1)
    inner = on & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    for y, x in zip(*np.nonzero(inner)):
        i = int(a[y, x])
        a[y, x] = px.INDEX_OF.get((px.RAMP_OF[i], max(0, px.STEP_OF[i] - 2)), i)
    return a


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


HAIR = {(51, 11, 27): (46, 2, 23), (82, 13, 24): (61, 6, 17), (117, 29, 19): (87, 24, 19),
        (158, 65, 32): (115, 63, 43), (199, 115, 52): (143, 107, 77), (232, 176, 93): (171, 148, 113)}
G, H = None, 0


def wash2(out, pal, pools, mask, cap=None):
    """V6q2: smooth elliptical pools like the Outpost's, but one field: each pixel takes the strongest pool
    (no stacked rings), solid warm steps inside and an ordered dither only in the thin outer band."""
    a = np.asarray(out).copy()
    colours = np.array([c[:3] for c in pal], float)
    warm = np.array((238, 196, 104), float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    thr = ko.BAYER[yy % 8, xx % 8]
    f = np.zeros(yy.shape)
    for cx, cy, rx, ry, s in pools:
        f = np.maximum(f, np.clip(1 - np.hypot((xx - cx) / rx, (yy - cy) / ry), 0, 1) * s)
    if cap is not None:  # V6q4: the settle fronts and the rack never burn out (strength capped)
        f = np.where(cap, np.minimum(f, 0.5), f)
    m = mask & (f > 0) & ((f > 0.16) | (f / 0.16 * 0.9 > thr))
    t = np.where(f > 0.6, 0.5, np.where(f > 0.36, 0.36, np.where(f > 0.16, 0.24, 0.14)))[m][:, None]
    mix = a[..., :3][m].astype(float) * (1 - t) + warm * t
    idx = np.abs(mix[:, None, :] - colours[None]).sum(-1).argmin(1)
    a[..., :3][m] = colours[idx].astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


def turned_bench_shade(out, pal):
    """V6q11: a 1 px column of stone shade between each turned bench's rail and the wall (the rail outline no longer
    fuses with the wall edge), and a ground shadow 2 px deeper along the wall side. Palette snapped, palette steps only."""
    cols = np.array([c[:3] for c in pal if c is not None], float)
    a = np.asarray(out).copy()
    for name, x, row in BUILT:
        if name not in ("bench-w", "bench-b-e"):
            continue
        top = (row + 1) * TS - 64
        wx = x + (0 if name == "bench-w" else 27)  # the wall side column of the 28 wide piece
        sgn = -1 if name == "bench-w" else 1
        for yy in range(top + 4, top + 55):  # V6q13: the wall side stone column, one more step darker
            if a[yy, wx, 3] and a[yy, wx, :3].sum():
                i = np.abs(cols - a[yy, wx, :3] * 0.64).sum(-1).argmin()
                a[yy, wx, :3] = cols[i]
        for k, f in ((1, 0.8), (2, 0.88)):  # V6q13: the 2 column floor shadow, the full length (y 2 to 58)
            for yy in range(top + 2, top + 59):
                px_ = wx + sgn * k
                if 0 <= px_ < a.shape[1] and a[yy, px_, 3] and a[yy, px_, :3].sum():
                    i = np.abs(cols - a[yy, px_, :3] * f).sum(-1).argmin()
                    a[yy, px_, :3] = cols[i]
        for xx in list(range(x + 1, x + 8)) + list(range(x + 19, x + 26)):  # V6q13: one extra row under the south feet
            yy = top + 64
            if a[yy, xx, 3] and a[yy, xx, :3].sum():
                i = np.abs(cols - a[yy, xx, :3] * 0.8).sum(-1).argmin()
                a[yy, xx, :3] = cols[i]
    out.paste(Image.fromarray(a, "RGBA"))


def compose(base, t, pal, dusk=False):
    def dim(a):
        return np.vectorize(ks.step_down)(a).astype(np.uint8) if dusk else a

    out = rgba(dim(base), pal)
    for name, x, y in RUGS:
        out.alpha_composite(rgba(dim(edged(pic(name, t)) if "mat-rush" in name else pic(name, t)), pal), (x, y))
    rx, top, bot = RUNNER
    r96 = rgba(dim(pic("runner-v", t)), pal)  # V6q4: one seamless strip, the fringe only at its two true ends
    strip = Image.new("RGBA", (r96.width, bot - top))
    for yy in range(2, bot - top - 2, 92):
        strip.alpha_composite(r96.crop((0, 2, r96.width, 94)), (0, yy))
    strip.paste(Image.new("RGBA", (r96.width, 2)), (0, bot - top - 2))
    strip.alpha_composite(r96.crop((0, 0, r96.width, 2)), (0, 0))
    strip.alpha_composite(r96.crop((0, 94, r96.width, 96)), (0, bot - top - 2))
    out.alpha_composite(strip, (rx, top))
    for name, x, y in long_table(t):
        out.alpha_composite(rgba(dim(pic(name, t)), pal), (x, y))
    for im, x, y in table_things(t, pal, dim):
        out.alpha_composite(im, (x, y))
    for x, y in WINP:
        out.alpha_composite(rgba(t["window-night" if dusk else "window"], pal), (x, y))
    for name, x, y in WALLP:
        im = rgba(dim(pic(name, t)), pal)
        if name.startswith(("hang", "banner")):  # V6n2: a soft shadow on the stone, down and right
            sh = Image.new("RGBA", im.size, (20, 12, 10, 0))
            sh.putalpha(im.getchannel("A").point(lambda v: 110 if v else 0))
            out.alpha_composite(sh, (x + 1, y + 2))
        out.alpha_composite(im, (x, y))
    floor_layer = np.asarray(out).copy()
    stand, glow, fires = [], [], []
    for name, x, row in BUILT:
        a = pic(name, t)
        im = rgba(a if name in LIT else dim(a), pal)
        stand.append((im, x, (row + 1) * TS, True))
        if name == "dwarf/hearth-wide-lit":  # V6q2: one wide pool over the hearth room, no stacked discs
            glow.append((x + 24, (row + 1) * TS + 16, 64, 40, 1.0))
            glow.append((x + 24, (row + 1) * TS + 42, 40, 34, 1.0))
            fires.append((x + 24, (row + 1) * TS + 14, 44, 26, 0.2))
        elif name == "dwarf/hearth-lit":  # the bay's fire: a flame shaped pool down the bay and the hall
            glow.append((x + 16, (row + 1) * TS - 6, 44, 30, 1.0))
            glow.append((x + 20, (row + 1) * TS + 32, 28, 50, 0.95))
            glow.append((x + 20, (row + 1) * TS + 70, 16, 36, 0.7))
            glow.append((x + 20, (row + 1) * TS + 104, 22, 24, 0.4))  # V6q6: a wider, fainter tip
            fires.append((x + 16, (row + 1) * TS - 4, 26, 18, 0.2))
            fires.append((x + 20, (row + 1) * TS + 26, 16, 40, 0.2))
            fires.append((x + 20, (row + 1) * TS + 70, 10, 34, 0.2))
    human = Image.new("RGBA", (16, 36))
    for layer in ("hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots", "hair-side-part-front"):
        im = kf.person("human-m", [layer])
        if layer.startswith("hair"):  # V6n2: a dark brown human, the Brimmer keeps the ginger
            arr = np.asarray(im).copy()
            for src, dst in HAIR.items():
                arr[(arr[..., :3] == src).all(-1) & (arr[..., 3] > 0), :3] = dst
            im = Image.fromarray(arr, "RGBA")
        human.alpha_composite(im)
    stand.append((human, 23 * TS + 4, 16 * TS - 2, False))  # a caller in the main room
    stand.append((ko.sage_coat(pal), 21 * TS + 12, 16 * TS - 2, False))  # a Brimmer beside, for the scale
    for im, x, ground, prop in sorted(stand, key=lambda s: s[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        if dusk:
            rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    turned_bench_shade(out, pal)
    for name, x, y in LATE:
        out.alpha_composite(rgba(pic(name, t), pal), (x, y))  # the plaque's marks stay lit
    lamps = []
    for lamp in LAMPS:
        x, y = lamp[:2]
        im = rgba(t["lamp-lit" if dusk else "lamp"], pal)
        if x > 384:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        lamps.append((im, x, y))
        glow.append((x + 8, y + 12, 22, 22, 1.0))
        fy = (y + 12) // TS
        while fy < H and G[fy, (x + 8) // TS] in (WALL, SCROLL_GID):
            fy += 1
        if len(lamp) > 3:  # a bay lamp: its pool on the entry floor
            glow.append(lamp[3] + (1.0,))
        else:  # one soft pool on the floor below the lamp (V6q4: a passage lamp can shift it)
            glow.append((x + 8 + (lamp[2] if len(lamp) > 2 else 0), fy * TS + 8, 30, 22, 0.6 if x in (184, 600) else 1.0))
    cur = np.asarray(out)
    floor = (cur == floor_layer).all(-1) & (cur[..., 3] > 0)
    void = np.array(pal[ks.VOID][:3])
    floor &= np.abs(cur[..., :3].astype(int) - void).sum(-1) > 0
    if not dusk:  # V6q4: the fires warm the floor in front of them by day too, softly
        wash2(out, pal, fires, floor)
    if dusk:
        glow.append(DOOR_POOL)
        kw.darken(out, pal, 0.85)
        rim = np.zeros(floor.shape, bool)  # the settle fronts and the log rack catch the hearth's light too
        for name, x, row in BUILT:
            if name in ("brimmer/settle-2", "settle-b", "brimmer/log-rack-low"):
                im = rgba(pic(name, t), pal)
                al = np.zeros(floor.shape, bool)
                al[(row + 1) * TS - im.height:(row + 1) * TS, x:x + im.width] = np.asarray(im)[..., 3] > 0
                rim |= al
        board = np.zeros(floor.shape, bool)  # V6q6: the Guests' Board catches a weak lamp pool
        board[304:336, 496:528] = True
        glow.append((512, 322, 24, 22, 0.8))
        wash2(out, pal, glow, floor | rim | board, (rim | board) & ~floor)
        for name, x, row in BUILT:  # the fires on top of their pools
            if name in LIT:
                im = rgba(pic(name, t), pal)
                out.alpha_composite(im, (x, (row + 1) * TS - im.height))
        for x, y in WINP:
            out.alpha_composite(rgba(t["window-night"], pal), (x, y))
        for name, x, y in LATE:
            out.alpha_composite(rgba(pic(name, t), pal), (x, y))
    for im, x, y in lamps:
        out.alpha_composite(im, (x, y))
    return out


EXTRA = ["bench-w", "old-bench", "bench-b-e", "old-bench-b", "long-table-l", "long-table-m", "long-table-ml", "long-table-mc", "long-table-r", "long-table-m2", "long-table-m3", "long-table-ml2", "long-table-mc2", "long-bench-m2", "long-bench-n-m2", "runner-top", "mat-stall", "long-bench-l",
         "long-bench-m", "long-bench-ml", "long-bench-r", "long-bench-n-l", "long-bench-n-m", "long-bench-n-r", "long-stool", "old-long-table-m", "old-long-bench-m", "old-long-bench-n-m", "old-long-stool", "old-mat-stall", "old-runner-top", "herb-shelf-hall", "chimney-breast", "floor-hall-rush", "floor-hall-planks", "floor-hall-slate"]


def set_sheet(t, pal):
    for n in EXTRA:
        pic(n, t)
    names = sh.NAMES + EXTRA
    rows, cur, wd = [], [], 2
    for n in names:
        a = t[n]
        if wd + a.shape[1] + 2 > 200:
            rows.append(cur)
            cur, wd = [], 2
        cur.append(a)
        wd += a.shape[1] + 2
    rows.append(cur)
    H = sum(max(a.shape[0] for a in r) + 2 for r in rows) + 2
    out = np.zeros((H, 200), np.uint8)
    y = 2
    for r in rows:
        x = 2
        for a in r:
            out[y:y + a.shape[0], x:x + a.shape[1]] = a
            x += a.shape[1] + 2
        y += max(a.shape[0] for a in r) + 2
    im = rgba(out, pal)
    bg = Image.new("RGBA", (im.width, im.height + 10), (122, 108, 94, 255))
    bg.alpha_composite(im, (0, 10))
    big = bg.resize((bg.width * 8, bg.height * 8), Image.NEAREST)
    ImageDraw.Draw(big).text((8, 6), "V6q13: turned benches (8x) after the hand drawn pieces, old benches at the end", fill=(235, 225, 205, 255))
    return big


def main():
    pal = px.variant_palette("home")
    global G, H
    g, w, h = load()
    G, H = g, h
    t = tiles_all()
    import subprocess, tempfile
    for n in ("long-table-m", "long-bench-m", "long-bench-n-m", "long-stool", "mat-stall", "runner-v", "bench", "bench-b"):  # V6q7: before pieces
        tmp = os.path.join(tempfile.mkdtemp(), "o.png")
        open(tmp, "wb").write(subprocess.check_output(["git", "show", f"HEAD:art-source/interiors/kingdom/{n}.png"], cwd=HERE))
        t["old-" + (n if n != "runner-v" else "runner-top")] = px.read_indexed(tmp)
    t["old-runner-top"] = t["old-runner-top"][:40]
    t["runner-top"] = pic("runner-v7", t)[:40].copy()
    t["chimney-breast"] = apply_marks(pic("chimney-breast", t).copy(), json.load(open(MARKS)), BX - 48, 0)
    base = shell(g, w, h, t)
    day = compose(base.copy(), t, pal)
    dusk = compose(base.copy(), t, pal, dusk=True)
    os.makedirs(REVIEW, exist_ok=True)
    kw.framed(day, "Village hall restored, kingdom stone, V6q4 key frame V6q6 (3x)").save(
        os.path.join(REVIEW, "v6q13-hall-3x.png"))
    kw.framed(dusk, "Village hall restored at dusk: lamps and fires lit, night glass, V6q6 (3x)").save(
        os.path.join(REVIEW, "v6q13-hall-dusk-3x.png"))
    set_sheet(t, pal).save(os.path.join(REVIEW, "v6q13-set-8x.png"))
    d, n = kw.grey(day, pal), kw.grey(dusk, pal)
    print(f"v6q13 hall: day median grey {d[2]:.0f} (quartiles {d[1]:.0f} to {d[3]:.0f}), "
          f"dusk median grey {n[2]:.0f} (quartiles {n[1]:.0f} to {n[3]:.0f})")


if __name__ == "__main__":
    main()
