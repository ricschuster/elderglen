"""Seed for the clipped yew hedge of the Hollow Eve maze as wall tiles (note 147 A6b).

`python3 hedge-maze-seed.py <folder>` writes `hedge-maze-fall.png`: 47 rows (the shapes of
`MASKS`) by 8 columns (the leaf field's phases), tiles of 16 by 32. A tile is what one wall cell
shows: its clipped top, lifted by the hedge's height, and its front where the cell below is open.
Its lower half is the cell, its upper half reaches over the cell above. The leaf field repeats every 4 cells across and comes back 2
cells aside every 2 rows, so neighbouring tiles always meet. The look-up is in src/core/scenery.ts.

The leaves are clumps with a dark pocket under each; the marks of the shape pass (sprigs, gaps,
yew berries) are placed by hand in `MARKS`, on the field, so that they stay whole over a seam.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scenery_lib import c, h2, px  # noqa: E402

T, P = 16, 64
TALL = 15                   # px of front
FOOT = 14                   # the first row of the cell below the front
BACK, SIDE = 6, 1           # how far the hedge stays inside an open cell edge
TW, TH, LIFT = 16, 32, 16   # the tile, and the row its cell begins at
N, NE, E, SE, S, SW, W, NW = (1 << k for k in range(8))
BESIDE = {N: (0, -1), NE: (1, -1), E: (1, 0), SE: (1, 1), S: (0, 1), SW: (-1, 1), W: (-1, 0), NW: (-1, -1)}


def reduced(m):
    """A corner counts only between two walls."""
    for corner, a, b in ((NE, N, E), (SE, S, E), (SW, S, W), (NW, N, W)):
        if not (m & a and m & b):
            m &= ~corner
    return m


MASKS = sorted({reduced(m) for m in range(256)})
TICKS = [["+.", "++", ".-"], [".+", "++", "-."], ["++.", ".+-"], ["-+", ".-"], ["+", "-"]]


def field(seed, step, size, squash, base, lift):
    """Leaf clumps: little lit domes, the lower ones in front, a pocket under each, leaf marks."""
    half, n = P // 2, P // (step + 2)
    clumps = []
    for r in range(half // step):
        for k in range(n):
            cx = (k + 0.5 * (r % 2) + 0.7 * h2(k, r, seed + 1)) * P / n
            cy = (r + 0.6 * h2(k, r, seed + 2)) * half / (half // step)
            q = (size * (0.75 + 0.6 * h2(k, r, seed)), lift * (h2(k, r, seed + 3) - 0.5))
            clumps += [(cx + half * k2, cy + half * k2, *q) for k2 in range(-2, 4)]
    clumps.sort(key=lambda q: q[1])
    out = np.full((P, P), base - 2.0)
    yy, xx = np.mgrid[0:P, 0:P] + 0.5
    for cx, cy, r, up in clumps:
        u = ((xx - cx + half) % P - half) / r
        v = (yy - cy) / (r * squash)
        d = u * u + v * v
        tone = base + up + 1.7 * (-0.5 * u - 0.75 * v + 0.45 * np.sqrt(np.clip(1 - d, 0, 1)))
        out = np.where((d >= 1) & (d < 1.55) & (v > 0.2), np.minimum(out, base - 1.6), out)
        out = np.where(d < 1, tone, out)
    out = np.round(out).astype(int)
    for r in range(half // 4):
        for k in range(P // 6):
            if h2(k, r, seed + 20) > 0.8:
                continue
            x, y = k * 6 + (r % 2) * 3 + int(3 * h2(k, r, seed + 21)), r * 4 + int(3 * h2(k, r, seed + 22))
            for j, row in enumerate(TICKS[int(5 * h2(k, r, seed + 23))]):
                for i, ch in enumerate(row):
                    for turn in (0, half) if ch != "." else ():
                        out[(y + j + turn) % P, (x + i + turn) % P] += 1 if ch == "+" else -1
    return out


# Hand placed on the fields: x, y, then rows. Digits are tones, r and R a berry, `.` leaves the field.
MARKS = {
    "top": [(9, 6, ".5.\n565\n454\n.2."), (27, 20, "5.5\n.5.\n242"), (44, 9, "5.4\n.4.\n.2."), (52, 25, ".56\n554\n32."), (18, 27, ".55\n54.\n2.."),
            (36, 14, "1..\n011\n.1."), (59, 4, "6.6\n.5.\n.2."), (4, 17, "11.\n.01")],
    "face": [(6, 5, "4.4\n.3.\n.1."), (11, 7, ".R.\nr1R\n01r"), (24, 9, "00.\n100\n.0."), (33, 4, ".4.\n434\n.2."), (47, 8, "3.\n43\n12"),
             (50, 5, ".4\n43\n1."), (41, 11, "2.2\n.1."), (58, 10, "0.\n01"), (11, 21, "4.\n34\n.1"), (22, 24, "3.\n.3\n1."),
             (31, 20, ".3.\n343\n.1."), (39, 26, "00\n.0"), (52, 22, "4.4\n.3.\n1.1"), (61, 25, "R.r\n1r0\n.0."), (3, 27, "0.0\n000")]}
RED = {"r": 60, "R": 61}


def marked(out, marks):
    for x, y, text in marks:
        for j, row in enumerate(text.split("\n")):
            for i, ch in enumerate(row):
                for turn in (0, P // 2) if ch != "." else ():
                    out[(y + j + turn) % P, (x + i + turn) % P] = RED.get(ch) or int(ch)
    return out


TOP_F = marked(field(3, 6, 4.4, 0.8, 3.7, 0.9), MARKS["top"])
FACE_F = marked(field(11, 5, 4.2, 0.85, 2.2, 0.6), MARKS["face"])
LUMP = np.array([h2(k // 3, 5) * 0.6 + h2((k + 1) // 4, 9) * 0.4 for k in range(P)])


def lump(k, salt):
    return LUMP[(k + salt * 17) % P]


def tone(v, add=0, lo=0, hi=6):
    if v >= 60:
        return c("cloth", 3 if v == 60 else 4)
    return c("needle", min(hi, max(lo, v + add)))


def draw(wall, x0, y0, x1, y1):
    """The hedges over the cells x0 to x1, y0 to y1: palette indices and each pixel's cell."""
    out = np.zeros(((y1 - y0) * T, (x1 - x0) * T), np.uint8)
    own = np.full((*out.shape, 2), -99)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1):
            if wall(x, y):
                cell(out, own, wall, x, y, x0, y0)
    for _ in (0, 1):                                       # no thread of ground inside a corner
        up, down = np.roll(out, 1, 0), np.roll(out, -1, 0)
        two = np.roll(out, -2, 0)
        gap = (out == 0) & (up > 0) & ((down > 0) | (two > 0))
        gap[0], gap[-2:] = False, False
        out, own = np.where(gap, up, out).astype(np.uint8), np.where(gap[..., None], np.roll(own, 1, 0), own)
    return out, own


def cell(out, own, wall, x, y, x0, y0):
    has = {k: wall(x + dx, y + dy) for k, (dx, dy) in BESIDE.items()}
    aside = 32 * (y // 2)                                  # the field's step aside

    def inside(i, j):
        """Is this px of the cell, seen from above, hedge?"""
        gx, gy = x * T + i + aside, (y * T + j) % 32
        left = SIDE + (lump(gy, 1) > 0.62)
        right = T - SIDE - (lump(gy, 2) > 0.62)
        back = BACK - (lump(gx, 3) > 0.55) - (lump(gx, 3) > 0.8)
        front = FOOT + (lump(gx, 7) > 0.72)
        w, e, n, s = i < left, i >= right, j < back, j >= front
        if not has[W] and w or not has[E] and e or not has[N] and n or not has[S] and s:
            return False
        if (has[N] and has[W] and not has[NW] and w and n or has[N] and has[E] and not has[NE] and e and n
                or has[S] and has[W] and not has[SW] and w and s or has[S] and has[E] and not has[SE] and e and s):
            return False
        if not has[N] and (not has[W] and i - left + j - back < 2 or not has[E] and right - 1 - i + j - back < 2):
            return False
        return bool(has[S] or j < FOOT - 1 or (has[W] or i > left) and (has[E] or i < right - 1))

    def put(gx, gy, v):
        i, j = gx - x0 * T, gy - y0 * T
        if 0 <= i < out.shape[1] and 0 <= j < out.shape[0]:
            out[j, i], own[j, i] = v, (y, x)

    for i in range(T):
        col = [j for j in range(T) if inside(i, j)]
        if not col:
            continue
        gx, mid = x * T + i, col[len(col) // 2]
        dl = next((k for k in range(1, 5) if i - k < 0 or not inside(i - k, mid)), 9) if not has[W] else 9
        dr = next((k for k in range(1, 5) if i + k >= T or not inside(i + k, mid)), 9) if not has[E] else 9
        for j in col:                                      # the clipped top
            gy = y * T + j - TALL
            v = TOP_F[gy % P, gx % P]
            if dr == 1:
                v = 0
            elif dl == 1 or not has[N] and j == col[0]:
                v = 1
            elif v < 60:
                v = max(v, 4) if dl == 2 else v - 1 if dr <= 3 else v
            put(gx, gy, tone(v))
        nook = i < 3 and has[W] and not has[SW] or i > T - 4 and has[E] and not has[SE]
        if has[S] and col[-1] == T - 1:
            if not nook:
                continue
            col = [j for j in col if j < FOOT]             # a front behind the next cell's lumps
        fx, crest = gx + aside, 1 + (lump(gx + aside, 5) > 0.5)
        for k in range(TALL):                              # the front
            v = FACE_F[(k + 16 * (y % 2)) % P, (fx + 24 * (y % 2)) % P]
            if dl == 1 or dr == 1 or k == TALL - 1:
                v = 0
            elif k <= crest:
                v = 5 if k == 0 and lump(fx, 6) > 0.35 else 4 if k < crest else 3
            elif v < 60:
                v += (k < 4) - (k > 9) - (dr <= 3) + (dl == 2)
                v = min(v, 2 if k == crest + 1 else 4)
            put(gx, y * T + col[-1] - TALL + 1 + k, tone(v))


def tile(mask, phase):
    px_, py = phase % 4 + 4, phase // 4 + 4

    def wall(x, y):
        dx, dy = x - px_, y - py
        if max(abs(dx), abs(dy)) > 1:
            dx, dy = max(-1, min(1, dx)), max(-1, min(1, dy))
        return (dx, dy) == (0, 0) or any(d == (dx, dy) and mask & k for k, d in BESIDE.items())
    out, own = draw(wall, px_ - 1, py - 1, px_ + 2, py + 2)
    mine = (own == (py, px_)).all(-1)
    return np.where(mine, out, 0)[T - LIFT:T - LIFT + TH, T:2 * T]


def sheet():
    out = np.zeros((TH * len(MASKS), TW * 8), np.uint8)
    for r, m in enumerate(MASKS):
        for p in range(8):
            out[r * TH:(r + 1) * TH, p * TW:(p + 1) * TW] = tile(m, p)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2 or os.path.abspath(sys.argv[1]) == HERE:
        raise SystemExit("frozen: give an output folder other than art-source/scenery/")
    os.makedirs(sys.argv[1], exist_ok=True)
    px.write_indexed(sheet(), os.path.join(sys.argv[1], "hedge-maze-fall.png"))
