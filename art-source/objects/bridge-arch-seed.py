#!/usr/bin/env python3
"""bridge-arch-seed: the stone humpback bridge for the village's middle crossing (note 125, BR4).

Writes objects/bridge-arch.png (128 by 124) and its winter sibling bridge-arch-winter.png
(snow on the coping, wing tops and road edges). This is B2 from BR3, the humpback with
parapets: rough granite in three tones, a high round arch, the road rising 16 px to a crest
over mid river, wing walls splaying onto the banks. The drawing lives in
scripts/art/mock_bridges.py (humpback(2)); this script only writes it as indexed pictures.
Same crossing as bridge-road.png (112 px of river plus half a tile of bank each side, 80 px
of road): the far parapet's top at row 2 plus the 16 px of rise, the deck's far edge on row
11 at the ends. Anchor: the bottom centre (64, 123).

A clean seed for the shape pass (BR4b): the wing walls are rough sloped bands. Run from
art-source/:
    python3 objects/bridge-arch-seed.py
After BR4b the PNGs are the source and this script is frozen: it refuses to write over
them unless --force. (Frozen after BR4b.)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_bridges  # noqa: E402

FROZEN = True  # BR4b done: the PNGs are the source (shape pass by hand)

for _n in ("bridge-arch.png", "bridge-arch-winter.png"):
    if FROZEN and os.path.exists(os.path.join(HERE, _n)) and "--force" not in sys.argv:
        sys.exit(f"{_n} exists; it is the source now (use --force to reseed)")

p = mock_bridges.humpback(2)
px.write_indexed(p.a, os.path.join(HERE, "bridge-arch.png"))
px.write_indexed(p.snow_hump(), os.path.join(HERE, "bridge-arch-winter.png"))
print("wrote bridge-arch.png and bridge-arch-winter.png")
