"""I2c (note 135): the farm house's other fixtures in the human cottage set.

Five pieces, structure pass only (a shape pass follows as its own package, after which the
PNGs are the source and this refuses to overwrite them without `--force`):

- `stove.png` 16x32: a cast iron range, brass rail, hob with two plates, oven door.
- `fridge.png` 16x32: a cold larder cupboard in oak, a meshed vent panel over a plain door.
- `crib.png` 32x32: an oak cradle on rockers (the nursery, tier 2).
- `child-bed.png` 32x32: a small oak bed with a quilt (both child beds).
- `divorce-chest.png` 16x32: an oak chest with iron bands, standing in the bottom 16 rows.

Every piece stands on row 31 like the counter; the game draws the ground shadow.

    python3 art-source/interiors/human/seed_fixtures.py [--force]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

I = lambda ramp, step: px.INDEX_OF[(ramp, step)]  # noqa: E731
O = I("timber", 0)
OAK = lambda s: I("siding", s)  # noqa: E731  (2 darkest, 6 lightest)
BRASS = lambda s: I("gold", s)  # noqa: E731
IRON = lambda s: I("stone", s)  # noqa: E731  (1 darkest, 4 lightest)
CREAM = lambda s: I("cream", s)  # noqa: E731
QUILT = lambda s: I("cloth", s)  # noqa: E731


def rect(a, x0, y0, x1, y1, v):
    """Fill x0..x1, y0..y1 inclusive."""
    a[y0:y1 + 1, x0:x1 + 1] = v


def box(a, x0, y0, x1, y1, fill, hi, lo):
    """An oak box: outline, fill, lit top row and left column, shaded bottom row and right."""
    rect(a, x0, y0, x1, y1, O)
    rect(a, x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
    rect(a, x0 + 1, y0 + 1, x1 - 1, y0 + 1, hi)
    rect(a, x0 + 1, y0 + 1, x0 + 1, y1 - 1, hi)
    rect(a, x0 + 1, y1 - 1, x1 - 1, y1 - 1, lo)
    rect(a, x1 - 1, y0 + 1, x1 - 1, y1 - 1, lo)


def stove():
    a = np.zeros((32, 16), np.uint8)
    # Flue plate against the wall, a brass rail across it.
    box(a, 1, 7, 14, 16, IRON(2), IRON(3), IRON(1))
    rect(a, 2, 10, 13, 10, BRASS(4))
    rect(a, 2, 11, 13, 11, BRASS(2))
    rect(a, 1, 10, 1, 11, O)
    rect(a, 14, 10, 14, 11, O)
    # The hob: a lit iron top with two round plates.
    rect(a, 0, 17, 15, 20, O)
    rect(a, 1, 18, 14, 19, IRON(4))
    rect(a, 1, 18, 14, 18, IRON(3))
    for cx in (4, 11):
        rect(a, cx - 1, 18, cx + 1, 19, IRON(1))
        a[18, cx] = IRON(2)
    # The body: oven door with a brass handle, a kick plate and short feet.
    box(a, 0, 20, 15, 29, IRON(2), IRON(3), IRON(1))
    rect(a, 3, 22, 12, 27, O)
    rect(a, 4, 23, 11, 26, IRON(1))
    rect(a, 4, 23, 11, 23, IRON(2))
    rect(a, 4, 22, 11, 22, BRASS(2))  # the handle rail over the door
    a[22, 4] = BRASS(4)
    rect(a, 2, 28, 13, 28, IRON(1))
    rect(a, 1, 30, 2, 31, O)
    rect(a, 13, 30, 14, 31, O)
    return a


def fridge():
    a = np.zeros((32, 16), np.uint8)
    box(a, 1, 5, 14, 31, OAK(3), OAK(5), OAK(2))
    # Top cornice, a lit lip over the cupboard.
    rect(a, 0, 5, 15, 6, O)
    rect(a, 1, 5, 14, 5, OAK(5))
    rect(a, 1, 6, 14, 6, OAK(4))
    # The vent: a framed panel of mesh, a checker of dark and light.
    rect(a, 3, 9, 12, 14, O)
    for y in range(10, 14):
        for x in range(4, 12):
            a[y, x] = OAK(2) if (x + y) % 2 == 0 else OAK(5)
    # The door below: a panel with a brass knob, a rail splitting the two.
    rect(a, 2, 16, 13, 16, OAK(2))
    rect(a, 3, 18, 12, 28, O)
    rect(a, 4, 19, 11, 27, OAK(4))
    rect(a, 4, 19, 11, 19, OAK(5))
    rect(a, 4, 27, 11, 27, OAK(3))
    rect(a, 10, 22, 10, 23, BRASS(2))
    a[22, 10] = BRASS(4)
    rect(a, 2, 30, 13, 31, O)
    return a


def crib():
    a = np.zeros((32, 32), np.uint8)
    # Rockers: two oak arcs under the cradle.
    for x in range(3, 29):
        d = (x - 15.5) / 12.5
        y = 29 + round(1.5 * d * d)
        a[y, x] = O
        a[y - 1, x] = OAK(3)
    a[27:30, 3:5] = O
    a[27:30, 27:29] = O
    # The hood end (left, tall) and the foot end (right, low).
    box(a, 3, 8, 8, 28, OAK(3), OAK(5), OAK(2))
    box(a, 24, 14, 28, 28, OAK(3), OAK(5), OAK(2))
    # The side rail with upright slats, a blanket showing over it.
    rect(a, 8, 14, 24, 28, O)
    rect(a, 9, 15, 23, 27, OAK(2))
    for x in range(10, 23, 3):
        rect(a, x, 16, x + 1, 26, OAK(4))
        a[16, x] = OAK(5)
    rect(a, 9, 14, 23, 15, OAK(5))
    rect(a, 9, 15, 23, 15, OAK(3))
    # The pale blanket rising behind the rail.
    rect(a, 9, 11, 23, 13, O)
    rect(a, 10, 12, 22, 13, CREAM(3))
    rect(a, 10, 12, 22, 12, CREAM(4))
    rect(a, 4, 7, 7, 8, OAK(5))
    return a


def child_bed():
    a = np.zeros((32, 32), np.uint8)
    # Frame: a headboard (left), a low footboard (right), short legs.
    box(a, 1, 8, 6, 29, OAK(3), OAK(5), OAK(2))
    box(a, 26, 16, 30, 29, OAK(3), OAK(5), OAK(2))
    rect(a, 1, 29, 6, 31, O)
    rect(a, 26, 29, 30, 31, O)
    # Side rail and mattress.
    rect(a, 6, 20, 26, 28, O)
    rect(a, 7, 21, 25, 27, OAK(3))
    rect(a, 7, 21, 25, 21, OAK(5))
    rect(a, 7, 27, 25, 27, OAK(2))
    # Pillow against the headboard, quilt over the rest in two colours of patch.
    rect(a, 7, 14, 12, 20, O)
    rect(a, 8, 15, 11, 19, CREAM(3))
    rect(a, 8, 15, 11, 15, CREAM(4))
    rect(a, 12, 15, 26, 20, O)
    for y in range(16, 20):
        for x in range(13, 26):
            a[y, x] = QUILT(4) if ((x // 3) + (y // 2)) % 2 == 0 else QUILT(3)
    rect(a, 13, 16, 25, 16, QUILT(5))
    return a


def divorce_chest():
    a = np.zeros((32, 16), np.uint8)
    # Body and domed lid, an iron band at each end, a brass lock.
    rect(a, 1, 17, 14, 30, O)
    rect(a, 2, 19, 13, 29, OAK(3))
    rect(a, 2, 18, 13, 18, OAK(4))
    rect(a, 3, 17, 12, 17, O)
    rect(a, 2, 19, 13, 19, OAK(5))
    rect(a, 2, 28, 13, 29, OAK(2))
    rect(a, 2, 23, 13, 23, O)  # the lid seam
    for x in (3, 11):
        rect(a, x, 18, x + 1, 29, IRON(2))
        rect(a, x, 18, x, 29, IRON(3))
    rect(a, 7, 21, 8, 25, BRASS(2))
    a[21, 7] = BRASS(4)
    rect(a, 2, 31, 4, 31, O)
    rect(a, 11, 31, 13, 31, O)
    return a


PIECES = {"stove": stove, "fridge": fridge, "crib": crib, "child-bed": child_bed,
          "divorce-chest": divorce_chest}


def main():
    force = "--force" in sys.argv
    for name, fn in PIECES.items():
        out = os.path.join(HERE, name + ".png")
        if os.path.exists(out) and not force:
            print(name + ".png exists, skipped (use --force to reseed and lose the hand edits)")
            continue
        px.write_indexed(fn(), out)
        print("wrote", name + ".png")


if __name__ == "__main__":
    main()
