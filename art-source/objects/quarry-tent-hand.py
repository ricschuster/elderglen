#!/usr/bin/env python3
"""quarry-tent-hand: the review fixes and hand draw round on Marl's quarry tent (note 138, O5,
"Review and hand draw", 2026-12-19), kept as a record.

Runs the frozen shape pass (quarry-tent-shape-pass.py, which gives the shape pass PNGs byte for
byte) with two parts swapped, then places marks by hand from the lists below. The shape pass's
random draws (the wall's stones, the winter lumps) are kept in the same order, so nothing else
moves; no new noise or random numbers here: every tone, puff, lump and mark comes from a rule or
a table.

  blocks   the outline is set by the light: the top and left edges stone 1, the right and
           bottom stone 0 (the outer silhouette stays stone 0); the small block is a low offcut
           at the foot (SMALL), so the dry stone wall shows between the stack and the door
  pick     the head's outline is silver 1 on its lit top and silver 0 underneath, not navy all
           round
  fire     the ring moved right and made smaller (FIRE), so the wall shows between the door and
           the fire; the smoke is a wisp of rounded puffs (PUFFS) that grow and drift up
  winter   the lit plane's snow modelled (a broad shade in the belly, lumps with shaded
           undersides from LUMPS), the roof's silhouette one continuous snow outline (no brown
           and blue dashes) with a rim of shaded snow inside it, lumps on the wall top and the
           ring (WALL_LUMPS)
  marks    light catches on lit edges (CATCH), stitches (STITCHES), soot over the fire (SOOT),
           embers (EMBERS), glints on the pick (GLINTS), crumbs at the foot (CRUMBS)

Run from anywhere:  python3 art-source/objects/quarry-tent-hand.py
The PNGs are the source; this overwrites them with the same bytes each run.
"""
import importlib.util
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("tent_shape", os.path.join(HERE, "quarry-tent-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

px, mb, I, RA = sp.px, sp.mb, sp.I, sp.RA
W, H, FOOT, WT, CX, AP, DK, EL, ER = sp.W, sp.H, sp.FOOT, sp.WT, sp.CX, sp.AP, sp.DK, sp.EL, sp.ER
ST = {v: k[1] for k, v in I.items()}  # palette index to its step

# ---- tables ------------------------------------------------------------------------------------
# blocks: (x0, y0, width, top rows, face rows, chisel marks)
BLOCKS = ((1, 54, 9, 2, 7, ((2, 1), (5, 3), (2, 4))), (2, 48, 7, 2, 4, ((2, 1),)), (11, 59, 4, 1, 2, ((1, 0),)))
# the fire: centre, ring radii
FIRE = (41, 59, 4.8, 2.4)
# smoke puffs, low to high: (x, y, w, h), each lit on its upper left, shaded on its lower right
PUFFS = ((42, 46, 2, 1), (41, 43, 3, 2), (42, 39, 4, 3), (40, 35, 4, 3), (41, 31, 3, 2), (40, 28, 2, 1))
# winter lumps on the lit plane: (x, y, width); a lit top, a shaded underside, its shadow right
LUMPS = ((5, 33, 4), (11, 27, 3), (16, 21, 4), (8, 38, 3), (19, 16, 3), (14, 31, 3))
WALL_LUMPS = ((13, 53, 3), (31, 53, 3), (37, 55, 3), (44, 56, 2))
# marks: (x, y, ramp, step); a mark is placed only on the ramp it names in `ON`
CATCH = ((4, 31, "cream", 4), (9, 26, "cream", 4), (14, 22, "cream", 4), (2, 33, "cream", 4),
         (17, 54, "stone", 4), (31, 54, "stone", 4), (32, 56, "stone", 4), (1, 56, "stone", 4),
         (2, 50, "stone", 4), (12, 59, "stone", 4), (20, 2, "timber", 4), (19, 21, "timber", 4))
STITCHES = ((7, 29), (9, 28), (11, 26), (3, 45), (5, 45), (7, 45))
SOOT = ((38, 44), (42, 48), (43, 44), (39, 47), (44, 47), (41, 49), (37, 49))
EMBERS = ((44, 47, "gold", 4), (38, 46, "amber", 3), (45, 43, "amber", 2), (40, 41, "amber", 2))
GLINTS = ((3, 42), (8, 39), (18, 42))  # the point, the lit top, the chisel
CRUMBS = ((17, 62, "stone", 3), (19, 62, "stone", 4), (33, 62, "stone", 3), (31, 62, "stone", 3))
ON = {"cream": ("cream",), "stone": ("stone",), "timber": ("timber",), "gold": ("cream", "amber", "gold"),
      "amber": ("cream", "amber", "gold", "wool")}


def L(s):
    return I[("lawn", s)]


# ---- blocks and pick: the outline by the light -------------------------------------------------
def block(c, x0, y0, w, top, h, marks=()):
    for y in range(y0, y0 + top):
        for x in range(x0, x0 + w):
            c.put(x, y, "stone", 3 if y == y0 else 4)
    for y in range(y0 + top, y0 + top + h):
        for x in range(x0, x0 + w):
            c.put(x, y, "stone", 3 if x == x0 else (1 if x == x0 + w - 1 else 2))
    for (dx, dy) in marks:
        c.put(x0 + dx, y0 + top + dy, "stone", 1)
        if dy + 1 < h:
            c.put(x0 + dx + 1, y0 + top + dy + 1, "stone", 1)
    edge = lambda x: 0 if x <= 0 else 1  # the picture's edge stays the dark silhouette
    for x in range(x0 - 1, x0 + w + 1):
        c.put(x, y0 - 1, "stone", edge(x) if x < x0 + w else 0)  # the top: lit side, stone 1
        c.put(x, y0 + top + h, "stone", 0)
    for y in range(y0, y0 + top + h):
        c.put(x0 - 1, y, "stone", edge(x0 - 1))
        c.put(x0 + w, y, "stone", 0)
    return (x0, y0, w)


def blocks_and_pick(c):
    tops = [block(c, *b[:5], marks=b[5]) for b in BLOCKS]
    fx, fy, tx, ty = 15, 62, 10, 41  # the pick, as the shape pass
    n = fy - ty
    for k in range(0, n + 1):
        x = round(fx + (tx - fx) * k / n)
        y = fy - k
        c.put(x, y, "timber", 4 if n - 8 < k < n - 2 else 3)
        c.put(x + 1, y, "timber", 2)
        if RA[c.a[y, x + 2]] in ("cream", ""):
            c.put(x + 2, y, "timber", 0)
        if RA[c.a[y, x - 1]] in ("cream", ""):
            c.put(x - 1, y, "timber", 1)
    yt = ty - 3
    c.put(tx, yt, "timber", 3)
    c.put(tx + 1, yt, "timber", 2)
    c.put(tx, yt - 1, "timber", 0)
    c.put(tx + 1, yt - 1, "timber", 0)
    head = []
    for x in range(3, 19):
        yc = ty - 2 + int(round(0.05 * (x - tx - 0.5) ** 2))
        thick = 3 if tx - 1 <= x <= tx + 2 else (1 if x <= 4 else 2)
        for k in range(thick):
            s = 5 if k == 0 and x < tx + 4 else (4 if k == 0 else (1 if k == thick - 1 else 3))
            head.append((x, yc + k, s))
    for x, y, s in head:
        c.put(x, y, "silver", s)
    c.put(tx, ty - 1, "silver", 2)
    c.put(tx + 1, ty - 1, "silver", 1)
    hs = {(x, y) for x, y, _ in head}
    for x, y, _ in head:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in hs and RA[c.a[y + dy, x + dx]] != "timber":
                c.put(x + dx, y + dy, "silver", 1 if dy < 0 else 0)  # lit top silver 1, under silver 0
    tops.append((4, ty - 2, 5))
    tops.append((tx + 3, ty - 1, 4))
    return tops


# ---- the fire: moved right, a wisp of smoke ----------------------------------------------------
def fire(c):
    cx, cy, rx, ry = FIRE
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
                    c.put(xx + dx, yy + dy, "stone", 1 if dy < 0 or dx < 0 else 0)
        return (x, y, w)

    tops = []
    for x, y in ring:
        if y <= cy:
            tops.append(stone(x, y, 3, 2, 2))
    for y in range(cy - 2, cy + 2):
        for x in range(cx - 4, cx + 5):
            if ((x - cx) / 4.2) ** 2 + ((y - cy + 0.3) / 1.9) ** 2 <= 1:
                c.put(x, y, "wool", 1 if (x + y) % 3 else 2)
    c.line(cx - 3, cy + 1, cx + 3, cy - 2, "bark", 3)
    c.line(cx - 3, cy + 2, cx + 3, cy - 1, "bark", 1)
    c.line(cx - 3, cy - 2, cx + 3, cy + 1, "bark", 2)
    for tx, th, lean in ((cx, 10, 0.25), (cx - 2, 6, 0.15), (cx + 2, 5, 0.35)):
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
    for (x0, y0, w, h) in PUFFS:  # rounded puffs: lit upper left, shaded lower right
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                corner = w > 2 and h > 1 and (x, y) in ((x0, y0), (x0 + w - 1, y0), (x0 + w - 1, y0 + h - 1))
                if corner:
                    continue
                s = 4
                if y == y0 or x == x0:
                    s = 5
                if y == y0 + h - 1 and x > x0 and h > 1:
                    s = 3
                c.put(x, y, "wool", s)
    for x, y in ring:
        if y > cy:
            tops.append(stone(x, y, 4, 3, 3))
    return tops


# ---- marks -------------------------------------------------------------------------------------
def marks(c):
    a = c.a

    def on(x, y, ramp):
        return 0 <= x < W and 0 <= y < H and RA[a[y, x]] in ON[ramp]

    for x, y, r, s in CATCH:  # light catches, only on a lit pixel of the same ramp
        if on(x, y, r) and ST[a[y, x]] >= 2:
            c.put(x, y, r, s)
    for x, y in STITCHES:
        if on(x, y, "cream") and ST[a[y, x]] >= 3:
            c.put(x, y, "cream", 2)
    for x, y in SOOT:  # soot from the fire on the gable
        if on(x, y, "cream") and ST[a[y, x]] >= 2:
            c.put(x, y, "cream", 1)
    for x, y, r, s in EMBERS:
        if on(x, y, r):
            c.put(x, y, r, s)
    for x, y in GLINTS:
        if RA[a[y, x]] == "silver" and ST[a[y, x]] >= 4:
            c.put(x, y, "limewash", 6)  # a near white glint on the iron
    for x, y, r, s in CRUMBS:
        if on(x, y, r):
            c.put(x, y, r, s)


# ---- build -------------------------------------------------------------------------------------
sp.blocks_and_pick, sp.fire = blocks_and_pick, fire
_orig_build = sp.build


def build():
    c, m = _orig_build()
    marks(c)
    return c, m


sp.build = build
_orig_winter = sp.make_winter


def make_winter():
    out = _orig_winter()
    _, m = build()
    # the lit plane: a broad shade in the belly, lit at the ridge and the crest
    for y, x in zip(*np.nonzero(m["left"])):
        if RA[out[y, x]] != "lawn" or ST[out[y, x]] < 6:
            continue  # the shape pass's steps, lips and lumps stay
        t = sp.t_of(x)
        v = min(1.0, max(0.0, (sp.front(x) - y) / DK))
        belly = math.exp(-(((t - 0.45) / 0.2) ** 2)) * math.sin(math.pi * v) ** 1.2
        if belly > 0.7:  # home-winter's lawn steps 4 to 7 are near white: the shade is 3 and 4
            out[y, x] = L(3)
        elif belly > 0.45:
            out[y, x] = L(4)
        elif belly > 0.25:
            out[y, x] = L(5)
    for x0, y0, w in LUMPS:  # lumps: a lit top, a shaded underside and a shadow to the right
        for x in range(x0, x0 + w):
            if RA[out[y0, x]] == "lawn":
                out[y0, x] = L(7)
            if RA[out[y0 + 1, x]] == "lawn":
                out[y0 + 1, x] = L(1 if x > x0 else 2)
        if RA[out[y0 - 1, x0 + 1]] == "lawn":
            out[y0 - 1, x0 + 1] = L(7)
        if RA[out[y0 + 1, x0 + w]] == "lawn":
            out[y0 + 1, x0 + w] = L(1)
    for x0, y0, w in WALL_LUMPS:  # lumps on the wall top and the ring
        for x in range(x0, x0 + w):
            if RA[out[y0, x]] in ("stone", "lawn") and out[y0, x] != I[("stone", 0)]:
                out[y0, x] = L(7 if x < x0 + w - 1 else 5)
                if RA[out[y0 + 1, x]] == "stone":
                    out[y0 + 1, x] = L(3)
    # the roof's silhouette: one snow outline, no brown and blue dashes; the old outline's
    # pixels left inside the drift take the snow round them
    for y in range(0, WT):
        for x in range(W):
            if out[y, x] == I[("cream", 0)] and y < sp.front(x) - 1:
                nb = [out[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < W]
                if all(v != 0 for v in nb):
                    out[y, x] = L(6 if x < CX else 3)
    for y in range(0, WT):
        for x in range(W):
            if out[y, x] != I[("cream", 0)]:
                continue
            nb = [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
            edge = any(not (0 <= xx < W and 0 <= yy < H) or out[yy, xx] == 0 for xx, yy in nb)
            snow = any(0 <= xx < W and 0 <= yy < H and RA[out[yy, xx]] == "lawn" and ST[out[yy, xx]] > 0
                       for xx, yy in nb)
            if edge and snow:
                out[y, x] = L(0)
    # a rim of shaded snow inside the outline, so the roof reads against the snow ground at 1x
    rim = []
    for y in range(0, WT):
        for x in range(W):
            if RA[out[y, x]] != "lawn" or ST[out[y, x]] == 0:
                continue
            if any(0 <= x + dx < W and out[y + dy, x + dx] == L(0) for dx, dy in ((1, 0), (-1, 0), (0, -1))):
                rim.append((y, x))
    for y, x in rim:
        out[y, x] = L(1 if x > CX else 2)
    return out


sp.make_winter = make_winter

if __name__ == "__main__":
    c, _ = build()
    px.write_indexed(c.a, os.path.join(HERE, "quarry-tent.png"))
    px.write_indexed(make_winter(), os.path.join(HERE, "quarry-tent-winter.png"))
    print("wrote quarry-tent and quarry-tent-winter (review and hand draw)", c.a.shape)
