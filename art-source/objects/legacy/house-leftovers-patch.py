# House leftovers patch (style target v8, note 99 "House leftovers (2026-11-30)").
#
# ONE-OFF PATCH, already applied. objects/house.png is the source (the seed
# objects/legacy/house-seed.py is frozen). This script edits that PNG in place from its
# state after the hand pass; it does not regenerate anything from the seed. It is kept only
# as a record of what changed. Rerunning it over the patched PNG would apply the ivy lift
# twice, so it refuses unless the PNG still matches the hand pass state (checked on the
# roof, where the old tongue layout must still be there).
#
#   python3 objects/legacy/house-leftovers-patch.py [in.png] [out.png]
#
# 1. Front roof tongues: shorter joints (a dark notch at the bottom fading out upward, no
#    joint in the shade row), softer rounded bottoms, a shade row darker under the lip and
#    notch of the course above. The per tile hash variation and the ridge and chimney
#    shades are kept by carrying each pixel's offset from the old tongue over to the new.
# 2. Right hip: calmer, lower contrast bands, joints every 9 px instead of 5, a step less
#    dark; still a step under the front.
# 3. Chimney: warm mortar (dirt 0, dark rust, instead of grey stone 1), sand (dirt 4) lit
#    tops on most stones, stone bodies and feet a step lighter off the shade side, a warmer
#    cap.
# 4. Ivy under the eave: leaf steps 1 to 4 lifted a step; lit tips (5, 6) unchanged.
import os
import sys

import numpy as np

A = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

SRC = os.path.join(A, "objects", "house.png")
src = sys.argv[1] if len(sys.argv) > 1 else SRC
dst = sys.argv[2] if len(sys.argv) > 2 else src
img = px.read_indexed(src)
H, W = img.shape
NAME = {r[1]: r[0] for r in px.RAMPS}


def c(tok):
    return px.INDEX_OF[(NAME[tok[0]], int(tok[1:]))]


def tok(i):
    return px.TOKENS[i]


EAVE_TOP, RIDGE = 25, 7


def left_edge(y):
    return 1 + (EAVE_TOP - 1 - y)


def right_edge(y):
    return W - 2 - (EAVE_TOP - 1 - y)


def hip_l(y):
    return round(22 - (y - RIDGE - 1) * 3 / 16)


def hip_r(y):
    return W - 1 - hip_l(y)


CX0, CX1, CY1 = 76, 87, 21

# ------------------------------------------------------------------ 1. front tongues
OLD = [
    [2, 2, 2, 2, 2, 2, 2, 0],
    [4, 5, 5, 4, 4, 4, 3, 0],
    [5, 5, 5, 5, 5, 4, 3, 0],
    [5, 6, 6, 6, 5, 5, 4, 0],
    [1, 5, 6, 5, 5, 4, 2, 1],
]
NEW = [  # column 7 is the joint; the course above's notch sits over column 3
    [2, 1, 1, 1, 2, 2, 2, 2],
    [4, 5, 5, 5, 4, 4, 4, 3],
    [5, 5, 6, 5, 5, 5, 4, 2],
    [5, 6, 6, 6, 5, 5, 3, 1],
    [3, 5, 6, 6, 5, 4, 2, 0],
]
front = []
for y in range(RIDGE + 1, EAVE_TOP):
    for x in range(hip_l(y) + 2, hip_r(y) - 1):
        if CX0 - 1 <= x <= CX1 + 1 and y <= CY1:
            continue
        front.append((x, y))


def cell(x, y):
    k = (EAVE_TOP - 5 - y) // 5 + (1 if (EAVE_TOP - 5 - y) % 5 else 0)
    ct = EAVE_TOP - 5 - 5 * k
    x0 = -((k * 4) % 8)
    return (x - x0) // 8, y - ct, (x - x0) % 8, k


def step(x, y):
    return px.STEP_OF[img[y, x]]


# Offset of a tile row from the old tongue: from its body pixels (old step 2 to 5, so no
# clamping hides it). Same tile, same row.
mismatch = 0
offs = {}
for x, y in front:
    ti, dy, dx, k = cell(x, y)
    o = OLD[dy][dx]
    if 2 <= o <= 5 and px.RAMP_OF[img[y, x]] == "shingle":
        offs.setdefault((k, ti, dy), []).append(step(x, y) - o)
    if o == 0 and step(x, y) != 0:
        mismatch += 1
if mismatch > 8:
    sys.exit(f"roof joints do not match the hand pass layout ({mismatch}); already patched?")
out = img.copy()
for x, y in front:
    if px.RAMP_OF[img[y, x]] != "shingle":
        continue
    ti, dy, dx, k = cell(x, y)
    vals = offs.get((k, ti, dy)) or offs.get((k, ti, 2)) or [0]
    d = max(set(vals), key=vals.count)
    n = NEW[dy][dx]
    s = n if n == 0 else min(7, max(1, n + d))
    out[y, x] = c(f"F{s}")

# ------------------------------------------------------------------ 2. right hip
for y in range(RIDGE + 1, EAVE_TOP):
    for x in range(hip_r(y) + 1, right_edge(y) - 2):
        u = right_edge(y) - x
        if u < 3:
            continue
        band, p = divmod(u - 3, 4)
        t = [4, 4, 3, 3][p]
        if (y + band * 4) % 9 == 0 and p in (1, 2):
            t = 2
        if y <= RIDGE + 1:
            t -= 1
        out[y, x] = c(f"F{t}")

# ------------------------------------------------------------------ 3. chimney
for y in range(4, CY1):
    for x in range(CX0 + 1, CX1):
        t = tok(img[y, x])
        shade = x >= CX1 - 3
        if t == "K1":  # mortar: dark rust instead of grey
            nt = "D0"
        elif t == "K4" and not shade:  # lit stone top: sand on most
            nt = "D4" if (x + 2 * y) % 4 else "K4"
        elif t in ("K3", "K2") and not shade:  # stone body and foot a step lighter
            nt = "K" + str(int(t[1]) + 1)
        else:
            nt = t
        out[y, x] = c(nt)
# Cap: a sand lit top, a warm front face (sand, stone 4, stone 3), the shade end in stone 2.
for x in range(CX0, CX1 + 1):
    if tok(img[1, x]) != "K0":
        out[1, x] = c("D4" if x < CX1 - 1 else "K4")
    out[2, x] = c("D4" if x < CX0 + 2 else ("K4" if x < CX0 + 6 else ("K3" if x < CX1 - 1 else "K2")))

# ------------------------------------------------------------------ 4. ivy under the eave
LIFT = {"L1": "L2", "L2": "L3", "L3": "L4", "L4": "L5"}
for y in range(31, 38):
    for x in range(4, 32):
        t = tok(img[y, x])
        if t in LIFT:
            out[y, x] = c(LIFT[t])

px.write_indexed(out, dst)
print("wrote", dst)
