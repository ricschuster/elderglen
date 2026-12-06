#!/usr/bin/env python3
"""forage-seed: the forage pictures (package I2, note 115 Built), 16 by 16, one PNG per key
in art-source/icons-forage/<key>.png (the key is the texture key, `forage-daffodil`), on
the shared palette. The same picture lies on the ground in the world (bottom centre on the
tile foot) and is the item icon in the pack, so it stands on row 15. Structure only:
silhouette, palette, light from the top left, a dark outline per part. The shape pass (I2b)
edits the PNGs. FROZEN since the shape pass (I2b, 2026-12-05): the PNGs are the source and
are edited with px; this script refuses to run.

Greens are `crop` (no land ramp: the sheet has one palette in every season); fungus on
`cream`, `linen`, `shoal` and `amber`; berries on `fruit`, `azure` (dark berries), `amber`;
shells and roots on `cream`, `timber`, `bark`; blooms on `gold`, `bloom`, `cloth`. Parts are
painted back to front like the tool icons (it borrows their primitives).

    python3 art-source/icons-forage/forage-seed.py [--force] [--only forage-daffodil,forage-leek]
"""
import argparse
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "tools_seed", os.path.join(HERE, "..", "icons-tools", "tools-seed.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
Pic, poly, line, blob, rect = T.Pic, T.poly, T.line, T.blob, T.rect


def stalk(p, pts, ramp="crop", step=3):
    p.put(line(pts), ramp, flat=step)


def leafs(p, tips, base, ramp="crop"):
    """Leaves from `base` (x, y) to each tip: a narrow lens round the axis."""
    bx, by = base
    for tx, ty in tips:
        dx, dy = tx - bx, ty - by
        n = max((dx * dx + dy * dy) ** 0.5, 1)
        nx, ny = -dy / n * 1.4, dx / n * 1.4
        mx, my = bx + dx * 0.5, by + dy * 0.5
        p.put(poly([(bx, by), (mx + nx, my + ny), (tx, ty), (mx - nx, my - ny)]), ramp, 2, 5)


def cap_mushroom(cap, stem, cx=8, top=3, w=6, spots=None):
    p = Pic()
    p.put(poly([(cx - 1.5, top + 5), (cx + 1.5, top + 5), (cx + 2, 14), (cx - 2, 14)]),
          stem, 1, 4)
    p.put(blob(cx, top + 3.2, w, 3.4), cap, 1, 4)
    p.put(rect(int(cx - w + 1), top + 5, int(cx + w - 1), top + 6), cap, flat=1, outline=False)
    for x, y in (spots or []):
        p.dot(x, y, "linen", 4)
    return p


def shell_fan(ramp, rib="timber"):
    p = Pic()
    p.put(poly([(8, 14), (2, 8), (3, 5), (6, 3), (10, 3), (13, 5), (14, 8)]), ramp, 1, 4)
    for x2 in (4, 6, 8, 10, 12):
        p.put(line([(8, 14), (x2, 5)]), rib, flat=2, outline=False)
    return p


def whelk(ramp, rib):
    p = Pic()
    p.put(poly([(8, 1), (10, 5), (12, 9), (12, 13), (9, 14), (5, 13), (4, 9), (6, 5)]), ramp, 1, 4)
    for y in (4, 7, 10):
        p.put(line([(5 + (y > 7), y), (11, y + 1)]), rib, flat=2, outline=False)
    p.put(blob(9, 12, 2, 1.4), rib, flat=1, outline=False)
    return p


def spiral():
    p = Pic()
    p.put(poly([(8, 1), (11, 4), (13, 9), (10, 14), (5, 14), (3, 9), (5, 4)]), "timber", 1, 4)
    p.put(line([(5, 6), (9, 5), (11, 8), (7, 10), (6, 8), (8, 8)]), "bark", flat=1, outline=False)
    p.put(blob(8, 13, 2.5, 1.2), "cream", 1, 3, outline=False)
    return p


def build():
    K = {}

    def put(name, p):
        K["forage-" + name] = p

    # ---- spring ---------------------------------------------------------------------
    p = Pic()
    stalk(p, [(8, 15), (8, 7)])
    leafs(p, [(3, 9), (13, 9)], (8, 15))
    for x, y in [(8, 2), (4, 4), (12, 4), (4, 8), (12, 8), (8, 9)]:
        p.put(blob(x, y, 1.7, 1.7), "gold", 2, 4)
    p.put(blob(8, 6, 2.4, 2.2), "amber", 2, 4)
    p.dot(7, 5, "gold", 4)
    put("daffodil", p)

    p = Pic()
    stalk(p, [(8, 15), (8, 9)])
    leafs(p, [(2, 12), (14, 12), (4, 8)], (8, 15))
    p.put(blob(8, 6, 4.2, 4.2), "gold", 2, 4)
    for x, y in [(8, 2), (5, 4), (11, 4), (4, 7), (12, 7), (8, 10), (6, 9), (10, 9)]:
        p.dot(x, y, "gold", 3)
    p.put(blob(8, 6, 2.2, 2.2), "bloom", 1, 2, outline=False)
    p.dot(7, 5, "bloom", 2)
    put("dandelion", p)

    p = Pic()
    leafs(p, [(3, 3), (13, 4), (8, 1)], (8, 11), "crop")
    p.put(poly([(6, 10), (10, 10), (9, 14), (7, 14)]), "cream", 1, 4)
    p.put(poly([(7, 11), (9, 11), (8, 15)]), "cream", flat=2, outline=False)
    put("horseradish", p)

    p = Pic()
    leafs(p, [(3, 3), (13, 3), (8, 0)], (8, 9), "crop")
    p.put(rect(6, 8, 9, 13), "linen", 2, 4)
    p.put(rect(6, 8, 9, 9), "crop", flat=3, outline=False)
    p.put(blob(7.5, 13.5, 2, 1.2), "linen", 2, 4)
    put("leek", p)

    p = Pic()
    leafs(p, [(2, 1), (8, 0), (13, 1), (5, 0)], (8, 10), "crop")
    p.put(blob(8, 12, 3, 2.5), "linen", 2, 4)
    p.put(poly([(6, 14), (7, 15), (8, 14), (9, 15), (10, 14)]), "cream", flat=2, outline=False)
    p.put(rect(7, 9, 8, 10), "crop", flat=3, outline=False)
    put("spring-onion", p)

    p = Pic()
    stalk(p, [(9, 15), (9, 7), (6, 4)])
    stalk(p, [(6, 4), (4, 6)])
    for x, y in [(4, 7), (7, 9), (11, 10), (10, 5), (7, 12)]:
        p.put(blob(x, y, 1.9, 1.9), "amber", 2, 4)
    put("salmonberry", p)

    p = Pic()
    p.put(line([(8, 15), (7, 4)]), "crop", flat=3)
    p.put(line([(7, 5), (4, 7)]), "crop", flat=3)
    for x, y in [(4, 3), (8, 2), (11, 5), (7, 7), (5, 10)]:
        p.put(blob(x, y, 1.8, 1.8), "cloth", 2, 5)
    p.put(poly([(7, 11), (3, 14), (5, 15), (8, 13)]), "crop", 2, 4)
    p.put(poly([(8, 11), (12, 14), (10, 15), (7, 13)]), "crop", 2, 4)
    put("sweet-pea", p)

    p = Pic()
    stalk(p, [(8, 15), (8, 8)])
    leafs(p, [(3, 11), (13, 11)], (8, 15))
    p.put(poly([(8, 8), (4, 3), (6, 1), (8, 5), (10, 1), (12, 3)]), "azure", 2, 4)
    p.put(poly([(6, 8), (10, 8), (10, 5), (6, 5)]), "azure", 2, 4)
    p.dot(7, 6, "gold", 4)
    p.dot(9, 6, "gold", 3)
    put("crocus", p)

    p = Pic()
    stalk(p, [(8, 15), (8, 8), (11, 4)])
    leafs(p, [(3, 11), (13, 12)], (8, 15))
    p.put(poly([(10, 3), (13, 3), (14, 7), (12, 9), (10, 7)]), "linen", 1, 4)
    p.put(line([(11, 4), (12, 8)]), "linen", flat=2, outline=False)
    put("snowdrop", p)

    p = Pic()
    for x, tip in [(4, 3), (8, 0), (12, 3)]:
        p.put(poly([(x - 1, 14), (x + 1, 14), (tip + 1, 7), (tip, 5)]), "crop", 2, 4)
    p.put(poly([(7, 14), (9, 14), (9, 6), (8, 4), (7, 6)]), "crop", 2, 4)
    for x, y in [(3, 5), (7, 3), (12, 4), (10, 7), (6, 8)]:
        p.put(blob(x, y, 1.4, 1.4), "linen", 2, 4)
    p.put(rect(6, 14, 10, 15), "cream", flat=2, outline=False)
    put("wild-garlic", p)

    p = Pic()
    stalk(p, [(8, 15), (8, 11)])
    for cx, cy, r in [(5, 10, 3.2), (11, 10, 3.2), (8, 6, 3.4), (4, 5, 2.4), (12, 5, 2.4)]:
        p.put(blob(cx, cy, r, r * 0.9), "crop", 2, 5)
    put("winter-cress", p)

    # ---- summer ---------------------------------------------------------------------
    p = Pic()
    stalk(p, [(8, 4), (8, 1)])
    p.put(poly([(8, 3), (12, 1), (13, 3), (10, 4)]), "crop", 2, 4)
    for x, y in [(4, 5), (7, 5), (10, 5), (5, 8), (8, 8), (11, 8), (6, 11), (9, 11), (8, 14)]:
        p.put(blob(x + 0.5, y + 0.5, 1.3, 1.3), "azure", 2, 4)
    put("grape", p)

    p = Pic()
    p.put(line([(3, 15), (13, 3)]), "timber", flat=2)
    for x, y in [(4, 11), (7, 8), (10, 5), (6, 12), (9, 9), (12, 7)]:
        p.put(blob(x + 0.5, y + 0.5, 1.2, 1.2), "fruit", 2, 4)
    p.put(poly([(9, 3), (12, 1), (14, 3), (12, 5)]), "crop", 2, 4)
    put("spice-berry", p)

    p = Pic()
    stalk(p, [(4, 15), (4, 11), (6, 7), (8, 5)])
    stalk(p, [(8, 5), (6, 2), (3, 1)])
    stalk(p, [(8, 5), (11, 2), (13, 1)])
    stalk(p, [(6, 9), (10, 8), (12, 6)])
    for x, y in [(3, 1), (13, 1), (12, 6)]:
        p.put(blob(x, y, 1.5, 1.5), "crop", 2, 5)
    put("fiddlehead-fern", p)

    # ---- fall -----------------------------------------------------------------------
    p = Pic()
    for x, y in [(4, 10), (9, 11), (6, 6), (11, 6), (8, 8)]:
        p.put(blob(x + 0.5, y + 0.5, 2, 2), "azure", 1, 3)
    p.put(poly([(8, 3), (11, 1), (13, 3), (10, 5)]), "crop", 2, 4)
    p.put(line([(8, 4), (8, 7)]), "crop", flat=2, outline=False)
    put("bramble-berry", p)

    p = Pic()
    p.put(blob(8, 10, 4.2, 4.2), "bark", 1, 4)
    p.put(poly([(4, 8), (12, 8), (11, 5), (8, 4), (5, 5)]), "crop", 2, 5)
    p.dot(7, 10, "bark", 5)
    p.dot(7, 9, "bark", 5)
    p.put(line([(8, 4), (8, 2)]), "crop", flat=3)
    put("hazelnut", p)

    p = Pic()
    p.put(blob(5.5, 10, 3.8, 3.8), "fruit", 1, 4)
    p.put(blob(10.5, 10, 3.2, 3.2), "amber", 1, 4)
    p.put(line([(5, 7), (7, 4), (8, 2)]), "timber", flat=2)
    p.put(line([(10, 7), (8, 3)]), "timber", flat=2)
    p.put(poly([(8, 3), (12, 1), (13, 3), (10, 4)]), "crop", 2, 4)
    put("crab-apple", p)

    p = Pic()
    p.put(blob(8, 10, 5, 4.6), "linen", 0, 3)  # the plum: a bloom dusted mauve
    p.put(line([(8, 6), (8, 12)]), "linen", flat=1, outline=False)  # the seam
    p.put(blob(6, 8, 1.4, 1.2), "linen", flat=3, outline=False)
    p.put(line([(8, 6), (8, 3), (10, 2)]), "timber", flat=2)
    p.put(poly([(9, 3), (13, 1), (14, 4), (11, 4)]), "crop", 2, 4)
    put("wild-plum", p)

    p = Pic()
    p.put(blob(8, 10, 4.8, 4.2), "amber", 1, 4)
    p.put(rect(6, 6, 9, 6), "crop", flat=3)
    p.put(line([(8, 6), (8, 3), (10, 2)]), "crop", flat=3)
    p.dot(8, 13, "cloth", 2)
    put("rose-hip", p)

    p = Pic()
    p.put(poly([(5, 1), (11, 1), (13, 5), (12, 11), (8, 15), (4, 11), (3, 5)]), "bark", 1, 4)
    p.put(poly([(7, 3), (10, 3), (11, 6), (9, 8), (6, 6)]), "crop", 2, 4)
    for x, y in [(6, 5), (9, 5), (5, 8), (10, 8), (7, 11)]:
        p.dot(x, y, "bark", 5)
    put("chestnut", p)

    p = Pic()
    p.put(poly([(7, 5), (9, 5), (10, 14), (6, 14)]), "cream", 1, 3)
    p.put(blob(8, 5.5, 5, 3.6), "bark", 1, 4)
    for x, y in [(5, 4), (8, 3), (11, 4), (6, 6), (10, 6), (8, 5)]:
        p.dot(x, y, "bark", 0)
    put("morel", p)

    p = Pic()
    p.put(poly([(7, 8), (9, 8), (9, 14), (7, 14)]), "amber", 2, 4)
    p.put(poly([(1, 3), (15, 3), (12, 6), (9, 10), (7, 10), (4, 6)]), "amber", 1, 4)
    p.put(line([(3, 4), (8, 9)]), "amber", flat=2, outline=False)
    p.put(line([(12, 4), (9, 9)]), "amber", flat=2, outline=False)
    put("chanterelle", p)

    put("field-mushroom", cap_mushroom("linen", "cream"))
    put("cave-mushroom", cap_mushroom("shoal", "cream", w=6.2))
    put("snowcap", cap_mushroom("shoal", "linen", w=5.4, spots=[(6, 4), (10, 5)]))

    p = Pic()
    p.put(poly([(7, 5), (11, 9), (10, 15), (6, 15), (5, 9)]), "cream", 1, 4)
    for y in (8, 11):
        p.put(line([(6, y), (10, y)]), "timber", flat=2, outline=False)
    leafs(p, [(4, 1), (12, 1), (8, 0)], (8, 6), "crop")
    p.put(blob(10, 9, 2.4, 2.6), "cream", 1, 3)
    put("snow-tuber", p)

    p = Pic()
    p.put(poly([(3, 14), (6, 9), (8, 5), (11, 4), (13, 6), (10, 8), (9, 11), (12, 14),
                (8, 12), (6, 15)]), "timber", 1, 4)
    p.put(poly([(8, 5), (8, 1), (10, 0), (10, 4)]), "crop", 2, 4)
    put("wild-ginger", p)

    p = Pic()
    p.put(poly([(7, 15), (8, 4), (9, 4), (10, 15)]), "shoal", 1, 4)
    for x, y in [(4, 14), (12, 14)]:
        p.put(blob(x, y, 1.5, 1.3), "shoal", 1, 3)
    p.put(poly([(7, 13), (4, 8), (6, 2), (8, 8)]), "shoal", 2, 4)
    p.put(poly([(9, 13), (12, 8), (11, 2), (9, 8)]), "shoal", 1, 3)
    put("frost-root", p)

    # ---- winter ---------------------------------------------------------------------
    p = Pic()
    p.put(poly([(8, 1), (12, 4), (13, 9), (10, 14), (6, 14), (3, 9), (4, 4)]), "bark", 1, 4)
    for y in (4, 7, 10):
        p.put(line([(4, y + 1), (8, y + 3), (12, y + 1)]), "bark", flat=0, outline=False)
    put("pine-nut", p)

    p = Pic()
    for tip in [(2, 5), (14, 5), (8, 1)]:
        p.put(poly([(8, 9), tip, (9, 10)]), "needle", 1, 4)
    p.put(poly([(8, 3), (13, 6), (12, 11), (8, 14), (4, 11), (3, 6)]), "needle", 1, 4)
    for x, y in [(6, 6), (10, 8), (8, 11)]:
        p.put(blob(x, y, 1.1, 1.1), "fruit", 2, 4)
    put("holly-sprig", p)

    # ---- the shore ------------------------------------------------------------------
    put("cockleshell", shell_fan("cream"))

    p = Pic()
    p.put(poly([(2, 12), (3, 10), (11, 3), (13, 4), (14, 6), (6, 14), (3, 14)]), "cream", 1, 4)
    for t in (0.3, 0.55, 0.8):
        x, y = 3 + 10 * t, 12 - 8 * t
        p.put(line([(x - 1, y + 1), (x + 1, y + 2)]), "timber", flat=2, outline=False)
    p.put(line([(3, 12), (12, 4)]), "linen", flat=4, outline=False)
    put("razor-clam", p)

    p = Pic()
    p.put(blob(8, 9, 5.5, 5.5), "linen", 2, 4)
    p.put(blob(6, 7, 1.6, 1.4), "linen", flat=4, outline=False)
    p.dot(10, 11, "cloth", 4)
    put("pearly-shell", p)

    p = Pic()
    p.put(blob(8, 9, 5, 4.6), "azure", 0, 3)
    p.put(line([(5, 9), (8, 6), (11, 9), (8, 12), (7, 10)]), "azure", flat=1, outline=False)
    p.put(blob(8, 14, 3, 1), "azure", flat=1, outline=False)
    put("periwinkle", p)

    p = Pic()
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        p.put(line([(8 + 3 * math.cos(a), 9 + 3 * math.sin(a)),
                    (8 + 7 * math.cos(a), 9 + 7 * math.sin(a))]), "azure", flat=1, outline=False)
    p.put(blob(8, 9, 4, 4), "azure", 1, 3)
    put("pin-urchin", p)

    p = Pic()
    p.put(rect(7, 11, 8, 15), "cloth", flat=2)
    p.put(poly([(8, 12), (2, 7), (3, 3), (6, 1), (10, 1), (13, 3), (14, 7)]), "cloth", 2, 5)
    for x2 in (4, 6, 8, 10, 12):
        p.put(line([(8, 11), (x2, 2)]), "cloth", flat=1, outline=False)
    put("sea-fan", p)

    p = Pic()
    for x, h in [(4, 10), (8, 13), (12, 9)]:
        p.put(line([(x, 15), (x + 2, 12), (x - 1, 9), (x + 2, 6), (x + 1, 15 - h)]),
              "crop", flat=3)
    p.put(line([(8, 15), (10, 12), (7, 9), (10, 6), (9, 2)]), "sage", flat=3)
    put("seaweed", p)

    put("spiral-shell", spiral())
    put("whelk", whelk("cream", "timber"))
    return K


def main():
    # FROZEN since the shape pass (I2b, 2026-12-05): the PNGs carry it; no --force.
    sys.exit("forage-seed is FROZEN: the forage PNGs carry the shape pass (I2b) and are edited with px")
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
