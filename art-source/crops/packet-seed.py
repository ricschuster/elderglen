"""The shared seed packet (note 123 ruling 3, package C6): art-source/crops/packet.png, 16 by 16,
paper on the `cream` core ramp. Structure only; the shape pass (C6b, done) edited the PNG and the seed is FROZEN
(it no longer writes, even with --force). The export (scripts/art/export_glimpse.py, seed_packets) pastes a
colour band on rows 4 and 5 and the crop's 7 by 7 mini at x 4, y 7 (the window, rows 7 to 13).

    python3 art-source/crops/packet-seed.py [--force]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

OUT = os.path.join(HERE, "packet.png")
c = lambda n: px.INDEX_OF[("cream", n)]  # noqa: E731

img = np.zeros((16, 16), np.uint8)
X0, X1, Y0, Y1 = 2, 13, 1, 15  # outline box
img[Y0:Y1 + 1, X0:X1 + 1] = c(0)
img[Y0 + 1:Y1, X0 + 1:X1] = c(4)          # paper face
img[Y0 + 1:Y1, X1 - 1] = c(3)             # shadow side
img[Y1 - 1, X0 + 1:X1] = c(3)             # shadow along the foot
img[Y0, X0:X1 + 1:2] = 0                  # crimped top edge: teeth
img[Y0 + 1, X0 + 1:X1] = c(3)             # fold shade
img[Y0 + 2, X0 + 1:X1] = c(2)             # fold line
img[Y0:Y0 + 1, :][:, [X0, X1]] = 0        # rounded corners
if __name__ == "__main__":
    # FROZEN since the shape pass (C6b, 2026-12-05): packet.png is the source; no --force.
    sys.exit("packet-seed is FROZEN: packet.png carries the shape pass (C6b) and is edited with px")
    px.write_indexed(img, OUT)
    print("wrote", OUT)
