#!/usr/bin/env python3
"""elf-house-shape-pass: the O4 shape pass on the beach elf house (note 138), kept as a record.

Reuses the frozen seed's geometry (elf-house-seed.py: canvas 112 by 128, door centre x 56, foot row
121, rowhw, arch_hw, dome_snow, windows, door_frame) and redraws the parts the coordinator's look
named:
  1. the crown on a dune grass ramp (silver 4 and 3 lit, sage 3 and 2 mid, needle 2 to 0 in shade,
     a few straw tips), clump sizes broken, courses jittered, combed downward strokes inside the
     clumps, a combed eave fringe over the wall, a wider top on the right lobe; thrift heads of 2
     to 4 px in a pale and a deep pink, clustered on the lit side, some with a stem dot;
  2. quiet reed screens (limewash, a fine weave) between thicker grey driftwood ribs (silver, a
     light edge and a dark side) that bow outward; window and door frames in the same driftwood;
  3. a pale warm sand dune (cream ramp; snow on the lawn ramp in winter), a light top edge, a
     shaded front, marram tufts and two shells, no ripples;
  4. the doorway's warm fill in flat bands, the open screen gathered as a bundle of reeds;
  5. the shut screen as vertical reeds with two cross ties and a shell toggle;
  6. a larger blue-green glass float in a rope net with a glint, clear of the wall;
  7. the props redrawn to read at 1x.
Run from art-source/:  python3 objects/elf-house-shape-pass.py
The PNGs it writes are the source after this pass; later fixes go on the PNGs by hand.
"""
import math
import os
import sys
import importlib.util

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv
sys.argv = [sys.argv[0], "--force"]  # the seed is frozen; import it for its geometry only
_spec = importlib.util.spec_from_file_location("elf_seed", os.path.join(HERE, "elf-house-seed.py"))
seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed)
sys.argv = _argv

px, mb, I = seed.px, seed.mb, seed.I
W, H, CX = seed.W, seed.H, seed.CX
DCX, DBASE, DR, DCY, DHT = seed.DCX, seed.DBASE, seed.DR, seed.DCY, seed.DHT
WALL0, WALL1 = seed.WALL0, seed.WALL1
rowhw, arch_hw = seed.rowhw, seed.arch_hw

SUMMER = {7: ("silver", 5), 6: ("silver", 4), 5: ("silver", 3), 4: ("sage", 3), 3: ("sage", 2),
          2: ("needle", 3), 1: ("needle", 2), 0: ("needle", 1)}
WINTER = {7: ("shoal", 3), 6: ("needle", 6), 5: ("needle", 5), 4: ("needle", 4), 3: ("needle", 3),
          2: ("needle", 2), 1: ("needle", 1), 0: ("needle", 1)}


# ---- the crown: a level map first, colours last ------------------------------------------------

def crown_levels(L, rcx, top, eave, hw_e, dome, seed_, pitch, cw, ch):
    """Clumps of grass in jittered courses; L holds a light level 0 to 6 (-1 outside)."""
    rng = np.random.default_rng(seed_)
    y0 = top
    k = 0
    while y0 < eave - 2:
        hwc = rowhw(min(y0 + ch // 2, eave), top, eave, hw_e, dome)
        lim = hwc - cw * 0.3
        xs, x = [], -lim + rng.uniform(0, cw - 4)
        while x <= lim - 3:
            xs.append(x)
            x += (cw - 4) * rng.uniform(0.6, 1.4)
        xs = [-lim] + xs + [lim]
        for lx in sorted(set(round(v) for v in xs)):
            ccx = rcx + lx
            big = rng.uniform(0.55, 1.45)
            rx = cw / 2 * big
            ry = ch / 2 * (0.75 + 0.5 * rng.random()) * (0.85 + 0.15 * big)
            cy = y0 + ry + (int(rng.integers(-3, 4)) if k else 0)
            while cy - ry < y0 + 16 and rowhw(cy - ry + 1, top, eave, hw_e, dome) < abs(lx) - 1:
                cy += 1

            def inside(a, b):
                u, v = (a - ccx) / rx, (b - cy) / ry
                return u * u + (v * (1.2 if v > 0 else 1.0)) ** 2 <= 1.0

            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                if y < 0 or y > eave + 9:
                    continue
                for x in range(int(ccx - rx) - 1, int(ccx + rx) + 2):
                    if not (0 <= x < W) or not inside(x, y):
                        continue
                    u, v = (x - ccx) / rx, (y - cy) / ry
                    t = (y - top) / (eave - top)
                    hwr = max(4.0, rowhw(min(y, eave), top, eave, hw_e, dome))
                    lv = -0.5 * u - 0.7 * v
                    g = -0.9 * (x - rcx) / hwr + 0.25 - 0.9 * max(0.0, (t - 0.8) / 0.2)
                    val = 0.45 * lv + g
                    s = 5 if val > 0.75 else 4 if val > 0.25 else 3 if val > -0.3 else 2
                    if not inside(x, y + 1) and u > -0.6:
                        s = 1 if s > 2 else max(0, s - 1)  # soft in the shade: no course lines
                    elif not inside(x + 1, y) and u > 0.3:
                        s = max(1, s - 1)
                    elif not inside(x, y - 1) and val > 0.45 and u < 0.3:
                        s = 6
                    L[y, x] = s
        y0 += pitch + int(rng.integers(-1, 2))
        k += 1


def comb(L, seed_):
    """Short downward strokes inside the clumps: dark combs, and light ones on the lit side."""
    rng = np.random.default_rng(seed_)
    out = L.copy()
    ys, xs = np.nonzero(L >= 2)
    for y, x in zip(ys, xs):
        base = L[y, x]
        r = rng.random()
        if r < 0.11 and base >= 3:
            d = -1
        elif r < 0.17 and base in (4, 5):
            d = 1
        else:
            continue
        for j in range(int(rng.integers(2, 5))):
            yy = y + j
            if yy >= L.shape[0] or L[yy, x] != base:
                break
            out[yy, x] = base + d
    return out


def fringe(L, mask, seed_, lit_x):
    """A combed fringe of blades hanging from the crown's lower edge over the wall."""
    rng = np.random.default_rng(seed_)
    for x in range(W):
        col = np.nonzero(mask[:, x])[0]
        if not len(col):
            continue
        yb = int(col[-1])
        if yb < WALL0 - 4:
            continue
        n = int(rng.choice([1, 2, 2, 3, 3, 4]))
        lit = x < lit_x
        for j in range(1, n + 1):
            s = (3 if rng.random() < 0.5 else 2) if lit else (2 if rng.random() < 0.4 else 1)
            if j == n:
                s -= 1
            L[yb + j, x] = max(0, s)
            mask[yb + j, x] = True


def paint_crown(c, L, winter, seed_):
    rng = np.random.default_rng(seed_)
    pal = WINTER if winter else SUMMER
    for y, x in zip(*np.nonzero(L >= 0)):
        s = int(L[y, x])
        if s == 6 and not winter and rng.random() < 0.07:  # a straw tip on a lit top
            c.put(x, y, *(("thatch", 5) if rng.random() < 0.5 else ("cream", 3)))
            continue
        c.put(x, y, *pal[s])


def thrift(c, winter, clusters, seed_):
    """Sea thrift heads, 2 to 4 px, pale and deep pink, in clusters on the lit side."""
    rng = np.random.default_rng(seed_)
    shapes = {2: ((0, 0), (1, 0), (0, 1), (1, 1)),
              3: ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)),
              4: ((1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2))}
    for cx0, cy0, n in clusters:
        for _ in range(n):
            x0 = cx0 + int(rng.integers(-5, 6))
            y0 = cy0 + int(rng.integers(-3, 4))
            size = int(rng.choice([2, 3, 3, 4]))
            if c.ramp_at(x0, y0) not in ("silver", "sage", "needle", "cream", "thatch"):
                continue
            deep = rng.random() < 0.45
            for dx, dy in shapes[size]:
                if winter:
                    st = ("wool", 3) if dy == 0 else ("wool", 2)
                elif deep:
                    st = ("blossom", 1) if (dx + dy) <= 1 else ("blossom", 0)
                else:
                    st = ("blossom", 2) if (dx + dy) <= 1 else ("blossom", 1)
                c.put(x0 + dx, y0 + dy, *st)
            if rng.random() < 0.5:
                c.put(x0 + size // 2, y0 + (size + 1) // 2 + 1, "needle", 1 if winter else 2)


# ---- walls -------------------------------------------------------------------------------------

def wall_hw(y):
    return 38 + 4 * math.sin((y - WALL0) / (WALL1 - WALL0) * math.pi)


RIBS = (-37, -24, -12, 12, 24, 37)


def rib_x(o, y):
    t = (y - WALL0) / (WALL1 - WALL0)
    return CX + o + (1 if o > 0 else -1) * 4.5 * math.sin(math.pi * t) * abs(o) / 37


def rib_wall(c):
    """Quiet woven reed screens between grey driftwood ribs bowed outward."""
    for y in range(WALL0, WALL1 + 1):
        hw = wall_hw(y)
        for x in range(int(CX - hw), int(CX + hw) + 1):
            row = y % 3
            tie = (x + (y // 3) * 2) % 5 == 0
            if row == 2:
                st = ("limewash", 3)
            elif row == 0 and tie:
                st = ("limewash", 3)
            else:
                st = ("limewash", 4)
            if x > CX + 14:  # the shaded side, one step down
                st = ("limewash", 3) if st[1] == 4 else ("wool", 4)
            c.put(x, y, *st)
        for o in RIBS:
            rx = int(round(rib_x(o, y)))
            cols = ((("silver", 5), ("silver", 4), ("silver", 4), ("wool", 3), ("wool", 2)) if o < 0 else
                    (("silver", 4), ("silver", 4), ("silver", 3), ("wool", 3), ("wool", 2)))
            for k, st in enumerate(cols):
                x = rx - 2 + k
                if abs(x - CX) <= hw + 1:
                    c.put(x, y, *st)
            if (y * 7 + o) % 11 == 0:  # driftwood grain
                c.put(rx, y, "silver", 3)
            if c.ramp_at(rx + 3, y) == "limewash":
                c.put(rx + 3, y, "wool", 4)  # the rib's shadow on the screen
        lo, hi = int(CX - hw), int(CX + hw)  # the outer ribs: the house's curved edges
        for x, st in ((lo, ("silver", 4)), (lo + 1, ("silver", 5)), (lo + 2, ("silver", 4)),
                      (lo + 3, ("wool", 3)), (hi - 3, ("silver", 4)), (hi - 2, ("silver", 3)),
                      (hi - 1, ("wool", 3)), (hi, ("wool", 2))):
            c.put(x, y, *st)
    for x in range(int(CX - 42), int(CX + 43)):  # a driftwood sill log along the foot
        c.put(x, WALL1 - 2, "silver", 5 if x < CX + 20 else 4)
        c.put(x, WALL1 - 1, "silver", 4 if x < CX + 20 else 3)
        c.put(x, WALL1, "wool", 2)


def eave_shadow(c, mask):
    for x in range(W):
        col = np.nonzero(mask[:, x])[0]
        if not len(col):
            continue
        yb = int(col[-1])
        for k, d in ((1, 2), (2, 1)):
            if c.ramp_at(x, yb + k) in ("limewash", "silver", "wool"):
                seed.darken(c, x, yb + k, d)


DRIFT = {("cream", 4): ("silver", 4), ("cream", 3): ("silver", 3), ("cream", 2): ("silver", 3),
         ("cream", 1): ("wool", 1)}


DOOR_DRIFT = {("cream", 4): ("silver", 3), ("cream", 2): ("silver", 2), ("cream", 1): ("wool", 1)}


def to_driftwood(c, box, table=None):
    """The seed's cream window and door frames, re-coloured as the ribs' grey driftwood."""
    x0, y0, x1, y1 = box
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            v = c.a[y, x]
            table = table or DRIFT
            if v and (px.RAMP_OF[v], px.STEP_OF[v]) in table:
                c.put(x, y, *table[(px.RAMP_OF[v], px.STEP_OF[v])])


def shells(c):
    """Shells round the arch on the driftwood frame: pale with a dark foot, two pink."""
    pts = []
    void = I[("void", 0)]
    for i, th in enumerate(np.linspace(math.pi * 0.98, math.pi * 0.02, 9)):
        dx, dy = math.cos(th), -math.sin(th) * (DHT + 1) / DR
        r = 1.0
        while c.a[int(round(DCY + dy * r)), int(round(DCX + dx * r))] == void:
            r += 0.25
        r += 1.6 / math.hypot(dx, dy)  # step onto the middle of the frame
        x, y = int(round(DCX + dx * r)), int(round(DCY + dy * r))
        pts.append((x - (1 if dx > 0.2 else 0), y - (1 if abs(dx) < 0.6 else 0), i in (2, 6)))
    for yy in (DCY + 5, DCY + 11):
        pts += [(DCX - DR - 2, yy, yy == DCY + 11), (DCX + DR + 1, yy, False)]
    for x, y, pink in pts:
        c.put(x, y, *(("blossom", 2) if pink else ("limewash", 6)))
        c.put(x + 1, y, *(("blossom", 1) if pink else ("limewash", 5)))
        c.put(x, y + 1, *(("blossom", 1) if pink else ("limewash", 4)))
        c.put(x + 1, y + 1, *(("blossom", 0) if pink else ("wool", 2)))


def doorway(c):
    """The dark opening; a warm low fill in flat bands."""
    for y in range(DCY - DHT, DBASE + 1):
        hw = arch_hw(y)
        if hw < 0:
            continue
        for x in range(int(DCX - hw), int(DCX + hw) + 1):
            d = DBASE - y + (1 if abs(x - DCX) > DR - 3 else 0)
            st = ("amber", 2) if d < 3 else ("amber", 1) if d < 6 else ("amber", 0) if d < 8 else ("void", 0)
            c.put(x, y, *st)


def glass_float(c, winter):
    """A blue-green glass ball in a rope net, hung from the crown, clear of the wall edge."""
    fx, fy, r = 9, 101, 5.6
    top = 0
    for y in range(70, fy):
        if c.a[y, fx] and c.ramp_at(fx, y) in ("silver", "sage", "needle", "shoal", "cream", "thatch"):
            top = y
    for y in range(top + 1, int(fy - r)):
        c.put(fx, y, "thatch", 2)
    for y in range(int(fy - r) - 1, int(fy + r) + 2):
        for x in range(int(fx - r) - 1, int(fx + r) + 2):
            d2 = (x - fx) ** 2 + (y - fy) ** 2
            if d2 > r * r + r * 0.6:
                continue
            lv = -(x - fx) * 0.7 - (y - fy)
            s = 3 if lv > 2.5 else 2 if lv > -1.5 else 1
            if d2 > (r - 1) ** 2 + 1 and (x - fx) + (y - fy) > 2:
                s = 1
            c.put(x, y, "sage", s)
    for y in range(int(fy - r), int(fy + r) + 1):  # the rope net, a diamond mesh
        for x in range(int(fx - r), int(fx + r) + 1):
            if (x - fx) ** 2 + (y - fy) ** 2 <= r * r and ((x + y) % 4 == 0 or (x - y) % 4 == 0):
                c.put(x, y, "thatch", 4 if x < fx else 3)
    c.put(fx - 2, fy - 3, "silver", 5)  # the glint
    c.put(fx - 3, fy - 2, "sage", 4)
    c.put(fx - 2, fy - 2, "sage", 4)
    c.rect(fx - 2, int(fy - r) - 1, fx + 2, int(fy - r) - 1, "thatch", 4)  # the knot ring
    if winter:
        c.rect(fx - 2, int(fy - r) - 2, fx + 2, int(fy - r) - 2, "lawn", 7)
        c.put(fx - 3, int(fy - r) - 1, "lawn", 6)


def dune_top(x):
    dx = abs(x - CX)
    y = 121.5 - 7 * math.sin(math.pi * min(1.0, max(0.0, (dx - 14) / 42)))
    if dx > 50:
        y += (dx - 50) * 0.9
    return y


def dune(c, winter):
    """A low dune of pale warm sand banked against the walls; snow in winter."""
    ramp = "lawn" if winter else "cream"
    steps = (7, 6, 5, 4) if winter else (4, 3, 2, 2)
    for x in range(W):
        yt = int(round(dune_top(x)))
        for y in range(yt, H):
            k = y - yt
            lit = x < CX + 4
            if k == 0:
                s = steps[0] if lit else steps[1]
            elif y >= H - 2 or (not lit and k > 2):
                s = steps[2]
            else:
                s = steps[1]
            if winter and y == H - 1:
                s = steps[3]
            c.put(x, y, ramp, s)
    for tx, ht in ((5, 6), (21, 8), (88, 6), (104, 5)):  # marram tufts
        yb = int(round(dune_top(tx))) + 2
        for i in range(-2, 3):
            hh = ht - abs(i) * 2 + (1 if i == -1 else 0)
            for j in range(max(2, hh)):
                xx = tx + i + int(round(j * 0.35 * i))
                if j == hh - 1 and i < 0 and not winter:
                    c.put(xx, yb - j, "thatch", 5)
                else:
                    c.put(xx, yb - j, *(("needle", 2) if j == 0 else ("silver", 3) if i <= 0 and not winter
                                        else ("sage", 2) if not winter else ("needle", 3)))
    for sx, sy, pink in ((30, 125, False), (80, 124, True)):
        c.put(sx, sy, *(("blossom", 1) if pink else ("limewash", 6)))
        c.put(sx + 1, sy, *(("blossom", 2) if pink else ("limewash", 5)))
        c.put(sx, sy + 1, *(("blossom", 0) if pink else ("limewash", 4)))
        c.put(sx + 1, sy + 1, "limewash", 3)


def build(winter):
    c = mb.C(W, H, 41)
    L = np.full((H, W), -1, np.int16)
    crown_levels(L, 80, 3, 56, 23, 0.36, 5, pitch=6, cw=12, ch=10)
    yc, ry, rxc = 3 + 15, 15.5, 15.5  # round the right lobe's top: a circular cap
    for y in range(0, yc):
        for x in range(W):
            if L[y, x] >= 0 and ((x - 80) / rxc) ** 2 + ((y - yc) / ry) ** 2 > 1.0:
                L[y, x] = -1
    m_back = L >= 0
    Lm = np.full((H, W), -1, np.int16)
    crown_levels(Lm, CX, 15, 76, 44, 0.38, 7, pitch=7, cw=16, ch=11)
    m_main = Lm >= 0
    L[m_main] = Lm[m_main]
    L[:, 107:] = -1  # a stray clump past the right overhang
    L[50:54, 106:] = -1
    L[58:63, 106:] = -1
    L = comb(L, 11)
    mask = L >= 0
    fringe(L, mask, 13, CX + 4)
    rib_wall(c)
    paint_crown(c, L, winter, 17)
    eave_shadow(c, mask)
    clusters = ((26, 46, 4), (42, 31, 3), (16, 64, 3), (36, 60, 3), (58, 24, 2), (74, 14, 3), (84, 44, 2))
    thrift(c, winter, clusters, 19)
    seed.windows(c, winter)
    doorway(c)
    seed.door_frame(c, winter)
    doorway(c)  # clear the seed's shells that fell inside the opening
    to_driftwood(c, (DCX - DR - 6, DCY - DHT - 6, DCX + DR + 6, DBASE), DOOR_DRIFT)
    to_driftwood(c, (0, 80, W - 1, H - 1))
    shells(c)
    glass_float(c, winter)
    dune(c, winter)
    if winter:
        seed.dome_snow(c, m_main, 15, 8.5, CX)
        seed.dome_snow(c, m_back & ~m_main, 3, 7.0, 80)
    seed.tufts(c, mask, ((20, -1), (38, -1), (97, 1)), winter)
    c.outline()
    return c.a.copy()


# ---- door overlays and props --------------------------------------------------------------------

REED = (("limewash", 5), ("limewash", 4), ("limewash", 4), ("limewash", 3), ("limewash", 5), ("limewash", 3))


def overlay_shut():
    """Vertical reeds across the arch bound with two cross ties, a shell toggle."""
    c = mb.C(W, H, 5)
    rng = np.random.default_rng(23)
    tone = {x: REED[int(rng.integers(0, len(REED)))] for x in range(DCX - DR - 1, DCX + DR + 2)}
    gap = {x: x in (DCX - 8, DCX - 5, DCX - 1, DCX + 2, DCX + 6) for x in tone}
    for y in range(DCY - DHT, DBASE + 1):
        hw = arch_hw(y)
        if hw < 0:
            continue
        for x in range(int(DCX - hw), int(DCX + hw) + 1):
            st = tone[x]
            if gap[x]:
                st = ("wool", 4) if (y + x) % 7 else ("limewash", 3)  # the gap between reeds
            if x > DCX + 3 and st[0] == "limewash":
                st = ("limewash", max(3, st[1] - 1))
            if abs(x - DCX) >= hw - 0.5:
                st = ("wool", 3)
            c.put(x, y, *st)
    for y in range(DCY - DHT, DBASE + 1):  # reed joints: short dark ticks at odd heights
        for x in range(DCX - DR + 1, DCX + DR):
            if not gap[x] and arch_hw(y) >= abs(x - DCX) + 1 and (x * 7 + y * 3) % 29 == 0:
                c.put(x, y, "wool", 4)
    for ty in (DCY - 5, DCY + 9):  # the two cross ties: a twisted cord, one row
        hw = arch_hw(ty)
        for x in range(int(DCX - hw), int(DCX + hw) + 1):
            c.put(x, ty, *(("wool", 2) if x % 2 else ("thatch", 4)))
        c.put(int(DCX - hw) + 1, ty - 1, "wool", 2)  # the cord wraps the outer reeds
        c.put(int(DCX + hw) - 1, ty - 1, "wool", 2)
    tx, ty = DCX + 6, DCY + 2  # the shell toggle on a loop of cord
    c.put(tx, ty - 1, "thatch", 2)
    c.put(tx, ty, "limewash", 6)
    c.put(tx + 1, ty, "blossom", 1)
    c.put(tx, ty + 1, "blossom", 1)
    c.put(tx + 1, ty + 1, "blossom", 0)
    return c.a.copy()


def overlay_open():
    """The screen drawn aside: a gathered bundle of reeds tied at the left jamb."""
    c = mb.C(W, H, 6)
    doorway(c)
    tie = DCY + 2
    for y in range(DCY - DHT + 3, DBASE + 1):
        hw = arch_hw(y)
        if hw < 0:
            continue
        x0 = int(DCX - hw)
        d = abs(y - tie)
        wd = 3 if d <= 1 else 4 if d <= 4 else 5 if y < DBASE - 3 else 6
        for k in range(wd):
            st = ("limewash", 5) if k == 0 else ("limewash", 4) if (k + (y // 5)) % 2 else ("limewash", 3)
            if k == wd - 1:
                st = ("wool", 3)
            c.put(x0 + k, y, *st)
        if y == DBASE:  # the reed ends splay on the step
            c.put(x0 + wd, y, "limewash", 3)
    for x in range(DCX - DR, DCX - DR + 5):  # the tie cord, wrapped twice
        c.put(x, tie, "thatch", 4)
        c.put(x, tie + 1, "thatch", 2)
    c.put(DCX - DR + 4, tie + 2, "thatch", 2)
    c.put(DCX - DR + 5, tie + 3, "thatch", 2)
    return c.a.copy()


def props():
    out = np.zeros((32, 56), np.uint8)
    s = mb.C(16, 32, 11)  # driftwood sign with a homeward pin
    s.rect(7, 14, 8, 31, "silver", 3)
    s.rect(7, 14, 7, 31, "silver", 4)
    s.box(1, 3, 14, 14, ("silver", 4), ("wool", 2), ("silver", 5))
    s.rect(2, 13, 13, 13, "silver", 3)
    s.disc(7.5, 8, 2.4, "gold", 2)  # the pin: a round brass head on a short shank
    s.put(7, 7, "gold", 4)
    s.put(6, 8, "gold", 3)
    s.put(8, 7, "gold", 3)
    s.line(10, 10, 12, 12, "silver", 1)
    s.line(1, 2, 7, 0, "thatch", 3)  # the hanging cord
    s.line(8, 0, 14, 2, "thatch", 3)
    s.outline()
    out[:, 0:16] = s.a
    k = mb.C(16, 32, 13)  # a driftwood stand hung with pins on cords
    k.rect(2, 5, 3, 31, "silver", 4)
    k.rect(3, 5, 3, 31, "silver", 3)
    k.rect(12, 7, 13, 31, "silver", 3)
    k.rect(13, 7, 13, 31, "wool", 3)
    k.rect(1, 5, 14, 5, "silver", 5)
    k.rect(1, 6, 14, 6, "silver", 3)
    for i, hx in enumerate((6, 10)):  # two brass pins on cords, a gap between them
        yy = 7
        ln = 4 + 3 * i
        k.line(hx, yy, hx, yy + ln, "thatch", 3)
        k.rect(hx - 1, yy + ln + 1, hx + 1, yy + ln + 3, "gold", 2)
        k.put(hx - 1, yy + ln + 1, "gold", 4)
        k.put(hx, yy + ln + 1, "gold", 3)
        k.put(hx - 1, yy + ln + 2, "gold", 3)
        k.line(hx, yy + ln + 4, hx, yy + ln + 6, "silver", 4)
    k.rect(1, 29, 14, 29, "silver", 3)  # a foot rail
    k.outline()
    out[:, 16:32] = k.a
    b = mb.C(24, 16, 12)  # a woven basket of sea glass and a dish of pins
    for y in range(7, 15):
        for x in range(2, 14):
            v = 4 if (x + (y // 2) * 2) % 4 < 2 else 3
            if x > 10:
                v -= 1
            b.put(x, y, "thatch", v)
    b.rect(1, 6, 14, 6, "thatch", 5)
    b.rect(1, 7, 14, 7, "thatch", 3)
    b.rect(3, 15, 12, 15, "thatch", 2)
    for gx, gy, col, hi in ((3, 4, ("sage", 3), ("sage", 4)), (6, 3, ("azure", 3), ("azure", 4)),
                            (9, 4, ("sage", 2), ("sage", 3)), (11, 4, ("glass", 2), ("glass", 3))):
        b.rect(gx, gy, gx + 1, gy + 1, *col)
        b.put(gx, gy, *hi)
    b.rect(16, 13, 22, 14, "silver", 4)  # the dish
    b.rect(17, 15, 21, 15, "wool", 2)
    b.rect(16, 12, 22, 12, "silver", 5)
    for x in (17, 19, 21):
        b.put(x, 11, "gold", 3)
    b.outline()
    out[16:32, 32:56] = b.a
    return out


if __name__ == "__main__":
    sp, wi = build(False), build(True)
    px.write_indexed(sp, os.path.join(HERE, "beach-elf-house.png"))
    px.write_indexed(wi, os.path.join(HERE, "beach-elf-house-winter.png"))
    px.write_indexed(overlay_shut(), os.path.join(HERE, "beach-elf-house-door-shut.png"))
    px.write_indexed(overlay_open(), os.path.join(HERE, "beach-elf-house-door-open.png"))
    px.write_indexed(props(), os.path.join(HERE, "beach-elf-house-props.png"))
    print("wrote beach-elf-house, -winter, -door-shut, -door-open, -props (shape pass)")
