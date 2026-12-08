"""IR7: the 43 artisan icons redrawn by the icon drawing rules (note 115).

- Artisan goods (11) and green tea: each its own silhouette. Maps in `maps_artisan.py`; the round
  bodies (mead jug, oil cruet) on the IR5 shape kit (`draw_goods.draw_shapes`); the cheese wheel
  from its geometry here.
- Dried goods (22): since IR7b one shared form, a small heap of big dried pieces seen a little
  from above, no twine: three big rings or halves (one core, stone, segment or seed detail on the
  front one), three melon wedges, a mound of shrivelled berries or rose hips, three pepper pods
  fanned from their caps, or dried caps in their own shape with one gill side up. Drawn on the
  shape kit, back pieces a step darker, coloured per fruit from `DRIED`.
- Dyes (9): one shared form, a squat inkwell bottle of dye with a cork, a drip down its side and
  a small puddle at its foot, coloured from `DYES`.

Writes art-source/icons-artisan/icon-*.png only with --write; the old `artisan-seed.py` stays
frozen and is never run.

    python3 art-source/icons-artisan/redraw/draw_artisan.py [--write]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish-goods", "redraw"))
sys.path.insert(0, HERE)
import draw_goods as dg  # noqa: E402
import maps_artisan as M  # noqa: E402
from draw_goods import I, px  # noqa: E402


def amap(rows, leg, a=None):
    """Paint a role map over `a` (a new clear icon if None); '.' keeps what is under it."""
    a = np.zeros((16, 16), np.uint8) if a is None else a
    assert len(rows) == 16
    for y, row in enumerate(rows):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = I(*leg[ch])
    return a


def stamp(a, x0, y0, rows, leg):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = x0 + i, y0 + j
            if ch != "." and 0 <= x < 16 and 0 <= y < 16:
                a[y, x] = 0 if leg[ch] is None else I(*leg[ch])
    return a


def ell(cx, cy, rx, ry, ang=0.0):
    return ("ell", cx, cy, rx, ry, ang)


def dots(a, pts):
    for x, y, c in pts:
        a[y, x] = 0 if c is None else I(*c)
    return a


# ---- goods drawn on the shape kit ----

def mead():
    """A squat stoneware jug: amber glaze over the shoulder, cream below, cork, loop handle, a
    gold drip of mead from the lip."""
    amb = ("amber", 0, 1, 2, 3, 4)
    a = dg.draw_shapes(dict(parts=[
        dict(shape=("tube", [(9.0, 5.0, 1.1), (13.0, 6.2, 1.1), (13.0, 9.8, 1.1), (10.5, 11.5, 1.1)]), ramp=amb),
        dict(shape=ell(7.0, 10.8, 5.8, 4.7), ramp=("cream", 1, 2, 3, 4, 4), clip=(0, 9.2, 16, 16)),
        dict(shape=ell(7.0, 10.8, 5.8, 4.7), ramp=amb, clip=(0, 0, 16, 9.2), seam=False),
        dict(shape=("poly", [(4.6, 3.0), (9.4, 3.0), (9.6, 7.0), (4.4, 7.0)]), ramp=amb),
        dict(shape=ell(7.0, 3.0, 3.0, 1.2), ramp=amb),
        dict(shape=("poly", [(5.5, 0.0), (8.5, 0.0), (8.5, 2.6), (5.5, 2.6)]), ramp=("bark", 1, 2, 3, 4, 5)),
    ]))
    # glaze edge: a dripping lower line of amber over the cream
    return dots(a, [(4, 9, ("amber", 2)), (4, 10, ("amber", 1)), (8, 9, ("amber", 2)), (8, 10, ("amber", 1)),
                    (3, 7, ("cream", 4)), (3, 8, ("amber", 4)),
                    (9, 3, ("gold", 4)), (10, 4, ("gold", 3)), (10, 5, ("gold", 3)), (10, 6, ("gold", 4))])


def oil():
    """A slim oil cruet: a pear body of golden green oil, a long neck, a pouring lip and a glass
    handle; a near white glint on the lit side."""
    oilr = ("meadow", 0, 3, 4, 5, 7)
    a = dg.draw_shapes(dict(parts=[
        dict(shape=("tube", [(8.2, 4.5, 0.95), (11.6, 5.5, 0.95), (11.8, 8.8, 0.95), (10.4, 10.6, 0.95)]),
             ramp=("glass", 0, 1, 2, 3, 3)),
        dict(shape=ell(7.0, 11.4, 5.0, 4.3), ramp=oilr),
        dict(shape=("tube", [(7.0, 8.0, 1.5), (7.0, 3.0, 1.05)]), ramp=oilr),
        dict(shape=("poly", [(4.6, 0.8), (8.6, 0.8), (8.6, 2.6), (5.6, 2.6)]), ramp=oilr),
    ]))
    return dots(a, [(4, 9, ("cream", 4)), (3, 10, ("meadow", 7)), (6, 4, ("meadow", 7)), (6, 5, ("meadow", 6))])


def cheese():
    """A cheese wheel seen from above with a wedge cut from its front right: amber rind on the
    top and side, the pale paste with holes on the two cut faces."""
    cx, cy, rx, ry, H = 7.5, 6.2, 6.8, 3.4, 5.0
    t1, t2 = math.radians(8), math.radians(72)  # the cut spans these angles (y down)
    a = np.zeros((16, 16), np.uint8)
    role = np.zeros((16, 16), int)  # 1 top, 2 side, 3 back cut face, 4 left cut face

    def in_cut(dx, dy):
        th = math.atan2(dy / ry * rx, dx)
        return t1 <= th <= t2

    for y in range(16):
        for x in range(16):
            px_, py_ = x + 0.5, y + 0.5
            dx, dy = px_ - cx, py_ - cy
            if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1 and not in_cut(dx, dy):
                role[y, x] = 1
                continue
            for h in np.linspace(0, H, 21):
                ddy = py_ - h - cy
                if (dx / rx) ** 2 + (ddy / ry) ** 2 <= 1 and not in_cut(dx, ddy) and ddy > -0.2:
                    role[y, x] = 2
                    break
    # the cut faces: vertical planes from the centre out along t1 (seen through the notch) and t2
    for k, t in ((3, t1), (4, t2)):
        for r in np.linspace(0, 1, 40):
            for h in np.linspace(0, H, 30):
                x = int(cx + r * rx * math.cos(t))
                y = int(cy + r * ry * math.sin(t) + h)
                if 0 <= x < 16 and 0 <= y < 16 and role[y, x] in (0, 2, 3):
                    role[y, x] = k
    lit = {1: [("gold", 4), ("gold", 3), ("gold", 3), ("gold", 2)],
           2: [("amber", 3), ("amber", 2), ("amber", 2), ("amber", 1)],
           3: [("bloom", 2), ("gold", 4), ("gold", 4), ("gold", 3)],
           4: [("gold", 3), ("gold", 3), ("gold", 2), ("gold", 2)]}
    for y in range(16):
        for x in range(16):
            k = role[y, x]
            if k:
                s = (x / 15 + y / 15) / 2
                a[y, x] = I(*lit[k][min(3, int(s * 4.2))])
    # outline: silhouette in amber 0; a dark seam where the top meets the side and the cut faces
    out = a.copy()
    for y in range(16):
        for x in range(16):
            k = role[y, x]
            if not k:
                continue
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + ddx, y + ddy
                if not (0 <= xx < 16 and 0 <= yy < 16) or role[yy, xx] == 0:
                    out[y, x] = I("amber", 0)
                    break
                if k == 2 and role[yy, xx] == 1 and ddy == -1:
                    out[y, x] = I("amber", 1)
    # holes on the cut faces
    for x, y in ((11, 9), (13, 10), (9, 11), (12, 12), (8, 8)):
        if role[y, x] in (3, 4) and out[y, x] != I("amber", 0):
            out[y, x] = I("gold", 1)
    return out


# ---- dried goods: a small heap of big dried pieces (IR7b) ----

# name: (kind, skin ramp, (outline, shadow, mid, light, shine) steps, flesh (ramp, light, dark),
#        detail (ramp, step) or None). Kind picks the piece and the one detail on the front piece.
DRIED = {
    "apple": ("core", "fruit", (0, 1, 2, 3, 4), ("cream", 4, 3), ("bark", 2)),
    "apricot": ("pit", "amber", (0, 1, 2, 3, 4), ("amber", 4, 3), ("bark", 3)),
    "orange": ("segments", "wall", (0, 1, 2, 3, 4), ("wall", 4, 4), None),
    "peach": ("pit", "skin", (1, 2, 3, 4, 5), ("gold", 4, 3), ("fruit", 1)),
    "melon": ("wedge", "crop", (0, 1, 2, 3, 4), ("wall", 4, 3), ("bark", 1)),
    "tomato": ("seeds", "fruit", (0, 1, 2, 3, 4), ("fruit", 3, 2), ("gold", 4)),
    "crab-apple": ("core", "gold", (0, 1, 2, 3, 4), ("cream", 4, 3), ("amber", 1)),
    "pomegranate": ("seeds", "cloth", (0, 1, 2, 3, 4), ("linen", 3, 2), ("cloth", 2)),
    "wild-plum": ("pit", "root", (0, 1, 2, 3, 4), ("gold", 3, 2), ("bark", 3)),
    "cherry": ("berry", "fruit", (0, 1, 2, 3, 4), None, ("crop", 3)),
    "cranberry": ("berry", "cloth", (0, 1, 2, 3, 4), None, None),
    "grape": ("raisin", "root", (0, 1, 2, 3, 4), None, None),
    "bramble-berry": ("drupe", "paint", (0, 1, 2, 3, 5), None, None),
    "spice-berry": ("berry", "fruit", (0, 2, 3, 4, 4), None, ("crop", 4)),
    "salmonberry": ("drupe", "amber", (0, 2, 3, 4, 4), None, None),
    "rose-hip": ("hip", "wall", (0, 1, 2, 3, 4), None, ("bark", 1)),
    "hot-pepper": ("pod", "fruit", (0, 1, 2, 3, 4), None, ("crop", 3)),
    "cave-mushroom": ("dome", "shoal", (0, 1, 2, 3, 4), ("cream", 4, 3), None),
    "chanterelle": ("funnel", "amber", (0, 2, 3, 4, 4), ("gold", 4, 3), None),
    "field-mushroom": ("dome", "cream", (0, 1, 2, 3, 4), ("linen", 3, 2), None),
    "morel": ("tall", "bark", (0, 2, 3, 4, 5), ("cream", 4, 3), None),
    "snowcap": ("dome", "silver", (0, 1, 2, 3, 4), ("cream", 3, 2), ("cream", 4)),
}
GILL = {"field-mushroom": ("bark", 3)}  # gill colour where the flesh step does not read
FRUIT = ("core", "pit", "segments", "seeds")
BERRY = ("berry", "raisin", "drupe")
# the three big pieces, back left, back right, front (centres)
TRIO = ((4.9, 6.6), (11.1, 6.4), (8.0, 10.6))
# a mound of berries, back row first
MOUND = ((6.0, 6.6), (10.4, 6.8), (3.4, 9.8), (8.2, 9.4), (12.7, 10.0), (5.7, 12.6), (10.5, 12.7))


def ramp(name, st, back=False):
    """A ramp tuple for the shape kit; back pieces sit a step darker (the outline stays)."""
    o, d, m, li, sh = st
    if back:
        d, m, li, sh = max(o, d - 1), d, m, li
    return (name, o, d, m, li, sh)


def flesh_ramp(fl, back=False):
    r, li, dk = fl
    lo = max(0, dk - 1)
    if back:
        li, dk = dk, lo
    return (r, max(0, lo - 1), lo, dk, li, li)


def dried(name):
    kind, rn, st, fl, det = DRIED[name]
    parts, marks = [], []
    if kind in FRUIT:
        # two darker slices peek out behind at the top left and right, then one big round slice
        for cx, cy, tilt in ((5.2, 5.6, -8), (10.8, 5.4, 8)):
            parts.append(dict(shape=ell(cx, cy + 0.8, 4.3, 3.0, tilt), ramp=ramp(rn, st, True)))
            parts.append(dict(shape=ell(cx, cy, 4.3, 3.0, tilt), ramp=ramp(rn, st, True), seam=False))
            parts.append(dict(shape=ell(cx, cy - 0.2, 3.0, 1.8, tilt), ramp=flesh_ramp(fl, True), outline=False,
                              bands=(2, -0.5, -2)))
        fx, fy = 8.0, 9.6
        parts.append(dict(shape=ell(fx, fy + 1.1, 5.4, 4.2), ramp=ramp(rn, st, True)))
        parts.append(dict(shape=ell(fx, fy, 5.4, 4.2), ramp=ramp(rn, st), seam=False))
        parts.append(dict(shape=ell(fx - 0.1, fy - 0.1, 3.9, 2.9), ramp=flesh_ramp(fl), outline=False,
                          bands=(2, -0.5, -2)))
        x, y = 7, 9  # the centre pixel pair is (7, 9) and (8, 9)
        if kind == "core":  # a dark core hole with four pips round it
            marks += [(x, y, ("bark", 1)), (x + 1, y, ("bark", 1)), (x, y - 1, det), (x + 1, y - 1, det),
                      (x - 1, y, det), (x + 2, y, det), (x, y + 1, det), (x + 1, y + 1, det)]
        elif kind == "pit":  # the stone in its hollow, lit top left
            marks += [(x - 1, y - 1, (det[0], det[1] + 2)), (x, y - 1, (det[0], det[1] + 1)),
                      (x + 1, y - 1, (det[0], det[1] + 1)), (x - 1, y, (det[0], det[1] + 1)), (x, y, det),
                      (x + 1, y, det), (x + 2, y, det), (x, y + 1, det), (x + 1, y + 1, det)]
        elif kind == "segments":  # white segment lines from the pith
            wl = ("cream", 4)
            marks += [(x, y, wl), (x + 1, y, wl), (x - 1, y, wl), (x - 2, y, wl), (x + 2, y, wl), (x + 3, y, wl),
                      (x, y - 1, wl), (x + 1, y + 1, wl), (x, y - 2, wl), (x + 1, y + 2, wl),
                      (x - 2, y - 2, wl), (x - 1, y - 1, wl), (x + 2, y + 1, wl), (x + 3, y + 2, wl),
                      (x + 2, y - 1, wl), (x + 3, y - 2, wl), (x - 1, y + 1, wl), (x - 2, y + 2, wl)]
        else:  # seeds in a ring round the middle
            marks += [(x, y - 2, det), (x + 2, y - 1, det), (x + 3, y + 1, det), (x + 1, y + 2, det),
                      (x - 1, y + 2, det), (x - 2, y + 0, det), (x - 1, y - 2, det), (x + 1, y, det)]
        marks += [(3, 5, (rn, st[1])), (12, 4, (rn, st[1]))]  # a wrinkle on each back slice
    elif kind == "wedge":
        # three thick wedges fanned and leaning: the curved green rind below, the orange flesh up
        # to the cut edge with a seed row
        def half(cx, cy, r, a0):
            ts = [math.radians(a0 + 180 * i / 16) for i in range(17)]
            return ("poly", [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in ts])
        for k, (cx, cy, a0) in enumerate(((5.0, 6.2, 28), (11.0, 6.2, -28), (8.0, 7.6, 0))):
            back = k < 2
            parts.append(dict(shape=half(cx, cy, 5.0, a0), ramp=ramp(rn, st, back)))
            nx, ny = -math.sin(math.radians(a0)), math.cos(math.radians(a0))  # keep the cut edge as a seam
            parts.append(dict(shape=half(cx + 0.8 * nx, cy + 0.8 * ny, 3.4, a0), ramp=flesh_ramp(fl, back), outline=False,
                              bands=(2, -0.5, -2)))
            marks += [(int(cx + 1.9 * math.cos(math.radians(a0 + a))), int(cy + 1.9 * math.sin(math.radians(a0 + a))),
                       det) for a in (55, 90, 125)]
    elif kind in BERRY or kind == "hip":
        pts = MOUND if kind != "hip" else ((5.2, 6.8), (10.6, 6.6), (3.6, 11.0), (8.0, 10.4), (12.4, 11.2))
        for k, (cx, cy) in enumerate(pts):
            back = cy < 8
            r = ramp(rn, st, back)
            if kind == "hip":
                parts.append(dict(shape=ell(cx, cy, 2.6, 3.4, 25 if cx > 8 else -25), ramp=r))
            else:
                parts.append(dict(shape=ell(cx, cy, 2.6, 2.4), ramp=r))
            x, y = int(cx), int(cy)
            dk = (rn, st[1])
            if kind == "hip":  # the dark calyx tip on top
                marks += [(x, y - 3, det), (x - 1 if cx < 8 else x + 1, y - 3, det)]
            elif kind == "raisin":  # deep wrinkles
                marks += [(x, y, dk), (x + 1, y + 1, dk), (x - 1, y + 1, dk)]
            elif kind == "drupe":  # drupelets: a dark cross of seams
                marks += [(x, y, dk), (x + 1, y + 1, dk), (x - 1, y - 1, (rn, st[4]))]
            else:  # one wrinkle and a shine dot
                marks += [(x, y + 1, dk), (x + 1, y, dk), (x - 1, y - 1, (rn, st[4]))]
        if kind == "berry" and det:
            if det == ("crop", 3):  # cherry stalks from the two back berries
                marks += [(6, 3, det), (6, 4, det), (7, 2, det), (10, 4, det), (9, 3, det), (8, 2, det)]
            else:  # a green calyx speck on each front berry
                marks += [(int(cx), int(cy) - 1, det) for cx, cy in MOUND[5:]]
    elif kind == "pod":  # three wrinkled pods fanned from their green caps at the bottom left
        sk = ramp(rn, st)
        for k, (tx, ty) in enumerate(((5.2, 2.6), (13.2, 4.0), (14.4, 11.4))):
            r = sk if k != 1 else ramp(rn, st, True)
            bx, by = 3.4 + (tx - 3.4) * 0.2, 12.4 + (ty - 12.4) * 0.2
            parts.append(dict(shape=("tube", [(bx, by, 2.4), ((bx + tx) / 2 + 0.5, (by + ty) / 2 + 0.3, 2.2),
                                              (tx, ty, 0.8)]), ramp=r))
            marks += [(int((bx + tx) / 2), int((by + ty) / 2), (rn, st[1]))]
        for cx, cy in ((3.2, 10.6), (4.8, 11.6), (3.4, 13.0)):
            parts.append(dict(shape=ell(cx, cy, 1.7, 1.5), ramp=("crop", 0, 1, 2, 3, 4)))
        marks += [(1, 14, ("crop", 2)), (1, 15, ("crop", 2))]
    else:  # mushrooms: whole dried caps in their own shape, the gill side up on the back right one
        sk = ramp(rn, st)
        fr = flesh_ramp(fl)
        gill = (fl[0], fl[2] - 1)
        if kind == "tall":  # morels: tall honeycomb caps on short pale stems
            for k, (cx, cy) in enumerate(((4.6, 7.4), (11.0, 7.0), (7.8, 10.6))):
                parts.append(dict(shape=("tube", [(cx, cy + 3.0, 1.2), (cx, cy + 4.6, 1.1)]), ramp=fr))
                parts.append(dict(shape=ell(cx, cy, 2.7, 3.8), ramp=ramp(rn, st, k < 2)))
                x, y = int(cx), int(cy)
                rg, pt = (rn, st[4]), (rn, st[0])
                marks += [(x - 1, y - 2, pt), (x + 1, y - 2, pt), (x, y - 1, rg), (x - 1, y, pt), (x + 1, y, pt),
                          (x, y + 1, rg), (x - 1, y + 2, pt), (x + 1, y + 2, pt), (x, y - 3, rg)]
        elif kind == "funnel":
            # back right: a cap lying gill side up (pale disc, dark gill lines, the stem stub)
            parts.append(dict(shape=ell(11.0, 6.8, 4.1, 3.0), ramp=ramp(rn, st, True)))
            parts.append(dict(shape=ell(11.0, 6.6, 3.0, 2.0), ramp=fr, bands=(2, 0.1, -2)))
            for x, y in ((9, 5), (10, 5), (12, 5), (13, 5), (9, 7), (10, 7), (12, 7), (13, 7), (9, 6), (13, 6)):
                marks.append((x, y, gill))
            marks += [(11, 6, ("bark", 2)), (11, 5, gill), (11, 7, gill)]
            for k, (cx, cy) in enumerate(((4.8, 8.2), (8.6, 11.0))):  # chanterelle: wavy funnel caps
                parts.append(dict(shape=("poly", [(cx - 4.0, cy - 1.6), (cx + 4.0, cy - 1.6), (cx + 1.2, cy + 4.0),
                                                  (cx - 1.2, cy + 4.0)]), ramp=ramp(rn, st, k == 0)))
                parts.append(dict(shape=ell(cx, cy - 1.6, 4.0, 1.7), ramp=ramp(rn, st, k == 0)))
                marks += [(int(cx) - 1, int(cy) + 1, (rn, st[1])), (int(cx) + 1, int(cy) + 2, (rn, st[1]))]
        else:
            # a heap of whole dried caps, touching: one tipped on the right to show its gills, a domed
            # cap on its stem at the back left and one in front
            gl = GILL.get(name, gill)
            parts.append(dict(shape=ell(11.2, 8.2, 3.5, 3.7, 25), ramp=ramp(rn, st, True)))
            parts.append(dict(shape=ell(11.4, 8.4, 2.5, 2.7, 25), ramp=fr, bands=(2, 0.1, -2)))
            for x, y in ((10, 7), (12, 7), (10, 9), (12, 9), (11, 6), (11, 10), (13, 8), (9, 8)):
                marks.append((x, y, gl))
            marks += [(11, 8, ("bark", 2)), (12, 8, ("bark", 2))]
            for k, (cx, cy, rx, ry) in enumerate(((5.0, 6.6, 3.7, 3.2), (7.6, 10.4, 4.4, 3.5))):
                parts.append(dict(shape=("tube", [(cx + 0.3, cy + 0.8, 1.5), (cx + 0.5, cy + 3.4, 1.4)]),
                                  ramp=flesh_ramp(fl, k == 0)))
                parts.append(dict(shape=ell(cx, cy + 0.9, rx, ry + 0.9), ramp=ramp(rn, st, k == 0),
                                  clip=(0, 0, 16, cy + 1.5)))
                x, y = int(cx), int(cy)
                marks += [(x - 1, y - 1, (rn, st[4]))]
                if det:  # snowcap: a cap of snow white flecks
                    marks += [(x - 2, y, det), (x, y - 2, det), (x + 1, y - 1, det), (x - 1, y - 2, det), (x + 2, y, det)]
    a = dg.draw_shapes(dict(parts=parts))
    for x, y, c in marks:
        if 0 <= x < 16 and 0 <= y < 16 and a[y, x]:
            a[y, x] = I(*c)
    return a


# ---- dyes: a squat inkwell bottle of dye ----

DYES = {  # name: (ramp, outline, shadow, mid, light, shine) as (ramp, step) pairs
    "blue": [("azure", 0), ("azure", 2), ("azure", 3), ("azure", 4), ("cream", 4)],
    "indigo": [("azure", 0), ("azure", 1), ("azure", 1), ("azure", 2), ("azure", 3)],
    "green": [("crop", 0), ("crop", 2), ("crop", 3), ("crop", 4), ("crop", 5)],
    "orange": [("wall", 0), ("wall", 2), ("wall", 3), ("wall", 4), ("wall", 5)],
    "pink": [("root", 1), ("root", 3), ("root", 4), ("root", 5), ("linen", 3)],
    "purple": [("root", 0), ("root", 1), ("root", 2), ("root", 3), ("root", 4)],
    "red": [("cloth", 0), ("cloth", 1), ("cloth", 2), ("cloth", 3), ("cloth", 4)],
    "violet": [("limewash", 0), ("limewash", 1), ("limewash", 2), ("linen", 1), ("linen", 2)],
    "yellow": [("gold", 0), ("gold", 2), ("gold", 3), ("bloom", 2), ("gold", 4)],
}
INKWELL = [
    "................",
    "......kkkk......",
    "......kmlk......",
    "......kdmk......",
    ".....OLSMO......",
    "....OLSLMDO.....",
    "...OLSLLMMDO....",
    "..OLSLLLMMMDO...",
    ".OLSLLLLMMMMDO..",
    ".OLSLLLMMMMDDO..",
    ".OLLLLMMMMMDDO..",
    ".OLLLMMMMMDDDO..",
    ".OMLMMMMMDDDDO..",
    ".OMMMMMMDDDDDO..",
    "..OOOOOOOOOOOOO.",
    "...........OOO..",
]


def dye(name):
    o, d, m, li, sh = DYES[name]
    leg = {"O": o, "D": d, "M": m, "L": li, "S": sh,
           "k": ("bark", 1), "m": ("bark", 3), "l": ("bark", 5), "d": ("bark", 2)}
    a = amap(INKWELL, leg)
    # a drip running from the lip down the right side, and the puddle it made at the foot
    for x, y, c in ((10, 4, m), (11, 5, li), (12, 6, m), (13, 7, m), (14, 8, o), (14, 9, li),
                    (14, 10, m), (14, 11, m), (14, 12, o), (12, 15, m), (13, 15, li), (11, 15, d),
                    (14, 13, li), (15, 14, o), (14, 14, m)):
        a[y, x] = I(*c)
    a[4, 9] = I(*o)
    a[5, 10] = I(*o)
    return dots(a, [(3, 8, ("cream", 4)), (3, 9, sh)])


# ---- build ----

def goods():
    juice = amap(M.JUICE, M.JUICE_LEG)
    stamp(juice, 10, 0, M.WHEEL, M.WHEEL_LEG)
    return {
        "icon-artisan-beer": amap(M.BEER, M.BEER_LEG),
        "icon-artisan-cheese": cheese(),
        "icon-artisan-cloth": amap(M.CLOTH, M.CLOTH_LEG),
        "icon-artisan-honey": amap(M.HONEY, M.HONEY_LEG),
        "icon-artisan-jam": amap(M.JAM, M.JAM_LEG),
        "icon-artisan-juice": juice,
        "icon-artisan-mayonnaise": amap(M.MAYO, M.MAYO_LEG),
        "icon-artisan-mead": mead(),
        "icon-artisan-oil": oil(),
        "icon-artisan-pickles": amap(M.PICKLES, M.PICKLES_LEG),
        "icon-artisan-wine": amap(M.WINE, M.WINE_LEG),
        "icon-good-green-tea": amap(M.TEA, M.TEA_LEG),
    }


def build():
    ic = goods()
    for n in DRIED:
        ic[f"icon-good-{n}-dried"] = dried(n)
    for n in DYES:
        ic[f"icon-good-{n}-dye"] = dye(n)
    return dict(sorted(ic.items()))


if __name__ == "__main__":
    built = build()
    assert len(built) == 43, len(built)
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        print("wrote", len(built))
    else:
        print("built", len(built), "(no --write)")
