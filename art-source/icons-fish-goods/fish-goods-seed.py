"""fish-goods-seed: the fish sheet goods and shellfish icons (package I10, note 115 Built), 16 by 16,
one PNG per key in art-source/icons-fish-goods/<key>.png (the key is the texture key,
`icon-good-pearl`, `icon-shell-crab`), on the shared palette. Structure only: silhouette, palette,
light from the top left, a dark outline per part, no ground shadow.

Five jellies (brook, tide, glow: water creatures with a bell and tendrils; gloop and gilded: slime
drops), three fish (frostfin, lamp minnow, midnight gar, side view head left, built with the I3b
fish helper), pearl, shell, and eight shellfish told apart by silhouette (crab wide, crayfish
upright with claws, pearl lobster long with claws left, spiny shrimp a curled C, ladle snail a
spiral shell on a foot, reef periwinkle a tall cone, marsh clam a round fan, river mussel a long
wedge). FROZEN since the shape pass (I10b, 2026-12-07): the PNGs are the source, edited with px;
this script refuses to run.

    python3 art-source/icons-fish-goods/fish-goods-seed.py [--force] [--only icon-good-pearl]
"""
import argparse
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


T = _load("tools_seed", "../icons-tools/tools-seed.py")
F = _load("fish_seed", "../icons-fish/fish-seed.py")
Pic, poly, line, blob, rect = T.Pic, T.poly, T.line, T.blob, T.rect


def union(*ms):
    o = ms[0].copy()
    for m in ms[1:]:
        o |= m
    return o


def sub(a, b):
    return a & ~b


def pts(p, ramp, step, xy):
    for x, y in xy:
        p.dot(x, y, ramp, min(step, T.top(ramp)))


# ---- jellies -----------------------------------------------------------------------------

def brook_jelly():
    p = Pic()
    for x in (5, 7, 9):  # short straight tendrils
        p.put(line([(x, 9), (x, 13)]), "water", 2, 3, outline=False, flat=3)
    p.put(sub(blob(7.5, 6.5, 4.4, 4.6), rect(0, 9, 15, 15)), "water", 2, 5)
    pts(p, "water", 6, [(5, 3), (6, 3), (5, 4)])
    pts(p, "cream", 4, [(6, 6), (9, 6)])
    return p


def tide_jelly():
    p = Pic()
    # long frilly arms under a wide flat bell
    for x, y2 in [(3, 14), (6, 15), (9, 14), (12, 15)]:
        p.put(line([(x, 8), (x + 1, 11), (x, y2)]), "cloth", 2, 3, outline=False, flat=3)
    bell = sub(blob(8, 7, 7.2, 3.8), rect(0, 8, 15, 15))
    p.put(bell, "cloth", 2, 5)
    for x in (2, 5, 8, 11, 14):  # scalloped rim
        p.dot(x, 8, "cloth", 4)
    pts(p, "cloth", 6, [(4, 5), (5, 4), (6, 4)])
    pts(p, "cream", 4, [(8, 6), (11, 6)])
    return p


def glow_jelly():
    p = Pic()
    for x, y2 in [(5, 15), (11, 15)]:  # two long tails with a glowing tip
        p.put(line([(x, 9), (x - 1, 12), (x, y2)]), "root", 2, 3, outline=False, flat=3)
        p.dot(x, y2, "gold", 4)
    p.put(line([(8, 9), (8, 13)]), "root", 2, 3, outline=False, flat=3)
    p.put(sub(blob(8, 6.5, 5.4, 4.8), rect(0, 9, 15, 15)), "root", 1, 4)
    pts(p, "gold", 4, [(6, 4), (9, 3), (11, 6), (8, 6), (5, 7)])
    pts(p, "cream", 4, [(6, 3), (9, 2)])
    pts(p, "gold", 3, [(4, 9), (8, 10), (12, 9)])
    return p


def gloop_jelly():
    p = Pic()
    # a squat mound of slime on a puddle with one drip
    p.put(union(blob(8, 11, 7, 3.4), blob(8, 8, 4.6, 4.2)), "meadow", 2, 5)
    p.put(rect(11, 13, 13, 14), "meadow", 2, 4)
    pts(p, "meadow", 7, [(5, 7), (6, 6), (6, 8)])
    pts(p, "cream", 4, [(5, 6)])
    pts(p, "leaf", 2, [(9, 10), (11, 11)])
    return p


def gilded_jelly():
    p = Pic()
    # a tall teardrop of gold jelly with a pointed crown and sparkles
    p.put(union(poly([(8, 1), (11, 7), (5, 7)]), blob(8, 10, 5.2, 4.4)), "gold", 1, 4)
    pts(p, "cream", 4, [(6, 8), (6, 9), (7, 6), (8, 4)])
    pts(p, "amber", 2, [(10, 11), (9, 12), (11, 10)])
    pts(p, "cream", 4, [(13, 3), (12, 4), (14, 4), (13, 5), (2, 12), (1, 13), (3, 13), (2, 14)])
    return p


# ---- fish --------------------------------------------------------------------------------

def frostfin():
    p = F.fish("azure", 1, 12, 8, 3.2, tail="fork", th=3.2, fin="silver", lo=2, hi=4,
               dorsal=("sail", 0.3, 0.6, 3), anal=(0.6, 0.78, 1.5), ped=0.3,
               pat=[("belly", "linen", 4, 2), ("stripe", "linen", 4, 7)])
    pts(p, "linen", 4, [(6, 3), (7, 2), (8, 3)])  # icy crest
    return p


def lamp_minnow():
    p = F.fish("root", 2, 10, 9, 2.0, tail="fork", th=2.4, fin="azure", lo=2, hi=4,
               dorsal=("tri", 0.5, 0.7, 1), ped=0.3, pat=[("belly", "gold", 4, 1)])
    # the lamp: a stalk over the head and a glow
    pts(p, "root", 0, [(3, 6), (4, 5)])
    p.put(blob(4.5, 3.5, 1.5, 1.5), "gold", 3, 4)
    pts(p, "cream", 4, [(4, 3)])
    return p


def midnight_gar():
    p = F.fish("azure", 0, 12, 8, 1.7, tail="fan", th=2.2, fin="root", lo=0, hi=2,
               dorsal=("tri", 0.7, 0.9, 1), ped=0.5, front=0.15, beak=2,
               pat=[("belly", "silver", 4, 1), ("spots", "silver", 4, [(5, 7), (8, 7)])])
    return p


# ---- pearl and shell ---------------------------------------------------------------------

def pearl():
    p = Pic()
    p.put(blob(8, 8, 5, 5), "cream", 2, 4)
    pts(p, "linen", 4, [(5, 5), (6, 5), (5, 6)])
    pts(p, "linen", 4, [(6, 4), (7, 4)])
    pts(p, "azure", 3, [(11, 10), (10, 11), (11, 11)])
    pts(p, "cream", 2, [(9, 12), (10, 12)])
    return p


def shell():
    p = Pic()
    # a scallop fan: hinge at the bottom, ribbed face
    fan = poly([(7, 14), (1, 8), (2, 4), (5, 2), (8, 1), (11, 2), (14, 4), (15, 8), (9, 14)])
    p.put(fan, "wool", 2, 5)
    p.put(rect(6, 13, 9, 14), "wool", 2, 3)
    for x in (4, 6, 8, 10, 12):
        p.put(line([(8, 13), (x, 4)]), "wool", 3, 3, outline=False, flat=3)
    pts(p, "cream", 4, [(5, 3), (6, 3), (4, 5), (5, 4)])
    return p


# ---- shellfish ---------------------------------------------------------------------------

def crab():
    p = Pic()
    for x in (3, 5, 10, 12):  # legs
        p.put(line([(x, 10), (x + (-2 if x < 8 else 2), 13)]), "fruit", 2, 3, outline=False, flat=2)
    for cx in (3, 13):  # claws up and out
        p.put(union(blob(cx, 4, 2.2, 2.4), line([(cx, 6), (8 + (cx > 8) * 0, 9)])), "fruit", 2, 4)
        p.dot(cx, 3, "fruit", 0)
    p.put(blob(8, 9, 5.2, 3.4), "fruit", 2, 4)
    pts(p, "cream", 4, [(6, 7), (10, 7)])
    pts(p, "bark", 1, [(6, 7), (10, 7)])
    pts(p, "fruit", 4, [(5, 8), (6, 8)])
    return p


def crayfish():
    p = Pic()
    # upright body: head up, claws forward, tail fan bottom
    p.put(line([(5, 3), (3, 1)]), "fruit", 1, 1, outline=False, flat=1)
    p.put(line([(10, 3), (12, 1)]), "fruit", 1, 1, outline=False, flat=1)
    for cx in (3, 12):
        p.put(blob(cx, 5, 1.8, 2.2), "root", 2, 4)
    p.put(line([(4, 6), (6, 8)]), "root", 2, 3, outline=False, flat=2)
    p.put(line([(11, 6), (9, 8)]), "root", 2, 3, outline=False, flat=2)
    p.put(blob(7.5, 6, 2.3, 3.0), "root", 2, 5)
    p.put(blob(7.5, 10.5, 1.8, 2.6), "root", 2, 4)
    p.put(poly([(5, 14), (7.5, 12), (10, 14), (8, 15), (7, 15)]), "root", 2, 4)
    pts(p, "cream", 4, [(7, 4), (8, 4)])
    pts(p, "bark", 0, [(6, 5), (9, 5)])
    return p


def marsh_clam():
    p = Pic()
    p.put(union(blob(8, 9, 6.4, 5.2), rect(3, 10, 12, 12)), "sage", 1, 4)
    p.put(rect(2, 12, 13, 13), "bark", 1, 3)
    for x in (4, 6, 8, 10, 12):  # growth rings
        p.put(line([(8, 3), (x, 11)]), "sage", 1, 1, outline=False, flat=1)
    pts(p, "wool", 5, [(5, 5), (6, 4), (4, 6)])
    pts(p, "gold", 3, [(8, 12), (9, 12)])
    return p


def river_mussel():
    p = Pic()
    # a long wedge, the point at the lower left, hinge along the top right
    p.put(poly([(1, 13), (4, 5), (9, 2), (14, 3), (14, 9), (9, 13), (4, 14)]), "azure", 1, 3)
    for x in (4, 7, 10):
        p.put(line([(x, 12), (x + 3, 4)]), "azure", 1, 1, outline=False, flat=1)
    pts(p, "silver", 5, [(5, 6), (6, 5), (7, 4), (6, 6)])
    pts(p, "wool", 4, [(2, 13), (3, 13), (3, 12)])
    return p


def reef_periwinkle():
    p = Pic()
    # a tall cone: three whorls and a round mouth, a pale foot
    p.put(poly([(8, 1), (10, 5), (12, 9), (12, 13), (4, 13), (4, 9), (6, 5)]), "amber", 1, 4)
    for y, x0, x1 in [(5, 6, 10), (8, 5, 11), (11, 4, 12)]:
        p.put(line([(x0, y), (x1, y + 1)]), "amber", 0, 0, outline=False, flat=0)
    p.put(blob(8.5, 12, 3, 1.4), "cloth", 2, 4)
    pts(p, "cream", 4, [(6, 3), (6, 6), (5, 9), (5, 10)])
    return p


def ladle_snail():
    p = Pic()
    # a round spiral shell sitting on a body with eye stalks and a tail to the left
    p.put(union(blob(5, 12.5, 4.6, 1.8), line([(1, 13), (3, 11)])), "dirt", 2, 4)
    p.put(line([(2, 10), (1, 8)]), "dirt", 2, 3, outline=False, flat=3)
    p.put(line([(4, 10), (4, 7)]), "dirt", 2, 3, outline=False, flat=3)
    pts(p, "cream", 4, [(1, 8), (4, 7)])
    p.put(blob(9.5, 7.5, 5.2, 5.4), "wool", 2, 5)
    p.put(sub(blob(9.5, 7.5, 3.0, 3.0), blob(9.5, 7.5, 1.4, 1.4)), "bark", 2, 3, outline=False)
    pts(p, "bark", 1, [(10, 7), (9, 6)])
    pts(p, "linen", 4, [(7, 4), (8, 3)])
    return p


def pearl_lobster():
    p = Pic()
    # long body to the right, two pincer claws to the left, feelers, a fan tail
    p.put(line([(7, 6), (4, 3), (1, 3)]), "cream", 1, 1, outline=False, flat=1)
    p.put(line([(7, 9), (4, 12), (1, 12)]), "cream", 1, 1, outline=False, flat=1)
    for cy, ay in ((4.5, 6), (10.5, 9)):
        p.put(union(blob(3.5, cy, 2.6, 1.8), line([(5, cy), (8, ay)])), "cream", 2, 4)
        p.dot(1, int(cy), "cream", 0)  # the gap between the pincers
    p.put(union(blob(9, 7.5, 3.2, 2.6), blob(12, 7.5, 2.2, 2.0)), "cream", 2, 5)
    p.put(poly([(13, 7), (15, 5), (15, 10), (13, 8)]), "azure", 2, 4)
    for x in (9, 11):
        pts(p, "cream", 0, [(x, 6), (x, 7), (x, 8), (x, 9)])
    pts(p, "azure", 3, [(8, 6), (10, 9)])
    pts(p, "bark", 0, [(7, 7)])
    return p


def spiny_shrimp():
    p = Pic()
    # a curled C: head upper left with a long spiked rostrum, tail curling under
    p.put(poly([(5, 2), (1, 0), (4, 4)]), "gold", 2, 4)
    p.put(union(blob(6.5, 5, 3.4, 2.8), blob(9, 8, 3.2, 3.0), blob(8, 11.5, 3.0, 2.2)), "gold", 1, 4)
    p.put(poly([(5, 13), (3, 15), (7, 15), (9, 14)]), "amber", 2, 4)
    for x, y in [(8, 3), (11, 6), (12, 9)]:  # spines along the back
        p.put(poly([(x, y), (x + 2, y - 1), (x + 1, y + 1)]), "fruit", 2, 4)
    for x in (4, 6):
        p.put(line([(x, 7), (x - 1, 10)]), "gold", 2, 2, outline=False, flat=2)
    pts(p, "bark", 0, [(5, 4)])
    pts(p, "cream", 4, [(7, 4), (9, 7)])
    return p


def build():
    ic = {
        "icon-good-brook-jelly": brook_jelly(), "icon-good-frostfin": frostfin(),
        "icon-good-gilded-jelly": gilded_jelly(), "icon-good-gloop-jelly": gloop_jelly(),
        "icon-good-glow-jelly": glow_jelly(), "icon-good-lamp-minnow": lamp_minnow(),
        "icon-good-midnight-gar": midnight_gar(), "icon-good-pearl": pearl(),
        "icon-good-shell": shell(), "icon-good-tide-jelly": tide_jelly(),
        "icon-shell-crab": crab(), "icon-shell-crayfish": crayfish(),
        "icon-shell-ladle-snail": ladle_snail(), "icon-shell-marsh-clam": marsh_clam(),
        "icon-shell-pearl-lobster": pearl_lobster(), "icon-shell-reef-periwinkle": reef_periwinkle(),
        "icon-shell-river-mussel": river_mussel(), "icon-shell-spiny-shrimp": spiny_shrimp(),
    }
    return ic


def main():
    # FROZEN since the shape pass (I10b, 2026-12-07): the icon PNGs carry it; no --force.
    sys.exit("fish-goods-seed is FROZEN: the icon PNGs carry the shape pass (I10b) and are edited with px")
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
