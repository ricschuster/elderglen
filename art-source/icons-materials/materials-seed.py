"""materials-seed: the materials item icons (package I5, note 115 Built), 16 by 16, one PNG per
key in art-source/icons-materials/<key>.png (the key is the texture key, `icon-wood`), on the
shared palette. Structure only: silhouette, palette, light from the top left, a dark outline per
part. Fertilizers are dirt coloured sacks with a tier band (basic `stone`, quality `amber`, speed
`sage`); retaining soils are terracotta pots of dark soil with tier flecks; the rest by name.

Same method as tools-seed.py (parts back to front, each outlined in its ramp's step 0, shaded
by position so the top left is lightest). FROZEN since the shape pass (I5b, 2026-12-07): the PNGs are the source, edited with px;
this script refuses to run.

    python3 art-source/icons-materials/materials-seed.py [--force] [--only icon-wood,icon-sap]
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


# ---- the materials -----------------------------------------------------------------------

def sack(tier):
    p = Pic()
    p.put(poly([(3, 1), (7, 2), (12, 1), (11, 4), (5, 4)]), "dirt", 2, 4)  # the gathered top
    p.put(poly([(5, 4), (11, 4), (13, 7), (14, 11), (12, 14), (4, 14), (2, 11), (3, 7)]), "dirt", 1, 4)
    p.put(rect(5, 4, 10, 4), "bark", flat=2)  # the tie
    p.put(rect(5, 8, 10, 11), tier, 1, 4)  # the tier label
    p.dot(5, 8, tier, 4)
    return p


def pot_soil(fleck=None):
    p = Pic()
    p.put(poly([(3, 7), (13, 7), (12, 14), (4, 14)]), "roof", 1, 4)
    p.put(rect(2, 5, 13, 7), "roof", 2, 5)  # the rim
    p.put(rect(3, 3, 12, 5), "soil", 1, 4)  # the soil heaped over it
    p.put(rect(5, 2, 10, 3), "soil", 2, 4)
    for x, y in fleck or []:
        p.dot(x, y, "amber", 4)
    return p


def logs(hard):
    p = Pic()
    if not hard:
        for y0, y1 in [(2, 7), (9, 14)]:
            cy = (y0 + y1 + 1) / 2
            p.put(rect(5, y0, 13, y1), "bark", 2, 4)
            p.put(blob(5, cy, 2.6, 3.0), "timber", 1, 4)
            p.dot(5, int(cy - 0.5), "timber", 2)
            p.dot(9, y0 + 1, "bark", 5)
            p.dot(11, y1 - 1, "bark", 1)
        return p
    p.put(rect(5, 3, 14, 13), "bark", 1, 3)
    p.put(blob(5, 8, 3.2, 5.2), "timber", 1, 3)
    for r in (1.0, 2.2):  # growth rings, dark on the cut end
        ring = blob(5, 8, r + 0.9, r * 1.6 + 0.9) & ~blob(5, 8, r, r * 1.6)
        p.idx[ring & (p.idx != 0) & (p.idx != I("bark", 0))] = I("timber", 1)
    p.dot(5, 8, "timber", 2)
    p.dot(9, 5, "bark", 3)
    p.dot(11, 10, "bark", 1)
    p.dot(12, 6, "bark", 3)
    return p


def sap():
    p = Pic()
    p.put(poly([(8, 1), (11, 6), (12, 9), (11, 13), (8, 14), (5, 13), (4, 9), (5, 6)]), "amber", 1, 4)
    p.dot(6, 9, "gold", 4)
    p.dot(6, 10, "gold", 3)
    p.dot(7, 7, "gold", 4)
    return p


def fiber():
    p = Pic()
    for k, (a, b) in enumerate([((3, 13), (11, 3)), ((5, 14), (13, 4)), ((4, 14), (12, 5))]):
        p.put(line([a, b], 2), "cream", 2, 4, outline=(k == 0))
    p.put(line([(4, 13), (12, 4)]), "cream", flat=4, outline=False)
    p.put(rect(6, 7, 9, 10) & ~rect(6, 7, 6, 7) & ~rect(9, 10, 9, 10), "bark", 2, 4)  # the tie
    p.dot(2, 14, "cream", 3)
    p.dot(12, 2, "cream", 3)
    return p


def hay():
    p = Pic()
    for x, y in [(4, 2), (7, 1), (10, 2), (12, 3)]:
        p.put(line([(x, y), (x + (1 if x < 8 else -1), 6)]), "gold", flat=3, outline=False)
    p.put(poly([(3, 5), (13, 5), (14, 13), (2, 13)]), "gold", 1, 4)
    for x in (5, 8, 11):
        p.dot(x, 7, "gold", 1)
        p.dot(x + 1, 11, "gold", 2)
    p.put(rect(2, 8, 13, 9), "bark", 2, 4)
    return p


def skein(ramp, wrap, glint=False):
    p = Pic()
    ring = sub(blob(8, 8, 6.2, 5.2), blob(8, 8, 2.2, 1.6))
    p.put(ring, ramp, 1, 5 if ramp == "silver" else 4)
    p.put(line([(3, 10), (13, 6)]), wrap, flat=2, outline=False)
    p.put(line([(4, 6), (12, 10)]), wrap, flat=2, outline=False)
    p.idx[(p.idx == 0) & blob(8, 8, 2.2, 1.6)] = 0
    if glint:
        p.dot(6, 4, "azure", 4)
        p.dot(11, 12, "azure", 4)
        p.dot(13, 3, "linen", 4)
        p.dot(2, 12, "linen", 4)
    return p


def moss():
    p = Pic()
    m = union(blob(5.5, 9, 3.6, 3.4), blob(10, 8.5, 4, 3.8), blob(8, 6.5, 3.4, 3), blob(8, 11, 5.5, 3))
    p.put(m, "leaf", 2, 5)
    for x, y in [(5, 8), (9, 6), (11, 9), (7, 10), (4, 11), (12, 11)]:
        p.dot(x, y, "crop", 5 if y < 9 else 3)
    for x, y in [(8, 9), (10, 11), (6, 12)]:
        p.dot(x, y, "leaf", 2)
    return p


def moth_dust():
    p = Pic()
    p.put(blob(8, 10, 4.8, 4.4), "glass", 1, 3)
    p.put(rect(7, 4, 8, 6), "glass", 1, 3)
    p.put(rect(6, 2, 9, 4), "timber", 1, 3)
    m = blob(8, 10, 3.6, 3.4) & (np.mgrid[0:S, 0:S][0] >= 10)
    p.idx[m] = I("cream", 3)
    p.idx[m & (np.mgrid[0:S, 0:S][0] == 10)] = I("cream", 4)
    p.dot(7, 9, "linen", 4)
    p.dot(9, 8, "linen", 4)
    p.dot(6, 8, "cream", 4)
    return p


def oak_resin():
    p = Pic()
    p.put(poly([(4, 7), (7, 4), (11, 5), (13, 8), (12, 12), (8, 13), (5, 12)]), "amber", 1, 4)
    p.put(poly([(8, 12), (11, 11), (13, 13), (10, 14)]), "bark", 2, 4)  # a chip of bark
    p.dot(6, 6, "gold", 4)
    p.dot(7, 6, "gold", 3)
    p.dot(5, 8, "gold", 3)
    p.dot(10, 8, "amber", 1)
    return p


def pine_tar():
    p = Pic()
    p.put(poly([(3, 6), (13, 6), (14, 9), (13, 14), (3, 14), (2, 9)]), "stone", 1, 4)
    p.put(blob(8, 6, 5.4, 1.8), "bark", 0, 1)  # the tar surface
    p.put(line([(6, 7), (6, 10)]), "bark", flat=0, outline=False)
    p.dot(10, 8, "stone", 4)
    p.dot(4, 9, "stone", 4)
    p.dot(5, 8, "stone", 4)
    return p


def wax():
    p = Pic()
    top = poly([(2, 6), (9, 3), (14, 5), (7, 8)])
    left = poly([(2, 6), (7, 8), (7, 14), (2, 12)])
    right = poly([(7, 8), (14, 5), (14, 11), (7, 14)])
    p.put(union(top, left, right), "cream", flat=0)
    p.idx[top] = I("cream", 4)
    p.idx[sub(left, top)] = I("cream", 3)
    p.idx[sub(right, top | left)] = I("cream", 2)
    p.dot(4, 6, "linen", 4)
    p.dot(10, 4, "linen", 4)
    p.dot(4, 8, "linen", 4)
    return p


def feather():
    p = Pic()
    p.put(poly([(3, 13), (3, 7), (6, 3), (12, 2), (13, 3), (11, 8), (6, 12)]), "linen", 1, 4)
    p.put(line([(3, 13), (12, 3)]), "cream", flat=2, outline=False)
    p.put(line([(2, 14), (3, 13)]), "cream", flat=3, outline=False)
    p.dot(6, 6, "linen", 3)
    p.dot(5, 9, "linen", 3)
    p.dot(9, 7, "linen", 2)
    return p


def bat_wing():
    p = Pic()
    p.put(poly([(2, 4), (7, 2), (14, 4), (13, 13), (11, 10), (9, 13), (7, 10), (5, 13), (3, 9)]),
          "wool", 1, 3)
    for a, b in [((2, 4), (5, 12)), ((2, 4), (8, 11)), ((2, 4), (11, 11)), ((2, 4), (13, 5))]:
        p.put(line([a, b]), "wool", flat=1, outline=False)
    p.put(rect(1, 3, 2, 5), "wool", 3, 5)  # the thumb claw
    return p


def glass_bead():
    p = Pic()
    p.put(blob(8, 8, 5, 5), "azure", 1, 4)
    p.dot(8, 8, "azure", 0)
    p.dot(7, 8, "azure", 1)
    p.dot(9, 8, "azure", 1)
    p.dot(5, 6, "linen", 4)
    p.dot(6, 5, "linen", 4)
    p.dot(5, 7, "linen", 3)
    return p


def brass_button():
    p = Pic()
    p.put(blob(8, 8, 5.2, 5.2), "gold", 1, 4)
    p.put(blob(8, 8, 3.2, 3.2), "gold", 1, 3, outline=False)
    for x, y in [(7, 7), (9, 7), (7, 9), (9, 9)]:
        p.dot(x, y, "gold", 0)
    p.dot(5, 5, "linen", 4)
    p.dot(6, 4, "gold", 4)
    return p


def bug_meat():
    p = Pic()
    p.put(poly([(3, 6), (6, 3), (11, 3), (14, 7), (13, 12), (8, 14), (4, 12)]), "fruit", 1, 4)
    p.put(line([(5, 8), (9, 6), (12, 8)]), "cream", flat=4, outline=False)
    p.put(line([(5, 11), (9, 10)]), "cream", flat=3, outline=False)
    p.dot(6, 5, "linen", 3)
    p.dot(7, 4, "fruit", 4)
    p.put(line([(13, 12), (15, 14)]), "bark", flat=2, outline=False)
    p.put(line([(3, 12), (1, 14)]), "bark", flat=2, outline=False)
    return p


def driftwood():
    p = Pic()
    main = line([(2, 13), (13, 4)], 2)
    fork = line([(7, 9), (11, 13)], 2)
    twig = line([(10, 6), (11, 2)])
    p.put(union(main, fork, twig), "cream", 2, 4)
    for x, y in [(4, 12), (8, 9), (10, 6)]:
        p.dot(x, y, "timber", 2)
    p.dot(12, 12, "timber", 2)
    p.dot(13, 4, "linen", 4)
    return p


def ice_shard():
    p = Pic()
    p.put(poly([(7, 1), (11, 6), (10, 14), (5, 14), (3, 7)]), "shoal", 1, 4)
    p.put(poly([(12, 8), (14, 13), (11, 13)]), "shoal", 1, 4)
    p.put(line([(6, 4), (5, 10)]), "linen", flat=4, outline=False)
    p.dot(7, 6, "linen", 3)
    p.dot(12, 10, "linen", 3)
    return p


def build():
    ic = {}
    ic["icon-basic-fertilizer"] = sack("stone")
    ic["icon-quality-fertilizer"] = sack("amber")
    ic["icon-speed-fertilizer"] = sack("sage")
    ic["icon-basic-retaining-soil"] = pot_soil()
    ic["icon-quality-retaining-soil"] = pot_soil([(5, 4), (9, 3), (7, 5), (10, 4)])
    ic["icon-wood"] = logs(False)
    ic["icon-hardwood"] = logs(True)
    ic["icon-sap"] = sap()
    ic["icon-fiber"] = fiber()
    ic["icon-good-hay"] = hay()
    ic["icon-good-wool"] = skein("linen", "cream")
    ic["icon-good-moonwool"] = skein("silver", "azure", glint=True)
    ic["icon-good-moss"] = moss()
    ic["icon-good-moth-dust"] = moth_dust()
    ic["icon-good-oak-resin"] = oak_resin()
    ic["icon-good-pine-tar"] = pine_tar()
    ic["icon-good-wax"] = wax()
    ic["icon-good-feather"] = feather()
    ic["icon-good-bat-wing"] = bat_wing()
    ic["icon-good-glass-bead"] = glass_bead()
    ic["icon-good-brass-button"] = brass_button()
    ic["icon-good-bug-meat"] = bug_meat()
    ic["icon-good-driftwood"] = driftwood()
    ic["icon-good-ice-shard"] = ice_shard()
    return ic


def main():
    # FROZEN since the shape pass (I5b, 2026-12-07): the icon PNGs carry it; no --force.
    sys.exit("materials-seed is FROZEN: the icon PNGs carry the shape pass (I5b) and are edited with px")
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
