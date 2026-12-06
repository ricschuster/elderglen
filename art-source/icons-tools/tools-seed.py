"""tools-seed: the tool item icons (package I1, note 115 Built), 16 by 16, one PNG per key
in art-source/icons-tools/<key>.png (the key is the texture key, `icon-axe-t2`), on the
shared palette. Structure only: silhouette, palette, light from the top left, a dark
outline. FROZEN since the shape pass (I1b, 2026-12-05): the PNGs are the source and are edited
with px; this script refuses to run.

Metal tiers read apart by ramp: basic `stone` (dull grey brown), copper `amber`, steel (tier
2, and iron) `silver`, gold `gold`, Hearthsilver `sage` (the cool green blue). Handles are
`timber`, cord and leather `cream`, water and floats `shoal` and `fruit`.

Drawn like the crop icons: parts back to front, each with its own outline (its ramp's step
0, one pixel outside), shaded by position so the top left is the lightest.

    python3 art-source/icons-tools/tools-seed.py [--force] [--only icon-axe-t1,icon-can]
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
TIERS = {0: "stone", 1: "amber", 2: "silver", 3: "gold", 4: "sage"}
NAMED = {"copper": "amber", "iron": "silver", "gold": "gold", "hearthsilver": "sage"}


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


# ---- the tools ---------------------------------------------------------------------------

def axe(m):
    p = Pic()
    hd = line([(2, 14), (10, 6)])
    h2 = np.zeros_like(hd)
    h2[:, 1:] = hd[:, :-1]
    h2 &= ~hd
    p.put(hd | h2, "timber", flat=2)
    p.idx[hd] = I("timber", 3)
    p.put(poly([(7, 4), (10, 3), (14, 1), (14, 8), (10, 7), (7, 6)]), m, 1, 4)
    p.put(line([(14, 2), (14, 7)]), m, flat=4, outline=False)  # the bright edge
    return p


def hoe(m):
    p = Pic()
    hd = line([(2, 14), (10, 5)])
    h2 = np.zeros_like(hd)
    h2[:, 1:] = hd[:, :-1]
    h2 &= ~hd
    p.put(hd | h2, "timber", flat=2)
    p.idx[hd] = I("timber", 3)
    p.put(poly([(9, 3), (13, 3), (13, 7), (11, 7), (11, 5), (9, 5)]), m, 1, 4)
    return p


def pickaxe(m):
    p = Pic()
    p.put(rect(7, 3, 8, 14), "timber", flat=2)
    p.idx[3:15, 7] = I("timber", 3)
    p.put(poly([(1, 7), (3, 3), (7, 1), (9, 1), (13, 3), (15, 7), (13, 5), (11, 3), (5, 3), (3, 5)]),
          m, 1, 4)
    return p


def can(m):
    p = Pic()
    # handle arc on the left, then spout and rose behind the body
    p.put(line([(3, 8), (1, 8), (1, 12), (3, 12)]), m, flat=2)
    p.put(line([(9, 11), (13, 6)]), m, flat=2)
    p.put(blob(13, 4.5, 1.6, 1.6), m, 1, 4)
    p.put(poly([(3, 7), (9, 7), (10, 8), (10, 13), (9, 14), (3, 14), (2, 13), (2, 8)]), m, 1, 4)
    p.put(rect(3, 10, 9, 11), "shoal", flat=2, outline=False)  # the water mark band
    p.put(rect(3, 10, 6, 10), "shoal", flat=3, outline=False)
    p.put(rect(3, 7, 9, 7), m, flat=4, outline=False)  # lit rim
    return p


def scythe(m):
    p = Pic()
    hd = line([(2, 14), (9, 4)])
    p.put(hd, "timber", flat=3)
    p.put(poly([(8, 5), (9, 2), (12, 1), (15, 3), (15, 6), (13, 4), (11, 4), (10, 6)]), m, 1, 4)
    return p


def tapper(m, heavy=False):
    p = Pic()
    if heavy:
        p.put(poly([(3, 7), (12, 7), (13, 8), (13, 14), (3, 14), (2, 13), (2, 8)]), "timber", 1, 3)
        p.put(rect(2, 10, 13, 10), m, flat=3, outline=False)
        p.put(rect(2, 12, 13, 12), m, flat=2, outline=False)
        p.put(poly([(6, 2), (10, 2), (10, 7), (6, 7)]), m, 1, 4)
        p.put(rect(7, 4, 9, 4), m, flat=4, outline=False)
    else:
        p.put(poly([(4, 8), (11, 8), (11, 14), (4, 14)]), "timber", 1, 3)
        p.put(rect(4, 11, 11, 11), m, flat=2, outline=False)
        p.put(rect(7, 2, 8, 8), m, 1, 4)
    return p


# ---- fishing -----------------------------------------------------------------------------

def rod(body, tip, float_=("fruit", 3), reel=None):
    p = Pic()
    p.put(line([(1, 14), (13, 2)]), body, flat=3)
    p.put(line([(1, 14), (4, 11)]), body, flat=2, outline=False)
    if reel:
        p.put(blob(5, 10, 1.6, 1.6), reel, 1, 4)
    p.put(line([(14, 2), (14, 9)]), "linen", flat=3, outline=False)
    p.put(blob(14, 11, 1.5, 1.5), float_[0], flat=float_[1])
    p.dot(13, 2, tip, 4)
    return p


def lure(body, accent, hook="silver"):
    p = Pic()
    p.put(poly([(12, 5), (15, 3), (15, 9)]), body, 1, 3)  # tail
    p.put(blob(8, 6, 5, 3), body, 1, 4)
    p.dot(5, 5, "linen", 4)  # eye
    p.dot(5, 6, body, 0)
    p.put(rect(9, 4, 9, 7), accent, flat=2, outline=False)
    p.put(line([(8, 9), (8, 12), (6, 14), (4, 12)]), hook, flat=3)
    return p


def bait(ramp, specks=None, fleck="linen"):
    p = Pic()
    p.put(blob(8, 9, 5.5, 4), ramp, 1, 4)
    p.put(blob(5, 7, 1.5, 1), ramp, flat=4, outline=False)
    for x, y in (specks or []):
        p.dot(x, y, fleck, 4)
    return p


def moth_lure():
    p = Pic()
    p.put(poly([(7, 8), (2, 3), (1, 8), (5, 11)]), "linen", 1, 4)
    p.put(poly([(9, 8), (14, 3), (15, 8), (11, 11)]), "linen", 1, 4)
    p.put(rect(7, 4, 8, 11), "wool", 1, 3)
    p.dot(3, 6, "cloth", 3)
    p.dot(12, 6, "cloth", 3)
    p.put(line([(7, 3), (5, 1)]), "wool", flat=2, outline=False)
    p.put(line([(8, 3), (10, 1)]), "wool", flat=2, outline=False)
    return p


def storm_lure():
    p = Pic()
    p.put(blob(8, 7, 5, 3.2), "shoal", 1, 4)
    p.put(poly([(8, 3), (6, 8), (8, 8), (7, 12), (11, 6), (9, 6), (10, 3)]), "gold", 1, 4)
    p.put(line([(8, 12), (8, 14)]), "silver", flat=3, outline=False)
    return p


def magpie_hook():
    p = Pic()
    p.put(line([(5, 2), (5, 10), (7, 13), (10, 13), (12, 10)]), "silver", flat=3)
    p.put(line([(12, 10), (12, 8)]), "silver", flat=2, outline=False)
    p.put(blob(5, 3, 1.8, 1.8), "linen", 1, 4)
    p.put(rect(8, 2, 11, 3), "silver", 1, 4)  # a bright bead
    p.dot(8, 2, "linen", 4)
    return p


def tangled_line():
    p = Pic()
    for cx, cy, r in ((6, 7, 4.5), (10, 8, 4.5)):
        ys, xs = np.mgrid[0:S, 0:S] + 0.5
        d = np.hypot(xs - cx, ys - cy)
        ring = (d <= r) & (d > r - 1.6)
        p.put(ring, "linen", 1, 4, outline=False)
    p.put(line([(10, 12), (13, 14)]), "linen", flat=3, outline=False)
    p.put(line([(3, 3), (5, 5)]), "linen", flat=2, outline=False)
    full = p.idx > 0
    q = Pic()
    q.idx = p.idx.copy()
    q.put(full, "linen", outline=True, flat=3)
    q.idx[p.idx > 0] = p.idx[p.idx > 0]
    return q


def sounding_float():
    p = Pic()
    p.put(rect(7, 1, 8, 3), "fruit", flat=3)
    p.put(blob(8, 8, 4.5, 4), "linen", 1, 4)
    p.put(poly([(4, 8), (12, 8), (11, 11), (5, 11)]), "fruit", 1, 3, outline=False)
    p.put(rect(7, 12, 8, 14), "shoal", flat=2)
    return p


def wide_float():
    p = Pic()
    p.put(blob(8, 8, 6.5, 3.8), "gold", 1, 4)
    p.put(rect(7, 2, 8, 5), "fruit", flat=3)
    p.put(rect(3, 8, 13, 9), "amber", flat=2, outline=False)
    p.put(rect(7, 12, 8, 14), "shoal", flat=2)
    return p


# ---- weapons -----------------------------------------------------------------------------

def rolling_pin(m):
    p = Pic()
    p.put(line([(0, 8), (3, 8)], 1), "timber", flat=3)
    p.put(line([(12, 8), (15, 8)], 1), "timber", flat=2)
    p.put(rect(0, 7, 2, 9), "timber", 1, 3)
    p.put(rect(13, 7, 15, 9), "timber", 1, 3)
    p.put(poly([(3, 6), (12, 6), (12, 9), (3, 9)]), m, 1, 4)
    p.put(rect(4, 7, 11, 7), m, flat=4, outline=False)
    return p


def sling(m=None, band="cream"):
    p = Pic()
    p.put(rect(7, 9, 8, 14), "timber", 1, 3)
    p.put(line([(7, 9), (3, 3)]), "timber", flat=3)
    p.put(line([(8, 9), (12, 3)]), "timber", flat=2)
    p.put(line([(4, 5), (7, 6), (8, 6), (11, 5)]), band, flat=3, outline=False)
    p.put(blob(8, 6, 1.5, 1.3), band, 1, 3)
    if m:
        p.put(rect(2, 2, 4, 3), m, 1, 4)
        p.put(rect(11, 2, 13, 3), m, 1, 4)
    return p


def switch(m):
    p = Pic()
    p.put(line([(2, 14), (5, 11)], 1), "timber", flat=3)
    p.put(line([(3, 9), (6, 12)]), m, flat=2)  # guard
    p.put(line([(6, 10), (13, 3)], 2), m, 1, 4)
    return p


def hazel_switch():
    p = Pic()
    p.put(line([(2, 14), (13, 2)]), "timber", flat=3)
    p.put(line([(3, 14), (14, 3)]), "timber", flat=2, outline=False)
    for x, y in ((5, 9), (9, 7), (11, 4)):
        p.dot(x, y, "timber", 1)
    p.put(line([(6, 9), (7, 7)]), "leaf", flat=3, outline=False)
    return p


def build():
    icons = {}
    base = {"axe": axe, "hoe": hoe, "pickaxe": pickaxe, "can": can}
    for name, fn in base.items():
        icons[f"icon-{name}"] = fn("stone")
        for t in range(1, 5):
            icons[f"icon-{name}-t{t}"] = fn(TIERS[t])
    icons["icon-scythe"] = scythe("silver")
    icons["icon-tapper"] = tapper("silver")
    icons["icon-heavy-tapper"] = tapper("silver", heavy=True)
    for metal, ramp in NAMED.items():
        icons[f"icon-good-{metal}-rolling-pin"] = rolling_pin(ramp)
        icons[f"icon-good-{metal}-sling"] = sling(ramp)
        icons[f"icon-good-{metal}-switch"] = switch(ramp)
    icons["icon-good-pocket-sling"] = sling()
    icons["icon-good-hazel-switch"] = hazel_switch()
    icons["icon-good-hazel-rod"] = rod("timber", "timber")
    icons["icon-good-reed-pole"] = rod("leaf", "leaf", ("gold", 3))
    icons["icon-good-heron-rod"] = rod("silver", "silver", ("fruit", 3), reel="stone")
    icons["icon-good-hearthwell-rod"] = rod("sage", "sage", ("gold", 3), reel="gold")
    icons["icon-good-plain-bait"] = bait("cream")
    icons["icon-good-fine-bait"] = bait("amber", [(8, 7), (10, 9), (6, 10)], "gold")
    icons["icon-good-salted-bait"] = bait("cream", [(6, 8), (9, 7), (11, 10), (7, 11)], "linen")
    icons["icon-good-glint-lure"] = lure("silver", "shoal")
    icons["icon-good-moth-lure"] = moth_lure()
    icons["icon-good-storm-lure"] = storm_lure()
    icons["icon-good-magpie-hook"] = magpie_hook()
    icons["icon-good-tangled-line"] = tangled_line()
    icons["icon-good-sounding-float"] = sounding_float()
    icons["icon-good-wide-float"] = wide_float()
    return icons


def main():
    # FROZEN since the shape pass (I1b, 2026-12-05): the icon PNGs carry it; no --force.
    sys.exit("tools-seed is FROZEN: the icon PNGs carry the shape pass (I1b) and are edited with px")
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
