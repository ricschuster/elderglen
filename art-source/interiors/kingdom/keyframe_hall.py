"""V6n1 (note 136, V6 rulings 1 to 3): the restored village hall key frame in the kingdom stone set.

    python3 art-source/interiors/kingdom/keyframe_hall.py

Draws the whole `src/content/maps/hall.json` (48 by 25, 3 row top walls) restored, at 3x: the kingdom
stone shell (frozen `face-*`), worn flags in the main room and corridors, and an own floor, hangings and
built-ins per room (ruling 3): rush and green in the Foragers' Shelf, slate and azure in the Larder,
warm boards and the big hearth in the Hearth, dressed flags, a rich rug and maroon and gold in the Last
Seat. The hub: the plaque with six marks over the hearth, the tank right of it, the Guests' Board in its
corridor alcove; a scroll at every scroll marker; a room reward object in each room (`seed_hall.py`).
Windows with night glass, lamps lit at dusk with the round pool, a human and a Brimmer on the game's
ground shadow. Writes `art-source/build/review/v6n1-hall-3x.png`, `v6n1-hall-dusk-3x.png` and
`v6n1-set-8x.png` (not committed). The map is not changed.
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
FLOORS = [(FOR, "cov/floor-rush"), (HEA, "cov/floor-planks"), (LAR, "cov/floor-slate"), (SEAT, "dwarf/flag-")]
ARCHES = {(16, 8): "l", (17, 8): "m", (18, 8): "r", (8, 13): "l", (9, 13): "m", (10, 13): "r",
          (11, 13): "l", (12, 13): "m", (13, 13): "r", (37, 13): "l", (38, 13): "m", (39, 13): "r"}
WINDOWS = {(10, 4), (37, 4)}  # (column, floor row below): the back wall of the two north rooms

# wall pieces: name, px x, px y (top)
WALLP = [
    ("hang-forager", 116, 26), ("scroll-forager", 64, 42),
    ("hang-hearth", 612, 26), ("scroll-hearth", 697, 42),
    ("hang-larder", 124, 266), ("scroll-larder", 64, 282),
    ("banner-seat", 592, 266), ("banner-seat", 624, 266), ("scroll-seat", 688, 282),
    ("banner-hall", 304, 90), ("tank", 414, 88), ("scroll-water", 448, 106),
    ("guests-board", 528, 154), ("scroll-guests", 560, 170), ("reward-guests", 576, 170),
]
LATE = [("plaque", 324, 94)]  # over the hearth's hood: mounted on the chimney breast
WINP = [(10 * TS, 16), (37 * TS, 16)]
LAMPS = [(144, 30), (272, 94), (496, 94), (64, 174), (224, 174), (672, 174), (146, 270), (704, 270), (672, 254)]
# rugs: name, px x, px y
RUGS = [("runner-v", 368, 144), ("runner-v", 368, 240), ("kingdom/mat-rush", 280, 280), ("kingdom/mat-rush", 408, 280),
        ("kingdom/mat-rush", 640, 88), ("rug-seat", 608, 312)]
# standing: name, px x, foot row
BUILT = [
    ("elf/herb-shelf-0", 48, 4), ("reward-forager", 84, 3), ("brimmer/trestle-table", 80, 7),
    ("brimmer/potting-bench-0", 128, 9), ("elf/plant-stand", 160, 6),
    ("dwarf/hearth-wide-lit", 648, 3), ("brimmer/settle-2", 600, 6), ("brimmer/settle-2", 680, 6),
    ("brimmer/log-rack-low", 592, 9), ("reward-hearth", 694, 8),
    ("brimmer/klarder", 48, 19), ("kingdom/crock-shelf-a", 160, 19), ("kingdom/crock-shelf-b", 144, 23),
    ("brimmer/cask-stack", 112, 23), ("kingdom/sack-stack", 48, 23), ("reward-larder", 100, 21),
    ("high-seat", 600, 19), ("reward-seat", 694, 20),
    ("kingdom/crates-c", 264, 8), ("dwarf/hearth-lit", 352, 8), ("reward-water", 464, 7), ("ledger-stand", 480, 7),
    ("herb-stall", 312, 12), ("kingdom/bench", 280, 17), ("kingdom/bench", 408, 17),
]
LIT = {"dwarf/hearth-wide-lit": 44, "dwarf/hearth-lit": 34}  # lit built-ins and their pool radius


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
    t["runner-v"] = np.rot90(t["rug-runner"]).copy()  # the Outpost runner turned to run door to hearth
    for n in "abcd":
        pic("dwarf/flag-" + n, t)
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
                return cut(pic(name, t), x, y)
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
    return out


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def compose(base, t, pal, dusk=False):
    def dim(a):
        return np.vectorize(ks.step_down)(a).astype(np.uint8) if dusk else a

    out = rgba(dim(base), pal)
    for name, x, y in RUGS:
        out.alpha_composite(rgba(dim(pic(name, t)), pal), (x, y))
    for x, y in WINP:
        out.alpha_composite(rgba(t["window-night" if dusk else "window"], pal), (x, y))
    for name, x, y in WALLP:
        out.alpha_composite(rgba(dim(pic(name, t)), pal), (x, y))
    floor_layer = np.asarray(out).copy()
    stand, glow = [], []
    for name, x, row in BUILT:
        a = pic(name, t)
        im = rgba(a if name in LIT else dim(a), pal)
        stand.append((im, x, (row + 1) * TS, True))
        if name in LIT:
            glow.append((x + im.width / 2, (row + 1) * TS - 14, LIT[name]))
    human = kf.person("human-m", ["hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-side-part-front"])
    stand.append((human, 21 * TS, 15 * TS - 2, False))  # a caller in the main room
    stand.append((ko.sage_coat(pal), 26 * TS + 4, 15 * TS - 2, False))  # a Brimmer beside, for the scale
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
        glow.append((x + 8, y + 12, 26))
    if dusk:
        cur = np.asarray(out)
        floor = (cur == floor_layer).all(-1) & (cur[..., 3] > 0)
        void = np.array(pal[ks.VOID][:3])
        floor &= np.abs(cur[..., :3].astype(int) - void).sum(-1) > 0
        kw.darken(out, pal, 0.85)
        kw.wash(out, pal, glow, floor)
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


def set_sheet(t, pal):
    names = sh.NAMES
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
    ImageDraw.Draw(big).text((8, 6), "V6n1: restored hall pieces (8x)", fill=(235, 225, 205, 255))
    return big


def main():
    pal = px.variant_palette("home")
    g, w, h = load()
    t = tiles_all()
    base = shell(g, w, h, t)
    day = compose(base.copy(), t, pal)
    dusk = compose(base.copy(), t, pal, dusk=True)
    os.makedirs(REVIEW, exist_ok=True)
    kw.framed(day, "Village hall restored, kingdom stone, V6n1 key frame (3x)").save(
        os.path.join(REVIEW, "v6n1-hall-3x.png"))
    kw.framed(dusk, "Village hall restored at dusk: lamps and fires lit, night glass, V6n1 (3x)").save(
        os.path.join(REVIEW, "v6n1-hall-dusk-3x.png"))
    set_sheet(t, pal).save(os.path.join(REVIEW, "v6n1-set-8x.png"))
    d, n = kw.grey(day, pal), kw.grey(dusk, pal)
    print(f"v6n1 hall: day median grey {d[2]:.0f} (quartiles {d[1]:.0f} to {d[3]:.0f}), "
          f"dusk median grey {n[2]:.0f} (quartiles {n[1]:.0f} to {n[3]:.0f})")


if __name__ == "__main__":
    main()
