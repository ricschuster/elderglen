# Style basics test tile set (note 99, 2026-11-29): a small original scene built from the
# construction rules measured on the owner's screenshots, so the rules can be judged before
# version 8. Run: python3 make_basics.py  (writes basics-1x.png and basics-4x.png here).
# Every ramp is built from the rules (hue bends toward yellow in light and away from it in
# shade, saturation stays high down to the darkest tone), not sampled from a screenshot.
import colorsys
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
T = 16
W, H = 10 * T, 7 * T


def ramp(hs, ss, vs):
    out = []
    for h, s, v in zip(hs, ss, vs):
        r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, s / 100, v / 100)
        out.append((round(r * 255), round(g * 255), round(b * 255)))
    return out


# Rule 1 hue track, rule 2 saturation, rule 4 tone placement. Index 0 is the darkest.
GRASS = ramp([158, 146, 124, 106, 96, 88], [88, 86, 76, 84, 82, 70], [24, 36, 50, 62, 75, 87])
DIRT = ramp([20, 27, 34, 39, 46], [84, 86, 86, 84, 48], [44, 60, 78, 91, 97])
DIRT_GRAIN = ramp([39, 40, 38], [84, 85, 85], [89, 93, 95])  # base tone jitter, +-2 to 4 V
LEAF = ramp([160, 150, 138, 126, 114, 100, 88], [90, 90, 88, 86, 85, 82, 76],
            [12, 22, 33, 47, 64, 82, 97])
BARK = ramp([8, 18, 26, 32, 38, 44], [82, 92, 94, 92, 88, 74], [24, 34, 47, 61, 75, 86])
WALL = ramp([350, 6, 24, 30, 33, 40], [90, 88, 86, 84, 72, 54], [34, 48, 66, 84, 96, 100])
ROOF = ramp([344, 354, 4, 11, 16, 24], [90, 92, 90, 86, 80, 54], [32, 46, 60, 78, 91, 98])
GLASS = ramp([236, 226, 216, 206], [42, 36, 24, 12], [60, 78, 92, 100])
SOIL = ramp([356, 10, 20, 26, 30], [72, 76, 70, 64, 60], [22, 30, 38, 46, 56])
POST = ramp([6, 16, 26, 34, 42], [46, 60, 54, 58, 66], [24, 34, 43, 54, 68])
STONE = ramp([20, 30, 36, 40, 44], [40, 30, 28, 24, 18], [22, 36, 50, 64, 80])

img = np.zeros((H, W, 3), np.uint8)
kind = np.zeros((H, W), np.uint8)  # 0 grass, 1 dirt, 2 soil, 9 object
shade = np.zeros((H, W), np.int8)  # tones to step down on the ground


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = c


# ---- ground layout -------------------------------------------------------------------
# A path band across the left two thirds, with a ragged upper and lower edge.
top = np.zeros(W, int)
bot = np.zeros(W, int)
for x in range(W):
    top[x] = 40 + int(round(1.6 * np.sin(x / 7.0) + rng.integers(0, 2)))
    bot[x] = 60 + int(round(1.4 * np.sin(x / 9.0 + 2) + rng.integers(0, 2)))
for x in range(0, 112):
    kind[top[x]:bot[x], x] = 1
# Path ends in a rounded tip near x 112.
for x in range(100, 112):
    k = (x - 100) / 12
    a, b = int(top[x] + 6 * k * k), int(bot[x] - 6 * k * k)
    kind[top[x]:bot[x], x] = 0
    kind[a:b, x] = 1
# Tilled patch: 3 by 2 tiles on the grass.
SX, SY, SW, SH = 64, 72, 48, 32
kind[SY:SY + SH, SX:SX + SW] = 2


def dist_to(mask_from, mask_to, maxd=3):
    """For pixels of mask_from: distance (1..maxd) to the nearest mask_to pixel, else 0."""
    d = np.zeros(mask_from.shape, int)
    cur = mask_to.copy()
    for k in range(1, maxd + 1):
        grown = cur.copy()
        grown[1:] |= cur[:-1]
        grown[:-1] |= cur[1:]
        grown[:, 1:] |= cur[:, :-1]
        grown[:, :-1] |= cur[:, 1:]
        ring = grown & ~cur & mask_from & (d == 0)
        d[ring] = k
        cur = grown
    return d


# ---- cast shadows (rule 6): step the receiving material down its own ramp -------------
def ellipse_shade(cx, cy, rx, ry, steps):
    yy, xx = np.mgrid[0:H, 0:W]
    e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    core = e < 0.62
    rim = (e >= 0.62) & (e < 1.0) & (((xx + yy) % 2) == 0)
    shade[core] = np.maximum(shade[core], steps)
    shade[rim] = np.maximum(shade[rim], steps - 1)


ellipse_shade(132, 62, 24, 9, 2)  # tree
ellipse_shade(30, 106, 30, 6, 1)  # house foot, mostly hidden
for x in range(124, 160, 16):  # fence posts
    ellipse_shade(x + 6, 101, 6, 2.5, 1)

# ---- grass (rule 4): busy fine noise, dominant in the low middle tones ------------------
low = rng.random((H // 4 + 2, W // 4 + 2))
low = np.kron(low, np.ones((4, 4)))[:H, :W]  # soft zones, 4 px
for y in range(H):
    for x in range(W):
        if kind[y, x] != 0:
            continue
        r = rng.random()
        t = 3 if r < 0.46 else 2 if r < 0.80 else 4 if r < 0.93 else 1
        if low[y, x] > 0.82 and t == 2:
            t = 3
        if low[y, x] < 0.15 and t == 3:
            t = 2
        img[y, x] = GRASS[max(0, t - shade[y, x])]
# Blades: a lit tip over a darker root, 1 by 2 or 1 by 3.
for _ in range(W * H // 22):
    x, y = int(rng.integers(0, W)), int(rng.integers(0, H - 2))
    if kind[y, x] or kind[y + 1, x] or kind[min(H - 1, y + 2), x]:
        continue
    s = shade[y, x]
    img[y, x] = GRASS[max(0, (5 if rng.random() < 0.18 else 4) - s)]
    img[y + 1, x] = GRASS[max(0, 3 - s)]
    if rng.random() < 0.5:
        img[min(H - 1, y + 2), x] = GRASS[max(0, 1 - s)]

# ---- dirt (rule 4): nearly flat, micro grain, sparse pebbles --------------------------
dirt = kind == 1
grassy = kind == 0
lip = dist_to(dirt, grassy, 2)  # rule 5 shadow lip
for y in range(H):
    for x in range(W):
        if not dirt[y, x]:
            continue
        c = DIRT_GRAIN[1]
        if rng.random() < 0.22:
            c = DIRT_GRAIN[0 if rng.random() < 0.5 else 2]
        if lip[y, x] == 1 or (lip[y, x] == 2 and (x + y) % 2 == 0):
            c = DIRT[2]
        if shade[y, x]:
            c = DIRT[max(0, 3 - shade[y, x])]
        img[y, x] = c
# Pebbles: small clusters, lit top left pixel, dark bottom right.
for _ in range(14):
    x, y = int(rng.integers(2, 108)), int(rng.integers(44, 56))
    if not dirt[y:y + 3, x:x + 3].all():
        continue
    img[y, x + 1] = DIRT[4]
    img[y + 1, x] = DIRT[2]
    img[y + 1, x + 1] = DIRT[3]
    img[y + 1, x + 2] = DIRT[1]
# Rule 5 fringe: grass blade tips hang over the dirt edge.
for x in range(0, 112):
    for edge, dirn in ((top[x], 1), (bot[x] - 1, -1)):
        if rng.random() < 0.55:
            n = int(rng.integers(1, 4))
            for k in range(n):
                yy = edge + dirn * k
                if 0 <= yy < H and dirt[yy, x]:
                    img[yy, x] = GRASS[4 if k == n - 1 else 3]

# ---- tilled soil with crops ----------------------------------------------------------
soil = kind == 2
for y in range(SY, SY + SH):
    for x in range(SX, SX + SW):
        c = SOIL[2]
        if rng.random() < 0.06:
            c = SOIL[1]
        if rng.random() < 0.03:
            c = SOIL[3]
        img[y, x] = c
# Ragged edge: the grass nibbles in, and the soil's top row sits in a 1 px shade.
for x in range(SX, SX + SW):
    for y in (SY, SY + SH - 1):
        if rng.random() < 0.4:
            img[y, x] = GRASS[3]
    img[SY + 1, x] = SOIL[1]
for y in range(SY, SY + SH):
    for x in (SX, SX + SW - 1):
        if rng.random() < 0.4:
            img[y, x] = GRASS[3]


def leaf(cx, cy, w, h, flip):
    """A leaf oval: darkest tone rim, body, lit top edge (rule 3: outline from the ramp)."""
    for dy in range(h):
        for dx in range(w):
            ex = (dx + 0.5 - w / 2) / (w / 2)
            ey = (dy + 0.5 - h / 2) / (h / 2)
            if ex * ex + ey * ey > 1.0:
                continue
            x = cx + (w - 1 - dx if flip else dx)
            y = cy + dy
            inner = ((dx + 1.5 - w / 2) / (w / 2 - 1)) ** 2 + ((dy + 0.5 - h / 2) / (h / 2 - 1)) ** 2
            if ex * ex + ey * ey > 0.55 and inner > 1.0:
                put(x, y, LEAF[1])
            elif dy <= 1:
                put(x, y, LEAF[5])
            else:
                put(x, y, LEAF[4] if dy < h - 2 else LEAF[3])


def crop(px, py, big):
    # Stem, then two leaves; the seed hole is a dark dot ring under it.
    put(px + 7, py + 11, SOIL[0])
    put(px + 8, py + 11, SOIL[0])
    put(px + 6, py + 11, SOIL[1])
    put(px + 9, py + 11, SOIL[1])
    if big:
        for y in range(py + 4, py + 11):
            put(px + 7, y, LEAF[2])
            put(px + 8, y, LEAF[3])
        leaf(px + 1, py + 3, 7, 5, False)
        leaf(px + 8, py + 2, 7, 5, True)
        leaf(px + 4, py, 8, 4, False)
    else:
        put(px + 7, py + 9, LEAF[3])
        put(px + 7, py + 10, LEAF[2])
        leaf(px + 3, py + 6, 5, 4, False)
        leaf(px + 8, py + 5, 5, 4, True)


for i in range(3):
    crop(SX + i * 16, SY + 2, False)
    crop(SX + i * 16, SY + 17, True)

# ---- tree (rule 7): no outline, mostly dark, lit leaf clumps toward the top -----------
CX, BASE = 132, 64
canopy = np.zeros((H, W), bool)
for y in range(0, 50):
    for x in range(CX - 26, CX + 27):
        ex = (x - CX) / 24.0
        ey = (y - 24) / 23.0
        rr = 1.0 + 0.08 * np.sin(x * 1.7) + 0.07 * np.cos(y * 1.3)
        if ex * ex + ey * ey < rr:
            canopy[y, x] = True
# Trunk first (rule 8): dark rim both sides, highlight just right of centre.
prof = [0, 1, 2, 3, 3, 4, 5, 3, 1, 0]
for y in range(38, BASE + 1):
    flare = 0 if y < BASE - 4 else (y - (BASE - 4))
    x0 = CX - 5 - flare
    cols = prof if flare == 0 else [0] + [1] * flare + prof[1:-1] + [1] * flare + [0]
    for i, t in enumerate(cols):
        tt = t if (y + i) % 7 else max(0, t - 1)  # bark grain
        put(x0 + i, y, BARK[tt])
# Canopy body: dark, darker toward the bottom and the rim.
rim = dist_to(canopy, ~canopy, 2)
for y in range(H):
    for x in range(W):
        if not canopy[y, x]:
            continue
        base = 2 if y < 18 else 1 if y < 38 else 0
        if rim[y, x] == 1:
            base = max(0, base - 1)
        img[y, x] = LEAF[base]
# Leaf clumps: scattered (not on a grid), back to front, each a small leaf lit on top.
# Dense small leaves on a jittered staggered grid: a lit tip row, a mid row, a dark gap
# below. The light falls from above: tips are brightest at the top left.
LEAF3 = [[0, 3, 3, 0], [3, 2, 2, 1], [2, 2, 1, 1], [0, 1, 1, 0]]
cells = []
for gy in range(-1, 47, 3):
    for gx in range(CX - 27, CX + 26, 4):
        cells.append((gy + int(rng.integers(0, 2)), gx + (2 if (gy // 3) % 2 else 0) + int(rng.integers(-1, 1))))
for y0, xx in sorted(cells):
    if not canopy[min(H - 1, max(0, y0 + 1)), min(W - 1, max(0, xx + 1))]:
        continue
    light = 1.18 - y0 / 48 - 0.22 * (xx - CX) / 26 + rng.normal(0, 0.1)
    top_t = 6 if light > 0.92 else 5 if light > 0.64 else 4 if light > 0.38 else 3 if light > 0.16 else 2
    for dy, row in enumerate(LEAF3):
        for dx, m in enumerate(row):
            x, y = xx + dx, y0 + dy
            if 0 <= x < W and 0 <= y < H and canopy[y, x]:
                put(x, y, LEAF[max(0, top_t - (3 - m))] if m else img[y, x])
    for dx in range(4):  # dark gap under the leaf
        x, y = xx + dx, y0 + 4
        if 0 <= x < W and 0 <= y < H and canopy[y, x]:
            put(x, y, LEAF[max(0, top_t - 4)])
# Canopy edge in the darkest leaf tone (reads as an outline, from the ramp itself).
for y in range(H):
    for x in range(W):
        if canopy[y, x] and rim[y, x] == 1:
            put(x, y, LEAF[0])
# Ragged rim: leaf tips poke out one pixel past the canopy edge.
for y in range(1, 50):
    for x in range(CX - 27, CX + 28):
        if not canopy[y, x] and rng.random() < 0.35:
            nb = canopy[y - 1:y + 2, x - 1:x + 2].sum()
            if nb >= 3:
                put(x, y, LEAF[0])
# ---- house corner (rule 9): wall planks, roof shingles, wine outline -----------------
HX, HY, HW = 4, 64, 48
ROOF_Y, WALL_Y = HY, HY + 20
INK = WALL[0]
# Roof: shingle rows, each shingle lit top left, shaded at the bottom, rounded lower corners.
for y in range(ROOF_Y, WALL_Y):
    r = (y - ROOF_Y) % 5
    off = 4 if ((y - ROOF_Y) // 5) % 2 else 0
    for x in range(HX, HX + HW):
        sx = (x - HX + off) % 8
        if r == 4:
            c = ROOF[0] if sx in (7, 0) else ROOF[1]
        elif sx == 7:
            c = ROOF[0] if r == 3 else ROOF[1]
        else:
            c = [ROOF[4], ROOF[3], ROOF[3], ROOF[2]][r]
            if sx in (0, 1) and r < 2:
                c = ROOF[5] if (r == 0 and sx == 1) else ROOF[4]
            if r == 3 and sx in (0, 6):
                c = ROOF[1]
        put(x, y, c)
# Eave: a dark band under the roof, then wall planks shaded by it.
for x in range(HX, HX + HW):
    put(x, WALL_Y, INK)
    put(x, WALL_Y + 1, ROOF[1])
for y in range(WALL_Y + 2, H):
    for x in range(HX, HX + HW):
        px = (x - HX) % 5
        t = 4 if px in (1, 2) else 5 if px == 1 and y % 3 == 0 else 3
        if px == 0:
            t = 2
        if x >= HX + HW - 3:  # corner trim board, wine
            t = 0 if x == HX + HW - 1 else 1
        if y < WALL_Y + 5:  # eave shadow on the wall
            t = max(1, t - 2 + (1 if y == WALL_Y + 4 and (x % 2) else 0))
        if y % 9 == 0 and px != 0:
            t = max(1, t - 1)
        put(x, y, WALL[t])
# Window with frame, sill and glass.
WX, WY = HX + 15, WALL_Y + 8
for y in range(WY, WY + 14):
    for x in range(WX, WX + 18):
        edge = x in (WX, WX + 17) or y in (WY, WY + 13)
        frame = x in (WX + 1, WX + 2, WX + 15, WX + 16, WX + 8, WX + 9) or y in (WY + 1, WY + 6, WY + 12)
        if edge:
            put(x, y, INK)
        elif frame:
            put(x, y, WALL[5] if y == WY + 1 or x in (WX + 1, WX + 8) else WALL[3])
        else:
            gy = y - WY
            gx = x - WX
            g = GLASS[1] if gy > 3 else GLASS[2]
            if (gx - gy) % 7 == 0:
                g = GLASS[3]
            put(x, y, g)
for x in range(WX - 1, WX + 19):
    put(x, WY + 14, WALL[5])
    put(x, WY + 15, INK)
# Outer outline: wine ink on the right and top edges of the house block.
for y in range(ROOF_Y, H):
    put(HX + HW, y, INK)
for x in range(HX, HX + HW + 1):
    put(x, ROOF_Y - 1, INK)

# ---- fence posts (rule 8): round logs, rounded caps, rails with a lit top -------------
PP = [0, 1, 2, 3, 4, 2, 0]
for i, px in enumerate(range(124, 160, 16)):
    # rails to the next post
    if px + 16 < 160:
        for ry in (84, 92):
            for x in range(px + 6, px + 17):
                put(x, ry - 1, POST[0])
                put(x, ry, POST[4])
                put(x, ry + 1, POST[2])
                put(x, ry + 2, POST[1])
                put(x, ry + 3, POST[0])
    for y in range(78, 101):
        for k, t in enumerate(PP):
            x = px + k
            if y == 78 and k in (0, 1, 5, 6):
                continue
            if y == 79 and k in (0, 6):
                continue
            c = POST[t]
            if y in (78, 79) and 0 < k < 6:
                c = POST[4] if y == 78 or k in (2, 3, 4) else POST[2]
            if y == 79 and k in (1, 5):
                c = POST[0]
            if y == 78 and k in (2, 4):
                c = POST[0]
            put(x, y, c)

# ---- a stone (pebble rule scaled up) --------------------------------------------------
SXo, SYo = 92, 112 - 12
ST = ["..0000..", ".034430.", "03443320", "02333210", ".012210.", "..0000.."]
for dy, row in enumerate(ST):
    for dx, ch in enumerate(row):
        if ch != ".":
            put(SXo + dx, SYo + dy, STONE[int(ch)])

Image.fromarray(img).save(os.path.join(HERE, "basics-1x.png"))
Image.fromarray(img).resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(HERE, "basics-4x.png"))
print("colours", len(set(map(tuple, img.reshape(-1, 3)))))
