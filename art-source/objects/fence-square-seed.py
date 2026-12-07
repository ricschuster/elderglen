#!/usr/bin/env python3
"""fence-square-seed: the square's fence pieces (note 126 SQ1), from the village fence.

Writes objects/fence-sq-left.png, fence-sq-mid.png, fence-sq-right.png and fence-sq-post.png,
each 16 by 24, anchored at the bottom centre: the fence rail picture (fence-rail.png, two
rails) and the post of fence-post-v2.png. The left end is a post at the left edge with the
rails running right; the right end is the mirror; the post stands alone for a corner or a
gap. Pieces tile left, mid..., right. Deterministic. Rerun, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = True  # SQ1b: the pictures are the source now (sq1b-shape-pass.py); --force reseeds
if FROZEN and "--force" not in sys.argv:
    sys.exit("%s is frozen; the shape pass owns the pictures (use --force to reseed)" % os.path.basename(__file__))

rail = px.read_indexed(os.path.join(HERE, "fence-rail.png")).astype(int)
post = px.read_indexed(os.path.join(HERE, "fence-post-v2.png")).astype(int)
# the post's body is columns 4 to 11 (8 wide)
body = post[:, 4:12]


def with_post(x0, rails_from, rails_to):
    out = np.zeros_like(rail)
    out[:, rails_from:rails_to] = rail[:, rails_from:rails_to]
    out[:, x0:x0 + 8] = np.where(body > 0, body, out[:, x0:x0 + 8])
    return out


pieces = {
    "fence-sq-left": with_post(0, 4, 16),
    "fence-sq-mid": rail.copy(),
    "fence-sq-right": with_post(8, 0, 12),
    "fence-sq-post": post.copy(),
}
for name, a in pieces.items():
    px.write_indexed(a, os.path.join(HERE, name + ".png"))
    print(name, a.shape)
