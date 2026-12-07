#!/usr/bin/env python3
"""inn2-trim: the inn trimmed 28 rows (1.75 tiles) for town plan revision 2 (note 126, IN2).

Note 127 revision 2 trims the inn about 1.5 to 2 tiles. Every storey of the timber front is
already only just taller than a 31 px person, so the rows come out of the turf mounds, in a band
below the chimney feet where both outlines run straight down (left edge x 5, right edge x 239).
Nothing is scaled: rows CUT0..CUT1-1 are removed whole, then the seam is tidied. Reads the
locked IN1b/IN1c pictures (inn-in1c.png, inn-in1c-winter.png, kept as the record) and writes
inn.png and inn-winter.png, 240 by 204, anchor the door's foot (120, 203). Run from art-source/:
    python3 objects/inn2-trim.py
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
# IN3 (2026-12-07): the PNGs are the source now. The right turf hump was lowered by hand to the
# left hump's crest row (note 126, IN3); rerunning this would undo that. Use --force to reseed.
FROZEN = True
if FROZEN and "--force" not in sys.argv:
    sys.exit("inn.png and inn-winter.png are the source now (IN3 hand edit); use --force to reseed")
CUT0, CUT1 = 70, 98  # rows removed (28)


def trim(src, dst):
    im = Image.open(os.path.join(HERE, src))  # palette mode: cut the index rows, keep the palette
    a = np.array(im)
    out = Image.fromarray(np.concatenate([a[:CUT0], a[CUT1:]]), mode=im.mode)
    out.putpalette(im.getpalette())
    out.save(os.path.join(HERE, dst), transparency=im.info.get("transparency"))


trim("inn-in1c.png", "inn.png")
trim("inn-in1c-winter.png", "inn-winter.png")
