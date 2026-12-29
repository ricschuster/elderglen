"""F154a (note 154): the workbench and the five catalogs, drawn by hand, six pictures of 16x32.

The five catalogs share one shape: a thick closed book lying back on a low stand, its cover
seen from above, the page block below it and the stand's ledge under both. Only the colours,
the emblem on the cover and the stand's foot differ. Every letter is one pixel; `#` is the
shared outline and each piece names its other letters as palette tokens (`tools/px.py`).
`export.py` packs the pictures.

Frozen: the shape pass has edited the PNGs by hand and they are the source now, so this script
only draws a picture that is missing and never writes over one that exists.

    python3 art-source/furniture/hand_f154a.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 16, 32
OAK = {"1": "H1", "2": "H2", "3": "H3", "4": "H4", "5": "H5", "6": "H6"}
IRON = {"A": "v5", "B": "v4", "C": "v3", "D": "v1", "r": "c3", "R": "c2"}

# Tool handles in a rack at the back, the thick scarred top with a hammer on it, and an iron
# vice with its screw and bar over the front edge; heavy legs and a low shelf.
WORKBENCH = """
.####.####.####.
.#rR#.#65#.#AB#.
.#rR#.#54#.#BC#.
.#RR#.#43#.#BC#.
################
#54444444444432#
################
#66656666566655#
#5####555555554#
#5#AB#####52554#
#5#BC66554#3554#
#5#BC44332#4554#
#5#BD#####55544#
#54##4455552443#
################
#5444#AAABBC#32#
#4333#BCCCCD#21#
######BCCCCD####
.#54#.##BC##43#.
.#54#AABBBBC#3#.
.#43####BD###2#.
.#43#...##.#32#.
.##############.
.#544444433332#.
.##############.
.#42#......#21#.
.####......####.
"""

# The shared book: S s spine, 1 2 3 cover light to dark, f corner caps, p q pages. The ten
# columns by nine rows from EMBLEM_AT take each people's emblem (a space leaves the cover).
BOOK = """
..############..
.#Ss11111111ff#.
.#Ss12222222 f#.
.#Ss1222222223#.
.#Ss1222222223#.
.#Ss1222222223#.
.#Ss1222222223#.
.#Ss1222222223#.
.#Ss1222222223#.
.#Ss1222222223#.
.#Ss222222223f#.
.#Ss33333333ff#.
.##############.
.#sppppppppppq#.
.#sqqpqqqqpqqq#.
################
#hhhhhhhkkkkkkl#
################
""".replace(" ", "3")
EMBLEM_AT = (4, 2)

CATALOGS = {
    # Honey oak and brass, a wide brimmed hat; a stout turned stand with a brass hoop.
    "brimmer/furniture-catalogue-0": (
        {"S": "H3", "s": "M0", "1": "H3", "2": "H2", "3": "H1", "f": "g3",
         "h": "H6", "k": "H5", "l": "H4",
         "a": "g4", "b": "g3", "c": "g2", "d": "g1", "r": "C2", "R": "C1",
         "x": "H6", "y": "H5", "z": "H4", "u": "H3", "v": "H2"},
        """
..........
...aabb...
..aabbbc..
..abbbcc..
..rrrRRR..
.aabbbbcc.
..dddddd..
""",
        """
...#xyyzzuuv#...
..#xyyyzzuuvv#..
..#abbbbbcccd#..
..#yyzzzuuvvv#..
...#zzuuuvvv#...
..############..
..#yz#....#uv#..
..#uv#....#vv#..
..####....####..
""",
    ),
    # Oak and madder red cloth, an acorn; a turned oak post on a round foot.
    "human/human-catalogue-0": (
        {"S": "c3", "s": "c0", "1": "c3", "2": "c2", "3": "c1", "f": "H4",
         "h": "H5", "k": "H4", "l": "H3",
         "a": "g4", "b": "g3", "c": "g2", "x": "H4", "y": "H3", "z": "H2",
         "4": "H5", "5": "H4", "6": "H3", "7": "H2", "8": "H1"},
        """
....##....
..##yz##..
.#xxyyzz#.
.########.
..#abbc#..
..#abcc#..
...#bc#...
....##....
""",
        """
.....#4567#.....
....#445678#....
.....#5678#.....
.....#4567#.....
.....#4567#.....
...##445678##...
..#4455566778#..
..#5566677788#..
..############..
""",
    ),
    # Pale grown wood and green, a leaf; a forked trunk on its roots, with a living leaf.
    "elf/elf-catalogue-0": (
        {"S": "U3", "s": "U0", "1": "U3", "2": "U2", "3": "U1", "f": "m3",
         "h": "m4", "k": "m3", "l": "m2",
         "a": "L6", "b": "L5", "c": "L4", "d": "L3", "x": "m4", "y": "m3", "z": "m2"},
        """
.....####.
...##aab#.
..#aabdb#.
..#abdbc#.
.#abdbc#..
.#bdbc#...
.#dc##....
#d##......
##........
""",
        """
..#xy#....#yz#..
..#xyy####yyz###
...##xyyyyz#bab#
.....#xyyz#cbc#.
.....#xyz#.###..
.....#xyz#......
....#xxyzz#.....
..##xyy##yzz##..
.######..######.
""",
    ),
    # Grey stone, iron straps and brass rivets; a dressed stone block on a wider foot.
    "dwarf/dwarf-catalogue-0": (
        {"S": "v2", "s": "v0", "1": "K4", "2": "K3", "3": "K2", "f": "v2",
         "h": "K4", "k": "K3", "l": "K2",
         "a": "g4", "b": "g3", "c": "g2", "i": "v3", "j": "v2", "w": "v1",
         "x": "K4", "y": "K3", "z": "K2", "u": "K1"},
        """
iaijjjjjbj
wwwwwwwwww
....##....
...#ab#...
..#abbc#..
...#bc#...
....##....
iaijjjjjbj
wwwwwwwwww
""",
        """
...#xyyyyyzz#...
...#yzzzzzzu#...
...#jajjjjbw#...
...#xyyy#yyz#...
...#zzzu#zzu#...
..############..
..#xxxyyyyyzz#..
..#zzzzzzzuuu#..
..############..
""",
    ),
    # Violet and brass, a star; a brass stem with a glass knob on a round foot.
    "wizard/wizard-catalogue-0": (
        {"S": "Z3", "s": "Z0", "1": "Z2", "2": "Z1", "3": "Z0", "f": "g3",
         "h": "g4", "k": "g3", "l": "g2",
         "a": "g4", "b": "g3", "c": "g2", "d": "g1",
         "x": "b4", "y": "b3", "z": "b2", "u": "b1"},
        """
....aa....
....ab....
...aabb...
aaaaabbbbc
.aaabbbbc.
..aabbbc..
..abbbbc..
.abb..bcc.
.b......c.
""",
        """
......#bc#......
.....#xyyz#.....
....#xyyyzu#....
.....#yzzu#.....
......#bc#......
......#bc#......
...###abcd###...
..#abbcccccdd#..
..############..
""",
    ),
}

def rows_of(text):
    return text.strip("\n").split("\n")


def to_indices(rows, colours):
    """The letter rows as palette indices, standing on the bottom row of the 16x32 picture."""
    colours = {"#": "M0", ".": "..", "p": "m4", "q": "m2", **colours}
    out = np.zeros((H, W), np.uint8)
    top = H - len(rows)
    for y, row in enumerate(rows):
        assert len(row) == W, (y, row)
        for x, letter in enumerate(row):
            out[top + y, x] = px.TOKEN_INDEX[colours[letter]]
    return out


def catalog(emblem, stand):
    """The shared book with a people's emblem on its cover, above their stand."""
    rows = [list(r) for r in rows_of(BOOK)]
    x0, y0 = EMBLEM_AT
    for y, row in enumerate(rows_of(emblem)):
        assert len(row) == 10, row
        for x, letter in enumerate(row):
            if letter != ".":
                rows[y0 + y][x0 + x] = letter
    return ["".join(r) for r in rows] + rows_of(stand)


def main():
    pictures = {"human/workbench-0": (OAK | IRON, rows_of(WORKBENCH))}
    for name, (colours, emblem, stand) in CATALOGS.items():
        pictures[name] = (colours, catalog(emblem, stand))
    for name, (colours, rows) in pictures.items():
        path = os.path.join(HERE, name + ".png")
        if os.path.exists(path):
            print(name, "exists, left alone (the PNG is the source)")
            continue
        px.write_indexed(to_indices(rows, colours), path)
        print(name, len(rows))


if __name__ == "__main__":
    main()
