#!/usr/bin/env python3
"""fish-seed: the fish item icons, batches 1 and 2 (package I3, note 115 Built), 16 by 16, one PNG per
key in art-source/icons-fish/<key>.png (the key is the texture key, `icon-fish-carp`), on the
shared palette. Side view, head to the left, light from the top left, a dark outline per part
(tail, fins, body). Structure only: silhouette, palette, light, outline. FROZEN since the shape
pass (I3b, 2026-12-05): the PNGs are the source and are edited with px; this script refuses to
run.

Fish read apart by body shape (torpedo, deep, eel, ribbon, ray, squid, catfish with whiskers,
beaked), by fin shape (fork, fan, long, spiny, tall frond) and by pattern (stripe, bars, spots),
not by colour alone. Back to front: tail, fins, body, pattern, eye. Primitives come from the
tool icons' seed (`Pic`, `poly`, `line`, `blob`).

    python3 art-source/icons-fish/fish-seed.py [--force] [--only icon-fish-carp,icon-fish-cod]
"""
import argparse
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "tools_seed", os.path.join(HERE, "..", "icons-tools", "tools-seed.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
Pic, poly, line, blob, rect, S = T.Pic, T.poly, T.line, T.blob, T.rect, T.S


def I(ramp, step):
    """A palette index; a step above the ramp's top is its top."""
    return T.I(ramp, min(step, T.top(ramp)))

BATCH1 = [
    # river
    "reedling", "brookslip", "millrun", "ferrywhisker", "salmon", "hearthside-dace",
    "tallow-eel", "silverthread", "old-mossback",
    # forest lake and the woods pond
    "carp", "perch", "fernfin", "mushroom-loach", "moonmirror", "hermit-trout", "fernscale",
    # marsh lake
    "marshlight", "bogwhisker", "sunk-boot-loach", "reed-cat", "catfish", "bullhead",
    "glassy-elver",
    # sea
    "sardine", "skiff-sprat", "mackerel", "mullet", "cod", "kelp-ribbon", "harbour-ray",
    "herring", "lantern-squid", "crowned-tunny",
    # mountain lake
    "cold-quill", "arctic-char", "granite-gudgeon", "echo-pike", "ember-trout", "glacier-ghost",
    # cove (the common and uncommon, plus the koi)
    "pearlback", "cove-lantern", "still-water-gar", "velvet-koi",
]

BATCH2 = [
    "hush", "dusk-opal", "deepglow", "shell-ghost", "hearthwell-carp", "grandmother-hush",
    "valley-king", "moonlit-mother", "great-hearthfin",
]


# ---- parts ---------------------------------------------------------------------------------

def body_mask(x0, x1, cy, ht, hb=None, front=0.3, ped=0.35, minf=0.45, sag=0.0):
    """A fish body from the snout column x0 to the tail root x1: half height `ht` above and
    `hb` below the axis `cy` (rows are y + 0.5), a rounded snout over `front` of the length and
    a narrowing to `ped` of the height at the tail root."""
    hb = ht if hb is None else hb
    m = np.zeros((S, S), bool)
    for x in range(x0, x1 + 1):
        t = (x + 0.5 - x0) / (x1 + 1 - x0)
        f = max(minf, min(1.0, (t / front) ** 0.55)) if t < front else 1.0
        r = 1 - (1 - ped) * max(0.0, (t - 0.55) / 0.45) ** 1.3
        for y in range(S):
            dy = y + 0.5 - cy
            h = (ht if dy < 0 else hb) * f * r
            if abs(dy) <= h + 0.001:
                m[y, x] = True
    return m


def top_of(m, x):
    ys = np.nonzero(m[:, x])[0]
    return int(ys.min()) if len(ys) else 8


def bot_of(m, x):
    ys = np.nonzero(m[:, x])[0]
    return int(ys.max()) + 1 if len(ys) else 8


def tail_mask(kind, x1, cy, th=3.0):
    if kind == "fork":
        pts = [(x1 - 0.5, cy - 1), (x1 + 3.6, cy - th), (x1 + 2.2, cy), (x1 + 3.6, cy + th),
               (x1 - 0.5, cy + 1)]
    elif kind == "lunate":
        pts = [(x1 - 0.5, cy - 0.8), (x1 + 3.2, cy - th - 1), (x1 + 1.8, cy),
               (x1 + 3.2, cy + th + 1), (x1 - 0.5, cy + 0.8)]
    elif kind == "fan":
        pts = [(x1 - 0.5, cy - 0.8), (x1 + 2.6, cy - th), (x1 + 3.4, cy), (x1 + 2.6, cy + th),
               (x1 - 0.5, cy + 0.8)]
    else:  # round
        pts = [(x1 - 0.5, cy - 0.8), (x1 + 2.2, cy - th * 0.7), (x1 + 3, cy),
               (x1 + 2.2, cy + th * 0.7), (x1 - 0.5, cy + 0.8)]
    return poly(pts)


def dorsal_mask(m, kind, xs, xe, h):
    ts, te = top_of(m, xs) + 0.2, top_of(m, xe) + 0.2
    if kind == "tri":
        return poly([(xs, ts), (xs + (xe - xs) * 0.3, min(ts, te) - h), (xe + 0.5, te)])
    if kind == "long":
        return poly([(xs, ts), (xs + 0.4, ts - h), (xe, te - h * 0.6), (xe + 0.5, te)])
    if kind == "tall":  # a fan or frond
        return poly([(xs, ts), (xs, ts - h * 0.6), (xs + 1.5, ts - h), (xe - 1, ts - h * 0.8),
                     (xe + 0.5, te - h * 0.3), (xe + 0.5, te)])
    if kind == "sail":
        return poly([(xs, ts), (xs + 1, ts - h), (xe, ts - h * 0.5), (xe + 0.5, te)])
    # "spiny": a row of points
    out = np.zeros((S, S), bool)
    for x in range(xs, xe + 1, 2):
        out |= line([(x, top_of(m, x)), (x, top_of(m, x) - h)])
    out |= rect(xs, int(ts) - 1, xe, int(ts))
    return out


def lower_fin(m, xs, xe, h):
    bs, be = bot_of(m, xs) - 0.2, bot_of(m, xe) - 0.2
    return poly([(xs, bs), (xs + (xe - xs) * 0.2, bs + h), (xe + 0.5, be)])


def fish(body, x0, x1, cy, ht, hb=None, tail="fork", th=3.0, dorsal=("tri", 0.4, 0.62, 2),
         anal=None, pelvic=False, fin=None, pat=(), belly=None, eye="dark", lo=2, hi=4,
         front=0.3, ped=0.35, whiskers=0, beak=0, finlets=False, tailramp=None, minf=0.45):
    p = Pic()
    fin = fin or body
    m = body_mask(x0, x1, cy, ht, hb, front, ped, minf)
    if beak:  # a long jaw: the snout row, drawn as part of the body
        ys = np.nonzero(m[:, x0])[0]
        for k in range(1, beak + 1):
            m[int(ys.mean()), max(0, x0 - k)] = True
            m[int(ys.mean()) + (k < beak) * 0, max(0, x0 - k)] = True
    if tail != "none":
        p.put(tail_mask(tail, x1, cy, th), tailramp or fin, 2, 4)
    if dorsal:
        k, a, b, h = dorsal
        xs = x0 + int(a * (x1 - x0 + 1))
        xe = x0 + int(b * (x1 - x0 + 1))
        p.put(dorsal_mask(m, k, xs, xe, h), fin, 2, 4)
    if finlets:
        for x in (x1 - 3, x1 - 1):
            p.put(poly([(x, top_of(m, x) + 0.3), (x + 0.5, top_of(m, x) - 1.5),
                        (x + 1.5, top_of(m, x) + 0.3)]), fin, flat=3)
    if anal:
        xs = x0 + int(anal[0] * (x1 - x0 + 1))
        xe = x0 + int(anal[1] * (x1 - x0 + 1))
        p.put(lower_fin(m, xs, xe, anal[2]), fin, 2, 4)
    if pelvic:
        px_ = x0 + int(0.38 * (x1 - x0 + 1))
        p.put(poly([(px_, bot_of(m, px_) - 0.5), (px_ + 1, bot_of(m, px_) + 1.6),
                    (px_ + 2.5, bot_of(m, px_ + 2) - 0.3)]), fin, 2, 4)
    for k in range(whiskers):
        y = int(np.nonzero(m[:, x0])[0].mean()) + 1 + k - whiskers // 2
        p.put(line([(x0 + 1, y), (max(0, x0 - 3 - (k % 2)), y + (k - whiskers / 2 + 0.5))]),
              body, flat=0, outline=False)
    p.put(m, body, lo, hi)
    for q in pat:
        kind = q[0]
        if kind == "belly":  # a lighter belly: the lowest rows
            r, st, rows = q[1], q[2], q[3]
            for x in range(S):
                b = bot_of(m, x)
                for y in range(b - rows, b):
                    if m[y, x] and y > cy - 0.5:
                        p.idx[y, x] = I(r, st)
        elif kind == "back":  # a darker back
            r, st, rows = q[1], q[2], q[3]
            for x in range(S):
                t_ = top_of(m, x)
                for y in range(t_, t_ + rows):
                    if m[y, x] and y < cy:
                        p.idx[y, x] = I(r, st)
        elif kind == "stripe":
            r, st, y = q[1], q[2], q[3]
            for x in range(x0 + 2, x1 + 1):
                if m[y, x]:
                    p.idx[y, x] = I(r, st)
        elif kind == "bars":
            r, st = q[1], q[2]
            for x in q[3]:
                for y in range(S):
                    if m[y, x] and (y > top_of(m, x)) and (y < bot_of(m, x) - 1):
                        p.idx[y, x] = I(r, st)
        elif kind == "spots":
            r, st = q[1], q[2]
            for x, y in q[3]:
                if m[y, x]:
                    p.idx[y, x] = I(r, st)
        elif kind == "mask":
            r, st = q[1], q[2]
            p.idx[q[3] & m] = I(r, st)
    # the eye: a dark pixel, a pale rim above for the large fish
    ex = x0 + 2
    ey = top_of(m, ex) + 1 + (1 if ht >= 3 else 0)
    if eye == "dark":
        p.idx[ey, ex] = I("silver", 0)
    elif eye == "light":
        p.idx[ey, ex] = I("linen", 4)
        p.idx[ey, ex - 1 if m[ey, ex - 1] else ex] = I("silver", 0)
    return p


def eel(x0, x1, cy, amp, lam, ramp, belly=None, back=None, fin=None, r0=1.0, rt=0.5,
        phase=0.0, spots=(), finramp=None, barbel=False):
    """A long body on a sine path: head round at the left, thinning to a point at the right."""
    p = Pic()
    ys, xs = np.mgrid[0:S, 0:S] + 0.5
    m = np.zeros((S, S), bool)
    path = []
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, x1 - x0)
        y = cy + amp * math.sin(2 * math.pi * (x - x0) / lam + phase)
        path.append((x, y, r0 * (1 - t) + rt * t))
    for x, y, r in path:
        m |= ((xs - (x + 0.5)) ** 2 / 1.0 + (ys - y) ** 2 / (r * r)) <= 1.0
    if finramp:
        f = np.zeros((S, S), bool)
        for x, y, r in path[2:-1]:
            f |= line([(x, int(y - r - 0.5)), (x, int(y - r - 1.5))])
        p.put(f, finramp, flat=3)
    p.put(m, ramp, 2, 4)
    if belly:
        for x, y, r in path[2:]:
            yy = int(y + r - 0.3)
            if 0 <= yy < S and m[yy, x]:
                p.idx[yy, x] = I(belly, 3)
    if back:
        for x, y, r in path[2:]:
            yy = int(y - r + 0.2)
            if 0 <= yy < S and m[yy, x]:
                p.idx[yy, x] = I(back[0], back[1])
    for sx, sy in spots:
        if m[sy, sx]:
            p.idx[sy, sx] = I("bark", 1)
    ey = int(path[1][1] - 0.2)
    p.idx[ey, x0 + 1] = I("silver", 0)
    if barbel:
        p.idx[ey + 1, max(0, x0 - 1)] = I("bark", 0)
    return p


def put_spots(p, ramp, step, pts):
    for x, y in pts:
        if p.idx[y, x]:
            p.idx[y, x] = I(ramp, step)


def squid(body, glow):
    p = Pic()
    p.put(poly([(10, 5), (14, 3), (15, 7), (14, 11), (10, 9)]), body, 2, 3)  # fins
    p.put(blob(9, 7.5, 5, 2.8), body, 2, 4)  # mantle
    for k, y in enumerate((5, 7, 9, 11)):
        p.put(line([(4, 6 + k * 0.7), (1, y)]), body, flat=3)
    p.put(blob(4.5, 7.5, 2.2, 2.2), body, 2, 4)  # head
    for x, y in [(8, 6), (11, 7), (9, 9), (7, 8)]:
        p.dot(x, y, glow, 2)
    p.dot(4, 6, "silver", 0)
    return p


def ray(body, under):
    p = Pic()
    p.put(line([(11, 8), (15, 9)]), body, flat=2)
    p.put(poly([(1, 8), (6, 3), (11, 6), (12, 8), (11, 10), (6, 13)]), body, 1, 4)
    p.put(poly([(2, 8), (6, 10), (11, 9), (11, 10), (6, 13)]), under, flat=4, outline=False)
    p.dot(3, 7, "silver", 0)
    p.dot(5, 6, body, 5 if body != "stone" else 4)
    return p


def ribbon(ramp, frill):
    p = eel(1, 14, 7.5, 1.6, 17, ramp, belly=None, finramp=frill, r0=1.6, rt=0.6, phase=0.3)
    return p


# ---- the batch ------------------------------------------------------------------------------

def build():
    K = {}

    def put(name, p):
        K["icon-fish-" + name] = p

    # -------- river
    put("reedling", fish("sage", 1, 12, 8, 2.4, dorsal=("tri", 0.45, 0.7, 2), fin="crop",
        pat=[("belly", "cream", 3, 1), ("stripe", "crop", 1, 8)]))
    put("brookslip", fish("cream", 1, 12, 8, 2.5, tail="fan", th=2.4, fin="amber", lo=1,
        pat=[("belly", "fruit", 4, 1), ("spots", "fruit", 3, [(5, 6), (7, 7), (9, 6), (10, 7)]),
             ("spots", "linen", 4, [(6, 6), (8, 7)])], dorsal=("tri", 0.45, 0.65, 2)))
    put("millrun", fish("stone", 1, 11, 8, 3.2, tail="fan", th=3, fin="stone", front=0.4,
        pat=[("belly", "cream", 4, 2), ("bars", "stone", 2, [5, 8])], hi=4, lo=2,
        dorsal=("tri", 0.4, 0.65, 2), anal=(0.6, 0.75, 1.5)))
    put("ferrywhisker", fish("bark", 2, 12, 8, 2.4, hb=2.0, tail="fan", th=2.2, front=0.4,
        fin="bark", whiskers=4, dorsal=("tri", 0.3, 0.5, 2), hi=5, lo=3,
        pat=[("belly", "cream", 3, 1)], ped=0.5))
    put("salmon", fish("silver", 1, 12, 8, 3.0, tail="fork", th=3.2, fin="silver", hi=3, lo=1,
        pat=[("back", "azure", 2, 1), ("belly", "fruit", 4, 2),
             ("spots", "silver", 0, [(5, 6), (7, 5), (9, 6), (8, 7)])],
        dorsal=("tri", 0.4, 0.6, 2), anal=(0.62, 0.78, 1.5), ped=0.3))
    put("hearthside-dace", fish("amber", 1, 12, 8, 2.2, tail="fork", th=2.4, fin="fruit",
        dorsal=("tri", 0.5, 0.7, 2), anal=(0.6, 0.78, 1.5), ped=0.3, lo=2,
        pat=[("stripe", "gold", 4, 8), ("belly", "linen", 4, 1)]))
    put("tallow-eel", eel(0, 14, 7.5, 1.5, 12, "cream", belly=None, back=("bark", 2),
                          finramp="gold", r0=1.7, rt=0.8, phase=0.4))
    put("silverthread", fish("silver", 0, 13, 8, 1.6, tail="fork", th=2.4, fin="azure", lo=3,
        hi=5, pat=[("stripe", "azure", 3, 8)], dorsal=("tri", 0.5, 0.65, 1), ped=0.45,
        pelvic=False, front=0.2))
    put("old-mossback", fish("needle", 1, 11, 9, 4.2, hb=3.2, tail="round", th=3, fin="needle",
        front=0.4, lo=3, hi=5, ped=0.4,
        pat=[("spots", "leaf", 4, [(4, 6), (6, 5), (8, 6), (9, 8), (5, 9), (7, 10)]),
             ("spots", "leaf", 3, [(5, 7), (8, 5)])],
        dorsal=("long", 0.35, 0.7, 2), anal=(0.6, 0.78, 1.5)))

    # -------- forest lake
    put("carp", fish("gold", 1, 11, 8, 3.6, hb=3.2, tail="fork", th=3, fin="amber", lo=2, hi=4,
        front=0.35, ped=0.4, whiskers=2, dorsal=("long", 0.3, 0.7, 2), anal=(0.62, 0.8, 1.5),
        pat=[("belly", "cream", 3, 1),
             ("spots", "amber", 2, [(4, 6), (6, 7), (8, 6), (7, 9), (9, 8)])]))
    put("perch", fish("crop", 1, 11, 8, 3.4, tail="fan", th=2.8, fin="amber", lo=2, hi=4,
        pat=[("belly", "cream", 3, 1), ("bars", "crop", 0, [5, 7, 9])], ped=0.4,
        dorsal=("spiny", 0.3, 0.7, 2), anal=(0.6, 0.75, 1.5), front=0.35))
    put("fernfin", fish("crop", 1, 10, 8, 2.6, tail="fan", th=3.2, fin="sage", lo=2, hi=5,
        dorsal=("tall", 0.25, 0.75, 4), anal=(0.5, 0.8, 2.5), ped=0.45,
        pat=[("stripe", "leaf", 3, 8), ("belly", "cream", 4, 1)]))
    put("mushroom-loach", eel(0, 13, 8, 0.9, 12, "timber", belly="cream", back=("bark", 1),
                              r0=2.1, rt=1.2, phase=0.5, barbel=True,
                              spots=[(5, 6), (8, 7), (10, 8), (7, 9)]))
    put("moonmirror", fish("silver", 2, 11, 8, 4.3, tail="fork", th=2.4, fin="silver", lo=2,
        hi=5, front=0.45, ped=0.3, dorsal=("tri", 0.35, 0.6, 2), anal=(0.45, 0.7, 2),
        pat=[("spots", "linen", 4, [(6, 6), (7, 6), (6, 7)]),
             ("mask", "linen", 4, poly([(5, 5), (8, 5), (6, 8), (8, 10), (5, 10), (7, 8)]))]))
    put("hermit-trout", fish("wool", 1, 12, 8, 2.8, tail="fan", th=2.6, fin="wool", lo=2, hi=4,
        pat=[("stripe", "fruit", 3, 8), ("belly", "cream", 4, 1),
             ("spots", "linen", 4, [(4, 6), (6, 6), (8, 6), (10, 7), (5, 7), (9, 8)])],
        dorsal=("tri", 0.4, 0.6, 2), anal=(0.62, 0.78, 1.5), ped=0.35))
    put("fernscale", fish("crop", 1, 11, 8, 3.7, tail="fan", th=2.8, fin="leaf", lo=2, hi=5,
        front=0.4, ped=0.4,
        pat=[("spots", "leaf", 4, [(4, 6), (6, 6), (8, 6), (5, 8), (7, 8), (9, 8), (6, 10),
                                   (8, 10)]), ("belly", "cream", 3, 1)],
        dorsal=("tall", 0.3, 0.6, 3), anal=(0.6, 0.78, 2)))

    # -------- marsh lake
    put("marshlight", fish("needle", 2, 12, 8, 2.8, tail="fan", th=2.4, fin="needle", lo=3,
        hi=5, pat=[("spots", "bloom", 2, [(5, 9), (7, 10), (9, 10), (11, 9)]),
                   ("spots", "bloom", 1, [(6, 9), (8, 10)])], ped=0.4,
        dorsal=("tri", 0.5, 0.7, 2), eye="light"))
    put("bogwhisker", fish("bark", 2, 12, 8, 2.1, tail="fan", th=2.2, fin="timber", lo=3, hi=5,
        whiskers=4, pat=[("stripe", "timber", 4, 8), ("belly", "cream", 3, 1)], ped=0.4,
        dorsal=("tri", 0.5, 0.7, 2), front=0.4))
    # a loach whose thick tail ends in a boot-heel kick
    pic = eel(0, 12, 8, 0.6, 12, "timber", belly="cream", back=("bark", 1), r0=2.3, rt=1.8,
              phase=0.5, spots=[(4, 7), (7, 8), (9, 7)])
    pic.put(rect(12, 10, 15, 11), "bark", 2, 4)  # the boot toe
    put("sunk-boot-loach", pic)
    put("reed-cat", fish("sage", 2, 11, 9, 3.0, hb=2.2, tail="fan", th=2.2, fin="sage", lo=1,
        hi=4, whiskers=6, front=0.5, ped=0.5, dorsal=("tri", 0.3, 0.45, 2),
        anal=(0.5, 0.88, 1.5), pat=[("stripe", "crop", 2, 8)], pelvic=False))
    put("catfish", fish("stone", 3, 11, 9, 3.3, hb=2.5, tail="fan", th=2.6, fin="stone", lo=1,
        hi=4, whiskers=4, front=0.6, ped=0.5, dorsal=("tri", 0.2, 0.4, 2),
        anal=(0.4, 0.85, 1.5), pat=[("belly", "cream", 4, 1)], pelvic=False, minf=0.8))
    put("bullhead", fish("bark", 2, 11, 9, 3.0, hb=2.4, tail="round", th=2.0, fin="bark",
        lo=2, hi=5, whiskers=4, front=0.6, ped=0.35, minf=0.9,
        dorsal=("tri", 0.25, 0.45, 2), pat=[("belly", "gold", 4, 1),
        ("spots", "gold", 3, [(7, 7), (9, 8), (8, 6)])], pelvic=False))
    put("glassy-elver", eel(0, 14, 7.5, 1.3, 13, "water", r0=1.2, rt=0.6, phase=0.2))

    # -------- sea
    put("sardine", fish("silver", 0, 12, 8, 2.1, tail="fork", th=2.6, fin="silver", lo=2, hi=5,
        pat=[("back", "azure", 3, 1), ("belly", "linen", 4, 1),
             ("spots", "silver", 0, [(4, 7), (6, 7), (8, 7), (10, 7)])],
        dorsal=("tri", 0.45, 0.6, 2), front=0.25, ped=0.3, pelvic=False))
    put("skiff-sprat", fish("silver", 3, 11, 8, 1.9, tail="fork", th=2.2, fin="azure", lo=3,
        hi=5, front=0.4, ped=0.3, dorsal=("tri", 0.5, 0.7, 1), pelvic=False,
        pat=[("belly", "linen", 4, 1), ("stripe", "azure", 3, 7)]))
    put("mackerel", fish("azure", 0, 12, 8, 2.9, tail="lunate", th=3, fin="azure", lo=2, hi=4,
        finlets=True, ped=0.25, front=0.3, dorsal=("tri", 0.25, 0.4, 2),
        pat=[("belly", "linen", 4, 2),
             ("bars", "azure", 1, [3, 5, 7, 9, 11])], pelvic=False))
    put("mullet", fish("silver", 1, 11, 8, 3.0, tail="fan", th=2.8, fin="silver", lo=2, hi=4,
        front=0.4, ped=0.4, dorsal=("tri", 0.3, 0.45, 2), minf=0.7,
        pat=[("stripe", "stone", 1, 7), ("stripe", "stone", 1, 9),
             ("belly", "linen", 4, 1)]))
    put("cod", fish("cream", 0, 11, 8, 3.4, hb=3.0, tail="fan", th=3, fin="cream", lo=1, hi=3,
        front=0.35, ped=0.45, dorsal=("long", 0.25, 0.75, 2), anal=(0.55, 0.8, 1.5),
        pat=[("belly", "linen", 4, 1), ("stripe", "cream", 4, 8),
             ("spots", "bark", 2, [(3, 6), (5, 5), (7, 6), (9, 7), (4, 8 - 0), (8, 9)])]))
    put("kelp-ribbon", ribbon("sage", "crop"))
    put("harbour-ray", ray("stone", "cream"))
    put("herring", fish("silver", 0, 12, 8, 2.8, tail="fork", th=2.8, fin="silver", lo=2, hi=5,
        pat=[("back", "azure", 2, 2), ("belly", "linen", 4, 2)], ped=0.3, front=0.3,
        dorsal=("tri", 0.4, 0.58, 2), anal=(0.62, 0.78, 1.5)))
    put("lantern-squid", squid("cloth", "bloom"))
    put("crowned-tunny", fish("azure", 0, 11, 8, 3.8, hb=3.4, tail="lunate", th=3.6,
        fin="azure", lo=1, hi=4, ped=0.25, front=0.3, finlets=True,
        dorsal=("sail", 0.28, 0.5, 3), pat=[("belly", "linen", 4, 2),
        ("mask", "gold", 3, rect(1, 4, 3, 5)),
        ("stripe", "gold", 3, 9)]))

    # -------- mountain lake
    put("cold-quill", fish("shoal", 1, 12, 8, 2.1, tail="fork", th=2.2, fin="azure", lo=2, hi=4,
        dorsal=("spiny", 0.3, 0.7, 3), pat=[("belly", "linen", 4, 1)], ped=0.3, pelvic=False))
    put("arctic-char", fish("shoal", 1, 12, 8, 2.9, tail="fork", th=2.8, fin="amber", lo=2,
        hi=4, ped=0.3, dorsal=("tri", 0.4, 0.6, 2), anal=(0.62, 0.78, 1.5),
        pat=[("belly", "amber", 4, 2),
             ("spots", "linen", 4, [(4, 6), (6, 6), (8, 6), (10, 7), (7, 5)])]))
    put("granite-gudgeon", fish("stone", 2, 11, 9, 2.8, hb=2.0, tail="fan", th=2.2,
        fin="stone", lo=1, hi=4, front=0.55, ped=0.4, whiskers=1, minf=0.8,
        dorsal=("tri", 0.3, 0.55, 2), pat=[("belly", "cream", 4, 1),
        ("spots", "stone", 0, [(5, 7), (7, 8), (9, 7), (8, 9), (6, 9)])]))
    put("echo-pike", fish("needle", 0, 12, 8, 2.1, tail="fork", th=2.4, fin="needle", lo=2,
        hi=5, beak=0, front=0.2, ped=0.55, dorsal=("tri", 0.68, 0.9, 2),
        anal=(0.68, 0.88, 1.5), pelvic=False, pat=[("belly", "cream", 3, 1),
        ("bars", "needle", 1, [3, 5, 7, 9]),
        ("spots", "cream", 5, [(4, 7), (6, 7), (8, 7), (10, 7)])]))
    put("ember-trout", fish("fruit", 1, 12, 8, 2.8, tail="fan", th=2.7, fin="amber", lo=2,
        hi=4, ped=0.35, dorsal=("tri", 0.4, 0.6, 2), anal=(0.62, 0.78, 1.5),
        pat=[("belly", "amber", 4, 1),
             ("spots", "gold", 4, [(4, 7), (6, 6), (8, 7), (10, 7), (7, 9)])]))
    put("glacier-ghost", fish("linen", 1, 12, 8, 3.0, tail="fork", th=3, fin="shoal", lo=2,
        hi=4, ped=0.3, dorsal=("tall", 0.35, 0.6, 3), anal=(0.6, 0.78, 2),
        pat=[("stripe", "shoal", 4, 8)], eye="light", tailramp="shoal"))

    # -------- cove
    put("pearlback", fish("cream", 1, 11, 8, 3.7, hb=3.2, tail="fan", th=2.8, fin="cream",
        lo=2, hi=5, front=0.4, ped=0.4, dorsal=("tri", 0.3, 0.6, 2), anal=(0.6, 0.78, 1.5),
        pat=[("back", "linen", 4, 1), ("belly", "linen", 4, 2),
             ("spots", "linen", 4, [(4, 6), (6, 5), (8, 5), (10, 6)])]))
    pic = fish("root", 2, 11, 9, 3.6, hb=3.0, tail="round", th=2.4, fin="root", lo=1, hi=4,
               front=0.6, ped=0.4, dorsal=None, pelvic=False, minf=0.8,
               pat=[("spots", "linen", 4, [(4, 10), (5, 10), (6, 10)])], eye="light")
    pic.put(line([(5, 5), (5, 3), (3, 2), (2, 3)]), "root", flat=3)
    pic.put(blob(2.5, 3.5, 1.6, 1.6), "bloom", 1, 2)
    put("cove-lantern", pic)
    put("still-water-gar", fish("crop", 0, 13, 8, 1.8, tail="round", th=1.8, fin="crop", lo=2,
        hi=4, front=0.2, ped=0.6, beak=1, dorsal=("tri", 0.7, 0.9, 1),
        anal=(0.7, 0.9, 1.2), pelvic=False,
        pat=[("belly", "cream", 3, 1), ("stripe", "bark", 2, 8),
             ("spots", "bark", 1, [(5, 7), (7, 7), (9, 7), (11, 7)])]))
    put("velvet-koi", fish("amber", 1, 11, 8, 3.6, tail="fan", th=3, fin="linen", lo=2, hi=4,
        front=0.4, ped=0.4, dorsal=("long", 0.3, 0.7, 2), anal=(0.62, 0.78, 1.5), whiskers=2,
        pat=[("mask", "linen", 4, poly([(4, 4), (8, 4), (8, 7), (6, 9), (4, 7)])),
             ("mask", "cloth", 3, poly([(8, 8), (11, 7), (11, 11), (8, 11)])),
             ("belly", "linen", 4, 1)]))
    # -------- batch 2: the rare cove fish and the legends (package I4)
    put("hush", fish("shoal", 0, 12, 8, 2.3, tail="fork", th=2.6, fin="shoal", lo=2, hi=4,
        front=0.3, ped=0.3, dorsal=("tri", 0.45, 0.65, 2), anal=(0.62, 0.78, 1.2),
        pat=[("belly", "linen", 4, 1), ("stripe", "bloom", 2, 8)]))
    put("dusk-opal", fish("root", 1, 11, 8, 3.2, tail="fan", th=2.8, fin="cloth", lo=1, hi=4,
        front=0.4, ped=0.4, dorsal=("tri", 0.35, 0.62, 2),
        pat=[("belly", "linen", 4, 1),
             ("spots", "bloom", 2, [(4, 6), (6, 8), (8, 6), (9, 9), (5, 9)]),
             ("spots", "linen", 4, [(5, 7), (7, 7), (7, 5), (9, 7)])]))
    put("deepglow", fish("cloth", 0, 11, 8, 3.8, hb=3.2, tail="fork", th=3.2, fin="cloth", lo=1,
        hi=3, front=0.4, ped=0.35, dorsal=("long", 0.3, 0.7, 2), eye="light",
        pat=[("spots", "bloom", 2, [(4, 7), (6, 6), (8, 7), (9, 9), (6, 10), (11, 8)]),
             ("spots", "linen", 4, [(6, 7), (8, 8)])]))
    put("shell-ghost", fish("linen", 1, 11, 8, 3.5, hb=3.1, tail="fan", th=2.8, fin="shoal",
        lo=2, hi=4, front=0.45, ped=0.4, dorsal=("tri", 0.35, 0.6, 2), eye="light",
        pat=[("belly", "shoal", 3, 1),
             ("spots", "shoal", 3, [(4, 6), (5, 7), (6, 6), (7, 7), (8, 6), (9, 7), (5, 9),
                                    (6, 8), (7, 9), (8, 8), (9, 9)])]))
    # legends: bigger bodies, a crest or a glow
    put("hearthwell-carp", fish("gold", 0, 11, 8, 5.0, hb=4.4, tail="fork", th=3.8, fin="amber",
        lo=2, hi=4, front=0.35, ped=0.4, whiskers=2, dorsal=("long", 0.25, 0.75, 2),
        anal=(0.62, 0.8, 1.5), eye="light",
        pat=[("belly", "cream", 4, 2),
             ("spots", "fruit", 3, [(3, 6), (5, 5), (7, 6), (9, 7), (4, 9), (6, 10), (8, 10),
                                    (10, 9)]),
             ("spots", "linen", 4, [(4, 7), (6, 8), (8, 8)])]))
    put("grandmother-hush", fish("root", 0, 11, 8, 4.8, hb=4.2, tail="fork", th=3.6, fin="cloth",
        lo=1, hi=4, front=0.35, ped=0.35, whiskers=2, dorsal=("tall", 0.2, 0.7, 3),
        anal=(0.6, 0.8, 1.5), eye="light",
        pat=[("belly", "linen", 4, 2), ("stripe", "linen", 3, 8),
             ("spots", "bloom", 2, [(4, 6), (7, 6), (10, 7)])]))
    pic = fish("azure", 0, 11, 8, 4.8, hb=4.2, tail="lunate", th=3.6, fin="gold", lo=1, hi=4,
               front=0.35, ped=0.3, dorsal=("sail", 0.3, 0.6, 2), anal=(0.62, 0.8, 1.5),
               eye="light", pat=[("belly", "linen", 4, 2), ("back", "azure", 1, 1),
               ("spots", "gold", 3, [(5, 7), (7, 7), (9, 8), (6, 10)])])
    # a small gold crown on the head
    for x, y in [(2, 3), (3, 2), (4, 3), (5, 2), (6, 3)]:
        pic.dot(x, y, "gold", 4 if y == 2 else 3)
    put("valley-king", pic)
    put("moonlit-mother", fish("silver", 0, 11, 8, 4.8, hb=4.4, tail="fork", th=3.6, fin="azure",
        lo=2, hi=5, front=0.4, ped=0.3, dorsal=("tri", 0.3, 0.6, 2), anal=(0.5, 0.78, 2),
        eye="light",
        pat=[("belly", "linen", 4, 2), ("back", "azure", 2, 1),
             ("mask", "linen", 4, poly([(6, 5), (8, 5), (7, 6), (7, 9), (8, 10), (6, 10),
                                        (5, 8)]))]))
    put("great-hearthfin", fish("fruit", 0, 11, 9, 4.6, hb=4.0, tail="lunate", th=3.8,
        fin="gold", lo=1, hi=4, front=0.35, ped=0.25, finlets=True, eye="light",
        dorsal=("sail", 0.2, 0.62, 4), anal=(0.6, 0.78, 2),
        pat=[("belly", "amber", 4, 2), ("back", "root", 1, 1),
             ("spots", "gold", 4, [(4, 8), (6, 7), (8, 8), (10, 9), (5, 10)])]))
    return K


def main():
    # FROZEN since the shape pass (I3b, 2026-12-05): the icon PNGs carry it; no --force.
    sys.exit("fish-seed is FROZEN: the icon PNGs carry the shape pass (I3b) and are edited with px")
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    only = set(filter(None, a.only.split(",")))
    pics = build()
    missing = [n for n in BATCH1 + BATCH2 if "icon-fish-" + n not in pics]
    if missing:
        sys.exit("not drawn: " + ", ".join(missing))
    for key, p in pics.items():
        if only and key not in only:
            continue
        path = os.path.join(HERE, key + ".png")
        if os.path.exists(path) and not a.force:
            print("exists, skipped", key)
            continue
        px.write_indexed(p.idx, path)
        print("wrote", key)


if __name__ == "__main__":
    main()
