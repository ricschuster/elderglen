"""forage-goods-seed: the forage goods item icons (package I9, note 115 Built), 16 by 16, one
PNG per key in art-source/icons-forage-goods/<key>.png (the key is the texture key,
`icon-good-milk`), on the shared palette. Structure only: silhouette, palette, light from the
top left, a dark outline per part, no ground shadow. Milk a glass bottle, goat milk a stoneware
jug with a handle, maple syrup a squat amber bottle with a leaf label, elderfruit a drooping
berry cluster, pale lichen a frilly patch on a twig, pondweed a wet strand with a drip, truffle
a knobbly lump with a marbled cut face.

Same method as dishes-seed.py (parts back to front, each outlined in its ramp's step 0, shaded
by position so the top left is lightest). FROZEN since the shape pass (I9b, 2026-12-07): the PNGs are the
source, edited with px; this script refuses to run.

    python3 art-source/icons-forage-goods/forage-goods-seed.py [--force] [--only icon-good-milk]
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

def milk():
    p = Pic()
    # cork or cloth cap, tied with a string
    p.put(rect(6, 1, 9, 3), "linen", 2, 4)
    p.dot(6, 3, "dirt", 2)
    p.dot(9, 3, "dirt", 2)
    # the glass bottle: neck and shoulders
    p.put(poly([(6, 4), (9, 4), (9, 6), (11, 8), (11, 14), (4, 14), (4, 8), (6, 6)]), "glass", 1, 3)
    # the cream body filling the belly
    p.put(rect(5, 8, 10, 13), "cream", 2, 4, outline=False)
    p.put(rect(6, 6, 9, 7), "cream", 3, 4, outline=False)
    p.dot(5, 8, "glass", 3)
    p.dot(5, 9, "glass", 3)
    return p


def goat_milk():
    p = Pic()
    # handle on the left, a loop of stoneware
    p.put(sub(blob(4.5, 9, 3.2, 3.6), blob(5.2, 9, 1.3, 1.8)), "wool", 2, 4)
    # body, shoulder, neck, lip
    p.put(blob(9, 10, 5.2, 4.6), "wool", 2, 5)
    p.put(rect(7, 3, 11, 6), "wool", 2, 5)
    p.put(rect(6, 2, 12, 3), "wool", 3, 5)
    # a dark mouth and a cork
    p.put(rect(8, 1, 10, 2), "dirt", 2, 4)
    # a sage band with a cream goat tag
    p.put(rect(5, 10, 13, 11), "sage", 2, 4, outline=False)
    p.put(poly([(8, 11), (11, 11), (11, 14), (8, 14)]), "cream", 3, 4)
    p.dot(9, 12, "bark", 2)
    p.dot(10, 12, "bark", 2)
    p.dot(9, 13, "bark", 2)
    return p


def maple_syrup():
    p = Pic()
    p.put(rect(6, 1, 9, 3), "dirt", 2, 4)  # cork
    p.put(poly([(6, 4), (9, 4), (9, 6), (12, 8), (12, 14), (3, 14), (3, 8), (6, 6)]), "amber", 1, 4)
    p.dot(4, 8, "glass", 3)
    p.dot(4, 9, "glass", 3)
    # a cream label with a red maple leaf
    p.put(rect(5, 9, 10, 13), "cream", 3, 4)
    p.put(poly([(7, 10), (8, 10), (9, 11), (8, 12), (7, 12), (6, 11)]), "fruit", 2, 3, outline=False)
    p.dot(7, 11, "fruit", 4)
    p.dot(7, 13, "bark", 3)
    return p


def elderfruit():
    p = Pic()
    stem = [((8, 0), (8, 3)), ((8, 3), (3, 4)), ((8, 3), (8, 5)), ((8, 3), (13, 4)),
            ((3, 4), (3, 7)), ((8, 5), (6, 8)), ((8, 5), (10, 8)), ((13, 4), (13, 7)),
            ((6, 8), (5, 10)), ((10, 8), (11, 10))]
    for a, b in stem:
        p.put(line([a, b]), "cloth", 2, 3, outline=False, flat=3)
    for cx, cy in [(3, 8.5), (13, 8.5), (8, 7.5), (6, 11.5), (10, 11.5), (4, 13.5), (12, 13.5), (8, 14)]:
        p.put(blob(cx, cy, 1.5, 1.5), "root", 2, 4)
    for x, y in [(3, 8), (13, 8), (8, 7), (6, 11), (10, 11), (4, 13), (12, 13), (8, 13)]:
        p.dot(x, y, "root", 5)
    return p


def pale_lichen():
    p = Pic()
    p.put(line([(0, 14), (15, 5)], 2), "bark", 2, 4)  # the twig
    p.dot(13, 3, "bark", 3)
    p.dot(14, 4, "bark", 3)
    p.put(line([(3, 11), (1, 9)]), "bark", 3, 3, outline=False, flat=3)
    # the frilly patch: overlapping lobes with a ragged edge
    lobes = [(8, 8, 5.4, 3.6), (4.5, 8.5, 2.6, 2.4), (11.5, 8, 2.8, 2.6), (7, 5.2, 2.6, 2.0),
             (10, 11.2, 2.6, 2.0), (5.5, 11.2, 2.4, 1.8), (13, 10.5, 1.6, 1.5)]
    p.put(union(*[blob(*b) for b in lobes]), "sage", 2, 4)
    for x, y in [(6, 7), (9, 6), (11, 8), (5, 10), (8, 10), (12, 10), (7, 8), (10, 9)]:
        p.dot(x, y, "sage", 4 if (x + y) % 2 else 3)
    p.dot(8, 7, "wool", 5)
    p.dot(10, 7, "sage", 2)
    p.dot(6, 9, "sage", 2)
    p.dot(9, 11, "sage", 2)
    return p


def pondweed():
    p = Pic()
    ox = [(7, 0), (8, 2), (7, 4), (8, 6), (7, 8), (8, 10), (7, 12)]
    for a, b in zip(ox, ox[1:]):
        p.put(line([a, b]), "crop", 2, 3, outline=False, flat=3)
    # oval leaves in pairs of alternating sides
    for cx, cy, rx, ry in [(4.5, 3, 2.4, 1.5), (11, 4.8, 2.6, 1.5), (4.3, 7.6, 2.6, 1.5),
                           (11, 9.4, 2.6, 1.5), (4.6, 11.4, 2.4, 1.5)]:
        p.put(blob(cx, cy, rx, ry), "leaf", 2, 5)
    for x, y in [(4, 3), (10, 5), (4, 8), (10, 9), (4, 11)]:
        p.dot(x, y, "leaf", 6)
    # the wet drip falling from the tip
    p.put(poly([(7, 13), (8, 13), (8, 14), (7, 14)]), "water", 3, 5)
    p.put(rect(7, 14, 8, 15), "water", 3, 6)
    p.dot(11, 12, "water", 6)
    p.dot(11, 13, "water", 5)
    return p


def truffle():
    p = Pic()
    lumps = [(7.5, 9, 5.8, 4.8), (4, 10.5, 3, 2.8), (10, 5.8, 3.4, 3.0), (12, 10.5, 2.8, 3.0),
             (6, 5.5, 2.8, 2.4)]
    p.put(union(*[blob(*b) for b in lumps]), "bark", 1, 4)
    for x, y in [(4, 8), (6, 5), (8, 12), (2, 11), (12, 4)]:
        p.dot(x, y, "bark", 2)
    for x, y in [(5, 7), (7, 4), (3, 10)]:
        p.dot(x, y, "bark", 5)
    # the cut face, a pale ellipse with marbled veins
    p.put(blob(9.5, 10, 3.6, 3.8), "wool", 4, 5)
    p.put(line([(7, 9), (9, 8), (11, 9)]), "bark", 4, 4, outline=False, flat=4)
    p.put(line([(8, 12), (10, 11), (12, 12)]), "bark", 4, 4, outline=False, flat=4)
    p.put(line([(9, 8), (9, 13)]), "bark", 4, 4, outline=False, flat=3)
    p.dot(11, 10, "cream", 3)
    p.dot(8, 10, "cream", 3)
    return p


def build():
    ic = {}
    ic["icon-good-elderfruit"] = elderfruit()
    ic["icon-good-goat-milk"] = goat_milk()
    ic["icon-good-maple-syrup"] = maple_syrup()
    ic["icon-good-milk"] = milk()
    ic["icon-good-pale-lichen"] = pale_lichen()
    ic["icon-good-pondweed"] = pondweed()
    ic["icon-good-truffle"] = truffle()
    return ic


def main():
    # FROZEN since the shape pass (I9b, 2026-12-07): the icon PNGs carry it; no --force.
    sys.exit("forage-goods-seed is FROZEN: the icon PNGs carry the shape pass (I9b) and are edited with px")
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
