"""N3b (note 142): the forge's shell, bare rock beside the dwarf set's dressed stone.

    python3 art-source/interiors/dwarf/seed_forge.py

Writes the shell pictures of map `forge` that the library's set lacks (the signature pieces are
`hand_forge.py`). Every boulder and flag has its place written down below: no scatter, no random numbers.

- `face-rock-0` to `-5` (16x48): one 96 px wide wall of boulders cut in six, so boulders run over the
  column edges. Columns wear them in order; strip 5 joins strip 0. The rows under the rim are the
  overhang's shade, the foot is rubble.
- `face-join-l`: the approved dressed stone (`face-plain-1`) on the left, broken off against the rock on the
  right. It stands before `face-rock-2`.
- `rough-a` to `-d` (48x48): the workshop's worn floor of uneven slabs. All four share the stones round
  their edge, so any block joins any other (`check`).
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("dseed_forge", os.path.join(HERE, "seed.py"))
ds = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ds)
px, K, Lw, Wo, O, O1 = ds.px, ds.K, ds.Lw, ds.Wo, ds.O, ds.O1

# boulders of the rock wall: centre x, centre y, half width, half height, tone (stone step), facet slope
ROCKS = [(8, 13, 14, 8, 2, 1), (31, 11, 13, 7, 3, -1), (55, 14, 14, 8, 2, 1), (78, 11, 13, 7, 3, 1),
         (0, 26, 12, 8, 3, -1), (20, 27, 12, 8, 3, 1), (43, 26, 13, 8, 2, -1), (66, 28, 12, 8, 3, 1),
         (85, 26, 9, 7, 2, -1),
         (9, 40, 12, 8, 2, 1), (31, 41, 13, 7, 3, -1), (53, 40, 11, 7, 3, 1), (76, 41, 14, 8, 2, 1),
         (94, 40, 7, 7, 3, -1)]
# hand placed cracks: runs of pixels from (x, y) by steps
CRACKS = [(24, 23, "drdr"), (62, 24, "dldd"), (34, 38, "rrdr"), (72, 9, "drd"), (4, 23, "ddr"), (80, 38, "rdrr")]
# N3c: long slanting fissures over several boulders, lit along their right lip; and joints closed again (x, y, w, h),
# so two neighbours read as one mass of rock and the wall is less like laid blocks
FISSURES = [(13, 16, "drddrdrddrddrdr"), (51, 21, "ddlddldddlddl"), (88, 15, "ddrdrddrddrd")]
CLOSED = [(27, 30, 9, 8), (64, 16, 9, 7), (1, 31, 8, 6), (81, 30, 8, 7), (47, 31, 6, 6)]
SLANT = .5  # how far a boulder leans, by its facet slope


def lean(x, y, w):
    """The boulder that owns a pixel of the wall: as `nearest`, each one sheared by its own slope."""
    best = []
    for i, (cx, cy, rx, ry, _, slope) in enumerate(ROCKS):
        dy = y - cy
        dx = (x - cx + w // 2) % w - w // 2 + SLANT * slope * dy
        best.append(((abs(dx) / rx) ** 2.2 + (abs(dy) / ry) ** 2.2, i))
    return min(best)[1]


def nearest(x, y, sites, w=None, h=None):
    """The two nearest stones to a pixel (wrapped across `w`, and down `h`), by their own half sizes."""
    ds_ = []
    for i, s in enumerate(sites):
        dx, dy = abs(x - s[0]), abs(y - s[1])
        if w:
            dx = min(dx, w - dx)
        if h:
            dy = min(dy, h - dy)
        ds_.append(((dx / s[2]) ** 2.6 + (dy / s[3]) ** 2.6, i))
    ds_.sort()
    return ds_[0][1]


def rock_wall():
    W, H = 96, 48
    own = np.array([[lean(x, y, W) for x in range(W)] for y in range(H)])
    a = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W):
            i = own[y, x]
            cx, cy, rx, ry, tone, slope = ROCKS[i]
            dx = (x - cx + W // 2) % W - W // 2
            up, dn = own[max(y - 1, 0), x], own[min(y + 1, H - 1), x]
            lf, rt = own[y, (x - 1) % W], own[y, (x + 1) % W]
            facet = (y - cy) + slope * dx * .35 > ry * .32  # the lower face of the boulder turns from the light
            v = K(tone - 1 if facet else tone)
            if up != i:
                v = Lw(4) if tone == 3 else K(3)
            elif lf != i:
                v = K(tone + 1) if tone < 4 and not facet else K(tone)
            if dn != i or rt != i:
                v = K(1)
            a[y, x] = v
    for x0, y0, w, h in CLOSED:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if a[y, x % W] == K(1):  # take the stone on the left, a step down: a crease, not a joint
                    a[y, x % W] = K(2)
    for x, y, run in FISSURES:
        for c in run:
            a[y, x % W] = K(1)
            if a[y, (x + 1) % W] != K(1):
                a[y, (x + 1) % W] = K(4) if a[y, (x + 1) % W] == K(3) else K(3)
            x, y = x + (c == "r") - (c == "l"), y + 1
    for x, y, run in CRACKS:
        for c in run:
            a[y, x % W] = K(1)
            x, y = x + (c == "r") - (c == "l"), y + (c == "d")
    # the overhang's shade: a ragged edge under the rim
    rag = [3, 3, 4, 5, 5, 4, 3, 2, 2, 3, 4, 4, 5, 6, 5, 4]
    for x in range(W):
        n = rag[(x + x // 16 * 5) % 16]
        a[7, x] = O
        for y in range(8, 8 + n):
            a[y, x] = K(1) if y < 6 + n else ds.step_down(a[y, x])
    # the foot: rubble fallen along the wall, then the set's floor line
    a[44:47] = np.where(a[44:47] == K(1), K(1), K(2))
    for x, n in ((3, 5), (12, 4), (21, 6), (35, 4), (44, 5), (58, 6), (69, 4), (80, 5), (90, 4)):
        a[43, x + 1:x + n - 1] = K(4)
        a[44:47, x:x + n] = K(3)
        a[46, x:x + n] = K(2)
        a[44:47, (x + n) % W] = K(1)
    a[47] = O1
    return a


def join(rock):
    """Dressed stone broken off in steps against the rock: a course at a time, with a dark seam."""
    # px of dressed stone per row: the rim, crown, band, three courses, the foot. Each step is a whole broken stone
    edge = [6] * 8 + [5] * 7 + [10] * 7 + [13] * 7 + [6] * 7 + [11] * 7 + [8] * 5
    plain = px.read_indexed(os.path.join(HERE, "face-plain-1.png")).copy()
    # the band's boss is cut off by the break and read as a keyhole: plain stone there (N3c)
    plain[16:21, :6] = plain[16:21, 7:8]
    a = rock[:, 16:32].copy()  # the rock of strip 1, so strip 2 goes on from it
    for y, e in enumerate(edge):
        a[y, :e] = plain[y, :e]
        a[y, e] = K(1)
        if y > 7 and e + 1 < 16:
            a[y, e + 1] = K(1) if edge[y - 1] > e else a[y, e + 1]  # the shade under a stone that juts out
        if y > 7 and edge[y - 1] < e:  # the top of a stone that juts out catches the light
            a[y, edge[y - 1] + 1:e] = K(4)
        if y > 7 and edge[y - 1] > e:
            a[y, e:edge[y - 1] + 1] = K(1)
    a[7], a[47] = O, O1
    return a


# the slabs: the shared ones round the block edge (wrapped), then each block's own middle
EDGE = [(0, 2, 9, 7), (17, 0, 9, 8), (34, 3, 9, 7), (3, 17, 8, 8), (46, 31, 9, 7), (45, 17, 7, 7), (14, 43, 8, 6),
        (30, 42, 8, 6), (4, 45, 7, 7), (2, 31, 8, 7)]
MID = {"a": [(18, 17, 9, 8), (33, 19, 7, 9), (17, 31, 8, 6), (32, 32, 8, 6)],
       "b": [(16, 20, 7, 10), (31, 16, 9, 7), (25, 31, 13, 6)],
       "c": [(24, 16, 13, 7), (16, 30, 7, 7), (32, 28, 8, 8)],
       "d": [(17, 18, 8, 9), (32, 17, 8, 7), (18, 32, 8, 6), (32, 30, 8, 7)]}
# per block: slab tones by index (the middle), chips and soot (x, y, n)
# (N3c: the shared edge stone 7 was dark in every block and showed as a 3 tile grid; `b` and `d` have none now)
DARK = {"a": (11,), "b": (), "c": (12,), "d": ()}
MARKS = {"a": [(21, 13, 3), (30, 24, 2), (14, 32, 4)], "b": [(13, 17, 2), (30, 13, 4), (22, 32, 3)],
         "c": [(18, 14, 3), (30, 30, 4), (27, 18, 2)], "d": [(15, 21, 4), (33, 15, 2), (30, 32, 3)]}


def rough(b):
    sites = EDGE + MID[b]
    own = np.array([[nearest(x, y, sites, 48, 48) for x in range(48)] for y in range(48)])
    a = np.zeros((48, 48), np.uint8)
    for y in range(48):
        for x in range(48):
            i = own[y, x]
            dark = i in DARK[b]
            v = Wo(2) if dark else Wo(3)
            if own[y - 1, x] != i or own[y, x - 1] != i:
                v = Wo(3) if dark else Wo(4)
            if own[(y + 1) % 48, x] != i or own[y, (x + 1) % 48] != i:
                v = K(1)
            a[y, x] = v
    for x, y, n in MARKS[b]:
        for k in range(n):
            if a[y + k // 2, x + k] != K(1):
                a[y + k // 2, x + k] = Wo(2)
    return a


def check(blocks):
    """The outer 3 px of every block are the same picture."""
    ref = next(iter(blocks.values()))
    for n, a in blocks.items():
        for s in (np.s_[:3], np.s_[-3:], np.s_[:, :3], np.s_[:, -3:]):
            assert (a[s] == ref[s]).all(), n


def tiles():
    rock = rock_wall()
    blocks = {f"rough-{b}": rough(b) for b in "abcd"}
    check(blocks)
    return {**{f"face-rock-{i}": rock[:, i * 16:i * 16 + 16] for i in range(6)}, "face-join-l": join(rock), **blocks}


NAMES = [f"face-rock-{i}" for i in range(6)] + ["face-join-l"] + [f"rough-{b}" for b in "abcd"]


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


if __name__ == "__main__":
    for name, pic in tiles().items():
        px.write_indexed(pic, os.path.join(HERE, name + ".png"))
    print("wrote", ", ".join(NAMES))
