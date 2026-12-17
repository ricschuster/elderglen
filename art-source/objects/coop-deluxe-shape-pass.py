#!/usr/bin/env python3
"""coop-deluxe-shape-pass: the F2db shape pass on the deluxe coop (note 137), reproducible.

Reads the F2d seed PNGs (as the frozen seed wrote them, kept as build/coop-deluxe-f2d.png and
build/coop-deluxe-winter-f2d.png, so a rerun is deterministic) and redraws the deluxe
additions at shape level. The body, main roof, lean-to, window and hatch came from the F2h big
coop's hand round and are not touched: the dovecote's and the feeder's areas are first cleared
back to the F2h big coop (read with `git show`), then drawn again from hand lists. Size 96 by
100, anchor (48, 99), footprint and door opening (x 17 to 31, rows 63 to 95) unchanged.

  1. Dovecote roof: oak shingles in courses (one tone per shingle, a joint tick per shingle,
     lit on the left plane), a verge of shingle ends, a bargeboard and an oak ridge capping.
  2. Dovecote foot: the sole plate follows the lean-to roof's fall, a lead flashing apron
     under it and the plate's shadow on the shingles below.
  3. Feeder: a lidded hopper with room on both sides (lit lid top, lid edge, lit and shade
     faces, its shadow on the wall), a narrow chute with two straps.
  4. Trough: a back rim, grain, a lit top lip, a dark underside on two feet and its shadow on
     the plinth.
  5. Two doves, one on each of the upper ledges.
  6. Weathervane: an iron hen on a short arrow on a plain post, no cross arms.
  7. Winter: snow on the dovecote roof with a ragged edge over the showing eave shingles (the
     main roof's tones), caps on the tie beam, ledges, hopper lid and in the trough.
  8. Mass: the dovecote is taller (apex row 27, body to the lean-to roof) with three tiers of
     pigeonholes, so the top tier reads at 3x beside the big coop.

Run from art-source/:  python3 objects/coop-deluxe-shape-pass.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
BIG = "3412b1c1"                     # the F2h big coop commit
SEEDS = {False: os.path.join(HERE, "..", "build", "coop-deluxe-f2d.png"),
         True: os.path.join(HERE, "..", "build", "coop-deluxe-winter-f2d.png")}
OUT = {False: os.path.join(HERE, "coop-deluxe.png"),
       True: os.path.join(HERE, "coop-deluxe-winter.png")}


def c(ramp, s):
    return I[(ramp, s)]


O = c("timber", 0)
V = c("void", 0)
H = {k: c("siding", k) for k in range(8)}
M = {k: c("timber", k) for k in range(5)}
B = {k: c("bark", k) for k in range(7)}
LW = {k: c("limewash", k) for k in range(7)}
SV = {k: c("silver", k) for k in range(6)}
SN = {k: c("lawn", k) for k in range(8)}
K = {k: c("stone", k) for k in range(5)}
SNOW = set(SN.values())
SHINGLE = set(M.values()) | set(B.values())
STONE = set(K.values())


def git_png(name):
    blob = subprocess.run(["git", "show", f"{BIG}:art-source/objects/{name}"], cwd=HERE,
                          check=True, capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        f.write(blob)
        f.flush()
        return px.read_indexed(f.name)


def put(idx, x, y, v):
    if 0 <= x < idx.shape[1] and 0 <= y < idx.shape[0]:
        idx[y, x] = v


# ------------------------------------------------------------------ dovecote geometry
DX0, DX1 = 80, 94          # body outline columns; posts at 81 and 93
APX, APY = 87, 27          # gable apex (rake underside row at the apex)
EL, ER = 78, 95            # eave end columns
D = 7                      # roof plane depth above the verge
TIE = 37                   # tie beam rows 37, 38


def rake(x):
    return APY + abs(x - APX)


def foot(x):
    """Bottom row of the sole plate: it follows the lean-to roof's fall (about 1 in 3.5)."""
    return 62 + round((x - DX0) * 0.28)


# pigeonhole tiers: (top row of the holes, ledge row, hole columns), holes 2 wide, 3 tall;
# the two upper tiers keep one hole each so the doves stand on clear limewash
TIERS = ((40, 43, (83,)), (47, 50, (90,)), (54, 57, (84, 88)))

# roof courses, by hand: (x0, x1, upper tone, lower tone, joint row offset from the top)
LEFT_COURSES = ((79, 80, B[6], B[5], 3), (82, 83, B[5], M[3], 2), (85, 85, M[3], B[6], 4))
LEFT_LINES = (81, 84)
RIGHT_COURSES = ((89, 90, M[3], M[2], 4), (92, 94, M[2], B[5], 2))
RIGHT_LINES = (91,)
# winter: rows of shingles that show under the snow's ragged edge, per column (hand list)
RAG = {78: 2, 79: 2, 80: 1, 81: 2, 82: 2, 83: 1, 84: 0, 85: 1, 86: 0, 87: 0, 88: 0, 89: 1,
       90: 2, 91: 1, 92: 2, 93: 3, 94: 2, 95: 2}
DRIPS = (80, 83, 90, 93)

# doves: o outline, a light, m mid, w wing, k beak; facing left (mirrored for right)
DOVE = ("..oo....",
        ".kaao...",
        "..oaamwo",
        "...oaww.")
DOVE_TONES = {"o": SV[1], "a": SV[4], "m": SV[3], "w": SV[2], "k": H[3]}

# weathervane hen, offsets from (APX, arrow row): R comb, X iron
VANE_ARROW = 12
HEN = ((2, -6, "R"), (1, -5, "X"), (2, -5, "X"), (3, -5, "X"), (-3, -5, "X"),
       (-3, -4, "X"), (-2, -4, "X"), (1, -4, "X"), (2, -4, "X"),
       (-2, -3, "X"), (-1, -3, "X"), (0, -3, "X"), (1, -3, "X"), (2, -3, "X"),
       (-1, -2, "X"), (0, -2, "X"), (1, -2, "X"), (0, -1, "X"))


def clear_dovecote(idx, big):
    idx[0:68, 76:96] = big[0:68, 76:96]


def roof(idx, winter):
    # planes and verge, column by column
    for x in range(EL, ER + 1):
        r = rake(x)
        top = r - 3 - D
        put(idx, x, top - 1, O)
        left = x < APX
        courses = LEFT_COURSES if left else RIGHT_COURSES
        lines = LEFT_LINES if left else RIGHT_LINES
        for y in range(top, r - 3):
            if x in (EL, ER):
                v = O
            elif APX - 1 <= x <= APX + 1:
                v = None
            elif x in lines:
                v = M[2] if left else M[1]
            else:
                v = M[2]
                for (x0, x1, up, lo, j) in courses:
                    if x0 <= x <= x1:
                        k = y - top
                        v = up if k < j else lo
                        if k == j:
                            v = M[2] if left else M[1]      # the joint tick
                        if k == D - 1 and v in (B[6], M[3]):
                            v = B[5] if left else M[2]      # fall-off at the eaves
            if v is not None:
                idx[y, x] = v
        # verge: shingle ends over a shadow, then the bargeboard
        if x not in (EL, ER):
            idx[r - 3, x] = B[5] if left else M[3]
            idx[r - 2, x] = M[1]
            idx[r - 1, x] = H[5] if left else H[4]
            idx[r, x] = H[3] if left else H[2]
        else:
            idx[r - 3:r + 1, x] = O
        idx[r + 1, x] = O
    # ridge capping on the apex column and its two neighbours
    for y in range(rake(APX) - 3 - D - 1, rake(APX) - 2):
        idx[y, APX - 1] = H[5]
        idx[y, APX] = H[4]
        idx[y, APX + 1] = H[2]
    t = rake(APX) - 3 - D - 1
    idx[t, APX - 1:APX + 2] = O
    idx[t + 4, APX - 1:APX + 2] = H[1]                     # a board joint
    for x in (APX - 2, APX + 2):
        idx[t + 1, x] = O
    # apex drop under the bargeboards
    idx[APY + 2, APX] = H[3]
    idx[APY + 3, APX] = H[2]
    if winter:
        roof_snow(idx)


def roof_snow(idx):
    for x in range(EL, ER + 1):
        r = rake(x)
        top = r - 3 - D
        edge = r - 4 - RAG[x]            # last snow row
        left = x < APX
        for y in range(top, edge + 1):
            k = y - top
            if x in (EL, ER):
                continue
            if y == edge:
                v = SN[3]
            elif k == 0:
                v = SN[5]
            elif left and k <= 2 and x % 4 != 1:
                v = SN[5]
            else:
                v = SN[4]
            idx[y, x] = v
        if x in DRIPS and idx[edge + 1, x] in SHINGLE:
            idx[edge + 1, x] = SN[3]
        if not (EL < x < ER):
            continue
        idx[r - 1, x] = SN[6] if left else SN[5]            # a lip on the bargeboard
    idx[rake(APX) - 3 - D - 1, APX - 1:APX + 2] = SN[5]     # snow on the ridge capping
    idx[rake(APX) - 3 - D - 2, APX - 1:APX + 1] = SN[6]
    idx[rake(APX) - 3 - D - 2, APX + 1] = SN[4]
    idx[rake(APX) - 3 - D - 3, APX - 1:APX + 2] = O
    idx[rake(APX) - 3 - D - 2, APX - 2] = O
    idx[rake(APX) - 3 - D - 2, APX + 2] = O


def body(idx, winter):
    for x in range(DX0, DX1 + 1):
        for y in range(rake(x) + 2, foot(x) - 1):
            if x in (DX0, DX1):
                v = O
            elif x == DX0 + 1:
                v = H[5]
            elif x == DX1 - 1:
                v = H[2]
            elif y == rake(x) + 2:
                v = LW[2]                       # the bargeboard's shadow
            elif x >= DX1 - 3:
                v = LW[4]
            else:
                v = LW[5]
            idx[y, x] = v
    # tie beam
    for x in range(DX0 + 1, DX1):
        idx[TIE, x] = H[5] if x < DX0 + 4 else H[4]
        idx[TIE + 1, x] = H[2]
        if DX0 + 1 < x < DX1 - 1:
            idx[TIE + 2, x] = LW[3]
    idx[TIE, DX0] = idx[TIE + 1, DX0] = O
    idx[TIE, DX1] = idx[TIE + 1, DX1] = O
    if winter:
        for x in range(DX0 + 1, DX1):
            idx[TIE - 1, x] = SN[6] if x < DX1 - 3 else SN[5]
    # the family's round vent in the gable
    vx, vy = APX, APY + 6
    for (x, y) in ((vx - 1, vy - 1), (vx + 1, vy - 1), (vx - 1, vy + 1), (vx + 1, vy + 1)):
        idx[y, x] = H[2]
    for (x, y) in ((vx, vy - 1), (vx - 1, vy), (vx + 1, vy), (vx, vy + 1)):
        idx[y, x] = H[4]
    idx[vy - 1, vx] = H[1]
    idx[vy, vx] = V
    # pigeonhole tiers over landing ledges
    for (top, ledge, holes) in TIERS:
        for hx in holes:
            for y in range(top, ledge):
                idx[y, hx] = idx[y, hx + 1] = V
        for x in range(DX0 + 2, DX1 - 1):
            idx[ledge, x] = H[5] if x < DX0 + 5 else (H[4] if x < DX1 - 3 else H[3])
            idx[ledge + 1, x] = LW[3]                 # its shadow on the wall
            if winter:
                idx[ledge - 1, x] = SN[6] if x < DX1 - 4 else SN[5]
    # sole plate following the roof's fall, lead flashing under it, shadow on the shingles
    for x in range(DX0, DX1 + 1):
        f = foot(x)
        idx[f - 1, x] = O if x in (DX0, DX1) else (H[4] if x < DX1 - 2 else H[3])
        idx[f, x] = O if x in (DX0, DX1) else H[2]
        idx[f - 2, x] = O if x in (DX0, DX1) else idx[f - 2, x]
    for x in range(DX0 - 1, DX1 + 2):
        f = foot(min(max(x, DX0), DX1))
        put(idx, x, f + 1, SV[3] if x < DX0 + 6 else SV[2])
        for dy in ((2, 3) if x > DX0 + 4 else (2,)):
            if not (0 <= x < 96):
                continue
            cur = idx[f + dy, x]
            if cur in SNOW:
                idx[f + dy, x] = SN[1]
            elif cur in SHINGLE:
                idx[f + dy, x] = M[1]
    put(idx, DX0 - 1, foot(DX0), O)
    if winter:
        for x in range(DX0 - 1, DX0 + 4):
            put(idx, x, foot(DX0) + 1, SN[6] if x < DX0 + 2 else SN[5])


def doves(idx):
    def draw(x0, ybottom, mirror):
        h = len(DOVE)
        for j, row in enumerate(DOVE):
            for i, ch in enumerate(row):
                if ch == ".":
                    continue
                xx = x0 + (len(row) - 1 - i if mirror else i)
                idx[ybottom - (h - 1 - j), xx] = DOVE_TONES[ch]
    draw(86, TIERS[0][1] - 1, False)     # on the top ledge, facing left
    draw(82, TIERS[1][1] - 1, True)      # on the middle ledge, facing right


def vane(idx):
    t = rake(APX) - 3 - D - 1                     # ridge capping's top row
    for y in range(VANE_ARROW + 1, t):
        idx[y, APX] = SV[1]
    idx[t - 1, APX - 1:APX + 2] = SV[1]           # collar on the capping
    for x in range(APX - 2, APX + 4):
        idx[VANE_ARROW, x] = V
    idx[VANE_ARROW - 1, APX + 2] = V              # arrow head
    idx[VANE_ARROW + 1, APX + 2] = V
    for (dx, dy, k) in HEN:
        idx[VANE_ARROW + dy, APX + dx] = c("cloth", 3) if k == "R" else V


# ------------------------------------------------------------------ feeder
LID = (7, 14, 64)          # lid x0, x1, top outline row
BOX = (8, 13, 68, 78)      # box outline columns, first and last row
CH = (9, 12, 79, 86)       # chute outline columns, rows
TR = (6, 14, 87, 94)       # trough x0, x1, rim row, feet row


def clear_feeder(idx, big):
    idx[55:100, 0:16] = big[55:100, 0:16]


def feeder(idx, winter):
    x0, x1, y = LID
    idx[y, x0 + 1:x1] = O
    for x in range(x0, x1 + 1):
        end = x in (x0, x1)
        idx[y + 1, x] = O if end else (H[6] if x < x0 + 3 else (H[5] if x < x1 - 2 else H[4]))
        idx[y + 2, x] = O if end else (H[3] if x < x1 - 1 else H[2])
        idx[y + 3, x] = O
    bx0, bx1, by0, by1 = BOX
    for yy in range(by0, by1 + 1):
        idx[yy, bx0] = O
        idx[yy, bx0 + 1] = H[5]                 # lit corner
        idx[yy, bx0 + 2] = H[4]                 # front face, flat
        idx[yy, bx0 + 3] = H[4]
        idx[yy, bx1 - 1] = H[2]                 # shade face
        idx[yy, bx1] = O
        idx[yy, bx1 + 1] = LW[3]                # its shadow on the wall
    idx[by0, bx0 + 1:bx1] = H[1]                # under the lid
    idx[by0 + 5, bx0 + 1:bx1] = H[5]            # a cleat across the front
    idx[by0 + 5, bx1 - 1] = H[3]
    idx[by0 + 6, bx0 + 1:bx1] = H[1]
    idx[y + 4, x1] = LW[2]
    idx[y + 3, x1] = LW[2]
    # the box's bottom steps in to the chute
    cx0, cx1, cy0, cy1 = CH
    idx[by1, bx0:bx1 + 1] = O
    idx[by1, cx0 + 1] = H[4]
    idx[by1, cx0 + 2] = H[2]
    for yy in range(cy0, cy1 + 1):
        idx[yy, cx0] = O
        idx[yy, cx0 + 1] = H[4]
        idx[yy, cx0 + 2] = H[2]
        idx[yy, cx1] = O
        idx[yy, cx1 + 1] = LW[3]                # its shadow on the wall
    for yy in (cy0 + 3,):                       # an iron strap
        idx[yy, cx0 + 1] = SV[3]
        idx[yy, cx0 + 2] = SV[1]
    # trough: back rim, grain, lit lip, front face, dark underside, feet, shadow
    tx0, tx1, ty0, ty1 = TR
    for x in range(tx0, tx1 + 1):
        end = x in (tx0, tx1)
        idx[ty0, x] = O
        idx[ty0 + 1, x] = O if end else (c("thatch", 6) if x % 3 == 1 else c("thatch", 5))
        idx[ty0 + 2, x] = O if end else (H[6] if x < tx0 + 4 else H[5])
        for yy in (ty0 + 3, ty0 + 4):
            idx[yy, x] = O if end else (H[3] if x < tx1 - 2 else H[2])
        idx[ty0 + 5, x] = O if end else H[1]
        idx[ty0 + 6, x] = O
        if x in (tx0 + 1, tx1 - 1):
            idx[ty1, x] = O                     # feet
        elif idx[ty1, x] in STONE:
            idx[ty1, x] = K[1]                  # shadow under the trough
    idx[ty0 + 3, tx0 + 4] = H[2]                # a board joint
    idx[ty0, tx0 + 3:tx0 + 6] = H[3]            # the chute's mouth behind the rim
    idx[ty0 - 1, cx0 + 1] = H[5]
    idx[ty0 - 1, cx0 + 2] = H[3]
    for yy in range(ty0 + 1, ty1 + 1):          # shadow on the plinth to the right
        if yy > ty0 + 2 and idx[yy, tx1 + 1] in STONE:
            idx[yy, tx1 + 1] = K[1]
    if winter:
        for x in range(x0, x1 + 1):
            idx[y, x] = SN[6] if x < x1 - 1 else SN[5]
        idx[y - 1, x0 + 1:x1 - 1] = O
        idx[y + 1, x0 + 1] = SN[3]
        for x in range(tx0 + 1, tx1):
            idx[ty0 + 1, x] = SN[6] if x < tx1 - 3 else SN[5]
        idx[ty0, tx0 + 1:tx1] = O


def build(winter):
    idx = px.read_indexed(SEEDS[winter]).copy()
    big = git_png("coop-big-winter.png" if winter else "coop-big.png")
    clear_dovecote(idx, big)
    clear_feeder(idx, big)
    roof(idx, winter)
    body(idx, winter)
    doves(idx)
    vane(idx)
    feeder(idx, winter)
    return idx


if __name__ == "__main__":
    for winter in (False, True):
        px.write_indexed(build(winter), OUT[winter])
        print("wrote", os.path.relpath(OUT[winter], os.path.join(HERE, "..")))
