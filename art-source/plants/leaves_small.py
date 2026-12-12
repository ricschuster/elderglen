"""Small hand placed leaves for the young fruit tree stages 0 to 2 (Package YT2c, note 115).

Owner ruling 2026-12-12: young stage leaves are the size of stage 3's (the grown tree's leaf
library) or smaller, single hand placed leaves. This is the small leaf library (each leaf 3 to
4 px long, 2 px wide, 3 to 6 px, a pointed lens or teardrop with a one pixel tip) and a tiny
composer that works on the 16x32 hand grids of the `<species>-young-seed.py` scripts: digits are
`leaf` steps (0 the outline and the gaps, 2 to 5 the tones, mapped through the species' greens),
`a` to `f` are `bark` 0 to 5.

`compose(base, places)` draws the leaves in list order (back first) on a base grid holding only
the wood, gives each leaf a cast shade (the gap tone on the pixel under and right of each of its
pixels, onto leaves drawn before it), then closes the outline round every leaf pixel that touches
the sky (4 neighbours), so a leaf tip on the rim becomes a one pixel spike. A placement is
`(leaf, x, y, tone)` with (x, y) the leaf grid's top left corner in the cell. The result is a
draft: the PNG is the source, finished by hand at 8x (limbs, pockets), as the YT2c pictures.

    from leaves_small import compose
    rows = compose(base_rows, [("u", 7, 18, "M"), ("UL", 5, 20, "L")])
"""

# o (dark edge), m (body), h (highlight) as `leaf` steps; D's dark edge is the gap tone
TONES = {"D": "023", "S": "234", "M": "245", "L": "345"}
LIB = {
    "u": [".h", "hm", "mo", "o."],  # up, leaning right
    "ul": ["h.", "hm", "mo", ".o"],  # up, leaning left
    "U": ["..h", ".hm", "mo."],  # up and out to the right
    "UL": ["h..", "mh.", ".mo"],  # up and out to the left
    "r": [".hh.", "mmmo"],  # out right
    "l": [".hh.", "hmmo"],  # out left
    "dr": ["hm.", ".mo", "..o"],  # drooping right
    "dl": [".hm", "mo.", "o.."],  # drooping left
    "d": ["hm", "mo", "o."],  # hanging, tip left
    "dd": ["hm", "mo", ".o"],  # hanging, tip right
    "s": ["h.", "mo"],  # a small filler
}
GREEN = "2345"


def compose(base, places):
    g = [list(r) for r in base]
    h, w = len(g), len(g[0])
    for name, x, y, tone in places:
        o, m, hi = TONES[tone]
        pts = set()
        for j, row in enumerate(LIB[name]):
            for i, c in enumerate(row):
                if c != ".":
                    g[y + j][x + i] = {"o": o, "m": m, "h": hi}[c]
                    pts.add((x + i, y + j))
        for a, b in pts:
            for c, d in ((a, b + 1), (a + 1, b)):
                if (c, d) not in pts and d < h and c < w and g[d][c] in GREEN:
                    g[d][c] = "0"
    out = [r[:] for r in g]
    for y in range(h):
        for x in range(w):
            if g[y][x] == "." and any(
                    0 <= d < h and 0 <= c < w and g[d][c] in GREEN
                    for c, d in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                out[y][x] = "0"
    return ["".join(r) for r in out]
