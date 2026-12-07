#!/usr/bin/env python3
"""bridge-arch3-seed: the stone humpback with a 3 row earth deck (note 126, BD2).

Town plan revision 2 (note 127 "Roads") makes every road an earth track at most 3 rows (48 px)
wide, and the inner river's bridges carry them. Reads the shape passed BR4b pictures
(bridge-arch-br4b.png and bridge-arch-br4b-winter.png, 128 by 124, the owner's approved stone and
arch, kept as the record) and:
  - cuts 32 rows out of the deck in every column, so the road between the parapets goes from
    80 px to 48 px; the deck follows the hump (each column's own crest rise), the parapets and the
    stonework under the deck are kept whole, nothing is scaled;
  - recolours the deck from the sand ramp to the packed earth of the road painter (the earth
    ground tile: mostly dirt 2, with earth 0 and 1 flecks), a lighter worn crest, a shaded
    row under the far parapet; the stone pebbles stay;
  - the result is 128 by 92 (the bottom part moves up, the picture is that much shorter).
Anchor: the bottom centre (64, 91). Winter is the same cut; its snow rows on the deck edge stay.
Writes objects/bridge-arch.png and objects/bridge-arch-winter.png. The shape pass BD2b (bridge-arch3-shape-pass.py) follows and this seed is frozen.
Run from art-source/:
    python3 objects/bridge-arch3-seed.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
W, OY, HMAX, CUT = 128, 16, 16, 32
KEEP_TOP = 11  # deck rows kept under the far parapet (of 53)


def rise(x):
    u = (x - 63.5) / 64.0
    return int(round(HMAX * (1 - u * u)))


def build(src, dst):
    a = px.read_indexed(os.path.join(HERE, src))
    rng = np.random.default_rng(31)
    out = np.zeros((a.shape[0] - CUT, W), dtype=a.dtype)
    for x in range(W):
        h = rise(x)
        d0 = 11 - h + OY  # first deck row
        d1 = 63 - h + OY  # last deck row
        c0 = d0 + KEEP_TOP  # first row cut
        c1 = c0 + CUT  # first row kept below the cut
        # the rows above the cut stay; the rows below it move up CUT (the same picture as
        # cutting rows c0..c1 out)
        out[:c0, x] = a[:c0, x]
        out[c0:, x] = a[c1:, x]
        # recolour this column's deck (new rows d0..d0+20 after the shift/crop)
        n_deck = d1 - d0 + 1 - CUT
        for k in range(n_deck):
            y = d0 + k  # row in the cropped picture (CUT removed, top part shifted by CUT)
            if px.RAMP_OF[out[y, x]] != "track":
                continue
            f = h / HMAX
            r = rng.random()
            if k == 0:
                s = I[("dirt", 1)]
            elif k == 1:
                s = I[("earth", 0)] if r < 0.7 else I[("dirt", 2)]
            elif k >= n_deck - 1:
                s = I[("earth", 0)] if r < 0.6 else I[("dirt", 2)]
            elif r < 0.62:
                s = I[("dirt", 2)]
            elif r < 0.80:
                s = I[("earth", 1)]
            elif r < 0.94:
                s = I[("earth", 0)]
            else:
                s = I[("dirt", 3)] if f > 0.6 else I[("dirt", 2)]
            out[y, x] = s
    px.write_indexed(out, os.path.join(HERE, dst))


FROZEN = True
if FROZEN and "--force" not in sys.argv:
    sys.exit("bridge-arch.png is the source now (BD2b, bridge-arch3-shape-pass.py); use --force to reseed")
build("bridge-arch-br4b.png", "bridge-arch.png")
build("bridge-arch-br4b-winter.png", "bridge-arch-winter.png")
print("wrote bridge-arch.png and bridge-arch-winter.png (128 by 92)")
