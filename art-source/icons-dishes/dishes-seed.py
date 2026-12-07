"""dishes-seed: the dishes item icons (package I7, note 115 Built), 16 by 16, one PNG per
key in art-source/icons-dishes/<key>.png (the key is the texture key, `icon-good-bread`), on the
shared palette. Structure only: silhouette, palette, light from the top left, a dark outline per
part. Families share forms: soups and stews in one `azure` glazed bowl seen from above, plated
dishes on one `cream` plate, baked goods without a plate, a cup for the tea, vials and a wrapped
treat for the forge goods, plain eggs, whole fruit with a stem and a leaf.

Same method as materials-seed.py (parts back to front, each outlined in its ramp's step 0,
shaded by position so the top left is lightest). FROZEN since the shape pass (I7b, 2026-12-07): the PNGs are the source, edited with px;
this script refuses to run.

    python3 art-source/icons-dishes/dishes-seed.py [--force] [--only icon-good-bread,icon-apple]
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


# ---- the dishes --------------------------------------------------------------------------

def bowl(ramp, lo, hi, chunks=(), dots=()):
    """The shared soup bowl: a glazed azure bowl seen from slightly above, the contents' colour
    in an ellipse at the top, `chunks` (masks as (mask, ramp, lo, hi)) and `dots` on it."""
    p = Pic()
    p.put(poly([(2, 7), (13, 7), (12, 12), (10, 14), (5, 14), (3, 12)]), "azure", 1, 4)
    p.put(blob(8, 7, 6.5, 3.5), "azure", 2, 4)  # the rim
    p.put(blob(8, 7.2, 5, 2.4), ramp, lo, hi)  # the contents
    for m, r, a, b in chunks:
        p.put(m, r, a, b, outline=False)
    for x, y, r, s in dots:
        p.dot(x, y, r, s)
    p.dot(4, 10, "azure", 4)  # a glaze highlight
    return p


def plate():
    p = Pic()
    p.put(blob(8, 10, 7, 4.5), "cream", 2, 4)
    p.put(blob(8, 10, 4.8, 2.8), "cream", 3, 3, outline=False, flat=3)  # the well
    return p


def algae_soup():
    return bowl("leaf", 2, 4, dots=[(6, 6, "leaf", 5), (9, 7, "leaf", 6), (10, 6, "crop", 4),
                                   (7, 8, "crop", 3), (5, 7, "leaf", 2)])


def fisher_stew():
    p = bowl("dirt", 2, 3, dots=[(10, 7, "amber", 3), (6, 8, "gold", 3)])
    p.put(poly([(5, 5), (8, 5), (9, 7), (8, 8), (5, 8)]), "shoal", 2, 4, outline=True)
    p.dot(10, 6, "shoal", 2)
    p.dot(10, 7, "shoal", 3)
    p.dot(6, 6, "linen", 4)
    return p


def mushroom_stew():
    p = bowl("bark", 3, 4)
    for cx in (6, 10):
        p.put(rect(cx, 7, cx, 8), "cream", 3, 4, outline=False)
        p.put(blob(cx + 0.5, 6.2, 2.3, 1.5), "roof", 2, 5)
    p.dot(8, 8, "leaf", 5)
    return p


def pumpkin_soup():
    p = bowl("amber", 2, 4)
    p.put(line([(5, 7), (7, 6), (9, 7), (11, 6)]), "cream", flat=4, outline=False)
    p.dot(8, 8, "gold", 3)
    p.dot(10, 8, "leaf", 5)
    return p


def harvest_hotpot():
    p = bowl("roof", 2, 3)
    p.put(rect(4, 5, 5, 6), "gold", 2, 4)
    p.put(rect(7, 6, 8, 7), "amber", 2, 4)
    p.put(rect(10, 5, 11, 6), "leaf", 3, 5)
    p.put(rect(6, 8, 7, 8), "root", 3, 4, outline=False)
    p.dot(10, 8, "gold", 3)
    p.dot(9, 6, "linen", 4)
    return p


def fried_egg():
    p = plate()
    p.put(union(blob(7.5, 9, 4.2, 3), blob(10.5, 10, 2.4, 1.8)), "linen", 3, 4)
    p.put(blob(7, 8.6, 1.8, 1.6), "gold", 2, 4)
    p.dot(6, 8, "gold", 4)
    return p


def hearty_omelette():
    p = plate()
    p.put(poly([(3, 10), (4, 7), (8, 6), (12, 7), (13, 10), (11, 12), (5, 12)]), "gold", 2, 4)
    p.put(line([(4, 9), (8, 8), (12, 9)]), "gold", flat=1, outline=False)
    p.dot(6, 7, "leaf", 4)
    p.dot(10, 11, "leaf", 4)
    p.dot(9, 7, "fruit", 3)
    return p


def innkeepers_roast():
    p = plate()
    p.put(union(blob(8, 8.5, 4.5, 3.3), rect(11, 9, 13, 10)), "roof", 2, 4)
    p.put(line([(5, 7), (8, 9)]), "roof", flat=1, outline=False)
    p.put(line([(7, 6), (10, 8)]), "roof", flat=1, outline=False)
    p.put(rect(12, 9, 13, 10), "cream", 3, 4)  # the bone end
    p.dot(5, 11, "leaf", 4)
    p.dot(6, 11, "leaf", 5)
    return p


def cheese_melt():
    p = plate()
    p.put(rect(4, 6, 11, 11), "dirt", 1, 4)
    p.put(poly([(4, 7), (11, 7), (11, 10), (9, 10), (9, 12), (7, 12), (7, 10), (4, 10)]), "gold", 2, 4)
    p.dot(6, 8, "gold", 4)
    return p


def baked_potato():
    p = plate()
    p.put(blob(8, 9, 5.3, 3.4), "bark", 3, 5)
    p.put(blob(8, 7.4, 3, 1.1), "cream", 3, 4)  # the split top
    p.put(rect(7, 7, 8, 7), "gold", 3, 4, outline=False)  # a pat of butter
    p.dot(5, 10, "bark", 3)
    p.dot(10, 10, "bark", 3)
    return p


def mayo_slaw():
    p = plate()
    p.put(blob(8, 8.5, 4.8, 3.3), "cream", 3, 4)
    for x, y, r, s in [(6, 7, "sage", 3), (9, 6, "amber", 3), (10, 9, "sage", 2), (7, 10, "amber", 3), (5, 9, "sage", 3), (8, 8, "sage", 4)]:
        p.dot(x, y, r, s)
    return p


def garden_salad():
    p = plate()
    p.put(blob(8, 8.5, 5, 3.5), "leaf", 3, 5)
    p.put(rect(5, 6, 6, 7), "fruit", 2, 4, outline=True)
    p.put(rect(9, 8, 10, 9), "fruit", 2, 4, outline=True)
    p.dot(8, 6, "gold", 3)
    p.dot(7, 10, "crop", 4)
    return p


def bread():
    p = Pic()
    p.put(blob(8, 9.5, 6.5, 4.5), "amber", 2, 4)
    for x in (4, 7, 10):
        p.put(line([(x, 7), (x + 2, 10)]), "dirt", flat=4, outline=False)
    p.put(rect(5, 13, 11, 13), "amber", 1, 1, outline=False, flat=1)
    return p


def honey_cake():
    p = Pic()
    p.put(rect(3, 7, 12, 13), "dirt", 1, 4)
    p.put(rect(3, 10, 12, 10), "gold", flat=3, outline=False)  # the filling
    p.put(poly([(2, 6), (13, 6), (13, 8), (11, 8), (11, 10), (9, 8), (4, 8), (4, 9), (3, 9), (2, 8)]), "amber", 2, 4)
    p.put(blob(8, 4, 1.6, 1.4), "amber", 3, 4)  # a drop of honey on top
    p.dot(5, 7, "gold", 4)
    return p


def market_pie():
    p = Pic()
    p.put(blob(8, 9, 7, 5), "dirt", 2, 4)
    p.put(blob(8, 9, 5, 3.4), "fruit", 1, 3, outline=True)
    for a, b in [((4, 8), (10, 12)), ((7, 6), (12, 11)), ((4, 11), (8, 6)), ((8, 12), (12, 7))]:
        p.put(line([a, b]), "dirt", flat=3, outline=False)
    p.put(line([(4, 9), (12, 9)]), "dirt", flat=3, outline=False)
    return p


def inn_custard():
    p = Pic()
    p.put(poly([(3, 8), (13, 8), (12, 13), (4, 13)]), "cream", 2, 4)
    p.put(blob(8, 8, 5.5, 2.8), "cream", 3, 4)
    p.put(blob(8, 8, 4, 1.9), "gold", 3, 4)
    p.dot(7, 8, "amber", 3)
    p.dot(10, 7, "amber", 3)
    return p


def herb_tea():
    p = Pic()
    p.put(blob(8, 13, 6.5, 1.5), "cream", 2, 4)  # the saucer
    p.put(union(line([(11, 7), (13, 7), (13, 10), (10, 11)], 2)), "cream", flat=3)  # the handle
    p.put(poly([(3, 5), (11, 5), (10, 12), (4, 12)]), "azure", 1, 4)
    p.put(blob(7, 5, 4, 1.4), "azure", 3, 4)
    p.put(blob(7, 5, 3, 0.9), "leaf", 3, 4, outline=True)
    p.dot(9, 3, "linen", 4)
    p.dot(8, 2, "linen", 3)
    return p


def vial(liquid, lo, hi, tall=False):
    p = Pic()
    if tall:
        body = poly([(5, 6), (10, 6), (11, 8), (11, 12), (10, 14), (5, 14), (4, 12), (4, 8)])
    else:
        body = blob(8, 10, 5, 4)
    p.put(rect(7, 4, 8, 6), "glass", 1, 3)
    p.put(body, "glass", 1, 3)
    p.put(sub(body, rect(0, 0, 15, 8 if tall else 7)) | (rect(5, 8, 10, 12) & body if tall else np.zeros((S, S), bool)), liquid, lo, hi, outline=False)
    p.put(rect(7, 2, 8, 3), "bark", 3, 4)  # the cork
    p.dot(5, 9, "linen", 4)
    return p


def life_elixir():
    p = vial("fruit", 2, 4)
    p.dot(9, 11, "linen", 3)
    p.dot(10, 6, "linen", 4)
    p.dot(11, 5, "linen", 3)
    return p


def oil_of_garlic():
    p = vial("gold", 2, 4, tall=True)
    p.put(blob(8, 11, 1.8, 1.8), "cream", 3, 4)
    p.dot(8, 9, "cream", 2)
    return p


def miners_treat():
    p = Pic()
    p.put(poly([(1, 5), (4, 7), (4, 10), (1, 12)]), "cream", 2, 4)
    p.put(poly([(14, 5), (11, 7), (11, 10), (14, 12)]), "cream", 2, 4)
    p.put(rect(4, 5, 11, 12), "amber", 1, 4)
    p.put(rect(4, 8, 11, 9), "stone", 2, 3, outline=False)
    p.dot(5, 6, "gold", 4)
    return p


def egg(r, lo, hi, rx, ry):
    p = Pic()
    p.put(blob(8, 9, rx, ry), r, lo, hi)
    p.dot(6, 6 if ry < 5.3 else 5, "linen", 4)
    return p


def frost_berry():
    p = Pic()
    for cx, cy in [(5, 10), (11, 10), (8, 6)]:
        p.put(blob(cx, cy, 3.2, 3.2), "azure", 1, 4)
        p.dot(cx - 1, cy - 1, "linen", 4)
    p.put(rect(8, 2, 9, 3), "leaf", 3, 5)
    p.dot(13, 5, "linen", 4)
    p.dot(2, 6, "linen", 3)
    return p


def tea_leaf():
    p = Pic()
    p.put(poly([(2, 12), (5, 5), (11, 2), (13, 4), (11, 10), (5, 13)]), "leaf", 2, 5)
    p.put(line([(3, 12), (11, 4)]), "leaf", flat=2, outline=False)
    p.put(line([(5, 10), (7, 9)]), "leaf", flat=3, outline=False)
    p.put(line([(7, 8), (9, 6)]), "leaf", flat=3, outline=False)
    p.put(line([(1, 13), (3, 12)]), "bark", flat=3)
    return p


def apple():
    p = Pic()
    body = union(blob(5.8, 9.5, 3.8, 4.6), blob(10.2, 9.5, 3.8, 4.6))
    body[4:6, 7:9] = False
    p.put(body, "fruit", 1, 3)
    p.dot(5, 8, "fruit", 4)
    p.dot(5, 9, "fruit", 4)
    p.put(rect(8, 2, 8, 4), "bark", flat=3)
    p.put(poly([(9, 3), (12, 1), (13, 3), (10, 4)]), "leaf", 3, 5)
    return p


def apricot():
    p = Pic()
    p.put(blob(8, 9.5, 5, 4.7), "amber", 2, 4)
    p.put(line([(8, 6), (9, 9), (8, 14)]), "amber", flat=1, outline=False)
    p.dot(4, 10, "fruit", 3)
    p.dot(5, 11, "fruit", 3)
    p.dot(5, 7, "gold", 4)
    p.put(rect(8, 2, 8, 4), "bark", flat=3)
    p.put(poly([(9, 3), (12, 2), (12, 4), (10, 5)]), "leaf", 3, 5)
    return p


def cherry():
    p = Pic()
    p.put(line([(4, 10), (7, 5), (9, 2)]), "bark", flat=3, outline=False)
    p.put(line([(11, 10), (10, 5), (9, 2)]), "bark", flat=3, outline=False)
    p.put(poly([(9, 2), (12, 1), (14, 3), (11, 4)]), "leaf", 3, 5)
    for cx in (5, 11):
        p.put(blob(cx, 11.5, 3, 3), "cloth", 2, 4)
        p.dot(cx - 1, 10, "linen", 4)
    return p


def orange():
    p = Pic()
    p.put(blob(8, 9, 6, 5.6), "amber", 2, 4)
    for x, y in [(5, 8), (9, 7), (7, 10), (11, 10), (5, 12), (9, 12), (11, 8)]:
        p.dot(x, y, "amber", 2)
    p.dot(5, 6, "gold", 4)
    p.put(rect(8, 2, 8, 3), "bark", flat=3)
    p.put(poly([(9, 3), (13, 2), (13, 4), (10, 5)]), "leaf", 3, 5)
    return p


def peach():
    p = Pic()
    body = union(blob(5.8, 9.5, 3.8, 4.6), blob(10.2, 9.5, 3.8, 4.6))
    p.put(body, "amber", 3, 4)
    p.put(line([(8, 4), (9, 8), (8, 14)]), "amber", flat=2, outline=False)
    p.put(blob(11, 11, 2.5, 3), "fruit", 3, 3, outline=False, flat=3)
    p.dot(5, 8, "gold", 4)
    p.put(rect(8, 2, 8, 4), "bark", flat=3)
    p.put(poly([(9, 3), (13, 1), (14, 3), (10, 4)]), "leaf", 3, 5)
    return p


def pomegranate():
    p = Pic()
    p.put(blob(8, 9.5, 5.6, 5), "cloth", 2, 4)
    p.put(poly([(5, 5), (6, 3), (7, 4), (8, 2), (9, 4), (10, 3), (11, 5)]), "bark", 2, 4)
    p.dot(5, 8, "cloth", 5)
    p.dot(5, 9, "cloth", 5)
    p.dot(10, 12, "cloth", 1)
    p.put(poly([(12, 3), (14, 2), (14, 3), (13, 4)]), "leaf", 3, 5)
    return p


def build():
    ic = {}
    ic["icon-good-algae-soup"] = algae_soup()
    ic["icon-good-fisher-stew"] = fisher_stew()
    ic["icon-good-mushroom-stew"] = mushroom_stew()
    ic["icon-good-pumpkin-soup"] = pumpkin_soup()
    ic["icon-good-harvest-hotpot"] = harvest_hotpot()
    ic["icon-good-fried-egg"] = fried_egg()
    ic["icon-good-hearty-omelette"] = hearty_omelette()
    ic["icon-good-innkeepers-roast"] = innkeepers_roast()
    ic["icon-good-cheese-melt"] = cheese_melt()
    ic["icon-good-baked-potato"] = baked_potato()
    ic["icon-good-mayo-slaw"] = mayo_slaw()
    ic["icon-good-garden-salad"] = garden_salad()
    ic["icon-good-bread"] = bread()
    ic["icon-good-honey-cake"] = honey_cake()
    ic["icon-good-market-pie"] = market_pie()
    ic["icon-good-inn-custard"] = inn_custard()
    ic["icon-good-herb-tea"] = herb_tea()
    ic["icon-forge-life-elixir"] = life_elixir()
    ic["icon-forge-miners-treat"] = miners_treat()
    ic["icon-forge-oil-of-garlic"] = oil_of_garlic()
    ic["icon-good-egg"] = egg("cream", 2, 4, 4.2, 5.2)
    ic["icon-good-duck-egg"] = egg("sage", 2, 4, 5, 5.6)
    ic["icon-good-frost-berry"] = frost_berry()
    ic["icon-good-tea-leaf"] = tea_leaf()
    ic["icon-apple"] = apple()
    ic["icon-apricot"] = apricot()
    ic["icon-cherry"] = cherry()
    ic["icon-orange"] = orange()
    ic["icon-peach"] = peach()
    ic["icon-pomegranate"] = pomegranate()
    return ic


def main():
    # FROZEN since the shape pass (I7b, 2026-12-07): the icon PNGs carry it; no --force.
    sys.exit("dishes-seed is FROZEN: the icon PNGs carry the shape pass (I7b) and are edited with px")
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
