#!/usr/bin/env python3
"""library-shape-pass: the LB1b shape pass on the dwarf library (note 126), one shot.

Redraws the LB1 seed (160 by 176, the 10 tile lot, door at x 88, anchor (88, 175); width, door
and anchor do not change) with the approved MB2b L1 design kept: steep pitched roof, carved stone
gable with the ring window, heavy round arched door with bronze bands, carved lintel, two small
deep windows, chimney, lit lamp post. Changes:
  - the rake bands are dark dwarf slate flags (the silver ramp, darker than the wall), 15 wide,
    in three courses with staggered joints, the left slope lit and the right in shade, a carved
    stone finial; the chimney stands clear of the right slope with a lit and a shaded side;
  - exact dressed ashlar (lit top and left edge, shaded right and lower edge, mortar a step
    darker, a few weathered blocks), lighter corner quoins, a plinth and a dark foot line;
  - the ring window gets a deep carved surround, the lintel is carved (lit top, shaded under
    edge, meander cut in a recess), the window frames are lit left and shaded right;
  - a clean lamp with a two step halo (no dither, no red patch);
  - a carved rune stone in the empty strip at the left, inside the picture;
  - winter: drifted snow on both slopes, the finial, the chimney cap, the ring, the lintel, the
    sills, the lamp top and the rune stone top; no speckle.
Written once; the two PNGs are the source now and library-seed.py is frozen. Run from art-source/
only to redo the whole pass:
    python3 objects/library-shape-pass.py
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

I = px.INDEX_OF
RA = np.array([px.RAMP_OF[i] if i else "" for i in range(len(px.TOKENS))], dtype=object)
ST = np.array([px.STEP_OF[i] if i else -1 for i in range(len(px.TOKENS))])
W, H = 160, 176
PEAK, EAVE, HW, BAND = 6, 80, 68, 15
S7, S6, S5 = I[("lawn", 7)], I[("lawn", 6)], I[("lawn", 5)]


def T(r, s):
    return I[(r, int(max(0, min(max(k for (rr, k) in I if rr == r), s))))]


def half(y):
    return 3 + (y - PEAK) / (EAVE - PEAK) * HW


def inside(x, y):
    return PEAK <= y <= EAVE and int(88 - half(y)) <= x <= int(88 + half(y))


def ash(c, x0, y0, x1, y1, ch, bw, ok=None, face=3, lit=4, shade=2, mort=1, weather=0.12, rng=None):
    """Exact dressed masonry in running bond: lit top and left, shaded right and lower edge,
    mortar a step darker, a few weathered blocks (a step darker with a chipped corner)."""
    for row, y in enumerate(range(y0, y1 + 1, ch)):
        off = (bw // 2) if row % 2 else 0
        bxs = x0 - off
        while bxs <= x1:
            wthr = rng.random() < weather
            for yy in range(y, min(y + ch, y1 + 1)):
                v = yy - y
                for xx in range(max(bxs, x0), min(bxs + bw - 1, x1) + 1):
                    if ok is not None and not ok(xx, yy):
                        continue
                    u = xx - bxs
                    if v == ch - 1 or u == 0:
                        s = mort
                    elif v == 0 or u == 1:
                        s = lit
                    elif v == ch - 2 or u == bw - 1:
                        s = shade
                    else:
                        s = face
                    if wthr and s not in (mort,):
                        s = max(shade, s - 1)
                        if u == bw - 2 and v == 1:
                            s = mort
                        if u == bw // 2 and v == ch // 2:
                            s = face
                    c.put(xx, yy, "stone", s)
            bxs += bw


def slate(c, rng):
    """The rake bands: dark flags in three courses, joints staggered, left lit, right shaded."""
    for y in range(PEAK, EAVE + 1):
        h = half(y)
        xl, xr = int(88 - h), int(88 + h)
        for x in range(xl, min(xl + BAND - 1, 88) + 1):  # the left slope, lit
            u = x - xl
            course = u // 5
            flag = (y + course * 7) // 16
            f = (flag * 5 + course * 3) % 7
            s = 2
            if f == 0:
                s = 3
            elif f == 4:
                s = 1
            if u == 0:
                s = 3  # lit rake edge
            elif u % 5 == 0:
                s = 3 if f != 4 else 2  # the lit top of a course
            if (y + course * 7) % 16 == 0 and u % 5 != 0:
                s = 1  # a joint across the course
            c.put(x, y, "silver", s)
        for x in range(max(xr - BAND + 1, 89), xr + 1):  # the right slope, in shade
            u = xr - x
            course = u // 5
            flag = (y + course * 5 + 3) // 16
            f = (flag * 3 + course * 5) % 7
            s = 1
            if f == 0:
                s = 2
            elif f == 4:
                s = 0
            if u == 0:
                s = 1
            elif u % 5 == 4:
                s = 2 if f != 4 else 1  # the lit inner edge of a course
            if (y + course * 5 + 3) % 16 == 0 and u % 5 != 4:
                s = 0
            c.put(x, y, "silver", s)
        # the wall just inside each rake: a dark line, the rake's shadow
        for x, s in ((xl + BAND, 1), (xr - BAND, 1)):
            if 17 <= x < 159 and c.ramp_at(x, y) == "stone" and y > PEAK + 8:
                c.put(x, y, "stone", s)
    for y in range(PEAK, PEAK + 4):  # the ridge cap
        c.put(88, y, "silver", 3)


def finial(c):
    for y, x0, x1 in ((5, 85, 91), (4, 86, 90), (3, 87, 89), (2, 86, 90), (1, 87, 89)):
        for x in range(x0, x1 + 1):
            s = 3
            if x == x0:
                s = 4
            elif x == x1:
                s = 2
            if y == 1:
                s = 4 if x < 89 else 3
            if y == 4 and x == 88:
                s = 3
            c.put(x, y, "stone", s)
    c.put(88, 3, "stone", 2)


def chimney(c, rng):
    x0, w, top, bot = 118, 13, 2, 50
    ok = lambda x, y: c.a[y, x] == 0 and y <= EAVE
    # the body behind the roof: only the transparent part shows
    tmp = mb.C(W, H, 1)
    ash(tmp, x0, top + 4, x0 + w - 1, bot, ch=4, bw=7, face=3, lit=4, shade=2, mort=1, weather=0.1, rng=rng)
    for y in range(top + 4, bot + 1):
        for x in range(x0, x0 + w):
            if tmp.a[y, x] and ok(x, y):
                s = ST[tmp.a[y, x]]
                if x >= x0 + w - 3:
                    s = 2 if s >= 2 else 1  # the shaded side
                elif x <= x0 + 1 and s >= 2:
                    s = 4
                c.put(x, y, "stone", s)
    for y in range(top + 4, top + 6):  # the cap's shadow on the body
        for x in range(x0, x0 + w):
            if ok(x, y):
                c.put(x, y, "stone", 1)
    for y in range(top, top + 4):  # the cap, a lip
        for x in range(x0 - 2, x0 + w + 2):
            s = 4 if y == top else 3 if y < top + 3 else 2
            if x >= x0 + w:
                s = max(1, s - 1)
            if y == top and x0 + 2 <= x <= x0 + w - 3:
                s = 0  # the flue
            if ok(x, y):
                c.put(x, y, "stone", s)
    return (x0 - 2, x0 + w + 1, top)


def ring_window(c):
    cx, cy = 88, 52
    mask = np.zeros((H, W), bool)
    for y in range(cy - 15, cy + 16):
        for x in range(cx - 15, cx + 16):
            dx, dy = x - cx + 0.0, y - cy + 0.0
            r = math.hypot(dx, dy)
            lit = (dx + dy) < 0
            if r <= 13.2:
                if r > 12.2:
                    c.put(x, y, "stone", 1)  # the cut round the carving
                elif r > 10.8:
                    c.put(x, y, "stone", 4 if lit else 2)  # outer bevel
                    mask[y, x] = True
                elif r > 9.2:
                    c.put(x, y, "stone", 3)  # the carved band
                    mask[y, x] = True
                elif r > 8.0:
                    c.put(x, y, "stone", 2 if lit else 4)  # inner bevel, falling inward
                elif r > 7.0:
                    c.put(x, y, "stone", 1 if lit else 3)  # the reveal
                else:
                    c.put(x, y, "glass", 1)
    for k in range(0, 360, 45):  # eight studs cut in the band
        a = math.radians(k + 22.5)
        px_, py_ = int(round(cx + 10 * math.cos(a))), int(round(cy + 10 * math.sin(a)))
        c.put(px_, py_, "stone", 1)
    for y in range(cy - 6, cy + 7):  # the glass: dark pane, a lit corner, the cross
        for x in range(cx - 6, cx + 7):
            r = math.hypot(x - cx, y - cy)
            if r <= 6.4:
                s = 2 if (x - cx) + (y - cy) > -2 else 1
                if (x - cx) + (y - cy) > 4:
                    s = 3
                c.put(x, y, "glass", s)
    for k in range(-6, 7):
        c.put(88, cy + k, "stone", 2)
        c.put(88 + k, cy, "stone", 2)
    return mask


def lintel(c):
    x0, x1, y0, y1 = 54, 122, 108, 116
    c.rect(x0, y0, x1, y1, "stone", 3)
    c.rect(x0, y0, x1, y0 + 1, "stone", 4)  # lit top
    c.rect(x0, y0 + 2, x1, y0 + 2, "stone", 3)
    c.rect(x0 + 3, y0 + 3, x1 - 3, y1 - 2, "stone", 2)  # the carved recess
    mb.meander(c, 58, 120, y0 + 3, y1 - 2)
    c.rect(x0 + 3, y1 - 1, x1 - 3, y1 - 1, "stone", 4)  # lit lower lip of the recess
    c.rect(x0, y1, x1, y1, "stone", 1)  # the shaded under edge
    c.rect(x0, y1 - 1, x0, y0, "stone", 4)
    c.rect(x1, y0, x1, y1, "stone", 1)
    c.rect(x1 - 1, y0 + 2, x1 - 1, y1 - 1, "stone", 2)
    for x in range(x0, x1 + 1):  # its shadow on the wall
        if c.ramp_at(x, y1 + 1) == "stone":
            c.put(x, y1 + 1, "stone", 1)


def windows(c):
    for wx in (42, 134):
        mb.deep_window(c, wx, 108, 128)
        c.rect(wx - 9, 105, wx - 9, 129, "stone", 4)  # lit left jamb
        c.rect(wx + 9, 106, wx + 9, 129, "stone", 2)  # shaded right jamb
        c.rect(wx - 9, 129, wx + 9, 129, "stone", 2)
        c.rect(wx - 11, 133, wx + 11, 133, "stone", 3)  # the sill's lower face
        c.rect(wx + 11, 131, wx + 11, 133, "stone", 2)


def lamp(c):
    lx, top = 122, 140
    # a solid two step halo on the wall behind: the stone tinted by its own light, no dither
    cx, cy = lx, top + 6
    for y in range(cy - 14, cy + 15):
        for x in range(cx - 14, cx + 15):
            d = math.hypot(x - cx, y - cy)
            if c.ramp_at(x, y) == "stone" and d <= 10.5:
                s = ST[c.a[y, x]]
                if d <= 7.0:
                    c.put(x, y, "amber", 4 if s >= 3 else 3)
                else:
                    c.put(x, y, "amber", 3 if s >= 3 else 2)
    # the post
    c.rect(lx - 3, top + 12, lx + 3, top + 29, "stone", 3)
    c.rect(lx - 3, top + 12, lx - 2, top + 29, "stone", 4)
    c.rect(lx + 3, top + 12, lx + 3, top + 29, "stone", 1)
    c.rect(lx + 2, top + 12, lx + 2, top + 29, "stone", 2)
    c.rect(lx - 5, top + 28, lx + 5, top + 30, "stone", 3)
    c.rect(lx - 5, top + 28, lx + 5, top + 28, "stone", 4)
    c.rect(lx + 5, top + 29, lx + 5, top + 30, "stone", 2)
    c.rect(lx - 5, top + 31, lx + 5, top + 31, "stone", 1)
    # the iron frame and the lit glass
    c.rect(lx - 5, top, lx + 5, top + 11, "stone", 1)
    c.rect(lx - 4, top + 2, lx + 4, top + 10, "amber", 3)
    c.rect(lx - 2, top + 4, lx + 2, top + 8, "gold", 3)
    c.put(lx, top + 6, "gold", 4)
    c.rect(lx - 5, top, lx - 5, top + 11, "stone", 2)
    # the cap, lit left
    cap = np.zeros((H, W), bool)
    for y, x0, x1 in ((top - 1, lx - 6, lx + 6), (top - 2, lx - 6, lx + 6), (top - 3, lx - 3, lx + 3),
                      (top - 4, lx - 3, lx + 3), (top - 5, lx - 1, lx + 1), (top - 6, lx - 1, lx + 1)):
        for x in range(x0, x1 + 1):
            c.put(x, y, "stone", 4 if x == x0 or y in (top - 2, top - 4, top - 6) and x < lx else 3 if x < x1 else 2)
            cap[y, x] = True
    return cap


def rune_stone(c, rng):
    """A carved standing stone in the left strip, inside the picture, runes cut in the face."""
    top = 140
    shape = {0: (6, 9), 1: (5, 10), 2: (4, 11), 3: (4, 11)}
    mask = np.zeros((H, W), bool)
    for y in range(top, 176):
        x0, x1 = shape.get(y - top, (3, 12))
        if y > 170:
            x0, x1 = 2, 13
        for x in range(x0, x1 + 1):
            u, wd = x - x0, x1 - x0
            s = 3
            if u <= 1:
                s = 4
            elif wd - u <= 1:
                s = 2
            if y == top or (y == top + 1 and u == 0):
                s = 4
            if y >= 174:
                s = 1 if y == 175 else 2
            c.put(x, y, "stone", s)
            mask[y, x] = True
    for _ in range(12):  # pecked pits
        x, y = int(rng.integers(5, 11)), int(rng.integers(top + 3, 170))
        if c.ramp_at(x, y) == "stone" and ST[c.a[y, x]] == 3:
            c.put(x, y, "stone", 2)
    fehu = ((7, 0), (7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (8, 1), (9, 0), (8, 3), (9, 2))
    thorn = ((6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (7, 1), (8, 2), (7, 3), (9, 1))
    for g, y0 in ((fehu, 147), (thorn, 157), (fehu, 167)):
        cells = {(x, y0 + y) for x, y in g}
        for x, y in cells:
            c.put(x, y, "stone", 1)
        for x, y in cells:
            if (x + 1, y + 1) not in cells and c.ramp_at(x + 1, y + 1) == "stone" and ST[c.a[y + 1, x + 1]] == 3:
                c.put(x + 1, y + 1, "stone", 4)
    return mask


def build():
    rng = np.random.default_rng(126)
    c = mb.C(W, H, 62)
    # gable ashlar (inside the triangle), then the ring, the slate bands, the finial
    ash(c, 17, PEAK, 159, EAVE, ch=5, bw=12, ok=inside, rng=rng)
    ring = ring_window(c)
    slate(c, rng)
    finial(c)
    chim = chimney(c, rng)
    # the string course: a lit lip, shaded under edge, a shadow on the wall
    for y, s in ((81, 4), (82, 4), (83, 3), (84, 2)):
        c.rect(17, y, 159, y, "stone", s)
    c.rect(17, 81, 17, 84, "stone", 4)
    c.rect(159, 81, 159, 84, "stone", 1)
    # the wall: ashlar, quoins, plinth
    ash(c, 17, 86, 159, 161, ch=4, bw=10, rng=rng)
    for r, y in enumerate(range(86, 162, 8)):
        w = 14 if r % 2 == 0 else 8
        ash(c, 17, y, 17 + w - 1, min(y + 7, 161), ch=8, bw=w, face=4, lit=4, shade=3, mort=2, weather=0, rng=rng)
        ash(c, 159 - w + 1, y, 159, min(y + 7, 161), ch=8, bw=w, face=4, lit=4, shade=3, mort=2, weather=0, rng=rng)
    for x in range(17, 160):  # the string course's shadow on the wall
        c.put(x, 85, "stone", 1)
        if c.ramp_at(x, 86) == "stone" and ST[c.a[86, x]] > 2:
            c.put(x, 86, "stone", 2)
    c.rect(17, 162, 159, 162, "stone", 4)  # plinth lip
    c.rect(17, 163, 159, 163, "stone", 3)
    c.rect(17, 164, 159, 164, "stone", 1)
    ash(c, 17, 165, 159, 175, ch=6, bw=20, face=2, lit=3, shade=2, mort=1, weather=0.1, rng=rng)
    c.rect(17, 174, 159, 174, "stone", 1)
    c.rect(17, 175, 159, 175, "stone", 0)
    lintel(c)
    windows(c)
    mb.kingdom_arch(c, 88, 166, 16, 44, strap=("gold", 2), strap_lo=("gold", 1), pull=("gold", 4))
    for k, (w, y) in enumerate(((20, 167), (24, 169), (28, 172))):
        c.rect(88 - w, y, 88 + w, y + 1, "stone", 4)
        c.rect(88 - w, y + 2, 88 + w, y + (2 if k < 2 else 3), "stone", 2)
        c.rect(88 + w - 1, y, 88 + w, y + (3 if k == 2 else 2), "stone", 1)
    lampcap = lamp(c)
    rune = rune_stone(c, rng)
    c.outline()
    spring = c.a.copy()
    masks = dict(ring=ring, rune=rune, chim=chim, lampcap=lampcap)
    return spring, masks


def snow_on(out, a, mask, depth=2, bump=0):
    """A drift on the topmost pixels of `mask`, per column, lit top and a blue lower edge."""
    for x in range(W):
        col = np.nonzero(mask[:, x])[0]
        if not len(col):
            continue
        y0 = col[0]
        d = depth + (1 if (x * 7) % 5 == 0 and bump else 0)
        for k in range(d):
            if RA[out[y0 + k, x]] in ("stone", "gold", "amber") or k == 0:
                out[y0 + k, x] = S7 if k < d - 1 else S5
        if y0 > 0 and not a[y0 - 1, x] and d > 1 and bump:
            out[y0 - 1, x] = S7


def winter(a, masks):
    out = a.copy()
    r = lambda x, y: RA[a[y, x]] if 0 <= x < W and 0 <= y < H and a[y, x] else ""
    # both slopes: a cap thick on the ridge, smooth lower edge, a bank at the eave
    for x in range(W):
        y0 = next((y for y in range(PEAK - 1, EAVE + 1) if r(x, y) == "silver"), None)
        if y0 is None:
            continue
        t = (y0 - PEAK) / (EAVE - PEAK)
        d = 11.5 - 7.0 * t + 0.9 * math.sin(x * 0.31) + 0.5 * math.sin(x * 0.13 + 1)
        d = int(round(d))
        left = x <= 88
        for k in range(d):
            y = y0 + k
            if r(x, y) != "silver":
                break
            edge = k >= d - 1
            if left:
                out[y, x] = S5 if edge else S7
            else:
                out[y, x] = S5 if edge else (S6 if k >= 2 or x > 96 else S7)
    for y in range(75, EAVE + 1):  # a bank on the eave of each slope
        h = half(y)
        xl, xr = int(88 - h), int(88 + h)
        for x in list(range(xl, xl + 11)) + list(range(xr - 10, xr + 1)):
            if r(x, y) == "silver" and y >= EAVE - 3 - int(1.5 * math.sin(x * 0.7) + 1):
                out[y, x] = S7 if y < EAVE - 1 else S5
    # tops: finial, chimney cap, ring, lintel, sills, lamp cap, rune stone
    m = np.zeros((H, W), bool)
    m[0:6, 84:93] = True
    snow_on(out, a, m & (RA[a] == "stone"), depth=2)
    cx0, cx1, ct = masks["chim"]
    m = np.zeros((H, W), bool)
    m[ct : ct + 3, cx0 : cx1 + 1] = True
    snow_on(out, a, m & (RA[a] == "stone"), depth=2, bump=1)
    snow_on(out, a, masks["ring"], depth=3, bump=1)
    m = np.zeros((H, W), bool)
    m[108:111, 54:123] = True
    snow_on(out, a, m, depth=2, bump=1)
    for wx in (42, 134):
        m = np.zeros((H, W), bool)
        m[131:134, wx - 11 : wx + 12] = True
        snow_on(out, a, m, depth=2)
    snow_on(out, a, masks["lampcap"], depth=2)
    snow_on(out, a, masks["rune"], depth=3, bump=1)
    return out


if __name__ == "__main__":
    sp, masks = build()
    px.write_indexed(sp, os.path.join(HERE, "library.png"))
    px.write_indexed(winter(sp, masks), os.path.join(HERE, "library-winter.png"))
    print("wrote library and library-winter", sp.shape)
