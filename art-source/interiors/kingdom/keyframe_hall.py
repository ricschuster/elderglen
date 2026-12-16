"""V6n4 (note 136, V6 rulings 1 to 3): the restored village hall key frame in the kingdom stone set.

    python3 art-source/interiors/kingdom/keyframe_hall.py

Draws the whole `src/content/maps/hall.json` (48 by 25, 3 row top walls) restored, at 3x: the kingdom
stone shell (frozen `face-*`), worn flags in the main room and corridors, and an own floor, hangings and
built-ins per room (ruling 3): rush and green in the Foragers' Shelf, slate and azure in the Larder,
warm boards and the big hearth in the Hearth, dressed flags, a rich rug and maroon and gold in the Last
Seat. The hub: the plaque with six marks over the hearth, the tank right of it, the Guests' Board in its
corridor alcove; a scroll at every scroll marker; a room reward object in each room (`seed_hall.py`).
Windows with night glass, lamps lit at dusk with the round pool, a human and a Brimmer on the game's
ground shadow. Writes `art-source/build/review/v6n4-hall-3x.png`, `v6n4-hall-dusk-3x.png` and
`v6n4-set-8x.png` (not committed). The map is not changed.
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

# rooms (inclusive floor cells) and their floors (ruling 3)
FOR = (3, 3, 10, 9)  # Foragers' Shelf: rush, green
HEA = (37, 3, 44, 9)  # Hearth: warm boards
LAR = (3, 18, 10, 23)  # Larder: slate
SEAT = (37, 18, 44, 23)  # The Last Seat: dressed flags (the dwarf's finer cut), a rich rug
FLOORS = [(FOR, "floor-hall-rush"), (HEA, "floor-hall-planks"), (LAR, "floor-hall-slate"), (SEAT, "floor-seat")]
ARCHES = {(3, 13): "l", (4, 13): "m", (5, 13): "r", (16, 8): "l", (17, 8): "m", (18, 8): "r", (8, 13): "l", (9, 13): "m", (10, 13): "r",
          (11, 13): "l", (12, 13): "m", (13, 13): "r", (37, 13): "l", (38, 13): "m", (39, 13): "r"}
WINDOWS = {(10, 4), (37, 4)}  # (column, floor row below): the back wall of the two north rooms

# wall pieces: name, px x, px y (top)
WALLP = [
    ("hang-forager", 116, 26), ("scroll-forager", 64, 42),
    ("hang-hearth", 612, 26), ("scroll-hearth", 697, 42),
    ("hang-larder", 124, 266), ("scroll-larder", 64, 282),
    ("banner-seat", 592, 266), ("banner-seat", 624, 266), ("scroll-seat", 688, 282),
    ("chimney-breast", 320, 80), ("banner-hall", 296, 90), ("tank", 414, 88), ("scroll-water", 448, 106),
    ("guests-board", 528, 154), ("scroll-guests", 560, 170), ("reward-guests", 576, 170),
    ("hang-stitch", 680, 170),
]
LATE = [("plaque", 324, 82)]  # over the hearth's hood: mounted on the chimney breast
WINP = [(10 * TS, 16), (37 * TS, 16)]
LAMPS = [(144, 30), (272, 94), (496, 94), (224, 174), (146, 270), (704, 270), (672, 254)]
# rugs: name, px x, px y
RUGS = [("runner-v", 368, 144), ("runner-v", 368, 240), ("kingdom/mat-rush", 280, 280), ("kingdom/mat-rush", 408, 280),
        ("kingdom/mat-rush", 640, 88), ("rug-seat", 608, 312), ("mat-stall", 298, 200), ("seat-step", 682, 332)]
# standing: name, px x, foot row
BUILT = [
    ("herb-shelf-hall", 48, 4), ("reward-forager", 84, 3), ("brimmer/trestle-table", 80, 7),
    ("brimmer/potting-bench-0", 128, 9), ("elf/plant-stand", 160, 6),
    ("dwarf/hearth-wide-lit", 648, 3), ("brimmer/settle-2", 600, 6), ("settle-b", 680, 6),
    ("brimmer/log-rack-low", 592, 9), ("reward-hearth", 694, 8),
    ("brimmer/klarder", 48, 19), ("kingdom/crock-shelf-a", 160, 19), ("kingdom/crock-shelf-b", 100, 19),
    ("brimmer/cask-stack", 142, 23), ("kingdom/sack-stack", 48, 23), ("reward-larder", 100, 23),
    ("high-seat", 600, 19), ("reward-seat", 682, 20),
    ("kingdom/crates-c", 264, 8), ("dwarf/hearth-lit", 352, 8), ("reward-water", 464, 7), ("ledger-stand", 480, 7),
    ("herb-stall", 312, 12), ("kingdom/bench", 280, 17), ("bench-b", 408, 17),
    # V6n2 hub: hand-in tables along the south wall, planters in the corners; the aisle (x 336 to 432) stays clear
    ("counter-hub-a", 272, 21), ("counter-hub-b", 432, 21), ("elf/plant-stand", 256, 21),
    ("elf/plant-stand-flip", 496, 21),
    # V6n4 hub: a lectern, a pennant pole, a ladder and a crate stack break the symmetry (aisle x 336 to 432 clear)
    ("lectern", 448, 11), ("pennant-pole", 272, 11), ("ladder", 256, 17), ("kingdom/crates-a", 480, 17),
]
LIT = {"dwarf/hearth-wide-lit": 44, "dwarf/hearth-lit": 34}  # lit built-ins and their pool radius


RECESS = {(3, 13): "statue", (8, 13): "pot", (11, 13): "bundle", (37, 13): "shelf", (16, 8): "bench"}  # V6n4
MARKS = json.load(open(os.path.join(HERE, "marks-v6n4.json")))  # the hand placed marks: explicit [x, y, op]


def apply_marks(a, x0=0, y0=0):
    """V6n4: the hand placed marks onto an indexed picture whose top left is at (x0, y0) on the key frame.
    u: a step lighter; d: a step darker (flag and stone only); s: soot, stone 1 on stone."""
    for x, y, op in MARKS:
        xx, yy = x - x0, y - y0
        if not (0 <= xx < a.shape[1] and 0 <= yy < a.shape[0]) or not a[yy, xx]:
            continue
        v = a[yy, xx]
        if px.RAMP_OF[v] == "void":
            continue
        if op == "u":
            a[yy, xx] = stepup(v)
        elif px.RAMP_OF[v] == "stone" and op == "d":
            a[yy, xx] = ko.K2 if px.STEP_OF[v] > 2 else px.INDEX_OF[("stone", 1)]
        elif px.RAMP_OF[v] == "stone" and op == "s":
            a[yy, xx] = px.INDEX_OF[("stone", max(px.STEP_OF[v] - 1, 1))]


def fill_recesses(out, t):
    """V6n4: the black arch recesses get a back wall, a lintel shadow and a thing (statue, pot, bundle, jars, bench)."""
    for (xl, fy), name in RECESS.items():
        r = pic("recess-" + name, t)
        y0, x0 = (fy - 3) * TS + 22, xl * TS
        for dy in range(r.shape[0]):
            for dx in range(r.shape[1]):
                if out[y0 + dy, x0 + dx] == px.INDEX_OF[("stone", 0)] and r[dy, dx]:
                    out[y0 + dy, x0 + dx] = r[dy, dx]


def seat_inlay(out):
    """V6n4: a gold line inlaid round the Last Seat floor, two pixels in from the walls."""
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
    t["runner-v"] = px.read_indexed(os.path.join(HERE, "runner-v.png"))  # V6n2: upright, symmetric, flat light
    t["elf/plant-stand-flip"] = pic("elf/plant-stand", t)[:, ::-1].copy()
    return t


def shell(g, w, h, t):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] in (WALL, SCROLL_GID) else "F" for x in range(w))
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
                if name == "floor-seat":  # V6n4: a chequer of two dressed stones, 16 px cells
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
    # the corridor connectors into the rooms keep the main flags; worn path from the door to the hearth
    for name, x0, y0 in [("p", 356, 330), ("q", 404, 318), ("p", 352, 300), ("q", 406, 270), ("p", 354, 238),
                         ("q", 402, 200), ("s", 340, 176), ("t", 410, 160), ("p", 120, 214), ("q", 640, 218),
                         ("s", 104, 226), ("t", 600, 210)]:
        for dy, row in enumerate(ko.BLOTS[name]):
            for dx, c in enumerate(row):
                if c == "x" and out[y0 + dy, x0 + dx] in (ko.K3, ko.K4):
                    out[y0 + dy, x0 + dx] = ko.CR2
    wear_rooms(out, t)
    fill_recesses(out, t)
    seat_inlay(out)
    apply_marks(out)
    return out


WEAR_ROOMS = [("p", 98, 142), ("q", 108, 130), ("s", 120, 150), ("t", 92, 152), ("s", 110, 118), ("t", 84, 100),
              ("p", 644, 142), ("q", 652, 130), ("s", 660, 150), ("t", 636, 152), ("s", 650, 70), ("t", 668, 72),
              ("s", 604, 150), ("p", 98, 292), ("q", 108, 304), ("s", 118, 294), ("t", 90, 298), ("s", 60, 340),
              ("p", 644, 292), ("q", 652, 304), ("s", 660, 296), ("t", 636, 300), ("s", 604, 330)]
HALL_WEAR = [("s", 300, 318), ("t", 330, 322), ("s", 450, 318), ("t", 480, 324), ("p", 372, 300), ("q", 360, 318)]


def stepup(i):
    return px.INDEX_OF.get((px.RAMP_OF[i], px.STEP_OF[i] + 1), i) if i else i


def wear_rooms(out, t):
    """V6n2: hand placed scuffs on the room floors (a step lighter, only on the room's own floor cells) and
    in the main room under the new tables and by the door."""
    for name, x0, y0 in WEAR_ROOMS:
        for dy, row in enumerate(ko.BLOTS[name]):
            for dx, c in enumerate(row):
                x, y = x0 + dx, y0 + dy
                if c == "x" and any(inr(r, x // TS, y // TS) for r, _ in FLOORS):
                    out[y, x] = stepup(out[y, x])
    for name, x0, y0 in HALL_WEAR:
        for dy, row in enumerate(ko.BLOTS[name]):
            for dx, c in enumerate(row):
                if c == "x" and out[y0 + dy, x0 + dx] in (ko.K3, ko.K4):
                    out[y0 + dy, x0 + dx] = ko.CR2


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


HAIR = {(51, 11, 27): (46, 2, 23), (82, 13, 24): (61, 6, 17), (117, 29, 19): (87, 24, 19),
        (158, 65, 32): (115, 63, 43), (199, 115, 52): (143, 107, 77), (232, 176, 93): (171, 148, 113)}
G, H = None, 0


def wash2(out, pal, pools, mask):
    """V6n4: smooth elliptical pools like the Outpost's, but one field: each pixel takes the strongest pool
    (no stacked rings), solid warm steps inside and an ordered dither only in the thin outer band."""
    a = np.asarray(out).copy()
    colours = np.array([c[:3] for c in pal], float)
    warm = np.array((238, 196, 104), float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    thr = ko.BAYER[yy % 8, xx % 8]
    f = np.zeros(yy.shape)
    for cx, cy, rx, ry, s in pools:
        f = np.maximum(f, np.clip(1 - np.hypot((xx - cx) / rx, (yy - cy) / ry), 0, 1) * s)
    m = mask & (f > 0) & ((f > 0.16) | (f / 0.16 * 0.9 > thr))
    t = np.where(f > 0.6, 0.5, np.where(f > 0.36, 0.36, np.where(f > 0.16, 0.24, 0.14)))[m][:, None]
    mix = a[..., :3][m].astype(float) * (1 - t) + warm * t
    idx = np.abs(mix[:, None, :] - colours[None]).sum(-1).argmin(1)
    a[..., :3][m] = colours[idx].astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


def compose(base, t, pal, dusk=False):
    def dim(a):
        return np.vectorize(ks.step_down)(a).astype(np.uint8) if dusk else a

    out = rgba(dim(base), pal)
    for name, x, y in RUGS:
        a = pic(name, t)
        if name == "runner-v":
            a = a.copy()
            apply_marks(a, x, y)
        out.alpha_composite(rgba(dim(a), pal), (x, y))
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
    stand, glow = [], []
    for name, x, row in BUILT:
        a = pic(name, t)
        im = rgba(a if name in LIT else dim(a), pal)
        stand.append((im, x, (row + 1) * TS, True))
        if name == "dwarf/hearth-wide-lit":  # V6n4: one wide pool over the hearth room, no stacked discs
            glow.append((672, 80, 64, 40, 1.0))
            glow.append((672, 106, 40, 34, 1.0))
        elif name == "dwarf/hearth-lit":  # the hall's one big fire: a tall flame shaped pool down the runner
            glow.append((368, 138, 44, 30, 1.0))
            glow.append((372, 176, 28, 50, 0.95))
            glow.append((372, 214, 16, 36, 0.7))
    human = Image.new("RGBA", (16, 36))
    for layer in ("hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots", "hair-side-part-front"):
        im = kf.person("human-m", [layer])
        if layer.startswith("hair"):  # V6n2: a dark brown human, the Brimmer keeps the ginger
            arr = np.asarray(im).copy()
            for src, dst in HAIR.items():
                arr[(arr[..., :3] == src).all(-1) & (arr[..., 3] > 0), :3] = dst
            im = Image.fromarray(arr, "RGBA")
        human.alpha_composite(im)
    stand.append((human, 21 * TS, 15 * TS - 2, False))  # a caller in the main room
    stand.append((ko.sage_coat(pal), 19 * TS + 8, 15 * TS - 2, False))  # a Brimmer beside, for the scale
    for im, x, ground, prop in sorted(stand, key=lambda s: s[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        if dusk:
            rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    for name, x, y in LATE:
        out.alpha_composite(rgba(pic(name, t), pal), (x, y))  # the plaque's marks stay lit
    lamps = []
    for x, y in LAMPS:
        im = rgba(t["lamp-lit" if dusk else "lamp"], pal)
        if x > 384:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        lamps.append((im, x, y))
        glow.append((x + 8, y + 12, 22, 22, 1.0))
        fy = (y + 12) // TS
        while fy < H and G[fy, (x + 8) // TS] in (WALL, SCROLL_GID):
            fy += 1
        glow.append((x + 8, fy * TS + 8, 30, 22, 1.0))  # one soft pool on the floor below the lamp
    if dusk:
        cur = np.asarray(out)
        floor = (cur == floor_layer).all(-1) & (cur[..., 3] > 0)
        void = np.array(pal[ks.VOID][:3])
        floor &= np.abs(cur[..., :3].astype(int) - void).sum(-1) > 0
        kw.darken(out, pal, 0.85)
        rim = np.zeros(floor.shape, bool)  # the settle fronts and the log rack catch the hearth's light too
        for name, x, row in BUILT:
            if name in ("brimmer/settle-2", "settle-b", "brimmer/log-rack-low"):
                im = rgba(pic(name, t), pal)
                al = np.zeros(floor.shape, bool)
                al[(row + 1) * TS - im.height:(row + 1) * TS, x:x + im.width] = np.asarray(im)[..., 3] > 0
                rim |= al
        wash2(out, pal, glow, floor | rim)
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


EXTRA = ["herb-shelf-hall", "chimney-breast", "floor-hall-rush", "floor-hall-planks", "floor-hall-slate"]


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
    ImageDraw.Draw(big).text((8, 6), "V6n4: restored hall pieces (8x)", fill=(235, 225, 205, 255))
    return big


def main():
    pal = px.variant_palette("home")
    global G, H
    g, w, h = load()
    G, H = g, h
    t = tiles_all()
    base = shell(g, w, h, t)
    day = compose(base.copy(), t, pal)
    dusk = compose(base.copy(), t, pal, dusk=True)
    os.makedirs(REVIEW, exist_ok=True)
    kw.framed(day, "Village hall restored, kingdom stone, V6n4 key frame (3x)").save(
        os.path.join(REVIEW, "v6n4-hall-3x.png"))
    kw.framed(dusk, "Village hall restored at dusk: lamps and fires lit, night glass, V6n4 (3x)").save(
        os.path.join(REVIEW, "v6n4-hall-dusk-3x.png"))
    set_sheet(t, pal).save(os.path.join(REVIEW, "v6n4-set-8x.png"))
    d, n = kw.grey(day, pal), kw.grey(dusk, pal)
    print(f"v6n4 hall: day median grey {d[2]:.0f} (quartiles {d[1]:.0f} to {d[3]:.0f}), "
          f"dusk median grey {n[2]:.0f} (quartiles {n[1]:.0f} to {n[3]:.0f})")


if __name__ == "__main__":
    main()
