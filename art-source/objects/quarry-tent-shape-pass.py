#!/usr/bin/env python3
"""quarry-tent-shape-pass: the O5 shape pass on Marl's quarry tent (note 138), kept as a record.

Reuses the frozen seed's geometry (quarry-tent-seed.py: canvas 48 by 64, foot row 63, wall top 52,
door centre x 24, front apex row 26, depth 22, eaves x 1 and 46, the entrance slit from row 31
widening to 11 px) and redraws the parts the seed's weak spots named:
  1. canvas with weight: the front and back rakes sag between the poles (the back rake more), the
     planes belly between ridge and eave in a soft trough, tension folds run from the pole tops
     into the belly, wobbling seams of uneven spacing, the side eaves notch in between the pegs,
     the gable hem scallops up between its pegs, drape folds and soft oil stains on the gable;
  2. the flaps as rolled, bunched cloth, bulging above and below a cord tie, the left lit;
  3. a calmer dry stone wall: rounded stones of varied size, dark gaps, few tones, jamb stones;
  4. the left tile: three dressed blocks with crisp lit tops, a pick with a curved iron head;
  5. a bigger fire: three flame tongues, rounded ring stones with lit tops, embers and smoke;
  6. shear poles 2 px wide with a lashing where they cross, readable at 1x;
  7. winter: lumpy snow layers with broken edges and a lit top, more on the lit plane, lumps
     slid to the eave on the shade plane, a lumpy drift along the back rake, caps on the props.
Run from the repo root:  python3 art-source/objects/quarry-tent-shape-pass.py
The PNGs it writes are the source after this pass; later fixes go on the PNGs by hand.
"""
import importlib.util
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("tent_seed", os.path.join(HERE, "quarry-tent-seed.py"))
seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed)  # the seed is frozen; imported for its geometry and helpers only

px, mb, I, RA = seed.px, seed.mb, seed.I, seed.RA
W, H, FOOT, WT, CX, AP, DK, EL, ER = seed.W, seed.H, seed.FOOT, seed.WT, seed.CX, seed.AP, seed.DK, seed.EL, seed.ER
SL = seed.SL
DOOR_TOP, DOOR_HW, door_hw = seed.DOOR_TOP, seed.DOOR_HW, seed.door_hw
HALF = CX - EL
PEGS = (3, 11, 37, 45)  # the gable hem's pegs
TIE = 44  # the flaps' tie row


def L(s):
    return I[("lawn", s)]


def noise(seed_, cell, w=W, h=H):
    """A smooth value noise field in 0..1 (bilinear over a coarse random grid)."""
    rng = np.random.default_rng(seed_)
    gw, gh = w // cell + 2, h // cell + 2
    g = rng.random((gh, gw))
    ys, xs = np.mgrid[0:h, 0:w] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


# ---- geometry: sagging rakes --------------------------------------------------------------------
def t_of(x):
    return min(1.0, abs(x - CX) / HALF)


def front(x):
    """The front rake's row at column x: the straight rake plus a sag between apex and eave."""
    return AP + abs(x - CX) * SL + 1.3 * math.sin(math.pi * t_of(x))


def back(x):
    """The back rake's row: sags more (the canvas hangs between the back poles and the eave)."""
    return AP - DK + abs(x - CX) * SL + 2.4 * math.sin(math.pi * t_of(x))


def eave_in(y, x):
    """The side eave notches in between its pegs (front, middle, back): 1 px at mid span."""
    d = front(x) - y
    return 1 if (3 < d < 9 or 13 < d < 19) else 0


def hem_y(x):
    """The gable hem: pegged down at PEGS, scalloping up between them."""
    pts = [EL] + list(PEGS) + [ER]
    for a, b in zip(pts, pts[1:]):
        if a <= x <= b:
            if a in PEGS and b in PEGS or (a == EL or b == ER):
                lift = 1.8 if (a in PEGS and b in PEGS) else 1.0
                return int(round(WT + 2 - lift * math.sin(math.pi * (x - a) / max(1, b - a))))
    return WT + 2


# ---- the canvas -------------------------------------------------------------------------------
def canvas(c, rng):
    left = np.zeros((H, W), bool)
    right = np.zeros((H, W), bool)
    gable = np.zeros((H, W), bool)
    nz = noise(1381, 5)
    st = noise(1383, 4)
    seams = (9.0, 16.0)  # uneven spacing
    for x in range(EL, ER + 1):
        yf, yb, t = front(x), back(x), t_of(x)
        for y in range(int(math.ceil(yb)), WT + 4):
            d = yf - y
            if y < yf:
                if t >= 0.97 and eave_in(y, x):
                    continue
                v = min(1.0, max(0.0, d / DK))
                belly = math.exp(-(((t - 0.45) / 0.17) ** 2)) * math.sin(math.pi * v) ** 1.3
                crest = math.exp(-(((t - 0.78) / 0.10) ** 2)) * math.sin(math.pi * v) ** 1.5
                wob = 0.25 * (nz[y, x] - 0.5)
                if x < CX:
                    val = 3.3 + (0.6 if t < 0.14 else 0) - 1.0 * belly + 0.7 * crest + wob
                    s = int(max(2, min(4, round(val))))
                    left[y, x] = True
                elif x > CX:
                    val = 2.2 - 0.75 * belly + 0.5 * crest + wob - (0.4 if t < 0.1 else 0)
                    s = 1 if val < 1.4 else (3 if val > 2.6 else 2)
                    right[y, x] = True
                else:
                    s = 4
                    left[y, x] = True
                # seams down the slope, wobbling, broken at the ridge fold
                if x != CX and t > 0.08:
                    for k, sd in enumerate(seams):
                        dd = sd + 0.9 * math.sin(t * 5.5 + k * 2.1)
                        if int(round(d)) == int(round(dd)):
                            s = max(1 if x > CX else 2, s - 1)
                        elif int(round(d)) == int(round(dd)) + 1 and x < CX and s < 4 and 0.2 < t < 0.6:
                            s = min(4, s + 1)
                c.put(x, y, "cream", s)
            elif y <= hem_y(x) and abs(x - CX) > 0:
                lo = hem_y(x) - y  # rows above the hem
                down = (y - AP) / (WT - AP)  # 0 at the apex, 1 at the hem
                s = 3 if down + 0.5 * (nz[y, x] - 0.5) + (0.25 if x > CX else 0) < 0.62 else 2
                if lo <= 6 and st[y, x] + 0.07 * (6 - lo) > 0.72:
                    s = 2  # oil and dirt in soft patches, heavier towards the hem
                if lo <= 1:
                    s = 2
                if st[y, x] > 0.8 and lo > 3:
                    s = 2  # a few stains higher up
                c.put(x, y, "cream", s)
                gable[y, x] = True
    # the folds at the front rakes: a lit lip on the plane side, a crease under it on the gable
    for x in range(EL, ER + 1):
        if x == CX:
            continue
        yf = int(math.floor(front(x)))
        yn = int(math.floor(front(x + (-1 if x < CX else 1))))  # the next column out
        c.put(x, yf - 1, "cream", 4 if x < CX else 3)
        for y in range(yf, max(yf + 1, yn)):  # a continuous crease, no gaps on the steep rake
            c.put(x, y, "cream", 1)
        c.put(x, max(yf + 1, yn), "cream", 2)  # the overhang's shadow on the gable
    # the back rake: a lit lip of canvas against the sky
    for x in range(EL, ER + 1):
        yb = int(math.ceil(back(x)))
        c.put(x, yb, "cream", 4 if x <= CX else 2)
    # the ridge: a lit fold, a dark crease on its shade side, a dip at mid depth (the sagging ridge)
    for y in range(int(math.ceil(back(CX))), AP):
        d = AP - y
        c.put(CX + 1, y, "cream", 1 if 6 < d < 17 else 2)
        if 8 < d < 15:
            c.put(CX, y, "cream", 3)
            c.put(CX - 1, y, "cream", 4)
    # tension folds from the pole tops into the belly: a dark line with a lit line beside it
    for (x0, y0, x1, y1) in ((CX - 1, AP - 3, CX - 9, AP - 9), (CX - 1, AP - DK + 3, CX - 8, AP - DK + 12),
                             (CX + 1, AP - 3, CX + 9, AP - 9), (CX + 1, AP - DK + 3, CX + 8, AP - DK + 12)):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(1, n - 1):
            x = round(x0 + (x1 - x0) * k / n)
            y = round(y0 + (y1 - y0) * k / n)
            if x < CX:
                c.put(x, y, "cream", 3)
                c.put(x, y - 1, "cream", 4)
            else:
                c.put(x, y, "cream", 1)
                c.put(x, y - 1, "cream", 2)
    # gable: wobbling seams and drape folds hanging from the rakes towards the pegs
    for sx in (CX - 10, CX + 9):
        for y in range(int(front(sx)) + 2, hem_y(sx)):
            x = sx + (1 if (y // 7) % 2 else 0)
            c.put(x, y, "cream", 2)
            if (y % 3) == 0:
                c.put(x - 1, y, "cream", 2)  # stitches
    for (fx, fy0, fy1, lean) in ((6, 44, 51, 1), (16, 36, 46, -1), (33, 38, 49, 1), (41, 44, 51, -1)):
        for y in range(fy0, fy1):
            x = fx + int(lean * (y - fy0) / 5)
            if gable_at(gable, x, y):
                c.put(x, y, "cream", 2)
                if gable_at(gable, x - 1, y):
                    c.put(x - 1, y, "cream", 4 if fx < CX else 3)
    # the hem: a dark rolled edge with a lit lip above, rope loops to stone pegs
    for x in range(EL, ER + 1):
        if abs(x - CX) <= DOOR_HW + 1:
            continue
        hy = hem_y(x)
        c.put(x, hy, "cream", 1)
        c.put(x, hy - 1, "cream", 2 if x > CX else 3)
    for p in PEGS:
        hy = hem_y(p)
        c.put(p, hy + 1, "post", 2)
        c.put(p, hy + 2, "post", 1)
        c.put(p - 1, hy + 3, "stone", 1)
        c.put(p, hy + 3, "stone", 4)
        c.put(p + 1, hy + 3, "stone", 2)
    # patches with stitched edges: one on the shade plane, one on the gable
    for (x0, y0, w, h, body, edge) in ((32, 17, 5, 4, 3, 1), (36, 40, 4, 4, 2, 1)):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if left[y, x] or right[y, x] or gable[y, x]:
                    on_edge = x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1)
                    c.put(x, y, "cream", edge if on_edge and (x + y) % 2 == 0 else body)
    return left, right, gable


def gable_at(g, x, y):
    return 0 <= x < W and 0 <= y < H and g[y, x]


# ---- the entrance and the rolled flaps ---------------------------------------------------------
ROLL = {34: 1, 35: 2, 36: 2, 37: 3, 38: 3, 39: 4, 40: 4, 41: 4, 42: 4, 43: 3, 44: 2, 45: 3, 46: 4, 47: 4,
        48: 4, 49: 3, 50: 3, 51: 2, 52: 2}


def entrance(c):
    for y in range(DOOR_TOP, FOOT):
        hw = door_hw(y)
        x0, x1 = int(round(CX - hw)), int(round(CX + hw))
        for x in range(x0, x1 + 1):
            c.put(x, y, "void", 0)
        if y < 34:
            c.put(x0 - 1, y, "cream", 1)  # the slit's seam above the flaps
            c.put(x1 + 1, y, "cream", 1)
    for y in range(DOOR_TOP - 4, DOOR_TOP):  # the seam runs on up to the apex
        c.put(CX, y, "cream", 2)
    # a dim glow of the back canvas through the dark, and the floor's edge
    for y in range(DOOR_TOP + 7, DOOR_TOP + 13):
        c.put(CX, y, "post", 0)
    # the rolled flaps: bunched cloth bulging above and below a cord tie
    for y, w in ROLL.items():
        hw = door_hw(y)
        x0, x1 = int(round(CX - hw)), int(round(CX + hw))
        for k in range(1, w + 1):
            top = y == min(ROLL) or ROLL.get(y - 1, 0) < k
            # left roll (lit): the outer side lit, the inner side in the shadow of the opening
            s = 4 if k >= w - 1 else 3
            if k == 1:
                s = 2
            if top and k > 1:
                s = 4
            c.put(x0 - k, y, "cream", s)
            # right roll (shade): lit only on its top
            s = 2 if k < w else 1
            if top:
                s = 3
            if k == 1:
                s = 2
            c.put(x1 + k, y, "cream", s)
        # the contour against the gable
        c.put(x0 - w - 1, y, "cream", 1)
        c.put(x1 + w + 1, y, "cream", 0 if y > TIE else 1)
    # wrapped folds across the rolls
    for y in (38, 41, 47, 50):
        hw = door_hw(y)
        x0, x1 = int(round(CX - hw)), int(round(CX + hw))
        for k in range(2, ROLL[y]):
            c.put(x0 - k, y, "cream", 2 if k < ROLL[y] - 1 else 3)
            c.put(x1 + k, y, "cream", 1)
    # the cord ties, with a short tail
    for side in (-1, 1):
        hw = door_hw(TIE)
        xe = int(round(CX + side * hw))
        for k in range(1, ROLL[TIE] + 2):
            c.put(xe + side * k, TIE, "post", 3 if side < 0 and k < 3 else 1)
        c.put(xe + side * (ROLL[TIE] + 2), TIE + 1, "post", 2)
        c.put(xe + side * (ROLL[TIE] + 2), TIE + 2, "post", 1)
    # the threshold stone, dressed, its ends rounded
    for x in range(CX - DOOR_HW - 1, CX + DOOR_HW + 2):
        end = x in (CX - DOOR_HW - 1, CX + DOOR_HW + 1)
        c.put(x, FOOT - 2, "stone", 3 if end else (4 if x < CX + 3 else 3))
        c.put(x, FOOT - 1, "stone", 1 if end else 2)
    c.put(CX - 2, FOOT - 1, "stone", 1)  # a carved mark
    c.put(CX + 2, FOOT - 1, "stone", 1)


# ---- the dry stone wall ----------------------------------------------------------------------
def wall(c, rng):
    """Rounded fieldstones of varied size in loose courses, dark gaps, few tones."""
    y0 = WT + 1
    for y in range(y0, FOOT):
        for x in range(W):
            if abs(x - CX) > DOOR_HW:
                c.put(x, y, "stone", 1)
    courses = ((y0, 3), (y0 + 3, 4), (y0 + 7, 3))
    for ci, (cy, ch) in enumerate(courses):
        x = -int(rng.integers(0, 4))
        while x < W:
            bw = int(rng.choice((3, 4, 5, 5, 6, 7, 8)))
            hh = ch - (1 if rng.random() < 0.25 else 0)
            yo = cy + (ch - hh if rng.random() < 0.5 else 0)
            base = int(rng.choice((2, 2, 3)))
            for yy in range(yo, min(FOOT, yo + hh)):
                for xx in range(max(0, x), min(W, x + bw - 1)):
                    if abs(xx - CX) <= DOOR_HW + (1 if ci == 0 else 0):
                        continue
                    first, last = xx == max(0, x), xx == x + bw - 2
                    if (yy in (yo, yo + hh - 1)) and (first or last) and bw > 3:
                        continue  # rounded corners: the gap shows
                    s = base
                    if yy == yo:
                        s = min(4, base + 1)
                    elif first:
                        s = min(4, base + 1) if base == 2 else base
                    if yy == yo + hh - 1 and not first:
                        s = max(1, base - 1)
                    if last and yy > yo:
                        s = max(1, base - 1)
                    c.put(xx, yy, "stone", s)
            x += bw
    for x in range(W):  # dark chinks at the foot and a little moss
        if abs(x - CX) > DOOR_HW + 1 and RA[c.a[FOOT - 1, x]] == "stone" and c.a[FOOT - 1, x] == I[("stone", 1)]:
            if rng.random() < 0.3:
                c.put(x, FOOT - 1, "leaf", 2)
    # the jamb stones either side of the entrance: taller, upright, lit on the left
    for side in (-1, 1):
        xa = CX + side * (DOOR_HW + 1)
        for y in range(WT + 2, FOOT):
            c.put(xa, y, "stone", 3 if side < 0 else 2)
            c.put(xa + side, y, "stone", 2 if side < 0 else 1)
        c.put(xa, WT + 2, "stone", 4 if side < 0 else 3)
        c.put(xa + side, WT + 2, "stone", 3 if side < 0 else 2)
        c.put(xa + 2 * side, WT + 2, "stone", 1)


# ---- the props: blocks, pick, fire ------------------------------------------------------------
def block(c, x0, y0, w, top, h, marks=()):
    """A dressed block: a lit top face `top` rows deep, a front face h rows, a crisp edge."""
    for y in range(y0, y0 + top):
        for x in range(x0, x0 + w):
            c.put(x, y, "stone", 3 if y == y0 else 4)
    for y in range(y0 + top, y0 + top + h):
        for x in range(x0, x0 + w):
            s = 2
            if x == x0:
                s = 3
            if x == x0 + w - 1:
                s = 1
            c.put(x, y, "stone", s)
    for (dx, dy) in marks:  # chisel marks, short diagonals
        c.put(x0 + dx, y0 + top + dy, "stone", 1)
        c.put(x0 + dx + 1, y0 + top + dy + 1, "stone", 1)
    # the outline: dark all round so each block reads as cut
    for x in range(x0 - 1, x0 + w + 1):
        c.put(x, y0 - 1, "stone", 0)
        c.put(x, y0 + top + h, "stone", 0)
    for y in range(y0, y0 + top + h):
        c.put(x0 - 1, y, "stone", 0)
        c.put(x0 + w, y, "stone", 0)
    return (x0, y0, w)


def blocks_and_pick(c):
    tops = []
    tops.append(block(c, 1, 54, 9, 2, 7, marks=((2, 1), (5, 3), (2, 4))))
    tops.append(block(c, 2, 48, 7, 2, 4, marks=((2, 1),)))
    tops.append(block(c, 11, 57, 5, 2, 4, marks=((1, 1),)))
    # the pick: an ash haft leaning from the ground right of the stack up onto the canvas
    fx, fy, tx, ty = 15, 62, 10, 41
    n = fy - ty
    for k in range(0, n + 1):
        x = round(fx + (tx - fx) * k / n)
        y = fy - k
        c.put(x, y, "timber", 4 if n - 8 < k < n - 2 else 3)
        c.put(x + 1, y, "timber", 2)
        if RA[c.a[y, x + 2]] in ("cream", ""):
            c.put(x + 2, y, "timber", 0)  # a dark edge on the shade side against the canvas
        if RA[c.a[y, x - 1]] in ("cream", ""):
            c.put(x - 1, y, "timber", 1)
    yt = ty - 3  # the haft's end above the head
    c.put(tx, yt, "timber", 3)
    c.put(tx + 1, yt, "timber", 2)
    c.put(tx, yt - 1, "timber", 0)
    c.put(tx + 1, yt - 1, "timber", 0)
    # the head: a curved iron bar, a point on the left, a chisel on the right, lit on top
    head = []
    for x in range(3, 19):
        yc = ty - 2 + int(round(0.05 * (x - tx - 0.5) ** 2))
        thick = 3 if tx - 1 <= x <= tx + 2 else (1 if x <= 4 else 2)
        for k in range(thick):
            s = 5 if k == 0 and x < tx + 4 else (4 if k == 0 else (1 if k == thick - 1 else 3))
            head.append((x, yc + k, s))
    for x, y, s in head:
        c.put(x, y, "silver", s)
    c.put(tx, ty - 1, "silver", 2)  # the eye round the haft
    c.put(tx + 1, ty - 1, "silver", 1)
    hs = {(x, y) for x, y, _ in head}
    for x, y, _ in head:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in hs and RA[c.a[y + dy, x + dx]] != "timber":
                c.put(x + dx, y + dy, "silver", 0)
    tops.append((4, ty - 2, 5))
    tops.append((tx + 3, ty - 1, 4))
    return tops



def fire(c):
    cx, cy, rx, ry = 40, 58, 5.4, 2.6
    angs = np.linspace(0, 2 * math.pi, 9)[:-1] + 0.2
    ring = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in angs]

    def stone(x, y, w, h, base):
        x, y = int(round(x - w / 2)), int(round(y - h / 2))
        pts = [(xx, yy) for yy in range(y, y + h) for xx in range(x, x + w)
               if not ((yy in (y, y + h - 1)) and (xx in (x, x + w - 1)) and w > 2)]
        for xx, yy in pts:
            s = base
            if yy == y:
                s = 4 if xx < x + w - 1 else 3
            elif yy == y + h - 1 or xx == x + w - 1:
                s = 1
            c.put(xx, yy, "stone", s)
        ps = set(pts)
        for xx, yy in pts:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if ((xx + dx, yy + dy) not in ps and 0 <= xx + dx < W and 0 <= yy + dy < H
                    and RA[c.a[yy + dy, xx + dx]] not in ("amber", "gold", "bark")):
                    c.put(xx + dx, yy + dy, "stone", 0)
        return (x, y, w)

    tops = []
    for x, y in ring:
        if y <= cy:
            tops.append(stone(x, y, 3, 2, 2))
    for y in range(cy - 2, cy + 2):  # the ash bed
        for x in range(cx - 4, cx + 5):
            if ((x - cx) / 4.6) ** 2 + ((y - cy + 0.3) / 2.0) ** 2 <= 1:
                c.put(x, y, "wool", 1 if (x + y) % 3 else 2)
    c.line(cx - 4, cy + 1, cx + 3, cy - 2, "bark", 3)  # two crossed logs, lit on top
    c.line(cx - 4, cy + 2, cx + 3, cy - 1, "bark", 1)
    c.line(cx - 3, cy - 2, cx + 4, cy + 1, "bark", 2)
    # three flame tongues leaning a little right, red outside, yellow inside
    tongues = ((cx, 10, 0.25), (cx - 2, 6, 0.15), (cx + 2, 5, 0.35))
    for tx, th, lean in tongues:
        for k in range(th):
            y = cy - 1 - k
            w = max(0, int(round((th - k) / th * 2.2)))
            xm = tx + int(round(lean * k))
            for x in range(xm - w, xm + w + 1):
                edge = abs(x - xm) == w and w > 0
                s = ("amber", 2) if edge or k > th - 3 else ("amber", 3)
                if not edge and k < th * 0.55 and abs(x - xm) <= max(0, w - 1):
                    s = ("gold", 4 if k < th * 0.3 else 3)
                c.put(x, y, *s)
    c.put(cx + 3, cy - 13, "gold", 4)  # embers
    c.put(cx - 2, cy - 11, "amber", 3)
    c.put(cx + 5, cy - 10, "amber", 2)
    for (sx, sy, sw) in ((cx + 1, cy - 14, 2), (cx + 2, cy - 17, 3), (cx + 1, cy - 20, 2)):  # smoke puffs
        for x in range(sx, sx + sw):
            c.put(x, sy, "wool", 4)
            c.put(x, sy + 1, "wool", 3)
    for x, y in ring:
        if y > cy:
            tops.append(stone(x, y, 4, 3, 3))
    return tops


def shear_poles(c, ax, ay, n):
    """Two poles 2 px wide crossed over the ridge's end, lashed where they cross."""
    pts = {}
    for k in range(-1, n + 1):
        for dx, s in ((0, 3), (1, 1)):  # the pole to the upper left: lit face, shade face
            pts[(ax - k + dx - 1, ay - k)] = ("timber", s if k < n else 2)
        for dx, s in ((0, 3), (1, 1)):  # the pole to the upper right
            pts[(ax + k + dx, ay - k)] = ("timber", s if k < n else 2)
    for (x, y), v in pts.items():
        c.put(x, y, *v)
    for (x, y) in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, -1)):
            if (x + dx, y + dy) not in pts and RA[c.a[y + dy, x + dx]] in ("", "cream") and y + dy < ay - 1:
                c.put(x + dx, y + dy, "timber", 0)
    for (x, y, s) in ((ax - 1, ay, 3), (ax, ay, 2), (ax + 1, ay, 1), (ax - 1, ay - 1, 2), (ax, ay - 1, 3),
                      (ax + 1, ay + 1, 1), (ax, ay + 1, 1)):  # the lashing
        c.put(x, y, "post", s)


def build():
    rng = np.random.default_rng(1385 + 50)
    c = mb.C(W, H, 1390)
    wall(c, rng)
    m = {}
    m["left"], m["right"], m["gable"] = canvas(c, rng)
    entrance(c)
    c.outline()
    shear_poles(c, CX, int(math.ceil(back(CX))) + 1, 4)
    shear_poles(c, CX, AP, 5)
    m["tops"] = blocks_and_pick(c)
    m["ftops"] = fire(c)
    c.outline()
    return c, m


# ---- winter -------------------------------------------------------------------------------------
def make_winter():
    c, m = build()
    a = c.a
    out = a.copy()
    rng = np.random.default_rng(1399)
    nz = noise(1397, 3)
    lumps = rng.integers(0, 3, W)
    # the lit plane: a deep layer in lumpy steps, shaded in the belly, a band of canvas left at
    # the front rake with a broken, lumpy lower edge and a lip of shade under it
    for x in range(EL, CX + 1):
        t = t_of(x)
        edge = 3 + int(lumps[x] > 1) + (1 if t > 0.85 else 0) + (2 if 0.3 < t < 0.4 else 0)
        col = [y for y in range(H) if m["left"][y, x] and RA[a[y, x]] == "cream"]
        for y in col:
            d = front(x) - y
            if d < edge:
                continue
            v = min(1.0, d / DK)
            belly = math.exp(-(((t - 0.45) / 0.17) ** 2)) * math.sin(math.pi * v) ** 1.3
            s = 7
            if belly > 0.5:
                s = 6 if nz[y, x] > 0.45 else 5
            if belly > 0.8 and nz[y, x] < 0.5:
                s = 4
            step = 10 + int(round(1.2 * math.sin(t * 7.0))) + int(lumps[x] == 2)
            if t > 0.06 and int(d) == step:
                s = 3  # a step in the layer, the shade under a lump
            elif t > 0.06 and int(d) == step + 1:
                s = 7
            out[y, x] = L(s)
        lo = [y for y in col if front(x) - y >= edge]
        if lo:
            yl = max(lo)
            out[yl, x] = L(4)  # the layer's shaded lip
            if yl - 1 >= 0 and lumps[x] == 0:
                out[yl - 1, x] = L(5)
            if yl + 1 < H and RA[out[yl + 1, x]] == "cream":
                out[yl + 1, x] = I[("cream", 2)]  # its shadow on the canvas
    # the shade plane: thinner shaded snow, slide streaks down the slope, lumps at the eave
    for x in range(CX + 1, ER + 1):
        t = t_of(x)
        for y in range(H):
            if not (m["right"][y, x] and RA[a[y, x]] == "cream"):
                continue
            d = front(x) - y
            if d < 2.5 + (1 if lumps[x] == 2 else 0):
                continue
            streak = int(round(d + 0.8 * math.sin(x * 0.7))) % 6 == 2 and 0.15 < t < 0.8
            if streak and (x // 4) % 3 != 1:
                continue  # canvas where the snow slid off, in broken lengths
            s = 4 if nz[y, x] > 0.5 else 3
            if t > 0.86:
                s = 3 if nz[y, x] > 0.4 else 2  # snow piled at the foot of the slope, in shade
            out[y, x] = L(s)
    for (lx, ly) in ((6, 38), (12, 31), (4, 46), (15, 24), (9, 42)):  # lumps on the lit layer
        if RA[out[ly, lx]] == "lawn":
            for dx in range(-1, 2):
                out[ly, lx + dx] = L(7)
                out[ly + 1, lx + dx] = L(4)
            out[ly + 1, lx + 2] = L(5)
            out[ly - 1, lx] = L(7)
    for (lx, ly) in ((40, 33), (44, 42), (37, 26)):  # three slid lumps, lit on top
        for dx in range(-1, 2):
            out[ly, lx + dx] = L(5)
            out[ly + 1, lx + dx] = L(2)
        out[ly - 1, lx] = L(6)
        out[ly - 1, lx - 1] = L(6)
    # the drift along the back rake: lumps that lift the silhouette, a lit top
    for x in range(EL, ER + 1):
        yb = int(math.ceil(back(x)))
        bump = 1 + int(lumps[x] >= 1) + int(lumps[x] == 2 and 0.15 < t_of(x) < 0.8)
        for k in range(0, bump + 1):
            y = yb - k
            if y >= 0:
                out[y, x] = L(7 if (x <= CX and k == bump) else (6 if x <= CX else (4 if k == bump else 3)))
    # caps: blocks, pick head, ring stones, wall top between pegs, threshold ends
    for (x0, y0, w) in m["tops"] + m["ftops"]:
        for x in range(x0, x0 + w):
            if RA[out[y0, x]] in ("timber", "cream", ""):
                continue
            out[y0, x] = L(7 if x < x0 + w - 1 else 5)
            if RA[out[y0 + 1, x]] in ("stone", "silver") and out[y0 + 1, x] != I[("stone", 0)] and x % 3 != 2:
                out[y0 + 1, x] = L(4)  # the cap's lip hanging over the front edge
            if w > 3 and x0 < x < x0 + w - 1 and (x * 5 + y0) % 7 < 4:
                out[y0 - 1, x] = L(6)  # a lump that lifts the outline
    for x in range(W):
        if abs(x - CX) <= DOOR_HW + 2 or x in PEGS:
            continue
        hy = hem_y(x)
        y = hy + 1
        if RA[out[y, x]] == "stone" and (x * 3) % 8 < 5:
            out[y, x] = L(6 if x < CX else 4)
    for x in (CX - 6, CX - 5, CX + 5, CX + 6):
        out[FOOT - 2, x] = L(7 if x < CX else 5)
    # outline the snow where it meets empty pixels
    add = []
    for y in range(H):
        for x in range(W):
            if out[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and RA[out[yy, xx]] == "lawn":
                    add.append((x, y))
                    break
    for x, y in add:
        out[y, x] = L(0)
    return out


if __name__ == "__main__":
    c, _ = build()
    px.write_indexed(c.a, os.path.join(HERE, "quarry-tent.png"))
    px.write_indexed(make_winter(), os.path.join(HERE, "quarry-tent-winter.png"))
    print("wrote quarry-tent and quarry-tent-winter", c.a.shape)
