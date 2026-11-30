# Root crop seed (crops fix, 2026-11-30, note 99): the structure pass of objects/root-0.png
# to root-3.png, the second crop kind: a beet with upright oval leaves on the `leaf` ramp,
# violet stems and midribs and, at the last stage, the violet shoulder of the root showing
# above the soil, on the `root` ramp (letter Z). Rule 14: one plant per tile, an outline
# in each part's darkest tone, lit tips. Run once (python3 objects/legacy/root-seed.py
# <out dir>, then px png per stage); the PNGs are the source from then on and are not
# rewritten from here.
#
# Each stage is 16 by 24 and tile aligned like crop-0 to crop-3: the root at x 7, y 20.
# Stage 0 is sown soil (two mounds on the `soil` ramp, a leaf green tip in each), 1 a
# sprout with two round leaves, 2 three young leaves, 3 the grown tuft and the shoulder.
import math
import os
import sys

W, H = 16, 24
RX, RY = 7.5, 20.0  # the root (pixel centres at .5)


class Canvas:
    def __init__(self):
        self.g = [["."] * W for _ in range(H)]

    def put(self, x, y, tok):
        if 0 <= x < W and 0 <= y < H:
            self.g[y][x] = tok

    def part(self, pixels, ramp, ring=True):
        """pixels: {(x, y): step}. Paint the 4 neighbour ring in step 0, then the part."""
        if ring:
            for (x, y) in pixels:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if q not in pixels:
                        self.put(q[0], q[1], ramp + "0")
        for (x, y), s in pixels.items():
            self.put(x, y, ramp + str(s))


def leaf(bx, by, ang, length, width, rib=True):
    """An oval leaf from base (bx, by) along angle ang (0 up, positive right).
    Lit toward its upper left and its tip (L5 tip, L4 lit side, L3 body, L2 shade)."""
    th = math.radians(ang)
    ux, uy = math.sin(th), -math.cos(th)  # along the leaf
    vx, vy = -uy, ux  # across (to the right of the axis)
    cx, cy = bx + ux * length / 2, by + uy * length / 2
    a, b = length / 2, width / 2
    px, rp = {}, {}
    for y in range(H):
        for x in range(W):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u, v = dx * ux + dy * uy, dx * vx + dy * vy
            e = (u / a) ** 2 + (v / b) ** 2
            if e <= 1.0:
                lit = -v / b * (1 if ang <= 0 else 0.6) + u / a * 0.8 - (dx + dy) * 0.05
                s = 5 if (u / a > 0.62 and abs(v) < b * 0.7) else 4 if lit > 0.35 else \
                    3 if lit > -0.45 else 2
                px[(x, y)] = s
                if rib and abs(v) < 0.5 and -0.7 < u / a < 0.45:
                    rp[(x, y)] = 3
    return px, rp


def stem(x0, y0, x1, y1):
    """1 px stem from (x0, y0) to (x1, y1), root tone Z3 (a beet's violet stalk)."""
    out = {}
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(int(round(n)) + 1):
        t = k / n
        out[(int(math.floor(x0 + (x1 - x0) * t)), int(math.floor(y0 + (y1 - y0) * t)))] = 3
    return out


def shoulder(cx, cy, rx, ry, top):
    """The root's dome above the soil: rows up to `top`, lit upper left (Z5 shine)."""
    out = {}
    for y in range(H):
        for x in range(W):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1 and y <= top:
                lit = -dx * 0.6 - dy
                out[(x, y)] = 5 if (lit > 0.95) else 4 if lit > 0.45 else 3 if lit > -0.2 else 2
    return out


def plant(stage):
    c = Canvas()
    if stage == 1:
        c.part(stem(7, 20, 7, 17), "Z")
        for ang, ln in ((-70, 5), (66, 5)):
            p, _ = leaf(7.5, 17.6, ang, ln, 3.6, rib=False)
            c.part(p, "L")
    elif stage == 2:
        c.part(stem(7, 20, 7, 16), "Z")
        for ang, ln, w, by in ((-48, 7, 4, 17.5), (44, 7, 4, 17.0), (-4, 7, 4, 16.0)):
            p, rp = leaf(7.5, by, ang, ln, w)
            c.part(p, "L")
            for q in rp:
                c.put(q[0], q[1], "Z3")
    elif stage == 3:
        leaves = ((-56, 7, 4.6, 7.0, 16.6), (54, 7, 4.6, 8.4, 16.4), (-24, 9, 4.6, 7.2, 15.6),
                  (22, 9, 4.6, 8.2, 15.4), (0, 9, 4.4, 7.6, 14.6))
        for ang, ln, w, bx, by in leaves:
            th = math.radians(ang)
            c.part(stem(7, 19, int(bx + math.sin(th) * 1.5), int(by)), "Z")
        for ang, ln, w, bx, by in leaves:
            p, rp = leaf(bx, by, ang, ln, w)
            c.part(p, "L")
            for q in rp:
                c.put(q[0], q[1], "Z3")
        c.part(shoulder(7.5, 21.6, 3.6, 3.8, 20), "Z")
    return c.g


def sown():
    """Two seed mounds on the soil ramp, each with a leaf green tip and an S0 foot."""
    c = Canvas()
    mound = ((0, 0, "L5"), (0, 1, "L3"), (-1, 1, "S4"), (1, 1, "S3"),
             (-2, 2, "S4"), (-1, 2, "S4"), (0, 2, "S3"), (1, 2, "S2"), (2, 2, "S1"),
             (-3, 3, "S1"), (-2, 3, "S3"), (-1, 3, "S3"), (0, 3, "S2"), (1, 3, "S2"),
             (2, 3, "S1"), (3, 3, "S0"),
             (-2, 4, "S0"), (-1, 4, "S0"), (0, 4, "S0"), (1, 4, "S0"), (2, 4, "S0"))
    for mx, my in ((4, 16), (11, 17)):
        for dx, dy, t in mound:
            c.put(mx + dx, my + dy, t)
    return c.g


def write(grid, path):
    with open(path, "w") as f:
        f.write(f"# px size={W}x{H} region=0,0,{W},{H}\n")
        for y, r in enumerate(grid):
            f.write(f"{y:3d} " + "".join(t if t != "." else ".." for t in r) + "\n")


if __name__ == "__main__":
    out = sys.argv[1]
    for s in range(4):
        write(sown() if s == 0 else plant(s), os.path.join(out, f"root-{s}.txt"))
