#!/usr/bin/env python3
"""elf-house-seed: the odd elf's beach house on the Delta map (note 138, O4 seed).

Grown, as the healer (healer-shape-pass.py, whose helpers are copied here and changed), in shore
materials. Writes, all 112 px (7 tiles) wide and 128 px tall (48 rows of overhang above the 80 px
lot for the crown), anchored at the bottom edge:
  objects/beach-elf-house.png and beach-elf-house-winter.png: a crown of dune grass trained over
    the roof, built from massed rounded clumps lit from the upper left (light left, dark right and
    underside), the healer's grown outline (lumpy, overhanging, a taller lobe on the right), a few
    hand placed blade tufts on the outline, small clusters of pink sea thrift; pale driftwood ribs
    in curved lines (cream ramp, wool shade) with woven reed screens between them; two leaf shaped
    windows; an arched doorway ringed with shells (dark inside, a soft warm low fill; the door
    overlays cover it); a hanging glass float in a net; a low sand dune banked against the walls
    with marram tufts and shells, driftwood plank steps down the door column. Winter: the grass on
    the needle ramp (dark, frosted), a snow crown that follows the dome (the healer's dome_snow),
    the dune snowed (the sand ramp turns to snow on the winter palette), snow on sills and step,
    the thrift dried.
  objects/beach-elf-house-door-shut.png and -door-open.png (112 by 128, transparent except the
    door; note 139): shut = a woven reed screen across the arch with a shell toggle, open = the
    screen drawn aside, gathered and tied at the left jamb, the dark doorway with a warm low fill.
  objects/beach-elf-house-props.png (56 by 32): the put-out props, three separate sprites, bottom
    aligned, each in its own cell (x, y, w, h): driftwood sign with a homeward pin (0, 0, 16, 32),
    a driftwood stand hung with pins on cords (16, 0, 16, 32), a woven basket of sea glass with a
    dish of pins (32, 16, 24, 16). In review: stand at x 0, sign at x 96, basket at x 72 (under the
    right sill), feet on row 127, clear of the door and the windows.
Draw order in game: building, then a door overlay (shut when closed, open when the door or the
counter is open), then the props when the counter serves.
Anchor: the door's foot (56, 121). Door tile (80, 27) on the Delta map, the 4th tile from the left
(picture x 48 to 63), last tile row; lot x 77 to 83, y 23 to 27, 7 by 5 tiles.

The seed of the O4 shape pass. Run from art-source/:
    python3 objects/elf-house-seed.py
Once the shape pass has run, set FROZEN = True: the PNGs are then the source and this script
refuses to write over them unless --force.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = False
NAMES = ("beach-elf-house",)
SUFFIXES = (".png", "-winter.png", "-door-shut.png", "-door-open.png", "-props.png")
I = px.INDEX_OF

for _n in NAMES:
    for _s in SUFFIXES:
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 112, 128
CX = 56
S7, S6, S5, S4, S3, S2 = (I[("lawn", k)] for k in (7, 6, 5, 4, 3, 2))
# the door: centre, foot row, radius, arch spring row, arch height
DCX, DBASE, DR, DCY, DHT = 56, 121, 10, 104, 16
WIN = (28, 84)            # window centres
WIN0, WIN1 = 92, 111      # window rows
WALL0, WALL1 = 70, 121    # wall rows (the top hides under the crown)


def rowhw(y, top, eave, hw_e, dome):
    t = (y - top) / (eave - top)
    return max(2.0, hw_e * (max(t, 0) ** dome) * (0.88 + 0.12 * mb.smooth(t)) + 7 * max(0, (t - 0.88) / 0.12))


def darken(c, x, y, k):
    if 0 <= x < c.w and 0 <= y < c.h and c.a[y, x]:
        v = c.a[y, x]
        c.a[y, x] = I[(px.RAMP_OF[v], max(0, px.STEP_OF[v] - k))]


# ---- the grass crown --------------------------------------------------------------------------

def grass_crown(c, mask, rcx, top, eave, hw_e, dome, seed, winter, pitch=7, cw=15, ch=11):
    """Massed rounded clumps of dune grass, courses drawn from the top down so each lower course
    covers the underside of the one above (a dark rim shows in the valleys); clump places and sizes
    jittered so no rows show; the dome's own light (left lit, right and the overhang dark) leads,
    each clump only rounds it (light upper left, a dark rim under its lower right)."""
    rng = np.random.default_rng(seed)
    ys = list(range(top, eave - 2, pitch))
    for k, y0 in enumerate(ys):
        hwc = rowhw(min(y0 + ch // 2, eave), top, eave, hw_e, dome)
        lim = hwc - cw * 0.3
        step = cw - 4
        shift = rng.uniform(0, step)
        xs = []
        x = -lim + shift
        while x <= lim - 3:
            xs.append(x)
            x += step * rng.uniform(0.8, 1.2)
        xs = [-lim] + xs + [lim]
        for lx in sorted(set(round(v) for v in xs)):
            ccx = rcx + lx
            rx = cw / 2 * (0.75 + 0.45 * rng.random())
            ry = ch / 2 * (0.8 + 0.35 * rng.random())
            cy = y0 + ry + int(rng.integers(-2, 3)) * (1 if k else 0)
            while cy - ry < y0 + 16 and rowhw(cy - ry + 1, top, eave, hw_e, dome) < abs(lx) - 1:
                cy += 1  # an outer clump starts where the dome is wide enough: a round crown
            grey = rng.random() < 0.4

            def inside(px_, py_):
                u, v = (px_ - ccx) / rx, (py_ - cy) / ry
                return u * u + (v * (1.2 if v > 0 else 1.0)) ** 2 <= 1.0

            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                if y < 0 or y > eave + 9:
                    continue
                for x in range(int(ccx - rx) - 1, int(ccx + rx) + 2):
                    if not (0 <= x < c.w) or not inside(x, y):
                        continue
                    u, v = (x - ccx) / rx, (y - cy) / ry
                    t = (y - top) / (eave - top)
                    hwr = max(4.0, rowhw(min(y, eave), top, eave, hw_e, dome))
                    l = -0.5 * u - 0.7 * v
                    g = -0.9 * (x - rcx) / hwr + 0.25 - 0.9 * max(0.0, (t - 0.8) / 0.2)
                    val = 0.45 * l + g
                    s = 5 if val > 0.75 else 4 if val > 0.25 else 3 if val > -0.3 else 2
                    if not inside(x, y + 1) and u > -0.55:
                        s = 1  # the dark underside of the clump
                    elif not inside(x + 1, y) and u > 0.3:
                        s = max(1, s - 1)
                    elif not inside(x, y - 1) and val > 0.45 and u < 0.2 and (x + k) % 3:
                        s = 6  # rim light on the lit top
                    if winter:
                        if s == 6:
                            c.put(x, y, "shoal", 3)
                        else:
                            c.put(x, y, "needle", (1, 1, 2, 3, 4, 5)[s])
                    elif s == 6:
                        c.put(x, y, "sage", 4)
                    elif s == 5:
                        c.put(x, y, *(("sage", 3) if grey else ("needle", 6)))
                    else:
                        c.put(x, y, "needle", (1, 1, 3, 4, 5)[s])
                    mask[y, x] = True


def thrift(c, winter, spots):
    """Small clustered pink flower heads on the lit side of the crown, sparse."""
    for cx0, cy0 in spots:
        for dx, dy in ((0, 0), (3, -1), (1, 3), (4, 2)):
            x, y = cx0 + dx, cy0 + dy
            if c.ramp_at(x, y) not in ("needle", "sage", "thatch") or c.ramp_at(x + 1, y + 1) is None:
                continue
            if winter:
                c.put(x, y, "wool", 3)
                c.put(x, y + 1, "wool", 1)
                continue
            c.put(x, y, "blossom", 2 if dx < 3 else 1)
            c.put(x + 1, y, "blossom", 1)
            c.put(x, y + 1, "blossom", 1)
            c.put(x + 1, y + 1, "blossom", 0)
            c.put(x + 1, y + 2, "needle", 1)  # the stem in shade


def tufts(c, mask, spots, winter):
    """A few hand placed tufts of blades standing on the crown's outline."""
    for x, lean in spots:
        col = np.nonzero(mask[:, x])[0]
        if not len(col):
            continue
        yb = int(col[0]) + 1
        for i, (ox, hh) in enumerate(((-1, 3), (0, 5), (1, 4))):
            for j in range(hh):
                xx = x + ox + int(round(j * 0.3 * (lean + ox)))
                st = 3 if j == 0 else (5 if ox <= 0 else 4)
                if j == hh - 1 and not winter and ox <= 0:
                    c.put(xx, yb - j, "sage", 4)
                else:
                    c.put(xx, yb - j, "needle", st)


def dome_snow(c, mask, apex, depth_top, rcx):
    """A crown that follows the dome: thick near the apex, 2 rows on the flanks, smoothed
    column by column (no lone pixels), a rounded, lumpy lower edge."""
    xs = [x for x in range(c.w) if mask[:, x].any()]
    top = {x: int(np.nonzero(mask[:, x])[0][0]) for x in xs}
    lo, hi = min(xs), max(xs)
    raw = {}
    for x in xs:
        drop = top[x] - apex
        raw[x] = 2.0 + (depth_top - 2.0) * math.exp(-((drop / 24.0) ** 2) * 1.1)
        raw[x] += 0.9 * math.sin((x - rcx) * 0.42) * min(1.0, raw[x] / 5)
    sm = {}
    for x in xs:
        vals = [raw.get(x + o, raw[x]) for o in range(-3, 4)]
        sm[x] = sum(vals) / len(vals)
    dep = {x: max(2, int(round(sm[x]))) for x in xs}
    for _ in range(3):
        for x in xs[1:]:
            if x - 1 not in dep:
                continue
            if dep[x] - dep[x - 1] > 1:
                dep[x] = dep[x - 1] + 1
            if dep[x - 1] - dep[x] > 1:
                dep[x - 1] = dep[x] + 1
    for x in xs:
        edge = min(x - lo, hi - x)
        if edge < 2:
            dep[x] = 1 if edge == 0 else min(dep[x], 2)
    for x in xs:
        y0 = top[x]
        d = dep[x]
        for k in range(d):
            y = y0 + k
            if y >= c.h or not mask[y, x]:
                continue
            lit = x <= rcx + 6
            if k == d - 1:
                col = S3 if lit else S2
            elif k >= d - 2 and d >= 4:
                col = S4 if lit else S3
            else:
                col = S7 if (lit or k < 2) else S6
            c.a[y, x] = col


# ---- the parts ---------------------------------------------------------------------------------

def wall_hw(y):
    return 38 + 3 * math.sin((y - WALL0) / (WALL1 - WALL0) * math.pi)


RIBS = (-37, -25, -13, 13, 25, 37)


def rib_x(o, y):
    t = (y - WALL0) / (WALL1 - WALL0)
    return CX + o + (1 if o > 0 else -1) * 3.0 * math.sin(math.pi * t) * abs(o) / 37


def rib_wall(c):
    """Woven reed screens between pale driftwood ribs bowed in curved lines."""
    for y in range(WALL0, WALL1 + 1):
        hw = wall_hw(y)
        for x in range(int(CX - hw), int(CX + hw) + 1):
            b = 5  # woven reeds: horizontal bands, a soft shadow row, ties offset row by row
            if y % 4 == 3:
                b = 4
            elif y % 4 == 0 and (x + (y // 4) * 3) % 6 == 0:
                b = 3
            elif y % 4 == 0 and x < CX - 6:
                b = 6
            if x > CX + 10:
                b -= 1
            c.put(x, y, "thatch", max(2, b))
        for o in RIBS:
            rx = int(round(rib_x(o, y)))
            right = o > 0
            for k, s in enumerate((4, 3, 3, 1) if not right else (3, 3, 2, 1)):
                x = rx - 1 + k
                if abs(x - CX) <= hw + 1:
                    if s == 1:
                        c.put(x, y, "wool", 2)
                    else:
                        c.put(x, y, "cream", s)
            if (y * 7 + o) % 13 == 0:  # driftwood grain
                c.put(rx + 1, y, "wool", 3)
            c.put(rx + 3, y, "thatch", 2)  # the rib's shadow on the screen
        lo, hi = int(CX - hw), int(CX + hw)  # the outer ribs: the house's curved edges
        for x, s in ((lo, 3), (lo + 1, 4), (lo + 2, 3), (hi - 2, 3), (hi - 1, 2), (hi, 1)):
            c.put(x, y, "cream", s) if s > 1 else c.put(x, y, "wool", 2)
    for x in range(int(CX - 41), int(CX + 42)):  # a driftwood sill log along the foot
        c.put(x, WALL1 - 2, "cream", 4 if x < CX + 20 else 3)
        c.put(x, WALL1 - 1, "cream", 3 if x < CX + 20 else 2)
        c.put(x, WALL1, "wool", 1)


def eave_shadow(c, mask):
    for x in range(c.w):
        col = np.nonzero(mask[:, x])[0]
        if not len(col):
            continue
        yb = int(col[-1])
        for k, d in ((1, 2), (2, 1), (3, 1)):
            if c.ramp_at(x, yb + k) in ("thatch", "cream", "wool"):
                darken(c, x, yb + k, d)


def windows(c, winter):
    for wx in WIN:
        n = WIN1 - WIN0
        for y in range(WIN0, WIN1 + 1):
            t = (y - WIN0) / n
            hw = 6 * math.sin(math.pi * t) ** 0.8
            for x in range(int(wx - hw - 2), int(wx + hw + 3)):
                dx = abs(x - wx)
                if dx <= hw + 2:
                    c.put(x, y, "cream", 1 if dx > hw + 1 else 4 if x < wx else 3)
                if dx <= hw:
                    g = 1 if y > WIN0 + n * 0.7 else 2
                    dd = (x - wx) + (y - WIN0 - 2) * 0.6
                    if -5.5 <= dd <= -3.5 and y < WIN0 + n * 0.6:
                        g = 3  # one soft highlight stripe, upper left
                    c.put(x, y, "glass", g)
        for y in range(WIN0 + 1, WIN1):  # the mullion cross
            t = (y - WIN0) / n
            if 6 * math.sin(math.pi * t) ** 0.8 > 1:
                c.put(wx, y, "cream", 2)
        ym = WIN0 + n // 2
        t = 0.5
        for x in range(wx - 5, wx + 6):
            c.put(x, ym, "cream", 2)
        c.put(wx, WIN0 - 2, "cream", 4)
        c.rect(wx - 4, WIN1 + 1, wx + 4, WIN1 + 1, "cream", 4)  # the sill
        c.rect(wx - 4, WIN1 + 2, wx + 4, WIN1 + 2, "wool", 2)
        if winter:
            c.rect(wx - 3, WIN1, wx + 3, WIN1, "lawn", 7)
            c.rect(wx - 4, WIN1 + 1, wx + 4, WIN1 + 1, "lawn", 6)
            c.put(wx + 4, WIN1 + 1, "lawn", 4)


def arch_hw(y):
    """Half width of the door opening at row y, or -1 above it."""
    if y >= DCY:
        return DR
    t = (DCY - y) / DHT
    return DR * (1 - t ** 2.2) ** 0.5 if t < 1 else -1


def doorway(c):
    """The dark opening with a soft warm fill low inside."""
    for y in range(DCY - DHT, DBASE + 1):
        hw = arch_hw(y)
        for x in range(int(DCX - hw), int(DCX + hw) + 1):
            if hw < 0:
                continue
            c.put(x, y, "void", 0)
            d = (DBASE - y) / 16.0 + 0.15 * abs(x - DCX) / DR
            if d < 0.45:
                c.put(x, y, "amber", 2)
            elif d < 0.75 and (x + y) % 2 == 0:
                c.put(x, y, "amber", 1)


def door_frame(c, winter):
    """A driftwood frame round the arch, shells set round it, driftwood plank steps below."""
    for y in range(DCY - DHT - 4, DBASE + 1):
        hw = arch_hw(y) if arch_hw(y) >= 0 else None
        t = max(0.0, (DCY - y) / (DHT + 3))
        fhw = (DR + 3) * max(0.0, 1 - t ** 2.2) ** 0.5 if y < DCY else DR + 3
        for x in range(int(DCX - fhw), int(DCX + fhw) + 1):
            if hw is not None and abs(x - DCX) <= hw:
                continue
            dx = abs(x - DCX)
            c.put(x, y, "cream", 1 if dx > fhw - 1 else 4 if x < DCX else 2)
    # shells round the arch: on the frame, every few pixels, pale with a pink one now and then
    for i, a in enumerate(np.linspace(-1.0, 1.0, 9)):
        y = int(round(DCY - (DHT + 1) * (1 - abs(a) ** 1.6)))
        hw = (DR + 1.5) * max(0.0, 1 - (max(0.0, (DCY - y) / (DHT + 3))) ** 2.2) ** 0.5 if y < DCY else DR + 1.5
        x = int(round(DCX + a * hw)) if abs(a) < 1 else int(DCX + (DR + 1.5) * a)
        pink = i in (2, 6)
        body = ("blossom", 1) if pink else ("limewash", 6)
        c.put(x, y, *body)
        c.put(x + 1, y, *(("blossom", 2) if pink else ("limewash", 5)))
        c.put(x, y + 1, *(("blossom", 0) if pink else ("limewash", 4)))
        c.put(x + 1, y + 1, "limewash", 3 if not pink else 2)
    for yy in (DCY + 6, DCY + 12):  # two more shells down each jamb
        for x in (DCX - DR - 2, DCX + DR + 1):
            c.put(x, yy, "limewash", 6)
            c.put(x + 1, yy, "limewash", 4)
            c.put(x, yy + 1, "limewash", 4)
    for k in range(3):  # plank steps down the door column to the bottom edge
        y = DBASE + 1 + k * 2
        c.rect(DCX - 12 + k, y, DCX + 11 - k, y, "cream", 4 if k == 0 else 3)
        c.rect(DCX - 12 + k, y + 1, DCX + 11 - k, y + 1, "wool", 2)
        if winter:
            c.rect(DCX - 10 + k, y, DCX + 8 - k, y, "lawn", 7)


def glass_float(c, winter):
    """The odd thing: a green glass float in a cord net, hung from the crown's left eave."""
    fx, fy = 13, 99
    c.line(fx, 84, fx, fy - 5, "thatch", 2)
    for y in range(fy - 4, fy + 5):
        for x in range(fx - 4, fx + 5):
            d = (x - fx) ** 2 + (y - fy) ** 2
            if d > 18.5:
                continue
            l = -(x - fx) - (y - fy)
            s = 3 if l > 3 else 2 if l > -2 else 1
            c.put(x, y, "sage", s + 1)
    c.put(fx - 2, fy - 2, "sage", 4)
    c.put(fx - 1, fy - 3, "linen", 4)
    for y in range(fy - 4, fy + 5):  # the net: a few cord diagonals
        for x in range(fx - 4, fx + 5):
            if (x - fx) ** 2 + (y - fy) ** 2 <= 18.5 and ((x + y) % 4 == 0 or (x - y) % 4 == 0) and abs(y - fy) > 1:
                c.put(x, y, "thatch", 3)
    c.rect(fx - 1, fy - 5, fx + 1, fy - 5, "thatch", 3)
    if winter:
        c.rect(fx - 2, fy - 5, fx + 1, fy - 5, "lawn", 7)
        c.put(fx - 3, fy - 4, "lawn", 6)


def dune_top(x):
    dx = abs(x - CX)
    y = 122 - 8 * math.sin(math.pi * min(1.0, max(0.0, (dx - 12) / 44)))
    if dx > 50:
        y += (dx - 50) * 0.9
    return y


def dune(c, winter):
    """A low sand dune banked against the walls, ripples, marram tufts and shells."""
    for x in range(c.w):
        yt = int(round(dune_top(x)))
        for y in range(yt, c.h):
            k = y - yt
            s = 4 if k == 0 and x < CX else 3 if k == 0 else 3
            if x > CX + 6 and k > 0:
                s = 2 if k < 3 else 3
            if ((x + 2 * y) % 17 == 0 or (x + 2 * y) % 17 == 1) and k > 1 and y < 126:
                s = 2  # a wind ripple
            if y == c.h - 1:
                s = 2
            c.put(x, y, "dirt", s)
    for tx, ht in ((6, 6), (20, 8), (36, 5), (76, 5), (92, 7), (105, 5)):  # marram tufts
        yb = int(round(dune_top(tx))) + 2
        for i in range(-2, 3):
            hh = ht - abs(i) * 2 + (1 if i == -1 else 0)
            for j in range(max(2, hh)):
                xx = tx + i + int(round(j * 0.3 * i))
                st = 2 if j == 0 else (4 if i <= 0 else 3)
                if j == hh - 1 and i < 0 and not winter:
                    c.put(xx, yb - j, "sage", 3)
                else:
                    c.put(xx, yb - j, "needle", st)
    for sx, sy, pink in ((28, 125, False), (84, 124, True), (12, 124, False)):  # shells
        c.put(sx, sy, *(("blossom", 1) if pink else ("limewash", 6)))
        c.put(sx + 1, sy, *(("blossom", 2) if pink else ("limewash", 5)))
        c.put(sx + 1, sy + 1, "limewash", 3)


def build(winter):
    c = mb.C(W, H, 41)
    m_back = np.zeros((H, W), bool)
    m_main = np.zeros((H, W), bool)
    grass_crown(c, m_back, 80, 4, 56, 20, 0.4, 5, winter, pitch=6, cw=12, ch=10)
    rib_wall(c)
    grass_crown(c, m_main, CX, 15, 76, 44, 0.38, 7, winter)
    eave_shadow(c, m_main)
    thrift(c, winter, ((28, 44), (44, 30), (62, 60), (18, 64), (76, 16), (86, 50)))
    windows(c, winter)
    doorway(c)
    door_frame(c, winter)
    glass_float(c, winter)
    dune(c, winter)
    if winter:
        dome_snow(c, m_main, 15, 8.5, CX)
        dome_snow(c, m_back & ~m_main, 4, 7.0, 80)
    tufts(c, m_main | m_back, ((20, -1), (38, -1), (79, 0), (97, 1)), winter)
    c.outline()
    return c.a.copy()


# ---- door overlays and props --------------------------------------------------------------------

def overlay_shut():
    """A woven reed screen across the arch, a shell toggle at the right."""
    c = mb.C(W, H, 5)
    for y in range(DCY - DHT, DBASE + 1):
        hw = arch_hw(y)
        if hw < 0:
            continue
        for x in range(int(DCX - hw), int(DCX + hw) + 1):
            s = 5 if (x - DCX) % 2 == 0 else 4
            if x > DCX + 4:
                s -= 1
            r = (y - DCY + 40) % 8
            if r == 0:
                s = 2  # a tie row in shadow
            elif r == 1:
                s = 6 if x < DCX + 4 else 5
            if abs(x - DCX) >= hw - 0.5:
                s = 3
            c.put(x, y, "thatch", s)
    c.put(DCX + 6, DCY + 4, "limewash", 6)
    c.put(DCX + 7, DCY + 4, "limewash", 4)
    c.put(DCX + 6, DCY + 5, "limewash", 4)
    return c.a.copy()


def overlay_open():
    """The screen drawn aside: gathered and tied at the left jamb, the dark doorway beside it."""
    c = mb.C(W, H, 6)
    doorway(c)
    for y in range(DCY - DHT + 4, DBASE + 1):
        hw = arch_hw(y)
        if hw < 0:
            continue
        x0 = int(DCX - hw)
        wd = 5 if abs(y - (DCY + 2)) > 2 else 4  # pinched at the tie
        for k in range(wd):
            s = 6 if k == 0 else 5 if (y + k) % 3 else 4
            if k == wd - 1:
                s = 3
            c.put(x0 + k, y, "thatch", s)
    c.rect(DCX - DR, DCY + 2, DCX - DR + 4, DCY + 2, "cream", 2)  # the tie cord
    c.put(DCX - DR + 4, DCY + 3, "cream", 2)
    return c.a.copy()


def props():
    out = np.zeros((32, 56), np.uint8)
    s = mb.C(16, 32, 11)  # driftwood sign with a homeward pin
    s.rect(6, 13, 7, 31, "cream", 3)
    s.rect(6, 13, 6, 31, "cream", 4)
    s.box(1, 2, 13, 13, ("cream", 3), ("wool", 2), ("cream", 4))
    s.disc(7, 6, 2.2, "gold", 3)  # the pin head: a round brass boss
    s.put(6, 5, "gold", 4)
    s.line(7, 8, 7, 11, "silver", 4)
    s.put(8, 9, "blossom", 1)
    s.rect(2, 1, 12, 1, "thatch", 3)  # a cord over the top
    s.outline()
    out[:, 0:16] = s.a
    k = mb.C(16, 32, 13)  # a driftwood stand hung with pins on cords
    k.rect(2, 4, 3, 31, "cream", 3)
    k.rect(2, 4, 2, 31, "cream", 4)
    k.rect(12, 8, 13, 31, "cream", 2)
    k.line(1, 5, 14, 8, "cream", 4)
    k.line(1, 6, 14, 9, "wool", 2)
    for i, hx in enumerate((5, 8, 11)):
        yy = 6 + (hx - 1) * 3 // 13 + 1
        k.line(hx, yy + 1, hx, yy + 5 + i, "thatch", 2)
        k.put(hx, yy + 6 + i, "gold", 3)
        k.put(hx, yy + 7 + i, "silver", 4)
        k.put(hx, yy + 8 + i, "silver", 3)
    k.put(4, 22, "limewash", 6)
    k.put(5, 22, "limewash", 4)
    k.outline()
    out[:, 16:32] = k.a
    b = mb.C(24, 16, 12)  # a woven basket of sea glass and a dish of pins
    for y in range(6, 16):
        for x in range(1, 15):
            v = 4 if ((x // 2) + (y // 2)) % 2 else 3
            if x > 10:
                v -= 1
            b.put(x, y, "thatch", v)
    b.rect(1, 6, 14, 6, "thatch", 5)
    for gx, gy, col in ((3, 4, ("sage", 4)), (6, 3, ("azure", 3)), (9, 4, ("sage", 3)), (11, 5, ("glass", 3)),
                        (5, 5, ("glass", 2))):
        b.rect(gx, gy, gx + 1, gy + 1, *col)
    b.rect(16, 12, 22, 14, "cream", 3)
    b.rect(16, 12, 22, 12, "cream", 4)
    b.rect(16, 14, 22, 14, "wool", 2)
    for x in (17, 19, 21):
        b.put(x, 11, "gold", 3)
        b.put(x, 12, "silver", 4)
    b.outline()
    out[16:32, 32:56] = b.a
    return out


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "beach-elf-house.png"))
    px.write_indexed(wi, os.path.join(HERE, "beach-elf-house-winter.png"))
    px.write_indexed(overlay_shut(), os.path.join(HERE, "beach-elf-house-door-shut.png"))
    px.write_indexed(overlay_open(), os.path.join(HERE, "beach-elf-house-door-open.png"))
    px.write_indexed(props(), os.path.join(HERE, "beach-elf-house-props.png"))
    print("wrote beach-elf-house, -winter, -door-shut, -door-open, -props", sp.shape)
