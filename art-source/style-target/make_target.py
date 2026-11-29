# Style target mock-up (note 99): one farm start corner and one villager, painted from a
# draft palette, rendered twice: A outline all round (Stardew, from memory), B outline one
# step lighter on the lit top and left. Run: python3 make_target.py (writes PNGs here).
import colorsys
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Test strip switches (2026-11-29, after v7): VARIANT=A|B|C renders one variant and stops.
# hue: outline in a dark shade of the thing's own colour; warm: warm shadows and highlights;
# tufts: grass and dirt drawn as clean tufts, not scattered pixels; round: rounded volume.
VAR = os.environ.get("VARIANT", "")
FLAGS = {"A": set(), "B": {"hue"}, "C": {"hue", "warm", "tufts", "round"}}.get(VAR, set())

T = 16
GW, GH = 20, 12
PW, PH = GW * T, GH * T
rng = np.random.default_rng(11)


def hx(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


# Draft palette. Each ramp: tone 0 (darkest, cool) .. 4 (lightest, warm).
LAND = {  # ring 1 land palette: would be swapped per ring or region
    "grass": ["#123a2e", "#22702e", "#44a01c", "#70c425", "#b6e64a"],
    "leaf": ["#10302a", "#1e5e30", "#349030", "#62bc30", "#b0e650"],
    "soil": ["#2a1620", "#46282a", "#663e30", "#8a5a3a", "#ae7c4c"],
    "path": ["#5e3426", "#9c5e2e", "#cc8a38", "#e8b04e", "#fad888"],
    "wood": ["#3e1e24", "#74402a", "#a86630", "#d89040", "#f6c464"],
    "stone": ["#2d2e45", "#4b4f66", "#767c8a", "#a8aeb2", "#e2e4d6"],
    "roof": ["#4a1426", "#8c2a2c", "#c84432", "#ee7040", "#ffaa5e"],
    "water": ["#1c2d58", "#294e86", "#3a78b2", "#64b0d8", "#b4e6f0"],
    "plaster": ["#5e4044", "#9a7462", "#d0aa7c", "#f2d29a", "#fff4d0"],
}
CORE = {  # shared in every ring: people, cloth, accents
    "skin": ["#4a2a2e", "#8a4e44", "#c27a5e", "#e6a682", "#f7d0aa"],
    "hair": ["#2c1826", "#58283a", "#8a3e30", "#b6623a", "#d88e4e"],
    "cloth": ["#20264a", "#33406e", "#4a62a0", "#6e8cc4", "#a6c0e0"],
    "pink": ["#5a2240", "#9a3a5a", "#d8607a", "#f08ea2", "#fbc4cc"],
    "gold": ["#5a3a1e", "#9a6a22", "#d8a432", "#f2d24c", "#fff2a6"],
    "red": ["#4a1a2a", "#8a2630", "#c63c36", "#e66a48", "#f6a070"],
}
if "warm" in FLAGS:  # shadows stay warm (no teal or blue in the dark tones), highlights golden
    LAND.update({
        "grass": ["#1c4626", "#2c7424", "#4ca21a", "#7cc422", "#c2e64a"],
        "leaf": ["#173a24", "#24642a", "#3c962a", "#6cc02c", "#bce64c"],
        "stone": ["#3a2c34", "#625458", "#928682", "#c0b8a8", "#f0e8d2"],
        "soil": ["#2e1418", "#4c2626", "#6c3e2c", "#905a36", "#b67e48"],
    })
    CORE.update({"cloth": ["#2a2448", "#3e4072", "#5866a6", "#7c94c8", "#b2c8e4"]})
RAMPS = {k: [hx(c) for c in v] for k, v in {**LAND, **CORE}.items()}
NAMES = list(RAMPS)
MID = {n: i for i, n in enumerate(NAMES)}
LOOKUP = {RAMPS[n][t]: (n, t) for n in NAMES for t in range(5)}
# Ink: near black, tinted per family (no pure black). Tone -1 in any ramp.
INK = {"warm": hx("#26121c"), "cool": hx("#121a2e"), "green": hx("#0e221c")}
FAM = {n: "green" if n in ("grass", "leaf") else "cool" if n in ("stone", "water", "cloth") else "warm" for n in NAMES}


def hue_ink(n):
    r, g, b = [c / 255 for c in RAMPS[n][1]]
    h, s_, v = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb(h, min(1, s_ * 1.2 + 0.15), max(0.22, v * 0.72))
    return (round(r * 255), round(g * 255), round(b * 255))


HUEINK = {n: hue_ink(n) for n in NAMES}


def col(n, t):
    if t < 0:
        return HUEINK[n] if "hue" in FLAGS else INK[FAM[n]]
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


def vnoise(scale):
    gw, gh = PW // scale + 2, PH // scale + 2
    g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
    g = g.resize((gw * scale, gh * scale), Image.BICUBIC)
    return np.asarray(g, float)[:PH, :PW] / 255


def put_px(x, y, n, t):
    if 0 <= x < PW and 0 <= y < PH:
        img[y, x] = col(n, t)


# v5: the ground is textured all over, low in contrast (screenshots, 2026-11-29). Grass is a
# field of small blade marks on three zones: shade, mid, sun.
zn = vnoise(36)
# v7: zone borders are dithered (a jittered noise picks each pixel's zone), so the zones read
# as soft light and shade, not blotches; less shade overall
zj = zn + (rng.random((PH, PW)) - 0.5) * 0.06
if "tufts" in FLAGS:
    zj = zn  # the tufts themselves break the zone border
zone = np.where(zj < 0.17, 1, np.where(zj > 0.6, 3, 2))
for t in (1, 2, 3):
    paint(zone == t, "grass", t)
# A drawn tuft: a fan of blades. U lit blade (base+1), T tip (base+2), D shade (base-1).
TUFT = [
    "....T....",
    "..T.U..T.",
    "..U.U..U.",
    "T.U.UU.U.",
    "U.UUUU.UU",
    "UUUDUUUDU",
    ".DD.DDD..",
]
if "tufts" in FLAGS:
    r2 = np.random.default_rng(5)  # own stream, so the rest of the scene stays put
    for row, gy in enumerate(range(-6, PH + 6, 6)):
        for gx in range(-9 + 4 * (row % 2), PW + 9, 9):
            if r2.random() < 0.3:
                continue
            x0, y0 = gx + int(r2.integers(-1, 2)), gy + int(r2.integers(-1, 2))
            ax, ay = min(PW - 1, max(0, x0 + 4)), min(PH - 1, max(0, y0 + 6))
            b = int(zone[ay, ax])
            flip = r2.random() < 0.5
            for ty, line in enumerate(TUFT):
                for tx, ch in enumerate(line):
                    if ch == ".":
                        continue
                    if ch == "D" and b < 2:
                        continue  # no dark marks in the shade zone
                    t = {"U": b + 1, "T": min(4, b + 2), "D": b - 1}[ch]
                    put_px(x0 + (8 - tx if flip else tx), y0 + ty, "grass", t)
else:
    for gy in range(0, PH + 2, 3):
        for gx in range(0, PW + 2, 3):
            x = gx + int(rng.integers(0, 3)) + (1 if (gy // 3) % 2 else 0)
            y = gy + int(rng.integers(0, 3))
            if not (0 <= x < PW and 0 <= y < PH):
                continue
            b = int(zone[y, x])
            r = rng.random()
            if r < 0.55:  # a V of two blades
                put_px(x - 1, y - 1, "grass", b + 1)
                put_px(x + 1, y - 1, "grass", b + 1)
                put_px(x, y, "grass", b + 1)
                put_px(x, y + 1, "grass", b - 1)
            elif r < 0.85:  # one blade
                put_px(x, y - 1, "grass", b + 1 + (rng.random() < 0.15))
                put_px(x, y, "grass", b + 1)
                put_px(x, y + 1, "grass", b - 1)
            else:  # a dark gap
                put_px(x, y, "grass", max(0, b - 1))
grassy = ~dilate(path | cells_mask(MAP, "S") | water, 3)
for _ in range(22):  # flowers in small groups
    x, y = rng.integers(8, PW - 8), rng.integers(8, PH - 8)
    kind = rng.choice(["pink", "gold", "plaster", "cloth"])
    for _ in range(rng.integers(3, 6)):
        fx, fy = x + rng.integers(-6, 7), y + rng.integers(-4, 5)
        if not grassy[fy, fx]:
            continue
        put_px(fx, fy + 1, "grass", 0)
        for dx, dy in [(0, -1), (-1, 0), (1, 0), (0, 1)]:
            put_px(fx + dx, fy + dy, kind, 4 if dy < 1 else 3)
        put_px(fx, fy, "gold", 4 if kind != "gold" else 2)

# path: speckle all over, dents, pebbles; no edge line
paint(path, "path", 3)
r = rng.random((PH, PW))
r_b = rng.random((PH, PW))
if "tufts" in FLAGS:  # calm dirt: rare short strokes, no single pixel speckle
    dash = path & (r < 0.012)
    paint(dash | (shift(dash, 1, 0) & path), "path", 2)
    paint(shift(dash, 0, 1) & path & ~dash, "path", 4)
else:
    paint(path & (r < 0.06), "path", 2)
    paint(path & (r > 0.975), "path", 4)
    pr = shift(path & (r < 0.06), 1, 0) & path & (r_b < 0.5)
    paint(pr, "path", 2)
inner_path = erode(path, 3)
for _ in range(10):  # hoof and foot dents: a dark arc over a lit one
    x, y = rng.integers(2, PW - 6), rng.integers(2, PH - 5)
    if inner_path[y:y + 4, x:x + 5].all():
        for dx in range(1, 4):
            put_px(x + dx, y, "path", 2)
        put_px(x, y + 1, "path", 2)
        put_px(x + 4, y + 1, "path", 4)
        for dx in range(1, 4):
            put_px(x + dx, y + 2, "path", 4)
for _ in range(26):  # pebbles in small groups
    x, y = rng.integers(2, PW - 8), rng.integers(2, PH - 6)
    for _ in range(rng.integers(1, 4)):
        px_, py_ = x + rng.integers(0, 6), y + rng.integers(0, 4)
        if inner_path[py_, px_] and inner_path[py_ + 2, px_ + 2]:
            big = rng.random() < 0.35
            put_px(px_, py_, "stone", 4)
            put_px(px_ + 1, py_, "stone", 3)
            put_px(px_, py_ + 1, "stone", 3)
            put_px(px_ + 1, py_ + 1, "stone", 2)
            put_px(px_ + 1, py_ + 2, "path", 2)
            put_px(px_ + 2, py_ + 1, "path", 2)
            if big:
                put_px(px_ + 2, py_, "stone", 3)
                put_px(px_ + 2, py_ + 1, "stone", 1)
                put_px(px_ + 3, py_ + 1, "path", 2)
# grass fringe over the path rim: blades hang down from grass above (with a soft shade below
# the tips), poke up from grass below, and a pixel in from the sides
gr = ~path
for y, x in zip(*np.nonzero(path & shift(gr, 0, 1))):
    if "round" in FLAGS:  # a thick raised lip: blades hang 2 to 4 px, a 2 px shadow under
        L = int(rng.choice([2, 2, 3, 3, 4]))
        for i in range(L):
            put_px(x, y + i, "grass", 1 if i == 0 else 2 if i < L - 1 else 3)
        for k in (0, 1):
            if y + L + k < PH and path[y + L + k, x]:
                put_px(x, y + L + k, "path", 2)
        continue
    L = int(rng.choice([0, 1, 1, 2, 2, 3]))
    for i in range(L):
        put_px(x, y + i, "grass", 2 if i < L - 1 else 3)
    if y + L < PH and path[y + L, x]:
        put_px(x, y + L, "path", 2)
for y, x in zip(*np.nonzero(path & shift(gr, 0, -1))):
    L = int(rng.choice([0, 1, 1, 2]))
    for i in range(L):
        put_px(x, y - i, "grass", 3 if i < L - 1 else 4)
for y, x in zip(*np.nonzero(path & (shift(gr, 1, 0) | shift(gr, -1, 0)))):
    if rng.random() < 0.55:
        put_px(x, y, "grass", 2 if gr[y, max(0, x - 1)] else 3)

# tilled soil: one dark blob with a fuzzy edge, specks and clods; watered tiles darker
cells = smooth(cells_mask(MAP, "S"), 2)
ring = dilate(cells, 2) & ~erode(cells, 1)
soil = smooth((cells & ~ring) | (ring & (vnoise(3) > 0.5)), 1)
paint(soil, "soil", 2)
for cx, cy in [(1, 8), (2, 8), (4, 9), (5, 9), (6, 9), (1, 10), (2, 10)]:  # watered today
    m = soil & (xx >= cx * T) & (xx < cx * T + T) & (yy >= cy * T) & (yy < cy * T + T)
    paint(m, "soil", 1)
r = rng.random((PH, PW))
for y, x in zip(*np.nonzero(soil & (r < 0.07))):
    c = tuple(int(v) for v in img[y, x])
    t = LOOKUP[c][1]
    put_px(x, y, "soil", t + 1)
    if y + 1 < PH and soil[y + 1, x]:
        put_px(x, y + 1, "soil", max(0, t - 1))
paint(soil & (r > 0.96), "soil", 0)
paint(soil & ~shift(soil, 0, 1), "soil", 0)  # sunken top edge in shade
paint(soil & ~shift(soil, 0, 2) & shift(soil, 0, 1), "soil", 1)
paint(soil & ~shift(soil, 0, -1), "soil", 3)  # lit lower lip
crumbs = dilate(soil, 1) & ~soil & (rng.random((PH, PW)) < 0.45)
paint(crumbs, "soil", 1)

water = smooth(erode(water, 4) | (dilate(water, 3) & ~erode(water, 4) & (vnoise(9) > 0.45)), 4)
water = (water | dock) & ~path
# water: diagonal ripples, a submerged stone shelf with a dotted foam line, an earth bank of
# rounded lumps with an ink line where it meets the water
bank = dilate(water, 4) & ~water & ~path
paint(bank, "path", 3)
paint(water, "water", 2)
deep = erode(water, 6)
dn = vnoise(5)
paint(deep & ((xx + 2 * yy) % 9 == 0) & (dn > 0.45), "water", 3)
paint(deep & ((xx + 2 * yy + 4) % 9 == 0) & (dn < 0.4), "water", 1)
paint(deep & ((xx + 2 * yy) % 9 == 1) & (dn > 0.8), "water", 4)
shelf = water & ~deep
paint(shelf, "stone", 2)
rs = rng.random((PH, PW))
paint(shelf & (rs < 0.35), "water", 2)
paint(shelf & (rs > 0.85), "stone", 1)
paint(shelf & (rs > 0.95), "stone", 3)
foam = deep & ~erode(deep, 1) & ((xx + yy) % 3 != 0)
paint(foam, "water", 4)
paint(shelf & ~erode(water, 1) & (rs < 0.5), "water", 4)  # a wet glint at the rim
ys_, xs_ = np.nonzero(bank & dilate(water, 3))
order = np.argsort(ys_ * PW + xs_)
done = np.zeros((PH, PW), bool)
for i in order[::5]:  # rounded earth lumps along the bank
    y, x = ys_[i], xs_[i]
    if done[y, x]:
        continue
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            yy_, xx_ = y + dy, x + dx
            if not (0 <= yy_ < PH and 0 <= xx_ < PW) or not bank[yy_, xx_]:
                continue
            d = (dx / 4.2) ** 2 + (dy / 3.2) ** 2
            if d > 1:
                continue
            done[yy_, xx_] = True
            s_ = -dx * 0.55 - dy * 0.65
            t = 4 if s_ > 1.6 else 3 if s_ > 0 else 2 if s_ > -1.6 else 1
            put_px(xx_, yy_, "path", t)
paint(water & ~shift(water, 0, 1), "path", -1)  # ink where the bank face meets the water
paint(bank & shift(water, 0, -1), "path", 1)  # bank face just above the water
paint(dilate(bank, 1) & ~bank & ~water & ~path, "grass", 1)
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
# v7: a head wider than the body with hair volume (crown, bangs, side locks), a face with
# whites, brows and a mouth, arms apart from the torso, hands, and a hair clip
VILL = [
    "................",
    ".....hhhhhh.....",
    "...hhkkkhhhhh...",
    "..hkkkhhhhhhhH..",
    ".hkkhhhhhhhhffH.",
    ".hkhhhhhhhhhhfH.",
    ".hhhdhhdhhhdhHH.",
    ".hhdllsdsdssdHH.",
    ".hHdlssssssSdHH.",
    ".hHlsrrsssrrSHH.",
    ".hHlsEesssEeSHH.",
    ".hHlsEesssEeSHH.",
    ".hHhcsssmmsScHh.",
    "..hHhdSSSSdhHh..",
    "..hhHhdSSdhHhh..",
    "..hhnbbaabbBhh..",
    "..hnbbaaaabbBB..",
    "..nbDbaaaabDBB..",
    "..nbDbaaaabDBB..",
    "..bbDggggggDBB..",
    "..bbDbaaaabDBB..",
    "..lsDbaaaabDSS..",
    "..ssDbaaaabDSm..",
    "...DbbaaaabbD...",
    "...bbbaaaabbB...",
    "..nbbbaAaabbBB..",
    "..bbbbaaaabbBB..",
    "..bbbbbbbbbbBB..",
    "..DBBBBBBBBBBD..",
    "....wwW..wwW....",
    "....wwW..wwW....",
    "...wWWW..WWWW...",
]
VILL_SIDE = [  # facing right
    "................",
    ".....hhhhhh.....",
    "...hhkkkhhhh....",
    "..hkkkhhhhhhh...",
    ".hkkhhhhhhhhhh..",
    "..kffhhhhhhhh...",
    "..hhfhhhhdhhd...",
    "..Hhhhhhdssdl...",
    "..HhhhhHdlssss..",
    "..HhhhhHslsrrs..",
    "..HhhhhHsssEes..",
    "..HHhhhHSssEess.",
    "..HHhhHdSsscss..",
    "..hHdHHdSsssm...",
    "..hhHHHHdSSS....",
    "..hhHHhdSSd.....",
    "..hHHBnbbbaa....",
    "...hBbnbbbaa....",
    "...BbnbbbbaA....",
    "...BbnDbbbaA....",
    "...Bgggggggg....",
    "...BbnDbbbaa....",
    "...BbDlsbbaa....",
    "...BbbSSbbaaa...",
    "...BBbbbbbaaa...",
    "...BBbbbbbbaa...",
    "..BBbbbbbbbaa...",
    "..BBbbbbbbbbb...",
    "..DBBBBBBBBBD...",
    ".....wWwwW......",
    ".....wWwwW......",
    ".....WWwwwW.....",
]
KEY = {
    "h": ("hair", 3), "H": ("hair", 2), "k": ("hair", 4), "d": ("hair", 1), "e": ("hair", -1),
    "r": ("hair", 1), "E": ("plaster", 4), "f": ("pink", 3),
    "s": ("skin", 3), "S": ("skin", 2), "l": ("skin", 4), "m": ("skin", 1), "c": ("pink", 3),
    "b": ("red", 2), "B": ("red", 1), "n": ("red", 3), "D": ("red", 0), "g": ("gold", 3),
    "a": ("plaster", 4), "A": ("plaster", 2), "w": ("wood", 2), "W": ("wood", 1),
}
assert len(VILL) == 32 and all(len(r) == 16 for r in VILL), [len(r) for r in VILL]
assert len(VILL_SIDE) == 32 and all(len(r) == 16 for r in VILL_SIDE), [len(r) for r in VILL_SIDE]


def from_rows(rows):
    s = Spr(16, 32)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in KEY:
                s.put(x, y, *KEY[ch])
    return s


def villager():
    s = from_rows(VILL)
    s.put(12, 4, "pink", 4)  # clip highlight
    s.put(7, 19, "gold", 4)  # buckle
    for x, y in [(7, 24), (8, 24)]:
        s.put(x, y, "plaster", 2)  # apron pocket
    return s


def villager_side():
    s = from_rows(VILL_SIDE)
    s.put(4, 5, "pink", 4)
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


def foliage(s, m, n, cx, cy, R, Ry=None, ragged=0.35, lift=True):
    """v5 leaves: a dark body under small pointed leaf shapes, each lit at the top left,
    shaded by one big sphere; ragged leaf tips on the outline."""
    h, w = m.shape
    m = m | (dilate(m, 1) & (rng.random((h, w)) < ragged))
    gy_, gx_ = np.mgrid[0:h, 0:w]
    L = np.array([-0.55, -0.65, 0.52])
    L /= np.linalg.norm(L)
    nx, ny = (gx_ + 0.5 - cx) / R, (gy_ + 0.5 - cy) / (Ry or R)
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    sh = nx * L[0] + ny * L[1] + nz * L[2]
    base = np.where(sh < 0.12, 1, np.where(sh < 0.45, 2, np.where(sh < 0.74, 3, 4)))
    s.m[m] = MID[n]
    s.t[m] = np.maximum(1, base[m]) if lift else np.maximum(0, base[m] - 1)  # v7: lift
    for y in range(-2, h, 4):
        for x in range(-3, w, 4):
            x_ = x + int(rng.integers(0, 2)) + (2 if (y // 4) % 2 else 0)
            y_ = y + int(rng.integers(0, 2))
            if not (0 <= x_ < w and 0 <= y_ < h) or not m[y_, x_]:
                continue
            b = int(base[y_, x_])
            for dx, dy, t in [(0, 0, b + (b >= 2)), (1, 0, b + (b >= 3)), (-1, 1, b), (0, 1, b), (1, 1, b), (2, 1, b - 1),
                              (-1, 2, b - 1), (0, 2, b), (1, 2, b - 1), (0, 3, b - 2), (1, 3, b - 2)]:
                X, Y = x_ + dx, y_ + dy
                if 0 <= X < w and 0 <= Y < h and m[Y, X]:
                    s.t[Y, X] = min(4, max(0, t))
    deep = m & (base == 1) & (s.t <= 1) & (rng.random((h, w)) < 0.12)
    s.t[deep] = -1
    return m


def tree():
    s = Spr(56, 72)
    cx = 28
    # trunk with root flare
    for y in range(40, 70):
        half = 4 + (y > 62) + (y > 65) + (y > 67) * 2
        for x in range(cx - half, cx + half):
            t = 3 if x < cx - 1 else 2 if x < cx + 2 else 1
            if (y * 3 + x) % 7 == 0 or (x == cx and y % 5 < 3):
                t = max(1, t - 1)
            if x == cx - 3 and y % 6 < 4:
                t = 4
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
        m = foliage(s, m, "leaf", ccx - r * 0.25, ccy - r * 0.3, r * 1.2, ragged=0.3)
        gap = behind & (shift(m, 0, 1) | shift(m, 1, 0) | shift(m, 1, 1))
        s.t[gap] = -1
        gap2 = behind & ~gap & (shift(m, 0, 2) | shift(m, 2, 1))
        s.t[gap2] = 0
    for (x0, y0), (x1, y1) in [((cx, 40), (cx, 33)), ((cx, 36), (cx - 8, 30)), ((cx, 37), (cx + 7, 31))]:
        for k in range(9):  # branches seen in the shaded underside
            x, y = round(x0 + (x1 - x0) * k / 8), round(y0 + (y1 - y0) * k / 8)
            if s.m[y, x] == MID["leaf"] and s.t[y, x] <= 1:
                s.put(x, y, "wood", 1)
                if s.m[y, x + 1] == MID["leaf"] and s.t[y, x + 1] <= 1:
                    s.put(x + 1, y, "wood", 0)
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
    gy_, gx_ = np.mgrid[0:16, 0:20]
    m = np.zeros((16, 20), bool)
    for ox, oy, r in [(6, 9, 5.5), (13, 8, 5.5), (9, 5, 5.5), (10, 10, 5.5)]:
        m |= np.hypot(gx_ + 0.5 - ox, gy_ + 0.5 - oy) <= r
    foliage(s, m, "leaf", 8, 6, 10, 8, ragged=0.3)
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


def fence_round(n):
    """Round log posts with a cut top, rails shaded where they pass behind a post."""
    s = Spr(n * T + 4, 22)
    for ry in (6, 13):
        s.rect(0, ry, n * T + 4, ry + 4, "wood", 3)
        s.rect(0, ry, n * T + 4, ry + 1, "wood", 4)
        s.rect(0, ry + 2, n * T + 4, ry + 3, "wood", 2)
        s.rect(0, ry + 3, n * T + 4, ry + 4, "wood", 1)
        for x in range(4, n * T, 7):
            s.put(x, ry + 1, "wood", 3)
            s.put(x + 1, ry + 2, "wood", 1)
    for i in range(n + 1):
        x = i * T - 3 if i else 0
        for ry in (6, 13):  # the post's shadow on the rail to its right
            s.rect(x + 7, ry, x + 9, ry + 4, "wood", 1)
            s.rect(x + 7, ry + 3, x + 9, ry + 4, "wood", 0)
        for y in range(3, 22):
            for k, t in enumerate([2, 4, 4, 3, 3, 2, 1]):
                if (y * 2 + k * 3 + i) % 11 == 0 and 0 < k < 6:
                    t = max(1, t - 1)  # bark marks
                s.put(x + k, y, "wood", t)
        for k, t in [(1, 3), (2, 4), (3, 4), (4, 3), (5, 3)]:  # cut end, a ring in the middle
            s.put(x + k, 1, "wood", t)
        for k, t in [(0, 3), (1, 4), (2, 3), (3, 2), (4, 3), (5, 3), (6, 2)]:
            s.put(x + k, 2, "wood", t)
        for k, t in [(1, 3), (2, 3), (3, 3), (4, 2), (5, 2)]:
            s.put(x + k, 3, "wood", t)
        for k in range(7):
            s.put(x + k, 4, "wood", 1 if k else 2)
    return s


def fence(n):
    if "round" in FLAGS:
        return fence_round(n)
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
    s.rect(WR, 34, WR + 10, 64, "plaster", 1)  # v7: side wall in shade for depth
    s.rect(WR, 34, WR + 10, 40, "plaster", 0)
    for y in range(42, 64, 4):
        s.rect(WR, y, WR + 10, y + 1, "plaster", 0)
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
        r = y // 6
        yy_ = y % 6
        for x in range(0, xo):
            side = x >= xb
            sx = x if not side else x - xb
            k_ = (sx + r * 5) % 10  # v7: chunky shingles 10 by 6, each shaded top to bottom
            t = [3, 3, 2, 2, 1, 0][yy_]
            if k_ == 0 or (yy_ >= 3 and k_ in (1, 9)):
                t = 0  # gap and rounded lower corners
            elif yy_ <= 1 and k_ in (1, 2, 3):
                t = 4  # lit top left of each shingle
            elif k_ == 9:
                t = max(0, t - 1)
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
    for _ in range(5):  # moss on the shingles
        x, y = rng.integers(2, 96), rng.integers(6, 28)
        for dx, dy, t in [(0, 0, 3), (1, 0, 3), (2, 0, 2), (1, -1, 4), (0, 1, 1), (1, 1, 2)]:
            if s.m[y + dy, x + dx] >= 0:
                s.put(x + dx, y + dy, "leaf", t)
    return s


def tall_grass():
    # v7: bolder, 2 pixel blades in a clump that leans, dark at the root, bright tips
    s = Spr(18, 16)
    s.outline = False
    for x in range(1, 16, 2):
        h = int(rng.integers(7, 15)) - abs(x - 8) // 3
        lean = int(rng.choice([-1, 0, 1])) if x != 8 else 0
        lean = -1 if x < 5 else 1 if x > 11 else lean
        for i in range(h):
            y = 15 - i
            off = lean * (1 if i > h * 0.5 else 0) + lean * (1 if i > h * 0.85 else 0)
            # each blade: a lit left pixel and a dark right pixel, so it stands off the lawn
            t = 0 if i < 1 else 1 if i < 3 else 3 if i < h * 0.6 else 4
            s.put(x + off, y, "grass", t)
            if i < h - 1:
                s.put(x + off + 1, y, "grass", 0)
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
    # v6: crops fill their tile and stand taller (20 by 26, feet at the bottom row)
    s = Spr(20, 26)
    if stage == 0:
        for x, y in [(6, 20), (12, 19)]:
            s.put(x, y, "soil", 4)
            s.put(x + 1, y, "soil", 3)
            s.put(x, y + 1, "soil", 1)
            s.put(x + 1, y + 1, "soil", 0)
    elif stage == 1:
        s.rect(10, 15, 11, 22, "leaf", 2)
        leaf_oval(s, 6.5, 15, 4, 2.4, vein=False)
        leaf_oval(s, 14, 13.5, 4, 2.4, vein=False)
    elif stage == 2:
        s.rect(10, 12, 11, 22, "leaf", 2)
        leaf_oval(s, 5, 16, 5, 3, vein=False)
        leaf_oval(s, 15.5, 15, 5, 3, vein=False)
        leaf_oval(s, 10.5, 9.5, 3.6, 4.6, vein=False)
    elif kind == "leafy":
        leaf_oval(s, 4.5, 18, 5, 3.4)
        leaf_oval(s, 15.5, 18, 5, 3.4)
        leaf_oval(s, 5, 11, 4.6, 3.8)
        leaf_oval(s, 15, 11, 4.6, 3.8)
        ball(s, 10, 14.5, 7, "grass")
        for x, y in [(7, 10), (9, 9), (11, 11), (8, 12)]:
            s.put(x, y, "grass", 4)
        for x, y in [(10, 18), (11, 19), (13, 16)]:
            s.put(x, y, "grass", 1)
    else:
        s.rect(15, 0, 17, 24, "wood", 3)
        s.rect(16, 0, 17, 24, "wood", 1)
        s.rect(15, 0, 17, 1, "wood", 4)
        for cx_, cy_, rx, ry in [(8, 4, 5, 3.4), (5, 11, 5, 3.4), (11, 9, 4.6, 3.4), (8, 18, 6, 3.6)]:
            leaf_oval(s, cx_, cy_, rx, ry)
        for ox, oy in [(4, 8), (10, 14), (8, 2.5), (12, 20), (5, 16)]:
            ball(s, ox, oy, 3.2, "red")
            s.put(int(ox) - 1, int(oy) - 3, "leaf", 2)
    return s


def barrel():
    s = Spr(14, 18)
    for y in range(2, 18):
        bulge = 1 if 5 <= y <= 13 else 0
        for x in range(1 - bulge, 13 + bulge):
            t = 4 if x < 3 else 3 if x < 8 else 2 if x < 11 else 1
            s.put(x, y, "wood", t)
    for y in range(4, 17):  # v7: inked stave seams
        for x in (4, 9):
            s.put(x, y, "wood", -1 if 6 <= y <= 12 else 1)
    for y in (5, 13):
        s.rect(0, y, 14, y + 1, "stone", 2)
        s.rect(0, y, 3, y + 1, "stone", 4)
        s.rect(11, y, 14, y + 1, "stone", 1)
    s.rect(1, 1, 13, 4, "wood", 1)
    s.rect(2, 1, 12, 2, "wood", 3)
    s.rect(3, 2, 11, 3, "wood", 2)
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
    s = Spr(20, 26)
    for cx_, cy_, rx, ry in [(5, 7, 3.6, 5.5), (10, 4.5, 3, 5.5), (15, 7, 3.6, 5.5)]:
        leaf_oval(s, cx_, cy_, rx, ry)
    for x, y in [(8, 12), (9, 12), (11, 12), (10, 13)]:
        s.put(x, y, "pink", 1)
    ball(s, 10, 18, 6.2, "pink", ry=5.2)
    s.put(7, 15, "plaster", 4)
    s.put(8, 15, "pink", 4)
    s.rect(9, 23, 11, 25, "pink", 1)
    for x in (3, 4, 15, 16):
        s.put(x, 22, "soil", 3)
    return s


def detail_layer():
    """v7: hand placed ground detail (note 115 detail layer): clover, small stones in grass,
    fallen leaves, worn earth by the bin, a few seed heads. Coordinates are picked by hand."""
    def clover(x, y):
        for dx, dy, t in [(0, 0, 3), (1, 0, 4), (-1, 1, 3), (0, 1, 2), (1, 1, 3), (0, 2, 1), (2, 1, 2)]:
            put_px(x + dx, y + dy, "leaf", t)

    def pebble(x, y):
        for dx, dy, n, t in [(0, 0, "stone", 4), (1, 0, "stone", 3), (2, 0, "stone", 3), (0, 1, "stone", 3),
                             (1, 1, "stone", 2), (2, 1, "stone", 1), (-1, 1, "stone", -1), (3, 1, "stone", -1),
                             (0, 2, "grass", 0), (1, 2, "grass", 0), (2, 2, "grass", 1)]:
            put_px(x + dx, y + dy, n, t)

    def leaf(x, y, n="gold"):
        for dx, dy, t in [(0, 0, 4), (1, 0, 3), (1, 1, 2), (2, 1, 3), (2, 2, 1)]:
            put_px(x + dx, y + dy, n, t)

    def seed(x, y):
        for dx, dy, t in [(0, 0, 4), (-1, -1, 4), (1, -1, 4), (0, -2, 4)]:
            put_px(x + dx, y + dy, "plaster", t)
        put_px(x, y + 1, "grass", 1)
        put_px(x, y + 2, "grass", 1)

    for x, y in [(150, 120), (204, 88), (300, 26), (62, 186), (228, 140), (134, 168), (176, 20)]:
        clover(x, y)
    for x, y in [(266, 104), (190, 158), (40, 98), (240, 64), (312, 86)]:
        pebble(x, y)
    for x, y, n in [(254, 90, "gold"), (300, 70, "red"), (262, 78, "gold"), (244, 100, "red")]:
        leaf(x, y, n)  # under the tree
    for x, y in [(212, 20), (166, 104), (98, 182), (232, 112), (24, 104)]:
        seed(x, y)
    # worn earth where people step off the plaza by the bin: path tones speckled into the grass
    r = rng.random((PH, PW))
    worn = ((xx - 140) ** 2 / 90 + (yy - 60) ** 2 / 20 <= 1) & ~path & (r < 0.55)
    paint(worn, "path", 2)
    paint(worn & (r < 0.15), "path", 3)


def scene(style):
    global img
    img = ground.copy()
    detail_layer()
    # shadows first (down and right of each standing thing)
    shadow(17 * T + 12, 5 * T, 26, 8)  # tree: a big soft pool
    shadow(15 * T + 10, 6 * T - 2, 8, 3)  # rock
    shadow(19 * T + 10, 6 * T - 1, 12, 4)  # bush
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
    shadow(5 * T + 7, 6 * T + 1, 5, 2)  # v7: a second facing, talking to the first
    items.append((97, villager_side(), 5 * T, 4 * T + 2))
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
            items.append((ry * T + 15, spr, cx * T - 2, ry * T - 9))
    for _, s, x, y in sorted(items, key=lambda i: i[0]):
        blit(s, x, y, style)
    return Image.fromarray(img.copy())


A = scene("A")
B = A
if VAR:  # test strip run: write the 1x picture and stop
    A.save(sys.argv[1] if len(sys.argv) > 1 else f"strip-{VAR}-1x.png")
    sys.exit(0)
A.resize((PW * 4, PH * 4), Image.NEAREST).save("target-v7-4x.png")

# ---------------------------------------------------------------- sheets
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
BG = (236, 224, 196)
TXT = (40, 30, 40)
Z = 3
A.save("target-v7-1x.png")
pad = 20

# close-ups at 6x: villager, tree, rock, bin, crops, A over B
Zc = 6
crops_box = (16, 104, 112, 176)
boxes = [("villagers", (5 * T - 2, 4 * T - 2, 8 * T + 2, 6 * T + 4)),
         ("tree", (17 * T - 20, 8, 17 * T + 36, 82)),
         ("rock", (15 * T - 2, 5 * T + 2, 16 * T + 4, 6 * T + 2)),
         ("bin", (7 * T - 2, 3 * T - 1, 8 * T + 2, 4 * T + 1)),
         ("crops", crops_box)]
wsum = sum((b[2] - b[0]) * Zc for _, b in boxes) + pad * (len(boxes) + 1)
hmax = max((b[3] - b[1]) * Zc for _, b in boxes)
cu = Image.new("RGB", (wsum, hmax + 40 + pad * 2), BG)
d = ImageDraw.Draw(cu)
for r, (im, lab) in enumerate([(A, "v7")]):
    x = pad
    y = pad + r * (hmax + 40 + pad)
    d.text((pad, y), lab, font=font, fill=TXT)
    for name, b in boxes:
        part = im.crop(b)
        cu.paste(part.resize((part.width * Zc, part.height * Zc), Image.NEAREST), (x, y + 34))
        d.text((x + 30, y + 4), name, font=small, fill=TXT)
        x += part.width * Zc + pad
cu.save("target-v7-closeups.png")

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
used = {tuple(int(v) for v in p) for im in (A,) for p in np.asarray(im).reshape(-1, 3)}
stray = [c for c in used if c not in LOOKUP and c not in INK.values() and c not in HUEINK.values()]
print("sizes", cu.size, pal.size, "colours used", len(used), "stray", len(stray))
