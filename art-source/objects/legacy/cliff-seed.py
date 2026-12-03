# Cliff seed (note 119 step 11, item 2): the structure pass of the farm's north edge,
# ruled by the owner on 2026-12-02 as a rock cliff face with a grass lip and the edge woods
# above it (note 55's raised cliff line); the farm cave is an opening in the rock face.
#
# Each piece is 52 rows tall and stands on the band's bottom edge (anchor the bottom
# centre): rows 0 to 9 are the grass lip (tufts on top, an overhang hanging over the rock),
# rows 8 to 51 the rock face: irregular rock masses whose seeds on the piece edges are
# shared, so any piece tiles beside any other. Light from the upper left.
#
#   objects/cliff-a.png       plain face (16 by 52)
#   objects/cliff-b.png       a crack down two courses
#   objects/cliff-c.png       a ledge with moss and a fern
#   objects/cliff-d.png       roots hanging from the lip, moss
#   objects/cliff-foot.png    ferns and leaf litter at the foot, where the side woods meet it
#   objects/cliff-end-l.png   the face begins (open ground to its left): a rounded lit
#                             corner, the lip curling down, rubble at the foot
#   objects/cliff-end-r.png   the face ends (open ground to its right), the corner in shade
#   objects/cliff-cave.png    the farm cave's mouth (32 by 52): a rough arch of rocks in
#                             the face, dark inside, a worn earth floor; its bottom 16 rows
#                             are the two door tiles
#
# Ramps: rock on `stone` (moss on `leaf`), the lip on `meadow` (the grass ground's ramp),
# roots on `bark`, the cave floor on `dirt`. Structure pass only.
# Run once from the repo root: python3 art-source/objects/legacy/cliff-seed.py
# It refuses to write over the PNGs (they are the source once a later pass edits them)
# unless --force; with --out <dir> it writes a trial elsewhere.
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
A = os.path.dirname(OBJ)
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
OUTDIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else OBJ
H = 52
ROCK_TOP = 8
BASE = 49                 # the foot: rows 49 to 51 darker, the contact line at 51


def h2(x, y, salt=0):
    """A stable hash in [0, 1)."""
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


class Canvas:
    def __init__(self, w):
        self.w = w
        self.a = np.zeros((H, w), np.uint8)

    def put(self, x, y, ramp, s):
        if 0 <= x < self.w and 0 <= y < H:
            top = max(k for (r, k) in I if r == ramp)
            self.a[y, x] = I[(ramp, int(min(top, max(0, s))))]

    def clear(self, x, y):
        if 0 <= x < self.w and 0 <= y < H:
            self.a[y, x] = 0

    def ramp_at(self, x, y):
        i = int(self.a[y, x])
        return px.RAMP_OF[i] if i else None


EDGE_SEEDS = [(0, ROCK_TOP + 4 + 11 * k + (k * 5) % 4) for k in range(4)]
EDGE_POWER = 8.0    # edge seeds win the 2 px each side of a piece edge (a power diagram)


def seeds(w, salt):
    """The rock masses' seeds: shared ones on both piece edges (the same in every piece,
    so neighbours meet clean), and the piece's own inside, kept 5 px off the edges."""
    out = []
    for k, (_, y) in enumerate(EDGE_SEEDS):
        out.append((0, y, EDGE_POWER, 100 + k))
        out.append((w, y, EDGE_POWER, 100 + k))
    n = 0
    for gy in range(ROCK_TOP + 5, H, 12):
        for gx in range(4, w - 3, 4):
            x = gx + int(h2(gx, gy, salt) * 2)
            y = gy + int(h2(gx, gy, salt + 1) * 9) - 4
            if x <= w - 4:
                out.append((x, y, 0.0, n))
                n += 1
    return out


# Step 12.4 redraw: the face is read as bedded strata, not a heap of stones. The layer
# joints are the same rows on every piece and wobble with a period of 16 columns, so the
# lines run unbroken across the cliff and across any two pieces side by side; each layer
# is cut into a few big blocks by rare vertical fractures (at most two per piece), each
# block a plane lit on its top edge and shaded under, one tone apart from its neighbours.
LAYER_JOINTS = [18, 31, 40]     # the rows of the joints between the four layers


def joint_y(k, x):
    """Row of layer joint k at column x: a gentle wave, periodic over 16 columns."""
    ph = h2(k, 0, 90) * 6.283
    w = np.sin(6.283 * x / 16 + ph) * 1.6 + np.sin(6.283 * 2 * x / 16 + ph * 2) * 0.8
    return LAYER_JOINTS[k] + int(round(w))


def rock(c, salt):
    """The face: horizontal strata, big blocks, a lit top edge on each layer and a dark
    joint under it, darker towards the foot, a few flecks of grain along the bedding."""
    w = c.w
    nl = len(LAYER_JOINTS)
    joints = [[joint_y(k, x) for x in range(w)] for k in range(nl)]
    cuts = []
    for k in range(nl + 1):
        xs = []
        for n in range(1 + (w // 16 > 1)):
            x = 6 + int(h2(k, n, salt + 80) * (w - 12))
            if all(abs(x - o) >= 8 for o in xs) and h2(k, n, salt + 81) < 0.45:
                xs.append(x)
        cuts.append(xs)

    def layer_of(x, y):
        k = 0
        while k < nl and y > joints[k][x]:
            k += 1
        return k

    for y in range(ROCK_TOP, H):
        for x in range(w):
            k = layer_of(x, y)
            top = ROCK_TOP if k == 0 else joints[k - 1][x] + 1
            bot = H - 1 if k == nl else joints[k][x]
            blk = sum(1 for cx in cuts[k] if x > cx)
            tone = h2(k * 7 + blk, salt, 91)
            base = 2 + (1 if tone < 0.2 else 0) - (1 if tone > 0.75 else 0)
            base += (1, 0, 1, 0)[k] if k < 4 else 0
            if k >= 2:
                base -= 1 if h2(k, 5, salt + 92) < 0.7 else 0
            base = max(1, base)
            s = base
            if y == top or (y == top + 1 and h2(x // 2, k, salt + 93) < 0.6):
                s = base + 1                    # the lit top edge of the layer
            if y >= bot - 1:
                s = max(1, base - 1)            # the shaded underside
            if y == bot and k < nl:
                s = 0                           # the joint
            for cx in cuts[k]:
                if x == cx and y < bot:
                    s = 0                       # the fracture
                elif x == cx - 1 and y > top and y < bot - 1:
                    s = base + 1                # light from the left: the left block's
                elif x == cx + 1 and y > top and y < bot - 1:
                    s = max(1, base - 1)        # edge is lit, the right one shaded
            if s == base and h2(x // 3, y, salt + 94) < 0.1:
                s = base + (1 if h2(x, y, salt + 95) < 0.5 else -1)
            c.put(x, y, "stone", s)
    # a thin bedding line inside some layers: dashed, wavy as the joints
    for k in range(nl + 1):
        if h2(k, 3, salt + 96) < 0.55:
            top = ROCK_TOP if k == 0 else LAYER_JOINTS[k - 1]
            bot = H - 1 if k == nl else LAYER_JOINTS[k]
            mid = (top + bot) // 2 + int(h2(k, 4, salt + 97) * 3) - 1
            for x in range(w):
                if h2(x // 4, k, salt + 98) < 0.6:
                    y = mid + int(round(np.sin(6.283 * x / 16 + k) * 0.8))
                    if c.ramp_at(x, y) == "stone" and px.STEP_OF[c.a[y, x]] >= 2:
                        c.put(x, y, "stone", 1)
    # the shadow under the lip
    for x in range(w):
        for y in range(ROCK_TOP, ROCK_TOP + 4):
            if c.ramp_at(x, y) == "stone":
                st = px.STEP_OF[c.a[y, x]]
                c.put(x, y, "stone", min(st, 1 if y < ROCK_TOP + 3 else 2))
    # the foot: darker, a dark contact line
    for x in range(w):
        for y in range(BASE, H):
            if c.ramp_at(x, y) == "stone":
                st = px.STEP_OF[c.a[y, x]]
                c.put(x, y, "stone", 0 if y == H - 1 else min(st, 1))


def lip(c, salt, x0=0, x1=None):
    """The grass lip: a band of meadow with tufts on top and a ragged overhang below."""
    x1 = c.w if x1 is None else x1
    for x in range(x0, x1):
        top = 2 + int(h2(x, 0, salt + 10) * 3)
        if h2(x, 1, salt + 11) < 0.22:
            top -= 2        # a tuft
        bottom = ROCK_TOP + 1 + int(h2(x // 3, 2, salt + 12) * 3) + int(h2(x, 2, salt + 15) * 2)
        for y in range(max(0, top), bottom + 1):
            if y == top:
                s = 6
            elif y == bottom:
                s = 0
            elif y >= bottom - 1:
                s = 1       # the underside of the overhang
            elif y <= top + 2:
                s = 5
            else:
                s = 4 if h2(x, y, salt + 13) < 0.7 else 3
            c.put(x, y, "meadow", s)
    # a few blades hanging over the edge
    for x in range(x0, x1):
        if h2(x, 3, salt + 14) < 0.25:
            b = ROCK_TOP + 2 + int(h2(x, 4, salt + 12) * 3)
            c.put(x, b, "meadow", 2)


def foot_tufts(c, salt, x0=0, x1=None):
    x1 = c.w if x1 is None else x1
    for x in range(x0, x1):
        if h2(x, 9, salt + 20) < 0.35:
            hgt = 1 + int(h2(x, 10, salt + 21) * 3)
            for j in range(hgt):
                c.put(x, H - 1 - j, "meadow", 4 if j == hgt - 1 else 2)


def moss(c, pts, salt):
    for (x, y, r) in pts:
        for dy in range(-r, r + 1):
            for dx in range(-r - 1, r + 2):
                if dx * dx + 2 * dy * dy <= r * r + 1 and h2(x + dx, y + dy, salt) < 0.8:
                    if c.ramp_at(min(c.w - 1, max(0, x + dx)), min(H - 1, max(0, y + dy))) == "stone":
                        c.put(x + dx, y + dy, "leaf", 3 if dy < 0 else 2)


def fern(c, x, y, salt, size=5):
    """A small fern: a fan of fronds from (x, y), lit tips."""
    for k, (dx, dy) in enumerate(((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0))):
        for t in range(1, size - (k % 2)):
            fx = x + dx * t + (1 if dx == 0 and t > 2 else 0) * (1 if h2(k, t, salt) < 0.5 else -1)
            fy = y + dy * t - (t // 2 if dy == 0 else 0)
            c.put(fx, fy, "leaf", 4 if t >= size - 2 else 3)
            if t % 2 == 0:
                c.put(fx + (1 if dx >= 0 else -1), fy + 1, "leaf", 2)


def plain(salt):
    c = Canvas(16)
    rock(c, salt)
    lip(c, salt)
    foot_tufts(c, salt)
    return c


def crack(salt):
    c = plain(salt)
    x = 7
    for y in range(ROCK_TOP + 4, 39):
        if h2(x, y, salt + 30) < 0.3:
            x += 1 if h2(x, y, salt + 31) < 0.5 else -1
        x = min(11, max(4, x))
        c.put(x, y, "stone", 0)
        c.put(x - 1, y, "stone", 3)
        c.put(x + 1, y, "stone", 1)
    moss(c, [(x, 39, 1)], salt)
    return c


def ledge(salt):
    c = plain(salt)
    y0 = 33
    x0, x1 = 2, 13
    for x in range(x0, x1 + 1):
        edge = x in (x0, x1)
        y = y0 + (1 if edge or h2(x, y0, salt) < 0.25 else 0)
        if not edge:
            c.put(x, y - 1, "leaf", 3 if h2(x, y, salt + 1) < 0.6 else 2)   # moss on top
        c.put(x, y, "stone", 4 if not edge else 3)
        c.put(x, y + 1, "stone", 3)
        c.put(x, y + 2, "stone", 2)
        c.put(x, y + 3, "stone", 0)
        c.put(x, y + 4, "stone", 1)
    fern(c, 9, y0 - 1, salt)
    return c


def roots(salt):
    c = plain(salt)
    for (x0, n) in ((4, 18), (10, 12), (12, 7)):
        x = x0
        for y in range(ROCK_TOP, ROCK_TOP + n):
            if h2(x0, y, salt + 40) < 0.25:
                x += 1 if h2(x0, y, salt + 41) < 0.5 else -1
            c.put(x, y, "bark", 2 if y < ROCK_TOP + n - 1 else 1)
            c.put(x + 1, y, "bark", 1)
    moss(c, [(5, 22, 2), (11, 16, 1)], salt + 2)
    return c


def foot(salt):
    c = plain(salt)
    for x in range(16):
        for y in range(H - 6, H):
            if h2(x, y, salt + 50) < 0.35 + (y - (H - 6)) * 0.1:
                c.put(x, y, "leaf", 1 if h2(x, y, salt + 51) < 0.5 else 2)
    fern(c, 4, H - 3, salt, 6)
    fern(c, 12, H - 2, salt + 1, 5)
    moss(c, [(8, 40, 2)], salt)
    return c


def end(salt, side):
    """The face begins ('l', open ground to the left) or ends ('r', to the right)."""
    c = plain(salt)
    for y in range(H):
        # how far the corner is cut in from the open side: round at the top, a step
        # out at the foot (rubble)
        if y < ROCK_TOP + 6:
            cut = 6 - (y - ROCK_TOP) // 2 if y >= ROCK_TOP else 6 + (ROCK_TOP - y) // 3
        elif y < BASE - 2:
            cut = 2 + (1 if h2(y, 0, salt + 60) < 0.3 else 0)
        else:
            cut = 1
        cut = max(0, cut)
        for k in range(16):
            x = k if side == "l" else 15 - k
            if k < cut:
                c.clear(x, y)
            elif k == cut and c.ramp_at(x, y) == "stone":
                c.put(x, y, "stone", 0)
            elif k in (cut + 1, cut + 2) and c.ramp_at(x, y) == "stone":
                c.put(x, y, "stone", 3 if side == "l" else 1)
    # the lip curls down the open side over the corner
    for y in range(2, ROCK_TOP + 6):
        k = (6 - (y - ROCK_TOP) // 2 if y >= ROCK_TOP else 6 + (ROCK_TOP - y) // 3)
        for d in range(0, 2):
            x = (k + d) if side == "l" else 15 - (k + d)
            if 0 <= x < 16 and y >= 3:
                c.put(x, y, "meadow", 5 if d == 0 else 3)
    # rubble at the foot on the open side
    for (dx, y, r) in ((1, H - 3, 2), (4, H - 2, 1)):
        x = dx if side == "l" else 15 - dx
        for yy in range(y - r, y + 1):
            for xx in range(x - r, x + r + 1):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                    s = 3 if (xx - x) + (yy - y) < 0 else 1
                    c.put(xx, yy, "stone", s)
        c.put(x - r, y, "stone", 0)
        c.put(x + r, y, "stone", 0)
    return c


def cave(salt):
    c = Canvas(32)
    rock(c, salt)
    lip(c, salt)
    cx, top, half = 15.5, 23, 11.5      # the arch: x 4 to 27, rows 23 to 51

    def inside(x, y, grow=0.0):
        if y > H - 1:
            return False
        r = half + grow
        dx = abs(x - cx)
        if dx > r:
            return False
        spring = top + r     # where the round head meets the straight jambs
        if y >= spring:
            return True
        return (dx / r) ** 2 + ((spring - y) / (r + 1)) ** 2 <= 1.0

    # the frame: a ring of rough rocks round the opening
    for y in range(ROCK_TOP, H):
        for x in range(32):
            if inside(x, y, 3) and not inside(x, y):
                n = h2(x // 3, y // 3, salt + 70)
                s = 3 if n < 0.4 else 2
                if inside(x - 1, y - 1, 3) is False or (x < cx and y < top + 10):
                    s = 3
                if not inside(x + 1, y + 1, 3):
                    s = 1
                c.put(x, y, "stone", s)
                if inside(x, y, 0.8):
                    c.put(x, y, "stone", 0)     # the rim's dark edge
                elif inside(x, y, 3) and not inside(x, y, 2.4):
                    c.put(x, y, "stone", 0)     # the outline of the frame rocks
    # joints between the frame rocks, around the arch
    for k in range(9):
        t = k / 8
        ang = np.pi * (1 - t)
        for r in np.arange(half + 0.8, half + 3.0, 0.5):
            x = int(round(cx + np.cos(ang) * r))
            y = int(round(top + half + 1 - np.sin(ang) * (r + 1)))
            if 0 <= y < H:
                c.put(x, y, "stone", 0)
    # the dark inside, a little light on the inner right wall, a worn earth floor
    for y in range(top, H):
        for x in range(32):
            if inside(x, y):
                s = 0
                c.put(x, y, "stone", s)
                if x > cx + half - 3 and y > top + 8 and h2(x, y, salt) < 0.6:
                    c.put(x, y, "stone", 1)
    for y in range(H - 5, H):
        for x in range(32):
            if inside(x, y, -1 - (H - 1 - y) * 0.6):
                d = (y - (H - 5))
                c.put(x, y, "dirt", 0 if d < 2 else 1 if d < 4 else 2)
    # moss and a hanging fern over the arch
    moss(c, [(6, 18, 2), (25, 15, 2), (14, 11, 1)], salt + 3)
    fern(c, 22, 19, salt, 5)
    foot_tufts(c, salt, 0, 3)
    foot_tufts(c, salt + 1, 29, 32)
    return c


PIECES = [
    ("cliff-a", lambda: plain(1)),
    ("cliff-b", lambda: crack(2)),
    ("cliff-c", lambda: ledge(3)),
    ("cliff-d", lambda: roots(4)),
    ("cliff-foot", lambda: foot(5)),
    ("cliff-end-l", lambda: end(6, "l")),
    ("cliff-end-r", lambda: end(7, "r")),
    ("cliff-cave", lambda: cave(8)),
]


def main():
    for name, make in PIECES:
        path = os.path.join(OUTDIR, name + ".png")
        if os.path.exists(path) and not FORCE and OUTDIR == OBJ:
            raise SystemExit(f"{path} exists; the PNG is the source now (use --force)")
        px.write_indexed(make().a, path)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
