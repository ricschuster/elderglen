"""V6r9 (note 136, ruined hall key frame): the V6r8 fixes and the last hand draw on the ruined pieces. Run once (the PNGs in `ruin/` and
`marks-v6r9.json` are the source afterwards; `hand_v6r7.py` and earlier scripts stay FROZEN).

Refuses to run twice: it only runs while the V6r7 pieces it reads still hash to the V6r7 result and no V6r9 piece exists.
Everything below is written out: pixel rows (a glyph per palette step, GL from hand_v6r7), explicit pixel patches, explicit span lists.
No noise, no random, existing palette indices only. New pieces sit next to the old ones; `keyframe_hall_ruined.py` assigns them by hand.

Writes: bh-m .. bh-p (4 plank gaps along the boards), bh-a2 .. bh-j2 (6 pits with a pale splintered rim), hp-a2 hp-c2 (gravel), hp-d (bare),
hp-e (sparse gravel), hl-b (the long hole), roof-hole-b (the smaller lopsided right roof hole), db-a .. db-d (4 beams) with mirrors,
pl-d .. pl-f (3 planks) with mirrors of plank-a/-b/-c, flag-gap-t / tile-lift-t (turned), crack-wall-m (mirrored),
hearth-cold-r7 / hearth-wide-cold-r7 rewritten in place as hearth-cold-r9 / hearth-wide-cold-r9 (soot one step darker, ash one step lighter),
marks-v6r9.json (the Larder joint grid and lit checks).
"""
import hashlib
import json
import os
import sys

import numpy as np

import hand_v6r7 as h7

R, px, OUT, sr, GL = h7.R, h7.px, h7.OUT, h7.sr, h7.GL
HERE = os.path.dirname(os.path.abspath(__file__))
IN_NAMES = ["bh-a", "bh-c", "bh-e", "bh-f", "bh-h", "bh-j", "hp-a", "hp-c", "hearth-cold-r7", "hearth-wide-cold-r7", "debris-beam", "plank-a",
            "plank-b", "plank-c", "flag-gap", "tile-lift", "crack-wall", "roof-hole"]
IN_HASH = "2b286d5c1247c4354a9a3b96b701583ff78b8c62b83c15369699c9717550677a"
OUTS = {}
COUNT = {}


def art(rows, name):
    a = np.zeros((len(rows), max(len(r) for r in rows)), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                a[y, x] = R[GL[ch]]
    OUTS[name] = a


def patch(src, name, pixels):
    a = sr.load_all()[src].copy()
    for x, y, ch in pixels:
        a[y, x] = R[GL[ch]]
    OUTS[name] = a
    COUNT["patched pixels"] = COUNT.get("patched pixels", 0) + len(pixels)


# ============== 2. pits: four plank gaps along the boards (the boards run left to right), q lit far lip, splinters at the ends ==============
art([".opqqpppqpqqppppqpppqqppo........",
     "otjjjjjjjjtjjjjjjjjjjjjjjjppo....",
     "ojjjjjjtjjjjjjjjjjjtjjjjjjjjjpo..",
     ".oojjjjjjjjjjjjjjjjjjjjjtjjjjjo..",
     "...ooootpoooojjjjoooooooooooo....",
     "........t.....o.t................"], "bh-m")
art(["..qp..opqqpppqqppppo.....",
     "pqtjjjjjjjjjjjjjjjjjpo...",
     ".ojjjtjjjjjjjjjjtjjjjpo..",
     "..oojjjjjjjjjjjjjjjjoo...",
     "....oootooooojjoooo......"], "bh-n")
art(["..opqqpppqppqqpppqppqpppqpppqqpo.........",
     ".otjjjjjjjjjjjjjtjjjjjjjjjjjjjjjppo......",
     "otjjjjtjjjjjjjjjjjjjjjjjtjjjjjjjjjjpo....",
     ".ojjjjjjjjjjjjjjjjjjjjjjjjjjjtjjjjjjo....",
     "..oojjjjjjjjtjjjjjjjjjjjjjjjjjjjjjoo.....",
     "....ooootpooooojjooooooooooootooo........"], "bh-o")
art([".opqqppo.............",
     "otjjjjjjpqppo........",
     "ojjjtjjjjjjjjpo......",
     ".oojjjjjjtjjjjjppo...",
     "...oooojjjjjjjjjjpo..",
     "........ooootjjjjjo..",
     ".............ooooo..."], "bh-p")
# pale splintered rims on two sides (the leftmost and rightmost rim pixels of two rows become lit)
patch("bh-a", "bh-a2", [(0, 2, "q"), (0, 3, "q"), (16, 2, "q"), (17, 3, "q"), (4, 0, "q"), (5, 0, "q")])
patch("bh-c", "bh-c2", [(0, 1, "q"), (0, 2, "q"), (21, 2, "q"), (23, 3, "q"), (13, 0, "q")])
patch("bh-e", "bh-e2", [(0, 2, "q"), (1, 1, "q"), (18, 2, "q"), (16, 1, "q"), (3, 0, "q")])
patch("bh-f", "bh-f2", [(0, 3, "q"), (0, 4, "q"), (18, 3, "q"), (17, 4, "q"), (8, 0, "q")])
patch("bh-h", "bh-h2", [(0, 2, "q"), (0, 3, "q"), (18, 2, "q"), (19, 3, "q"), (5, 0, "q")])
patch("bh-j", "bh-j2", [(0, 2, "q"), (1, 3, "q"), (17, 1, "q"), (17, 2, "q"), (6, 0, "q")])

# ============== 4. broken flag holes: two with gravel (stone pixels in the cavity), one bare, each its own outline ==============
patch("hp-a", "hp-a2", [(7, 4, "b"), (8, 4, "a"), (9, 4, "b"), (6, 5, "a"), (11, 5, "b"), (7, 6, "b"), (8, 6, "a"), (10, 6, "a"), (8, 3, "c")])
patch("hp-c", "hp-c2", [(6, 5, "a"), (7, 5, "b"), (9, 6, "a")])
art(["..gi...h.....g..",
     ".ghffffhi.hhg...",
     "gifjjjjfffffh...",
     "hfjjjjjjjjjffi..",
     "ifjjjjjjjjjjjfh.",
     ".fjjjjjjjjjjjffh",
     ".hfjjjjjjjjjjfhg",
     "..ffjjjjjjjjffi.",
     "...ifffjjjjfh...",
     "....g.hffffi....",
     ".....i.g..g....."], "hp-d")
art(["....g.h.......",
     "..ghifffhi.g..",
     ".gifjjjjjffh..",
     "gifjjjjjjjjfh.",
     "hfjjabjjjjjjfh",
     "ifjjjjtjjjjjfi",
     "hfjjjjjjjjjjfh",
     "gfjjjbajjjjfhg",
     ".hfjjjjjjjffi.",
     "..hfffjjjffh..",
     "...gihffffi...",
     "....g..hg....."], "hp-e")

# ============== 6. the long hole: a splintered rim on two sides and a lit lower lip ==============
art(["..opqpppqoppqpqpp........",
     ".optjjjjjjjjtjjjjppo.....",
     "ptjjjjjjjjjjjjjjjjjppo...",
     "qojjjtjjjjjjjjjtjjjjjjpo.",
     "pojjjjjjjjtjjjjjjjjjjjopq",
     ".ooojjjjjjjjjjjjtjjjoo.q.",
     "..t.ooqpppoojjjjjjooppq..",
     "...t..oqqqpoopppoqqpq...."], "hl-b")

# ============== 3. the right roof hole: smaller, lopsided, the beam on the left only (s soil rim, r dark hole) ==============
art(["...s....................",
     "..ssss.s................",
     "..sssrrrsss.s...........",
     ".ssrrrrrrrrsss..........",
     ".ssrrrrrrrrrrrss.s......",
     "sssrrrrrrrrrrrrrsss.....",
     "ssrrpprrrrrrrrrrrrss....",
     "ssrppqqprrrrrrrrrrrss...",
     "ssrrrppqqqprrrrrrrrsss..",
     ".ssrrrrpppqqprrrrrrrss..",
     ".ssrrrrrrrrrrrrrrrrss...",
     "..ssrrrrrrrrrrrrrrrss...",
     "..ssrrrrrrrrrrrrrrss....",
     "...ssrrrrrrrrrrrrss.....",
     "...sssrrrrrrrrrrrss.....",
     "....sssrrrrrrrrrss......",
     ".....ssrrrrrrrsss.......",
     ".....s.srrrrrrss........",
     "......ssrrrrsss.........",
     "......s.srrrss..........",
     "........ssrss...........",
     ".........sss............",
     "..........s............."], "roof-hole-b")

# ============== 5. beams and planks: new drawn variants (W dark edge, p/q lit, t shade, o/d shadow, a/b stone chips) ==============
art(["......W.W...............",
     ".....WpqpW..............",
     "...WWpqqqpWWW...........",
     "..WpppqqqqpppWW.........",
     ".WqqpppppppttpWW........",
     "WpqppttttttttWWWd.......",
     "Wptttt.WWWWWWWW.dd......",
     ".WWWW.oooooooobbdd......",
     "......ooooooobbaboo.....",
     "..........dddooooo......"], "db-a")
art(["............W..........................",
     "...........WpW.........................",
     "..WWWWWWWWWWqpWWWWWWWWW................",
     ".WppppppqqqqqpppppppppppWW.............",
     "WpqqpppppppppqqpppppppppppWWW..........",
     "WtttttttttttppptttttttttttttpWW........",
     ".WWWWWWWWWWWqpWWWWWWWWWWWWWWWtW........",
     "...ooooooooopqpoooooooooooooooo........",
     "......dddd..tp.ddddd.dd.dd............."], "db-b")
art(["..............................WWW.....",
     "............................WWppqW...",
     "......................WWWWWWpppqqqW..",
     "..................WWWpppppppttqqqW...",
     "..............WWWppppptttttttpqqW....",
     "..........WWWppqqqttttWWWWWWWWW.....",
     "......WWWpppqqqtttWWWWo.............",
     "...WWWpppqqqtttWWWoooo..............",
     "..WpppqqtttttWWooo..bb..............",
     "..Wtttttt.WWoo.ddd.babb.............",
     "...WWWW.oooodd....bbaabb............",
     "......dddd.......bbabbabo..........."], "db-c")
art(["....WW.W..............",
     "...WpqWpW.............",
     "..WppqqpppWW..........",
     ".WpppqqqpppppWW.......",
     "WpqqpppttpppppppWW....",
     "WpppttttttttpppppqW...",
     ".WttttWWWWWWWtttttqW..",
     "..WWWW.oooooooWWWttW..",
     ".....oooodddddoooWWW..",
     "......dd..bb.dd.o.o..."], "db-d")
art(["...WttttppppppqqppW.",
     "..WtppqqqqqqqpppptW.",
     "...WWttttttttttttWW.",
     ".....ooooooooooo..."], "pl-d")
art([".WttppqqpppqtW............",
     "WtpqqqpppqqptWWWWW........",
     ".WWtttttttttWtppqtWW......",
     "...ooooooooooWWtttWWW.....",
     "..........oooooooooo......"], "pl-e")
art([".WtppqW....",
     "WtpqqptW...",
     ".WWtttWW...",
     "..ooooo...."], "pl-f")
for nm in ("debris-beam", "db-b", "db-c", "plank-a", "plank-b", "plank-c", "pl-e"):
    OUTS[nm + "-m"] = None  # filled in main from the loaded or drawn piece (a mirror, nothing else changed)


# ============== 7. hearths: soot one step darker (stone 1 to 0 in the hand placed soot boxes), ash one step lighter (stone 2 to 3, 3 to 4) ==============
SOOT_N = [(4, 7, 10, 2), (17, 6, 8, 2), (19, 21, 2, 2)]
ASH_N = (2, 41, 27, 5)
SOOT_W = [(30, 36, 3, 2), (24, 7, 15, 2), (34, 14, 2, 3), (8, 21, 4, 1)]
ASH_W = (2, 41, 43, 5)


def hearth(a, soot, ash):
    s1, s0 = int(R[("stone", 1)]), int(R[("stone", 0)])
    s2, s3, s4 = int(R[("stone", 2)]), int(R[("stone", 3)]), int(R[("stone", 4)])
    for x0, y0, w, h in soot:
        sub = a[y0:y0 + h, x0:x0 + w]
        sub[sub == s1] = s0
        COUNT["soot boxes"] = COUNT.get("soot boxes", 0) + 1
    x0, y0, w, h = ash
    sub = a[y0:y0 + h, x0:x0 + w]
    m3, m2 = sub == s3, sub == s2
    sub[m3] = s4
    sub[m2] = s3
    return a


# ============== 1. Larder floor marks: a dark joint grid (d) and lit checks (u) on the flat grey brown floor, tile (cx, cy) at (560 + 16 cx, 336 + 16 cy) ==============
# horizontal joints: y -> spans (the old tiles' edges, a few gaps where the floor is worn away)
HJ = {336: [(560, 623), (629, 703)], 352: [(560, 590), (597, 703)], 368: [(560, 664), (671, 703)], 384: [(560, 607), (613, 703)],
      400: [(560, 639), (645, 703)], 416: [(560, 575), (582, 703)], 432: [(560, 655), (662, 703)], 448: [(560, 703)], 463: [(560, 618), (624, 703)]}
VJ = {560: [(336, 463)], 576: [(336, 395), (402, 463)], 592: [(336, 427), (433, 463)], 608: [(336, 463)], 624: [(336, 380), (387, 463)],
      640: [(336, 440), (447, 463)], 656: [(336, 463)], 672: [(336, 410), (416, 463)], 688: [(336, 463)], 703: [(336, 463)]}
# lit checks: one char per tile column (0 to 8), digits are the inset variant, '.' is a dark check; rows 0 to 7
LIT = ["1.0.2.3.1", ".2.1.0.2.", "3.1.2.0.3", ".0.3.1.1.", "2.1.0.2.0", ".3.0.2.1.", "1.2.1.3.2", ".0.1.0.2."]
INSET = {"0": (2, 2, 1, 1), "1": (1, 2, 2, 1), "2": (2, 1, 1, 2), "3": (1, 1, 2, 2)}  # left, top, right, bottom
CHIPS = [(571, 351, "s"), (572, 351, "s"), (600, 372, "s"), (601, 373, "s"), (648, 421, "s"), (649, 421, "s"), (588, 444, "s"), (667, 356, "s"),
         (666, 357, "s"), (615, 409, "s")]  # chipped joint corners


def larder_marks():
    m = []
    for y, spans in HJ.items():
        for x0, x1 in spans:
            m += [[x, y, "d"] for x in range(x0, x1 + 1)]
    for x, spans in VJ.items():
        for y0, y1 in spans:
            m += [[x, y, "d"] for y in range(y0, y1 + 1)]
    for cy, row in enumerate(LIT):
        for cx, ch in enumerate(row):
            if ch == ".":
                continue
            l, t, r, b = INSET[ch]
            for y in range(336 + 16 * cy + t, 336 + 16 * cy + 16 - b):
                for x in range(560 + 16 * cx + l, 560 + 16 * cx + 16 - r):
                    m.append([x, y, "u"])
    m += [[x, y, op] for x, y, op in CHIPS]
    COUNT["larder marks"] = len(m)
    return m


def in_hash():
    hh = hashlib.sha256()
    for n in sorted(IN_NAMES):
        hh.update(n.encode())
        hh.update(open(os.path.join(OUT, n + ".png"), "rb").read())
    return hh.hexdigest()


def main():
    if in_hash() != IN_HASH or os.path.exists(os.path.join(OUT, "bh-m.png")):
        sys.exit("hand_v6r9: the V6r7 pieces are not as expected, or V6r9 already ran. Refusing.")
    t = sr.load_all()
    for nm in list(OUTS):
        if OUTS[nm] is None:
            src = OUTS.get(nm[:-2])
            OUTS[nm] = (src if src is not None else t[nm[:-2]])[:, ::-1].copy()
    OUTS["flag-gap-t"] = t["flag-gap"].T.copy()
    OUTS["tile-lift-t"] = t["tile-lift"].T.copy()
    OUTS["crack-wall-m"] = t["crack-wall"][:, ::-1].copy()
    OUTS["hearth-cold-r9"] = hearth(t["hearth-cold-r7"].copy(), SOOT_N, ASH_N)
    OUTS["hearth-wide-cold-r9"] = hearth(t["hearth-wide-cold-r7"].copy(), SOOT_W, ASH_W)
    for n, a in OUTS.items():
        px.write_indexed(a, os.path.join(OUT, n + ".png"))
    json.dump(larder_marks(), open(os.path.join(HERE, "marks-v6r9.json"), "w"))
    print(len(OUTS), "pieces;", COUNT)


if __name__ == "__main__":
    main()
