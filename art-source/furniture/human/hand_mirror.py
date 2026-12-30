"""The home mirror (note 158), placed by hand: an arched oak glass with a brass crest.

    python3 art-source/furniture/human/hand_mirror.py

Writes `home-mirror-0.png` (16 by 32). The PNG is the source once it has been edited by hand.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PX = os.path.join(HERE, "..", "..", "tools", "px.py")

# One character a pixel. O oak outline, 2 3 4 5 oak from shade to lit; y Y z gold from
# shade to lit; a b c d glass from shade to glint; s the cast shadow on the cob.
INK = {
    ".": "..", "O": "M0", "2": "H2", "3": "H3", "4": "H5", "5": "H6",
    "y": "g1", "Y": "g2", "z": "g4",
    "a": "Q0", "b": "Q1", "c": "Q2", "d": "Q3", "s": "w2",
}
ROWS = [
    "................",
    ".......OO.......",
    "......OzYO......",
    "....OOOYyOOO....",
    "...O55444433O...",
    "..O54OOOOOO33O..",
    "..O5OcccccbO32s.",
    ".O54OccccddbO32s",
    ".O4OccccddcbbO2s",
    ".O4OcccddccbbO2s",
    ".O4OccddcccbbO2s",
    ".O4OcddccccbbO2s",
    ".O4OcdcccccbbO2s",
    ".O4OccccccdbbO2s",
    ".O4OcccccdcbbO2s",
    ".O4OccccdccbbO2s",
    ".O4OcccccccbbO2s",
    ".O4OcccccccbbO2s",
    ".O4ObccccccbaO2s",
    ".O43ObbbbbbaO22s",
    "..O33OOOOOO22Os.",
    "...O333322222Os.",
    "....OOOYyOOOOss.",
    "......OzyOsss...",
    ".......OOs......",
]


def main():
    rows = ["." * 16] + ROWS
    rows += ["." * 16] * (32 - len(rows))
    head = "".join("%02d" % x for x in range(16))
    lines = [
        "# px size=16x32 region=0,0,16,32",
        "#    " + head,
    ]
    for y, row in enumerate(rows):
        assert len(row) == 16, (y, row, len(row))
        lines.append("%3d " % y + "".join(INK[c] for c in row))
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(lines) + "\n")
    subprocess.check_call(
        [sys.executable, PX, "png", f.name, os.path.join(HERE, "home-mirror-0.png")]
    )
    os.unlink(f.name)


if __name__ == "__main__":
    main()
