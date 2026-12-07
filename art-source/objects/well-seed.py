#!/usr/bin/env python3
"""well-seed: the village square's well (note 126 SQ1, note 127 "The square").

Writes objects/well.png, 32 by 40, anchored at the bottom centre (16, 39): a stone ring
with courses (stone ramp), two timber posts, a windlass roller with a crank, a rope and a
timber bucket over the dark water, and a small thatch roof. Home palette; winter is the
palette variant. Deterministic. Rerun, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = True  # SQ1b: the pictures are the source now (sq1b-shape-pass.py); --force reseeds
if FROZEN and "--force" not in sys.argv:
    sys.exit("%s is frozen; the shape pass owns the pictures (use --force to reseed)" % os.path.basename(__file__))

W, H = 32, 40
I = px.NAMES.index
ST, TI, TH, LI, WA, SI = (I("stone 0"), I("timber 0"), I("thatch 0"), I("linen 0"),
                          I("water 0"), I("silver 0"))
img = np.zeros((H, W), int)
yy, xx = np.mgrid[0:H, 0:W]


def ell(cx, cy, rx, ry):
    return ((xx - cx) / (rx + 0.5)) ** 2 + ((yy - cy) / (ry + 0.5)) ** 2 <= 1.0


def rect(x0, y0, x1, y1, c):
    img[y0:y1 + 1, x0:x1 + 1] = c


# stone ring: a cylinder, the back rim above, the front wall below
body = ell(15.5, 29, 13, 4) | ell(15.5, 35, 13, 4) | ((xx >= 3) & (xx <= 28) & (yy >= 29) & (yy <= 35))
for y in range(H):
    for x in range(W):
        if not body[y, x]:
            continue
        course = (y - 29) // 4
        edge = (y - 29) % 4 == 3
        joint = (x + (2 if course % 2 else 0) + 3 * course) % 7 == 0
        c = ST + (3 if x < 11 else 2 if x < 21 else 1)
        if y >= 30 and (edge or joint):
            c = ST + 1 if x < 21 else ST
        img[y, x] = c
# outline the ring
edge = body & ~(np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1))
img[edge] = ST
# the rim top and the dark water inside
rim = ell(15.5, 29, 13, 4)
inner = ell(15.5, 29, 10, 2.4)
img[rim & ~inner] = ST + 4
img[rim & ~inner & (xx > 22)] = ST + 3
img[inner] = WA + 1
img[inner & (yy >= 30)] = WA + 2
rect(10, 29, 12, 29, WA + 3)
img[rim & ~ell(15.5, 29, 12, 3.4) & (yy <= 26)] = ST
# posts
for x0 in (5, 23):
    rect(x0, 10, x0 + 3, 29, TI)
    rect(x0 + 1, 10, x0 + 1, 29, TI + 3)
    rect(x0 + 2, 10, x0 + 2, 29, TI + 2)
    rect(x0 + 3, 10, x0 + 3, 29, TI + 1)
    rect(x0, 29, x0 + 3, 29, TI)
# windlass roller and crank
rect(8, 14, 23, 16, TI)
rect(9, 15, 22, 15, TI + 3)
rect(9, 16, 22, 16, TI + 1)
rect(24, 15, 28, 15, TI)
rect(28, 15, 28, 20, TI)
rect(27, 20, 29, 21, TI + 2)
# rope and bucket
rect(16, 17, 16, 21, LI + 2)
rect(15, 17, 15, 19, LI + 1)
rect(13, 22, 19, 22, TI)
rect(13, 23, 19, 27, TI)
rect(14, 23, 14, 26, TI + 3)
rect(15, 23, 17, 26, TI + 2)
rect(18, 23, 18, 26, TI + 1)
rect(13, 24, 19, 24, SI + 1)
rect(13, 26, 19, 26, SI + 1)
rect(14, 22, 18, 22, TI + 3)
# roof: a small thatch gable
for y in range(0, 10):
    half = 5 + int(y * 1.3)
    x0, x1 = 16 - half, 15 + half
    for x in range(max(x0, 0), min(x1, W - 1) + 1):
        c = TH + (5 if y < 2 else 4 if y < 5 else 3 if y < 8 else 2)
        if x in (x0, x1) or y == 9:
            c = TH
        elif (x + y * 2) % 5 == 0:
            c -= 1
        img[y, x] = c
rect(15, 0, 16, 0, TI + 3)
px.write_indexed(img, os.path.join(HERE, "well.png"))
print("well", img.shape, int((img > 0).sum()), "px")
