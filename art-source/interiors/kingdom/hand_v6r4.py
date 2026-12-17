"""V6r4 (note 136, ruined hall key frame): the fixes from review V6r3, piece edits. Run once (the PNGs in `ruin/` are the
source afterwards; `seed_ruin.py`, `hand_v6r2.py` and the earlier scripts stay FROZEN and are not rerun).

Refuses to run twice: it only runs while the 16 pieces it rewrites still hash to the V6r2 result.
Explicit rects, strokes, polygons and pixel lists only (no noise), existing palette indices only.
Redrawn: the roof hole (jagged dark gap, small warm sky patch, broken rafters), the plaque (six readable sockets), the
Guests' Board (stone back wall, torn cork, pinned scraps), both cold hearths (soot firebox, hood, ash, logs, tipped pot),
the earth gap (jagged, greyer), the herb stall (dry brown, two green sprigs), the basket, bell jar and wreath (lit rim,
wreath as a half-unwound twig ring), the cobwebs (bigger). Edited: the table wreck (two groups, a gap on the aisle,
one step lighter, one red cloth scrap, no thin south planks). New: `pole-banner-red`.
"""
import hashlib
import math
import os
import sys

import numpy as np

import hand_v6r2 as h2

Canvas, over, R, sr, px, OUT = h2.Canvas, h2.over, h2.R, h2.sr, h2.px, h2.OUT
T0, T1, T2, T3, T4 = h2.T0, h2.T1, h2.T2, h2.T3, h2.T4
S0, S1, S2, S3, S4 = h2.S0, h2.S1, h2.S2, h2.S3, h2.S4
B0, B1, B2, B3, B4, B5 = h2.B0, h2.B1, h2.B2, h2.B3, h2.B4, h2.B5
C1, C2, C3, C4 = h2.C1, h2.C2, h2.C3, h2.C4
LF = [R[("leaf", i)] for i in range(7)]
TH = [R[("thatch", i)] for i in range(8)]
CL = [R[("cloth", i)] for i in range(6)]
FR = [R[("fruit", i)] for i in range(5)]
G2, G3 = R[("glass", 2)], R[("glass", 3)]
GOLD2 = R[("gold", 2)]

V6R2_NAMES = ["roof-hole", "plaque-ruin", "board-ruin", "hearth-cold", "hearth-wide-cold", "flag-gap", "herb-stall-ruin", "reward-forager-ruin",
              "reward-seat-ruin", "reward-guests-ruin", "table-wreck", "cobweb-l", "cobweb-r", "pole-banner", "tile-gone", "tile-lift"]
V6R2_HASH = "2ad6e8c6a1706f212cc676a6a046ab4c4c9adb7d1ef4b78dc0707ebe790f0ff3"
DARK = {S0, T0, B0, B1, R[("void", 0)]}


def v6r2_hash():
    h = hashlib.sha256()
    for n in sorted(V6R2_NAMES):
        h.update(n.encode())
        h.update(open(os.path.join(OUT, n + ".png"), "rb").read())
    return h.hexdigest()


def lit_rim(a, v, rows=None, left=None):
    """A 1 px lit rim: every lit-able pixel whose upper (and, with `left`, left) neighbour is empty or dark gets `v`."""
    a = a.copy()
    h, w = a.shape
    src = a.copy()
    for y in range(h):
        if rows and not (rows[0] <= y < rows[1]):
            continue
        for x in range(w):
            if src[y, x] == 0 or src[y, x] in DARK:
                continue
            up = src[y - 1, x] if y else 0
            lf = src[y, x - 1] if x else 0
            if up == 0 or up in DARK or (left is not None and (lf == 0 or lf in DARK)):
                a[y, x] = v
    return a


# ---------- the roof hole ----------
def roof_hole():
    """A jagged dark gap in the wall head, a small warm dim sky patch, three broken rafter ends across it, a lit lip on the bottom edge only."""
    cv = Canvas(34, 30)
    cv.poly([(2, 20), (0, 13), (4, 10), (3, 4), (8, 6), (10, 0), (15, 5), (19, 1), (23, 6), (28, 2), (29, 9), (33, 12), (30, 17), (33, 22),
             (27, 23), (25, 29), (19, 24), (14, 28), (10, 23), (5, 27)], S1)
    cv.poly([(5, 19), (3, 13), (7, 11), (7, 6), (11, 8), (13, 4), (17, 8), (21, 5), (25, 8), (27, 5), (27, 11), (30, 13), (28, 17), (30, 20),
             (26, 20), (24, 25), (20, 21), (15, 24), (12, 20), (8, 22)], T0)
    cv.poly([(10, 12), (15, 10), (20, 11), (24, 13), (23, 18), (18, 19), (13, 19), (10, 16)], T2)  # the sky patch: a dim warm ring
    cv.poly([(12, 13), (16, 12), (20, 13), (22, 15), (20, 17), (15, 17), (12, 16)], T3)  # and its pale core
    a = cv.arr()
    cr = Canvas(34, 30)
    for (p, q) in (((6, 24), (17, 14)), ((29, 19), (19, 15)), ((15, 3), (18, 10))):  # three broken rafters across the gap
        cr.line(p, q, T0, 3)
    a = over(a, cr.arr())
    cr = Canvas(34, 30)
    for (p, q) in (((6, 24), (16, 14)), ((29, 19), (20, 15)), ((15, 3), (18, 9))):
        cr.line(p, q, T1, 1)
    a = over(a, cr.arr())
    cr = Canvas(34, 30)
    for (p, q) in (((7, 23), (15, 15)), ((28, 18), (21, 15))):
        cr.line(p, q, T2, 1)
    a = over(a, cr.arr())
    for x, y, v in [(17, 13, T0), (16, 15, T0), (19, 14, T0), (18, 11, T0), (19, 12, T0)]:  # the snapped tips
        a[y, x] = v
    for x, y, v in [(5, 4, S2), (9, 1, S2), (10, 1, S1), (21, 2, S2), (28, 3, S2), (31, 13, S2), (4, 11, S2)]:  # broken stones on the lip
        a[y, x] = v
    for x, y in [(8, 23), (9, 24), (10, 24), (14, 27), (15, 27), (16, 26), (17, 26), (20, 25), (21, 24), (25, 28), (26, 25), (27, 23), (30, 21), (31, 20)]:
        a[y, x] = S3  # the lit lip, bottom edge only
    return a


# ---------- the plaque and the board ----------
def plaque():
    a = h2.sr.load("ruin/plaque-ruin").copy()
    h, w = a.shape
    for i in range(6):
        cx, cy = 9 + 14 * i, 7
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d = math.hypot(dx, dy)
                if d > 4.3:
                    continue
                if d <= 2.0:
                    v = S0
                elif d <= 3.0:
                    v = S1
                else:
                    v = S4 if (dx + dy < 0 or (dx == 0 and dy < 0)) else S3
                a[cy + dy, cx + dx] = v
    for x in range(2, w - 2, 14):  # a gem socket plate behind each: a faint lit line on the frame, between the sockets
        a[2, x] = R[("siding", 2)]
    return a


def board():
    """The Guests' Board stripped: a cracked timber frame round a stone back wall, a torn patch of cork left upper, pinned scraps, one hanging."""
    cv = Canvas(32, 32)
    cv.rect(1, 1, 30, 30, T0)
    cv.rect(2, 2, 29, 29, T2)
    cv.rect(4, 4, 27, 27, S1)  # the stone back wall inside the frame
    a = cv.arr()
    for y in range(4, 28):  # courses of stone: a mortar line every 6 rows, joints staggered
        if (y - 4) % 6 == 5:
            a[y, 4:28] = S0
        else:
            off = 0 if ((y - 4) // 6) % 2 == 0 else 5
            for x in range(4 + off, 28, 10):
                a[y, x] = S0
            if (y - 4) % 6 == 0:
                a[y, 4:28] = np.where(a[y, 4:28] == S1, S2, a[y, 4:28])
    a[4:28, 4] = S0
    a[4, 4:28] = S0
    for x, y in [(23, 7), (24, 7), (9, 24), (10, 24), (20, 19), (21, 19), (13, 12), (26, 14)]:
        a[y, x] = S2
    # the frame: lit top and left bars, shadowed bottom and right, a corner broken away, a gap in the right bar
    a[2, 2:30] = T3
    a[2:30, 2] = T3
    a[3, 3:29] = T2
    a[28, 3:29] = T1
    a[29, 2:30] = T1
    a[3:29, 28] = T1
    a[3:29, 29] = T1
    a[12:19, 28:30] = S1  # a gap in the right bar
    a[12, 28:30] = T0
    a[18, 28:30] = T0
    a[1:4, 24:31] = 0
    a[3, 25:29] = S0
    a[2, 24] = T0
    a[2, 23] = T3
    a[1:3, 1:4] = 0
    a[2, 3] = T0
    for x, y in [(2, 12), (2, 13), (3, 20), (3, 21), (2, 26)]:
        a[y, x] = T1
    # the torn cork left upper: a ragged patch
    cv = Canvas(32, 32)
    cv.poly([(4, 4), (21, 4), (19, 8), (22, 12), (16, 14), (17, 19), (10, 22), (12, 27), (4, 27)], B1)
    cv.poly([(5, 5), (20, 5), (18, 8), (20, 12), (15, 13), (15, 19), (9, 21), (10, 26), (5, 26)], B3)
    c = cv.arr()
    a = over(a, c)
    for x, y in [(8, 7), (12, 6), (16, 9), (7, 12), (11, 10), (13, 16), (7, 18), (6, 23), (8, 25), (17, 6), (10, 14)]:
        a[y, x] = B4
    for x in range(5, 20):
        if a[5, x] == B3:
            a[5, x] = B5 if x % 3 else B4
    # scraps: lit paper, shadow edge, a dark line of writing, a red pin
    cv = Canvas(32, 32)
    cv.poly([(6, 7), (11, 7), (12, 8), (12, 14), (6, 14)], C3, B0)  # A
    cv.poly([(13, 7), (18, 7), (18, 12), (16, 12), (13, 11)], C3, B0)  # B, a corner torn
    cv.poly([(5, 17), (10, 17), (10, 22), (6, 22), (5, 20)], C3, B0)  # C
    cv.poly([(19, 7), (25, 9), (24, 15), (23, 17), (20, 14)], C3, B0)  # D hangs by one pin, swung out over the stone
    cv.poly([(21, 24), (26, 25), (25, 27), (21, 27)], C2, B0)  # E a scrap fallen on the bottom bar
    s = cv.arr()
    a = over(a, s)
    for x0, y0, x1, y1 in [(7, 9, 10, 9), (7, 11, 10, 11), (14, 8, 16, 8), (14, 10, 16, 10), (6, 19, 9, 19), (21, 11, 23, 11), (21, 13, 22, 13)]:
        a[y0, x0:x1 + 1] = B2
    for x, y in [(9, 7), (15, 7), (8, 17), (20, 7)]:  # the pins
        a[y, x] = CL[3]
    for x, y in [(7, 14), (8, 14), (11, 14), (6, 22), (7, 22), (9, 21), (23, 17), (24, 15)]:
        a[y, x] = C2
    for x, y in [(12, 15), (14, 16), (22, 21), (23, 21), (20, 19)]:  # fallen bits of cork
        a[y, x] = B3
    return a


# ---------- the cold hearths ----------
def cold_hearth(restored, w):
    base = sr.grey(sr.load(restored), -1)
    x0, x1, y0, y1 = 6, w - 7, 13, 40
    a = base.copy()
    cv = Canvas(w, 48)
    cv.rect(x0, y0, x1, y1, T0)  # the soot black firebox
    cx = (x0 + x1) // 2
    # the back wall: soot black, only a few broken, paler mortar marks (no grid)
    for y, segs in ((26, ((x0 + 2, x0 + 7), (cx + 1, cx + 6))), (33, ((x0 + 8, x0 + 13), (x1 - 7, x1 - 2)))):
        for xa, xb in segs:
            for x in range(xa, xb + 1):
                if x % 4 != 3:
                    a[y, x] = S1
    for x, y in ((x0 + 3, 24), (x0 + 4, 24), (x1 - 4, 29), (x1 - 3, 29), (cx - 4, 30), (x0 + 6, 22), (x1 - 8, 22), (cx + 3, 23)):
        a[y, x] = S1
    # the soot hood: a trapezoid of dark stone, a lit lip at its lower edge, soot streaks running down the front
    cv = Canvas(w, 48)
    cv.poly([(x0 + 3, 13), (x1 - 3, 13), (x1, 17), (x1, 19), (x0, 19), (x0, 17)], S2)
    cv.line((x0, 19), (x1, 19), S3)
    cv.line((x0 + 3, 13), (x1 - 3, 13), S1)
    cv.rect(x0, 20, x1, 20, T0)
    hd = cv.arr()
    a = over(a, hd)
    for sx, sy1 in ((x0 + 5, 18), (cx + 4, 17)):  # two uneven soot runs on the hood
        for y in range(14, sy1 + 1):
            a[y, sx] = S1
        a[sy1 - 1, sx + 1] = S1
    a[14:16, cx - 5:cx - 1] = S1
    for x in range(x0 + 1, x1, 5):
        a[19, x] = S4
    # ash heap, a low mound with a pale crest
    yb = 40
    cv = Canvas(w, 48)
    cv.poly([(x0 + 2, yb), (x0 + 4, yb - 3), (cx - 3, yb - 6), (cx + 2, yb - 7), (cx + 6, yb - 5), (x1 - 4, yb - 3), (x1 - 2, yb)], S2)
    cv.poly([(x0 + 5, yb), (x0 + 7, yb - 2), (cx - 2, yb - 5), (cx + 2, yb - 6), (cx + 5, yb - 4), (x1 - 7, yb - 2), (x1 - 5, yb)], S3)
    a = over(a, cv.arr())
    for x in range(cx - 3, cx + 5):
        a[yb - 7 if x > cx - 2 else yb - 6, x] = S4
    # charred log ends in the ash: black with a grey ring at the cut
    cv = Canvas(w, 48)
    for lx, ly, ln in ((x0 + 5, yb - 6, 9), (cx - 2, yb - 10, 8), (cx + 3, yb - 4, 9)):
        cv.rect(lx, ly, lx + ln, ly + 3, B0)
        cv.rect(lx + 1, ly + 1, lx + ln - 1, ly + 2, B1)
        cv.rect(lx + 1, ly + 1, lx + 4, ly + 1, B2)
        cv.rect(lx + ln - 1, ly + 1, lx + ln, ly + 2, S3)
        cv.dots([(lx + ln, ly + 1, S4), (lx + 3, ly + 2, B0), (lx + 6, ly + 1, B0)])
    a = over(a, cv.arr())
    # the tipped pot at the front right: body, lit rim, dark mouth, a fan of ash spilled out
    px0 = x1 - 10
    cv = Canvas(w, 48)
    cv.poly([(px0, yb - 1), (px0 + 2, yb - 6), (px0 + 8, yb - 6), (px0 + 10, yb - 1), (px0 + 8, yb + 1), (px0 + 2, yb + 1)], T0)
    cv.poly([(px0 + 1, yb - 1), (px0 + 3, yb - 5), (px0 + 7, yb - 5), (px0 + 9, yb - 1), (px0 + 7, yb), (px0 + 3, yb)], S1)
    cv.rect(px0 + 3, yb - 5, px0 + 6, yb - 5, S3)
    cv.rect(px0 - 2, yb - 5, px0 + 1, yb, T0)
    cv.rect(px0 - 1, yb - 4, px0 + 1, yb - 1, S0)
    cv.line((px0 - 2, yb - 5), (px0 - 2, yb), S3)
    cv.dots([(px0 - 4, yb, S3), (px0 - 5, yb + 1, S2), (px0 - 3, yb + 1, S4), (px0 - 6, yb, S2), (px0 + 4, yb - 4, S2)])
    a = over(a, cv.arr())
    # soot up the jambs
    for jx in (x0 - 1, x1 + 1):
        for y in range(24, 41, 3):
            a[y, jx] = S1
    return a


# ---------- the earth gap, the herb stall, the rewards ----------
def flag_gap():
    """A whole flag missing: a dug patch of grey brown earth inside a broken ring of flagstone edges (no oval), a lit north lip in pieces."""
    cv = Canvas(34, 26)
    cv.poly([(2, 5), (7, 2), (11, 4), (15, 1), (21, 3), (25, 1), (30, 5), (28, 9), (33, 13), (29, 17), (31, 22), (24, 21), (21, 25), (15, 22),
             (11, 25), (7, 21), (2, 22), (4, 16), (0, 12)], S1)
    cv.poly([(5, 7), (9, 5), (14, 6), (20, 5), (25, 6), (27, 10), (30, 13), (26, 16), (27, 19), (22, 19), (19, 22), (14, 20), (10, 22), (7, 19),
             (4, 19), (6, 15), (3, 12)], T1)
    cv.poly([(8, 9), (13, 8), (20, 8), (24, 10), (26, 13), (22, 15), (21, 18), (15, 17), (11, 19), (8, 16), (9, 13)], T2)
    a = cv.arr()
    for x, y, v in [(11, 10, T3), (14, 11, T3), (18, 10, T3), (21, 12, T3), (10, 14, T3), (14, 15, T3), (19, 14, T3), (13, 18, T1), (17, 19, T1),
                    (22, 17, T1), (24, 8, T1), (8, 17, T1), (16, 13, S3), (17, 13, S4), (17, 14, S2), (23, 12, S3), (12, 12, S2)]:
        a[y, x] = v
    for x, y, v in [(3, 5, S3), (7, 2, S4), (8, 2, S3), (15, 1, S4), (16, 1, S3), (21, 3, S3), (25, 1, S4), (26, 2, S3), (29, 5, S3), (33, 13, S3),
                    (30, 21, S2), (22, 22, S2), (12, 24, S2), (8, 21, S2), (3, 22, S2), (1, 12, S2), (20, 25, S1), (31, 22, S1)]:
        a[y, x] = v
    return a


def herb_stall():
    a = sr.load("ruin/herb-stall-ruin").copy()
    em, li = R[("emerald", 0)], R[("linen", 3)]
    h, w = a.shape
    for y in range(h):
        for x in range(w):
            if a[y, x] == li:
                a[y, x] = TH[4]
            elif a[y, x] == em:
                a[y, x] = LF[4] if (17 <= x <= 19 or 27 <= x <= 29) else TH[3]
    a[24, 17:20] = LF[4]
    for x, y, v in [(18, 19, LF[3]), (17, 21, LF[3]), (28, 19, LF[3]), (29, 21, LF[3]), (19, 24, LF[3])]:  # two green sprigs, the rest dry
        a[y, x] = v
    return a


def basket():
    """The basket by the Shelf wall: a tipped wicker basket, torn weave, one handle stub, dry stems, a lit rim."""
    cv = Canvas(24, 24)
    cv.poly([(2, 11), (21, 11), (23, 15), (19, 22), (4, 22), (1, 15)], T0)
    cv.poly([(3, 12), (20, 12), (22, 15), (18, 21), (5, 21), (2, 15)], TH[4])
    a = cv.arr()
    for y in range(13, 21):  # the weave: staggered 2 px cells
        for x in range(3, 22):
            if a[y, x] == TH[4] and ((x + (y // 2) * 2) // 2) % 2 == 0:
                a[y, x] = TH[3]
    a[12, 3:21] = TH[6]
    a[21, 5:19] = T0
    cv = Canvas(24, 24)
    cv.poly([(9, 15), (16, 14), (17, 19), (13, 20), (10, 19)], T0)  # the torn hole in the weave
    cv.poly([(10, 16), (15, 15), (16, 18), (13, 19), (11, 18)], R[("void", 0)])
    cv.rect(4, 9, 20, 11, T0)  # the dark mouth
    cv.rect(5, 10, 19, 10, R[("void", 0)])
    a = over(a, cv.arr())
    cv = Canvas(24, 24)
    cv.line((3, 11), (2, 7), B3, 1)  # the handle's left half only
    cv.line((2, 7), (4, 4), B3, 1)
    cv.line((4, 4), (7, 3), B4, 1)
    cv.line((9, 10), (8, 4), B3, 1)  # dry stems
    cv.line((14, 10), (17, 5), B3, 1)
    cv.line((17, 10), (19, 8), B3, 1)
    a = over(a, cv.arr())
    for x, y, v in [(8, 4, LF[3]), (17, 5, LF[2]), (19, 8, TH[5]), (7, 4, B5), (16, 6, B5)]:
        a[y, x] = v
    for x, y in [(10, 14), (15, 14), (9, 15), (16, 19), (12, 20), (17, 17)]:  # frayed weave ends
        a[y, x] = TH[5]
    return a


def bell_jar():
    a = sr.load("ruin/reward-seat-ruin").copy()
    a = lit_rim(a, S4, rows=(14, 25))  # the dome's broken rim lit
    a[26, 5:24] = TH[6]  # the stand's lit top edge
    for x, y, v in [(9, 17, G3), (10, 16, G3), (9, 18, G2), (13, 15, S4), (14, 15, S4), (15, 16, S4)]:
        a[y, x] = v
    for x, y, v in [(1, 29, S4), (2, 29, S3), (2, 30, S4), (3, 30, S3), (0, 31, S3), (4, 31, S4), (6, 31, S2), (1, 31, S2)]:  # glass shards on the floor
        a[y, x] = v
    return a


def wreath():
    """A broken, half unwound ring of dry twigs lying on the floor: three strands with different gaps, loose ends, a scrap of ribbon, no loop."""
    cv = Canvas(16, 32)
    cx, cy = 8.0, 22.0

    def arc(r, a0, a1, v, wd=1):
        pts = [(cx + r * math.cos(math.radians(a)), cy + 0.82 * r * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 8)]
        for p, q in zip(pts, pts[1:]):
            cv.line(p, q, v, wd)

    arc(6.5, 350, 625, B1, 2)
    arc(4.8, 140, 470, B1, 2)
    arc(6.5, 350, 625, B3, 1)
    arc(4.8, 140, 470, B3, 1)
    arc(5.8, 200, 400, B4, 1)
    a = cv.arr()
    cv = Canvas(16, 32)
    cv.line((7, 16), (11, 12), B1, 1)  # unwound ends sticking out
    cv.line((11, 12), (13, 11), B3, 1)
    cv.line((14, 20), (15, 15), B1, 1)
    cv.line((3, 29), (0, 31), B1, 1)
    cv.line((12, 28), (15, 26), B3, 1)
    a = over(a, cv.arr())
    a = lit_rim(a, B5, left=True)
    for x, y, v in [(4, 18, TH[5]), (10, 27, TH[4]), (2, 23, TH[5]), (12, 23, TH[4]), (6, 28, TH[5]), (9, 17, B5), (5, 17, B5)]:  # dry leaves
        a[y, x] = v
    for x, y, v in [(11, 29, CL[2]), (12, 29, CL[2]), (12, 30, CL[1]), (13, 30, CL[2]), (13, 31, CL[1])]:  # a torn ribbon scrap
        a[y, x] = v
    return a


def cobweb():
    """A corner web: five strands from the corner, three sagging arcs between them, pale on the wall."""
    cv = Canvas(18, 15)
    ends = [(17, 1), (16, 5), (12, 10), (7, 13), (1, 14)]
    for e in ends:
        cv.line((0, 0), e, S3, 1)
    for f in (0.42, 0.7, 0.98):
        pts = [(e[0] * f, e[1] * f + (1.2 if 0 < i < 4 else 0)) for i, e in enumerate(ends)]
        for p, q in zip(pts, pts[1:]):
            cv.line(p, q, S4, 1)
    a = cv.arr()
    for x, y in [(0, 0), (1, 0), (0, 1), (2, 1), (1, 2)]:
        a[y, x] = S4
    return a


def pole_banner_red():
    a = sr.load("ruin/pole-banner").copy()
    m = {C1: CL[2], C2: FR[2], C3: FR[3]}
    for src, dst in m.items():
        a[a == src] = dst
    return a


# ---------- the missing and lifted chequer tiles: irregular pits ----------
def tile_gone():
    """A chequer tile gone: a jagged pit (no square), broken edges of the next tiles, earth and a dark core, a lit north lip in pieces."""
    cv = Canvas(18, 18)
    cv.poly([(1, 4), (6, 1), (10, 3), (16, 1), (17, 9), (14, 12), (16, 16), (9, 17), (6, 14), (1, 16), (2, 9)], S1)
    cv.poly([(3, 6), (7, 4), (11, 5), (15, 4), (15, 9), (12, 11), (13, 14), (9, 14), (7, 12), (3, 13), (4, 9)], T1)
    cv.poly([(5, 8), (9, 7), (13, 8), (11, 10), (10, 12), (7, 11), (5, 12)], S0)
    a = cv.arr()
    for x, y, v in [(6, 1, S4), (7, 1, S3), (10, 3, S3), (16, 1, S4), (15, 2, S3), (2, 4, S3), (1, 4, S4), (1, 16, S2), (9, 17, S2), (16, 16, S2), (14, 12, S3), (4, 10, T2),
                    (9, 9, T2), (12, 9, T2)]:
        a[y, x] = v
    return a


def tile_lift():
    """A chequer tile lifted on one edge: an uneven slab with a chipped corner and a lit top lip, dark underside, a crack."""
    cv = Canvas(18, 18)
    cv.poly([(0, 7), (6, 5), (15, 4), (17, 13), (13, 17), (4, 16), (1, 12)], S0)  # the gap under the slab
    cv.poly([(2, 8), (7, 6), (13, 5), (15, 12), (11, 15), (5, 14), (3, 11)], T1)
    cv.poly([(1, 2), (8, 0), (12, 1), (15, 0), (15, 5), (6, 6), (2, 7), (0, 5)], S3, S1)  # the lifted slab, a chipped corner
    cv.line((2, 2), (8, 1), S4, 1)
    cv.line((11, 2), (14, 1), S4, 1)
    cv.line((5, 3), (8, 5), S1, 1)
    cv.line((8, 5), (7, 6), S1, 1)
    a = cv.arr()
    for x, y in [(5, 15), (6, 15), (9, 16), (11, 16)]:
        a[y, x] = S1
    return a


# ---------- the table wreck ----------
def table_wreck():
    a = sr.load("ruin/table-wreck").copy()
    h, w = a.shape
    a[51:, 30:128] = 0  # the thin south planks of the west group
    a[47:, 288:422] = np.where(a[47:, 288:422] > 0, 0, 0)  # and of the east group
    # one step lighter on every timber pixel except the dark outline
    tim = {i: (px.STEP_OF[i]) for i in np.unique(a) if i and px.RAMP_OF[int(i)] == "timber"}
    for y in range(h):
        for x in range(w):
            v = int(a[y, x])
            if v and v in tim and tim[v] >= 1:
                a[y, x] = R[("timber", min(4, tim[v] + 1))]
    # the gap on the aisle line: local x 188..252, ragged edges (explicit offsets per row)
    jw = [0, 3, -2, 5, 1, -3, 4, 0, 6, -1, 2, 5, -2, 3, 0, 4]
    je = [0, -4, 2, -1, 5, 0, -3, 3, -2, 1, 4, -5, 2, 0, -1, 3]
    for y in range(h):
        xa, xb = 190 + jw[y % 16], 250 + je[(y + 5) % 16]
        a[y, xa:xb + 1] = 0
        for x in (xa - 1, xb + 1):
            if a[y, x] and a[y, x] != T0:
                a[y, x] = T0
        for x in (xa - 2, xb + 2):
            if a[y, x] and a[y, x] in (T3, T4):
                a[y, x] = T2
    # splinters across the broken ends
    for sx, sy, ex, ey in ((186, 30, 196, 33), (188, 40, 197, 42), (254, 34, 246, 36), (256, 44, 247, 45)):
        cv = Canvas(w, h)
        cv.line((sx, sy), (ex, ey), T0, 2)
        cv.line((sx, sy), (ex, ey), T3, 1)
        a = over(a, cv.arr())
    # one torn red cloth scrap, the old table colour, caught on the west group's end
    cv = Canvas(w, h)
    cv.poly([(146, 28), (160, 25), (176, 30), (186, 38), (182, 46), (176, 42), (172, 50), (166, 44), (160, 47), (155, 38), (147, 35)], CL[0])
    cv.poly([(148, 29), (160, 27), (174, 31), (183, 38), (179, 43), (173, 39), (170, 46), (165, 41), (160, 44), (156, 36), (149, 34)], CL[2])
    cv.line((150, 31), (172, 33), CL[3], 1)
    cv.line((158, 33), (176, 38), CL[3], 1)
    a = over(a, cv.arr())
    for x, y, v in [(172, 52, CL[2]), (173, 53, CL[1]), (166, 47, CL[1]), (181, 47, CL[2])]:
        a[y, x] = v
    return a


def main():
    if v6r2_hash() != V6R2_HASH:
        sys.exit("hand_v6r4.py: the ruin pieces are no longer the V6r2 result; this one-shot has already run")
    out = {
        "roof-hole": roof_hole(), "plaque-ruin": plaque(), "board-ruin": board(),
        "hearth-cold": cold_hearth("../dwarf/hearth", 32), "hearth-wide-cold": cold_hearth("../dwarf/hearth-wide", 48),
        "flag-gap": flag_gap(), "herb-stall-ruin": herb_stall(), "reward-forager-ruin": basket(), "reward-seat-ruin": bell_jar(),
        "reward-guests-ruin": wreath(), "table-wreck": table_wreck(), "cobweb-l": cobweb(), "tile-gone": tile_gone(), "tile-lift": tile_lift(), "pole-banner-red": pole_banner_red(),
    }
    out["cobweb-r"] = out["cobweb-l"][:, ::-1].copy()
    for n, a in out.items():
        px.write_indexed(a, os.path.join(OUT, n + ".png"))
    print("V6r4: wrote %d ruin pieces" % len(out))


if __name__ == "__main__":
    main()
