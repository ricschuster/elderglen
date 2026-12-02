# Lily pad seed (note 119 step 11.5): objects/lily-<a..e>.png, the pond's lily pads. Step
# 10.4 drew a lily as one water variant stamp, so about one tile in six had a pad and the
# pond read as dotted. Here a pad is a notched round leaf seen from a little above (an
# ellipse wider than tall), on the leaf ramp: a step 1 rim along its lower edge, step 2
# on its right edge, step 3 on the shaded half, step 4 body, step 5 on the lit upper left
# and a step 6 glint, the notch a wedge cut from the middle to the rim (the water shows through), a thin step 3
# vein opposite the notch on the larger pads, and a step 2 water shade (water ramp) one
# pixel under the lower rim. Five pictures: a large, a medium and a small pad, a large
# pad with a flower (linen petals, a bloom middle) and a medium pad with a closed bud.
# The game places them in small clusters on open water (src/core/lilypads.ts). Seeded once
# (python3 art-source/objects/legacy/lily-seed.py); the PNGs are the source from then on
# and are not rewritten from here.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(OBJ, "..", "tools"))
import px  # noqa: E402


def tok(t):
    return px.TOKEN_INDEX[t]


# (name, half width, half height, notch angle in degrees (0 = east, 90 = south), flower)
PADS = [
    ("lily-a", 6.2, 4.3, -35, None),
    ("lily-b", 4.8, 3.4, 205, None),
    ("lily-c", 3.4, 2.4, 35, None),
    ("lily-d", 6.2, 4.3, 150, "flower"),
    ("lily-e", 4.8, 3.4, -70, "bud"),
]
NOTCH = math.radians(20)  # half the wedge's opening


def pad(rx, ry, notch, flower):
    w = int(math.ceil(rx * 2)) + 1
    h = int(math.ceil(ry * 2)) + 2  # one row more for the water shade
    cx, cy = (w - 1) / 2, (h - 2) / 2
    out = np.zeros((h, w), np.uint8)
    na = math.radians(notch)
    leaf = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            u, v = (x - cx) / rx, (y - cy) / ry
            d = math.hypot(u, v)
            if d > 0.96:
                continue
            a = math.atan2(v, u)
            off = abs((a - na + math.pi) % (2 * math.pi) - math.pi)
            if off < NOTCH and d > 0.18:
                continue
            leaf[y, x] = True
    for y in range(h):
        for x in range(w):
            if not leaf[y, x]:
                continue
            u, v = (x - cx) / rx, (y - cy) / ry
            d = math.hypot(u, v)
            lit = -(u + v)  # light from the upper left
            below = y + 1 >= h or not leaf[y + 1, x]
            right = x + 1 >= w or not leaf[y, x + 1]
            if below and lit < 0.3:
                t = "L1"
            elif right and lit < 0.3:
                t = "L2"
            elif lit > 0.9 and d > 0.45:
                t = "L6"
            elif lit > 0.25:
                t = "L5"
            elif lit < -0.45:
                t = "L3"
            else:
                t = "L4"
            out[y, x] = tok(t)
    # The vein: from the middle away from the notch, on pads wide enough to show it.
    if rx >= 3.5:
        va = na + math.pi
        for k in range(1, int(rx)):
            x = int(round(cx + math.cos(va) * k * 0.9))
            y = int(round(cy + math.sin(va) * k * 0.9 * ry / rx))
            if 0 <= x < w and 0 <= y < h and leaf[y, x] and out[y, x] != tok("L1"):
                out[y, x] = tok("L3")
    # The water shade under the lower rim.
    for x in range(w):
        col = np.nonzero(leaf[:, x])[0]
        if len(col) and col[-1] + 1 < h and abs(x - cx) < rx - 0.8:
            out[col[-1] + 1, x] = tok("X2")
    mx, my = int(round(cx - rx * 0.15)), int(round(cy - ry * 0.2))
    if flower == "flower":
        # Petals in linen round a bloom middle, lit from the upper left.
        for (dx, dy), t in {(0, -1): "n4", (-1, 0): "n4", (1, 0): "n3", (0, 1): "n2",
                            (-1, -1): "n3", (1, -1): "n3", (-1, 1): "n2",
                            (1, 1): "n1", (0, 0): "y1"}.items():
            out[my + dy, mx + dx] = tok(t)
        out[my - 2, mx] = tok("n3")
        out[my, mx - 2] = tok("n3")
        out[my, mx + 2] = tok("n2")
    elif flower == "bud":
        for (dx, dy), t in {(0, -1): "n4", (0, 0): "n3", (1, 0): "n2",
                            (-1, 0): "n3"}.items():
            out[my + dy, mx + dx] = tok(t)
    return out


def main():
    for name, rx, ry, notch, flower in PADS:
        px.write_indexed(pad(rx, ry, notch, flower), os.path.join(OBJ, name + ".png"))
        print("wrote objects/" + name + ".png")


if __name__ == "__main__":
    main()
