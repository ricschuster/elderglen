#!/usr/bin/env python3
"""sq1b-shape-pass: SQ1b, the shape pass on the square props (note 126).

Reads the SQ1 pictures (well-sq1.png, stall-sq1.png, kept as the record) and writes well.png,
stall.png, fence-sq-left/mid/right.png (fence-sq-post.png is unchanged) and their -winter
siblings (snow caps by the OU1b rules). Rerunning redoes the whole pass.
  1. well: a round stone well seen from the front and above: a wider ring, a rim of capstones
     (radial joints, light from the upper left), a dark mouth under a shaded back wall, coursed
     front wall; the thatch roof, posts, windlass and rope stay, the bucket hangs over the mouth;
  2. fence: 16 px pieces, rails run edge to edge with no edge column, a 6 px post centred in each
     piece (left and right ends: rails stop at the post), so any run joins seamlessly;
  3. stall: a 4 px scalloped valance, a shadow band under the awning, three goods groups (a
     basket of apples, a stack of cheeses, two jars) of readable size.
Run from art-source/:   python3 objects/sq1b-shape-pass.py
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.NAMES.index
ST, TI, WA, LI, SI = I("stone 0"), I("timber 0"), I("water 0"), I("linen 0"), I("silver 0")
SG, FR, GO, AM, CR = I("sage 0"), I("fruit 0"), I("gold 0"), I("amber 0"), I("cream 0")
GL, SN = I("azure 0"), I("lawn 0")
SNOW, SNOW2, SNOW3 = SN + 7, SN + 6, SN + 5


def rd(n):
    return px.read_indexed(os.path.join(HERE, n)).astype(int)


def wr(a, n):
    px.write_indexed(a, os.path.join(HERE, n))
    print(n, a.shape)


def rect(a, x0, y0, x1, y1, c):
    a[y0:y1 + 1, x0:x1 + 1] = c


def snow_tops(a, rows, depth=1, cols=None):
    """Snow on every pixel with open air above it inside rows (y0, y1)."""
    out = a.copy()
    for x in range(a.shape[1]):
        if cols and not (cols[0] <= x <= cols[1]):
            continue
        for y in range(rows[0], rows[1] + 1):
            if a[y, x] and (y == 0 or a[y - 1, x] == 0):
                out[y, x] = SNOW
                for d in range(1, depth):
                    if y + d <= rows[1] and a[y + d, x]:
                        out[y + d, x] = SNOW2 if d == 1 else SNOW3
    return out


# ---------------------------------------------------------------- well
def well():
    rec = rd("well-sq1.png")
    H, W = rec.shape
    a = rec.copy()
    a[22:, :] = 0
    # the old posts below row 22 go; keep windlass, rope, roof from the record
    yy, xx = np.mgrid[0:H, 0:W]

    def ell(cx, cy, rx, ry):
        return ((xx - cx) / (rx + 0.5)) ** 2 + ((yy - cy) / (ry + 0.5)) ** 2 <= 1.0

    cx, cy0, cy1 = 15.5, 30, 34
    rim = ell(cx, cy0, 15, 5)
    body = rim | ell(cx, cy1, 15, 5) | ((xx >= 1) & (xx <= 30) & (yy >= cy0) & (yy <= cy1))
    mouth = ell(cx, cy0, 11, 3)
    for y in range(H):
        for x in range(W):
            if not body[y, x]:
                continue
            if rim[y, x]:
                # capstones: radial joints every 22 degrees, a block lit from the upper left
                ang = math.atan2((y - cy0) * 3.0, x - cx)
                blk = int((ang + math.pi) / (math.pi / 8.0))
                c = ST + (4 if (x < 14 and y < 31) else 3)
                if x > 22:
                    c = ST + 2
                if (blk % 2) and x > 18:
                    c = max(ST + 1, c - 1)
                if abs(((ang + math.pi) % (math.pi / 8.0)) - 0.0) < 0.09 and y != cy0:
                    c = ST + 1
                a[y, x] = c
            else:
                course = (y - 33) // 3
                edge = (y - 33) % 3 == 2
                joint = (x + 5 * course) % 9 == 0
                c = ST + (3 if x < 11 else 2 if x < 21 else 1)
                if edge or joint:
                    c = ST + 1 if x < 21 else ST
                a[y, x] = c
    outline = body & ~(np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1))
    a[outline] = ST
    # the mouth: shaded back wall of the shaft above dark water
    a[mouth] = WA + 1
    a[mouth & (yy < 30)] = ST + 1
    a[mouth & (yy < 29)] = ST
    a[ell(cx, cy0 + 1, 8, 1.5) & mouth] = WA
    rect(a, 10, 32, 12, 32, WA + 3)
    rect(a, 11, 33, 11, 33, WA + 2)
    # bucket (record) over the mouth
    for (x0, y0, x1, y1) in ((13, 22, 19, 27),):
        a[y0:y1 + 1, x0:x1 + 1] = rec[y0:y1 + 1, x0:x1 + 1]
    # the post feet stand on the rim
    for x0 in (5, 23):
        rect(a, x0, 22, x0 + 3, 31, TI)
        rect(a, x0 + 1, 22, x0 + 1, 31, TI + 3)
        rect(a, x0 + 2, 22, x0 + 2, 31, TI + 2)
        rect(a, x0 + 3, 22, x0 + 3, 31, TI + 1)
        rect(a, x0, 31, x0 + 3, 31, TI)
    return a


# ---------------------------------------------------------------- fence
POST = rd("fence-post-v2.png")[:, 4:12]
POST = np.delete(POST, [2, 4], axis=1)  # G J K I H G: six wide


def grain(x, row):
    return {0: TI + 3 if x % 8 else TI + 4, 1: TI + 2, 2: TI + 2 if x % 5 else TI + 1, 3: TI + 1}[row]


def rails(x0, x1):
    a = np.zeros((24, 16), int)
    for top in (5, 14):
        for x in range(x0, x1 + 1):
            a[top, x] = TI
            a[top + 5, x] = TI
            a[top + 1, x] = TI + 3 if x % 7 else TI + 4
            a[top + 2, x] = TI + 2 if x % 5 else TI + 3
            a[top + 3, x] = TI + 1 if x % 6 else TI + 2
            a[top + 4, x] = TI + 1
    return a


def fence(kind):
    a = rails({"left": 8, "mid": 0, "right": 0}[kind], {"left": 15, "mid": 15, "right": 7}[kind])
    a[:, 5:11] = np.where(POST > 0, POST, a[:, 5:11])
    return a


# ---------------------------------------------------------------- stall
def blob(a, x0, y0, w, h, body, hi, lo, line):
    for y in range(h):
        for x in range(w):
            dx, dy = (x + 0.5 - w / 2) / (w / 2), (y + 0.5 - h / 2) / (h / 2)
            if dx * dx + dy * dy <= 1.05:
                a[y0 + y, x0 + x] = body
    m = a[y0:y0 + h, x0:x0 + w].copy()
    for y in range(h):
        for x in range(w):
            if m[y, x] == body:
                a[y0 + y, x0 + x] = hi if (x <= w // 3 and y <= h // 3) else lo if (x >= w - 2 and y >= h - 2) else body


def stall():
    rec = rd("stall-sq1.png")
    a = rec.copy()
    # clear the goods and the awning's valance region, rebuild them
    rect(a, 7, 16, 40, 30, TI + 1)
    for x in range(8, 41, 6):
        rect(a, x, 17, x, 30, TI)
    # awning valance: 4 px scallops, rows 15 to 18
    for x in range(1, 47):
        stripe = ((x - 1) // 4) % 2 == 0
        base = (SG + 2) if stripe else (LI + 2)
        k = (x - 1) % 4
        depth = (17, 18, 18, 17)[k]
        for y in range(15, 19):
            a[y, x] = 0
        for y in range(15, depth + 1):
            a[y, x] = base
        a[depth, x] = SG
        a[15, x] = (SG + 1) if stripe else (LI + 1)
        if k == 0:
            a[depth, x] = SG
    for x in (0, 47):
        a[15:18, x] = 0
    # shadow under the awning
    rect(a, 6, 19, 42, 22, TI)
    rect(a, 6, 23, 42, 23, TI + 1)
    for x in range(8, 41, 6):
        rect(a, x, 19, x, 23, TI)
    # counter top row 31 stays; goods stand on row 30
    # basket of apples (x 8 to 19)
    rect(a, 8, 26, 19, 30, TI)
    rect(a, 9, 27, 18, 29, TI + 2)
    rect(a, 9, 28, 18, 28, TI + 3)
    for x in range(10, 19, 3):
        a[27:30, x] = TI + 1
    for (x, y) in ((8, 22), (12, 22), (16, 22), (10, 19), (14, 19)):
        blob(a, x, y + 1 if y == 22 else y + 3, 4, 4, FR + 2, FR + 4, FR + 1, FR)
    for (x, y) in ((8, 23), (12, 23), (16, 23), (10, 22), (14, 22)):
        a[y, x + 1] = FR + 4
    rect(a, 12, 20, 13, 20, TI + 3)  # a leaf stalk
    # cheeses (x 21 to 31): a big wheel with a cut wedge, a small one on top
    rect(a, 21, 26, 31, 30, GO)
    rect(a, 22, 24, 30, 25, GO + 3)
    rect(a, 22, 26, 30, 26, GO + 4)
    rect(a, 22, 27, 30, 29, GO + 2)
    rect(a, 22, 29, 30, 29, GO + 1)
    rect(a, 27, 27, 30, 29, CR + 2)  # the cut face
    rect(a, 28, 27, 30, 27, CR + 3)
    rect(a, 21, 25, 21, 25, GO)
    rect(a, 31, 25, 31, 25, GO)
    rect(a, 22, 23, 30, 23, GO)
    rect(a, 23, 20, 28, 22, GO + 2)
    rect(a, 23, 20, 28, 20, GO + 4)
    rect(a, 22, 21, 22, 22, GO)
    rect(a, 29, 21, 29, 22, GO)
    rect(a, 23, 22, 28, 22, GO + 1)
    # jars (x 33 to 39): a tall honey jar and a jam jar, cloth lids
    for x0, h, body, hi in ((33, 9, AM + 2, AM + 4), (38, 7, FR + 2, FR + 4)):
        top = 30 - h + 1
        rect(a, x0, top, x0 + 3, 30, body)
        rect(a, x0, top, x0, 30, body - 1)
        rect(a, x0 + 3, top, x0 + 3, 30, body - 1)
        rect(a, x0 + 1, top + 2, x0 + 1, top + h - 3, hi)
        rect(a, x0, 30, x0 + 3, 30, TI)
        rect(a, x0, top - 1, x0 + 3, top, LI + 3)
        rect(a, x0, top, x0 + 3, top, LI + 1)
        a[top - 1, x0 + 3] = LI + 2
        rect(a, x0, top + 1, x0 + 3, top + 1, TI + 3)
    return a


def winter(a, kind):
    if kind == "well":
        b = snow_tops(a, (0, 12), 3)
        b = snow_tops(b, (24, 38), 1, (1, 30))
        # the roof's lower pixels in the snow ramp stay thatch; the rim's top gets a light cap
        return b
    if kind == "stall":
        return snow_tops(a, (0, 14), 2)
    if kind == "fence":
        return snow_tops(a, (0, 23), 1)


if __name__ == "__main__":
    w = well()
    wr(w, "well.png")
    wr(winter(w, "well"), "well-winter.png")
    s = stall()
    wr(s, "stall.png")
    wr(winter(s, "stall"), "stall-winter.png")
    for k in ("left", "mid", "right"):
        f = fence(k)
        wr(f, f"fence-sq-{k}.png")
        wr(winter(f, "fence"), f"fence-sq-{k}-winter.png")
    p = rd("fence-sq-post.png")
    wr(winter(p, "fence"), "fence-sq-post-winter.png")
