"""The hand shape pass over package A4's pictures (note 147), judged crop by crop at 8x. As
scenery-shape-pass.py: `patch` lays a px text grid on a picture (`..` clears, `__` leaves), and
`clear` takes stray pixels away. It has run; the PNGs are the source now, so it refuses to run again.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np  # noqa: E402
import px  # noqa: E402

FROZEN = True
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE


def edit(names, change):
    for name in names.split():
        path = os.path.join(OUT, name + ".png")
        pic = px.read_indexed(path).copy()
        change(pic)
        px.write_indexed(pic, path)


def patch(names, x, y, text):
    def change(pic):
        for j, row in enumerate(text.strip().split("\n")):
            row = row.strip()
            for i in range(len(row) // 2):
                tok = row[2 * i:2 * i + 2]
                if tok != "__" and y + j < pic.shape[0] and x + i < pic.shape[1]:
                    pic[y + j, x + i] = 0 if tok == ".." else px.TOKEN_INDEX[tok]
    edit(names, change)


def clear(names, tokens, x0, y0, x1, y1, put=None):
    """Every pixel of these tones in the box goes (or turns to `put`)."""
    drop = {px.TOKEN_INDEX[t] for t in tokens.split()}

    def change(pic):
        for y in range(y0, min(y1, pic.shape[0])):
            for x in range(x0, min(x1, pic.shape[1])):
                if int(pic[y, x]) in drop:
                    pic[y, x] = px.TOKEN_INDEX[put] if put else 0
    edit(names, change)


if FROZEN:
    raise SystemExit("frozen: the PNGs in art-source/scenery/ are the source")

WILLOWS = "willow willow-spring willow-fall willow-winter"
SMALL = "willow-small willow-small-spring willow-small-fall willow-small-winter"
# Roots end in the grass: the dark crumbs beside the trunk go, the trunk's own foot stays round.
for box in ((0, 98, 32, 104), (60, 98, 96, 104)):
    clear(WILLOWS, "B0 B1 B2 B3 B4 B5", *box)
clear(WILLOWS, "B0", 32, 103, 60, 104, "l2")
for box in ((0, 67, 24, 72), (42, 67, 64, 72)):
    clear(SMALL, "B0 B1 B2 B3 B4 B5", *box)
clear(SMALL, "B0", 24, 71, 42, 72, "l2")
clear("bent-pine bent-pine-winter", "B0 B1 B2 B3", 0, 84, 7, 88)
clear("bent-pine bent-pine-winter", "B0", 7, 87, 20, 88, "l2")
clear("bent-pine bent-pine-winter", "B0 B1 B2 B3 B4 B5", 20, 84, 40, 88)
# Willow, summer and spring: the bare light patch of the crown gets three leafy locks.
for name, dark, mid in (("willow", "L3", "L4"), ("willow-spring", "L4", "L5"), ("willow-fall", "g1", "g2")):
    patch(name, 23, 5, """
________{m}{m}{m}____{m}____
____{m}{m}{d}{d}__{m}{m}{d}____
__{m}{d}{d}____{m}{d}{d}______
{m}{d}______{m}{d}____{m}{m}__
__________{d}____{m}{d}____
______________{m}{d}______
""".replace("{m}", mid).replace("{d}", dark))
    patch(name, 42, 14, """
____{m}{m}__
__{m}{d}____
{m}{d}____{m}
{d}____{m}{d}
____{m}{d}__
""".replace("{m}", mid).replace("{d}", dark))
# Derrick: one clear crank, in front of the stay, and the rope runs on to the boom.
patch("derrick derrick-winter", 33, 76, """
H1O3O3O3X0
H1X0X0O3X0
__..H0O1X0
__..H0O3X0
__..H0O3X0
__..H0H5H0
__..H0H4H0
""")
# Rapids: the dark legs under the stones go, the foam closes behind them.
for f in range(4):
    for end in ("", "-winter"):
        n = f"rapids-{f}{end}"
        light = "X6" if not end else "O3"
        for x, y, w in ((8, 11, 9), (28, 16, 9), (17, 24, 7), (40, 26, 5)):
            clear(n, "K0", x, y, x + w, y + 3, light)
# The three that lean out to one side: room on the left, so that the foot stands on the anchor.
for names, room in (("bent-pine bent-pine-winter", 36), ("derrick derrick-winter", 20),
                    ("pit-lantern pit-lantern-winter pit-lantern-lit pit-lantern-lit-winter", 10)):
    for name in names.split():
        path = os.path.join(OUT, name + ".png")
        px.write_indexed(np.pad(px.read_indexed(path), ((0, 0), (room, 0))), path)
