# Greenhouse seed (note 119 step 11, item 1): the structure pass of the farm's greenhouse,
# ruled by the owner on 2026-12-02 as a timber framed glasshouse on a low drystone wall,
# matching the cottage and the walls. Two pictures, each 96 by 76 (the 6 by 4 tile
# footprint, 96 by 64, and 12 rows of roof above it), anchored at the bottom centre
# (48, 75); the door is the third tile of the bottom row (picture columns 32 to 47):
#
#   objects/greenhouse-ruin.png  the day 1 ruin: the drystone footings (front, back and
#                                side walls, broken here and there, rubble at the breach),
#                                a broken frame (posts snapped at different heights, a
#                                sagging ridge, a few rafters), ivy over the corner and
#                                the eave, a few shards left in the empty panes; the floor
#                                is left clear so the farm ground shows inside.
#   objects/greenhouse.png       repaired in place by the Larder reward: the same wall
#                                whole, the frame whole and glazed, a pitched glass roof
#                                with its ridge board and finials, the glazed door.
#
# Ramps: the wall is the drystone wall's (`stone`, lichen on `meadow`, moss on `leaf`);
# the frame, sills, ridge and door are the cottage's honey oak (`siding`); the panes are
# `glass`, darker where the eye looks into the house; ivy on `leaf` with `bark` stems.
# Light from the upper left. Structure pass only.
# Run once from the repo root: python3 art-source/objects/legacy/greenhouse-seed.py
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
R = {i: k for k, i in I.items()}
FORCE = "--force" in sys.argv
OUTDIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else OBJ
W, H = 96, 76

# ------------------------------------------------------------------ geometry
FOOT = 75            # bottom row (the anchor row)
WALL_TOP = 66        # the front dwarf wall: rows 66 to 75
SILL = 64            # the sill plate on the wall: rows 64, 65
GLAZE_TOP = 46       # the front glazing: rows 46 to 63
RAIL = 54            # the transom rail across the front panes
EAVE = 43            # the eave plate: rows 43 to 45
RIDGE = 15           # the ridge board: rows 15 to 18
BACK_EAVE = 6        # the back slope runs from here down to the ridge
POSTS = [1, 15, 31, 47, 63, 79, 93]   # 2 px posts, one per tile edge
DOOR = (33, 46)      # the door leaf between the two door posts
BAR_STEP = 8         # roof glazing bars


def h2(x, y, salt=0):
    """A stable hash in [0, 1)."""
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


class Canvas:
    def __init__(self):
        self.a = np.zeros((H, W), np.uint8)

    def put(self, x, y, ramp, s):
        if 0 <= x < W and 0 <= y < H:
            top = max(k for (r, k) in I if r == ramp)
            self.a[y, x] = I[(ramp, int(min(top, max(0, s))))]

    def rect(self, x0, y0, x1, y1, ramp, s):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, ramp, s)

    def clear(self, x, y):
        if 0 <= x < W and 0 <= y < H:
            self.a[y, x] = 0

    def at(self, x, y):
        if 0 <= x < W and 0 <= y < H and self.a[y, x]:
            return R[int(self.a[y, x])]
        return None

    def outline(self):
        """Darken the silhouette's edge to the bottom of each pixel's ramp (step 0, step 1
        on the lit top and left), as the props are outlined."""
        src = self.a.copy()
        for y in range(H):
            for x in range(W):
                if not src[y, x]:
                    continue
                edge = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < W and 0 <= ny < H) or not src[ny, nx]:
                        edge.append((dx, dy))
                if not edge:
                    continue
                ramp, _ = R[int(src[y, x])]
                if ramp == "glass":
                    ramp = "siding"
                lit = all(d in ((-1, 0), (0, -1)) for d in edge)
                self.put(x, y, ramp, 1 if lit else 0)


# ------------------------------------------------------------------ drystone wall
def drystone(c, x0, x1, y0, y1, salt, top_of=None):
    """Drystone courses of 4 rows from row y1 up to y0 (or the column's own top,
    `top_of(x)`): each course a lit top row, a body and a dark joint row, stones of 3 to
    7 px with dark joints between, the foot row in shadow, a little lichen."""
    cut = {}
    for course in range((y1 - y0) // 4 + 2):
        x = x0 - int(h2(course, 3, salt) * 5)
        while x <= x1:
            wid = 3 + int(h2(x, course, salt) * 5)
            cut[(course, x)] = True
            x += wid
    for x in range(x0, x1 + 1):
        top = y0 if top_of is None else max(y0, top_of(x))
        for y in range(top, y1 + 1):
            k = (y1 - y) // 4          # course from the foot
            r = (y1 - y) % 4           # 0 the joint row, 3 the lit top
            joint = (k, x) in cut or (k, x - 1) in cut and h2(x, k, salt + 1) < 0.3
            if y == y1:
                s = 0
            elif r == 0:
                s = 1 if h2(x, y, salt) < 0.85 else 0
            elif joint and r < 3:
                s = 1
            elif r == 3 or y == top:
                s = 4 if x < x0 + (x1 - x0) * 0.7 or h2(x, y, salt) < 0.5 else 3
            else:
                s = 3 if r == 2 else 2
                if h2(x, y, salt + 2) < 0.12:
                    s += 1 if s < 3 else -1
            c.put(x, y, "stone", s)
            if r in (1, 2) and not joint and h2(x // 2, y, salt + 9) < 0.05:
                c.put(x, y, "meadow", 5 + (r == 2))


def wall_top(c, x0, x1, y, salt, depth=3):
    """The top of a side or back wall seen from above: lit stone tops with dark joints."""
    for x in range(x0, x1 + 1):
        for d in range(depth):
            s = 4 if d == 0 else 3
            if h2(x, y + d, salt) < 0.18:
                s = 1
            c.put(x, y + d, "stone", s)


# ------------------------------------------------------------------ timber
def post(c, x, y0, y1):
    """A 2 px post of honey oak, lit on the left."""
    for y in range(y0, y1 + 1):
        c.put(x, y, "siding", 5)
        c.put(x + 1, y, "siding", 3)


def plate(c, x0, x1, y, rows=3):
    """A beam lying across: a lit top row, the face, a dark underside."""
    for x in range(x0, x1 + 1):
        c.put(x, y, "siding", 6)
        for d in range(1, rows - 1):
            c.put(x, y + d, "siding", 4 if d == 1 else 3)
        c.put(x, y + rows - 1, "siding", 1)


def pane(c, x0, x1, y0, y1, deep, salt):
    """One pane of glass: lighter at the top (the sky in it), darker below where the eye
    looks into the house; a diagonal glint here and there."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            s = (2 if t < 0.35 else 1) - (1 if deep and t > 0.7 else 0)
            g = (x - x0) + (y - y0)
            if g % 11 in (3, 4) and h2(x0, y0, salt) < 0.7:
                s = 3
            elif g % 11 == 5 and h2(x0, y0, salt) < 0.7:
                s = max(s, 2)
            c.put(x, y, "glass", s)


def plants(c, x0, x1, y0, y1, salt):
    """Leaves of the crops inside, seen through the lower panes."""
    for x in range(x0, x1 + 1):
        h = int(2 + 4 * h2(x // 3, 1, salt))
        for y in range(y1 - h, y1 + 1):
            if y < y0:
                continue
            s = 3 if (y - (y1 - h)) < 2 else 2
            if h2(x, y, salt) < 0.15:
                s += 1
            c.put(x, y, "leaf", s)


def door(c, glazed=True):
    x0, x1 = DOOR
    for y in range(GLAZE_TOP + 1, FOOT):
        for x in range(x0, x1 + 1):
            c.put(x, y, "siding", 3 if x > x0 else 4)
    if glazed:
        pane(c, x0 + 2, x1 - 2, GLAZE_TOP + 3, 58, deep=True, salt=7)
        for y in range(GLAZE_TOP + 3, 59):
            c.put((x0 + x1) // 2, y, "siding", 3)
    # the lower panel
    for y in range(61, FOOT - 1):
        c.put(x0 + 2, y, "siding", 2)
        c.put(x1 - 2, y, "siding", 4)
    for x in range(x0 + 2, x1 - 1):
        c.put(x, 61, "siding", 2)
        c.put(x, FOOT - 2, "siding", 4)
    c.put(x1 - 3, 60, "stone", 4)   # the latch
    c.put(x1 - 3, 61, "stone", 1)


def doorstep(c):
    for x in range(POSTS[2], POSTS[3] + 2):
        c.put(x, FOOT, "stone", 3 if h2(x, 1, 3) < 0.7 else 2)
        c.put(x, FOOT - 1, "stone", 4)


# ------------------------------------------------------------------ ivy
def ivy(c, pts, salt):
    """Clumps of ivy leaves: each point a small rounded clump, lit at its upper left."""
    for (cx, cy, r) in pts:
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if d > r + 0.3 * h2(x, y, salt):
                    continue
                if h2(x, y, salt + 1) < 0.12 and d > r - 1:
                    continue
                s = 3
                if x - cx + y - cy < -r * 0.4:
                    s = 4
                if x - cx + y - cy > r * 0.6:
                    s = 2
                if h2(x, y, salt + 2) < 0.1:
                    s = 5
                c.put(x, y, "leaf", s)


def stem(c, x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        t = i / max(1, n)
        c.put(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), "bark", 2)


# ------------------------------------------------------------------ the repaired house
def repaired():
    c = Canvas()
    # back slope: from the back eave down to the ridge, darker glass between bars
    for y in range(BACK_EAVE + 1, RIDGE):
        for x in range(1, W - 1):
            c.put(x, y, "glass", 1 if (y - BACK_EAVE) > 3 else 2)
    plate(c, 1, W - 2, BACK_EAVE, rows=2)
    # front slope: the sky in the glass, lighter toward the ridge
    for y in range(RIDGE + 4, EAVE):
        for x in range(1, W - 1):
            t = (y - RIDGE) / (EAVE - RIDGE)
            s = 3 if t < 0.2 else 2
            g = x + (y - RIDGE)
            if g % 23 in (0, 1, 2) and t > 0.2:
                s = 3
            if g % 23 == 3 and t > 0.2:
                s = 1  # the far side of a glint, so the slope reads as glass
            if y == EAVE - 1:
                s = 1  # the shadow of the gutter's lip
            c.put(x, y, "glass", s)
    # glazing bars down both slopes
    for x in range(1, W - 1, BAR_STEP):
        for y in range(BACK_EAVE + 2, RIDGE):
            c.put(x, y, "siding", 2)
        for y in range(RIDGE + 4, EAVE):
            c.put(x, y, "siding", 4)
            c.put(x + 1, y, "siding", 2)
    # the ridge board, and the finials at both ends
    plate(c, 0, W - 1, RIDGE, rows=4)
    for fx in (2, W - 4):
        for y in range(RIDGE - 5, RIDGE):
            c.put(fx, y, "siding", 5)
            c.put(fx + 1, y, "siding", 3)
        c.rect(fx - 1, RIDGE - 7, fx + 2, RIDGE - 6, "siding", 4)
        c.put(fx - 1, RIDGE - 7, "siding", 6)
        c.put(fx, RIDGE - 8, "siding", 5)
        c.put(fx + 1, RIDGE - 8, "siding", 4)
    # the front glazing between the posts, crops inside
    for p, q in zip(POSTS, POSTS[1:]):
        if p == POSTS[2]:
            continue  # the door bay
        pane(c, p + 2, q - 1, GLAZE_TOP, RAIL - 1, deep=False, salt=p)
        pane(c, p + 2, q - 1, RAIL + 2, SILL - 1, deep=True, salt=p + 1)
        plants(c, p + 2, q - 1, RAIL + 4, SILL - 1, salt=p)
        for x in range(p + 2, q):
            c.put(x, RAIL, "siding", 5)
            c.put(x, RAIL + 1, "siding", 2)
    plate(c, 0, W - 1, EAVE, rows=3)          # the eave plate, a gutter under the roof
    for p in POSTS:
        post(c, p, EAVE + 3, SILL - 1)
    # the sill on the wall, the wall, the door through it
    plate(c, 1, W - 2, SILL, rows=2)
    drystone(c, 1, W - 2, WALL_TOP, FOOT, salt=11)
    c.rect(POSTS[2] + 2, SILL, POSTS[3] - 1, FOOT, "siding", 3)
    door(c, glazed=True)
    for p in (POSTS[2], POSTS[3]):
        post(c, p, EAVE + 3, FOOT - 1)
    doorstep(c)
    c.outline()
    # a little moss and ivy where the wall meets the ground, so it sits in the farm
    ivy(c, [(4, 72, 2), (88, 73, 2), (91, 71, 1)], salt=5)
    return c


# ------------------------------------------------------------------ the ruin
def ruin():
    c = Canvas()
    # the back wall's face and the side walls' tops: the footings around the floor
    back_top = lambda x: 16 + (2 if 40 < x < 58 else 0) + (1 if h2(x // 4, 0, 21) < 0.3 else 0)
    drystone(c, 1, W - 2, 16, 23, salt=21, top_of=back_top)
    for x0 in (1, W - 5):
        for y in range(24, WALL_TOP):
            for x in range(x0, x0 + 4):
                s = 4 if x == x0 else 3
                if (y + (x * 3)) % 5 == 0 or h2(x, y, 23) < 0.12:
                    s = 1
                if x == x0 + 3:
                    s = 2
                c.put(x, y, "stone", s)
    # back posts standing on the back wall, one snapped; the sagging ridge beam
    for p, top in ((1, 6), (15, 9), (47, 6), (79, 11), (93, 6)):
        post(c, p, top, 15)
    plate(c, 0, 40, RIDGE - 1, rows=3)
    for i in range(12):           # the broken end hangs down
        x, y = 41 + i, RIDGE + i
        c.put(x, y, "siding", 4)
        c.put(x, y + 1, "siding", 2)
    plate(c, 70, W - 1, RIDGE - 1, rows=3)
    # rafters from the ridge down to the front eave, a few left
    for x in (1, 31, 47, 93):
        for y in range(RIDGE + 2, EAVE):
            c.put(x, y, "siding", 4)
            c.put(x + 1, y, "siding", 2)
    for i in range(14):           # one rafter slipped off and leans
        c.put(80 + i // 3, RIDGE + 6 + i * 2, "siding", 4)
        c.put(80 + i // 3, RIDGE + 7 + i * 2, "siding", 2)
    # the front eave plate, broken in the middle
    plate(c, 0, 26, EAVE, rows=3)
    plate(c, 44, 60, EAVE + 1, rows=3)
    plate(c, 76, W - 1, EAVE, rows=3)
    # front posts at different heights, the door posts and a broken lintel
    for p, top in ((1, EAVE + 3), (15, 52), (31, EAVE + 3), (47, EAVE + 3), (63, 58),
                   (79, EAVE + 3), (93, EAVE + 3)):
        post(c, p, top, SILL - 1)
    # the transom rail left in two bays
    for x0, x1 in ((3, 14), (81, 92)):
        for x in range(x0, x1 + 1):
            c.put(x, RAIL, "siding", 5)
            c.put(x, RAIL + 1, "siding", 2)
    # a few shards left in the empty panes
    for (x0, y0, w, up) in ((3, GLAZE_TOP, 6, False), (81, SILL - 1, 7, True),
                            (2, RIDGE + 4, 5, False), (49, GLAZE_TOP, 4, False),
                            (17, SILL - 1, 4, True)):
        for i in range(w):
            for j in range(w - i):
                y = (y0 - j) if up else (y0 + j)
                c.put(x0 + i, y, "glass", 3 if (i + j) % 4 == 0 else 2)
    # the sill, left in pieces, and the broken front wall
    plate(c, 1, 28, SILL, rows=2)
    plate(c, 76, W - 2, SILL, rows=2)

    def front_top(x):
        t = WALL_TOP + (1 if h2(x // 3, 1, 31) < 0.4 else 0)
        if 64 <= x <= 77:          # the breach, down to the last course
            t = 70 + (1 if h2(x, 2, 31) < 0.5 else 0)
        if 18 <= x <= 23:
            t += 2
        return t
    drystone(c, 1, POSTS[2] + 1, WALL_TOP, FOOT, salt=31, top_of=front_top)
    drystone(c, POSTS[3], W - 2, WALL_TOP, FOOT, salt=33, top_of=front_top)
    for p in (POSTS[2], POSTS[3]):
        post(c, p, EAVE + 3, FOOT - 1)
    doorstep(c)
    c.outline()
    # rubble spilled from the breach: loose stones on the ground in front
    for (x, y, w) in ((62, 74, 3), (68, 73, 4), (74, 74, 3), (79, 74, 2), (71, 75, 2)):
        for i in range(w):
            c.put(x + i, y, "stone", 4 if i == 0 else 3)
            c.put(x + i, y + 1, "stone", 1)
    # ivy up the left corner and along the eave, over the right wall and the back wall
    stem(c, 2, 74, 3, 44)
    ivy(c, [(3, 70, 3), (4, 64, 3), (2, 58, 2), (4, 52, 3), (3, 46, 3), (8, 44, 3),
            (14, 45, 2), (19, 44, 2), (24, 46, 2), (5, 40, 2), (6, 33, 2), (3, 26, 2)],
        salt=41)
    stem(c, 90, 74, 93, 50)
    ivy(c, [(90, 70, 3), (85, 71, 2), (93, 62, 3), (91, 55, 2), (94, 48, 2), (88, 44, 2)],
        salt=43)
    ivy(c, [(60, 19, 3), (66, 18, 2), (55, 21, 2), (30, 19, 2), (34, 18, 2), (12, 17, 2)],
        salt=45)
    # weeds on the floor inside
    for (x, y) in ((22, 34), (38, 50), (55, 40), (70, 30), (60, 56), (12, 60), (84, 38)):
        for i in range(-2, 3):
            hgt = 3 - abs(i)
            for j in range(hgt):
                c.put(x + i, y - j, "leaf", 3 if j == hgt - 1 else 2)
    return c


def main():
    for name, make in (("greenhouse-ruin", ruin), ("greenhouse", repaired)):
        path = os.path.join(OUTDIR, name + ".png")
        if os.path.exists(path) and not FORCE and OUTDIR == OBJ:
            raise SystemExit(f"{path} exists; the PNG is the source now (use --force)")
        px.write_indexed(make().a, path)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
