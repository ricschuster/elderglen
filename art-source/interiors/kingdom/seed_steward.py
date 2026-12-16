"""V6f (note 136, V6 ruling 4): new pieces for the Outpost steward's rooms, a Brimmer home in stone.

    python3 art-source/interiors/kingdom/seed_steward.py          # first seed; refuses once PNGs exist
    python3 art-source/interiors/kingdom/seed_steward.py --force  # reseed (loses hand work)

FROZEN = True: a shape pass follows. The kingdom set (`seed.py`, frozen) and the Brimmer set are
reused as they are; only what the home needs and neither set has is drawn here, in this folder:

- `face-pier` (16x48): a plaster face with the kingdom's oak plate along the top and an oak post, where
  a plaster partition meets the stone outer wall (the join).
- `ledger-desk` (32x32): Cuthbert's oak writing desk, an open ledger, an ink pot, chalk ticks (no letters).
- `crock-shelf-a`, `crock-shelf-b` (16x32): pantry shelves of undyed crocks, jars and loaves.
- `sack-stack` (32x32): undyed sacks and a lidded crock, for the pantry.
"""
import importlib.util
import os
import sys

import numpy as np

FROZEN = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
_spec = importlib.util.spec_from_file_location("kseed", os.path.join(HERE, "seed.py"))
ks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ks)
px = ks.px
O, K, Sd, Au, Cl, Cr, Th, Bk, box = ks.O, ks.K, ks.Sd, ks.Au, ks.Cl, ks.Cr, ks.Th, ks.Bk, ks.box
Lw, Wo = ks.Lw, ks.Wo

NAMES = ["face-pier", "ledger-desk", "crock-shelf-a", "crock-shelf-b", "sack-stack"]


def face_pier():
    a = px.read_indexed(os.path.join(HERE, "..", "brimmer", "bface-plain-0.png")).copy()
    ks.oak_plate(a)
    for y in range(14, 48):
        a[y, 5] = O
        a[y, 6] = Sd(4)
        a[y, 7:9] = Sd(3)
        a[y, 9] = Sd(2)
        a[y, 10] = O
    for y in range(20, 48, 9):
        a[y, 7] = Au(2)  # a nail
    a[46:48, 4:12] = Sd(1)  # the foot
    return a


def ledger_desk():
    a = np.zeros((32, 32), np.uint8)
    box(a, 1, 8, 30, 16, Sd(3))  # the top, seen a little from above
    a[9, 2:30] = Sd(4)
    a[16, 2:30] = Sd(2)
    # the open ledger: two pages, a spine, ruled lines of ticks
    box(a, 5, 4, 20, 14, Cr(4))
    a[5:14, 12] = Cr(2)
    for y in (6, 8, 10, 12):
        for x in range(7, 11, 2):
            a[y, x] = Sd(2)  # chalk ticks, not letters
        for x in range(14, 19, 2):
            a[y, x] = Sd(2)
    a[13, 6:19] = Cr(3)
    # an ink pot and a quill
    box(a, 23, 6, 26, 11, Sd(1))
    a[7, 24:26] = K(4)
    a[2:6, 27] = Cr(4)
    a[2, 28] = Cr(3)
    # a drawer front and legs
    box(a, 4, 17, 27, 22, Sd(2))
    a[18, 5:27] = Sd(3)
    a[20, 14:18] = Au(3)
    for x in (2, 27):
        box(a, x, 17, x + 2, 30, Sd(2))
        a[18:30, x + 1] = Sd(3)
    a[23:31, 5:27] = 0
    a[24, 5:27] = 0
    # the kick rail between the legs
    a[27, 5:27] = Sd(2)
    return a


def crock_shelf(kind):
    a = np.zeros((32, 16), np.uint8)
    box(a, 0, 0, 15, 31, Sd(2))
    a[1:31, 1:15] = Sd(1)  # the dark back
    for y in (14, 28):
        a[y:y + 2, 1:15] = Sd(3)
        a[y, 1:15] = Sd(4)
    def crock(x0, y1, w, h, tone):
        box(a, x0, y1 - h + 1, x0 + w - 1, y1, tone)
        a[y1 - h + 2, x0 + 1:x0 + w - 1] = Cl(4) if tone == Cl(3) else Cr(4)
        a[y1 - h + 1, x0 + 1:x0 + w - 1] = Sd(3)  # the lid
    if kind == "a":
        crock(2, 13, 5, 7, Cl(3)); crock(8, 13, 6, 10, Cl(3))
        crock(2, 27, 7, 6, Cr(3)); crock(10, 27, 4, 8, Cl(3))
    else:
        crock(2, 13, 4, 5, Cr(3)); crock(7, 13, 3, 7, Cl(3)); crock(11, 13, 3, 6, Cr(3))
        crock(3, 27, 9, 4, Th(3))  # a loaf board
        a[24:27, 4:11] = Th(4)
    return a


def sack_stack():
    a = np.zeros((32, 32), np.uint8)

    def sack(x0, y0, w, h):
        box(a, x0, y0, x0 + w - 1, y0 + h - 1, Cr(3))  # undyed linen, pale
        a[y0 + 1, x0 + 1:x0 + w - 1] = Cr(4)
        a[y0 + 2:y0 + 5, x0 + 1:x0 + w - 1] = Cr(4)
        a[y0 + h - 2, x0 + 1:x0 + w - 1] = Th(2)
        a[y0 + 4, x0 + 2:x0 + w - 2] = Bk(3)  # the tied neck
        for yy in range(y0 + 6, y0 + h - 2, 3):
            a[yy, x0 + 3:x0 + w - 4] = Th(3)  # weave
        a[y0 + 5:y0 + h - 2, x0 + w - 3] = Th(3)

    sack(1, 19, 13, 12)
    sack(15, 20, 14, 11)
    sack(5, 8, 12, 11)
    box(a, 20, 9, 29, 19, Cl(3))  # a lidded crock
    a[10, 21:29] = Sd(3)
    a[11, 21:29] = Cl(4)
    return a


def tiles():
    return {"face-pier": face_pier(), "ledger-desk": ledger_desk(), "crock-shelf-a": crock_shelf("a"),
            "crock-shelf-b": crock_shelf("b"), "sack-stack": sack_stack()}


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("seed_steward.py: %d PNGs already exist and are the source now (use --force)" % len(there))
    if FROZEN and "--force" in sys.argv and there:
        print("--force: reseeding over existing hand work")
    for n, a in tiles().items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    print("wrote %d pictures to %s" % (len(NAMES), os.path.relpath(HERE, ROOT)))


if __name__ == "__main__":
    main()
