"""I2d1 (note 135 ruling 3): the twenty coverings, wallpaper and flooring, two a people each.

Wallpapers are 16 by 48 face strips (3 rows tall, tile left to right: wallpaper covers the whole
face, never the cap, note 133). Floors are 48 by 48 blocks cut in ninths like the sandstone
flags, and tile on every edge (every pattern is periodic, so any block joins any other). One
indexed PNG each in this folder, named by decor id (`src/content/decor.json`). Structure pass
from a seed only. The I2d2 shape pass (2026-12-13) has since redrawn the PNGs by hand: the PNGs
in this folder are now the source and this seed is frozen (it refuses to overwrite; `--force`
reseeds and loses the shape pass, so do not use it). The functions below are the I2d1 seed only.

    python3 art-source/interiors/coverings/seed_coverings.py
    python3 art-source/interiors/coverings/export_coverings.py   # into art/interiors/

Palette: the warm `home` look of `art/interiors/interior-human-16x16.png`; human = cream and
oak, elf = leaf green and pale birch, wizard = wool violet with gold and silver, halfling =
earth, amber and thatch, dwarf = stone, silver and gold.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

FROZEN = True  # I2d2 done, the PNGs are the source; the seed refuses to overwrite PNGs that exist; --force reseeds and loses the hand pass


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


O = I("timber", 0)
CR = lambda s: I("cream", s)  # noqa: E731
OAK = lambda s: I("siding", s)  # noqa: E731
LF = lambda s: I("leaf", s)  # noqa: E731
WL = lambda s: I("wool", s)  # noqa: E731
GD = lambda s: I("gold", s)  # noqa: E731
SV = lambda s: I("silver", s)  # noqa: E731
ST = lambda s: I("stone", s)  # noqa: E731
DT = lambda s: I("dirt", s)  # noqa: E731
TH = lambda s: I("thatch", s)  # noqa: E731
AM = lambda s: I("amber", s)  # noqa: E731
FR = lambda s: I("fruit", s)  # noqa: E731
BL = lambda s: I("bloom", s)  # noqa: E731
TM = lambda s: I("timber", s)  # noqa: E731


def put(a, x, y, v):
    """One pixel, wrapped, so a motif crossing an edge tiles."""
    a[y % a.shape[0], x % a.shape[1]] = v


# ---- wallpapers: 48 rows by 16 columns ----------------------------------------------
def strip(base, top, skirt):
    """The common face: a shaded line under the cap, the field, a skirting at the foot."""
    a = np.full((48, 16), base, np.uint8)
    a[0:2] = top
    a[43] = skirt[0]
    a[44:47] = skirt[1]
    a[47] = O
    return a


def wp_linen():
    a = strip(CR(3), CR(2), (CR(4), OAK(3)))
    for x in range(0, 16, 2):
        a[2:43, x] = CR(4)
    for y in range(6, 43, 12):
        a[y, :] = CR(2)
    return a


def wp_sprig():
    a = strip(CR(3), CR(2), (CR(4), OAK(3)))
    for (x, y) in [(4, 10), (12, 22), (4, 34)]:
        for i in range(4):
            put(a, x, y + i, LF(2))
        put(a, x - 1, y + 1, LF(3))
        put(a, x + 1, y, LF(3))
        put(a, x - 1, y + 3, LF(3))
        put(a, x, y - 1, FR(2))
    return a


def wp_moss():
    a = strip(LF(3), LF(2), (LF(4), OAK(3)))
    for x in range(0, 16, 8):
        a[2:43, x + 3:x + 5] = LF(4)
    rng = np.random.default_rng(21)
    for _ in range(26):
        put(a, int(rng.integers(0, 16)), int(rng.integers(3, 43)), LF(2))
    return a


def wp_fern():
    a = strip(LF(4), LF(3), (LF(5), OAK(3)))
    for y in range(8, 38):
        put(a, 8, y, LF(1))
    for i, y in enumerate(range(10, 36, 4)):
        w = 4 - abs(i - 3) // 2
        for d in range(1, w + 1):
            put(a, 8 - d, y + d // 2, LF(2))
            put(a, 8 + d, y + d // 2, LF(2))
    return a


def wp_stars():
    a = strip(WL(1), WL(0), (WL(2), OAK(2)))
    for (x, y) in [(3, 8), (11, 17), (5, 27), (13, 36), (8, 4), (1, 22)]:
        put(a, x, y, GD(4))
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            put(a, x + dx, y + dy, GD(2))
    for (x, y) in [(8, 13), (2, 15), (14, 30), (9, 40), (6, 33)]:
        put(a, x, y, GD(3))
    return a


def wp_runes():
    a = strip(WL(2), WL(1), (WL(3), OAK(2)))
    for y in range(2, 43):
        for x in range(16):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                a[y, x] = WL(3)
            if (x % 8 == 0) and (y % 8 == 0):
                a[y, x] = SV(4)
    return a


def wp_burrow():
    a = strip(DT(3), DT(2), (DT(4), TH(3)))
    for y in range(7, 43, 8):
        a[y, :] = DT(2)
        a[y + 1, :] = DT(4)
    for i, y in enumerate(range(2, 43, 8)):
        a[y:y + 7, (i * 6) % 16] = DT(2)
    rng = np.random.default_rng(31)
    for _ in range(18):
        put(a, int(rng.integers(0, 16)), int(rng.integers(3, 43)), DT(4))
    return a


def wp_daisy():
    a = strip(AM(3), AM(2), (AM(4), OAK(3)))
    for (x, y) in [(4, 12), (12, 28)]:
        for dx, dy in [(0, -2), (0, 2), (-2, 0), (2, 0), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
            put(a, x + dx, y + dy, BL(2))
        put(a, x, y, FR(3))
        for i in range(3, 8):
            put(a, x, y + i, LF(2))
    return a


def wp_ashlar():
    a = strip(ST(3), ST(2), (ST(4), ST(1)))
    for course, y in enumerate(range(2, 43, 8)):
        a[min(y + 7, 42), :] = ST(1)
        a[y, :] = ST(4)
        off = 0 if course % 2 == 0 else 8
        a[y:min(y + 8, 43), off % 16] = ST(1)
    return a


def wp_ironband():
    a = strip(ST(2), ST(1), (ST(3), ST(1)))
    a[2:43, 6] = ST(0)
    a[2:43, 7:9] = SV(3)
    a[2:43, 7] = SV(4)
    a[2:43, 9] = ST(0)
    for y in range(6, 43, 8):
        put(a, 7, y, GD(3))
        put(a, 8, y, GD(2))
    return a


# ---- floors: 48 by 48 ---------------------------------------------------------------
def floor_planks():
    a = np.full((48, 48), OAK(4), np.uint8)
    rng = np.random.default_rng(41)
    for r, off in enumerate([0, 14, 30, 8]):
        y0 = r * 12
        a[y0, :] = OAK(2)
        a[y0 + 1, :] = OAK(5)
        for jx in (off, off + 24):
            a[y0:y0 + 12, jx % 48] = OAK(2)
        for _ in range(10):
            x, y = int(rng.integers(0, 48)), y0 + int(rng.integers(3, 11))
            put(a, x, y, OAK(3))
            put(a, x + 1, y, OAK(3))
    return a


def floor_checker():
    a = np.zeros((48, 48), np.uint8)
    for y in range(48):
        for x in range(48):
            dark = ((x // 8) + (y // 8)) % 2
            a[y, x] = FR(2) if dark else CR(4)
            if x % 8 == 0 or y % 8 == 0:
                a[y, x] = FR(1) if dark else CR(3)
    return a


def floor_birch():
    a = np.full((48, 48), CR(3), np.uint8)
    rng = np.random.default_rng(43)
    for c in range(0, 48, 8):
        a[:, c] = CR(1)
        a[:, c + 1] = CR(4)
    for r, off in enumerate([0, 20, 8, 32, 14, 26]):
        for x in range(r % 2, 48, 8):
            put(a, x + 3, off + r * 8, CR(1))
    for _ in range(26):
        x, y = int(rng.integers(0, 48)), int(rng.integers(0, 48))
        put(a, x, y, TM(3))
    return a


def floor_leaf():
    a = np.full((48, 48), LF(3), np.uint8)
    rng = np.random.default_rng(45)
    for _ in range(70):
        x, y = int(rng.integers(0, 48)), int(rng.integers(0, 48))
        v = [LF(2), LF(4), LF(2), DT(2)][int(rng.integers(0, 4))]
        for dx, dy in [(0, 0), (1, 0), (0, 1), (-1, 0)]:
            put(a, x + dx, y + dy, v)
    for _ in range(8):
        put(a, int(rng.integers(0, 48)), int(rng.integers(0, 48)), BL(2))
    return a


def floor_starlit():
    a = np.full((48, 48), WL(1), np.uint8)
    a[::16, :] = WL(0)
    a[:, ::16] = WL(0)
    a[1::16, :] = WL(2)
    a[:, 1::16] = WL(2)
    for (x, y) in [(6, 7), (22, 5), (38, 12), (10, 26), (27, 30), (42, 40), (14, 44), (35, 22)]:
        put(a, x, y, GD(4))
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            put(a, x + dx, y + dy, GD(1))
    return a


def floor_rune():
    a = np.zeros((48, 48), np.uint8)
    for y in range(48):
        for x in range(48):
            d = abs(x % 24 - 12) + abs(y % 24 - 12)
            a[y, x] = WL(3) if d < 11 else WL(2)
            if d == 11:
                a[y, x] = SV(3)
            if d == 0:
                a[y, x] = SV(4)
    return a


def floor_earth():
    a = np.full((48, 48), DT(3), np.uint8)
    rng = np.random.default_rng(47)
    for _ in range(120):
        put(a, int(rng.integers(0, 48)), int(rng.integers(0, 48)),
            [DT(2), DT(4), DT(2)][int(rng.integers(0, 3))])
    for _ in range(9):
        x, y = int(rng.integers(0, 48)), int(rng.integers(0, 48))
        put(a, x, y, ST(3))
        put(a, x + 1, y, ST(2))
    return a


def floor_rush():
    a = np.zeros((48, 48), np.uint8)
    for y in range(48):
        for x in range(48):
            row = y // 3
            a[y, x] = TH(4) if (row % 2 == 0) else TH(3)
            if (x + 4 * row) % 12 == 0:
                a[y, x] = TH(2)
        if y % 12 == 0:
            a[y, :] = TH(2)
    return a


def floor_slate():
    a = np.full((48, 48), ST(1), np.uint8)
    rng = np.random.default_rng(49)
    for r, (off, w) in enumerate([(0, 16), (8, 24), (20, 16), (4, 24)]):
        y0 = r * 12
        x = off
        while x < off + 48:
            body = ST(int(rng.integers(2, 4)))
            for yy in range(y0 + 1, y0 + 12):
                for xx in range(x + 1, x + w):
                    put(a, xx, yy, body)
            for xx in range(x + 1, x + w - 1):
                put(a, xx, y0 + 1, ST(4))
            x += w
    return a


def floor_ironplate():
    a = np.full((48, 48), ST(1), np.uint8)
    for y in range(48):
        for x in range(48):
            lx, ly = x % 24, y % 24
            if lx == 0 or ly == 0:
                continue
            a[y, x] = SV(3)
            if lx == 1 or ly == 1:
                a[y, x] = SV(5)
            if lx == 23 or ly == 23:
                a[y, x] = SV(2)
    for cx in (0, 24):
        for cy in (0, 24):
            for dx, dy in [(4, 4), (19, 4), (4, 19), (19, 19)]:
                put(a, cx + dx, cy + dy, GD(3))
    return a


ALL = {
    "wallpaper-linen": wp_linen, "wallpaper-sprig": wp_sprig, "wallpaper-moss": wp_moss,
    "wallpaper-fern": wp_fern, "wallpaper-stars": wp_stars, "wallpaper-runes": wp_runes,
    "wallpaper-burrow": wp_burrow, "wallpaper-daisy": wp_daisy, "wallpaper-ashlar": wp_ashlar,
    "wallpaper-ironband": wp_ironband,
    "floor-planks": floor_planks, "floor-checker": floor_checker, "floor-birch": floor_birch,
    "floor-leaf": floor_leaf, "floor-starlit": floor_starlit, "floor-rune": floor_rune,
    "floor-earth": floor_earth, "floor-rush": floor_rush, "floor-slate": floor_slate,
    "floor-ironplate": floor_ironplate,
}


def load():
    """The coverings by decor id: 48 by 16 for a wallpaper, 48 by 48 for a floor."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in ALL}


def main():
    done = [n for n in ALL if os.path.exists(os.path.join(HERE, n + ".png"))]
    if (FROZEN or done) and "--force" not in sys.argv:
        sys.exit("the coverings are seeded already and the shape pass owns them (--force reseeds)")
    for n, f in ALL.items():
        px.write_indexed(f(), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(ALL)} coverings to {os.path.relpath(HERE, ROOT)}")


if __name__ == "__main__":
    main()
