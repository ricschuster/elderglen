"""site-seed: the building site (note 137, F5l, ruling 10), a picture per building under way.

Writes objects/site-coop.png (96 by 76), site-barn.png (112 by 104), site-stable.png (64 by 60)
and site-silo.png (48 by 96), each with its -winter sibling, and objects/site-spec.json. A site
stands on the farm for the days the Brimmer carpenter builds, until the finished picture takes
its place on the same anchor (bottom centre, the last row). No overhang past the width.
Fresh sawn oak, a step lighter than the finished farm's weathered oak (siding 6, 5, 4 where the
barn has 5, 3, 1), every timber outlined on its own, few and thick. The ground shows through.

Each frame announces its building:
- coop: the gable end on three posts, its plinth open where the people door comes, and the pen's
  bare fence posts at the right, one with the carpenter's hat on it;
- barn: the cross gable over the wide gate opening, the main roof raised on the left half only
  (hip rafter, one common rafter, the ridge beam), the right bay still only post and plate;
- stable: the open front, a low front beam and a high back beam, rafters laid on the left half;
- silo: a low ring of fieldstone, a course higher at the left, upright poles and three hoops, the
  top hoop not yet closed.
The back course of the plinth is drawn nearer than the footprint's back row, under the wall
plate, so it never crosses the gable.

Light from the upper left. Winter: snow as shape on the upper side of beams, rafters, post tops,
plinth, planks and sawhorses, with a soft edge over it so it keeps its shape on white ground.

The seed of the next shape pass. Run from art-source/:
    python3 objects/site-seed.py
Structure pass only: masses, proportions, values, silhouette. It is frozen after the next shape
pass: set FROZEN = True then; the PNGs are the source and this script refuses to write over them
unless --force.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = False
NAMES = ("site-coop", "site-barn", "site-stable", "site-silo")
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


class Site:
    """A canvas that remembers which part painted each pixel, so snow finds the upper sides."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w), np.uint8)
        self.tag = np.zeros((h, w), np.int32)
        self.n = 0
        self.snows = []     # (part, x0, x1, depth)

    def part(self, snow=(), depth=2):
        """Start a new part; snow lists the column spans that carry snow in winter."""
        self.n += 1
        self.snows += [(self.n, x0, x1, depth) for x0, x1 in snow]

    def set(self, x, y, ramp, s):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = c(ramp, s)
            self.tag[y, x] = self.n

    put = set               # mock_buildings' hat() draws through put()

    def shape(self, px_steps, ramp="siding", line=1):
        """Paint {(x, y): step} with a dark line round it."""
        for (x, y) in px_steps:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) not in px_steps:
                    self.set(x + dx, y + dy, ramp, line)
        for (x, y), s in px_steps.items():
            self.set(x, y, ramp, s)


# ---------------------------------------------------------------- the shared parts
# All boxes are the outer size, dark line included.
def post(g, x0, x1, y0, y1, back=0, snow=True):
    """An upright: lit left edge, shaded right edge, a pale sawn top. back: steps darker."""
    g.part([(x0, x1)] if snow else [])
    p = {}
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            s = 6 if x == x0 + 1 else 4 if x == x1 - 1 else 5
            p[x, y] = (7 if y == y0 + 1 and not back else s) - back
    g.shape(p)


def beam(g, x0, x1, y0, y1, back=0, snow=None):
    """A level timber: lit upper edge, shaded underside, sawn ends."""
    g.part([(x0, x1)] if snow is None else snow)
    p = {}
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            p[x, y] = (6 if y == y0 + 1 else 4 if y == y1 - 1 else 5) - back
    if not back:
        for y in range(y0 + 1, y1):
            p[x0 + 1, y] = 7
    g.shape(p)


def brace(g, x0, y0, x1, y1, t=4, dim=0, snow=()):
    """A sloping timber from centre (x0, y0) to (x1, y1), t px across its long side's normal
    row or column; the upper side lit. Rafters and knee braces."""
    g.part(snow)
    p = {}
    steep = abs(y1 - y0) > abs(x1 - x0)
    if steep:
        if y0 > y1:
            x0, y0, x1, y1 = x1, y1, x0, y0
        up = 1 if x1 > x0 else -1           # which side of the timber faces up
        for y in range(y0, y1 + 1):
            cx = int(round(x0 + (x1 - x0) * (y - y0) / (y1 - y0)))
            for k in range(t):
                x = cx - t // 2 + k
                d = t - 1 - k if up > 0 else k          # 0 on the upper side
                p[x, y] = (6 if d == 0 else 4 if d == t - 1 else 5) - dim
    else:
        if x0 > x1:
            x0, y0, x1, y1 = x1, y1, x0, y0
        for x in range(x0, x1 + 1):
            cy = int(round(y0 + (y1 - y0) * (x - x0) / max(1, x1 - x0)))
            for d in range(t):
                p[x, cy - t // 2 + d] = (6 if d == 0 else 4 if d == t - 1 else 5) - dim
    g.shape(p)


def pegs(g, *pts):
    """Peg heads at the joints: a dark pin with a lit upper left."""
    for x, y in pts:                                        # the tag stays the timber's own
        g.a[y, x] = g.a[y, x + 1] = c("siding", 2)
        g.a[y - 1, x] = c("siding", 7)


def plinth(g, x0, widths, y0, y1, dim=0, snow=True):
    """A run of fieldstone: one ledge of stones over a lower course of other joints. widths are
    the upper stones' widths, dark joint included."""
    x1 = x0 + sum(widths)
    g.part([(x0, x1)] if snow else [])
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g.set(x, y, "stone", 0)
    mid = y0 + (y1 - y0) // 2 + 1 if y1 - y0 >= 7 else y1
    x = x0
    for i, w in enumerate(widths):
        for yy in range(y0 + 1, mid):
            for xx in range(x + 1, x + w):
                s = 4 if yy == y0 + 1 else 3 if i % 3 != 1 else 2
                g.set(xx, yy, "stone", s - dim)
        x += w
    if mid == y1:
        return
    x = x0
    low = [widths[0] + widths[1] // 2] + [w for w in widths[2:]] if len(widths) > 1 else widths
    low.append(x1 - x0 - sum(low))
    for i, w in enumerate(low):
        for yy in range(mid + 1, y1):
            for xx in range(x + 1, min(x + w, x1)):
                g.set(xx, yy, "stone", (3 if yy == mid + 1 and i % 2 == 0 else 2) - dim)
        x += w


def stack_long(g, x0, x1, base, ends, tops=2):
    """Planks stacked with the long side to us: ends lists each layer's (left, right) inset from
    the ground up, tops the planks seen on the top."""
    g.part()
    for bx in (x0 + 3, x1 - 6):                             # two bearers keep it off the ground
        for y in (base - 1, base):
            for x in range(bx, bx + 4):
                g.set(x, y, "siding", 1 if y == base else 2)
    y = base - 2
    for i, (l, r) in enumerate(ends):
        g.part()
        p = {(x, yy): (5 if yy == y - 1 else 4) for yy in (y - 1, y)
             for x in range(x0 + 1 + l, x1 - r)}
        for yy in (y - 1, y):
            p[x1 - r - 1, yy] = 7                           # the sawn end
        g.shape(p)
        y -= 3
    l, r = ends[-1]
    for i in range(tops):                                   # the top, seen from above
        g.part([(x0 + l + i, x1 - r - 1 + i)] if i == tops - 1 else [])
        p = {(x, y + 1 - dy): 6 for dy in (0, 1) for x in range(x0 + 1 + l + i, x1 - r - 1 + i)}
        g.shape(p, line=2 if i < tops - 1 else 1)
        y -= 2 if i else 3


def stack_ends(g, x0, base, cols, rows, back, w=7):
    """Planks stacked with the sawn ends to us: cols by rows ends, back px of the top behind."""
    top = base - 1 - rows * 4
    x1 = x0 + cols * w
    g.part()
    for bx in (x0 + 2, x1 - 6):                             # two bearers keep it off the ground
        g.shape({(x, y): 3 for x in range(bx, bx + 5) for y in (base, base + 1)})
    g.part([(x0, x1)], depth=4)
    p = {}
    for y in range(top - back, top):
        for x in range(x0 + 1, x1):
            p[x, y] = 2 if (x - x0) % w == 0 else 6 if (x - x0) % w < 4 else 5
    g.shape(p)
    for r in range(rows):
        for k in range(cols):
            g.part()
            sh = (0, 1, 0, 0)[(r + k) % 4]                  # an end pushed back here and there
            g.shape({(x, y): (7 if y == base - 4 - r * 4 else 5) - sh
                     for y in range(base - 4 - r * 4, base - 1 - r * 4)
                     for x in range(x0 + 1 + k * w, x0 + (k + 1) * w)})


def sawhorse(g, x0, x1, top, foot, plank=None):
    """A trestle: a thick level beam on two splayed legs; plank: (x0, x1) of a board
    lying across it, part sawn."""
    for cx, d in ((x0 + 3, -2), (x1 - 3, 2)):
        brace(g, cx, top + 3, cx + d, foot - 1, t=2)
    beam(g, x0, x1, top, top + 4, snow=None if plank is None else ())
    if plank:
        beam(g, plank[0], plank[1], top - 3, top)
        cut = plank[1] - 5
        g.set(cut, top - 2, "siding", 1)
        g.set(cut, top - 1, "siding", 1)


def ladder(g, x0, x1, y0, y1, lean=3):
    """A ladder leaning on the frame, its head lean px to the right of its foot."""
    for y in range(y0 + 4, y1 - 2, 6):                      # rungs first, rails over them
        o = int(round(lean * (y1 - y) / (y1 - y0)))
        for x in range(x0 + o, x1 + o):
            g.part()
            g.set(x, y, "siding", 6)
            g.set(x, y + 1, "siding", 1)
    for x in (x0, x1):
        brace(g, x, y1 - 1, x + lean, y0, t=2)


def shavings(g, *pts):
    """Curls of sawn oak on the ground: (x, y, length)."""
    g.part()
    for x, y, n in pts:
        for k in range(n):
            g.set(x + k, y, "siding", 6 if k else 7)
        g.set(x + n - 1, y + 1, "siding", 3)


def snow(g):
    """The winter sibling: snow on the upper side of every part that asked for it, where that
    side is in the open; white, a cooler foot on the shaded end, a soft edge above it."""
    out = g.a.copy()
    for part, x0, x1, depth in g.snows:
        for x in range(max(0, x0), min(g.w - 1, x1) + 1):
            ys = np.nonzero(g.tag[:, x] == part)[0]
            if not len(ys):
                continue
            y = int(ys[0])
            if y and g.tag[y - 1, x] > part:
                continue                                    # covered by a part in front
            if y and g.a[y - 1, x] == 0 and x0 < x < x1:
                out[y - 1, x] = c("lawn", 2)
            d = depth if x0 < x < x1 else 1
            for k in range(d):
                if y + k < g.h and g.tag[y + k, x] == part:
                    out[y + k, x] = c("lawn", 7 if k < d - 1 or d == 1 else 5)
    return out


# ---------------------------------------------------------------- the four sites
def coop():
    g = Site(96, 76)
    F = 75                                                  # the ground row
    plinth(g, 2, [9, 12, 8, 13, 10, 8], 46, 51, dim=1)     # the back course
    sawhorse(g, 40, 54, 57, 69)
    # the front course, open for the door (x 17 to 32)
    plinth(g, 0, [9, 7], 67, F)
    plinth(g, 33, [8, 10, 7, 5], 67, F)
    # the gable end
    brace(g, 55, 52, 48, 45, t=3)                           # the knee brace, right bay
    post(g, 2, 8, 40, 68, snow=False)
    post(g, 33, 39, 40, 68, snow=False)
    post(g, 55, 61, 40, 68, snow=False)
    post(g, 29, 34, 8, 38, snow=False)                      # the king post
    beam(g, 0, 63, 36, 42, snow=((9, 27), (35, 55)))
    brace(g, 61, 36, 32, 7, t=5, dim=1, snow=((36, 60),))
    brace(g, 2, 36, 31, 7, t=5, snow=((3, 34),))
    pegs(g, (4, 39), (35, 39), (57, 39), (31, 12))
    # the pen: the bare fence posts, the planks between them, the hat
    post(g, 70, 74, 42, 56, back=1)
    stack_long(g, 65, 93, 70, [(0, 1), (2, 0), (0, 3)], tops=2)
    post(g, 91, 95, 48, F)
    mb.hat(g, 72, 42, 9, ("cloth", 1), ("cloth", 2), "round", ("linen", 2))
    shavings(g, (41, 64, 2), (52, 62, 2), (22, 72, 3), (27, 66, 2), (68, 74, 3), (80, 73, 2))
    return g


def barn():
    g = Site(112, 104)
    F = 103
    plinth(g, 2, [10, 13, 9, 12, 14, 8, 11, 13, 9, 8], 66, 72, dim=1)
    stack_ends(g, 45, 95, 3, 3, 7)
    sawhorse(g, 82, 99, 80, 95, plank=(79, 101))
    plinth(g, 0, [9, 7], 94, F)
    plinth(g, 33, [6], 94, F)
    plinth(g, 72, [8, 11, 9, 11], 94, F)
    # the main roof, up on the left half only
    beam(g, 17, 72, 6, 12, snow=((18, 71),))
    brace(g, 31, 13, 22, 54, t=4, dim=1)
    brace(g, 20, 10, 3, 54, t=5, snow=())
    # the walls
    brace(g, 103, 70, 95, 62, t=3)
    brace(g, 43, 65, 50, 58, t=3)
    brace(g, 68, 65, 61, 58, t=3)
    post(g, 2, 8, 58, 95, snow=False)
    post(g, 33, 39, 58, 95, snow=False)
    post(g, 72, 78, 58, 95, snow=False)
    post(g, 103, 109, 48, 95)                               # stands past the plate, uncut
    ladder(g, 14, 22, 48, 101)
    # the cross gable over the gate
    post(g, 53, 58, 12, 56, snow=False)
    beam(g, 0, 111, 54, 60, snow=((9, 32), (40, 52), (59, 71), (79, 102)))
    brace(g, 76, 54, 56, 22, t=5, dim=1, snow=((60, 76),))
    brace(g, 35, 54, 55, 22, t=5, snow=((36, 57),))
    pegs(g, (4, 57), (35, 57), (74, 57), (105, 57), (55, 27), (55, 9))
    shavings(g, (46, 98, 3), (58, 96, 2), (65, 100, 3), (84, 88, 2), (94, 91, 3), (27, 99, 2))
    return g


def stable():
    g = Site(64, 60)
    F = 59
    plinth(g, 4, [8, 11, 7, 12, 9, 8], 37, 43, dim=1)
    post(g, 48, 52, 4, 38, back=1, snow=False)              # the back posts
    post(g, 11, 15, 4, 38, back=1, snow=False)
    beam(g, 5, 58, 1, 6, snow=((6, 57),))
    for x0, x1 in ((4, 8), (18, 20), (32, 32)):             # rafters, the left half only
        brace(g, x0, 22, x1, 4, t=3)
    stack_long(g, 12, 35, 54, [(0, 0), (1, 2)], tops=2)
    brace(g, 9, 32, 15, 26, t=3)
    brace(g, 54, 32, 48, 26, t=3)
    post(g, 2, 8, 24, 56, snow=False)
    post(g, 55, 61, 24, 56, snow=False)
    beam(g, 0, 63, 20, 26, snow=((1, 15), (22, 62)))
    plinth(g, 0, [10], 55, F)                               # the stone pads
    plinth(g, 53, [10], 55, F)
    pegs(g, (4, 23), (57, 23))
    # a short trestle at the open right side
    sawhorse(g, 39, 52, 46, 58)
    shavings(g, (14, 57, 3), (26, 58, 2), (36, 57, 2))
    return g


def silo():
    g = Site(48, 96)
    cx, rx, ry = 23.5, 20.5, 6

    def arc(x, cy, r=rx, e=ry):
        """The ellipse's half height at column x."""
        t = 1 - ((x - cx) / r) ** 2
        return e * max(0.0, t) ** 0.5

    def hoop(cy, front, x0=3, x1=44):
        g.part([(x0 + 2, x1 - 2)] if front else [])
        p = {}
        for x in range(x0 + 1, x1):
            h = arc(x, cy)
            y = int(round(cy + (h if front else -h)))
            for k in range(3 if front else 2):
                p[x, y + k] = ((6, 5, 4)[k] if x < 34 else (5, 4, 4)[k]) if front else 4 - k
        g.shape(p)

    # the ring: the far rim, the dark inside, the near wall
    g.part([(6, 41)])
    for x in range(3, 45):
        h = arc(x, 75)
        for y in range(int(round(74 - h)), int(round(75 + h)) + 1):
            g.set(x, y, "stone", 0 if y == int(round(74 - h)) else 3 if y < 74 - h + 3 else 1)
    for cy in (51, 32, 13):
        hoop(cy, False, *((3, 31) if cy == 13 else (3, 44)))
    post(g, 21, 25, 4, 71, back=1)
    post(g, 3, 8, 0, 76)
    post(g, 39, 44, 8, 76)
    hoop(51, True)
    hoop(32, True)
    hoop(13, True, 3, 20)                                   # still open at the right
    pegs(g, (5, 53), (41, 53), (5, 34), (41, 34), (5, 15))
    g.part([(4, 43)], depth=3)
    widths = ([7, 9, 6, 9, 10], [8, 10, 9, 7, 8], [5, 9, 8, 11, 9], [9, 8, 10, 8, 7])
    for x in range(3, 45):
        h = arc(x, 75)
        yl = int(round(75 + h))                             # the ledge all round
        y0, y1 = yl - (5 if x < 19 else 0), int(round(88 + h))
        for y in range(y0, y1 + 1):
            d = y - yl + 5
            row, r = min(3, d // 5), d % 5
            edges = np.cumsum([3] + widths[row])
            s = 4 if y == y0 + 1 else 3 if r < 3 else 2
            if x > 33:
                s -= 1
            if r == 0 or x in edges or x in (3, 44) or y == y1 or (y < yl and x == 18):
                s = 0 if y in (y0, y1) or x in (3, 18, 44) else 1
            g.set(x, y, "stone", s)
    # a small pile of short planks in front, and shavings
    stack_long(g, 25, 46, 95, [(0, 1), (2, 0)], tops=1)
    shavings(g, (2, 93, 3), (13, 94, 2))
    return g


ABOUT = {
    "site-coop": ("coop", 6, 3), "site-barn": ("barn", 7, 4),
    "site-stable": ("stable", 4, 2), "site-silo": ("silo", 3, 3),
}
spec = {
    "comment": "The building site (note 137, F5l, ruling 10): one picture per building under way, "
    "objects/site-*.png with a -winter sibling, seeded by objects/site-seed.py. All numbers in the "
    "picture's pixels. Anchor bottom centre on the last row, as the finished building; no overhang "
    "past the width. The whole footprint is solid. The frame is open: the ground shows through.",
}
for name, make in zip(NAMES, (coop, barn, stable, silo)):
    g = make()
    px.write_indexed(g.a, os.path.join(HERE, name + ".png"))
    px.write_indexed(snow(g), os.path.join(HERE, name + "-winter.png"))
    of, fw, fh = ABOUT[name]
    spec[name] = {
        "of": of,
        "width": g.w,
        "height": g.h,
        "anchor": {"x": g.w // 2, "y": g.h - 1},
        "footprint": {"w": fw, "h": fh},
        "solid": {"x": 0, "y": g.h - fh * 16, "w": fw * 16, "h": fh * 16},
    }
    print("wrote", name, g.a.shape)
with open(os.path.join(HERE, "site-spec.json"), "w") as f:
    json.dump(spec, f, indent=2)
    f.write("\n")
