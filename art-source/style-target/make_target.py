# Style target mock-up (note 99): one farm start corner and one villager, painted from a
# draft palette, rendered twice: A outline all round (Stardew, from memory), B outline one
# step lighter on the lit top and left. Run: python3 make_target.py (writes PNGs here).
import numpy as np
from PIL import Image, ImageDraw, ImageFont

T = 16
GW, GH = 20, 12
PW, PH = GW * T, GH * T
rng = np.random.default_rng(11)


def hx(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


# Draft palette. Each ramp: tone 0 (darkest, cool) .. 4 (lightest, warm).
LAND = {  # ring 1 land palette: would be swapped per ring or region
    "grass": ["#1a4034", "#2b6a3e", "#4a9a3c", "#7cc044", "#bfe466"],
    "leaf": ["#16302e", "#255638", "#3a823a", "#62ac3e", "#a8dc58"],
    "soil": ["#3a2430", "#5a3934", "#7a5238", "#9c6d45", "#bc8c5a"],
    "path": ["#5a3f3a", "#8e6a48", "#b8945e", "#dcbc80", "#f4e2b0"],
    "wood": ["#3a2128", "#6a3e2e", "#9a6236", "#c88a48", "#ecc06c"],
    "stone": ["#2d2e45", "#4b4f66", "#767c8a", "#a8aeb2", "#e2e4d6"],
    "roof": ["#3a1a2a", "#7a2e30", "#b44a34", "#e0703e", "#ffa45c"],
    "water": ["#1c2d58", "#294e86", "#3a78b2", "#64b0d8", "#b4e6f0"],
    "plaster": ["#58484c", "#8a786c", "#bcaa8e", "#e2d2ac", "#fff4d4"],
}
CORE = {  # shared in every ring: people, cloth, accents
    "skin": ["#4a2a2e", "#8a4e44", "#c27a5e", "#e6a682", "#f7d0aa"],
    "hair": ["#2c1826", "#58283a", "#8a3e30", "#b6623a", "#d88e4e"],
    "cloth": ["#20264a", "#33406e", "#4a62a0", "#6e8cc4", "#a6c0e0"],
    "pink": ["#5a2240", "#9a3a5a", "#d8607a", "#f08ea2", "#fbc4cc"],
    "gold": ["#5a3a1e", "#9a6a22", "#d8a432", "#f2d24c", "#fff2a6"],
    "red": ["#4a1a2a", "#8a2630", "#c63c36", "#e66a48", "#f6a070"],
}
RAMPS = {k: [hx(c) for c in v] for k, v in {**LAND, **CORE}.items()}
NAMES = list(RAMPS)
MID = {n: i for i, n in enumerate(NAMES)}
LOOKUP = {RAMPS[n][t]: (n, t) for n in NAMES for t in range(5)}
# Ink: near black, tinted per family (no pure black). Tone -1 in any ramp.
INK = {"warm": hx("#26121c"), "cool": hx("#121a2e"), "green": hx("#0e221c")}
FAM = {n: "green" if n in ("grass", "leaf") else "cool" if n in ("stone", "water", "cloth") else "warm" for n in NAMES}


def col(n, t):
    if t < 0:
        return INK[FAM[n]]
    return RAMPS[n][min(4, t)]


# ---------------------------------------------------------------- masks
def shift(m, dx, dy):
    h, w = m.shape
    out = np.empty_like(m)
    ys = np.clip(np.arange(h) - dy, 0, h - 1)
    xs = np.clip(np.arange(w) - dx, 0, w - 1)
    return m[np.ix_(ys, xs)]


def disc(r):
    return [(dx, dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1) if dx * dx + dy * dy <= r * r + 1]


def dilate(m, r):
    o = np.zeros_like(m)
    for dx, dy in disc(r):
        o |= shift(m, dx, dy)
    return o


def erode(m, r):
    o = np.ones_like(m)
    for dx, dy in disc(r):
        o &= shift(m, dx, dy)
    return o


def smooth(m, r=3):
    m = dilate(erode(m, r), r)
    return erode(dilate(m, r), r)


def cells_mask(rows, ch):
    m = np.zeros((PH, PW), bool)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in ch:
                m[y * T:(y + 1) * T, x * T:(x + 1) * T] = True
    return m


MAP = [
    "HHHHHHH.............",
    "HHHHHHH.............",
    "HHHHHHH.............",
    "HHHHHHH.............",
    "..PPPPPPP...........",
    "..PPPPPPP...........",
    ".....P...P..........",
    ".SSSSSS...P.........",
    ".SSSSSS....P..WWWWWW",
    ".SSSSSS.....PPDDWWWW",
    ".SSSSSS......WWWWWWW",
    "............WWWWWWWW",
]
assert all(len(r) == GW for r in MAP) and len(MAP) == GH

yy, xx = np.mgrid[0:PH, 0:PW]
path = cells_mask(MAP, "P")
# 45 degree run (9,6)->(12,9): a band one tile wide, then the cells; joint at the plaza
# corner stays a one tile step joined by a neck (note 115 painter rule).
u = xx - yy
c0 = (9 * T + 8) - (6 * T + 8)
v = xx + yy
band = (np.abs(u - c0) <= 12) & (v >= (9 * T + 8) + (6 * T + 8)) & (v <= (12 * T + 8) + (9 * T + 8))
path |= band
path |= (xx - 9 * T) ** 2 + (yy - 6 * T) ** 2 <= 36  # neck where plaza corner meets the run
path = smooth(path, 3)
soil = smooth(cells_mask(MAP, "S"), 2)
water = smooth(cells_mask(MAP, "WD"), 4)
dock = cells_mask(MAP, "D")

# ---------------------------------------------------------------- ground
img = np.zeros((PH, PW, 3), np.uint8)


def paint(mask, n, t):
    img[mask] = col(n, t)


paint(np.ones((PH, PW), bool), "grass", 2)
# grass: clusters, not noise. Dark clumps, then tufts with a shadow under them.
for _ in range(70):
    x, y = rng.integers(0, PW), rng.integers(0, PH)
    r = rng.integers(2, 4)
    m = (xx - x) ** 2 + ((yy - y) * 1.6) ** 2 <= r * r
    paint(m, "grass", 1)
for _ in range(12):  # sunlit patches: soft clusters one tone up, a few flecks two up
    x, y = rng.integers(0, PW), rng.integers(0, PH)
    for _ in range(5):
        r = rng.integers(3, 6)
        bx, by = x + rng.integers(-6, 7), y + rng.integers(-4, 5)
        m = (xx - bx) ** 2 + ((yy - by) * 1.5) ** 2 <= r * r
        paint(m, "grass", 3)
grassy = ~dilate(path | soil | water, 2)
for _ in range(14):  # clover: three leaf clusters
    x, y = rng.integers(3, PW - 3), rng.integers(3, PH - 3)
    if grassy[y, x]:
        for dx, dy in [(-1, 0), (1, 0), (0, -1)]:
            img[y + dy, x + dx] = col("grass", 4)
        img[y, x] = col("grass", 3)
        img[y + 1, x] = col("grass", 1)
for gy in range(2, PH, 8):
    for gx in range(2, PW, 8):
        x = gx + rng.integers(-2, 3)
        y = gy + rng.integers(-2, 3)
        if not (0 < x < PW - 4 and 1 < y < PH - 2) or not grassy[y, x] or rng.random() < 0.4:
            continue
        big = rng.random() < 0.3
        for dx, dy, t in [(0, 0, 3), (2, -1, 3), (4, 0, 3), (1, 1, 1), (2, 1, 1), (3, 1, 1)] + (
            [(2, -2, 4), (0, -1, 4)] if big else []
        ):
            if 0 <= x + dx < PW and 0 <= y + dy < PH:
                img[y + dy, x + dx] = col("grass", t)
# flowers in small groups
for _ in range(24):
    x, y = rng.integers(8, PW - 8), rng.integers(8, PH - 8)
    kind = rng.choice(["pink", "gold", "plaster"])
    for _ in range(rng.integers(3, 6)):
        fx, fy = x + rng.integers(-5, 6), y + rng.integers(-4, 5)
        if not grassy[fy, fx]:
            continue
        for dx, dy in [(0, -1), (-1, 0), (1, 0), (0, 1)]:
            img[fy + dy, fx + dx] = col(kind, 4 if kind != "plaster" else 4)
        img[fy, fx] = col("gold", 3) if kind != "gold" else col("red", 3)
        img[fy + 2, fx] = col("grass", 1)

# path: pebbles in clusters, top and left rim in the grass lip's shadow, bottom rim lit
paint(path, "path", 3)
for _ in range(90):
    x, y = rng.integers(0, PW - 3), rng.integers(0, PH - 3)
    if erode(path, 0)[y, x] and path[y + 2, x + 2]:
        img[y, x] = col("path", 4)
        img[y + 1, x] = col("path", 2)
        img[y + 1, x + 1] = col("path", 2)
        if rng.random() < 0.4:
            img[y, x + 1] = col("path", 4)
up_grass = path & ~shift(path, 0, 1)
left_grass = path & ~shift(path, 1, 0)
down_grass = path & ~shift(path, 0, -1)
right_grass = path & ~shift(path, -1, 0)
paint((down_grass | right_grass), "path", 4)
paint(up_grass | left_grass, "path", 1)
paint((shift(up_grass, 0, 1) | shift(left_grass, 1, 0)) & path & ~up_grass & ~left_grass, "path", 2)
lip = dilate(path, 1) & ~path
paint(lip, "grass", 1)
inner_path = erode(path, 3)
for _ in range(16):  # larger stones half sunk in the path
    x, y = rng.integers(2, PW - 5), rng.integers(2, PH - 4)
    if inner_path[y:y + 3, x:x + 4].all():
        img[y, x + 1:x + 3] = col("stone", 4)
        img[y + 1, x:x + 4] = col("stone", 3)
        img[y + 1, x] = col("stone", 4)
        img[y + 2, x + 1:x + 4] = col("path", 1)
edge_in = path & ~erode(path, 2)
ys, xs = np.nonzero(edge_in & (rng.random((PH, PW)) < 0.035))
for y, x in zip(ys, xs):  # grass creeping over the path rim
    for dx, dy, t in [(0, 0, 3), (1, -1, 4), (2, 0, 3), (1, 0, 2)]:
        if 0 <= x + dx < PW and 0 <= y + dy < PH:
            img[y + dy, x + dx] = col("grass", t)

# tilled soil: two furrows a tile, sunken edge
paint(soil, "soil", 2)
for cx, cy in [(1, 8), (2, 8), (4, 9), (5, 9), (6, 9), (1, 10), (2, 10)]:  # watered today
    m = soil & (xx >= cx * T) & (xx < cx * T + T) & (yy >= cy * T) & (yy < cy * T + T)
    paint(m, "soil", 1)
for _ in range(90):
    x, y = rng.integers(0, PW - 2), rng.integers(0, PH - 2)
    if erode(soil, 2)[y, x]:
        c = tuple(int(v) for v in img[y, x])
        t = LOOKUP[c][1] if c in LOOKUP else 2
        img[y, x] = col("soil", t + 2)
        img[y + 1, x] = col("soil", t)
        img[y + 1, x + 1] = col("soil", max(0, t - 1))
fur = soil & ((yy % T == 5) | (yy % T == 12))
paint(fur, "soil", 0)
paint(shift(fur, 0, -1) & soil & ~fur, "soil", 3)
paint(soil & (xx % T == 0) & (yy % T > 2) & (yy % T < 14), "soil", 1)
paint(soil & ~shift(soil, 0, 1), "soil", 0)
paint(soil & ~shift(soil, 0, 2) & shift(soil, 0, 1), "soil", 1)
paint(soil & ~shift(soil, 1, 0), "soil", 1)
paint(soil & ~shift(soil, 0, -1), "soil", 3)
paint(dilate(soil, 1) & ~soil, "grass", 0)
for _ in range(12):
    ys_, xs_ = np.nonzero(dilate(soil, 2) & ~dilate(soil, 1))
    i = rng.integers(len(ys_))
    y, x = ys_[i], xs_[i]
    img[y, x:x + 3] = col("stone", 3)
    img[y, x] = col("stone", 4)
    img[y + 1, x:x + 3] = col("stone", 1)

# water: earth bank, darker band near the edge, ripples and glints, foam on the lit side
bank = dilate(water, 2) & ~water
paint(bank, "path", 2)
paint(bank & shift(water, 0, -1) | bank & shift(water, 0, -2), "soil", 2)  # face above water
paint(dilate(water, 3) & ~dilate(water, 2), "grass", 1)
paint(water, "water", 2)
inner = erode(water, 3)
paint(water & ~inner, "water", 1)
paint(water & ~shift(water, 0, 1), "water", 0)
paint(water & ~shift(water, 0, -1), "water", 4)
for _ in range(45):
    x, y = rng.integers(0, PW - 6), rng.integers(0, PH)
    if erode(water, 4)[y, x:x + 6].all():
        L = rng.integers(3, 6)
        img[y, x:x + L] = col("water", 3)
        if rng.random() < 0.3:
            img[y - 1, x + 1] = col("water", 4)
bank_ring = bank & ~shift(water, 0, -2)
ys_, xs_ = np.nonzero(bank_ring)
for _ in range(14):
    i = rng.integers(len(ys_))
    y, x = ys_[i], xs_[i]
    for dx, dy, t in [(0, 0, 4), (1, 0, 3), (2, 0, 3), (-1, 1, 3), (0, 1, 3), (1, 1, 2), (2, 1, 2), (3, 1, 1),
                      (-1, 2, 1), (0, 2, 1), (1, 2, 1), (2, 2, 1)]:
        if 0 <= x + dx < PW and 0 <= y + dy < PH:
            img[y + dy, x + dx] = col("stone", t)
# lily pad
lx, ly = 290, 172
m = ((xx - lx) ** 2 + ((yy - ly) * 1.5) ** 2 <= 20) & ~((xx > lx) & (np.abs(yy - ly) <= 0))
paint(m, "leaf", 3)
paint(m & ~shift(m, 0, -1), "leaf", 1)
paint(m & ~shift(m, 0, 1), "leaf", 4)
img[ly - 1, lx - 1] = col("pink", 4)
img[ly - 1, lx] = col("pink", 3)

# dock planks over water
paint(shift(dock, 0, 3) & water, "water", 0)  # shadow under the planks
paint(dock, "wood", 3)
paint(dock & (xx % 5 == 0), "wood", 2)
paint(dock & ~shift(dock, 0, 1), "wood", 4)
paint(dock & ~shift(dock, 0, -1), "wood", 1)
for px_ in (14 * T + 2, 15 * T + 12):
    img[9 * T + 16:9 * T + 20, px_:px_ + 2] = col("wood", 1)

ground = img.copy()


def darken_at(mask):
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys, xs):
        c = tuple(int(v) for v in img[y, x])
        if c in LOOKUP:
            n, t = LOOKUP[c]
            img[y, x] = col(n, t - 1 if t > 0 else 0)


def shadow(cx, cy, rx, ry):
    e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    darken_at(e <= 1)
    darken_at(e <= 0.55)


# ---------------------------------------------------------------- sprites
# A sprite is two arrays: material index (-1 empty) and tone. Outline pass is per style.
class Spr:
    def __init__(s, w, h):
        s.m = -np.ones((h, w), int)
        s.t = np.zeros((h, w), int)
        s.outline = True

    def put(s, x, y, n, t):
        h, w = s.m.shape
        if 0 <= x < w and 0 <= y < h:
            s.m[y, x] = MID[n]
            s.t[y, x] = t

    def rect(s, x0, y0, x1, y1, n, t):
        for y in range(y0, y1):
            for x in range(x0, x1):
                s.put(x, y, n, t)


def ball(s, cx, cy, r, n, ry=None, hi=True):
    ry = ry or r
    h, w = s.m.shape
    L = np.array([-0.55, -0.65, 0.52])
    L /= np.linalg.norm(L)
    for y in range(h):
        for x in range(w):
            nx, ny = (x + 0.5 - cx) / r, (y + 0.5 - cy) / ry
            d = nx * nx + ny * ny
            if d > 1:
                continue
            nz = np.sqrt(1 - d)
            sh = nx * L[0] + ny * L[1] + nz * L[2]
            t = 1 if sh < 0.15 else 2 if sh < 0.5 else 3 if sh < 0.8 else 4
            if not hi and t == 4:
                t = 3
            s.put(x, y, n, t)


def outline(s, style):
    h, w = s.m.shape
    e = s.m < 0
    pad = np.pad(e, 1, constant_values=True)
    up, dn = pad[:-2, 1:-1], pad[2:, 1:-1]
    lf, rt = pad[1:-1, :-2], pad[1:-1, 2:]
    edge = ~e & (up | dn | lf | rt)
    m, t = s.m.copy(), s.t.copy()
    if not s.outline:
        return m, t
    if style == "A":
        t[edge] = -1
    else:
        dark = edge & (dn | rt)
        t[edge] = 1
        t[dark] = 0
    return m, t


def blit(s, x0, y0, style):
    m, t = outline(s, style)
    h, w = m.shape
    for y in range(h):
        for x in range(w):
            if m[y, x] >= 0 and 0 <= y0 + y < PH and 0 <= x0 + x < PW:
                img[y0 + y, x0 + x] = col(NAMES[m[y, x]], t[y, x])


# --- villager, front view, 16 by 32 (note 15 body)
VILL = [
    "................",
    ".....hhhhhh.....",
    "....hkkhhhhh....",
    "...hkkhhhhhhH...",
    "..hkkhhhhhhhhH..",
    "..hkhhhhhhhhhH..",
    "..hhhHdHHdHHhH..",
    "..hhdlssssSdhH..",
    "..hHlsessesSHH..",
    "..hHlsessesSHH..",
    "..hHscsssscSHH..",
    "..hhSssmmssShh..",
    "..hhdSSssSSdhh..",
    "..hhhdSSSSdhhh..",
    "..hhBnbaabnBhh..",
    "..hBbbaaaabbBh..",
    "..BbbbaaaabbBB..",
    "..bbDbaaaabDBB..",
    "..bbDbaAaabDBB..",
    "..lsDbaAaabDSS..",
    "..ssDbaAaabDSS..",
    "...DbbaAaabbD...",
    "...bbbaAaabbB...",
    "...bbbaAaabbB...",
    "..bbbbaAaabbBB..",
    "..bbbbaAAabbBB..",
    "..bbbbbbbbbbBB..",
    "..DBBBBBBBBBBD..",
    "....wwW..wwW....",
    "....wwW..wwW....",
    "....WWW..WWW....",
    "................",
]
KEY = {
    "h": ("hair", 3), "H": ("hair", 2), "k": ("hair", 4), "d": ("hair", 1), "e": ("hair", -1),
    "s": ("skin", 3), "S": ("skin", 2), "l": ("skin", 4), "m": ("skin", 1), "c": ("pink", 3),
    "b": ("cloth", 3), "B": ("cloth", 2), "n": ("cloth", 4), "D": ("cloth", 0),
    "a": ("plaster", 4), "A": ("plaster", 3), "w": ("wood", 2), "W": ("wood", 1),
}
assert len(VILL) == 32 and all(len(r) == 16 for r in VILL), [len(r) for r in VILL]


def villager():
    s = Spr(16, 32)
    for y, row in enumerate(VILL):
        for x, ch in enumerate(row):
            if ch in KEY:
                s.put(x, y, *KEY[ch])
    for x, y in [(6, 2), (7, 2), (8, 3), (9, 3), (10, 4), (3, 9), (3, 10), (3, 11)]:
        s.put(x, y, "hair", 4)  # shine band across the crown, lit strand on the left
    for x, y in [(7, 22), (8, 22), (7, 23)]:
        s.put(x, y, "plaster", 2)  # apron pocket
    s.put(5, 8, "plaster", 4)  # eye glints
    s.put(8, 8, "plaster", 4)
    return s


VILL_TALL = [
    "....................",
    ".......hhhhhh.......",
    ".....hhkkhhhhhh.....",
    "....hkkkhhhhhhhh....",
    "...hkkhhhhhhhhhhH...",
    "...hkhhhhhhhhhhhH...",
    "..hhhhhhhhhhhhhhHH..",
    "..hhhHHdHHHdHHHhHH..",
    "..hhHdlssssssSdhHH..",
    "..hhdlsssssssssShH..",
    "..hHlsddsssssddSHH..",
    "..hHlseEsssssEeSHH..",
    "..hHlseessssseeSHH..",
    "..hhscsssssssscShh..",
    "..hhSssssmmsssSShh..",
    "..hhdSssssssssSdhh..",
    "..hhhdSSSSSSSSdhhh..",
    "..hhhhhdSSSSdhhhhh..",
    "..hhhBBnbaabnBBhhh..",
    "..hhBbbbaaaabbbBhh..",
    "..hBnbbbaaaabbbBBh..",
    "..BnbbDbaaaabDbBBB..",
    "..bnbbDbaaaabDbBBB..",
    "..bbbbDbaAAabDbBBB..",
    "..bbbbDbaaaabDbBBB..",
    "..lsDbbbaaaabbbDSS..",
    "..lsDbbbaaaabbbDSS..",
    "..ssDbbbaaaabbbDSS..",
    "...DbbbbaaaabbbbD...",
    "...bbbbbaaaabbbbB...",
    "...bbbbbaaaabbbbB...",
    "..bbbbbbaAAabbbbBB..",
    "..bbbbbbaaaabbbbBB..",
    "..bbbbbbbbbbbbbbBB..",
    "..DBBBBBBBBBBBBBBD..",
    "......wwW..wwW......",
    "......wwW..wwW......",
    "......wwW..wwW......",
    "......WWW..WWW......",
    "....................",
]
assert len(VILL_TALL) == 40 and all(len(r) == 20 for r in VILL_TALL), [len(r) for r in VILL_TALL]


def villager_tall():
    s = Spr(20, 40)
    key = dict(KEY, E=("plaster", 4))
    for y, row in enumerate(VILL_TALL):
        for x, ch in enumerate(row):
            if ch in key:
                s.put(x, y, *key[ch])
    for x, y in [(7, 2), (8, 2), (9, 3), (10, 3), (11, 4), (12, 4), (3, 11), (3, 12), (3, 13)]:
        s.put(x, y, "hair", 4)
    return s


def tree():
    s = Spr(56, 72)
    cx = 28
    # trunk with root flare
    for y in range(40, 70):
        half = 4 + (1 if y > 63 else 0) + (1 if y > 66 else 0)
        for x in range(cx - half, cx + half):
            t = 3 if x < cx - 1 else 2 if x < cx + 2 else 1
            if (y * 3 + x) % 7 == 0:
                t = max(1, t - 1)
            s.put(x, y, "wood", t)
    gy_, gx_ = np.mgrid[0:72, 0:56]
    L = np.array([-0.55, -0.65, 0.52])
    L /= np.linalg.norm(L)
    clumps = [(0, 9, 13), (-14, 17, 11), (14, 16, 11), (-8, 27, 12), (9, 28, 12), (0, 19, 12), (-17, 31, 8), (17, 30, 8)]
    for ox, oy, r in clumps:
        ccx, ccy = cx + ox, oy
        m = np.hypot(gx_ + 0.5 - ccx, gy_ + 0.5 - ccy) <= r * 0.86
        bumps = []
        for a_ in np.linspace(0, 2 * np.pi, 8, endpoint=False) + rng.random():
            bx, by = ccx + np.cos(a_) * r * 0.72, ccy + np.sin(a_) * r * 0.72
            m |= np.hypot(gx_ + 0.5 - bx, gy_ + 0.5 - by) <= r * 0.34
            bumps.append((bx, by, a_))
        behind = (s.m == MID["leaf"]) & ~m
        R = r * 1.15
        nx, ny = (gx_ + 0.5 - ccx) / R, (gy_ + 0.5 - ccy) / R
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        sh = nx * L[0] + ny * L[1] + nz * L[2]
        tone = np.where(sh < 0.2, 1, np.where(sh < 0.55, 2, np.where(sh < 0.82, 3, 4)))
        s.m[m] = MID["leaf"]
        s.t[m] = tone[m]
        for bx, by, a_ in bumps:  # each bump: lit crescent up-left, dark crescent down-right
            for y in range(int(by - 4), int(by + 5)):
                for x in range(int(bx - 4), int(bx + 5)):
                    if not (0 <= x < 56 and 0 <= y < 72) or not m[y, x]:
                        continue
                    d = np.hypot(x + 0.5 - bx, y + 0.5 - by)
                    if r * 0.22 <= d <= r * 0.34:
                        if (x - bx) + (y - by) < -1:
                            s.t[y, x] = min(4, s.t[y, x] + 1)
                        elif (x - bx) + (y - by) > 1.5:
                            s.t[y, x] = max(0, s.t[y, x] - 1)
        gap = behind & (shift(m, 0, 1) | shift(m, 1, 0) | shift(m, 1, 1))
        s.t[gap] = -1
        gap2 = behind & ~gap & (shift(m, 0, 2) | shift(m, 2, 1))
        s.t[gap2] = 0
    for x, y in [(cx - 6, 33), (cx + 4, 21), (cx - 15, 24)]:  # holes where sky shows through
        if s.m[y, x] == MID["leaf"]:
            s.t[y, x] = -1
            s.t[y, x + 1] = -1
            s.t[y + 1, x] = 0
    return s


def rock():
    s = Spr(18, 13)
    ball(s, 8, 8, 8, "stone", ry=6)
    ball(s, 12, 9, 5, "stone", ry=4.5)
    for x, y in [(6, 6), (7, 7), (7, 8)]:
        s.put(x, y, "stone", 1)
    for x in range(3, 9):
        if s.m[3, x] >= 0:
            s.put(x, 3, "grass", 3)
    s.rect(0, 12, 18, 13, "stone", 0)
    s.m[12, :] = -1
    return s


def bush():
    s = Spr(20, 16)
    for ox, oy, r in [(6, 9, 6), (13, 8, 6), (9, 5, 6), (10, 10, 6)]:
        ball(s, ox, oy, r, "leaf")
    for x, y in [(5, 8), (12, 6), (9, 11), (14, 10)]:
        s.put(x, y, "red", 3)
        s.put(x - 1, y - 1, "red", 4)
    return s


def bin_box():
    s = Spr(16, 16)
    s.rect(1, 5, 15, 15, "wood", 3)
    for x in range(1, 15):
        if x % 4 == 0:
            s.rect(x, 6, x + 1, 15, "wood", 2)
    s.rect(1, 2, 15, 5, "wood", 4)
    s.rect(1, 4, 15, 5, "wood", 2)
    s.rect(1, 9, 15, 10, "stone", 3)
    s.rect(7, 8, 9, 11, "gold", 3)
    s.rect(13, 5, 15, 15, "wood", 2)
    return s


def fence(n):
    s = Spr(n * T + 2, 22)
    for ry in (6, 13):
        s.rect(0, ry, n * T + 2, ry + 4, "wood", 3)
        s.rect(0, ry, n * T + 2, ry + 1, "wood", 4)
        s.rect(0, ry + 3, n * T + 2, ry + 4, "wood", 1)
        for x in range(3, n * T, 9):
            s.put(x, ry + 2, "wood", 2)
    for i in range(n + 1):
        x = i * T - 2 if i else 0
        for y in range(1, 22):
            for k, t in enumerate([4, 4, 3, 3, 2, 1]):
                if y == 1 and k in (0, 5):
                    continue
                s.put(x + k, y, "wood", t)
        s.rect(x, 4, x + 6, 5, "wood", 1)
        for ry in (6, 13):  # ink where the rail meets the post
            s.rect(x - 1, ry, x, ry + 4, "wood", -1)
            s.rect(x + 6, ry, x + 7, ry + 4, "wood", -1)
    return s


def house():
    # sprite y = screen y + 8. Roof 0..34, wall 34..64, deck 64..72, steps 72..78.
    s = Spr(124, 78)
    WR = 108
    # wall: plaster with inked timber
    s.rect(0, 34, WR, 64, "plaster", 3)
    for _ in range(30):
        x, y = rng.integers(2, WR - 4), rng.integers(42, 62)
        s.put(x, y, "plaster", 4)
        s.put(x + 1, y + 1, "plaster", 2)
    s.rect(0, 36, WR, 41, "plaster", 1)  # deep eave shadow
    s.rect(0, 41, WR, 43, "plaster", 2)
    def beam_v(x, y0, y1):
        s.rect(x, y0, x + 6, y1, "wood", 2)
        s.rect(x + 1, y0, x + 2, y1, "wood", 3)
        s.rect(x, y0, x + 1, y1, "wood", -1)
        s.rect(x + 5, y0, x + 6, y1, "wood", -1)
    def beam_h(y, x0, x1):
        s.rect(x0, y, x1, y + 5, "wood", 2)
        s.rect(x0, y + 1, x1, y + 2, "wood", 3)
        s.rect(x0, y, x1, y + 1, "wood", -1)
        s.rect(x0, y + 4, x1, y + 5, "wood", -1)
    beam_h(48, 0, WR)
    for bx in (0, 50, WR - 6):
        beam_v(bx, 36, 64)
    # window with shutters, recess, sill, flower box
    def window(x0, y0, w, h):
        s.rect(x0 - 6, y0, x0, y0 + h, "cloth", 3)
        s.rect(x0 + w, y0, x0 + w + 6, y0 + h, "cloth", 3)
        for sx in (x0 - 6, x0 + w):
            for y in range(y0 + 2, y0 + h, 3):
                s.rect(sx + 1, y, sx + 5, y + 1, "cloth", 1)
            s.rect(sx, y0, sx + 1, y0 + h, "cloth", -1)
            s.rect(sx + 5, y0, sx + 6, y0 + h, "cloth", -1)
            s.rect(sx, y0, sx + 6, y0 + 1, "cloth", -1)
            s.rect(sx, y0 + h - 1, sx + 6, y0 + h, "cloth", -1)
        s.rect(x0, y0, x0 + w, y0 + h, "wood", -1)
        s.rect(x0 + 1, y0 + 1, x0 + w - 1, y0 + h - 1, "wood", 3)
        s.rect(x0 + 2, y0 + 2, x0 + w - 2, y0 + h - 2, "water", 2)
        s.rect(x0 + 2, y0 + 2, x0 + w - 2, y0 + 4, "water", 1)  # recess shadow
        for i in range(4):
            s.put(x0 + 4 + i, y0 + h - 5 - i, "water", 4)
            s.put(x0 + w // 2 + 3 + i, y0 + h - 5 - i, "water", 4)
        s.rect(x0 + w // 2 - 1, y0 + 1, x0 + w // 2 + 1, y0 + h - 1, "wood", -1)
        s.rect(x0 + 1, y0 + h // 2, x0 + w - 1, y0 + h // 2 + 1, "wood", -1)
        s.rect(x0 - 2, y0 + h, x0 + w + 2, y0 + h + 2, "wood", 4)
        s.rect(x0 - 2, y0 + h + 2, x0 + w + 2, y0 + h + 3, "wood", -1)
    window(16, 39, 22, 15)
    for x in range(14, 41, 3):  # flower box
        s.put(x, 56, "leaf", 3)
        s.put(x + 1, 55, ["pink", "gold", "plaster"][x % 3], 4)
    s.rect(13, 57, 42, 61, "wood", 2)
    s.rect(13, 57, 42, 58, "wood", 3)
    s.rect(13, 61, 42, 62, "wood", -1)
    # door with panels and a small window
    s.rect(63, 39, 81, 64, "wood", -1)
    s.rect(64, 40, 80, 64, "wood", 3)
    s.rect(64, 40, 80, 41, "wood", 4)
    for px0, py0, py1 in [(66, 49, 55), (73, 49, 55), (66, 57, 63), (73, 57, 63)]:
        s.rect(px0, py0, px0 + 5, py1, "wood", 2)
        s.rect(px0, py0, px0 + 5, py0 + 1, "wood", 1)
        s.rect(px0, py1 - 1, px0 + 5, py1, "wood", 4)
    s.rect(67, 42, 77, 47, "water", 3)
    s.rect(67, 42, 77, 43, "water", 1)
    s.rect(72, 42, 73, 47, "wood", -1)
    s.rect(76, 53, 78, 55, "gold", 4)
    # deck: planks, inked seams, a lit top edge and a dark front face
    s.rect(0, 64, WR + 4, 72, "wood", 3)
    for y in (64, 67):
        s.rect(0, y, WR + 4, y + 1, "wood", 4)
        s.rect(0, y + 2, WR + 4, y + 3, "wood", 2)
        off = 0 if y == 64 else 7
        for x in range(off, WR + 4, 14):
            s.rect(x, y, x + 1, y + 3, "wood", -1)
    s.rect(0, 70, WR + 4, 72, "wood", 1)
    s.rect(0, 72, WR + 4, 73, "wood", -1)
    for i, (x0, x1) in enumerate([(60, 84), (58, 86)]):  # steps
        y = 72 + i * 3
        s.rect(x0, y, x1, y + 3, "wood", 3)
        s.rect(x0, y, x1, y + 1, "wood", 4)
        s.rect(x0, y + 2, x1, y + 3, "wood", 1)
    # roof: front slope and a hip side on the right, shingles one by one
    for y in range(0, 35):
        k = (34 - y) / 34
        xb = int(104 - 16 * k)
        xo = int(120 - 22 * k)
        r = y // 5
        for x in range(0, xo):
            side = x >= xb
            sx = x if not side else x - xb
            seam = (sx + r * 4) % 8
            t = 3
            if y % 5 == 4:
                t = 0
            elif seam == 0:
                t = 0
            elif seam == 1:
                t = 4
            elif y % 5 == 3:
                t = 2
            if side:
                t = max(0, t - 1) if t else 0
            s.put(x, y, "roof", t)
        s.put(xb, y, "roof", -1)
        s.put(xb - 1, y, "roof", 4)
    s.rect(0, 0, 92, 3, "roof", 2)  # ridge cap
    for x in range(0, 92, 6):
        s.put(x, 1, "roof", 4)
        s.put(x + 5, 1, "roof", 0)
    s.rect(0, 33, 120, 36, "wood", 1)  # fascia
    s.rect(0, 33, 120, 34, "wood", 2)
    for _ in range(10):  # moss on the shingles
        x, y = rng.integers(2, 96), rng.integers(6, 28)
        for dx, dy, t in [(0, 0, 3), (1, 0, 3), (2, 0, 2), (1, -1, 4), (0, 1, 1), (1, 1, 2)]:
            if s.m[y + dy, x + dx] >= 0:
                s.put(x + dx, y + dy, "leaf", t)
    return s


def tall_grass():
    s = Spr(16, 14)
    s.outline = False
    for x in range(1, 15):
        h = int(rng.integers(6, 13))
        lean = rng.choice([-1, 0, 1])
        for i in range(h):
            y = 13 - i
            xx_ = x + (lean if i > h * 0.6 else 0)
            t = 0 if i < 2 else 1 if i < h * 0.4 else 2 if i < h * 0.7 else 3
            if i == h - 1 and rng.random() < 0.5:
                t = 4
            s.put(xx_, y, "grass", t)
    return s


def leaf_oval(s, cx, cy, rx, ry, n="leaf", vein=True):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1:
                t = 4 if dx + dy < -0.7 else 3 if dx + dy < 0.1 else 2 if dx + dy < 0.8 else 1
                s.put(x, y, n, t)
    if vein:
        for i in range(-int(rx) + 1, int(rx)):
            s.put(int(cx) + i, int(cy) + (1 if abs(i) > rx / 2 else 0), n, 1)


def crop(stage, kind="leafy"):
    s = Spr(18, 22)
    if stage == 0:
        for x, y in [(6, 17), (11, 16)]:
            s.put(x, y, "soil", 4)
            s.put(x + 1, y, "soil", 3)
            s.put(x, y + 1, "soil", 1)
    elif stage == 1:
        s.rect(9, 14, 10, 18, "leaf", 2)
        leaf_oval(s, 6.5, 13.5, 3, 1.8, vein=False)
        leaf_oval(s, 12.5, 12.5, 3, 1.8, vein=False)
    elif stage == 2:
        s.rect(9, 12, 10, 18, "leaf", 2)
        leaf_oval(s, 5, 13, 4, 2.4, vein=False)
        leaf_oval(s, 14, 12, 4, 2.4, vein=False)
        leaf_oval(s, 9.5, 9, 3, 3.6, vein=False)
    elif kind == "leafy":
        leaf_oval(s, 4, 14, 4.5, 3)
        leaf_oval(s, 14, 14, 4.5, 3)
        leaf_oval(s, 5, 9, 4, 3.2)
        leaf_oval(s, 13, 9, 4, 3.2)
        ball(s, 9, 12, 5.5, "grass")
        for x, y in [(7, 9), (9, 8), (11, 10)]:
            s.put(x, y, "grass", 4)
        s.put(9, 14, "grass", 1)
        s.put(10, 15, "grass", 1)
    else:
        s.rect(13, 0, 15, 20, "wood", 3)
        s.rect(14, 0, 15, 20, "wood", 1)
        s.rect(13, 0, 15, 1, "wood", 4)
        for cx_, cy_, rx, ry in [(7, 4, 4, 3), (5, 10, 4.5, 3), (10, 8, 4, 3), (7, 15, 5, 3)]:
            leaf_oval(s, cx_, cy_, rx, ry)
        for ox, oy in [(4, 7), (9, 12), (7, 2), (11, 16)]:
            ball(s, ox, oy, 2.8, "red")
            s.put(ox - 1, oy - 2, "leaf", 2)
    return s


def barrel():
    s = Spr(14, 18)
    for y in range(2, 18):
        bulge = 1 if 5 <= y <= 13 else 0
        for x in range(1 - bulge, 13 + bulge):
            t = 4 if x < 3 else 3 if x < 8 else 2 if x < 11 else 1
            s.put(x, y, "wood", t)
    for y in (5, 13):
        s.rect(0, y, 14, y + 1, "stone", 2)
    s.rect(1, 1, 13, 3, "wood", 1)
    s.rect(2, 1, 12, 2, "wood", 2)
    return s


def pot(flower):
    s = Spr(10, 14)
    s.rect(1, 8, 9, 14, "roof", 3)
    s.rect(6, 8, 9, 14, "roof", 2)
    s.rect(0, 7, 10, 9, "roof", 4)
    ball(s, 5, 5, 3.6, "leaf")
    for x, y in [(3, 3), (6, 2), (7, 5)]:
        s.put(x, y, flower, 4)
        s.put(x + 1, y, flower, 3)
    return s


def lantern():
    s = Spr(6, 9)
    s.rect(1, 1, 5, 2, "stone", 1)
    s.rect(1, 2, 5, 8, "stone", 2)
    s.rect(2, 3, 4, 7, "gold", 4)
    s.put(2, 3, "plaster", 4)
    s.rect(2, 0, 4, 1, "stone", 1)
    return s


def stump():
    s = Spr(18, 14)
    for y in range(5, 14):
        half = 6 + (1 if y > 10 else 0) + (1 if y > 12 else 0)
        for x in range(9 - half, 9 + half):
            t = 3 if x < 7 else 2 if x < 12 else 1
            s.put(x, y, "wood", t)
    ball(s, 9, 5, 6, "wood", ry=3)
    for x in range(4, 15):
        for y in range(3, 8):
            if s.m[y, x] >= 0 and ((x - 9) ** 2 + ((y - 5) * 2) ** 2) in range(6, 12):
                s.put(x, y, "wood", 2)
    s.put(9, 5, "wood", 1)
    s.put(3, 7, "grass", 3)
    s.put(4, 6, "grass", 4)
    return s


def mushrooms():
    s = Spr(12, 9)
    for cx, cy, r in [(3, 4, 2.6), (8, 5, 2.2)]:
        s.rect(int(cx) - 1 + 1, cy, int(cx) + 1, cy + 4, "plaster", 4)
        ball(s, cx, cy, r, "red", ry=r * 0.8)
        s.put(int(cx) - 1, cy - 1, "plaster", 4)
    return s


def reeds():
    s = Spr(14, 20)
    for x, h in [(2, 14), (5, 18), (8, 12), (11, 16)]:
        for y in range(20 - h, 20):
            s.put(x, y, "grass", 3 if y < 20 - h // 2 else 2)
        if h > 14:
            s.rect(x, 20 - h, x + 2, 20 - h + 4, "wood", 2)
            s.put(x, 20 - h, "wood", 3)
    for x, y in [(1, 12), (3, 10), (6, 14), (9, 11), (12, 13)]:
        s.put(x, y, "grass", 4)
    return s


def weed():
    s = Spr(10, 8)
    for dx, dy, t in [(4, 1, 4), (3, 2, 3), (5, 2, 3), (2, 3, 3), (6, 3, 3), (4, 3, 2),
                      (1, 5, 3), (7, 5, 3), (3, 4, 2), (5, 4, 2), (4, 5, 1), (4, 6, 1)]:
        s.put(dx, dy, "leaf", t)
    return s


def twig():
    s = Spr(12, 6)
    for x in range(1, 11):
        s.put(x, 3 - (x > 6), "wood", 3 if x % 3 else 2)
    s.put(4, 2, "wood", 3)
    s.put(5, 1, "wood", 3)
    return s


def chimney():
    s = Spr(12, 20)
    s.rect(1, 3, 11, 20, "stone", 3)
    s.rect(8, 3, 11, 20, "stone", 2)
    for y in range(4, 20, 4):
        off = 0 if (y // 4) % 2 else 3
        for x in range(1 + off, 11, 5):
            s.rect(x, y, x + 1, y + 3, "stone", 1)
        s.rect(1, y + 3, 11, y + 4, "stone", 2)
    s.rect(0, 1, 12, 4, "stone", 4)
    s.rect(0, 3, 12, 4, "stone", 2)
    return s


def ivy(h):
    s = Spr(10, h)
    for y in range(h):
        x = 4 + int(2 * np.sin(y / 3))
        s.put(x, y, "leaf", 1)
        if y % 3 == 0:
            for dx, t in [(-2, 3), (-1, 4), (1, 3), (2, 2)]:
                s.put(x + dx, y, "leaf", t)
            s.put(x - 1, y + 1, "leaf", 2)
    return s


def root_crop(stage):
    if stage < 3:
        return crop(stage)
    s = Spr(18, 22)
    for cx_, cy_, rx, ry in [(5, 6, 3, 4.5), (9, 4, 2.6, 4.5), (13, 6, 3, 4.5)]:
        leaf_oval(s, cx_, cy_, rx, ry)
    for x, y in [(7, 10), (8, 10), (10, 10), (9, 11)]:
        s.put(x, y, "pink", 1)
    ball(s, 9, 15, 5, "pink", ry=4.2)
    s.put(7, 13, "plaster", 4)
    s.rect(8, 19, 10, 21, "pink", 1)
    for x in (4, 5, 13, 14):
        s.put(x, 18, "soil", 3)
    return s


def scene(style):
    global img
    img = ground.copy()
    # shadows first (down and right of each standing thing)
    shadow(17 * T + 10, 5 * T - 1, 20, 5)  # tree
    shadow(15 * T + 10, 6 * T - 2, 8, 3)  # rock
    shadow(19 * T + 9, 6 * T - 2, 9, 3)  # bush
    shadow(7 * T + 9, 4 * T - 1, 8, 2.5)  # bin
    shadow(7 * T + 9, 6 * T - 1, 6, 2)  # villager
    shadow(7 * T + 10, 11 * T - 2, 7, 2.5)  # rock 2
    darken_at((yy >= 65) & (yy < 70) & (xx < 112))  # house foot
    darken_at((yy >= 65) & (yy < 67) & (xx < 112))
    items = []  # (feet y, sprite, x, y)
    items.append((64, house(), 0, -8))
    items.append((63, bin_box(), 7 * T, 3 * T))
    items.append((63, fence(5), 9 * T, 3 * T - 6))
    for i in range(6):
        shadow(9 * T + i * T + 4, 4 * T - 1, 5, 2)
    items.append((80, tree(), 17 * T - 20, 8))
    items.append((94, rock(), 15 * T, 5 * T + 4))
    items.append((174, rock(), 7 * T + 1, 10 * T + 4))
    items.append((94, bush(), 18 * T + 14, 5 * T))
    items.append((96, villager(), 7 * T, 4 * T))
    for gx, gy in [(11, 2), (14, 4), (16, 6), (10, 9), (8, 11), (19, 1), (12, 5), (2, 6), (17, 4), (9, 8)]:
        items.append((gy * T + 13, tall_grass(), gx * T, gy * T))
    shadow(2 * T + 10, 5 * T - 1, 7, 2)  # barrel
    items.append((65, chimney(), 84, -6))
    items.append((65, ivy(26), 100, 32))
    items.append((65, ivy(20), 40, 38))
    items.append((65, lantern(), 81, 42))
    items.append((79, barrel(), 2 * T + 2, 4 * T + 0))
    items.append((78, pot("pink"), 3 * T + 3, 4 * T + 2))
    items.append((78, pot("gold"), 4 * T - 6, 4 * T + 2))
    shadow(12 * T + 10, 2 * T - 1, 9, 2.5)
    items.append((31, stump(), 12 * T, 1 * T + 2))
    items.append((63, mushrooms(), 18 * T + 6, 3 * T + 7))
    items.append((140, reeds(), 13 * T + 4, 7 * T + 4))
    items.append((140, reeds(), 18 * T + 2, 7 * T + 3))
    for wx, wy in [(14, 2), (8, 7), (17, 6)]:
        items.append((wy * T + 10, twig(), wx * T + 2, wy * T + 6))
    for cx in range(1, 7):
        for st, ry in [(0, 7), (1, 8), (2, 9), (3, 10)]:
            if (cx, ry) in [(3, 8), (6, 9)]:
                continue
            kind = "leafy" if cx <= 2 else "root" if cx <= 4 else "stake"
            spr = root_crop(st) if kind == "root" else crop(st, kind)
            items.append((ry * T + 15, spr, cx * T - 1, ry * T - 6))
    for _, s, x, y in sorted(items, key=lambda i: i[0]):
        blit(s, x, y, style)
    return Image.fromarray(img.copy())


A = scene("A")
B = scene("B")
V = 4
A.resize((PW * 4, PH * 4), Image.NEAREST).save("target-v4-4x.png")

# ---------------------------------------------------------------- sheets
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
BG = (236, 224, 196)
TXT = (40, 30, 40)
Z = 3
A.save("target-A-1x.png")
B.save("target-B-1x.png")
pad = 20
sheet = Image.new("RGB", (PW * Z + pad * 2, (PH * Z + 40) * 2 + pad * 3), BG)
d = ImageDraw.Draw(sheet)
for i, (im, lab) in enumerate(
    [(A, "A  Outline all round, darkest tone (Stardew, from memory)"),
     (B, "B  Outline one tone lighter on the lit top and left")]
):
    y = pad + i * (PH * Z + 40 + pad)
    d.text((pad, y), lab, font=font, fill=TXT)
    sheet.paste(im.resize((PW * Z, PH * Z), Image.NEAREST), (pad, y + 34))
sheet.save("target-compare.png")

# close-ups at 6x: villager, tree, rock, bin, crops, A over B
Zc = 6
crops_box = (16, 104, 112, 176)
boxes = [("villager", (7 * T - 2, 4 * T - 2, 8 * T + 2, 6 * T + 1)),
         ("tree", (17 * T - 20, 8, 17 * T + 36, 82)),
         ("rock", (15 * T - 2, 5 * T + 2, 16 * T + 4, 6 * T + 2)),
         ("bin", (7 * T - 2, 3 * T - 1, 8 * T + 2, 4 * T + 1)),
         ("crops", crops_box)]
wsum = sum((b[2] - b[0]) * Zc for _, b in boxes) + pad * (len(boxes) + 1)
hmax = max((b[3] - b[1]) * Zc for _, b in boxes)
cu = Image.new("RGB", (wsum, (hmax + 40) * 2 + pad * 3), BG)
d = ImageDraw.Draw(cu)
for r, (im, lab) in enumerate([(A, "A"), (B, "B")]):
    x = pad
    y = pad + r * (hmax + 40 + pad)
    d.text((pad, y), lab, font=font, fill=TXT)
    for name, b in boxes:
        part = im.crop(b)
        cu.paste(part.resize((part.width * Zc, part.height * Zc), Image.NEAREST), (x, y + 34))
        d.text((x + 30, y + 4), name, font=small, fill=TXT)
        x += part.width * Zc + pad
cu.save("target-closeups.png")

# palette swatches: land (per ring) and core (shared)
sw = 34
rows = [("Land, ring 1 draft (swapped per ring or region)", LAND), ("Core, shared everywhere", CORE)]
n_rows = len(LAND) + len(CORE)
pal = Image.new("RGB", (pad * 2 + 120 + sw * 5 + 150, pad + n_rows * (sw + 4) + 2 * 34 + pad), BG)
d = ImageDraw.Draw(pal)
y = pad
for title, group in rows:
    d.text((pad, y), title, font=small, fill=TXT)
    y += 26
    for name, ramp in group.items():
        d.text((pad, y + 8), name, font=small, fill=TXT)
        for i, c in enumerate(ramp):
            d.rectangle([pad + 120 + i * sw, y, pad + 120 + (i + 1) * sw - 2, y + sw - 2], fill=hx(c))
        y += sw + 4
    y += 8
pal.save("palette-draft.png")
used = {tuple(int(v) for v in p) for im in (A, B) for p in np.asarray(im).reshape(-1, 3)}
stray = [c for c in used if c not in LOOKUP and c not in INK.values()]
print("sizes", sheet.size, cu.size, pal.size, "colours used", len(used), "stray", len(stray))
