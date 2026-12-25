"""The hand shape pass over the scenery pictures (note 147, package A3a), judged crop by crop at
8x. Each patch is a px text grid laid on a picture: a token sets a pixel, `..` clears it, `__`
leaves it. It has run; the PNGs are the source now, so it refuses to run again.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = True


def patch(names, x, y, text):
    for name in names.split():
        path = os.path.join(HERE, name + ".png")
        pic = px.read_indexed(path).copy()
        for j, line in enumerate(text.strip().split("\n")):
            line = line.strip()
            for i in range(len(line) // 2):
                tok = line[2 * i:2 * i + 2]
                if tok != "__":
                    pic[y + j, x + i] = 0 if tok == ".." else px.TOKEN_INDEX[tok]
        px.write_indexed(pic, path)


if FROZEN:
    raise SystemExit("frozen: the PNGs in art-source/scenery/ are the source")

ALL3 = "{0} {0}-fall {0}-winter"

# Tent: the far pole joins the ridge; the dark inside fades to the floor instead of a hard line.
patch("camp-tent camp-tent-winter", 34, 0, """
____________B3____
__________B0B3____
__________B0B1____
__________m0B1____
""")
patch("camp-tent camp-tent-winter", 12, 28, """
__B0__u0u0u0u0__B0__
B0B0B0__u0u0__B0B0__
B0B0B0B0__u0B0B0B0__
""")
# Giant oak: a bark fleck in the crown, square moss at the right foot, a burr ring.
patch("giant-oak giant-oak-fall", 53, 57, "L2L1L1L2")
patch("giant-oak", 67, 103, """
____B1B1B2B2B0
B3__B1B1B2B2B0
B3L1B1B2B1B2B0
B3L1L3L1B1B2B0
B3__L1L3L1B2B0
B3B3__L3L3L1B0
B3B3B1L3L4L3B2L4
B4B4__L1L3L3L1B3L1L4
B4B4B4B4L1L3B4B4B4L1L4
""")
patch("giant-oak-fall", 67, 103, """
____B1B1B2B2B0
B3__B1B1B2B2B0
B3j0B1B2B1B2B0
B3j0j2j0B1B2B0
B3__j0j2j0B2B0
B3B3__j2j2j0B0
B3B3B1j2j3j2B2j3
B4B4__j0j2j2j0B3j0j3
B4B4B4B4j0j2B4B4B4j0j3
""")
# Sunk log: a round rotten heart with a lit lower lip.
patch("sunk-log sunk-log-fall sunk-log-winter", 3, 8, """
B5B1B0B0B1B5
B1B0B0B0B0B1
B0B0B0B0B0B0
B0B0B0B0B1B0
B1B0B0B1B1B1
B4B1B1B1B1B4
""")
# Log away: the far splinters differ in height and lean.
patch(ALL3.format("log-away"), 12, 2, """
________..........B0....
B0..____B0......B0B3B0..
B0B0____B0B0....B0B2B0..
B0B3B0__B0B3B0..B0B2B0B0
B0B3B0B0B0B4B0B0B0B3B2B1
__B4B3B0B2B4B4B3B0B3B2B1
""")
# Dead trunk: broad broken teeth, no hairs.
patch(ALL3.format("dead-trunk"), 13, 2, """
____........
....B0......
__B0A3B0....
A0B0A3A0....
A0A3A4A0..A0
A0A3B6A4A0A3
A0A3B5B6A4A3
""")
# Ferns: the foot is a dark bunch, not a checker.
patch("log-side", 22, 26, """
L0L1L2L3L2L1L0
__L0L1L3L1L0__
__L0L1L2L1L0__
____L0L1L0____
____________
______..______
""")
patch("log-side-fall", 22, 26, """
L0L1L2L3L2L1L0
__L0L1L3L1L0__
__L0L1L2L1L0__
____L0L1L0____
____________
______..______
""")
patch("fern-large", 14, 21, """
L0L1L2L3L1L4L2L1L0
__L0L1L2L1L3L1L0__
__L0L1L2L1L2L1L0__
____L0L1L1L1L0____
""")
