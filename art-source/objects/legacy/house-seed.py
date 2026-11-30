# House seed (style target v8 house fix, note 99): the structure pass of objects/house.png,
# a whole cottage on the shared palette, built from the house front's stamps (shingles,
# planks, window, shutter, door, trim) plus a hip roof with rake boards, a ridge cap, a
# stone chimney, a plank deck with two steps, a lantern, a window box and ivy. Every part is
# outlined in the step 0 of its own ramp (rules 3, 9 and 12). The old facade crop is
# objects/legacy/house-front.png. The shape pass (2026-11-30) is built in here too, so both
# passes are reproducible: shingle courses of rounded tongues with a staggered rhythm, lit
# and shaded hip faces, a warm fieldstone chimney with a cap, deck boards with seams and a
# lantern glow, steps with lit treads and shaded risers, ivy in leaf clusters, a bigger
# lantern, and a last pass that sets any edge pixel off step 0 or 1 to step 0. Run:
#   python3 objects/legacy/house-seed.py objects/house.png
# The hand pass edits the PNG through `px txt` and `px png` (or Aseprite); from then on the
# PNG is the source and is not rewritten from here.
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


def h01(*a):
    """A stable hash of integers to 0..1 (per tile and per board variation)."""
    v = 2166136261
    for t in a:
        v = ((v ^ (t & 0xFFFF)) * 16777619) & 0xFFFFFFFF
    v ^= v >> 13
    v = (v * 0x5BD1E995) & 0xFFFFFFFF
    v ^= v >> 15
    return (v & 0xFFFF) / 65536


yy, xx = np.mgrid[0:H, 0:W]

# ------------------------------------------------------------------ roof (rows 3 to 30)
EAVE_TOP, RIDGE = 25, 7  # shingles from RIDGE to EAVE_TOP - 1; eave board rows 25 to 30


def left_edge(y):
    return 1 + (EAVE_TOP - 1 - y)


def right_edge(y):
    return W - 2 - (EAVE_TOP - 1 - y)




def hip_l(y):  # the left hip line, from the ridge end down to the eave (shape pass)
    return round(22 - (y - RIDGE - 1) * 3 / 16)


def hip_r(y):
    return W - 1 - hip_l(y)


roof = np.zeros((H, W), bool)
for y in range(RIDGE, EAVE_TOP):
    roof[y, left_edge(y):right_edge(y) + 1] = True
# Shingle courses (shape pass, rule 12): rounded tongues 8 px wide and 5 px tall, bottom up
# from the eave, each course staggered 4 px, the top row in the shade of the course above,
# the down slope tip lit 2 px deep, wine joints. A tile now and then sits a step darker or
# lighter (hash) so the rhythm is not a stripe pattern.
TONGUE = [
    ["F1", "F1", "F1", "F1", "F1", "F1", "F1", "F0"],
    ["F3", "F3", "F2", "F3", "F3", "F2", "F2", "F0"],
    ["F3", "F4", "F3", "F3", "F3", "F2", "F2", "F0"],
    ["F4", "F5", "F5", "F5", "F4", "F4", "F3", "F0"],
    ["F1", "F4", "F6", "F5", "F5", "F4", "F1", "F1"],
]
front = roof.copy()
hipL = np.zeros((H, W), bool)
hipR = np.zeros((H, W), bool)
for y in range(RIDGE, EAVE_TOP):
    hipL[y, left_edge(y):hip_l(y)] = True
    hipR[y, hip_r(y) + 1:right_edge(y) + 1] = True
front &= ~hipL & ~hipR


def course_fill(mask, stagger, light):
    for k, ct in enumerate(range(EAVE_TOP - 5, RIDGE - 5, -5)):
        x0 = -((k * 4 + stagger) % 8)
        for ti, tx in enumerate(range(x0, W, 8)):
            v = h01(k, ti, stagger)
            d = -1 if v < 0.18 else (1 if v > 0.86 else 0)
            for dy in range(5):
                for dx in range(8):
                    x, y = tx + dx, ct + dy
                    if 0 <= x < W and 0 <= y < H and mask[y, x]:
                        t = TONGUE[dy][dx]
                        s = int(t[1])
                        if s > 0:
                            s = min(7, max(1, s + d + light))
                        put(x, y, f"F{s}")


course_fill(front, 0, 0)
course_fill(hipL, 2, 2)  # the lit hip (light from the top left)
course_fill(hipR, 6, -1)  # the shaded hip
shift(hipR & (img != c("F0")), -1)
# The top course sits under the ridge cap's shade.
shift(roof & (yy <= RIDGE + 1), -1)
# Edge boards up both ends (the hips' side eaves, seen edge on): lit left, shaded right.
for y in range(RIDGE, EAVE_TOP):
    lx, rx = left_edge(y), right_edge(y)
    for i, t in enumerate(["F0", "F6", "F5"]):
        put(lx + i, y, t)
    for i, t in enumerate(["F0", "F2", "F3"]):
        put(rx - i, y, t)
    # Hip caps: a raised line, lit on its sun side, with a wine seam onto the front slope.
    if y > RIDGE:
        put(hip_l(y), y, "F6")
        put(hip_l(y) + 1, y, "F0")
        put(hip_r(y), y, "F4")
        put(hip_r(y) - 1, y, "F0")
# Ridge cap, rows 3 to 7, rounded ends, cap joints, the right end in shade.
x0r, x1r = left_edge(RIDGE) - 2, right_edge(RIDGE) + 2
for y, t in [(3, "F0"), (4, "F6"), (5, "F5"), (6, "F3"), (7, "F0")]:
    hline(x0r + (1 if y in (3, 7) else 0), x1r - (1 if y in (3, 7) else 0), y, t)
for y in (4, 5, 6):
    put(x0r, y, "F0")
    put(x1r, y, "F0")
for x in range(x0r + 9, x1r - 3, 10):
    put(x, 4, "F4")
    put(x, 5, "F3")
    put(x, 6, "F1")
shift(roof & (yy >= 4) & (yy <= 6) & (xx > x1r - 14) & (img != c("F0")), -1)
put(x0r + 1, 4, "F7")
put(x0r + 2, 4, "F7")
# Eave board along the front, rows 25 to 30 (rule 12: thick, a lit band, wine joints).
for y, t in [(25, "F0"), (26, "F6"), (27, "F5"), (28, "F4"), (29, "F3"), (30, "F0")]:
    hline(1 if y in (25, 30) else 0, W - 2 if y in (25, 30) else W - 1, y, t)
for y in range(26, 30):
    put(0, y, "F0")
    put(W - 1, y, "F0")
for x in range(14, W - 4, 22):  # board joints, a lit pixel after each
    for y in range(26, 30):
        put(x, y, "F1")
    put(x + 1, 26, "F7")
shift((yy >= 26) & (yy <= 29) & (xx > W - 20) & (img != c("F0")) & (img != c("F1")), -1)

# ------------------------------------------------------------------ chimney (shape pass)
# Warm fieldstone: blocks of varied width in courses, stone bodies with a pale sand lit
# corner (dirt 4), some sand faced blocks, dark rust mortar (dirt 0, stone 1 in shade), the right three
# columns in shade, a cap slab with a lit top and a dark flue, a flashing at the foot.
CX0, CX1, CY1 = 76, 87, 21
for y in range(4, CY1 + 1):
    for x in range(CX0, CX1 + 1):
        put(x, y, "K0" if x in (CX0, CX1) or y == CY1 else "D0")
row, y = 0, 5
while y + 1 < CY1:
    x = CX0 + 1 - (row % 2) * 2
    bi = 0
    while x < CX1:
        wdt = 3 + int(h01(row, bi, 7) * 3)
        warm = h01(row, bi, 9) > 0.55
        for bx in range(max(x, CX0 + 1), min(x + wdt - 1, CX1)):
            for by in (0, 1):
                shade = bx >= CX1 - 3
                if by == 0 and bx == max(x, CX0 + 1):
                    t = "D4" if not shade else "K3"
                elif warm:
                    t = ("D4" if by == 0 else "K4") if not shade else ("K3" if by == 0 else "K2")
                else:
                    t = ("K4" if by == 0 else "K3") if not shade else ("K2" if by == 0 else "K1")
                put(bx, y + by, t)
        x += wdt
        bi += 1
    row += 1
    y += 3
for y in range(4, CY1):  # mortar on the shade side one step darker
    for x in range(CX1 - 3, CX1):
        if img[y, x] == c("D0"):
            put(x, y, "K1")
# Cap: rows 0 to 3, one wider each side, lit top with a dark flue, front face, a shade line.
for x in range(CX0 - 1, CX1 + 2):
    put(x, 0, "K0")
    put(x, 1, "D4" if x < CX0 + 7 else "K4")
    put(x, 2, "K2" if x < CX1 - 2 else "K1")
    put(x, 3, "K0")
for x in range(CX0 + 3, CX1 - 2):
    put(x, 1, "K0")
put(CX0 - 1, 0, None)
put(CX1 + 1, 0, None)
for y in (1, 2):
    put(CX0 - 1, y, "K0")
    put(CX1 + 1, y, "K0")
put(CX0 + 2, 1, "K4")
# Its shade on the shingles to the right, and a darker row along its foot.
shift(roof & (xx > CX1) & (xx <= CX1 + 3) & (yy > 7) & (yy < CY1 + 2) & (img != c("F0")), -1)
shift(roof & (xx >= CX0) & (xx <= CX1 + 1) & (yy == CY1 + 1) & (img != c("F0")), -1)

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

# Lantern (shape pass: bigger, left of the door, 7 by 11 on a bracket from the door frame),
# a two step glow on the siding and a soft pool on the deck.
LX, LY = 51, 36  # top left of the lantern
glow = wall & np.isin(img, [c(f"H{s}") for s in range(8)])
shift(glow & (np.hypot(xx - (LX + 3), (yy - (LY + 5)) * 0.9) < 8.5), 1)
shift(glow & (np.hypot(xx - (LX + 3), (yy - (LY + 5)) * 0.9) < 4.5), 1)
for x in range(LX + 3, DX - 1):
    put(x, LY - 1, "K0")
put(DX - 3, LY - 2, "K0")
put(LX + 3, LY, "K0")
LANTERN = [
    "....K0K0K0....",
    "..K0K3K2K1K0..",
    "K0K3K2K2K1K1K0",
    "..K0D4D4D3K0..",
    "..K0D4D4D3K0..",
    "..K0D4D4D2K0..",
    "..K0D3D3D2K0..",
    "K0K2K1K1K1K1K0",
    "....K0K1K0....",
    "......K0......",
]
for dy, row in enumerate(LANTERN):
    for dx in range(7):
        t = row[2 * dx:2 * dx + 2]
        if t != "..":
            put(LX + dx, LY + 1 + dy, t)
put(LX + 2, LY + 5, "D4")  # the flame's bright spot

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
# Deck (shape pass): two boards seen from above, each with a lit top edge, a grain streak
# now and then, staggered end joints with a lit edge and nail heads, a dark seam between,
# the wall's shade along the back, a lit nosing and the front fascia in shade.
for x in range(2, W - 2):
    for y, t in [(56, "H1"), (57, "H5"), (58, "H4"), (59, "H3"), (60, "H0"), (61, "H5"),
                 (62, "H4"), (63, "H6"), (64, "H3"), (65, "H2"), (66, "H0")]:
        put(x, y, t)
for (y0, y1, off) in [(57, 59, 0), (61, 62, 1)]:
    x, j = 4 + off * 9, 0
    while x < W - 4:
        for y in range(y0, y1 + 1):
            put(x, y, "H1")
            put(x + 1, y, "H5" if y > y0 else "H6")
        put(x - 2, y0 + 1, "H2")
        put(x + 3, y0 + 1, "H2")
        x += 14 + int(h01(y0, j) * 8)
        j += 1
for y in (58, 62):  # grain streaks
    for j in range(16):
        gx = 4 + int(h01(y, j, 3) * (W - 14))
        for k in range(3 + int(h01(y, j, 5) * 4)):
            if img[y, gx + k] == c("H4"):
                put(gx + k, y, "H3")
for y in range(56, 67):
    put(1, y, "H0")
    put(W - 2, y, "H0")
for x in (6, 40, W - 7):  # post heads in the front fascia
    put(x - 1, 64, "H4")
    put(x, 64, "H2")
    put(x, 65, "H1")
# The lantern's pool of light on the deck boards.
pool = (np.hypot(xx - (LX + 3), (yy - 59) * 2.2) < 9) & (yy >= 57) & (yy <= 62)
shift(pool & (img != c("H0")) & (img != c("H1")), 1)
# Steps (shape pass): two steps below the door, the lower one wider; each a lit tread with
# a bright nosing, a shaded riser, lit left end and shaded right end, and the upper step's
# shade across the back of the lower tread.
for (x0, x1, y0) in [(DX - 3, DX + 18, 64), (DX - 5, DX + 20, 69)]:
    for x in range(x0, x1 + 1):
        for dy, t in enumerate(["H0", "H5", "H6", "H3", "H1"]):
            put(x, y0 + dy, t)
    for x in range(x0 + 6, x1, 9):
        put(x, y0 + 1, "H3")
    for dy in range(1, 5):
        put(x0 - 1, y0 + dy, "H0")
        put(x0, y0 + dy, ["H6", "H7", "H4", "H2"][dy - 1])
        put(x1, y0 + dy, ["H3", "H4", "H2", "H0"][dy - 1])
        put(x1 + 1, y0 + dy, "H0")
hline(DX - 4, DX + 19, 69, "H0")
hline(DX - 4, DX + 19, 70, "H4")
put(DX - 4, 70, "H6")
hline(DX - 6, DX + 21, 73, "H0")
for y in range(64, 69):
    put(DX - 4, y, "H0")
    put(DX + 19, y, "H0")

# ------------------------------------------------------------------ ivy up the left corner
# Shape pass: the vine with leaf clusters (four by three pointed leaves, three to five a
# cluster, lit at the top, shaded below), gaps of siding between clusters.
vine = [(7, 55), (7, 53), (8, 51), (8, 49), (7, 47), (7, 45), (8, 43), (9, 41), (9, 39),
        (8, 37), (8, 35), (9, 33), (10, 32), (12, 32), (14, 33), (16, 32), (18, 32), (20, 33),
        (23, 32), (26, 33)]
for (x0, y0), (x1, y1) in zip(vine, vine[1:]):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for t in range(n + 1):
        put(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n), "L1")
LEAF_A = ["L4L3..", "L3L3L2", "..L2L1"]
LEAF_B = ["..L3L4", "L2L3L3", "L1L2.."]
CLUSTER = [(-3, -3, 2, "A"), (1, -3, 1, "B"), (-4, 0, 0, "A"), (2, 0, 0, "B"), (-1, 2, -1, "A")]
SMALL = [(-2, -3, 1, "B"), (1, -1, 0, "A"), (-3, 1, -1, "B")]
spots = [(8, 53, CLUSTER), (7, 46, SMALL), (9, 41, CLUSTER), (9, 35, SMALL), (14, 33, CLUSTER),
         (21, 32, SMALL), (26, 34, SMALL)]
for cx, cy, leaves in spots:
    for ox, oy, d, kind in leaves:
        for dy, row in enumerate(LEAF_A if kind == "A" else LEAF_B):
            for dx in range(3):
                t = row[2 * dx:2 * dx + 2]
                if t != ".." and cx + ox + dx >= 5:
                    s = min(6, max(1, int(t[1]) + d))
                    put(cx + ox + dx, cy + oy + dy, f"L{s}")

# ------------------------------------------------------------------ edge pass
# Any pixel on the silhouette (touching transparency or the frame) that is not step 0 or 1
# of its ramp goes to step 0 (rule 3: the outline is the material's own darkest step).
op = img != 0
pad = np.pad(op, 1, constant_values=False)
edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
for y, x in zip(*np.nonzero(edge)):
    i = img[y, x]
    if px.STEP_OF[i] > 1:
        img[y, x] = I[(px.RAMP_OF[i], 0)]

px.write_indexed(img, sys.argv[1] if len(sys.argv) > 1 else os.path.join(A, "objects", "house.png"))
print("wrote", sys.argv[1] if len(sys.argv) > 1 else "objects/house.png")
