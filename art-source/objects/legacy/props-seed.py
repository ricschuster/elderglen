# Props seed (style target v8, note 99): the structure pass of the other props, redrawn on
# the shared palette from version 7's make_target.py props (rock, bush, bin, barrel, stump,
# tall grass, pots, mushrooms, twig) plus the small dock of the version 7 map. Each prop is
# built from simple forms (a lit ball, a cylinder lit in a band, planks) on existing ramps,
# outlined in the step 0 of its own ramp (rules 1 to 3, 8). Run once:
#   python3 objects/legacy/props-seed.py <outdir>
# then `px png <outdir>/<name>.txt objects/<name>.png` for each; the bush gets its leaves
# from `px stamp --list stamps/bush.list --mass objects/bush-mass.png`. The PNGs are the
# source from then on and are not rewritten from here.
import math
import os
import sys

LIGHT = (-0.55, -0.65, 0.52)
_n = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = tuple(c / _n for c in LIGHT)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [[None] * w for _ in range(h)]  # (letter, step) or None

    def put(self, x, y, letter, step):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = (letter, max(0, step))

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.g[y][x]
        return None

    def ball(self, cx, cy, rx, ry, letter, cuts, top=None):
        """A lit ellipsoid: cuts are the shade levels for steps 1, 2, ... (light top left)."""
        for y in range(self.h):
            for x in range(self.w):
                nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = nx * nx + ny * ny
                if d > 1:
                    continue
                nz = math.sqrt(1 - d)
                s = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
                step = 1 + sum(1 for c in cuts if s >= c)
                if top is not None:
                    step = min(step, top)
                self.put(x, y, letter, step)

    def outline(self, letters=None):
        """Edge pixels (touching transparency, 4 neighbours) go to step 0 of their ramp."""
        edge = []
        for y in range(self.h):
            for x in range(self.w):
                p = self.g[y][x]
                if p is None or (letters and p[0] not in letters):
                    continue
                if any(self.get(x + dx, y + dy) is None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    edge.append((x, y, p[0]))
        for x, y, l in edge:
            self.put(x, y, l, 0)

    def text(self):
        out = [f"# px size={self.w}x{self.h} region=0,0,{self.w},{self.h}"]
        for y, row in enumerate(self.g):
            out.append(f"{y:3d} " + "".join(".." if p is None else f"{p[0]}{p[1]}" for p in row))
        return "\n".join(out) + "\n"


def band(u):
    """Rule 8: a cylinder's step offset across it, u from -1 (left rim) to 1 (right rim):
    dark rims both sides, the light band just left of centre."""
    if abs(u) > 0.82:
        return 0
    if -0.6 <= u <= -0.15:
        return 3
    if u < -0.6:
        return 2
    if u < 0.35:
        return 2
    return 1


def rock():
    c = Canvas(18, 14)
    c.ball(8, 8.5, 8, 6.2, "K", [-0.05, 0.4, 0.78])
    c.ball(13, 10, 5, 4.2, "K", [0.0, 0.45, 0.8])
    # the seam where the front lump sits on the boulder: an inner part line
    for y in range(c.h):
        for x in range(c.w):
            nx, ny = (x + 0.5 - 13) / 5, (y + 0.5 - 10) / 4.2
            d = nx * nx + ny * ny
            if 0.78 < d <= 1.18 and x < 13 and y < 10 and c.get(x, y):
                c.put(x, y, "K", 1)
    # moss on the boulder's crown
    for x, y, t in [(4, 3, 3), (5, 3, 4), (6, 2, 4), (7, 2, 4), (8, 2, 3), (9, 2, 3),
                    (5, 4, 3), (6, 3, 5), (7, 3, 4), (8, 3, 3), (3, 4, 3), (4, 4, 4),
                    (10, 3, 2), (6, 4, 3)]:
        c.put(x, y, "L", t)
    c.outline()
    return c


def bush_mass():
    """Mass map zones (leaf steps 6 light cap ... 0 deep shadow) over a union of lobes."""
    c = Canvas(20, 18)
    lobes = [(6, 11, 5.6), (14, 10, 5.6), (9.5, 6.5, 5.6), (10, 12, 5.8), (15, 7, 4.0)]
    for y in range(c.h):
        for x in range(c.w):
            if not any(math.hypot(x + 0.5 - ox, y + 0.5 - oy) <= r for ox, oy, r in lobes):
                continue
            if y >= 17:
                continue
            # light from the top left over the whole mass
            s = -(x - 10) * 0.045 - (y - 9) * 0.11
            t = 6 if s > 0.75 else 5 if s > 0.35 else 4 if s > 0.0 else 3 if s > -0.35 else 2 if s > -0.75 else 0
            c.put(x, y, "L", t)
    return c


def bush_body(mass):
    c = Canvas(mass.w, mass.h)
    for y in range(mass.h):
        for x in range(mass.w):
            p = mass.get(x, y)
            if p:
                c.put(x, y, "L", 2 if p[1] >= 4 else 1)
    return c


def bush_list():
    """Leaves on a staggered 4 px lattice, drawn bottom to top (rule 11)."""
    lines = ["# Bush (style target v8): leaves on a staggered lattice, rows 3 px apart, bottom",
             "# to top so each leaf covers the dark lower edge of the one above (rule 11).",
             "# Use with --mass ../objects/bush-mass.png."]
    shapes = ["leaf-g.png", "leaf-h.png", "leaf-k.png"]
    rows = []
    for i, y in enumerate(range(13, -1, -3)):
        off = (i % 2) * 2
        for j, x in enumerate(range(-1 + off, 20, 4)):
            jit = ((i * 7 + j * 3) % 3) - 1
            rows.append((shapes[(i + j) % 3], x + (jit if j % 2 else 0), y + (1 if (i + j) % 3 == 0 else 0)))
    lines += [f"{s} {x} {y}" for s, x, y in rows]
    return "\n".join(lines) + "\n"


def stump():
    c = Canvas(18, 14)
    cx = 9
    for y in range(4, 14):
        half = 6 + (1 if y >= 11 else 0) + (1 if y >= 13 else 0)
        for x in range(cx - half, cx + half):
            u = (x + 0.5 - cx) / half
            t = 1 + band(u)
            if (x - cx) % 3 == 1 and 6 <= y <= 12 and t > 1:
                t -= 1  # bark grooves
            c.put(x, y, "B", t)
    # roots spreading at the foot
    for x, y in [(1, 12), (2, 12), (1, 13), (2, 13), (15, 12), (16, 12), (16, 13), (15, 13)]:
        c.put(x, y, "B", 2 if x < 9 else 1)
    # the cut top: rings on the light wood
    for y in range(c.h):
        for x in range(c.w):
            nx, ny = (x + 0.5 - cx) / 6, (y + 0.5 - 4.5) / 3
            d = nx * nx + ny * ny
            if d > 1:
                continue
            t = 5
            if 0.35 < d < 0.6:
                t = 4
            if d < 0.08:
                t = 3
            if d > 0.72:
                t = 6 if (nx < 0 and ny < 0.2) else 3
            c.put(x, y, "B", t)
    c.outline()
    return c


def barrel():
    c = Canvas(14, 20)
    cx = 7
    for y in range(3, 20):
        half = 6 if 6 <= y <= 15 else 5 + (1 if y in (4, 5, 16, 17) else 0) - (1 if y >= 19 else 0)
        for x in range(cx - half, cx + half):
            u = (x + 0.5 - cx) / half
            t = 2 + band(u)
            if x in (3, 7, 10) and 4 <= y <= 18 and 1 < t:
                t -= 1  # stave seams
            if y in (6, 7, 14, 15):
                c.put(x, y, "K", min(4, 1 + band(u) + (1 if y in (6, 14) else 0)))
            else:
                c.put(x, y, "H", t)
    # the top: rim lit at the back, the lid in shade
    for y in range(0, 6):
        for x in range(c.w):
            nx, ny = (x + 0.5 - cx) / 6, (y + 0.5 - 3) / 2.6
            d = nx * nx + ny * ny
            if d > 1:
                continue
            t = 3 if d < 0.55 else (6 if ny < 0 and nx < 0.3 else 4)
            if d < 0.55 and (x % 3 == 0):
                t = 2
            c.put(x, y, "H", t)
    c.outline()
    return c


def bin_box():
    c = Canvas(16, 18)
    # lid top (seen from above): two boards, lit toward the back
    for y in range(1, 5):
        for x in range(0, 16):
            c.put(x, y, "H", 6 if y <= 2 else 5)
    for x in range(0, 16):
        c.put(x, 3, "H", 4)  # board joint on the lid
    # lid front edge and the shadow under it
    for x in range(0, 16):
        c.put(x, 5, "H", 4)
        c.put(x, 6, "H", 2)
    # body: upright planks, lit on their left column, the right of the box in shade
    for y in range(7, 18):
        for x in range(0, 16):
            col = x % 4
            t = 5 if col == 1 else 4 if col in (2, 3) else 2
            if x >= 12:
                t -= 1
            c.put(x, y, "H", t)
    # a metal band and the gold latch
    for x in range(0, 16):
        c.put(x, 11, "K", 3 if x < 12 else 2)
        c.put(x, 12, "K", 2 if x < 12 else 1)
    for x, y, t in [(7, 9, 4), (8, 9, 3), (7, 10, 3), (8, 10, 3), (7, 11, 3), (8, 11, 2), (7, 12, 2), (8, 12, 1)]:
        c.put(x, y, "D", t)
    c.outline()
    return c


def tall_grass():
    c = Canvas(16, 16)
    # (root x, height, lean): back blades first, front blades over them
    blades = [(7, 14, 0), (3, 11, -1), (11, 12, 1), (5, 13, -1), (9, 15, 0), (1, 8, -1),
              (13, 9, 1), (6, 9, 0), (10, 10, 1), (3, 6, 0)]
    for rx, h, lean in blades:
        for i in range(h):
            y = 15 - i
            off = lean * ((1 if i > h * 0.45 else 0) + (1 if i > h * 0.8 else 0))
            x = rx + off
            top = i == h - 1
            lit = 1 if i < 2 else 2 if i < 4 else 4 if i < h * 0.7 else 5
            mid = 1 if i < 2 else 2 if i < h * 0.6 else 3
            c.put(x - 1, y, "G", 0)
            if top:
                c.put(x, y, "G", 5)
                c.put(x + 1, y, "G", 0)
                c.put(x, y - 1, "G", 0)
            else:
                c.put(x, y, "G", lit)
                c.put(x + 1, y, "G", mid)
                c.put(x + 2, y, "G", 0)
    c.outline()
    return c


def pot(flower):
    c = Canvas(10, 14)
    c.ball(5, 4.6, 4.4, 3.8, "L", [-0.2, 0.25, 0.65])
    for y in range(9, 14):
        inset = 1 if y >= 12 else 0
        for x in range(1 + inset, 9 - inset):
            u = (x + 0.5 - 5) / (4 - inset)
            c.put(x, y, "R", 1 + band(u))
    for x in range(0, 10):
        c.put(x, 8, "R", 4 if x < 6 else 3)
        c.put(x, 9, "R", 3 if x < 6 else 2)
    letter, lit, mid, eye = flower
    for fx, fy in [(2, 3), (6, 2), (5, 5)]:
        c.put(fx, fy, letter, lit)
        c.put(fx + 1, fy, letter, mid)
        c.put(fx, fy + 1, letter, mid)
        c.put(fx + 1, fy + 1, letter, eye)
    c.outline()
    return c


def mushrooms():
    c = Canvas(12, 9)
    for sx, top, bot in [(3, 5, 9), (8, 6, 9)]:
        for y in range(top, bot):
            c.put(sx, y, "n", 4)
            c.put(sx + 1, y, "n", 2)
    c.ball(4, 3.4, 3.6, 2.6, "R", [-0.1, 0.35, 0.7])
    c.ball(9, 5, 2.6, 2.0, "R", [-0.1, 0.35, 0.7])
    for x, y in [(3, 2), (5, 3), (9, 4)]:
        c.put(x, y, "n", 4)
    c.outline()
    return c


def twig():
    c = Canvas(12, 6)
    for x in range(1, 11):
        y = 3 if x < 7 else 2
        c.put(x, y, "B", 4 if x % 3 else 3)
        c.put(x, y + 1, "B", 2)
    c.put(5, 2, "B", 4)
    c.put(6, 1, "B", 5)
    c.outline()
    return c


def dock():
    """Two tiles wide: a deck of planks running out over the water, its front edge, and two
    posts standing in the water (the water pieces are drawn under it)."""
    c = Canvas(32, 20)
    for y in range(0, 14):
        for x in range(0, 32):
            col = x % 4
            t = 5 if col == 1 else 4 if col == 2 else 3 if col == 3 else 1
            if y == 0:
                t = min(t + 1, 6)
            if x >= 28:
                t = max(1, t - 1)
            if (x // 4 + y) % 7 == 0 and col == 2:
                t = 2  # a nail or knot
            c.put(x, y, "H", t)
    for x in range(0, 32):
        c.put(x, 14, "H", 3 if x < 28 else 2)
        c.put(x, 15, "H", 2 if x < 28 else 1)
    for px_ in (2, 26):
        for y in range(16, 20):
            for x in range(px_, px_ + 4):
                c.put(x, y, "H", 1 + band((x + 0.5 - px_ - 2) / 2))
    c.outline()
    return c


PROPS = {
    "rock": rock,
    "bush-mass": bush_mass,
    "stump": stump,
    "barrel": barrel,
    "bin": bin_box,
    "tall-grass": tall_grass,
    "pot-rose": lambda: pot(("c", 4, 3, 1)),
    "pot-gold": lambda: pot(("D", 4, 3, 1)),
    "mushrooms": mushrooms,
    "twig": twig,
    "dock": dock,
}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in PROPS.items():
        c = fn()
        with open(os.path.join(out, name + ".txt"), "w") as f:
            f.write(c.text())
        if name == "bush-mass":
            with open(os.path.join(out, "bush.txt"), "w") as f:
                f.write(bush_body(c).text())
    with open(os.path.join(out, "bush.list"), "w") as f:
        f.write(bush_list())
