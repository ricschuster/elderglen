"""FB (note 130, "The other four styles"): the Brimmer furniture style set.

Brimmer homes are burrows (note 126): low, round and soft, honey oak and walnut, patchwork
quilts, brass hat pegs, ledgers and favour boards, round windows. Pieces sit a little lower
than the human country ones (`art-source/furniture/human/`), with the same view, outline and
sizing rule.

Seed script, a step on from FA2's character grids: most grids are drawn in MATERIAL letters
(`FAM`) and a small shader picks the step of each pixel, so every patch, board and cushion gets
the same rounded shading lit from the top left:

- the pixels of one letter that touch (4 ways, either case) are one part;
- inside a part a soft ramp falls from the top left to the bottom right;
- a part's top row takes one step up, its bottom row one step down (its own rim);
- a lower case letter is the same part one step darker (grain, seams, folds).

Other characters are direct colours (`KEY`); '.' is index 0 and '|' only a reading aid. After
the first write the PNGs are the source (the shape pass edits them).

Materials: honey oak on `hair`, walnut on `soil`, brass and mustard cloth on `gold`, patchwork
in madder (`fruit`), teal (`sage`), plum (`root`), woad (`azure`) and green (`crop`), cream
cloth and paper on `cream` and `linen`, brick on `roof`, hearth stone on `wool`, cork on
`thatch`, copper on `amber`, plaster on `dirt`, leaves on `leaf`.

    python3 art-source/furniture/brimmer/hand_fb.py [--review] [--force]

Frozen since the FBb shape pass: the PNGs are the source and the script refuses to overwrite
an existing PNG unless given `--force` (which redraws the seed over the hand pass).
`--review` renders `art-source/build/review/fb-room.png` from the PNGs on disk.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import px  # noqa: E402

TOP = {}
for (_r, _s) in px.INDEX_OF:
    TOP[_r] = max(TOP.get(_r, 0), _s)


def I(ramp, step):
    return px.INDEX_OF[(ramp, max(0, min(TOP[ramp], step)))]


def ramp(name, lo, hi):
    return [(name, s) for s in range(lo, hi + 1)]


# material letter: (steps dark to light, the base step's place in that list)
FAM = {
    "H": (ramp("hair", 1, 5) + [("gold", 3)], 3),          # honey oak
    "N": (ramp("soil", 1, 4) + [("siding", 4)], 2),        # walnut
    "X": (ramp("gold", 0, 4), 2),                          # brass
    "M": (ramp("gold", 0, 4), 2),                          # mustard cloth
    "R": (ramp("fruit", 0, 4), 2),                         # madder
    "T": (ramp("sage", 0, 4), 2),                          # teal
    "P": (ramp("root", 1, 5), 2),                          # plum
    "W": (ramp("azure", 0, 4), 2),                         # woad
    "G": (ramp("crop", 1, 5), 2),                          # green
    "C": (ramp("cream", 1, 4), 2),                         # cream cloth, candles
    "E": (ramp("linen", 1, 4), 2),                         # pillows
    "B": (ramp("roof", 0, 5), 2),                          # brick
    "S": (ramp("wool", 0, 5), 3),                          # hearth stone
    "K": (ramp("amber", 0, 4), 2),                         # copper
    "Q": ([("dirt", 1), ("dirt", 2), ("dirt", 3), ("dirt", 4)], 2),  # plaster, mortar
    "Z": (ramp("thatch", 2, 6), 2),                        # cork
    "V": (ramp("glass", 0, 3), 2),                         # glass
    "J": (ramp("hair", 0, 4), 2),                          # honey oak in shadow (rims)
    "D": (ramp("soil", 0, 3), 1),                          # walnut in shadow (rims)
    "L": (ramp("leaf", 1, 6), 3),                          # leaves
}
KEY = {
    "O": ("timber", 0),                       # the warm dark outline
    "~": ("timber", 1),                       # ink, wick, deep cracks
    "#": ("stone", 0),                        # soot
    "`": ("soil", 0),                         # the deepest shadow inside a shelf
    ":": ("soil", 1),
    "=": ("cream", 4), "-": ("cream", 3),     # paper, lit and shaded
    "!": ("fruit", 3),                        # red pins, red ink
    "&": ("wall", 2), "^": ("wall", 3), "*": ("wall", 4), "%": ("wall", 5),   # fire
    "$": ("bloom", 2), "@": ("gold", 4),
    "1": ("leaf", 1), "2": ("leaf", 2), "3": ("leaf", 3), "4": ("leaf", 4),
    "5": ("leaf", 5), "6": ("leaf", 6),
    "7": ("cloth", 3), "8": ("cloth", 4), "9": ("cloth", 5), "0": ("bloom", 1),
    "+": ("azure", 3), "?": ("azure", 4),     # sky in the panes
}
FLAME = set("&^*%$@")
SHINE = set("HNXKV")  # wood, brass, copper and glass may take a second lit step


def rows_of(rows):
    return [r.replace("|", "") for r in rows]


def shade(grid, q=(7, 5, 0)):
    """Material letters to palette indices (see the module note); `q` is the quilt's patch
    width, height and colour seed."""
    grid = rows_of(grid)
    h, w = len(grid), len(grid[0])
    for y, r in enumerate(grid):
        assert len(r) == w, (y, len(r), r)
    up = [[c.upper() if c.upper() in FAM and c not in "/\\" else None for c in r]
          for r in grid]
    part = -np.ones((h, w), int)
    boxes = []
    for y in range(h):
        for x in range(w):
            if up[y][x] is None or part[y, x] >= 0:
                continue
            k = len(boxes)
            stack, pts = [(y, x)], []
            part[y, x] = k
            while stack:
                cy, cx = stack.pop()
                pts.append((cy, cx))
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and part[ny, nx] < 0 \
                            and up[ny][nx] == up[y][x]:
                        part[ny, nx] = k
                        stack.append((ny, nx))
            ys = [p[0] for p in pts]
            xs = [p[1] for p in pts]
            boxes.append((min(xs), min(ys), max(xs), max(ys)))
    a = np.zeros((h, w), np.uint8)
    quilt(grid, a, *q)
    for y in range(h):
        for x in range(w):
            ch = grid[y][x]
            if ch in "./\\":
                continue
            if up[y][x] is None:
                a[y, x] = I(*KEY[ch])
                continue
            steps, base = FAM[up[y][x]]
            k = part[y, x]
            x0, y0, x1, y1 = boxes[k]
            u = (x - x0) / max(1, x1 - x0)
            v = (y - y0) / max(1, y1 - y0)
            s = u * 0.55 + v * 0.45
            lo, hi = (0.1, 0.9) if (x1 - x0 > 14 and y1 - y0 > 10) else (0.28, 0.72)
            t = base + (1 if s < lo else (-1 if s > hi else 0))
            top = y == 0 or part[y - 1, x] != k
            bot = y == h - 1 or part[y + 1, x] != k
            left = x == 0 or part[y, x - 1] != k
            right = x == w - 1 or part[y, x + 1] != k
            if top:
                t += 1
                if left and y1 > y0:
                    t += 1
            if bot and y1 > y0:
                t -= 1
            if right and not top and x1 > x0:
                t -= 1
            if up[y][x] not in SHINE:
                t = min(t, base + 1)  # cloth, stone and leaves never go pale
            if ch.islower():
                t -= 1
            a[y, x] = I(*steps[max(0, min(len(steps) - 1, t))])
    # seal the silhouette: a lit pixel left on the edge becomes outline (flames stay)
    flame = {I(*KEY[c]) for c in FLAME}
    for y in range(h):
        for x in range(w):
            if a[y, x] == 0 or a[y, x] in flame or px.STEP_OF[a[y, x]] <= 1:
                continue
            if any(not (0 <= y + dy < h and 0 <= x + dx < w) or a[y + dy, x + dx] == 0
                   for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                a[y, x] = I("timber", 0)
    return a


QUILT = [("fruit", 2), ("gold", 2), ("sage", 2), ("root", 3), ("azure", 2), ("crop", 3),
         ("cream", 3), ("fruit", 2), ("sage", 2)]
ORDER = [0, 3, 1, 5, 2, 4, 6, 1, 3, 0, 4, 2, 5, 7, 2, 0, 6, 3, 1, 4, 8, 5, 0, 2]


def quilt(grid, a, pw, ph, seed):
    """Patchwork for '/' (the quilt's top) and '\\' (where it hangs over the edge): a madder
    border, patches with stitched joins and a tie in each, the whole quilt rounded off at its
    far edges and lit from the top left."""
    pts = [(y, x) for y, r in enumerate(grid) for x, c in enumerate(r) if c == "/"]
    if not pts:
        return
    y0 = min(p[0] for p in pts)
    y1 = max(p[0] for p in pts)
    x0 = min(p[1] for p in pts)
    x1 = max(p[1] for p in pts)
    for y, r in enumerate(grid):
        for x, c in enumerate(r):
            if c not in "/\\":
                continue
            face = c != "/"
            border = x - x0 < 2 or x1 - x < 2 or (not face and (y - y0 < 1 or y1 - y < 1))
            i, j = (x - x0 - 2) // pw, (y - y0 - 1) // ph
            if face:
                j = 99
            pick = ORDER[(i * 7 + j * 5 + seed) % len(ORDER)] if not face else \
                ORDER[(i * 3 + seed) % len(ORDER)]
            ramp_, step = ("fruit", 1) if border else QUILT[pick]
            lx, ly = (x - x0 - 2) % pw, (y - y0 - 1) % ph
            t = 0
            if not border:
                if ly == 0 and not face:
                    t += 1                     # the patch's puffed top
                if lx == pw - 1 or (ly == ph - 1 and not face):
                    t -= 1                     # the stitched join
                if lx == pw // 2 and ly == ph // 2 and not face:
                    t = -1                     # a tie
            u = (x - x0) / max(1, x1 - x0)
            v = (y - y0) / max(1, y1 - y0)
            if u + v < 0.35:
                t += 1
            if u > 0.88 or face:
                t -= 1
            a[y, x] = I(ramp_, step + max(-2, min(1, t)))


def canvas(w, h):
    return [["."] * w for _ in range(h)]


def stamp(g, small, x0, y0):
    for dy, line in enumerate(rows_of(small)):
        for dx, ch in enumerate(line):
            if ch != "." and 0 <= y0 + dy < len(g) and 0 <= x0 + dx < len(g[0]):
                g[y0 + dy][x0 + dx] = ch
    return g


def text(g):
    return ["".join(r) for r in g]


def fit(rows, w, h, top=False):
    rows = rows_of(rows)
    for r in rows:
        assert len(r) == w, (len(r), r)
    pad = ["." * w] * (h - len(rows))
    return rows + pad if top else pad + rows


def ellipse(g, cx, cy, rx, ry, ch, outline=True):
    """A filled ellipse of letter `ch` with a one pixel outline."""
    h, w = len(g), len(g[0])
    inside = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                inside[y, x] = True
    for y in range(h):
        for x in range(w):
            if not inside[y, x]:
                continue
            edge = any(not (0 <= y + dy < h and 0 <= x + dx < w and inside[y + dy, x + dx])
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            g[y][x] = "O" if (edge and outline) else ch
    return inside


# ---------------------------------------------------------------- burrow chair, 16x32
CHAIR_0 = [  # a round spoon back with a round hole, a patchwork cushion, stubby legs
    ".....OOO|OOO.....",
    "...OOHHH|HHHOO...",
    "..OHHHHH|HHHHHO..",
    "..OHHHOO|OOHHHO..",
    "..OHHO..|..OHHO..",
    "..OHHO..|..OHHO..",
    "..OHHHOO|OOHhHO..",
    "..OHhHHH|HHHhHO..",
    ".OOOOOOO|OOOOOOO.",  # 19 the seat's back edge
    ".OMMMMRR|RRTTTTO.",  # 20 patchwork cushion
    ".OMMMMRR|RRTTTTO.",
    ".OPPPPWW|WWMMMMO.",
    ".OPPPPWW|WWMMMMO.",
    ".OppppWw|wwMmmmO.",  # 24 the cushion's front roll
    ".OOOOOOO|OOOOOOO.",
    ".OHHHHHH|HHHHHHO.",  # 26 the apron
    ".OHHhHHH|HHHhHHO.",
    "..OOOOOO|OOOOOO..",
    "..OHHO..|..OHHO..",  # 29 turned stubby legs
    "..OHHO..|..OHHO..",
    "..OOOO..|..OOOO..",
]
CHAIR_1 = [  # facing left: the round back edge on at the right
    "........|..OOO...",
    "........|.OHHHO..",
    "........|.OHHhO..",
    "........|.OHHO...",
    "........|.OHhO...",
    "........|.OHHO...",
    "........|.OHHO...",
    "........|.OHHO...",
    "........|.OHhO...",
    ".OOOOOOO|OOHHO...",  # 20 the seat
    ".OMMMMRR|RRHHO...",
    ".OMMMMRR|RRHHO...",
    ".OPPPPTT|TTHHO...",
    ".OPPPPTT|TTHHO...",
    ".OppppTt|ttHHO...",
    ".OOOOOOO|OOHHO...",
    ".OHHHHHH|HOHHO...",
    ".OHhHHHH|hOHhO...",
    "..OOOOOO|OOHHO...",
    "..OHHO..|.OHHO...",
    "..OHHO..|.OHHO...",
    "..OOOO..|.OOOO...",
]
CHAIR_2 = [  # facing up: the back of the spoon back, the cushion showing at its sides
    ".....OOO|OOO.....",
    "...OOHHH|HHHOO...",
    "..OHHHHH|HHHHHO..",
    "..OHHHOO|OOHHHO..",
    "..OHHO..|..OHHO..",
    "..OHHO..|..OHHO..",
    "..OHHHOO|OOHhHO..",
    "..OHhHHH|HHHhHO..",
    ".OOOHHHH|HHHHOOO.",  # 19
    ".OMOHHHH|HHHHOTO.",
    ".OMOHHhH|HHHHOTO.",
    ".OPOHHHH|HHhHOMO.",
    ".OPOHHHH|HHHHOMO.",
    ".OpOHHHH|HHHHOmO.",
    ".OOOOOOO|OOOOOOO.",
    ".OHHHHHH|HHHHHHO.",
    ".OHHhHHH|HHHhHHO.",
    "..OOOOOO|OOOOOO..",
    "..OHHO..|..OHHO..",
    "..OHHO..|..OHHO..",
    "..OOOO..|..OOOO..",
]

# ---------------------------------------------------------------- patchwork wingback, 16x32
ARM_0 = [  # a domed back, the wings' inner faces in shade, round arm rolls, a skirt
    "...OOOOO|OOOOO...",  # 8
    "..OMMMMR|RRRTTO..",
    ".OMMMMMR|RRRTTTO.",
    "OmmMMMMR|RRRTTttO",  # 11 the wings
    "OmmMMMMR|RRRTTttO",
    "OwwWWWWM|MMMRRrrO",
    "OwwWWWWM|MMMRRrrO",
    "OwwWWWWM|MMMRRrrO",
    "OwwWWWWM|MMMRRrrO",
    "OttTTTTW|WWWMMmmO",
    "OttTTTTW|WWWMMmmO",
    "OttOOOOO|OOOOOmmO",  # 19 the seat's back edge
    "OOOOMMMM|RRRROOOO",  # 20 the arm rolls' tops
    "OTTOMMMM|RRRROTTO",
    "OTtOMMMM|RRRROTtO",
    "OTTOmmmm|rrrrOTTO",  # 23 the cushion's front roll
    "OTTOOOOO|OOOOOTTO",
    "OTTOWWWW|MMMMOTTO",  # 25 the skirt
    "OTTOWWWW|MMMMOTTO",
    "OttOwWWw|mMMmOttO",
    "OOOOOOOO|OOOOOOOO",
    ".ONNO...|...ONNO.",  # 29 walnut bun feet
    ".ONNO...|...ONNO.",
    "..OO....|....OO..",
]
ARM_1 = [  # facing left: the back at the right, the near wing, the seat, the near arm
    "........|..OOO...",  # 8
    "........|.OMMMO..",
    "........|.OMMMMO.",
    "......OO|OOMMMMO.",
    ".....OWW|WWMMMMO.",
    "....OWWW|WWTTTTO.",
    "....OWWW|WWTTTTO.",
    "....OWWW|WWTTTTO.",
    "....OwWW|WWTTtTO.",
    "....OwwW|WWTTTTO.",
    "..OOOOOO|OORRRRO.",  # 18
    ".OMMMMMM|MORRRRO.",  # 19 the seat
    ".OmMMMMM|MORRRRO.",
    ".OOOOOOO|OORRRRO.",  # 21 the near arm's roll
    "OTTTRRRR|RORRRRO.",
    "OTtTRRRR|RORRRRO.",
    "OTTTRRRR|RORRrRO.",
    "OTTTMMMM|MORRRRO.",
    "OTTTMMMM|MORRRRO.",
    "OttTmMMM|mORRRRO.",
    ".OOOOOOO|OOOOOOO.",
    ".ONNO...|ONNO....",
    ".ONNO...|ONNO....",
    "..OO....|.OO.....",
]
ARM_2 = [  # facing up: the stitched back of the wingback
    "...OOOOO|OOOOO...",  # 8
    "..OWWWWM|MMMMMO..",
    ".OWWWWWM|MMMMMMO.",
    "OwWWWWWM|MMMMMmmO",
    "OwWWWWWM|MMMMMmmO",
    "OrRRRRRT|TTTTTttO",
    "OrRRRRRT|TTTTTttO",
    "OrRRRRRT|TTTTTttO",
    "OrRRRRRT|TTTTTttO",
    "OmMMMMMW|WWWWWwwO",
    "OmMMMMMW|WWWWWwwO",
    "OmMMMMMW|WWWWWwwO",
    "OmMMMMMW|WWWWWwwO",
    "OtTTTTTR|RRRRRrrO",  # 21
    "OtTTTTTR|RRRRRrrO",
    "OtTTTTTR|RRRRRrrO",
    "OtTTTTTR|RRRRRrrO",
    "OtTTTTTR|RRRRRrrO",
    "OttttttR|rrrrrrrO",
    "OOOOOOOO|OOOOOOOO",
    ".ONNO...|...ONNO.",
    ".ONNO...|...ONNO.",
    "..OO....|....OO..",
]


# ---------------------------------------------------------------- tables, 32x48
def table(w, h, rx, ry, cy, ch, rim_ch, grain_vertical, legs, pedestal=False):
    """An oval top (letter `ch`) with a rim face (`rim_ch`) under its front, on turned legs
    (`legs`: (x, how far up the leg's foot sits)) or on a walnut pedestal."""
    cx = (w - 1) / 2
    g = canvas(w, h)
    rim = 4
    for k in range(rim, 0, -1):
        ellipse(g, cx, cy + k, rx, ry, rim_ch)
    inside = ellipse(g, cx, cy, rx, ry, ch)
    ys, xs = np.nonzero(inside)
    y0, x0 = ys.min(), xs.min()
    for y in range(h):
        for x in range(w):
            if g[y][x] != ch:
                continue
            i, j = (x - x0, y - y0) if grain_vertical else (y - y0, x - x0)
            seam = i % 6 == 5
            streak = (j * 5 + i * 7) % 23 == 0 or (i % 6 == 2 and (j // 5) % 3 == 1)
            if seam or streak:
                g[y][x] = ch.lower()
    legs_top = int(cy + ry + rim)
    if pedestal:
        stamp(g, [
            "..O|NNN|O..",
            "..O|NNN|O..",
            "..O|NNn|O..",
            ".ON|NNN|NO.",
            ".ON|NNN|NO.",
            "ONN|NNn|NNO",
            "ONN|NNN|NNO",
        ], int(cx) - 5, legs_top)
        stamp(g, [  # the splayed feet
            ".OO|OO......|..........|....OO|OO.",
            "ONN|NNOOOOOO|OOOOOOOOOO|OOOOOO|NNO",
            "ONn|NNNNNNNN|NNNNNNNNNN|NNNNNN|nNO",
            ".OO|OOOOOOOO|OOOOOOOOOO|OOOOOO|OO.",
        ], int(cx) - 15, h - 4)
        return text(g)
    for lx, lift in legs:
        bottom = h - 1 - lift
        n = bottom - legs_top
        col = []
        for dy in range(n):
            col.append("OHHO" if dy % 4 != 2 else "OHhO")
        col.append("OOOO")
        for dy, line in enumerate(col):
            yy = legs_top + dy
            for dx, c in enumerate(line):
                if g[yy][lx + dx] == ".":
                    g[yy][lx + dx] = c
        if lift == 0:  # a round turned bulb on the front legs
            yb = bottom - 4
            for dy, line in enumerate([".OO.", "OHHHHO", "OHHhHO", ".OO."]):
                line = line if len(line) == 6 else "." + line + "."
                for dx, c in enumerate(line):
                    if c != "." and 0 <= lx - 1 + dx < w:
                        g[yb + dy][lx - 1 + dx] = c
    return text(g)


def burrow_table(turn):
    if turn == 0:
        return table(32, 48, 15.0, 11.0, 21.0, "H", "J", False,
                     [(8, 3), (20, 3), (4, 0), (24, 0)])
    return table(32, 48, 11.5, 15.0, 17.0, "H", "J", True,
                 [(10, 3), (18, 3), (6, 0), (22, 0)])


def round_table():
    return table(32, 48, 14.6, 11.0, 22.0, "N", "D", False, [], pedestal=True)


# ---------------------------------------------------------------- the quilt bed
def bed_0():
    w, h = 48, 48
    g = canvas(w, h)
    # the round headboard: a half ellipse of honey oak, a round carved sun in its middle
    ellipse(g, 23.5, 21.0, 22.5, 17.5, "H")
    for y in range(21, 27):
        for x in range(w):
            if g[y][x] != ".":
                g[y][x] = "."
    for y in range(3, 21):
        for x in range(w):
            if g[y][x] == "H" and (x - 23.5) ** 2 / 400 + (y - 21) ** 2 / 240 > 1.0 \
                    and (x - 23.5) ** 2 / 400 + (y - 21) ** 2 / 240 < 1.25:
                g[y][x] = "h"  # the moulded rim
    ellipse(g, 23.5, 11.5, 4.5, 4.5, "X")  # a brass sun boss
    stamp(g, ["X"], 22, 10)
    for y, x in ((12, 23), (12, 24), (13, 23)):
        g[y][x] = "x"
    # posts with round knobs at the ends
    for x0 in (0, 43):
        stamp(g, [".OOO.", "OHHHO", "OHhHO", ".OOO.", ".OHO.", "OOHOO"], x0, 12)
    # side rails and the bed's body
    body = ["O" + "." * 46 + "O"] * 0
    for y in range(18, 44):
        g[y][1:47] = list("O" + "." * 44 + "O")
    for y in range(18, 44):
        g[y][0] = "."
        g[y][47] = "."
    # pillows
    for x0 in (3, 24):
        for y in range(18, 25):
            for x in range(x0, x0 + 21):
                edge = y in (18, 24) or x in (x0, x0 + 20)
                corner = (y in (18, 24)) and (x in (x0, x0 + 20))
                if corner:
                    continue
                g[y][x] = "O" if edge else "C"
        g[21][x0 + 9] = "c"
        g[22][x0 + 8:x0 + 12] = list("cccc")
    for x in range(2, 46):
        g[25][x] = "C"   # the sheet turned down
        g[26][x] = "c"
        g[27][x] = "O"
    for y in range(28, 41):
        g[y][2:46] = list("/" * 44)
    for y in range(41, 44):
        g[y][2:46] = list("\\" * 44)
    for x in range(1, 47):
        g[44][x] = "O"
    g[24][1] = g[24][46] = "O"
    # walnut foot rail and feet
    stamp(g, [
        "O" + "N" * 46 + "O",
        "O" + "n" * 3 + "N" * 40 + "n" * 3 + "O",
        "O" * 48,
    ], 0, 43)
    stamp(g, [".OO.", "ONNO"], 1, 46)
    stamp(g, [".OO.", "ONNO"], 43, 46)
    for y in range(18, 43):
        g[y][0] = "."
        g[y][1] = "O"
        g[y][47] = "."
        g[y][46] = "O"
    g[47] = list(".OOOO" + "." * 38 + "OOOO.")
    return text(g)


def bed_1():
    w, h = 32, 64
    g = canvas(w, h)
    # the headboard edge on at the left, a round knob on its top
    stamp(g, ["..OO..", ".OHHO.", "OHHHHO", "OHhHHO", ".OOOO."], 0, 6)
    for y in range(11, 63):
        g[y][0:6] = list("OHHHHO")
        if y % 9 == 4:
            g[y][1:5] = list("HhhH")
        if y in (20, 52):
            g[y][1:5] = list("OOOO")
    g[61][0:6] = list("ONNNNO")
    g[62][0:6] = list("ONNnNO")
    g[63][0:6] = list("OOOOOO")
    # the bed body from the headboard to the foot rail
    for y in range(14, 58):
        g[y][5:31] = list("O" + "." * 24 + "O")
    for x in range(5, 31):
        g[14][x] = "O"
    # pillows, one above the other
    for y0 in (15, 36):
        for y in range(y0, y0 + 21):
            for x in range(6, 14):
                edge = y in (y0, y0 + 20) or x in (6, 13)
                if (y in (y0, y0 + 20)) and (x in (6, 13)):
                    continue
                g[y][x] = "O" if edge else "C"
        for y in range(y0 + 8, y0 + 12):
            g[y][9] = "c"
    for y in range(15, 57):
        g[y][14] = "C"
        g[y][15] = "c"
        g[y][16] = "O"
    for y in range(15, 57):
        g[y][17:29] = list("/" * 12)
    g[57][5:31] = list("O" * 26)
    for y in range(58, 61):
        g[y][6:29] = list("\\" * 23)
    g[58][5] = g[59][5] = g[60][5] = "O"
    g[61][5:31] = list("O" * 26)
    # walnut foot rail at the right
    for y in range(12, 62):
        g[y][29:32] = list("ONO") if y not in (12, 61) else list("OOO")
    g[13][29:32] = list("ONO")
    for y in (62, 63):
        g[y][26:32] = list("ONNO.." if y == 62 else "OOOO..")[:6]
    g[62][28:32] = list("ONNO")
    g[63][28:32] = list("OOOO")
    for y in (62, 63):
        g[y][26:28] = list("..")
    return text(g)


# ---------------------------------------------------------------- rugs
BRAID = [("fruit", [1, 2, 3]), ("cream", [1, 2, 3]), ("hair", [1, 2, 3]), ("gold", [1, 2, 3]),
         ("fruit", [1, 2, 3]), ("sage", [1, 2, 3]), ("cream", [1, 2, 3]), ("hair", [2, 3, 4]),
         ("fruit", [1, 2, 3])]  # strands from the outside in: madder, cream, honey, mustard


def braided_rug(w, h):
    """A braid coiled round: rings three pixels wide, each a strand colour, a chevron plait."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    long = w >= h
    rad = (min(w, h) - 1) / 2
    half = (max(w, h) - min(w, h)) / 2
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            u, v = (x - cx, y - cy) if long else (y - cy, x - cx)
            su = max(-half, min(half, u))
            dist = np.hypot(u - su, v)
            d = rad + 0.5 - dist
            if d <= 0:
                continue
            if d < 1.0:
                a[y, x] = I("timber", 0)
                continue
            ring = int((d - 1.0) // 3)
            sub = int((d - 1.0) % 3)
            if abs(u) <= half:
                s = u if v < 0 else -u
            else:
                ang = np.arctan2(v, abs(u) - half)
                s = (half * np.sign(u) + ang * max(dist, 1) * np.sign(u))
                s = s if v < 0 else s
            k = (int(np.floor(s / 1.5)) + abs(sub - 1)) % 3
            if ring >= len(BRAID):
                ring = len(BRAID) - 1
            r, steps = BRAID[ring % len(BRAID)]
            tone = [steps[2], steps[1], steps[0]][k]
            if sub == 2 and k == 2:
                tone = max(0, steps[0] - 1)  # the gap between rings
            a[y, x] = I(r, tone)
    return a


def burrow_rug(w, h):
    """An oval hooked rug: a plaited woad border, a madder field, a mustard acorn medallion
    with green oak leaves."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    long = w >= h
    A, B = ((w - 1) / 2, (h - 1) / 2) if long else ((h - 1) / 2, (w - 1) / 2)
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            u, v = (x - cx, y - cy) if long else (y - cy, x - cx)
            rr = np.hypot(u / (A + 0.5), v / (B + 0.5))
            if rr > 1.0:
                continue
            d = (1.0 - rr) * B  # depth in from the edge, in pixels
            loop = (x + y * 2) % 4 < 2  # hooked loops in rows
            if d < 0.9:
                c = ("timber", 0)
            elif d < 3.2:
                c = ("azure", [3, 2, 1][int((x + y) % 3)]) if d > 1.4 else ("azure", 1)
            elif d < 4.0:
                c = ("cream", 3 if loop else 2)
            elif d < 4.8:
                c = ("timber", 1)
            else:
                mr = np.hypot(u / (A * 0.42), v / (B * 0.5))
                if mr < 1.0:
                    c = ("gold", 3 if loop else 2) if mr < 0.85 else ("gold", 1)
                else:
                    c = ("fruit", 2 if loop else 1)
                    if (int(u) % 6 == 0 and int(v) % 4 == 0):
                        c = ("fruit", 3)
            a[y, x] = I(*c)
    # the acorn in the medallion
    acorn = [
        "...OO...",
        "..ONNO..",
        ".OHHHHO.",
        "OHhHHHhO",
        "OKKKKKKO",
        "OKkKKKKO",
        "OKKKKkKO",
        ".OKKKKO.",
        "..OKKO..",
        "...OO...",
    ]
    leaf_l = [
        "....OO",
        "..OGGO",
        ".OGgGO",
        "OGGGO.",
        "OGgO..",
        ".OO...",
    ]
    if not long:
        pass
    sub = shade(acorn)
    ah, aw = sub.shape
    ox, oy = int(cx - aw / 2 + 0.5), int(cy - ah / 2 + 0.5)
    m = sub > 0
    a[oy:oy + ah, ox:ox + aw][m] = sub[m]
    lf = shade(leaf_l)
    lr = shade([r[::-1] for r in leaf_l])
    lh, lw = lf.shape
    if long:
        spots = ((ox - lw, oy + 2, lf), (ox + aw, oy + 2, lr))
    else:
        spots = ((ox - lw + 2, oy - lh + 1, lf), (ox + aw - 2, oy - lh + 1, lr))
    for sx, sy, im in spots:
        mm = im > 0
        a[sy:sy + lh, sx:sx + lw][mm] = im[mm]
    return a


# ---------------------------------------------------------------- hat peg lamp, 16x32
HATLAMP = [
    "................",
    "................",
    "......OOOO......",  # 2 a round glass globe
    ".....OVVVVO.....",
    "....OVVVVVVO....",
    "....OVVV~VVO....",
    "....OVVV~VVO....",
    ".....OVVVVO.....",
    "....OOXXXXOO....",  # 8 the brass cup
    "....OXXXXXXO....",
    ".....OOXXOO.....",
    "..OOO.ONNO......",  # 11 a green felt hat on the top peg
    ".OGGGOONNO......",
    "OGGGGGONNOOOO...",
    "OGGgGGONNOXXO...",  # 14 a brass peg
    "ORRRRRONNOOOO...",
    "OGGGGGGGOO......",  # 16 its brim in front of the pole
    ".OOOOOOOOO......",
    "......ONNO......",
    "......ONnO......",
    "......ONNOOOO...",
    "...OOOONNOXXO...",  # 21 two pegs, a striped scarf on the right
    "...OXXONNOWWO...",
    "...OOOONnORRO...",
    "......ONNOWWWO..",
    "......ONNORRRO..",
    "......ONNOOWWO..",
    ".....ONNNNOOO...",
    "....ONNNNNNO....",
    "...ONNNnNNNNO...",
    "..ONNNNNNNNnNO..",
    "...OOOOOOOOOO...",
]
HATLAMP_LIT = {
    3: ".....OV%VVO.....",
    4: "....OV%$%VVO....",
    5: "....OV^@$^VO....",
    6: "....OVV^&VVO....",
    9: "....OXX@@XXO....",
}

# ---------------------------------------------------------------- favour shelf, 32x32
SHELF = [
    "................|................",
    "...OOOOOOOOOOOOO|OOOOOOOOOOOOO...",  # 1 the favour board, walnut frame
    "...ONNNNNNNNNNNN|NNNNNNNNNNNNO...",
    "...ONOOOOOOOOOOO|OOOOOOOOOOONO...",
    "...ONOZZZZZZZZZZ|ZZZZZZZZZZONO...",
    "...ONOZZZZZZZZZZ|ZZZZZZZZZZONO...",
    "...ONOZZZZZZZZZZ|ZZZZZZZZZZONO...",
    "...ONOZZZZZZZZZZ|ZZZZZZZZZZONO...",
    "...ONOZZZZZZZZZZ|ZZZZZZZZZZONO...",
    "...ONOZZZZZZZZZZ|ZZZZZZZZZZONO...",
    "...ONOZZZZZZZZZZ|ZZZZZZZZZZONO...",
    "...ONOOOOOOOOOOO|OOOOOOOOOOONO...",
    "...ONNNNNNNNNNNN|NNNNNNNNNNNNO...",
    "OOOOOOOOOOOOOOOO|OOOOOOOOOOOOOOOO",  # 13 the top board
    "OHHHHHHHHHHhHHHH|HHHHHHHHhHHHHHHO",
    "OHHHhHHHHHHHHHHH|HHHHHhHHHHHHHHHO",
    "OOOOOOOOOOOOOOOO|OOOOOOOOOOOOOOOO",
    "OHHO````````````|````````````OHHO",  # 17 the open shelf
    "OHHO::::::::::::|::::::::::::OHHO",
    "OHHO::::::::::::|::::::::::::OHHO",
    "OHhO::::::::::::|::::::::::::OHHO",
    "OHHO::::::::::::|::::::::::::OhHO",
    "OHHO::::::::::::|::::::::::::OHHO",
    "OHHO::::::::::::|::::::::::::OHHO",
    "OHHO::::::::::::|::::::::::::OHHO",
    "OOOOOOOOOOOOOOOO|OOOOOOOOOOOOOOOO",  # 25 the bottom board
    "OHHHHHHHHHHHHhHH|HHHHHHHHHHHHHHHO",
    "OHHhHHHHHHHHHHHH|HHHHHHHHHhHHHHHO",
    "OOOOOOOOOOOOOOOO|OOOOOOOOOOOOOOOO",
    ".ONNO...........|...........ONNO.",
    ".ONNO...........|...........ONNO.",
    "..OO............|............OO..",
]
LEDGERS = [  # four tall ledgers, brass bound
    "OOOOOOOOOOOOO",
    "ORROGGOWWORRO",
    "OXXOGGOWWOXXO",
    "ORROGGOWWORRO",
    "ORROGGOWWORRO",
    "ORROXXOWWORRO",
    "ORROGGOWWORRO",
    "OOOOOOOOOOOOO",
]
STACK = [  # ledgers lying flat, an inkpot on top
    "..OOO...",
    ".OKKKO..",
    "OOOOOOOO",
    "ORRRRRRO",
    "O======O",
    "OOOOOOOO",
    "OTTTTTTO",
    "O------O",
]
JAR = [  # a honey jar, a cloth tied over it
    ".OOOO.",
    "OCCCCO",
    ".OOOO.",
    "OVMMVO",
    "OVMMMO",
    "OMMMmO",
    ".OOOO.",
]
NOTE_A = ["..!.", "====", "=~~-", "=~=-", "----"]
NOTE_B = [".!...", "=====", "=~~~-", "=~~=-", "=====", "-----"]
NOTE_C = ["..!", "===", "=~-", "---"]


def favour_shelf():
    g = [list(r) for r in rows_of(SHELF)]
    stamp(g, NOTE_B, 7, 4)
    stamp(g, NOTE_A, 13, 5)
    stamp(g, NOTE_C, 18, 4)
    stamp(g, NOTE_A, 22, 6)
    stamp(g, ["!"], 20, 9)
    stamp(g, LEDGERS, 4, 17)
    stamp(g, STACK, 18, 17)
    stamp(g, JAR, 26 - 6 + 1, 18)
    return text(g)


# ---------------------------------------------------------------- burrow plant, 16x32
def burrow_plant():
    w, h = 16, 32
    a = np.zeros((h, w), np.uint8)
    # three round clumps of greens, lit from the top left, leaf gaps by rule
    clumps = ((4.0, 15.0, 4.6), (11.0, 14.5, 4.4), (7.5, 11.0, 4.8))
    tone = np.full((h, w), -1.0)
    for cx, cy, r in clumps:
        for y in range(h):
            for x in range(w):
                dx, dy = x - cx, y - cy
                d = np.hypot(dx, dy * 1.1)
                if d > r:
                    continue
                lit = -(dx + dy) / (r * 1.5)
                n = ((x * 7 + y * 13) % 5 - 2) * 0.35
                t = 3.6 + 1.6 * lit - 1.3 * (d / r) ** 2 + n
                tone[y, x] = max(tone[y, x], t)
    for y in range(h):
        for x in range(w):
            if tone[y, x] < 0:
                continue
            edge = any(not (0 <= y + dy < h and 0 <= x + dx < w) or tone[y + dy, x + dx] < 0
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            step = 1 if edge else int(max(2, min(6, round(tone[y, x]))))
            a[y, x] = I("leaf", step)
    # red flower heads and a few buds
    for fx, fy in ((9, 9), (12, 12), (3, 13), (7, 15)):
        for dx, dy, c in ((0, 0, ("cloth", 4)), (1, 0, ("cloth", 3)), (0, 1, ("cloth", 3)),
                          (1, 1, ("cloth", 2)), (-1, 0, ("cloth", 3)), (0, -1, ("cloth", 5))):
            a[fy + dy, fx + dx] = I(*c)
    for fx, fy in ((5, 10), (13, 16)):
        a[fy, fx] = I("cream", 4)
    trough = shade(fit([
        "OOOOOOOOOOOOOOOO",  # 20 the lip of the wooden trough
        "OHHHHHHHHHHHHHHO",
        "OOOOOOOOOOOOOOOO",
        "OXHHHHHHHHHHHHXO",
        "OXHHHhHHHHHHHHXO",
        "OXhhhhhhhhhhhhXO",
        "OXHHHHHHHhHHHHXO",
        "OXHHHHHHHHHHHHXO",
        "OXHhHHHHHHHHHhXO",
        ".OOOOOOOOOOOOOO.",
        ".ONNO......ONNO.",
        ".OOOO......OOOO.",
    ], 16, 32))
    m = trough > 0
    out = a.copy()
    out[m] = trough[m]
    # greens spill over the lip, a trailing stem down the front
    for y in range(19, 22):
        for x in range(w):
            if a[y, x] and y < 21:
                out[y, x] = a[y, x]
    for x, y, s in ((3, 21, 3), (3, 22, 2), (4, 23, 4), (3, 24, 3), (12, 21, 4), (12, 22, 3)):
        out[y, x] = I("leaf", s)
    return out


# ---------------------------------------------------------------- burrow hearth, 32x48
def hearth():
    w, h = 32, 48
    g = canvas(w, h)
    # the chimney breast, warm plaster, its sides rounded in
    for y in range(0, 17):
        inset = 3 if y < 15 else 2
        g[y][inset:w - inset] = list("O" + "Q" * (w - 2 * inset - 2) + "O")
    g[0][3:w - 3] = list("O" * (w - 6))
    for y, x in ((3, 9), (5, 20), (8, 12), (10, 23), (12, 7), (6, 15), (13, 17)):
        g[y][x] = "q"
    # a brass candlestick and a honey jar on the mantel
    stamp(g, ["..C..", ".OCO.", ".OCO.", "OXXXO", ".OOO."], 6, 10)
    stamp(g, [".OOOO.", "OCCCCO", ".OOOO.", "OVMMVO", "OMMMmO", ".OOOO."], 21, 9)
    # the honey oak mantel, rounded ends
    stamp(g, [
        ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",
        "OHHHHHHHHHHHhHHHHHHHHHHHHHHHHHHO",
        "OHHhHHHHHHHHHHHHHHHHHHHHhHHHHHHO",
        "OhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhO",
        ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",
    ], 0, 15)
    # the brick surround with a round arch, bricks as their own parts
    for y in range(20, 42):
        g[y][1:31] = list("O" + "." * 28 + "O")
        for x in range(2, 30):
            course = (y - 20) % 3
            if course == 2:
                g[y][x] = "Q"
            else:
                off = 0 if ((y - 20) // 3) % 2 == 0 else 3
                g[y][x] = "Q" if (x + off) % 6 == 0 else "B"
    # the opening: a round arch, soot inside
    cx, top, bot, rx = 15.5, 24, 41, 8.0
    for y in range(top - 3, bot + 1):
        for x in range(2, 30):
            dy = max(0.0, (top + rx) - y)
            d = np.hypot(x - cx, dy)
            if d <= rx:
                g[y][x] = "#"
            elif d <= rx + 1.0:
                g[y][x] = "O"
            elif d <= rx + 3.2:
                # stone voussoirs: joints every few pixels round the arch
                ang = np.degrees(np.arctan2(dy, x - cx)) if dy > 0 else (0 if x > cx else 180)
                joint = int(ang // 22) % 2
                g[y][x] = "S" if joint else "s"
                if d > rx + 2.4:
                    g[y][x] = "O" if (int(ang) % 22) < 3 and dy > 0 else g[y][x]
    # the copper kettle on its crane hook: a bail handle, a lid knob, a spout to the left
    stamp(g, [
        "........~.....",
        "......OOOOOO..",
        ".....O..OO..O.",
        ".....O.OKKO.O.",
        "OO...OOOKKOOO.",
        "OKO.OKKKKKKKKO",
        ".OKOKKKKKKKKKO",
        "..OKKKKKKKKKKO",
        "...OKKKKKKKkKO",
        "....OKKKKkKO..",
        ".....OOOOOO...",
    ], 9, 24)
    stamp(g, [
        "..OO.OOOO.OO..",
        ".OHHOHHhHOHHO.",
        "OHHhOHHHHOHhHO",
        "OOOOOOOOOOOOOO",
    ], 9, 37)
    # the stone hearth slab
    stamp(g, [
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
        "OSSSSSSSSSsSSSSSSSSSSSSsSSSSSSSO",
        "OSSSSsSSSSSSSSSSSSSSSSSSSSSSSSSO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
        "OSSSSSSSSSSSSSSSSsSSSSSSSSSSSSSO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
    ], 0, 42)
    return text(g)


FIRE = [  # from column 8, row 28: flames up both sides of the kettle and under it
    "&..............&",
    "^&............&^",
    "*^&..........&*^",
    "%*^..........^*%",
    "$%*&........&*%$",
    "%$*^&......&^*$%",
    "*%$%*^&..&^*%$%*",
    "^*%$%$*%%*$%$%*^",
    "&^*%$$%$$%$$%*^&",
    ".&^*%*&^^&*%*^&.",
]


def hearth_lit(rows):
    g = [list(r) for r in rows]
    for dy, line in enumerate(FIRE):
        for dx, c in enumerate(line):
            y, x = 28 + dy, 8 + dx
            if c != "." and g[y][x] == "#":
                g[y][x] = c
    for y in range(24, 28):  # firelight on the soot round the arch's top
        for x in range(8, 24):
            if g[y][x] == "#" and (x + y) % 2 == 0:
                g[y][x] = "&"
    for y in range(37, 41):  # glowing embers between the logs
        for x in range(8, 24):
            if g[y][x] == "#":
                g[y][x] = "*" if (x + y) % 3 else "%"
    return text(g)


# ---------------------------------------------------------------- wall pieces, 16x32
def round_window():
    g = canvas(16, 32)
    ellipse(g, 7.5, 10.0, 7.4, 7.4, "H")
    inner = ellipse(canvas(16, 32), 7.5, 10.0, 5.0, 5.0, "x")
    for y in range(32):
        for x in range(16):
            if inner[y, x]:
                d = np.hypot(x - 7.5, y - 10.0)
                if d > 4.4:
                    g[y][x] = "O"
                elif x in (7, 8) or y == 10:
                    g[y][x] = "H" if not (x in (7, 8) and y == 10) else "X"
                else:
                    sky = "?" if (x + y) in (9, 10, 13) or (x - y) in (2,) else "+"
                    g[y][x] = sky if y < 10 else ("+" if (x + y) % 5 else "?")
    for y in range(32):
        for x in range(16):
            if g[y][x] == "H" and np.hypot(x - 7.5, y - 10.0) > 6.2 and (x + y) % 7 == 0:
                g[y][x] = "h"
    for x in range(16):
        g[17][x] = "O"
    stamp(g, ["OOOOOOOOOOOOOOOO", "OHHHHHHHHHHHHHHO", "OHHhHHHHHHHHHhHO", ".OOOOOOOOOOOOOO."],
          0, 17)
    return text(g)


LEDGER_PAINTING = [
    "................",
    ".......OO.......",
    "......OXXO......",
    ".OOOOOOOOOOOOOO.",  # 3 the walnut frame
    ".ONNNNNNNNNNNNO.",
    ".ONOOOOOOOOOONO.",
    ".ONO===!====ONO.",  # 6 a ledger page, a red rule down it
    ".ONO=~~=!~~-ONO.",
    ".ONO===-!===ONO.",
    ".ONO=~~~!~=-ONO.",
    ".ONO====!===ONO.",
    ".ONO=~~=!~~-ONO.",
    ".ONO====!=-=ONO.",
    ".ONO=~~~!~~-ONO.",
    ".ONO==---OOOONO.",
    ".ONOOOOOORRRRO..",  # 15 the red wax seal over the frame
    ".ONNNNNORRrRRO..",
    ".OOOOOOORRRRrO..",
    "........OWOOWO..",
    "........OWO.OWO.",
    "........OO...OO.",
]
WALL_LAMP = [
    "................",
    "................",
    "................",
    ".....OOOOOO.....",  # 3 a round brass back plate
    "....OXXXXXXO....",
    "...OXXXX~XXXO...",
    "...OXXOCCOXXO...",
    "...OXXOCCOXXO...",
    "...OXXOCCOXXO...",
    "...OXXOCCOXXO...",
    "....OXOCCOXO....",
    ".....OOCCOO.....",
    "....OOOOOOOO....",  # 12 the drip cup
    "....OXXXXXXO....",
    ".....OXXXXO.....",
    "......OXXO......",
    "......OXxO......",
    "......OOOO......",
]
WALL_LAMP_LIT = {
    2: "........%.......",
    3: ".....OO%$OO.....",
    4: "....OXX*@*XO....",
    5: "...OXX^$@^XXO...",
    6: "...OX@OCCO@XO...",
}


def patch_rows(rows, patch):
    rows = list(rows_of(rows))
    for y, t in patch.items():
        rows[y] = t.replace("|", "")
    return rows


# ---------------------------------------------------------------- write
def pieces():
    lamp = fit(HATLAMP, 16, 32)
    wl = fit(WALL_LAMP, 16, 32, top=True)
    hr = hearth()
    out = {
        "burrow-chair-0": shade(fit(CHAIR_0, 16, 32)),
        "burrow-chair-1": shade(fit(CHAIR_1, 16, 32)),
        "burrow-chair-2": shade(fit(CHAIR_2, 16, 32)),
        "armchair-0": shade(fit(ARM_0, 16, 32)),
        "armchair-1": shade(fit(ARM_1, 16, 32)),
        "armchair-2": shade(fit(ARM_2, 16, 32)),
        "round-burrow-table-0": shade(burrow_table(0)),
        "round-burrow-table-1": shade(burrow_table(1)),
        "round-table-0": shade(round_table()),
        "quilt-bed-0": shade(bed_0()),
        "quilt-bed-1": shade(bed_1(), (5, 6, 2)),
        "braided-rug-0": braided_rug(48, 48),
        "braided-rug-1": np.ascontiguousarray(np.rot90(braided_rug(48, 48), -1)),
        "burrow-rug-0": burrow_rug(48, 32),
        "burrow-rug-1": burrow_rug(32, 48),
        "hat-peg-lamp-0": shade(lamp),
        "hat-peg-lamp-0-lit": shade(patch_rows(lamp, HATLAMP_LIT)),
        "favour-shelf-0": shade(favour_shelf()),
        "burrow-plant-0": burrow_plant(),
        "burrow-hearth-0": shade(hr),
        "burrow-hearth-0-lit": shade(hearth_lit(hr)),
        "round-window-0": shade(round_window()),
        "ledger-painting-0": shade(fit(LEDGER_PAINTING, 16, 32, top=True)),
        "brimmer-wall-lamp-0": shade(wl),
        "brimmer-wall-lamp-0-lit": shade(patch_rows(wl, WALL_LAMP_LIT)),
    }
    return out


REVIEW = os.path.join(ROOT, "art-source", "build", "review", "fb-room.png")
PEOPLE = os.path.join(ROOT, "art", "people")


def person(kind, layers):
    out = Image.new("RGBA", (16, 36))
    for name in layers:
        im = Image.open(os.path.join(PEOPLE, kind, f"people-{kind}-{name}.png")).convert("RGBA")
        out.alpha_composite(im.crop((0, 0, 16, 36)))
    return out


LIGHTS = (  # (lit picture, its x, its top, glow centre in the room, radius)
    ("burrow-hearth-0-lit", 16, 0, (32, 38), 60),
    ("hat-peg-lamp-0-lit", 136, 32, (144, 37), 64),
    ("brimmer-wall-lamp-0-lit", 64, 0, (72, 6), 30),
)


def room(built, lit):
    import review_shadow as rs
    pal = px.variant_palette("home")
    rgba = {n: Image.fromarray(px.to_rgba(a, pal), "RGBA") for n, a in built.items()}

    def col(r, s):
        return tuple(pal[I(r, s)])
    W, H = 14 * 16, 8 * 16
    out = Image.new("RGBA", (W, H))
    rng = np.random.default_rng(5)
    for y in range(H):
        for x in range(W):
            if y < 2:
                c = col("timber", 0) if y == 0 else col("soil", 2)
            elif y < 30:
                c = col("dirt", 3) if rng.random() > 0.07 else col("dirt", 2)
                if y < 6:
                    c = col("dirt", 2) if rng.random() > 0.2 else col("dirt", 1)
            elif y < 32:
                c = col("soil", 3) if y == 30 else col("soil", 2)
            else:
                fy, fx = y - 32, x + ((y - 32) // 16 % 2) * 8
                seam = fy % 16 == 15 or fx % 16 == 15
                c = col("roof", 1) if seam else col("roof", 2)
                if not seam and (fy % 16 == 0 or fx % 16 == 0):
                    c = col("roof", 3) if (fx + fy) % 3 else col("roof", 2)
            out.putpixel((x, y), (*c, 255))
    sfx = "-lit" if lit else ""

    def pic(n):
        return rgba.get(n + sfx, rgba[n])
    for n, x, y in (("braided-rug-0", 56, 64), ("burrow-rug-0", 152, 88)):
        out.alpha_composite(rgba[n], (x, y))
    for n, c in (("round-window-0", 3), ("brimmer-wall-lamp-0", 4), ("ledger-painting-0", 6),
                 ("round-window-0", 12)):
        out.alpha_composite(pic(n), (c * 16, 0))
    human = person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                               "hair-short-front"])
    brim = person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                 "boots", "hair-curls-short-front"])
    flip = rgba["burrow-chair-1"].transpose(Image.FLIP_LEFT_RIGHT)
    stand = [("burrow-plant-0", 0, 48), ("burrow-hearth-0", 16, 48), ("favour-shelf-0", 112, 48),
             ("hat-peg-lamp-0", 136, 64), ("quilt-bed-0", 160, 64), ("armchair-0", 96, 64),
             ("round-burrow-table-0", 64, 104), (flip, 48, 96), ("burrow-chair-1", 96, 96),
             ("burrow-chair-2", 72, 120), ("round-table-0", 168, 120),
             ("armchair-1", 200, 112), (human, 128, 116), (brim, 32, 120)]
    for n, x, ground in sorted(stand, key=lambda t: t[2]):
        im = n if isinstance(n, Image.Image) else pic(n)
        people = n is human or n is brim
        size = rs.figure_size() if people else rs.prop_size(im.width)
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    if not lit:
        return out
    a = np.array(out).astype(float)
    flame = np.zeros(a.shape[:2], bool)
    keep = {I(*KEY[c]) for c in FLAME}
    for n, x, top, _c, _r in LIGHTS:
        b = built[n]
        m = np.isin(b, list(keep))
        hh, ww = b.shape
        flame[top:top + hh, x:x + ww] |= m[:max(0, min(hh, H - top)), :max(0, min(ww, W - x))]
    a[..., :3] *= np.array([0.30, 0.30, 0.45])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for _n, _x, _t, (cx, cy), r in LIGHTS:
        gl = np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r, 0, 1) ** 1.5
        a[..., :3] += gl[..., None] * np.array([190, 120, 60]) * 0.9
    a[..., :3] = np.clip(a[..., :3], 0, 255)
    orig = np.array(out)
    a[flame] = orig[flame]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def review(built):
    pal = px.variant_palette("home")
    unlit, lit = room(built, False), room(built, True)
    k, pad = 3, 12

    def big(im, z):
        return im.resize((im.width * z, im.height * z), Image.NEAREST)
    top = [big(unlit, k), big(lit, k)]
    crop = [big(unlit.crop((0, 0, 128, 128)), 4), big(lit.crop((0, 0, 128, 128)), 4)]
    strip_ims = [Image.fromarray(px.to_rgba(a, pal), "RGBA") for a in built.values()]
    half = len(strip_ims) // 2 + 1
    strips = []
    for part in (strip_ims[:half], strip_ims[half:]):
        sw = sum(i.width * 3 + 8 for i in part) + 8
        s = Image.new("RGBA", (sw, 3 * 64 + 16), (214, 200, 172, 255))
        x = 8
        for i in part:
            s.alpha_composite(big(i, 3), (x, s.height - 8 - i.height * 3))
            x += i.width * 3 + 8
        strips.append([s])
    rows = [top, crop] + strips
    w = max(sum(p.width + pad for p in r) + pad for r in rows)
    h = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (50, 46, 44, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


NAMES = ("burrow-chair-0", "burrow-chair-1", "burrow-chair-2", "armchair-0", "armchair-1",
         "armchair-2", "round-burrow-table-0", "round-burrow-table-1", "round-table-0",
         "quilt-bed-0", "quilt-bed-1", "braided-rug-0", "braided-rug-1", "burrow-rug-0",
         "burrow-rug-1", "hat-peg-lamp-0", "hat-peg-lamp-0-lit", "favour-shelf-0",
         "burrow-plant-0", "burrow-hearth-0", "burrow-hearth-0-lit", "round-window-0",
         "ledger-painting-0", "brimmer-wall-lamp-0", "brimmer-wall-lamp-0-lit")


def main():
    paths = {n: os.path.join(HERE, n + ".png") for n in NAMES}
    frozen = [n for n, p in paths.items() if os.path.exists(p)]
    if frozen and "--force" not in sys.argv:
        print("frozen: the PNGs are the source since the FBb shape pass; not overwriting",
              len(frozen), "pictures (--force redraws the seed)")
    else:
        built = pieces()
        for n, a in built.items():
            px.write_indexed(a, paths[n])
        print("wrote", len(built))
    if "--review" in sys.argv:
        review({n: px.read_indexed(p) for n, p in paths.items()})
        print("review", REVIEW)


if __name__ == "__main__":
    main()
