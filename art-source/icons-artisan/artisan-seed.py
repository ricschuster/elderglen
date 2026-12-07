"""artisan-seed: the artisan goods icons (package I6, note 115 Built), 16 by 16, one PNG per
key in art-source/icons-artisan/<key>.png (the key is the texture key, `icon-artisan-wine`), on the
shared palette. Bottles (wine, beer mug, mead, juice, oil), jars (jam, pickles, honey,
mayonnaise), a cheese wedge and a cloth bolt; dried goods are one string of slices, berries or caps
on a twine tinted by the fruit or mushroom; dyes are one clay pot with the dye colour in it.

Same method as tools-seed.py (parts back to front, each outlined in its ramp's step 0, shaded
by position so the top left is lightest). Structure pass (I6). FROZEN since the shape pass (I6b, 2026-12-07): the PNGs
are the source, edited with px; this script refuses to run.

    python3 art-source/icons-materials/artisan-seed.py [--force] [--only icon-artisan-wine]
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

S = 16


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def top(ramp):
    return max(s for (r, s) in px.INDEX_OF if r == ramp)


class Pic:
    def __init__(self):
        self.idx = np.zeros((S, S), np.uint8)

    def put(self, mask, ramp, lo=1, hi=None, outline=True, flat=None):
        """Paint a part. Steps run from `hi` at the lit top left to `lo` at the shaded
        bottom right, or the one step `flat`."""
        hi = min(hi if hi is not None else 4, top(ramp))
        if outline:
            d = mask.copy()
            d[1:] |= mask[:-1]
            d[:-1] |= mask[1:]
            d[:, 1:] |= mask[:, :-1]
            d[:, :-1] |= mask[:, 1:]
            self.idx[d & ~mask] = I(ramp, 0)
        ys, xs = np.nonzero(mask)
        if not len(ys):
            return
        if flat is not None:
            self.idx[mask] = I(ramp, flat)
            return
        w, h = max(1, xs.max() - xs.min()), max(1, ys.max() - ys.min())
        t = ((xs - xs.min()) / w + (ys - ys.min()) / h) / 2.0
        steps = np.rint(hi - t * (hi - lo)).astype(int)
        for x, y, s in zip(xs, ys, steps):
            self.idx[y, x] = I(ramp, int(np.clip(s, 1, top(ramp))))

    def dot(self, x, y, ramp, step):
        if 0 <= x < S and 0 <= y < S:
            self.idx[y, x] = I(ramp, step)


def poly(pts):
    im = Image.new("1", (S, S), 0)
    ImageDraw.Draw(im).polygon(pts, fill=1)
    return np.array(im, bool)


def line(pts, w=1):
    im = Image.new("1", (S, S), 0)
    d = ImageDraw.Draw(im)
    d.line(pts, fill=1, width=1)
    m = np.array(im, bool)
    if w >= 2:  # a 4-connected 2 px band: add the pixel to the right
        m2 = m.copy()
        m2[:, 1:] |= m[:, :-1]
        return m2
    return m


def blob(cx, cy, rx, ry):
    ys, xs = np.mgrid[0:S, 0:S] + 0.5
    return ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 <= 1.0


def rect(x0, y0, x1, y1):
    m = np.zeros((S, S), bool)
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m




def union(*ms):
    o = ms[0].copy()
    for m in ms[1:]:
        o |= m
    return o


def sub(a, b):
    return a & ~b


# ---- the goods ---------------------------------------------------------------------------

def bottle(p, body, neck, ramp, hi, lo, cork, light):
    p.put(union(body, neck), ramp, lo, hi)
    p.put(neck, "glass", 2, 3, outline=False)
    p.put(cork, "bark", flat=3)
    for x, y in light:
        p.dot(x, y, "linen", 4)


def label(p, m, ramp="cream", hi=4, lo=3):
    p.put(m, ramp, lo, hi, outline=False)


def wine():
    p = Pic()
    bottle(p, union(rect(5, 7, 10, 14), rect(6, 6, 9, 6)), rect(7, 3, 8, 5), "fruit", 2, 1,
           rect(7, 1, 8, 2), [(6, 8), (6, 9)])
    label(p, rect(6, 10, 9, 12))
    return p


def beer():
    p = Pic()
    handle = sub(rect(12, 6, 14, 12), rect(12, 8, 13, 10))
    p.put(handle, "amber", 1, 2)
    p.put(rect(3, 5, 10, 14), "amber", 2, 3)
    p.put(union(rect(3, 4, 10, 5), blob(4.5, 4, 1.8, 1.6), blob(8.5, 3.6, 2, 1.8)), "cream", 3, 4)
    p.dot(4, 8, "amber", 4)
    p.dot(4, 9, "amber", 4)
    return p


def mead():
    p = Pic()
    bottle(p, blob(8, 10.5, 4.2, 4.2), rect(7, 3, 8, 6), "wall", 3, 1, rect(7, 1, 8, 2),
           [(5, 9), (5, 10)])
    label(p, rect(6, 11, 9, 12))
    return p


def juice():
    p = Pic()
    bottle(p, rect(4, 7, 11, 14), rect(7, 5, 8, 6), "fruit", 4, 2, rect(6, 3, 9, 4), [(5, 9), (5, 10)])
    p.put(rect(6, 3, 9, 4), "crop", 3, 4)
    label(p, rect(6, 11, 9, 12))
    return p


def oil():
    p = Pic()
    bottle(p, blob(8, 10.5, 3.6, 3.6), rect(7, 5, 8, 7), "gold", 4, 2, rect(7, 3, 8, 4), [(6, 9), (6, 10)])
    return p


def jam():
    p = Pic()
    p.put(rect(3, 7, 12, 14), "fruit", 1, 3)
    p.put(poly([(2, 4), (13, 4), (14, 7), (1, 7)]), "cream", 2, 4)
    p.put(rect(3, 7, 12, 7), "bark", flat=3, outline=False)
    for x in (5, 8, 11):
        p.dot(x, 5, "fruit", 3)
    p.dot(4, 9, "linen", 4)
    p.dot(4, 10, "linen", 4)
    label(p, rect(6, 11, 10, 13))
    return p


def pickles():
    p = Pic()
    p.put(rect(3, 5, 12, 14), "meadow", 4, 6)
    for x0, y0, y1 in [(4, 8, 13), (7, 7, 12), (10, 8, 13)]:
        p.put(rect(x0, y0, x0 + 1, y1), "leaf", flat=3, outline=False)
        p.dot(x0, y0, "leaf", 5)
    p.put(rect(3, 3, 12, 4), "stone", 2, 4)
    return p


def honey():
    p = Pic()
    p.put(rect(2, 7, 13, 14), "amber", 2, 4)
    p.put(rect(3, 6, 12, 6), "glass", flat=2, outline=False)
    p.put(line([(12, 1), (9, 7)]), "bark", flat=4)
    p.put(rect(8, 5, 10, 6), "bark", flat=3, outline=False)
    p.dot(3, 9, "linen", 4)
    p.dot(3, 10, "linen", 4)
    label(p, rect(6, 10, 10, 12))
    return p


def mayonnaise():
    p = Pic()
    p.put(rect(4, 6, 11, 14), "cream", 3, 4)
    p.put(rect(4, 3, 11, 5), "gold", 2, 3)
    label(p, rect(6, 9, 9, 12), "fruit", 3, 2)
    return p


def cheese():
    p = Pic()
    p.put(poly([(2, 8), (7, 4), (14, 6), (13, 8)]), "gold", 3, 4)
    p.put(rect(2, 8, 13, 13), "gold", 2, 4)
    p.put(rect(2, 13, 13, 13), "amber", flat=2, outline=False)
    p.put(rect(13, 8, 13, 12), "amber", flat=2, outline=False)
    for x, y in [(4, 10), (8, 11), (10, 9), (6, 7)]:
        p.dot(x, y, "gold", 1)
    return p


def cloth():
    p = Pic()
    p.put(rect(2, 4, 13, 6), "azure", 3, 4)
    p.put(rect(3, 7, 14, 9), "azure", 2, 3)
    p.put(rect(2, 10, 13, 12), "azure", 1, 3)
    p.put(rect(2, 4, 3, 12), "cream", 3, 4, outline=False)
    for y in (5, 8, 11):
        p.dot(6, y, "azure", 4)
        p.dot(10, y, "azure", 4)
    return p


# ---- dried goods: a twine with two pieces on each of two strings -----------------------

COLS = (2, 9)


def slice_(p, x0, y0, rim, hi, lo, flesh, core):
    p.put(blob(x0 + 2, y0 + 2, 2, 2), rim, lo, hi)
    p.put(rect(x0 + 1, y0 + 1, x0 + 2, y0 + 2), flesh[0], flat=flesh[1], outline=False)
    if core:
        p.dot(x0 + 1, y0 + 1, core[0], core[1])
        p.dot(x0 + 2, y0 + 2, core[0], core[1])


def berry(p, x0, y0, ramp, hi, lo, spot=None):
    p.put(rect(x0, y0, x0 + 2, y0 + 2), ramp, lo, hi)
    p.dot(x0, y0, ramp, hi)
    if spot:
        p.dot(x0 + 2, y0 + 2, *spot)


def cap(p, x0, y0, shape, ramp, hi, lo, stem=("cream", 3)):
    if shape == "dome":
        p.put(union(rect(x0 + 1, y0, x0 + 2, y0), rect(x0, y0 + 1, x0 + 3, y0 + 1)), ramp, lo, hi)
        p.put(rect(x0 + 1, y0 + 2, x0 + 2, y0 + 3), stem[0], flat=stem[1])
    elif shape == "tall":
        p.put(union(rect(x0 + 1, y0, x0 + 2, y0), rect(x0, y0 + 1, x0 + 3, y0 + 2)), ramp, lo, hi)
        p.put(rect(x0 + 1, y0 + 3, x0 + 2, y0 + 3), stem[0], flat=stem[1])
        p.dot(x0 + 1, y0 + 1, ramp, 1)
        p.dot(x0 + 2, y0 + 2, ramp, 1)
    else:  # funnel
        p.put(union(rect(x0, y0, x0 + 3, y0), rect(x0 + 1, y0 + 1, x0 + 2, y0 + 3)), ramp, lo, hi)


DRIED = {
    "apple": ("slice", "fruit", 3, 2, ("cream", 4), ("bark", 3)),
    "apricot": ("slice", "wall", 4, 3, ("amber", 4), None),
    "orange": ("slice", "amber", 3, 2, ("gold", 4), ("amber", 2)),
    "peach": ("slice", "skin", 4, 3, ("cream", 4), ("amber", 3)),
    "melon": ("slice", "crop", 3, 2, ("meadow", 6), ("crop", 1)),
    "tomato": ("slice", "fruit", 3, 2, ("fruit", 4), ("fruit", 1)),
    "crab-apple": ("slice", "gold", 3, 2, ("cream", 4), ("amber", 1)),
    "pomegranate": ("slice", "cloth", 3, 2, ("fruit", 4), ("cloth", 1)),
    "wild-plum": ("slice", "root", 3, 2, ("root", 5), ("bark", 2)),
    "cherry": ("berry", "fruit", 3, 2, ("crop", 3)),
    "cranberry": ("berry", "fruit", 2, 1, ("fruit", 4)),
    "grape": ("berry", "root", 4, 2, ("root", 1)),
    "bramble-berry": ("berry", "paint", 3, 2, ("paint", 5)),
    "spice-berry": ("berry", "fruit", 4, 3, ("crop", 4)),
    "salmonberry": ("berry", "amber", 4, 3, ("amber", 1)),
    "rose-hip": ("hip", "amber", 3, 2),
    "hot-pepper": ("strip", "fruit", 3, 1),
    "cave-mushroom": ("cap", "dome", "shoal", 3, 1),
    "chanterelle": ("cap", "funnel", "amber", 4, 3),
    "field-mushroom": ("cap", "dome", "cream", 4, 3),
    "morel": ("cap", "tall", "bark", 4, 3),
    "snowcap": ("cap", "dome", "silver", 5, 4),
}


def dried(name):
    d = DRIED[name]
    p = Pic()
    p.put(rect(1, 2, 14, 2), "bark", flat=4, outline=False)
    p.dot(0, 2, "bark", 4)
    p.dot(15, 2, "bark", 4)
    for x0 in COLS:
        if d[0] == "strip":
            p.put(poly([(x0, 4), (x0 + 3, 4), (x0 + 3, 9), (x0 + 1, 12)]), d[1], d[3], d[2])
            p.dot(x0 + 1, 4, "crop", 3)
            p.dot(x0 + 2, 3, "crop", 2)
            continue
        for y0, k in ((3, 0), (9, 1)):
            if d[0] == "slice":
                slice_(p, x0, y0, d[1], d[2], d[3], d[4], d[5])
            elif d[0] == "berry":
                berry(p, x0, y0 + 1, d[1], d[2], d[3], d[4] if d[1] != "fruit" or name != "cherry" else None)
            elif d[0] == "hip":
                p.put(rect(x0, y0, x0 + 2, y0 + 3), d[1], d[3], d[2])
                p.dot(x0 + 1, y0 + 3, "bark", 2)
            else:
                cap(p, x0, y0, d[1], d[2], d[3], d[4])
        if name == "cherry":
            for y in (3, 9):
                p.dot(x0 + 1, y, "crop", 3)
        if d[0] == "slice":
            p.dot(x0 + 1, 8, "bark", 3)
    return p


# ---- dyes and tea ------------------------------------------------------------------------

DYES = {
    "blue": ("azure", 4, 3),
    "green": ("crop", 4, 3),
    "indigo": ("azure", 2, 1),
    "orange": ("wall", 4, 3),
    "pink": ("root", 5, 4),
    "purple": ("root", 3, 2),
    "red": ("fruit", 3, 2),
    "violet": ("limewash", 2, 1),
    "yellow": ("bloom", 2, 1),
}


def dye(name):
    ramp, hi, lo = DYES[name]
    p = Pic()
    p.put(poly([(3, 7), (12, 7), (13, 10), (12, 14), (3, 14), (2, 10)]), "stone", 2, 4)
    p.put(rect(3, 10, 12, 11), ramp, lo, hi, outline=False)
    p.put(blob(7.5, 6.5, 5, 2), ramp, lo, hi)
    p.dot(5, 6, ramp, hi)
    p.dot(10, 13, ramp, lo)
    return p


def green_tea():
    p = Pic()
    p.put(sub(rect(11, 7, 14, 12), rect(11, 8, 13, 11)), "cream", 3, 4)
    p.put(poly([(2, 7), (11, 7), (10, 14), (3, 14)]), "limewash", 3, 5)
    p.put(blob(6.5, 7, 4.2, 1.3), "crop", 3, 5)
    p.put(line([(4, 3), (6, 5)]), "leaf", flat=4)
    p.put(line([(8, 2), (9, 5)]), "leaf", flat=3)
    p.dot(4, 10, "crop", 4)
    return p


def build():
    ic = {}
    for k, f in [("beer", beer), ("cheese", cheese), ("cloth", cloth), ("honey", honey), ("jam", jam),
                 ("juice", juice), ("mayonnaise", mayonnaise), ("mead", mead), ("oil", oil),
                 ("pickles", pickles), ("wine", wine)]:
        ic["icon-artisan-" + k] = f()
    for n in DRIED:
        ic[f"icon-good-{n}-dried"] = dried(n)
    for n in DYES:
        ic[f"icon-good-{n}-dye"] = dye(n)
    ic["icon-good-green-tea"] = green_tea()
    return ic


def main():
    # FROZEN since the shape pass (I6b, 2026-12-07): the icon PNGs carry it; no --force.
    sys.exit("artisan-seed is FROZEN: the icon PNGs carry the shape pass (I6b) and are edited with px")
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    only = set(filter(None, a.only.split(",")))
    for key, p in build().items():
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
