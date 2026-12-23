"""Shared inks and writer for the heart gift pictures (note 143 D9 art)."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

# A material is five inks, darkest (the outline) to lightest.
MATS = {
    "wood": ("bark", 1, 3, 4, 5, 6),
    "dark": ("bark", 0, 2, 3, 4, 5),
    "leather": ("siding", 0, 2, 3, 4, 5),
    "iron": ("stone", 0, 1, 2, 3, 4),
    "tin": ("silver", 0, 2, 3, 4, 5),
    "gold": ("gold", 0, 1, 2, 3, 4),
    "clay": ("amber", 0, 1, 2, 3, 4),
    "red": ("fruit", 0, 1, 2, 3, 4),
    "wine": ("cloth", 0, 1, 2, 3, 4),
    "blue": ("azure", 0, 1, 2, 3, 4),
    "sea": ("water", 1, 3, 4, 6, 7),
    "green": ("lawn", 0, 1, 3, 4, 6),
    "bright": ("turf", 1, 3, 4, 5, 6),
    "paper": ("cream", 0, 1, 2, 3, 4),
    "linen": ("linen", 0, 1, 2, 3, 4),
    "straw": ("thatch", 2, 4, 5, 6, 7),
    "wool": ("wool", 0, 2, 3, 4, 5),
    "plum": ("root", 0, 1, 2, 4, 5),
    "sage": ("sage", 0, 1, 2, 3, 4),
}
# The characters of the up to four materials of one picture.
SETS = ("ODMLH", "odmlh", "01234", "vwxyz")


def ink(mat, step):
    name, *steps = MATS[mat]
    return px.INDEX_OF[(name, steps[step])]


def picture(mats, rows):
    """A 16 by 16 picture from a char grid; '.' and ' ' are empty."""
    keys = {}
    for chars, mat in zip(SETS, mats.split()):
        for step, c in enumerate(chars):
            keys[c] = ink(mat, step)
    assert len(rows) <= 16, rows
    a = np.zeros((16, 16), np.uint8)
    top = 16 - len(rows)
    for y, row in enumerate(rows):
        assert len(row) <= 16, row
        for x, c in enumerate(row):
            if c not in ". ":
                a[top + y, x] = keys[c]
    return a
