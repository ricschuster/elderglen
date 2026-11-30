# House seed (style target v8 house fix, note 99): the structure pass of objects/house.png,
# a whole cottage on the shared palette, built from the house front's stamps (shingles,
# planks, window, shutter, door, trim) plus a hip roof with rake boards, a ridge cap, a
# stone chimney, a plank deck with two steps, a lantern, a window box and ivy. Every part is
# outlined in the step 0 of its own ramp (rules 3, 9 and 12). The old facade crop is
# objects/legacy/house-front.png. Run once:
#   python3 objects/legacy/house-seed.py objects/house.png
# then the shape and hand passes edit the PNG through `px txt` and `px png`; the PNG is the
# source from then on and is not rewritten from here.
import os
import sys

import numpy as np

A = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

W, H = 118, 74
img = np.zeros((H, W), np.uint8)
I = px.INDEX_OF
NAME = {r[1]: r[0] for r in px.RAMPS}


def c(tok):
    """'F4' -> palette index (ramp letter, step)."""
    return I[(NAME[tok[0]], int(tok[1:]))]


def put(x, y, tok):
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = c(tok) if tok else 0


def hline(x0, x1, y, tok):
    for x in range(x0, x1 + 1):
        put(x, y, tok)


def stamp(name, x, y, clip=None):
    st = px.read_indexed(os.path.join(A, "stamps", name + ".png"))
    for dy in range(st.shape[0]):
        for dx in range(st.shape[1]):
            v = st[dy, dx]
            if v and 0 <= x + dx < W and 0 <= y + dy < H and (clip is None or clip[y + dy, x + dx]):
                img[y + dy, x + dx] = v


def shift(mask, n):
    """Moves every pixel under mask n steps along its own ramp (clamped)."""
    out = img.copy()
    for i in np.unique(img[mask]):
        if i:
            r, s = px.RAMP_OF[i], px.STEP_OF[i]
            top = max(k for (rr, k) in I if rr == r)
            out[mask & (img == i)] = I[(r, min(top, max(0, s + n)))]
    img[:] = out


yy, xx = np.mgrid[0:H, 0:W]

# ------------------------------------------------------------------ roof (rows 3 to 30)
EAVE_TOP, RIDGE = 25, 7  # shingles from RIDGE to EAVE_TOP - 1; eave board rows 25 to 30


def left_edge(y):
    return 1 + (EAVE_TOP - 1 - y)


def right_edge(y):
    return W - 2 - (EAVE_TOP - 1 - y)


roof = np.zeros((H, W), bool)
for y in range(RIDGE, EAVE_TOP):
    roof[y, left_edge(y):right_edge(y) + 1] = True
# Shingle courses bottom up, 5 px apart, staggered 4 (as house-surface.list).
k = 0
for y in range(EAVE_TOP - 6, RIDGE - 9, -5):
    name, x0 = ("shingle-a", -4) if k % 2 == 0 else ("shingle-b", 0)
    for x in range(x0, W, 8):
        stamp(name, x, y, roof)
    k += 1
# Rake boards up both 45 degree ends: outline, a lit band on the left, shade on the right.
for y in range(RIDGE, EAVE_TOP):
    lx, rx = left_edge(y), right_edge(y)
    for i, t in enumerate(["F0", "F6", "F5", "F0"]):
        put(lx + i, y, t)
    for i, t in enumerate(["F0", "F3", "F2", "F0"]):
        put(rx - i, y, t)
# Ridge cap, rows 3 to 7, rounded ends.
x0r, x1r = left_edge(RIDGE) - 2, right_edge(RIDGE) + 2
for y, t in [(3, "F0"), (4, "F6"), (5, "F5"), (6, "F3"), (7, "F0")]:
    hline(x0r + (1 if y in (3, 7) else 0), x1r - (1 if y in (3, 7) else 0), y, t)
for y in (4, 5, 6):
    put(x0r, y, "F0")
    put(x1r, y, "F0")
# Eave board along the front, rows 25 to 30 (rule 12: thick, a lit band, wine joints).
for y, t in [(25, "F0"), (26, "F6"), (27, "F5"), (28, "F4"), (29, "F3"), (30, "F0")]:
    hline(1 if y in (25, 30) else 0, W - 2 if y in (25, 30) else W - 1, y, t)
for y in range(26, 30):
    put(0, y, "F0")
    put(W - 1, y, "F0")
for x in range(14, W - 4, 22):  # board joints
    for y in range(26, 30):
        put(x, y, "F1")

# ------------------------------------------------------------------ chimney (stone)
CX0, CX1, CY1 = 76, 87, 20
for y in range(3, CY1 + 1):  # body: courses of blocks, lit top left
    row = (y - 3) // 3
    for x in range(CX0, CX1 + 1):
        if x in (CX0, CX1) or y == CY1:
            put(x, y, "K0")
            continue
        bx = (x - CX0 - 1 + (2 if row % 2 else 0)) % 5
        by = (y - 3) % 3
        if by == 2 or bx == 4:
            put(x, y, "K1")
        elif by == 0 and bx < 3:
            put(x, y, "K4" if x < CX0 + 5 else "K3")
        else:
            put(x, y, "K3" if x < CX0 + 4 else "K2")
for x in range(CX0 - 1, CX1 + 2):  # the cap
    put(x, 0, "K0")
    put(x, 1, "K4" if x < CX0 + 6 else "K3")
    put(x, 2, "K0")
put(CX0 - 1, 0, None)
put(CX1 + 1, 0, None)
put(CX0 - 1, 1, "K0")
put(CX1 + 1, 1, "K0")
# Its shade on the shingles to the right.
shift(roof & (xx > CX1) & (xx <= CX1 + 3) & (yy > 7) & (yy < CY1 + 2), -1)

# ------------------------------------------------------------------ wall (rows 31 to 55)
WX0, WX1, WY0, WY1 = 4, W - 5, 31, 55
wall = np.zeros((H, W), bool)
wall[WY0:WY1 + 1, WX0:WX1 + 1] = True
col = 0
for x in range(WX0, WX1 + 1, 5):
    name, y0 = ("plank-a", WY0 - 3) if col % 2 == 0 else ("plank-b", WY0 + 1)
    for y in range(y0 - 8, WY1 + 1, 8):
        stamp(name, x, y, wall)
    col += 1
for y in range(WY0, WY1 + 1, 8):  # corner trim boards
    stamp("post-trim", WX0, y, wall)
    stamp("post-trim", WX1 - 4, y, wall)
# Eave shade: two steps under the board, one below that (rule 12).
shift(wall & (yy <= WY0 + 1), -2)
shift(wall & (yy == WY0 + 2), -1)

# Windows: the left one with shutters, the right one with a window box.
stamp("shutter", 14, 34)
stamp("window", 20, 34)
stamp("shutter", 43, 34)
stamp("window", 86, 34)

# Door 16 by 24 (the door stamp without its middle rail) in a trim frame.
door = px.read_indexed(os.path.join(A, "stamps", "door.png"))
door = np.vstack([door[:11], door[15:]])
DX, DY = 62, 32
for dy in range(door.shape[0]):
    for dx in range(door.shape[1]):
        img[DY + dy, DX + dx] = door[dy, dx]
for y in range(WY0, WY1 + 1):
    put(DX - 2, y, "T0")
    put(DX - 1, y, "F4")
    put(DX + 16, y, "F3")
    put(DX + 17, y, "T0")
hline(DX - 2, DX + 17, WY0, "T0")

# Lantern on a bracket right of the door, and its glow on the siding.
glow = (np.hypot(xx - 82, yy - 42) < 5.5) & wall & (img != 0)
glow &= np.isin(img, [c(f"H{s}") for s in range(8)])
shift(glow, 1)
for x in range(80, 83):
    put(x, 37, "K0")
for y, row in [(38, "..K0.."), (39, ".K0K0K0."), (40, "K0H7H6H5K0"), (41, "K0H7H6H4K0"),
               (42, "K0H6H6H4K0"), (43, ".K0K0K0."), (44, "..K0..")]:
    toks = [row[i:i + 2] for i in range(0, len(row), 2)] if "." not in row else None
    if toks is None:
        toks = {"..K0..": ["", "", "K0", "", ""], ".K0K0K0.": ["", "K0", "K0", "K0", ""]}[row]
    for i, t in enumerate(toks):
        if t:
            put(80 + i, y, t)

# Window box under the right window, with leaves and rose flowers on the paint ramp.
for x in range(85, 110):
    put(x, 52, "H0")
    put(x, 53, "H4" if x < 100 else "H3")
    put(x, 54, "H2")
    put(x, 55, "H0")
for y in (53, 54):
    put(85, y, "H0")
    put(109, y, "H0")
for i, x in enumerate(range(86, 109)):
    h = 2 + (i * 7 % 3)
    for y in range(52 - h, 52):
        put(x, y, "L3" if (x + y) % 3 else "L4")
    put(x, 52 - h - 1, "L1")
for x in (88, 93, 98, 103, 107):
    put(x, 48, "A4")
    put(x + 1, 48, "A3")
    put(x, 49, "A3")
    put(x + 1, 49, "A2")
    put(x, 47, "A0")

# ------------------------------------------------------------------ deck and steps
# Two boards seen from above (a joint row between), a lit nosing, the front board in shade.
for x in range(2, W - 2):
    for y, t in [(56, "H1"), (57, "H4"), (58, "H4"), (59, "H3"), (60, "H1"), (61, "H4"),
                 (62, "H3"), (63, "H5"), (64, "H2"), (65, "H1"), (66, "H0")]:
        put(x, y, t)
for x in range(9, W - 4, 17):  # board end joints, staggered
    for y in (57, 58, 59):
        put(x, y, "H1")
    for y in (61, 62):
        put(x + 8, y, "H1")
for y in range(56, 67):
    put(1, y, "H0")
    put(W - 2, y, "H0")
for x in (6, 40, W - 7):  # post heads in the front board
    put(x, 64, "H1")
    put(x, 65, "H0")
# Two steps below the door, the lower one wider, each with a dark line above its tread.
for x in range(DX - 3, DX + 19):
    for y, t in [(64, "H0"), (65, "H5"), (66, "H4"), (67, "H2"), (68, "H1")]:
        put(x, y, t)
for x in range(DX - 5, DX + 21):
    for y, t in [(69, "H0"), (70, "H5"), (71, "H4"), (72, "H2"), (73, "H0")]:
        put(x, y, t)
for y in range(64, 69):
    put(DX - 4, y, "H0")
    put(DX + 19, y, "H0")
for y in range(68, 74):
    put(DX - 6, y, "H0")
    put(DX + 21, y, "H0")

# ------------------------------------------------------------------ ivy up the left corner
vine = [(7, 55), (7, 53), (8, 51), (8, 49), (7, 47), (7, 45), (8, 43), (9, 41), (9, 39),
        (8, 37), (8, 35), (9, 33), (10, 32), (12, 32), (14, 33), (16, 32), (18, 32), (20, 33),
        (23, 32), (26, 33)]
for (x0, y0), (x1, y1) in zip(vine, vine[1:]):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for t in range(n + 1):
        put(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n), "L1")
LEAF = ["..L4L3..", "L4L5L3L2", "L2L3L2L1", "..L1...."]
for i, (x, y) in enumerate(vine[::2] + [(5, 50), (11, 46), (5, 40), (11, 36), (15, 35),
                                        (21, 35), (25, 35), (13, 31)]):
    ox, oy = (-1 if i % 2 else -2), -1
    for dy, row in enumerate(LEAF):
        for dx in range(4):
            t = row[2 * dx:2 * dx + 2]
            if t != "..":
                put(x + ox + dx, y + oy + dy, t)

px.write_indexed(img, sys.argv[1] if len(sys.argv) > 1 else os.path.join(A, "objects", "house.png"))
print("wrote", sys.argv[1] if len(sys.argv) > 1 else "objects/house.png")
