"""cabin-log-seed: the log guest cabin (note 137, F5a, ruling 9), the key shape of the cabins.

Writes objects/cabin-log.png, cabin-log-t1.png and cabin-log-t2.png (64 by 100), the same three
with -winter, and objects/cabin-log-spec.json. The stone and plank cabins will reuse the
silhouette, the door and the upgrade parts.
Gable end to the front, in the cottage family (ruling 1): round oak logs with lime chinking and
pale crossed log ends at both corners, on a fieldstone plinth; a thatched roof seen from the front
with its two slopes running back (the barns' cross gable as a whole building), a block cut ridge,
a thick verge lip; a fieldstone chimney through the right slope. The Brimmer carpenter's hand: a
carved bargeboard with drops and a pendant, peg heads in the lintel, a hat peg by the door.
Light from the upper left, as the cottage.

Upgrades are parts drawn over the one base picture (hood(), loft_window(), flower_box()), so
outside the parts and their shadows every tier has the base's pixels (checked at the end):
tier 1 a shingled porch hood on two oak posts over the door; tier 2 also a loft window in the
gable and flower boxes under both windows. Tier 3 looks like tier 2.
Winter sibling: snow as shape on the roof slopes, verge, chimney, plinth ledge, step ends, window
sills and hood; the flower boxes hold evergreen sprigs under snow. The thatch keeps its colour.

Footprint 4 by 3 tiles: the bottom 48 rows (52 to 99), 64 wide. The door is on the 2nd tile
(x 16 to 31), left of the gable's peak (x 32). Anchor bottom centre (32, 99). No overhang past
64 px. The mailbox is a separate piece.

The seed of the shape pass (F5b). Run from art-source/:
    python3 objects/cabin-log-seed.py
Structure pass only: masses, ramps, materials, silhouette. It is frozen after the F5b shape pass:
then set FROZEN = True; the PNGs are the source and this script refuses to write over them unless
--force.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = False
NAMES = ("cabin-log", "cabin-log-t1", "cabin-log-t2")
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 64, 100


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


# ---------------------------------------------------------------- geometry
GC = 32                     # the gable's centre line (between columns 31 and 32)
APEX, EAVE = 28, 58         # the verge's underside at the peak and at the eave ends
VERGE = 7                   # the verge lip's thickness (rows)
DEPTH = 15                  # how far the slopes run back (rows)
FOOT = 95                   # the wall's and the door's foot row
PLINTH = 88                 # the plinth's ledge row
LOG = 6                     # a log course (rows), the bottom one ends on row 87
WL, WR = 4, 59              # the log wall's columns (the log ends stand 2 px proud)
DX0, DX1, DY0 = 17, 30, 63  # the door leaf
STEP = (12, 35)             # the stone step's columns, rows 96 to 99
WIN = (39, 70, 54, 81)      # the window's outer frame x0, y0, x1, y1
LOFT = (27, 38, 36, 46)     # tier 2's loft window
HOOD = (10, 37, 53, 61)     # tier 1's hood x0, x1, top row, eave row
POSTS = (13, 33)            # its posts' left columns (2 wide)
CHIM = (45, 54)             # the chimney's columns (the cap 1 px proud), top row 0
PEG = (9, 71)               # the hat's middle column and the peg's row


def rake(x):
    """The verge's underside row at column x: straight slopes, a softly rounded peak."""
    k = (EAVE - APEX) / (np.hypot(GC, 4) - 4)
    return int(round(APEX + k * (np.hypot(x + 0.5 - GC, 4) - 4)))


def roof_top(x):
    """The roof's back edge at column x: the front verge moved back, rounder at the peak."""
    d = abs(x + 0.5 - GC)
    y = rake(x) - VERGE - DEPTH + 1
    if d < 6:
        y = rake(GC + 5) - VERGE - DEPTH + 1 - (1 if d < 5 else 0)     # the ridge block, flat
    if d > 27:
        y += int(round((d - 27) ** 2 * 0.55))                          # the back eave corner
    return y


def build(winter):
    img = np.zeros((H, W), np.uint8)

    # ------------------------------------------------------------ the log wall and gable
    for x in range(WL, WR + 1):
        for y in range(rake(x) + 1, PLINTH):
            k = (PLINTH - 1 - y) % LOG
            if k == LOG - 1:                                # the lime chinking
                img[y, x] = c("limewash", 4 if x < 44 else 3)
                continue
            s = (1, 2, 3, 4, 5)[k]
            if k == 4 and x > 40:
                s = 4
            if k in (2, 3) and x > 52:
                s -= 1
            img[y, x] = c("siding", s)
    for (x, n, y) in ((11, 5, 84), (39, 7, 85), (35, 4, 67), (46, 6, 61), (20, 6, 55), (38, 5, 49),
                      (25, 4, 43)):                         # a few drying checks in the logs
        img[y, x:x + n] = c("siding", 2)
    # the verge's shadow
    for x in range(WL, WR + 1):
        for y in range(rake(x) + 1, rake(x) + 8):
            v = img[y, x]
            if v:
                img[y, x] = c(px.RAMP_OF[v], min(px.STEP_OF[v], 1 if y < rake(x) + 6 else 2))

    # crossed log ends at both corners
    disc = ("..oo..", ".olmo.", "olcmmo", "omccso", ".omso.", "..oo..")
    key = {"o": 1, "l": 6, "m": 5, "s": 4, "c": 3}
    for (x0, dim) in ((WL - 2, 0), (WR - 3, 1)):
        for n in range(5):
            y0 = PLINTH - LOG * (n + 1)
            for dy, row in enumerate(disc):
                for dx, ch in enumerate(row):
                    y, x = y0 + dy, x0 + dx
                    if y <= rake(x):
                        continue
                    if ch == ".":
                        if WL <= x <= WR:
                            img[y, x] = c("siding", 0)
                        continue
                    s = key[ch] - (dim if ch in "lms" else 0)
                    if y <= rake(x) + 4:
                        s = max(1, s - 2)
                    img[y, x] = c("siding", s)

    # ------------------------------------------------------------ the plinth: fieldstone
    for y in range(PLINTH, FOOT + 1):
        for x in range(WL - 3, WR + 4):
            row = (y - PLINTH - 1) // 4
            w = 8 if row == 0 else 7
            joint = y > PLINTH and ((y - PLINTH - 1) % 4 == 3 or (x + row * 4) % w == 0)
            top = (y - PLINTH - 1) % 4 == 0
            s = 1 if joint else 4 if top else 3
            if y == PLINTH:
                s = 4
            if x > 44 and s > 1:
                s -= 1
            img[y, x] = c("stone", s)

    # ------------------------------------------------------------ the door (the coop's)
    for y in range(DY0, FOOT + 1):
        for (x, s) in ((DX0 - 2, 5), (DX0 - 1, 2), (DX1 + 1, 3), (DX1 + 2, 1)):
            img[y, x] = c("siding", s)
        for x in range(DX0, DX1 + 1):
            s = (0, 2, 2, 3)[(x - DX0) % 4] if x - DX0 < 13 else 2
            if y < DY0 + 2:
                s -= 1
            img[y, x] = c("siding", s)
    for ry in (DY0 + 14,):                                  # the ledge across the planks
        img[ry, DX0 + 1:DX1] = c("siding", 4)
        img[ry + 1, DX0 + 1:DX1] = c("siding", 1)
    for hy in (DY0 + 5, FOOT - 6):                          # strap hinges
        img[hy, DX0:DX0 + 8] = c("stone", 3)
        img[hy + 1, DX0:DX0 + 8] = c("stone", 0)
    img[DY0 + 17, DX1 - 2:DX1] = c("stone", 4)              # the latch
    img[DY0 + 18, DX1 - 1] = c("stone", 1)
    for x in range(DX0 - 4, DX1 + 5):                       # the lintel, ends proud, pegged
        for y, s in ((DY0 - 4, 6), (DY0 - 3, 4), (DY0 - 2, 3), (DY0 - 1, 0)):
            img[y, x] = c("siding", s - (1 if x > DX1 and s else 0))
    for x in (DX0 - 2, DX1 + 2):
        img[DY0 - 2, x] = c("siding", 1)
    for y in range(FOOT + 1, H):                            # the stone step
        for x in range(STEP[0], STEP[1] + 1):
            s = 4 if y == FOOT + 1 else 3
            if x == 25 and y > FOOT + 1:
                s = 1
            img[y, x] = c("stone", s - (1 if x > 31 else 0))

    # ------------------------------------------------------------ the hat peg and hat (small)
    hx, hy = PEG
    img[hy, hx - 1:hx + 2] = c("siding", 6)
    for (y, x0, x1, s) in ((hy + 1, hx - 1, hx + 1, 3), (hy + 2, hx - 1, hx + 1, 2),
                           (hy + 3, hx - 2, hx + 2, 3), (hy + 4, hx - 2, hx + 2, 0)):
        img[y, x0:x1 + 1] = c("cloth", s)
    img[hy + 1, hx - 1] = c("cloth", 4)

    window(img, WIN, winter)

    # ------------------------------------------------------------ the roof: two slopes
    for x in range(W):
        yb = rake(x)
        d = abs(x + 0.5 - GC)
        for y in range(roof_top(x), yb - VERGE + 1):
            back = (yb - VERGE - y) / DEPTH                 # 0 at the verge, 1 at the back
            s = (5 if d < 24 else 4) if x < GC else (3 if d < 22 else 2)
            if x < GC and back > 0.75 and d < 26:
                s += 1                                      # the far edge takes the sky
            # straw lying down the slope: short runs in step with the verge
            k = yb - VERGE - y
            if k % 4 == 2 and (x + k * 5) % 13 < 6:
                s -= 1
            img[y, x] = c("thatch", s)
        for e, s in enumerate((0, 2, 3, 4, 5, 6, 6)):       # the verge lip, lit on top
            img[yb - e, x] = c("thatch", s - (1 if x >= GC and e else 0))
        if x % 5 == 1:
            img[yb - 2, x] = c("thatch", 2)                 # butt ends
        img[yb - VERGE, x] = c("thatch", 2 if x < GC else 1)     # the step behind the lip
    # the block cut ridge running back from the peak, two hazel liggers
    for x in range(GC - 5, GC + 5):
        for y in range(roof_top(x), rake(x) - VERGE + 1):
            img[y, x] = c("thatch", 6 if x < GC else 5)
            if x in (GC - 3, GC + 2):
                img[y, x] = c("bark", 3 if y % 4 else 1)
            if x in (GC - 5, GC + 4):
                img[y, x] = c("thatch", 3 if x < GC else 1)
    for (x, y) in ((55, 37), (56, 37), (56, 38), (41, 28)):      # a little moss, shaded side
        img[y, x] = c("leaf", 2)

    # ------------------------------------------------------------ the carved bargeboard
    for x in range(WL - 2, WR + 3):
        yb, lit = rake(x), x < GC
        for t, s in ((1, 5), (2, 4), (3, 1)):
            img[yb + t, x] = c("siding", s - (0 if lit or s == 1 else 1))
        if (x if lit else 63 - x) % 4 in (0, 1) and WL < x < WR:
            img[yb + 3, x] = c("siding", 4 if lit else 3)        # the drops
            img[yb + 4, x] = c("siding", 1)
    for y, x0, x1 in ((APEX + 1, 30, 33), (APEX + 2, 30, 33), (APEX + 3, 30, 33), (APEX + 4, 31, 32),
                      (APEX + 5, 31, 32), (APEX + 6, 30, 33), (APEX + 7, 30, 33), (APEX + 8, 31, 32)):
        for x in range(x0, x1 + 1):                              # the pendant
            img[y, x] = c("siding", 5 if x < 32 else 3)
    img[APEX + 9, 31:33] = c("siding", 1)

    # ------------------------------------------------------------ the chimney
    cx0, cx1 = CHIM
    for x in range(cx0 - 1, cx1 + 2):
        foot = roof_top(x) + 11
        for y in range(0, foot + 1):
            if y > 2 and not cx0 <= x <= cx1:
                continue
            row = (y - 3) // 4
            joint = (y - 3) % 4 == 3 or (x + row * 3) % 6 == 0
            s = 1 if joint else 4 if (y - 3) % 4 == 0 and x < cx0 + 6 else 3
            if x > cx1 - 3 and s > 1:
                s -= 1
            if y <= 2:
                s = (0, 4, 2)[y] if x < cx1 - 1 else (0, 3, 1)[y]
            img[y, x] = c("stone", s)
        if cx0 <= x <= cx1:
            img[foot + 1, x] = c("thatch", 0)                    # where it meets the thatch
    for x in range(cx1 + 1, cx1 + 4):                            # its shadow down the slope
        for y in range(roof_top(x) + 3, roof_top(x) + 12):
            img[y, x] = c("thatch", 1)

    # ------------------------------------------------------------ outline
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    return snow(img) if winter else img


def window(img, box, winter):
    """The cottage's window: a dark reveal, an oak frame, cool panes, a pale sill."""
    x0, y0, x1, y1 = box
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                v = c("limewash", 0)
            elif y == y0 + 1 or x == x0 + 1:
                v = c("siding", 1)
            elif x == x1 - 1:
                v = c("siding", 3)
            elif y == y1 - 1:
                v = c("siding", 4)
            elif x == mx or y == my:
                v = c("siding", 2)
            else:
                v = c("glass", 0 if y < my else 1)
            img[y, x] = v
    for (sx, sy) in ((x0 + 3, y0 + 3), (mx + 2, y0 + 3), (x0 + 4, my + 1), (mx + 3, my + 1)):
        if sx < x1 - 1:
            img[sy, sx] = c("glass", 3)                          # glints
    img[y1 + 1, x0 - 1:x1 + 2] = c("lawn", 7) if winter else c("limewash", 6)
    img[y1 + 2, x0 - 1:x1 + 2] = c("siding", 0)


def snow(a):
    """Snow as shape: blankets on both slopes (7 lit, 3 and 2 on the shaded side), a broken cap
    along the verge with the thatch showing under it, the chimney, the ledge and the step ends."""
    out = a.copy()
    for x in range(1, W - 1):
        yb, d = rake(x), abs(x + 0.5 - GC)
        on_chim = CHIM[0] <= x <= CHIM[1]
        for y in range(roof_top(x) + 1, yb - VERGE + 1):
            if on_chim and y <= roof_top(x) + 11 or px.RAMP_OF[a[y, x]] == "stone":
                continue
            s = 7 if x < GC else 3
            if x >= GC and (d > 24 or x in range(CHIM[1] + 1, CHIM[1] + 4)):
                s = 2
            out[y, x] = c("lawn", s)
        deep = 3 if (x // 6) % 3 == 0 else 2 if (x // 4) % 2 else 1
        for e in range(deep):                                    # the cap over the verge
            out[yb - VERGE + 1 + e, x] = c("lawn", (7 if x < GC else 4) - (2 if e == deep - 1 else 0))
        if GC - 5 <= x < GC + 5 and x in (GC - 5, GC + 4):       # the ridge reads under the snow
            for y in range(roof_top(x) + 2, yb - VERGE + 1):
                out[y, x] = c("lawn", 2 if x < GC else 1)
    for x in range(CHIM[0] - 1, CHIM[1] + 2):
        out[0, x] = c("lawn", 7 if x < CHIM[1] - 1 else 5)
        if CHIM[0] <= x <= CHIM[1]:
            out[1, x] = c("lawn", 5)
            out[roof_top(x) + 11, x] = c("lawn", 6)              # drifted against its foot
    for x in range(WL - 2, WR + 3):
        if not DX0 - 2 <= x <= DX1 + 2:
            out[PLINTH, x] = c("lawn", 7 if x < 46 else 5)
            if x % 7 in (1, 2, 3):
                out[PLINTH + 1, x] = c("lawn", 5)
    for x in list(range(STEP[0] + 1, STEP[0] + 5)) + list(range(STEP[1] - 4, STEP[1])):
        out[FOOT + 1, x] = c("lawn", 7 if x < 25 else 6)
    for x in range(DX0 - 4, DX0 - 1):
        out[DY0 - 4, x] = c("lawn", 7)
    return out


# ---------------------------------------------------------------- the upgrade parts
def darken(img, y, x, n=1):
    v = img[y, x]
    if v:
        img[y, x] = c(px.RAMP_OF[v], max(1, px.STEP_OF[v] - n))


def hood(img, winter):
    """Tier 1: a small shingled pent hood over the door on two oak posts standing on the step."""
    x0, x1, y0, y1 = HOOD
    for x in range(x0 + 1, x1 + 4):                              # its shadow on wall and door
        if x > WR:
            continue
        for y in range(y1 + 1, y1 + 5):
            darken(img, y, x, 2 if y < y1 + 3 else 1)
    for y in range(y0, y1 + 1):
        ins = (y1 - y) // 2                                      # narrower at the wall
        for x in range(x0 + ins, x1 - ins + 1):
            row = (y - y0) // 3
            k = (y - y0) % 3
            s = 5 if k == 0 else 4 if k == 1 else 2
            if (x + row * 3) % 6 == 0:
                s = 2
            if x > x1 - ins - 6 and s > 1:
                s -= 1
            if winter and y < y1 - 1 - (x // 5) % 2:
                img[y, x] = c("lawn", 7 if x < x1 - ins - 6 else 5)
            else:
                img[y, x] = c("bark", s)
        img[y, x0 + ins] = img[y, x1 - ins] = c("bark", 0)
    img[y0, x0 + 4:x1 - 3] = c("bark", 0)
    for x in range(x0, x1 + 1):                                  # the oak front rail, notched
        img[y1 + 1, x] = c("siding", 6 if x < x1 - 6 else 5)
        img[y1 + 2, x] = c("siding", 0 if x % 4 == 2 else 3)
    for px0 in POSTS:
        for y in range(y1 + 3, FOOT + 2):
            img[y, px0 - 1] = c("siding", 0)
            img[y, px0] = c("siding", 6)
            img[y, px0 + 1] = c("siding", 3)
            img[y, px0 + 2] = c("siding", 0)


def loft_window(img, winter):
    """Tier 2: a small window in the gable."""
    window(img, LOFT, winter)


def flower_box(img, box, winter):
    """Tier 2: an oak box under a window; flowers in summer, evergreen sprigs and snow in winter."""
    x0, _, x1, y1 = box
    y = y1 + 2                                                   # the box's top rail
    for x in range(x0 - 1, x1 + 2):
        for yy, s in ((y, 5), (y + 1, 3), (y + 2, 0)):
            img[yy, x] = c("siding", 0 if x in (x0 - 1, x1 + 1) else s)
        k = x % 6
        if winter:
            img[y1 + 1, x] = c("lawn", 7) if k < 3 else c("needle", 4)
            img[y1, x] = c("needle", 3) if k in (3, 4) else img[y1, x]
        else:
            img[y1 + 1, x] = c("cloth", 4) if k in (0, 1) else c("bloom", 2) if k == 3 else c("leaf", 3)
            img[y1, x] = c("leaf", 4) if k in (2, 5) else c("cloth", 3) if k == 0 else c("leaf", 2)


spec_parts = {
    "t1": [(HOOD[0], HOOD[2], HOOD[1] + 3, HOOD[3] + 4), (POSTS[0] - 1, HOOD[3], POSTS[1] + 2, FOOT + 1)],
    "t2": [(b[0] - 1, b[1], b[2] + 1, b[3] + 4) for b in (LOFT, WIN)],
}
for win in (False, True):
    sfx = "-winter" if win else ""
    base = build(win)
    t1 = base.copy()
    hood(t1, win)
    t2 = t1.copy()
    loft_window(t2, win)
    for b in (LOFT, WIN):
        flower_box(t2, b, win)
    # every tier keeps the base's pixels outside the parts' boxes, and the silhouette
    free = np.ones((H, W), bool)
    for key, pic in (("t1", t1), ("t2", t2)):
        for (bx0, by0, bx1, by1) in spec_parts[key]:
            free[by0:by1 + 1, bx0:bx1 + 1] = False
        assert (pic[free] == base[free]).all(), key
        assert ((pic > 0) == (base > 0)).all(), key + " silhouette"
    for n, pic in zip(NAMES, (base, t1, t2)):
        px.write_indexed(pic, os.path.join(HERE, n + sfx + ".png"))


def rect(x0, y0, x1, y1):
    return {"x": x0, "y": y0, "w": x1 - x0 + 1, "h": y1 - y0 + 1}


spec = {
    "comment": "Log guest cabin (note 137, F5a, ruling 9), objects/cabin-log.png (tier 0), "
    "cabin-log-t1.png (tier 1: the porch hood) and cabin-log-t2.png (tier 2 and 3: also the loft "
    "window and the flower boxes), each with a -winter sibling; seeded by objects/cabin-log-seed.py "
    "(frozen after the F5b shape pass: the PNGs are then the source). Same size and silhouette in "
    "every tier; the parts are drawn over the base. All numbers in the picture's pixels. The bottom "
    "48 rows (52 to 99) are the 4 by 3 tile footprint, 64 wide; the roof rises above it and the "
    "chimney to row 0. Anchor bottom centre. No overhang past the footprint's width. The door is on "
    "the front row's 2nd tile; the gable's peak is on the centre. The mailbox (note 110) is a "
    "separate piece on the tile below the right end; the tile in front of the door stays free.",
    "width": W,
    "height": H,
    "anchor": {"x": W // 2, "y": H - 1},
    "baseRow": FOOT,
    "solid": {"x": 0, "y": H - 48, "w": W, "h": 48},
    "footprint": {"w": 4, "h": 3},
    "doorTile": {"x": 1, "y": 2},
    "door": rect(DX0, DY0, DX1, FOOT),
    "doorstep": rect(STEP[0], FOOT + 1, STEP[1], H - 1),
    "window": rect(*WIN),
    "chimneyTop": {"x": (CHIM[0] + CHIM[1] + 1) // 2, "y": 0},
    "hatPeg": {"x": PEG[0], "y": PEG[1]},
    "hood": {"fromTier": 1, **rect(HOOD[0], HOOD[2], HOOD[1], HOOD[3] + 2),
             "posts": [rect(p, HOOD[3] + 3, p + 1, FOOT + 1) for p in POSTS]},
    "loftWindow": {"fromTier": 2, **rect(*LOFT)},
    "flowerBoxes": {"fromTier": 2, "boxes": [rect(b[0] - 1, b[3], b[2] + 1, b[3] + 4)
                                              for b in (WIN, LOFT)]},
}
with open(os.path.join(HERE, "cabin-log-spec.json"), "w") as f:
    json.dump(spec, f, indent=2)
    f.write("\n")
print("wrote cabin-log, -t1, -t2, their winters and cabin-log-spec.json", (H, W))
