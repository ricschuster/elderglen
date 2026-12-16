"""V6n1 (note 136, V6 ruling 3): new pieces for the restored village hall in kingdom stone.

    python3 art-source/interiors/kingdom/seed_hall.py          # first seed; refuses once PNGs exist
    python3 art-source/interiors/kingdom/seed_hall.py --force  # reseed (loses hand work)

FROZEN = True: a shape pass (V6n2) follows. The kingdom shell, flags, lamps and windows (`seed.py`),
the steward's pieces and the other sets (Brimmer, dwarf, elf, coverings) are reused as they are; only
what the hall needs and no set has is drawn here, in this folder. No Latin letters: emblems and marks.

- Hangings (one per restored room, ruling 3): `hang-forager` (green, a leaf), `hang-larder` (azure,
  a sheaf), `hang-hearth` (red and amber, a flame), `banner-seat` (maroon and gold, a crown seat),
  `banner-hall` (the outside's cloth red, the ring of six marks) for the main room.
- `rug-seat` (80x64): the Last Seat's rich rug, maroon field, gold border, lozenges, fringe.
- Scrolls (16x20, one per room, its ribbon in the room colour): `scroll-forager`, `-larder`,
  `-hearth`, `-seat`, `-water`, `-guests`.
- Hub: `plaque` (88x16, six lit marks, note 40 decision 7), `tank` (36x40, decision 8),
  `guests-board` (32x32), `ledger-stand` (16x32), `herb-stall` (32x32, Old Greencoat's stall).
- Room rewards (note 40 decision 4, placeholders): `reward-forager` (a seed basket), `reward-larder`
  (a glass cloche, the greenhouse), `reward-water` (a model ferry), `reward-hearth` (a cart wheel),
  `reward-guests` (a ribbon garland), `reward-seat` (a keystone, the bridge).
- `high-seat` (32x40): the Last Seat's carved oak chair.
"""
import importlib.util
import os
import sys

import numpy as np

FROZEN = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
_spec = importlib.util.spec_from_file_location("kseed", os.path.join(HERE, "seed.py"))
ks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ks)
px = ks.px
O, K, Sd, Au, Am, Cl, Cr, Th, Bk, Gl, Az, Lw, box = (ks.O, ks.K, ks.Sd, ks.Au, ks.Am, ks.Cl, ks.Cr, ks.Th, ks.Bk,
                                                    ks.Gl, ks.Az, ks.Lw, ks.box)


def Gn(s):
    return ks.I("lawn", s)  # the foragers' green


def Wa(s):
    return ks.I("water", s)


def Bl(s):
    return ks.I("blossom", s)


# emblems: x main, y second, z third tone (colours given per use)
LEAF = ["...x...", "..xxx..", ".xxyxx.", ".xxyxx.", "xxxyxxx", ".xxyxx.", "..xyx..", "...y...", "...y..."]
SHEAF = ["x.x.x", "x.x.x", "xxxxx", ".xxx.", "yyyyy", ".xxx.", "x.x.x", "x...x"]
FLAME = ["...x...", "...xx..", "..xxx.x", ".xxyxxx", ".xyyyx.", "xxyzyxx", "xyyzzyx", ".xyzzy.", "..xxxx."]
CROWN = ["x..x..x", "xx.x.xx", "xxxxxxx", "xyyxyyx", "xxxxxxx"]
RING6 = ["..x.x..", ".......", "x.....x", ".......", "x.....x", ".......", "..x.x.."]
WAVE = [".xx..xx.", "x..xx..x", ".xx..xx.", "x..xx..x"]
RINGS = [".xx.xx.", "x..x..x", "x..x..x", ".xx.xx."]


def stamp(a, x0, y0, pat, tones):
    for dy, row in enumerate(pat):
        for dx, c in enumerate(row):
            if c in tones:
                a[y0 + dy, x0 + dx] = tones[c]


def rod(a, w):
    a[0:3, 0:w] = O
    a[1, 1:w - 1] = Sd(3)
    a[0:3, 0] = a[0:3, w - 1] = Au(2)  # brass knobs


def hanging(w, h, field, dark, light, border, emblem, tones, tail="fringe"):
    """A wall hanging on an oak rod: a field with a woven border, an emblem, a fringe or a pointed tail."""
    a = np.zeros((h, w), np.uint8)
    body = h - 5 if tail != "fringe" else h - 3
    box(a, 1, 2, w - 2, body, field)
    for y in range(4, body, 2):  # a soft weave: every other row a step darker at the edges
        a[y, 2] = a[y, w - 3] = dark
    a[3:body, 3] = a[3:body, w - 4] = border
    a[3, 3:w - 3] = a[body - 2, 3:w - 3] = border
    a[4, 4:w - 4] = light  # the light catching the top fold
    ex = (w - len(emblem[0])) // 2
    ey = 4 + (body - 4 - len(emblem)) // 2
    stamp(a, ex, ey, emblem, tones)
    if tail == "fringe":
        for x in range(2, w - 2, 2):
            a[body + 1:h, x] = border
    else:  # a pointed (swallow) tail
        for k in range(5):
            a[body + k, 1 + k:w // 2 - k - 0] = 0
            a[body + k, w // 2 + k:w - 1 - k] = 0
            a[body + k, 1 + k] = a[body + k, w - 2 - k] = O
            a[body + k, w // 2 - k - 1] = a[body + k, w // 2 + k] = O
        for k in range(5):
            for x in range(2 + k, w // 2 - k - 1):
                a[body + k, x] = field
            for x in range(w // 2 + k + 1, w - 2 - k):
                a[body + k, x] = field
    rod(a, w)
    return a


def rug_seat():
    w, h = 80, 64
    a = np.full((h, w), Cl(1), np.uint8)
    a[:, 0:3] = a[:, w - 3:] = 0
    for y in range(0, h, 2):  # fringe at the short ends
        a[y, 0:3] = Cr(3)
        a[y, w - 3:] = Cr(3)
    box(a, 3, 0, w - 4, h - 1, Cl(1))
    a[2:h - 2, 5] = a[2:h - 2, w - 6] = Au(3)
    a[2, 5:w - 5] = a[h - 3, 5:w - 5] = Au(3)
    a[4:h - 4, 7] = a[4:h - 4, w - 8] = Cr(2)
    a[4, 7:w - 7] = a[h - 5, 7:w - 7] = Cr(2)
    for cx in range(18, w - 12, 15):  # a row of lozenges down the middle field
        for cy in (20, 43):
            for d in range(7):
                for s in (-1, 1):
                    a[cy - 7 + d, cx + s * d] = Au(2)
                    a[cy + 7 - d, cx + s * d] = Au(2)
            a[cy, cx] = Cl(3)
            a[cy - 1:cy + 2, cx - 1:cx + 2] = Cl(3)
    a[31:33, 10:w - 10] = Cl(2)  # the centre line
    return a


def scroll(ribbon, mark):
    """16x20: a hung paper scroll: oak rods top and bottom, ruled marks, a ribbon in the room's colour."""
    a = np.zeros((20, 16), np.uint8)
    a[0:3, 1:15] = O
    a[1, 2:14] = Sd(3)
    box(a, 3, 2, 12, 16, Cr(4))
    a[3:16, 11] = Cr(3)
    for y in (5, 7, 9, 13):
        for x in range(5, 10, 2):
            a[y, x] = Sd(2)  # ticks, no letters
    stamp(a, 6, 10, mark, {"x": ribbon})
    a[17:20, 2:14] = O
    a[18, 3:13] = Sd(3)
    a[2:7, 13] = ribbon
    a[6:9, 14] = ribbon
    return a


def plaque():
    """88x16: an oak board in a gold frame with six round settings, all lit (the hall restored)."""
    a = np.zeros((16, 88), np.uint8)
    box(a, 0, 0, 87, 15, Sd(2))
    a[1, 1:87] = Au(3)
    a[14, 1:87] = Au(1)
    a[2:14, 1] = Au(2)
    a[2:14, 86] = Au(2)
    centres = [Gn(4), Az(3), Wa(5), Am(3), Bl(1), Cl(3)]
    for i, c in enumerate(centres):
        cx = 9 + i * 14
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d = dx * dx + dy * dy
                if d <= 16:
                    a[8 + dy, cx + dx] = O if d > 10 else Au(4) if d > 5 else c
        a[6, cx - 1] = Lw(6)  # the glint
    return a


def tank():
    """36x40: the water room's tank, a stone cistern with a glass front, weed and two fish."""
    a = np.zeros((40, 36), np.uint8)
    box(a, 0, 3, 35, 39, K(2))
    a[0:4, 0:36] = O
    a[1:3, 1:35] = Sd(3)
    a[1, 1:35] = Sd(4)
    a[4:38, 1:4] = K(3)
    a[4:38, 32:35] = K(1)
    a[34:39, 1:35] = K(2)
    a[35, 1:35] = K(3)
    box(a, 4, 6, 31, 33, Wa(4))
    for y in range(7, 33):
        a[y, 5:31] = Wa(5) if y < 11 else Wa(4) if y < 22 else Wa(3)
    a[8:31, 7] = Lw(5)  # a glint down the glass
    for x, h in ((10, 9), (12, 13), (24, 10), (27, 15), (29, 7)):  # weed
        for k in range(h):
            a[32 - k, x + (1 if (k // 3) % 2 else 0)] = Gn(3) if k % 2 else Gn(2)
    stamp(a, 14, 14, [".xx.x", "xxxxx", ".xx.x"], {"x": Am(3)})
    stamp(a, 20, 23, ["x.xx.", "xxxxx", "x.xx."], {"x": Au(3)})
    a[6, 4:32] = Wa(6)  # the water line
    return a


def guests_board():
    a = np.zeros((32, 32), np.uint8)
    box(a, 0, 0, 31, 31, Sd(2))
    a[1, 1:31] = Sd(4)
    box(a, 2, 7, 29, 29, Th(2))
    box(a, 8, 1, 23, 6, Sd(3))
    stamp(a, 12, 2, RINGS, {"x": Au(4)})
    slips = [(4, 9, 11, 17, Cr(4)), (14, 9, 21, 15, Cr(3)), (23, 10, 28, 19, Cr(4)), (5, 20, 13, 27, Cr(3)),
             (16, 18, 25, 27, Cr(4))]
    for i, (x0, y0, x1, y1, t) in enumerate(slips):
        box(a, x0, y0, x1, y1, t)
        for y in range(y0 + 2, y1 - 1, 2):
            a[y, x0 + 2:x1 - 1:2] = Sd(2)
        a[y0, (x0 + x1) // 2] = Cl(3) if i % 2 else Au(3)  # pins
    return a


def ledger_stand():
    a = np.zeros((32, 16), np.uint8)
    box(a, 0, 2, 15, 11, Sd(3))
    box(a, 1, 1, 14, 8, Cr(4))
    a[2:8, 7] = Cr(2)
    for y in (3, 5, 7):
        a[y, 2:6:2] = Sd(2)
        a[y, 9:13:2] = Sd(2)
    a[12:30, 6:10] = O
    a[12:30, 7:9] = Sd(2)
    a[12:30, 7] = Sd(3)
    box(a, 2, 28, 13, 31, Sd(2))
    return a


def herb_stall():
    """32x32: Old Greencoat's stall (the foragers' reward in the main room): a striped awning, a trestle
    with bundles and jars."""
    a = np.zeros((32, 32), np.uint8)
    for x in (2, 29):
        a[4:32, x - 1:x + 1] = Sd(2)
    box(a, 0, 1, 31, 8, Cr(4))
    for x in range(1, 31):
        if (x // 4) % 2:
            a[2:8, x] = Gn(3)
    for x in range(1, 31, 4):
        a[8:10, x:x + 2] = Gn(2) if (x // 4) % 2 else Cr(3)
    box(a, 1, 17, 30, 22, Sd(3))
    a[18, 2:30] = Sd(4)
    for x in (4, 9, 14):  # hung herb bundles
        a[10:15, x] = Gn(4)
        a[11:16, x + 1] = Gn(3)
        a[10, x:x + 2] = Bk(2)
    for x, t in ((19, Am(3)), (23, Cr(3)), (27, Gn(2))):  # jars on the board
        box(a, x - 1, 12, x + 2, 17, t)
        a[12, x - 1:x + 3] = Sd(2)
    a[23:31, 3:29] = 0
    a[23:32, 2:4] = Sd(2)
    a[23:32, 28:30] = Sd(2)
    a[27, 4:28] = Sd(2)
    return a


def high_seat():
    a = np.zeros((40, 32), np.uint8)
    box(a, 5, 0, 26, 26, Sd(2))  # the tall back
    a[1, 6:26] = Sd(4)
    box(a, 8, 3, 23, 22, Sd(1))
    stamp(a, 12, 5, CROWN, {"x": Au(4), "y": Cl(3)})
    a[13:22, 10:22] = Cl(2)  # the back cushion
    a[13, 10:22] = Cl(3)
    box(a, 0, 20, 31, 30, Sd(3))  # arms and seat
    a[21, 1:31] = Sd(4)
    box(a, 5, 23, 26, 29, Cl(2))
    a[24, 6:26] = Cl(3)
    for x in (1, 27):
        box(a, x, 30, x + 3, 39, Sd(2))
    a[31:40, 5:27] = 0
    a[33, 5:27] = Sd(1)
    for x in (0, 31):
        a[19, x] = Au(3)
    return a


def basket():
    a = np.zeros((24, 24), np.uint8)
    box(a, 2, 11, 21, 23, Th(3))
    for y in range(12, 23):
        for x in range(3, 21):
            a[y, x] = Th(4) if (x + y // 2) % 3 == 0 else Th(3) if y % 2 else Th(2)
    a[11, 2:22] = Th(1)
    for x, t, top in ((5, Cr(4), 5), (9, Gn(3), 2), (12, Am(3), 6), (16, Cr(3), 4), (19, Gn(4), 1)):
        box(a, x - 1, top, x + 2, 11, t)
    for x in (7, 14, 18):
        a[1:11, x] = Gn(3)
        a[0:3, x - 1:x + 2] = Gn(4)
    return a


def cloche():
    a = np.zeros((28, 24), np.uint8)
    box(a, 2, 20, 21, 27, K(3))
    a[21, 3:21] = K(4)
    box(a, 8, 14, 15, 20, Am(2))  # the pot
    a[15, 9:15] = Am(3)
    a[8:14, 11] = Gn(3)
    a[8, 9:15] = Gn(4)
    a[10, 12:15] = Gn(4)
    for y in range(2, 20):  # the glass bell outline
        r = 8 if y > 6 else [0, 0, 4, 6, 7, 8, 8][y]
        a[y, 12 - r] = Gl(2)
        a[y, 11 + r] = Gl(1)
    a[1, 10:14] = Gl(2)
    a[0, 11:13] = Gl(3)
    a[4:16, 6] = Lw(6)
    return a


def ferry():
    a = np.zeros((24, 16), np.uint8)
    box(a, 1, 8, 14, 13, Sd(3))  # the flat hull
    a[9, 2:14] = Sd(4)
    a[5:8, 3:13] = Bk(3)
    a[5, 3:13] = Bk(4)
    a[2:8, 8] = Sd(2)
    a[2, 7:10] = Cl(3)
    a[14:22, 7:9] = Sd(2)  # the stand
    box(a, 2, 21, 13, 23, Sd(2))
    return a


def wheel():
    a = np.zeros((24, 24), np.uint8)
    c = 11.5
    for y in range(24):
        for x in range(24):
            d = np.hypot(x - c, y - c)
            if 10.3 < d <= 11.8:
                a[y, x] = K(1)
            elif 8.6 < d <= 10.3:
                a[y, x] = Sd(3) if y < 12 else Sd(2)
            elif d <= 2.8:
                a[y, x] = Bk(2) if d > 1.4 else K(3)
    for k in range(6):
        ang = k * np.pi / 3
        for r in np.arange(2.8, 8.8, 0.5):
            a[int(round(c + r * np.sin(ang))), int(round(c + r * np.cos(ang)))] = Sd(3)
    return a


def garland():
    a = np.zeros((32, 16), np.uint8)
    for y in range(20):
        for x in range(16):
            d = np.hypot(x - 7.5, y - 9.5)
            if 4.5 < d <= 7.5:
                a[y, x] = Gn(4) if (x + y) % 3 == 0 else Gn(3) if d < 6.5 else Gn(2)
    for y in (2, 9, 15):
        a[y, 2 if y != 2 else 7] = Bl(1)
    a[17:20, 6:10] = Cl(3)  # the bow
    for k in range(12):
        a[19 + k, 6 - k // 4] = Cl(3)
        a[19 + k, 9 + k // 5] = Bl(1)
    return a


def keystone():
    a = np.zeros((32, 24), np.uint8)
    box(a, 1, 22, 22, 31, Sd(2))
    a[23, 2:22] = Sd(4)
    a[26, 2:22] = Au(3)
    for y in range(2, 22):
        hw = 10 - (y - 2) // 4
        a[y, 12 - hw:12 + hw] = K(4) if y < 6 else K(3)
        a[y, 12 - hw] = O
        a[y, 11 + hw] = O
        a[y, 11 + hw - 1] = K(2)
    a[1, 2:22] = O
    a[12:15, 10:14] = Au(3)
    return a


def tiles():
    t = {
        "hang-forager": hanging(24, 34, Gn(2), Gn(1), Gn(4), Th(4), LEAF, {"x": Gn(5), "y": Au(3)}),
        "hang-larder": hanging(20, 34, Az(2), Az(1), Az(4), Cr(3), SHEAF, {"x": Au(3), "y": Cr(4)}, tail="point"),
        "hang-hearth": hanging(24, 34, Cl(2), Cl(1), Am(3), Am(3), FLAME,
                               {"x": Am(3), "y": Au(4), "z": Cr(4)}),
        "banner-seat": hanging(16, 36, Cl(0), Cl(0), Cl(2), Au(3), CROWN, {"x": Au(4), "y": Cl(2)}, tail="point"),
        "banner-hall": hanging(16, 34, Cl(2), Cl(1), Cl(3), Cr(3), RING6, {"x": Au(4)}, tail="point"),
        "rug-seat": rug_seat(),
        "plaque": plaque(), "tank": tank(), "guests-board": guests_board(), "ledger-stand": ledger_stand(),
        "herb-stall": herb_stall(), "high-seat": high_seat(),
        "reward-forager": basket(), "reward-larder": cloche(), "reward-water": ferry(),
        "reward-hearth": wheel(), "reward-guests": garland(), "reward-seat": keystone(),
    }
    marks = {"forager": (Gn(3), LEAF[2:6]), "larder": (Az(3), ["x.x", ".x.", "x.x"]),
             "hearth": (Am(3), ["..x", ".xx", "xxx"]), "seat": (Cl(2), CROWN[2:5]),
             "water": (Wa(4), WAVE[:2]), "guests": (Bl(1), RINGS[1:3])}
    for room, (rib, m) in marks.items():
        m = [r[:5] for r in m]
        t["scroll-" + room] = scroll(rib, m)
    return t


NAMES = ["hang-forager", "hang-larder", "hang-hearth", "banner-seat", "banner-hall", "rug-seat", "plaque", "tank",
         "guests-board", "ledger-stand", "herb-stall", "high-seat", "reward-forager", "reward-larder",
         "reward-water", "reward-hearth", "reward-guests", "reward-seat"] + [
    "scroll-" + r for r in ("forager", "larder", "hearth", "seat", "water", "guests")]


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("seed_hall.py: %d PNGs already exist and are the source now (use --force)" % len(there))
    if FROZEN and "--force" in sys.argv and there:
        print("--force: reseeding over existing hand work")
    t = tiles()
    for n in NAMES:
        px.write_indexed(t[n], os.path.join(HERE, n + ".png"))
    print("wrote %d pictures to %s" % (len(NAMES), os.path.relpath(HERE, ROOT)))


if __name__ == "__main__":
    main()
