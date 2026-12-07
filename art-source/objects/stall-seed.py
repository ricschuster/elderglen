#!/usr/bin/env python3
"""stall-seed: a village market stall for the square (note 126 SQ1, note 127 "The square").

Writes objects/stall.png, 48 by 48, anchored at the bottom centre (24, 47): four timber
posts, a striped cloth awning (linen and sage, a scalloped valance), a dark back panel and a
counter of planks carrying a basket of apples, a cheese, two jars and a sack. Home palette;
winter is the palette variant. Deterministic. Rerun, then `npm run art:export`.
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

W, H = 48, 48
I = px.NAMES.index
TI, SG, LI, FR, GO, AM, CR, GL, TH = (I("timber 0"), I("sage 0"), I("linen 0"), I("fruit 0"),
                                      I("gold 0"), I("amber 0"), I("cream 0"), I("azure 0"),
                                      I("thatch 0"))
img = np.zeros((H, W), int)


def rect(x0, y0, x1, y1, c):
    img[y0:y1 + 1, x0:x1 + 1] = c


# back panel (shade behind the goods) and the back posts
rect(5, 16, 42, 31, TI)
rect(6, 17, 41, 31, TI + 1)
for x in range(8, 41, 6):
    rect(x, 17, x, 31, TI)
# front posts
for x0 in (3, 41):
    rect(x0, 12, x0 + 3, 46, TI)
    rect(x0 + 1, 13, x0 + 1, 45, TI + 3)
    rect(x0 + 2, 13, x0 + 2, 45, TI + 2)
    rect(x0 + 3, 13, x0 + 3, 45, TI + 1)
# counter: top plank and front planks
rect(2, 31, 45, 33, TI)
rect(3, 31, 44, 31, TI + 4)
rect(3, 32, 44, 32, TI + 3)
rect(3, 33, 44, 33, TI + 1)
rect(7, 34, 40, 46, TI)
for x in range(8, 40):
    c = TI + (3 if (x - 8) % 8 in (1, 2) else 2)
    rect(x, 35, x, 45, c)
for x in range(7, 41, 8):
    rect(x, 34, x, 46, TI)
rect(7, 46, 40, 46, TI)
rect(8, 45, 39, 45, TI + 1)
# goods on the counter (their foot at row 30)
# basket of apples
rect(8, 25, 17, 30, TI)
rect(9, 26, 16, 29, TI + 2)
rect(9, 27, 16, 27, TI + 3)
for x, y in ((9, 23), (12, 22), (15, 23), (11, 24), (14, 24)):
    rect(x, y, x + 2, y + 2, FR + 2)
    img[y, x] = FR + 3
    img[y + 2, x + 2] = FR + 1
# a cheese wheel
rect(21, 27, 29, 30, GO)
rect(22, 24, 28, 26, GO + 3)
rect(22, 24, 22, 26, GO + 4)
rect(21, 26, 29, 26, GO + 1)
rect(22, 27, 28, 29, GO + 2)
rect(23, 25, 24, 25, GO + 4)
img[28, 26] = GO + 1
# two jars
for x0, c in ((32, GL), (36, I("sage 0"))):
    rect(x0, 25, x0 + 2, 30, c)
    rect(x0 + 1, 26, x0 + 1, 29, c + 3)
    rect(x0, 23, x0 + 2, 24, TI + 2)
    img[24, x0 + 2] = TI
# a sack at the right end
rect(38, 26, 42, 30, CR + 1)
rect(39, 27, 41, 30, CR + 3)
rect(39, 25, 41, 25, CR + 2)
rect(38, 25, 38, 25, CR)
# awning: sloped top, striped, scalloped valance
for y in range(3, 15):
    x0 = 7 - (y - 3) * 5 // 11 if y > 3 else 7
    x0 = 7 - int((y - 3) * 0.5)
    x1 = 40 + int((y - 3) * 0.5)
    for x in range(x0, x1 + 1):
        stripe = ((x - 1) // 4) % 2 == 0
        c = (SG + 3) if stripe else (LI + 3)
        if y < 5:
            c += 1
        elif y > 11:
            c -= 1 if not stripe else 1
        if y == 3 or x in (x0, x1):
            c = SG
        img[y, x] = c
for x in range(1, 47):
    stripe = ((x - 1) // 4) % 2 == 0
    base = (SG + 2) if stripe else (LI + 2)
    k = (x - 1) % 4
    depth = (15, 16, 16, 15)[k]
    for y in range(15, depth + 1):
        img[y, x] = base
    img[depth, x] = SG
    if k in (0, 3):
        pass
rect(1, 15, 46, 15, SG + 1)
for x in range(1, 47):
    if ((x - 1) // 4) % 2 == 1:
        img[15, x] = LI + 1
px.write_indexed(img, os.path.join(HERE, "stall.png"))
print("stall", img.shape, int((img > 0).sum()), "px")
