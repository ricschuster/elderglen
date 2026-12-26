"""Oriel's trunk (note 148): the trunk of odd seeds the letter names, drawn by hand, one picture.

A carrier's old travelling trunk beside the approved clothes chest: the same width, outline and light from the left,
but a rounded lid, worn brown boards, two leather straps with brass buckles, and seed packets caught under the lid.
Each letter is one pixel; every mark is placed by hand. Writes `oriel-trunk-0.png` with the set's palette;
`../export.py` packs it.

    python3 art-source/furniture/human/hand_trunk.py
"""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = {
    "#": "4c1f14", "h": "e8b05d", "b": "b8893e", "m": "99662b", "l": "7a461d", "d": "4c2d22",
    "s": "b85716", "t": "993612", "u": "75150e", "y": "ffcf66", "g": "f2a83f",
    "w": "f7f2e1", "p": "d9caad", "q": "ad9576", "n": "1f9968", "r": "a82d28",
}
TOP = 7
ROWS = """
.....######################.....
...##hhst#hhhbbbbbbbbb#st#bb##..
..#hhbbst#bbbbbbbbmbbb#st#mmml#.
.#hbbbbst#bbbmmmbbbbbb#st#mmmll#
.#hbmmbst#bbbbbbbbbbmm#st#mmlll#
#hbbbbbst#bbbbbbmmmbbb#st#bmmll#
#bbbbmbst#mmbbbbbbbbbm#st#mmlll#
#bmmmmmst#mmmmmmmmmmmm#st#mllll#
#mmmmmmtt#mlmmmmmmmmlm#tt#lllll#
################################
#dddddd#y##qqqqqq#qqqq##y##dddd#
#######gss#nnwnnp#prrq#gss######
#bbmmm#g#s#wnnnwp#prrq#g#s#mmll#
#bmmmb#gss#wwnwwq#pnpq#gss#mmll#
#mmmmm#sst##pppp#######sst#mlll#
#mlmmm#stu########mmml#stu#llll#
################################
#bbmmm#stu#mmmmbbbbmmm#stu#mmll#
#bmmmm#stu#mmmmmmlmmmm#stu#mlll#
#mmmlm#stu#mmllmdlmmmm#stu#llll#
#mmmmm#stu#mmmldllmmlm#stu#mlld#
#lllmm#ttu#lldlmmmllll#ttu#lldd#
#dllll#ttu#lllllllllll#ttu#lddd#
################################
.####......................####.
""".strip("\n").split("\n")


def main():
    src = Image.open(os.path.join(HERE, "bookshelf-0.png"))
    pal = src.getpalette()
    trans = src.info.get("transparency", 0)
    index = {}
    for i in range(len(pal) // 3):
        index.setdefault("%02x%02x%02x" % tuple(pal[i * 3:i * 3 + 3]), i)
    clear = src.getpixel((0, 0))
    out = Image.new("P", (32, 32), clear)
    out.putpalette(pal)
    for y, row in enumerate(ROWS):
        assert len(row) == 32, (y, len(row))
        for x, ch in enumerate(row):
            if ch != ".":
                out.putpixel((x, TOP + y), index[KEY[ch]])
    out.save(os.path.join(HERE, "oriel-trunk-0.png"), transparency=trans)


if __name__ == "__main__":
    main()
