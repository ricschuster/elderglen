#!/usr/bin/env python3
"""wildcliff-hand: the shape pass of the wild cliff pieces (note 147 A1), judged crop by crop at 8x.

Hand placed pixels on the frozen seed's sheets. A patch names its pieces, the upper left pixel in
the piece and its rows: 0 to 4 rock tones (crack, dark bed, light bed, lit edge, sparkle; the grey
sheets take their own entries), A to H the meadow steps 0 to 7, `_` empty, `.` as it is. Rock
patches leave plants and snow alone, so the same patch serves winter. Setting pixels, so running
it twice gives the same files.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

STONE = [px.INDEX_OF[("stone", i)] for i in range(5)]
MEADOW = [px.INDEX_OF[("meadow", i)] for i in range(8)]
GREY = [STONE[0], STONE[2], STONE[3], STONE[4], STONE[4]]

CHIP = ["2222222332", "2222223112", "2222231112", "2223311122", "2222111122", "2222111222",
        "2222211222", "2222221222", "2222222222", "2222222222", "2222222222"]
PATCHES = [
    # The slanted stripe in the light bed becomes a chipped notch with a lit upper edge.
    ("faces", ["tall-c", "tall-foot"], 4, 52, CHIP),
    ("faces", ["tall-wide-b", "tall-blend"], 4, 53, CHIP),
    # The upright slab in the dark bed: a lit shoulder, a tapering foot.
    ("faces", ["tall-b", "tall-moss"], 3, 63,
     ["1332221", "1322221", "1322222", "1322222", "1132222", "1132222", "1132221", "1132221",
      "1132211", "1113221", "1113211", "1112211", "1111211", "1111111", "1111111"]),
    ("faces", ["tall-a"], 2, 76, ["1113111", "1132211", "1132221", "1322221", "1322221", "3222211"]),
    # Square blocks at the short face's foot lose their corners.
    ("faces", ["short-a"], 4, 43, ["111111111", "111133221", "113322221", "113222221", "132222221"]),
    ("faces", ["short-b", "short-moss"], 7, 40,
     ["1113311", "1132221", "1132222", "1322222", "1322222", "1122221", "1122221", "1112211", "1111111"]),
    ("faces", ["short-c", "short-foot", "short-end-r"], 10, 30,
     ["2221", "2211", "2211", "2111", "2111", "1111"]),
    # The bend of the lip over an inner corner: loose blades, not a ruled line.
    ("tiles", ["turn-r"], 0, 5, ["_F_FE_E__"]),
    ("tiles", ["turn-l"], 7, 5, ["__E_ED_D_"]),
]
GREY_ONLY = [
    ("tiles", ["turn-r"], 0, 3, ["_22__2___", "33333332_"]),
    ("tiles", ["turn-l"], 7, 3, ["___2__22_", "_23333333"]),
]


def apply(sheet, boxes, patches, ramp):
    for _, names, x0, y0, rows in patches:
        for n in names:
            if n not in boxes:
                continue
            bx, by, w, h = boxes[n]
            for j, row in enumerate(rows):
                for i, c in enumerate(row):
                    x, y = x0 + i, y0 + j
                    if c == "." or not (0 <= x < w and 0 <= y < h):
                        continue
                    old = sheet[by + y, bx + x]
                    if c == "_":
                        sheet[by + y, bx + x] = 0
                    elif c in "01234":
                        if old in STONE or old == 0:
                            # The brown half of a blended piece keeps its brown.
                            brown = n.endswith("blend") and x < 13
                            sheet[by + y, bx + x] = (STONE if brown else ramp)[int(c)]
                    else:
                        sheet[by + y, bx + x] = MEADOW["ABCDEFGH".index(c)]


def main():
    with open(os.path.join(HERE, "wildcliff.json")) as f:
        boxes = json.load(f)
    for group in ("faces", "tiles"):
        for tag in ("", "-grey"):
            for end in ("", "-winter"):
                path = os.path.join(HERE, f"{group}{tag}{end}.png")
                sheet = px.read_indexed(path)
                here = boxes.get(group + tag, boxes[group])
                mine = [p for p in PATCHES if p[0] == group and not (tag and group == "tiles")]
                extra = [p for p in GREY_ONLY if p[0] == group] if tag else []
                apply(sheet, here, mine + extra, GREY if tag else STONE)
                px.write_indexed(sheet, path)
    print("hand pass applied")


if __name__ == "__main__":
    main()
