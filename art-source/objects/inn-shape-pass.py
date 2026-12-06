#!/usr/bin/env python3
"""inn-shape-pass: the IN1b shape pass on the inn (note 126), one shot.

Reseeds from scripts/art/mock_buildings.inn3() (the approved MB3 look), then reworks the
surfaces with form: turf mounds with a lit crown, mid body, a shade side and an under edge,
grass tufts instead of speckle; a warm earth band with a hanging sod fringe and roots; shingle
roofs in courses with a lit lower edge; timber posts with a lit side, plaster panels with wear,
sills, a darker porch interior; then the winter sibling with drifted snow. Written once; the
two PNGs are the source now and inn-seed.py is frozen. Run from art-source/ only to redo the
whole pass:
    python3 objects/inn-shape-pass.py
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
rng = np.random.default_rng(1234)

HUMPS = {  # cx, half, top, shoulder (as in mound() of the mock)
    "L": (84, 78, 26, 72),
    "R": (172, 66, 6, 58),
}
FRONT = (130, 150)  # front shingle roof rows
PORCH = (182, 194)  # porch shingle roof rows
RX = (5, 234)


def T(s):
    return I[("turf", int(max(1, min(7, s))))]


def hump_mask(name, h, w):
    cx, half, top, sh = HUMPS[name]
    m = np.zeros((h, w), bool)
    for y in range(top, 181):
        hw = half * math.sqrt(max(0, 1 - ((sh - y) / (sh - top)) ** 2)) if y < sh else half
        for x in range(int(cx - hw), int(cx + hw) + 1):
            if 0 <= x < w:
                m[y, x] = True
    return m


def noise(x, y, k=0):
    return (math.sin(x * 0.31 + y * 0.17 + k) + math.sin(x * 0.13 - y * 0.29 + 2 * k + 1.3)
            + 0.6 * math.sin(x * 0.61 + y * 0.43 + 3 * k)) / 2.6


# ---- turf and earth ---------------------------------------------------------------------------
def turf_and_earth(a):
    h, w = a.shape
    out = a.copy()
    r = RA[a]
    isturf = (r == "turf") | (r == "bloom")
    isdirt = r == "dirt"
    mR = hump_mask("R", h, w)
    mL = hump_mask("L", h, w)
    # per column the top contour of each hump (from the formula masks, clipped to the turf)
    top = {}
    for n, m in (("L", mL), ("R", mR)):
        t = np.full(w, 999)
        for x in range(w):
            ys = np.nonzero(m[:, x])[0]
            if len(ys):
                t[x] = ys.min()
        top[n] = t
    # first dirt row per column: the lip of the turf
    lip = np.full(w, 999)
    for x in range(w):
        ys = np.nonzero(isdirt[:, x])[0]
        if len(ys):
            lip[x] = ys.min()
    # distance of left-hump turf from the right hump's body (the overlap seam)
    seam = np.full((h, w), 99)
    ry, rx = np.nonzero(mR & isturf)
    for y, x in zip(*np.nonzero(isturf & ~mR)):
        if x >= 100:
            d = np.min(np.abs(rx - x) + np.abs(ry - y)) if len(rx) else 99
            seam[y, x] = d
    for y, x in zip(*np.nonzero(isturf)):
        if ST[a[y, x]] == 0:
            continue
        n = "R" if mR[y, x] else "L"
        cx, half, tp, sh = HUMPS[n]
        t = top[n]
        tx = t[x] if t[x] < 999 else y
        depth = y - tx
        xl, xr = max(0, x - 3), min(w - 1, x + 3)
        tl = t[xl] if t[xl] < 999 else tx
        tr = t[xr] if t[xr] < 999 else tx
        slope = (tr - tl) / max(1, xr - xl)  # > 0 falls to the right (shaded flank)
        u = (x - cx) / half
        wob = 0.10 * noise(x, y)
        d = 0.75 * u + 0.55 * (y - tp) / 80.0 + wob  # diagonal light: upper left bright
        # body tone from the diagonal; the crown rim catches the light on left facing contour
        if d < -0.38:
            s = 4
        elif d < 0.28:
            s = 3
        elif d < 0.62:
            s = 3 if noise(x * 1.7, y * 1.7, 4) > 0.25 else 2
        else:
            s = 2
        if depth < 6 + 3 * noise(x, 0, 2) and slope < 0.45 and u < 0.45:
            s = 4 + (1 if (depth < 3 and slope < 0.1 and noise(x, y, 7) > 0.1) else 0)
        elif slope > 0.55 and depth < 9:
            s = 2 if depth > 1 else 3
        # shade band on the right side of each hump
        if u > 0.50 + wob * 2:
            s = min(s, 2)
        if u > 0.80 + wob:
            s = 1 if noise(x, y, 5) > 0.1 else 2
        # the left hump where the right hump overlaps it
        if n == "L" and seam[y, x] <= 8:
            s = min(s, 2 if seam[y, x] > 3 else 1)
        # under edge where the turf meets the earth
        ld = lip[x] - y if lip[x] < 999 else 99
        if 0 < ld <= 2:
            s = 1
        elif ld <= 5:
            s = min(s, 2)
        out[y, x] = T(s)
    # grass texture: tufts (short strokes, a lighter tip, a dark foot) in the ramp
    cur = out.copy()
    cand = [(x, y) for y, x in zip(*np.nonzero(isturf & (ST[a] > 0)))]
    order = rng.permutation(len(cand))
    taken = np.zeros((h, w), bool)
    count = 0
    for k in order:
        x, y = cand[k]
        if count > 420:
            break
        if taken[y - 2 : y + 3, max(0, x - 3) : x + 4].any():
            continue
        if ST[cur[y, x]] <= 0 or RA[cur[y, x]] != "turf":
            continue
        s = ST[cur[y, x]]
        if y + 2 >= h or y - 2 < 0 or x - 1 < 0 or x + 1 >= w:
            continue
        if not all(RA[cur[yy, xx]] == "turf" and ST[cur[yy, xx]] > 0
                   for yy, xx in ((y, x), (y - 1, x), (y + 1, x), (y + 1, x - 1), (y + 1, x + 1))):
            continue
        lean = 1 if rng.random() < 0.5 else -1
        hi = min(5, s + 1) if s >= 2 else 2
        lo = max(1, s - 1)
        # a tuft: two or three strokes leaning, light tips, dark foot
        out[y - 1, x] = T(hi)
        out[y, x] = T(s + (1 if s < 4 else 0))
        out[y - 1, x + lean] = T(hi) if rng.random() < 0.7 else out[y - 1, x + lean]
        out[y + 1, x] = T(lo)
        taken[y - 2 : y + 3, max(0, x - 3) : x + 4] = True
        count += 1
    # the chimney feet: grass tufts over the last course, so the chimneys stand in the turf
    for y in range(h - 2):
        for x in range(w):
            if RA[out[y, x]] == "stone" and ST[out[y, x]] > 0 and RA[out[y + 1, x]] == "turf" and ST[out[y + 1, x]] > 0:
                n1 = noise(x, y, 13)
                out[y, x] = T(3 if x % 2 else 2)
                if n1 > -0.2 and RA[out[y - 1, x]] == "stone":
                    out[y - 1, x] = T(2)
                if x % 4 == 0 and RA[out[y - 2, x]] == "stone":
                    out[y - 2, x] = T(3)
    # short dark dashes of shade between tufts in the lit body, a little more on the shaded side
    # flowers: sparse dots on the lit side only
    fl = 0
    for k in order[:4000]:
        x, y = cand[k]
        if fl >= 9:
            break
        if RA[out[y, x]] == "turf" and ST[out[y, x]] in (3, 4) and not taken[y, x] and x < 200:
            if all(RA[out[yy, xx]] == "turf" for yy, xx in ((y, x + 1), (y + 1, x), (y - 1, x), (y, x - 1))):
                out[y, x] = I[("bloom", 1 if fl % 3 else 2)]
                fl += 1
    # earth band: warm soil, lit left, shade right and under the sod, fringe and roots
    ex = {}
    for x in range(w):
        ys = np.nonzero(isdirt[:, x])[0]
        ex[x] = (ys.min(), ys.max()) if len(ys) else None
    # clump pattern of the hanging sod: depths per clump
    fdepth = np.zeros(w, int)
    x = 0
    while x < w:
        cw = int(rng.integers(3, 7))
        dp = int(rng.integers(2, 6))
        for k in range(cw):
            if x + k < w:
                e = min(k, cw - 1 - k)
                fdepth[x + k] = max(1, dp - (1 if e == 0 else 0) - (1 if (e == 0 and cw > 4) else 0))
        x += cw
    for x in range(w):
        if ex[x] is None:
            continue
        y0, y1 = ex[x]
        for y in range(y0, y1 + 1):
            if RA[a[y, x]] != "dirt" or ST[a[y, x]] == 0:
                continue
            k = y - y0
            u = x / 240.0
            n1 = noise(x, y, 9)
            s = 3 if u < 0.45 else 2
            if k < fdepth[x] + 2:
                s = 1  # shade under the sod
            elif n1 > 0.35:
                s = s + 1
            elif n1 < -0.35:
                s = s - 1
            if u > 0.82 and y > 128:
                s = min(s, 2)
            # strata strokes and the odd pebble
            if (y * 3 + x // 9) % 11 == 0 and 0.2 < (x % 9) / 9 < 0.8 and k > 5:
                s = max(1, s - 1)
            out[y, x] = I[("soil", int(max(1, min(4, s))))]
        # the fringe: sod clumps over the lip, darker tips, then a root hair
        for k in range(fdepth[x]):
            y = y0 + k
            if y <= y1 and RA[a[y, x]] == "dirt":
                s = 3 if k == 0 else 2 if k < fdepth[x] - 1 else 1
                if x > 170:
                    s -= 1
                out[y, x] = T(s)
        ty = y0 + fdepth[x]
        if (x * 7 + 3) % 13 in (0, 1) and ty + 3 < y1:
            ln = 2 + (x % 3)
            for k in range(ln):
                out[ty + k, x] = I[("post", 3 if k < ln - 1 else 2)]
    # chunks of stone in the earth (a few), small
    for _ in range(9):
        x = int(rng.integers(12, 228))
        y = int(rng.integers(112, 150))
        if all(RA[out[yy, xx]] == "soil" for yy in (y, y + 1) for xx in (x, x + 1, x + 2)):
            out[y, x : x + 3] = I[("stone", 3)]
            out[y + 1, x : x + 3] = I[("stone", 2)]
            out[y, x] = I[("stone", 4)]
    return out


# ---- roofs ------------------------------------------------------------------------------------
def roof(out, x0, x1, y0, y1, course=4, tab=7, seed=0):
    """Rows of shingles: a shadow row under the course above, a body, a lit lower edge."""
    r2 = np.random.default_rng(seed)
    ncourse = (y1 - y0) // course
    tone = {}
    for k in range(ncourse + 1):
        for j in range(-1, (x1 - x0) // tab + 2):
            tone[(k, j)] = int(r2.choice([-1, 0, 0, 0, 0, 0, 0, 1]))
    for k in range(ncourse):
        for rr in range(course):
            y = y0 + k * course + rr
            if y >= y1:
                break
            off = (k % 2) * (tab // 2)
            for x in range(x0, x1 + 1):
                j = (x - x0 + off) // tab
                xin = (x - x0 + off) % tab
                base = (3, 4, 4, 5)[rr] if course == 4 else (3, 4, 5)[min(rr, 2)]
                s = base + tone[(k, j)]
                if rr == course - 1:
                    s = 6 if xin not in (0, tab - 1) else 4  # lit lower edge, round tab corners
                if xin == 0 and rr < course - 1:
                    s = 2  # joint between tabs
                if rr == 0:
                    s = min(s, 3)  # the shadow the course above casts
                # light from the left: a gentle fall off to the right
                s -= int((x - x0) / (x1 - x0) * 1.6)
                if xin == tab - 1 and rr < course - 1:
                    s -= 1
                out[y, x] = I[("shingle", max(1, min(7, s)))]
    for x in range(x0, x1 + 1):
        out[y1, x] = I[("shingle", 0)]


def timber(out):
    h, w = out.shape
    # eave shadow on the plaster and beam below the front roof
    for x in range(8, 232):
        for y, s in ((153, 1), (154, 2), (155, 2)):
            if RA[out[y, x]] == "post":
                out[y, x] = I[("post", s)]
    for y, s in ((156, 2), (157, 3), (158, 4)):
        for x in range(8, 232):
            if RA[out[y, x]] == "limewash":
                out[y, x] = I[("limewash", s)]
    # plaster panels: a soft shade near the beams, light centre, little wear at the foot
    for x in range(8, 232):
        for y in range(159, 190):
            if RA[out[y, x]] != "limewash":
                continue
            fx = (x - 8) % 28
            e = min(fx - 3, 27 - fx)  # distance to the nearest post edge
            s = 5
            if y < 164:
                s = 4
            if e <= 1:
                s = 4
            if y > 184:
                s = 4 if noise(x, y, 11) > 0.0 else 3
            out[y, x] = I[("limewash", s)]
    # posts with a lit left side and a shaded right side
    for fx in range(8, 232, 28):
        for y in range(153, 192):
            out[y, fx] = I[("post", 3)]
            out[y, fx + 1] = I[("post", 3)]
            out[y, fx + 2] = I[("post", 2)]
            out[y, fx + 3] = I[("post", 1)]
        out[153:156, fx : fx + 4] = I[("post", 2)]
    # beams: the upper beam lit at its top, the sill beam shaded below
    for x in range(8, 232):
        out[155, x] = I[("post", 3)] if RA[out[155, x]] == "post" else out[155, x]
        out[190, x] = I[("post", 3)]
        out[191, x] = I[("post", 2)]
        out[192, x] = I[("post", 1)]
    # window sills: a board under each window with shade below
    for wx in (30, 86, 142, 198):
        for x in range(wx - 1, wx + 19):
            out[183, x] = I[("post", 3)]
            out[184, x] = I[("post", 2)]
            out[185, x] = I[("limewash", 2)]
            out[186, x] = I[("limewash", 3)]
        out[160, wx : wx + 18] = I[("post", 1)]
        out[161, wx : wx + 18] = I[("post", 2)]


def porch(out):
    h, w = out.shape
    # a deeper interior behind the posts: darker planks, a shaded top under the roof
    for y in range(197, 232):
        for x in range(78, 163):
            if RA[out[y, x]] == "siding" and not (107 <= x <= 132 and y >= 200):
                s = ST[out[y, x]]
                out[y, x] = I[("siding", max(0, s - 1))]
    for y in range(197, 212):
        for x in range(78, 163):
            if RA[out[y, x]] == "siding" and not (107 <= x <= 132):
                s = ST[out[y, x]]
                out[y, x] = I[("siding", max(0, s - (2 if y < 204 else 1)))]
    # roof edge: a fascia with a lit top and a dark underside, the underside shadow on the wall
    for x in range(70, 171):
        out[195, x] = I[("post", 4)]
        out[196, x] = I[("post", 3)]
        out[197, x] = I[("post", 0)]
    for y in range(198, 204):
        for x in range(76, 160):
            if RA[out[y, x]] in ("siding", "post") and not (107 <= x <= 132 and y > 199):
                pass
    # the porch roof's gable ends: a lit left edge, a dark right edge
    for y in range(PORCH[0], PORCH[1] + 1):
        out[y, 70] = I[("shingle", 4)]
        out[y, 71] = I[("shingle", 5)]
        out[y, 170] = I[("shingle", 0)]
        out[y, 169] = I[("shingle", 1)]
    # the foot of the roof where it meets the plaster: a shadow line above
    for x in range(71, 170):
        out[PORCH[0] - 1, x] = I[("post", 1)] if RA[out[PORCH[0] - 1, x]] in ("limewash", "post") else out[PORCH[0] - 1, x]


# ---- winter -----------------------------------------------------------------------------------
def snow(a):
    h, w = a.shape
    out = a.copy()
    L = lambda n: I[("lawn", n)]
    r = RA[a]
    isturf = (r == "turf") | (r == "bloom")
    mR = hump_mask("R", h, w)
    mL = hump_mask("L", h, w)
    cover = np.zeros((h, w), bool)
    for n, m in (("L", mL), ("R", mR)):
        cx, half, tp, sh = HUMPS[n]
        t = np.full(w, 999)
        for x in range(w):
            ys = np.nonzero(m[:, x])[0]
            if len(ys):
                t[x] = ys.min()
        for x in range(w):
            if t[x] == 999:
                continue
            xl, xr = max(0, x - 4), min(w - 1, x + 4)
            tl = t[xl] if t[xl] < 999 else t[x]
            tr = t[xr] if t[xr] < 999 else t[x]
            steep = max(abs(tl - t[x]), abs(tr - t[x])) / 4.0
            u = abs(x - cx) / half
            # thick on the crown, tapering to a thin rim at the steep flanks
            depth = 19 - 21 * u * u + 1.6 * math.sin(x * 0.23 + (3 if n == "R" else 0)) + 1.0 * math.sin(x * 0.61)
            depth -= 7 * max(0.0, steep - 0.7)
            depth = max(1, int(round(depth)))
            if steep > 1.3 and t[x] > 12:
                depth = 1
            for d in range(depth):
                y = t[x] + d
                if y < h and m[y, x] and isturf[y, x]:
                    # the right hump keeps its own face where it overlaps the left
                    if n == "L" and mR[y, x]:
                        continue
                    cover[y, x] = True
    # smooth: no isolated cover pixels
    for _ in range(2):
        c2 = cover.copy()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                nb = int(cover[y - 1, x]) + int(cover[y + 1, x]) + int(cover[y, x - 1]) + int(cover[y, x + 1])
                if cover[y, x] and nb <= 1:
                    c2[y, x] = False
        cover = c2
    ocol = (a != 0) & (ST[a] == 0)  # outline stays
    for y in range(h):
        for x in range(w):
            if not cover[y, x] or ocol[y, x]:
                continue
            lit = x < 118 or (x < 172 and mL[y, x] and not mR[y, x]) or (x >= 118 and x < 150 + (y * 0.2))
            lit = lit and noise(x, y, 5) > -0.9
            above = cover[y - 1, x]
            below = cover[y + 1, x] if y + 1 < h else False
            below2 = cover[y + 2, x] if y + 2 < h else False
            right_edge = not cover[y, x + 1] if x + 1 < w else True
            if not above:
                s = 7 if lit else 6
            elif not below:
                s = 2
            elif not below2:
                s = 3
            else:
                s = 6 if lit else 5
                if x > 190 or (x > 150 and noise(x, y, 3) > 0.1):
                    s = 5 if lit else 4
            if right_edge and below:
                s = min(s, 4)
            out[y, x] = L(s)
    # roofs: a snow cap that thins, then a clean line on top of some courses
    def roof_snow(x0, x1, y0, y1, course, tab, thick, seed):
        r2 = np.random.default_rng(seed)
        ncourse = (y1 - y0) // course
        for k in range(ncourse):
            for x in range(x0, x1 + 1):
                for rr in range(course):
                    y = y0 + k * course + rr
                    if RA[out[y, x]] != "shingle" or ST[out[y, x]] == 0:
                        continue
                    depth = thick(x)
                    if (k * course + rr) < depth:
                        lit = x < x0 + (x1 - x0) * 0.6
                        first = (k * course + rr) == 0
                        # the bottom row of the cap sits on a course line with tab scallops
                        last = (k * course + rr) == depth - 1
                        if first:
                            s = 7
                        elif last:
                            s = 3
                        else:
                            s = 6 if lit else 5
                            dd = k * course + rr
                            if dd in (4, 8) and int(2.5 * math.sin(x * 0.17 + dd)) >= 0 and depth > dd + 2:
                                s = 5 if lit else 4  # a drift line
                        out[y, x] = L(s)
    th = lambda x: 10 + int(round(1.5 * math.sin(x * 0.09 + 1))) + (1 if (x + 3) % 7 in (2, 3, 4) else 0)
    roof_snow(RX[0] - 3, RX[1] + 3, FRONT[0], FRONT[1], 4, 7, th, 1)
    th2 = lambda x: 7 + int(round(1.2 * math.sin(x * 0.13 + 2))) + (1 if (x + 3) % 7 in (2, 3, 4) else 0)
    roof_snow(70, 170, PORCH[0], PORCH[1], 4, 7, th2, 2)
    # clean lines on the courses below the cap: a thin snow line on each course top
    for (y0, y1, x0, x1, cap) in ((FRONT[0], FRONT[1], RX[0] - 3, RX[1] + 3, 11), (PORCH[0], PORCH[1], 70, 170, 7)):
        for k in range(1, (y1 - y0) // 4):
            yy = y0 + k * 4
            if k * 4 < cap - 2:
                continue
            for x in range(x0 + 1, x1):
                j = (x - x0 + (k % 2) * 3) // 7
                if (j * 7 + k * 3) % 5 < 3 and RA[out[yy, x]] == "shingle" and ST[out[yy, x]] > 0:
                    out[yy, x] = L(6 if x < (x0 + x1) // 2 else 5)
    # ledges with open air above: caps, sills, sign, bench, barrel lids, peg
    LEDGE = {"stone", "post", "cloth", "gold", "siding", "limewash", "bark", "timber"}
    rs = RA[out]
    placed = np.zeros((h, w), bool)
    for y in range(3, h):
        x = 0
        while x < w:
            if rs[y, x] in LEDGE and ST[out[y, x]] > 0 and rs[y - 1, x] == "" and not placed[y - 1, x]:
                x1 = x
                while x1 + 1 < w and rs[y, x1 + 1] in LEDGE and rs[y - 1, x1 + 1] == "":
                    x1 += 1
                n = x1 - x + 1
                if n >= 3:
                    for xx in range(x, x1 + 1):
                        edge = xx in (x, x1)
                        out[y - 1, xx] = L(7 if xx < x + n * 0.7 else 6)
                        placed[y - 1, xx] = True
                        if n >= 6 and not edge and rs[y - 2, xx] == "":
                            out[y - 2, xx] = L(7)
                            placed[y - 2, xx] = True
                        if n >= 3 and RA[out[y, xx]] in ("stone", "post", "gold") and not edge:
                            out[y, xx] = L(4 if xx < x + n * 0.5 else 3)
                else:
                    for xx in range(x, x1 + 1):
                        out[y - 1, xx] = L(6)
                        placed[y - 1, xx] = True
                x = x1
            x += 1
    # chimney caps: the cap's top rows under snow
    for (x0, x1, ys) in ((54, 78, (10, 11)), (184, 208, (0, 1))):
        for x in range(x0, x1):
            for k, y in enumerate(ys):
                if RA[out[y, x]] == "stone" and ST[out[y, x]] >= 2:
                    out[y, x] = L(7 if k == 0 else 6)
    # objects that stand against the wall: table boards, bench, hat peg, sack
    def cap(x0, x1, y, thick):
        for x in range(x0, x1 + 1):
            e = x in (x0, x1)
            if RA[out[y, x]] != "":
                out[y, x] = L(6 if x < (x0 + x1) // 2 else 5)
            if not e or thick == 1:
                out[y - 1, x] = L(7 if x < (x0 + x1) * 0.6 else 6)
            if thick > 1 and not e and x0 + 1 < x < x1 - 1:
                out[y - 2, x] = L(7)
    cap(187, 209, 215, 2)
    cap(219, 231, 214, 2)
    cap(4, 28, 221, 2)
    cap(176, 177, 215, 1)
    cap(211, 216, 216, 2)
    cap(54, 67, 207, 2)
    # window sills (the flower boxes lie under snow): a drifted strip with a blue shade edge
    for wx in (30, 86, 142, 198):
        for x in range(wx - 1, wx + 19):
            e = x in (wx - 1, wx + 18)
            if not e:
                out[181, x] = L(7)
            out[182, x] = L(6 if x < wx + 10 else 5)
            out[183, x] = L(3)
    # the round windows' ledges and the roof ledge at the earth band
    for wx, wy in ((38, 120), (112, 122), (170, 118), (216, 120)):
        for x in range(wx - 6, wx + 7):
            y = wy + 7
            for yy in range(wy + 4, wy + 12):
                if RA[out[yy, x]] == "stone" and RA[out[yy - 1, x]] != "":
                    pass
    return out


def build():
    c = mb.inn3()
    a = c.a
    a = turf_and_earth(a)
    timber(a)
    roof(a, RX[0] - 3, RX[1] + 3, FRONT[0], FRONT[1], 4, 7, 11)
    roof(a, 70, 170, PORCH[0], PORCH[1], 4, 7, 12)
    porch(a)
    return a


if __name__ == "__main__":
    a = build()
    px.write_indexed(a, os.path.join(HERE, "inn.png"))
    px.write_indexed(snow(a), os.path.join(HERE, "inn-winter.png"))
    print("wrote inn and inn-winter")
