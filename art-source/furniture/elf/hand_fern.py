"""The potted fern's plant (note 130), three candidate redraws beside the approved picture.

Hand placed pixels only, on the existing `leaf` ramp with the set's `timber` outline. The woven pot
(rows 22 to 31) is taken from the approved picture and never changed. Each plant is a stack of
fronds, back to front; every frond lays its own dark outline over what is behind it, so the fronds
stay apart and the silhouette closes.

    python3 art-source/furniture/elf/hand_fern.py              candidates and the comparison image
    python3 art-source/furniture/elf/hand_fern.py apply        write the two chosen pictures

Output goes to `art-source/build/review/` (git ignored); only `apply` writes the pictures.
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import fl_common as fl  # noqa: E402

# The owner's pick 2026-12-21: B is the potted fern, C a second piece, the curled fern. A is not used.
PIECES = {"b": "potted-fern-0", "c": "curled-fern-0"}
OUT = os.path.join(fl.REVIEW_DIR, "fern")
# The approved picture; read from this commit so the candidates stay the same after an `apply`.
APPROVED = "3baf6525"
POT_ROW = 22
OUTLINE = fl.I("timber", 0)

# A frond is (x, y, rows): digits are `leaf` steps, "O" the outline, "." empty.
MIDDLE_A = (5, 1, """
..5...
..54..
.554..
.5543.
..54..
.5543.
55543.
..543.
.55433
555433
..543.
.55433
555433
..543.
.55433
.5543.
..543.
..543.
..543.
..543.
..443.
""")
LEFT_A = (1, 8, """
5.....
54....
554...
.54...
.5543.
..543.
.5543.
..5543
...543
..5543
...543
...443
....43
""")
RIGHT_A = (9, 8, """
.....4
....44
...443
...43.
.4443.
.443..
.4433.
4443..
443...
4433..
443...
433...
43....
""")
LOW_LEFT_A = (1, 16, """
.55...
55444.
5.4443
...443
....33
""")
LOW_RIGHT_A = (9, 16, """
...44.
.44433
4443.3
433...
33....
""")

LEFT_B = (1, 5, """
..555...
.555544.
5544.444
55.4..44
5.....44
4....444
......44
.....444
......43
......43
......43
......43
......43
......43
......43
""")
RIGHT_B = (8, 6, """
..444..
4444433
443.433
43...33
43....3
433...3
43.....
433....
43.....
43.....
43.....
43.....
43.....
43.....
""")
MIDDLE_B = (6, 1, """
..555..
.555544
554..44
.54...4
554....
.54....
554....
.544...
5544...
.543...
5543...
.543...
.543...
.543...
.543...
.543...
.543...
.543...
.543...
.543...
""")
LOW_LEFT_B = (1, 14, """
.5555..
5554444
55.4.44
5....44
4....43
.....43
.....43
""")
LOW_RIGHT_B = (9, 15, """
.4444.
444433
44.3.3
43...3
43....
43....
""")

MIDDLE_C = (5, 1, """
...5..
...54.
..554.
..543.
.5543.
..5433
.55433
55543.
..5433
.55433
55543.
..5433
.55433
55543.
..5433
..543.
..543.
..543.
..543.
..543.
""")
CURL_LEFT_C = (1, 5, """
.555..
55.55.
5.5.55
5.54.5
55...5
.....5
....55
....54
....54
....54
.....5
.....5
.....5
""")
CURL_RIGHT_C = (10, 8, """
.444.
44.44
4.4.4
4.3.4
4...3
44...
43...
43...
43...
43...
""")
LOW_LEFT_C = (1, 14, """
.555...
555555.
54.4455
5.55.44
4....44
.....43
.....43
""")
LOW_RIGHT_C = (8, 15, """
...444.
.444444
4433.34
43.44.3
43.....
43.....
""")

PLANTS = {
    "a": [LEFT_A, RIGHT_A, LOW_LEFT_A, LOW_RIGHT_A, MIDDLE_A],
    "b": [RIGHT_B, LEFT_B, MIDDLE_B, LOW_RIGHT_B, LOW_LEFT_B],
    "c": [CURL_RIGHT_C, CURL_LEFT_C, MIDDLE_C, LOW_RIGHT_C, LOW_LEFT_C],
}


def plant(fronds):
    a = np.zeros((POT_ROW, 16), np.uint8)
    for x0, y0, text in fronds:
        layer = np.zeros_like(a)
        for y, row in enumerate(text.strip("\n").split("\n")):
            for x, ch in enumerate(row):
                if ch != ".":
                    layer[y0 + y, x0 + x] = OUTLINE if ch == "O" else fl.I("leaf", int(ch))
        solid = np.pad(layer != 0, 1)
        ring = solid[:-2, 1:-1] | solid[2:, 1:-1] | solid[1:-1, :-2] | solid[1:-1, 2:]
        a[ring] = OUTLINE
        a[layer != 0] = layer[layer != 0]
    return a


def candidates():
    base = fl.committed("elf", "potted-fern-0", APPROVED)
    out = {}
    for name, fronds in PLANTS.items():
        out[name] = base.copy()
        out[name][:POT_ROW] = plant(fronds)
    return base, out


def comparison(base, built):
    """The approved fern and the candidates: 8x on the elf floor, then 3x among their neighbours."""
    import hand_fer as fer
    fe = fer.fe
    import review_shadow as rs
    ferns = [("approved", base)] + [(k.upper(), a) for k, a in built.items()]

    def stand(floor, im, x, ground, size):
        rs.under(floor, x + im.width / 2, ground, size, "dirt", 1)
        floor.alpha_composite(im, (x, ground - im.height))

    top = fer.floor(4 * 34, 40)
    for i, (_, a) in enumerate(ferns):
        im = fer.rgba(a)
        stand(top, im, 9 + 34 * i, 36, rs.prop_size(im.width))
    human = fe.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    row = fer.floor(4 * 88, 64)
    for i, (_, a) in enumerate(ferns):
        x = 88 * i + 6
        stand(row, human, x, 58, rs.figure_size())
        for k, im in enumerate((fer.rgba(a), fer.rgba(fl.px.read_indexed(
                os.path.join(HERE, "living-vine-0.png"))))):
            stand(row, im, x + 20 + 20 * k, 58, rs.prop_size(im.width))
        planter = fer.rgba(fl.px.read_indexed(os.path.join(HERE, "hanging-planter-0.png")))
        row.alpha_composite(planter, (x + 60, 4))  # hangs on the wall: no ground shadow
    pad, gap = 12, 22
    big = [(fer.big(top, 8), 34 * 8), (fer.big(row, 3), 88 * 3)]
    sheet = Image.new("RGBA", (max(b.width for b, _ in big) + 2 * pad,
                               sum(b.height + gap for b, _ in big) + row.height + gap + pad),
                      (50, 46, 44, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for (im, step), z in zip(big + [(row, 88)], (8, 3, 1)):
        for i, (label, _) in enumerate(ferns):
            d.text((pad + step * i + 4, y + 6), f"{label} {z}x", fill=(235, 225, 205, 255))
        sheet.alpha_composite(im, (pad, y + gap))
        y += im.height + gap
    path = os.path.join(fl.REVIEW_DIR, "fern-candidates.png")
    sheet.save(path)
    print("wrote", path)


def main():
    args = sys.argv[1:]
    if args and args != ["apply"]:
        raise SystemExit("usage: hand_fern.py [apply]")
    base, built = candidates()
    os.makedirs(OUT, exist_ok=True)
    for name, a in built.items():
        assert (a[POT_ROW:] == base[POT_ROW:]).all(), "the pot changed"
        fl.px.write_indexed(a, os.path.join(OUT, f"fern-{name}.png"))
    if args:
        for name, piece in PIECES.items():
            shutil.copyfile(os.path.join(OUT, f"fern-{name}.png"), os.path.join(HERE, f"{piece}.png"))
            print("wrote", piece)
    else:
        comparison(base, built)


if __name__ == "__main__":
    main()
