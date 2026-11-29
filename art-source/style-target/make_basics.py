# Style basics test panels (note 99, 2026-11-29): five small original panels built from
# the construction rules measured on the owner's screenshots. Each panel has the size and
# subject of one reference panel (path, fence, tree, house, crops), so the two can be laid
# side by side 1:1. The reference panels stay in the git ignored screenshot folder.
# Run: python3 make_basics.py  (writes basics-1x.png and basics-4x.png here, and, when the
# reference panels exist, basics-compare.png next to them).
import colorsys
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "..", "docs", "reference", "stardew", "screenshots", "ref")


def ramp(hs, ss, vs):
    out = []
    for h, s, v in zip(hs, ss, vs):
        r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, s / 100, v / 100)
        out.append((round(r * 255), round(g * 255), round(b * 255)))
    return out


# Every ramp follows rule 1 (hue toward yellow in light, away in shade) and rule 2
# (saturation high to the darkest tone). Index 0 is the darkest, used as the outline.
GRASS = ramp([158, 146, 124, 106, 96, 88], [88, 86, 76, 84, 82, 70], [24, 36, 50, 62, 75, 87])
DIRT = ramp([20, 27, 34, 39, 46], [84, 86, 86, 84, 48], [44, 60, 78, 91, 97])
GRAIN = ramp([39, 40, 38], [84, 85, 85], [89, 93, 95])
LEAF = ramp([160, 152, 142, 132, 122, 110, 94], [92, 90, 88, 86, 86, 84, 80],
            [12, 22, 34, 50, 68, 88, 99])
BARK = ramp([8, 18, 26, 32, 38, 44], [82, 92, 94, 92, 88, 74], [24, 34, 47, 61, 75, 88])
WALL = ramp([350, 8, 24, 30, 34, 42], [90, 88, 88, 86, 72, 56], [34, 50, 64, 80, 96, 100])
ROOF = ramp([344, 356, 6, 12, 16, 24], [90, 92, 88, 88, 80, 56], [34, 48, 62, 74, 92, 98])
TRIM = ramp([344, 352, 2, 8], [90, 92, 90, 86], [34, 48, 58, 70])
GLASS = ramp([236, 226, 216, 206], [38, 34, 22, 12], [64, 82, 94, 100])
SOIL = ramp([22, 26, 29, 30, 32], [84, 84, 84, 82, 78], [36, 52, 60, 64, 72])
POST = ramp([6, 16, 26, 34, 44], [42, 60, 52, 54, 68], [24, 34, 41, 50, 66])
CROP = ramp([182, 172, 164, 156, 146, 132], [92, 88, 84, 80, 70, 52], [22, 36, 48, 60, 78, 94])  # one crop's own ramp
STONE = ramp([20, 30, 36, 40, 44], [40, 30, 28, 24, 18], [22, 36, 50, 64, 80])


class Panel:
    def __init__(self, w, h, seed):
        self.w, self.h = w, h
        self.img = np.zeros((h, w, 3), np.uint8)
        self.kind = np.zeros((h, w), np.uint8)  # 0 grass, 1 dirt
        self.shade = np.zeros((h, w), np.int8)
        self.rng = np.random.default_rng(seed)

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img[y, x] = c

    def ellipse_shade(self, cx, cy, rx, ry, steps):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        core = e < 0.6
        rim = (e >= 0.6) & (e < 1.0) & (((xx + yy) % 2) == 0)
        self.shade[core] = np.maximum(self.shade[core], steps)
        self.shade[rim] = np.maximum(self.shade[rim], steps - 1)

    def near(self, src, dst, maxd):
        d = np.zeros(src.shape, int)
        cur = dst.copy()
        for k in range(1, maxd + 1):
            g = cur.copy()
            g[1:] |= cur[:-1]
            g[:-1] |= cur[1:]
            g[:, 1:] |= cur[:, :-1]
            g[:, :-1] |= cur[:, 1:]
            d[g & ~cur & src & (d == 0)] = k
            cur = g
        return d

    def ground(self):
        """Rules 4 to 6: busy low grass, flat grained dirt with a lip and a fringe."""
        r = self.rng
        h, w = self.h, self.w
        low = np.kron(r.random((h // 4 + 2, w // 4 + 2)), np.ones((4, 4)))[:h, :w]
        grass, dirt = self.kind == 0, self.kind == 1
        for y in range(h):
            for x in range(w):
                s = self.shade[y, x]
                if grass[y, x]:
                    q = r.random()
                    t = 3 if q < 0.46 else 2 if q < 0.80 else 4 if q < 0.92 else 1
                    if low[y, x] > 0.8 and t == 2:
                        t = 3
                    if low[y, x] < 0.18 and t == 3:
                        t = 2
                    self.img[y, x] = GRASS[max(0, t - s)]
                elif dirt[y, x]:
                    c = GRAIN[1] if r.random() > 0.22 else GRAIN[0 if r.random() < 0.5 else 2]
                    self.img[y, x] = DIRT[max(0, 3 - s)] if s else c
        for _ in range(w * h // 22):  # blades: lit tip, darker root
            x, y = int(r.integers(0, w)), int(r.integers(0, h - 2))
            if not (grass[y, x] and grass[y + 1, x] and grass[y + 2, x]):
                continue
            s = self.shade[y, x]
            self.img[y, x] = GRASS[max(0, (5 if r.random() < 0.18 else 4) - s)]
            self.img[y + 1, x] = GRASS[max(0, 3 - s)]
            if r.random() < 0.5:
                self.img[y + 2, x] = GRASS[max(0, 1 - s)]
        lip = self.near(dirt, grass, 2)
        for y in range(h):
            for x in range(w):
                if dirt[y, x] and not self.shade[y, x]:
                    if lip[y, x] == 1 or (lip[y, x] == 2 and (x + y) % 2 == 0):
                        self.img[y, x] = DIRT[2]
        for y in range(h):  # fringe: tips hang over the dirt
            for x in range(w):
                if dirt[y, x] and lip[y, x] == 1 and r.random() < 0.55:
                    dy = 1 if y > 0 and grass[y - 1, x] else -1 if y < h - 1 and grass[y + 1, x] else 0
                    if dy == 0:
                        continue
                    n = int(r.integers(1, 4))
                    for k in range(n):
                        yy = y + dy * k
                        if 0 <= yy < h and dirt[yy, x]:
                            self.img[yy, x] = GRASS[4 if k == n - 1 else 3]

    def pebbles(self, n, box):
        x0, y0, x1, y1 = box
        for _ in range(n):
            x, y = int(self.rng.integers(x0, x1)), int(self.rng.integers(y0, y1))
            if (self.kind[y:y + 3, x:x + 3] == 1).all():
                self.put(x + 1, y, DIRT[4])
                self.put(x, y + 1, DIRT[2])
                self.put(x + 1, y + 1, DIRT[3])
                self.put(x + 2, y + 1, DIRT[1])


def band(p, x0, x1, top_fn, bot_fn):
    for x in range(x0, x1):
        p.kind[top_fn(x):bot_fn(x), x] = 1


# ---- panel: path ----------------------------------------------------------------------
def panel_path():
    p = Panel(96, 48, 3)
    r = p.rng
    band(p, 0, 96, lambda x: 12 + int(round(1.5 * np.sin(x / 6) + r.integers(0, 2))), lambda x: 48)
    for y in range(28, 48):  # grass corner at the bottom right
        for x in range(60, 96):
            if (x - 100) ** 2 + (y - 52) ** 2 < 22 ** 2 + r.integers(-25, 25):
                p.kind[y, x] = 0
    p.ground()
    p.pebbles(8, (2, 16, 80, 44))
    for dx, dy, t in ((0, 0, 4), (1, -1, 5), (-1, 1, 3), (1, 1, 2), (2, 0, 3), (-2, 0, 2), (0, 2, 1)):
        p.put(30 + dx, 30 + dy, GRASS[t])  # a weed
    st = ["..0000..", ".034430.", "03443320", "02333210", ".012210.", "..0000.."]
    for dy, row in enumerate(st):
        for dx, ch in enumerate(row):
            if ch != ".":
                p.put(52 + dx, 24 + dy, STONE[int(ch)])
    return p.img


# ---- panel: fence ---------------------------------------------------------------------
def panel_fence():
    p = Panel(64, 40, 5)
    r = p.rng
    band(p, 0, 64, lambda x: 0, lambda x: 4 + int(r.integers(0, 2)))
    for x0 in range(4, 64, 16):
        p.ellipse_shade(x0 + 4, 35, 6, 2.5, 1)
    p.ellipse_shade(32, 31, 34, 3, 1)  # the rails' shadow line
    p.ground()
    prof = [0, 1, 2, 2, 3, 2, 1, 0]  # rule 8: dark rims, light band just off centre
    posts = list(range(4, 64, 16))
    for x0 in posts:  # rails first, posts over them
        for ry in (14, 23):
            for x in range(x0 + 8, x0 + 17):
                for k, t in enumerate((0, 4, 3, 2, 1, 0)):
                    tt = t if (x * 3 + ry) % 11 else max(0, t - 1)  # grain
                    p.put(x, ry - 1 + k, POST[tt])
    for x0 in posts:
        for y in range(6, 36):
            for k, t in enumerate(prof):
                if y == 6 and k in (0, 1, 6, 7):
                    continue
                if y == 7 and k in (0, 7):
                    continue
                c = POST[t if (y + k * 5) % 9 else max(0, t - 1)]
                if y == 6:
                    c = POST[0]
                elif y == 7:
                    c = POST[0] if k in (1, 6) else POST[4] if k in (3, 4) else POST[3]
                elif y == 8 and 0 < k < 7:
                    c = POST[3] if k in (2, 3, 4, 5) else POST[1]
                p.put(x0 + k, y, c)
        for k in range(8):  # grass blades over the foot
            if r.random() < 0.6:
                p.put(x0 + k, 35, GRASS[3])
                if r.random() < 0.5:
                    p.put(x0 + k, 34, GRASS[4])
    return p.img


# ---- panel: tree ----------------------------------------------------------------------
def panel_tree():
    p = Panel(60, 92, 7)
    r = p.rng
    band(p, 0, 60, lambda x: 0, lambda x: 18 + int(round(2 * np.sin(x / 5))))
    CX, BASE = 30, 86
    p.ellipse_shade(CX + 2, BASE - 1, 20, 6, 2)
    p.ground()
    # Lumpy silhouette: the union of a few circles, never one plain disc.
    lobes = [(30, 30, 18), (17, 40, 14), (43, 40, 14), (24, 52, 14), (37, 53, 14),
             (30, 18, 12), (20, 26, 10), (41, 26, 10)]
    yy, xx = np.mgrid[0:p.h, 0:p.w]
    canopy = np.zeros((p.h, p.w), bool)
    for lx, ly, lr in lobes:
        canopy |= (xx - lx) ** 2 + (yy - ly) ** 2 < lr * lr
    # Trunk (rule 8) with root flare; it shows below the canopy.
    prof = [0, 1, 2, 3, 3, 4, 5, 4, 2, 1, 0]
    for y in range(54, BASE + 1):
        f = max(0, y - (BASE - 6))
        cols = [0] + [1] * f + prof[1:-1] + [2] * f + [0]
        x0 = CX - 5 - f
        for i, t in enumerate(cols):
            p.put(x0 + i, y, BARK[t if (y * 2 + i) % 7 else max(0, t - 1)])
    for k in range(4):  # roots spread on the ground
        p.put(CX - 8 - k, BASE - (k > 1), BARK[1])
        p.put(CX + 7 + k, BASE - (k > 1), BARK[2])
    rim = p.near(canopy, ~canopy, 2)
    for y in range(p.h):
        for x in range(p.w):
            if canopy[y, x]:
                p.img[y, x] = LEAF[0] if rim[y, x] == 1 else LEAF[1 if y > 40 else 2]
    for k in range(10):  # branches in the shaded lower canopy
        p.put(CX - 1 - k, 58 - k, BARK[1])
        p.put(CX + 2 + k, 58 - k, BARK[1])
        p.put(CX - 1 - k, 59 - k, BARK[0])
        p.put(CX + 2 + k, 59 - k, BARK[0])
    # Rule 7 leaves: pointed leaves of a few shapes, scattered densely and painted back
    # to front (top to bottom), so each covers the dark lower edge of the ones above it.
    # Digits are steps down from the leaf's top tone; the light shifts that top tone.
    shapes = [
        [".001.", "00112", "11223", ".223.", "..3.."],
        [".100.", "21100", "32211", ".322.", "..3.."],
        ["..0..", ".0011", "01122", "1223.", ".33.."],
        ["..0..", "1100.", "22110", ".3221", "..33."],
    ]
    pts = []
    for gy in range(-2, 70, 4):
        for gx in range(-4, 62, 5):
            pts.append((gy + int(r.integers(0, 2)), gx + (2 if (gy // 4) % 2 else 0) + int(r.integers(-1, 2))))
    pts.sort()
    for y0, x0 in pts:
        if not canopy[min(p.h - 1, max(0, y0 + 1)), min(p.w - 1, max(0, x0 + 1))]:
            continue
        light = 1.05 - (y0 - 6) / 62 - 0.22 * (x0 - CX) / 28 + r.normal(0, 0.15)
        T = 6 if light > 0.88 else 5 if light > 0.56 else 4 if light > 0.28 else 3
        sh = shapes[int(r.integers(0, len(shapes)))]
        for dy, row in enumerate(sh):
            for dx, ch in enumerate(row):
                x, y = x0 + dx, y0 + dy
                if ch != "." and 0 <= x < p.w and 0 <= y < p.h and canopy[y, x] and rim[y, x] != 1:
                    p.put(x, y, LEAF[max(0, T - int(ch) - (1 if ch == "3" else 0))])
    # The trunk forks into the lower canopy; leaves cover the limbs here and there.
    for y in range(44, 62):
        k = 62 - y
        for x0, w_ in ((CX - 3 - k // 2, 3), (CX + 2 + k // 2, 3)):
            for i in range(w_):
                if r.random() < 0.4 and canopy[y, x0 + i]:
                    p.put(x0 + i, y, BARK[(0, 1, 0)[i]])
    for y in range(54, 62):
        for i, t in enumerate((0, 1, 2, 3, 4, 3, 2, 0)):
            if r.random() < 0.85:
                p.put(CX - 4 + i, y, BARK[t])
    # Ragged rim: tips poke one pixel out, in the darkest tone.
    for y in range(1, p.h - 1):
        for x in range(1, p.w - 1):
            if not canopy[y, x] and canopy[y - 1:y + 2, x - 1:x + 2].sum() >= 3 and r.random() < 0.3:
                p.put(x, y, LEAF[0])
    return p.img


# ---- panel: house ---------------------------------------------------------------------
def panel_house():
    p = Panel(96, 72, 9)
    img = p.img
    BEAM = 42
    # Gable wall (rule 9): bright planks, a dark seam and a lit edge each, shade under eaves.
    for y in range(72):
        for x in range(96):
            k = x % 5
            t = 3 if k == 0 else 5 if k == 1 else 4
            if y < 8:
                t = max(1, t - 2) if y < 4 else max(2, t - 1)
            if BEAM + 4 <= y < BEAM + 8:
                t = max(1, t - 2) if y < BEAM + 6 else max(2, t - 1)
            img[y, x] = WALL[t]
    # Top eave board and the middle beam: wine trim with a lit top edge.
    for x in range(96):
        for y, c in ((0, TRIM[0]), (1, TRIM[3]), (2, TRIM[2]), (3, TRIM[0])):
            img[y, x] = c
        for y, c in ((BEAM, TRIM[0]), (BEAM + 1, TRIM[3]), (BEAM + 2, TRIM[2]), (BEAM + 3, TRIM[0])):
            img[y, x] = c

    def window(x0, y0, w, h):
        for y in range(y0 - 2, y0 + h + 3):
            for x in range(x0 - 2, x0 + w + 2):
                if x in (x0 - 2, x0 + w + 1) or y in (y0 - 2, y0 + h + 2):
                    p.put(x, y, TRIM[0])
                elif x in (x0 - 1, x0 + w) or y in (y0 - 1, y0 + h, y0 + h + 1):
                    p.put(x, y, TRIM[3] if y == y0 - 1 else TRIM[1] if y == y0 + h + 1 else TRIM[2])
                else:
                    gx, gy = x - x0, y - y0
                    if gx == w // 2 or gy == h // 2:
                        p.put(x, y, WALL[3])
                    else:
                        g = GLASS[2] if gy < 2 else GLASS[1]
                        if (gx + gy) % 6 == 0 and gy < h // 2:
                            g = GLASS[3]
                        p.put(x, y, g)
        for x in range(x0 - 3, x0 + w + 3):  # sill and its shadow
            p.put(x, y0 + h + 3, WALL[5])
            p.put(x, y0 + h + 4, TRIM[0])
        for x in range(x0 - 2, x0 + w + 2):
            p.put(x, y0 + h + 5, WALL[2])

    window(60, 14, 22, 12)
    window(52, 52, 18, 12)
    for y in range(BEAM + 4, 72):  # a door edge at the right
        for x in range(82, 96):
            c = TRIM[0] if x in (82, 95) else ROOF[3] if x in (83, 84) else ROOF[4] if (x - 85) % 6 else ROOF[2]
            p.put(x, y, c)
    # Roof: the top left triangle, courses parallel to the slope, mid red with wine
    # joints; the lit tone is kept for the edge board.
    SL = 54
    for y in range(BEAM + 2):
        for x in range(96):
            u = x + y
            if u >= SL:
                continue
            v = x - y
            cu = u // 8
            a_ = u % 8  # 7 = the down-slope edge
            b_ = (v + cu * 6) % 12
            if b_ in (0, 1) or (a_ >= 6 and b_ in (2, 11)) or (a_ == 7 and b_ in (3, 10)):
                c = ROOF[0]
            elif a_ == 7 or (a_ == 6 and 3 <= b_ <= 10):
                c = ROOF[4]
            elif a_ == 5 and 4 <= b_ <= 9:
                c = ROOF[3]
            elif a_ == 0:
                c = ROOF[1]
            else:
                c = ROOF[2] if (v % 4) < 2 else ROOF[1]
                if b_ in (2, 3) and a_ < 5:
                    c = ROOF[3]
            p.put(x, y, c)
    for y in range(BEAM + 2):  # edge board along the slope
        for k, c in enumerate((TRIM[0], ROOF[4], ROOF[5], ROOF[5], ROOF[4], ROOF[3], ROOF[2], TRIM[0])):
            p.put(SL - y + k - 1, y, c)
    for y in range(4, BEAM):  # the roof's shadow on the wall beside the board
        p.put(SL - y + 7, y, WALL[1])
        p.put(SL - y + 8, y, WALL[2])
        if (y % 2) == 0:
            p.put(SL - y + 9, y, WALL[3])
    for y in range(BEAM + 4, 72):  # lower left: a porch post before a shaded wall
        for x in range(0, 40):
            p.put(x, y, WALL[2] if x % 5 else WALL[1])
        for k, t in enumerate((0, 2, 4, 5, 4, 3, 1, 0)):
            p.put(8 + k, y, WALL[t])
    return img


# ---- panel: crops ---------------------------------------------------------------------
def panel_crops():
    p = Panel(96, 46, 11)
    r = p.rng
    p.kind[:, :] = 1
    p.ground()
    img = p.img
    # Tilled soil: the dirt's own hue, darker; a fine grain; a soft two step edge.
    for y in range(4, 46):
        for x in range(2, 96):
            d = min(y - 4, x - 2)
            if d == 0 and r.random() < 0.5:
                continue
            q = r.random()
            c = SOIL[2] if q > 0.3 else SOIL[3] if q > 0.15 else SOIL[1]
            if r.random() < 0.02:
                c = SOIL[0]
            if d == 0:
                c = DIRT[1]
            elif d == 1:
                c = SOIL[4] if (x + y) % 2 else SOIL[3]
            img[y, x] = c
    # Fine dark grain dots in the soil, loosely on a 4 px grid.
    for y in range(8, 46, 4):
        for x in range(6, 96, 4):
            if r.random() < 0.55:
                p.put(x + int(r.integers(-1, 2)), y + int(r.integers(-1, 2)), SOIL[1])

    def plant(px, py, tall):
        """A fan of pointed blades with a darkest tone outline (rule 3), lit tips."""
        tones = {}
        sx, sy = px, py
        if tall:  # stem
            for k in range(6):
                tones[(px, py - k)] = 2
            sy = py - 6
        angles = (-62, -30, -4, 26, 58) if tall else (-60, -28, 4, 32, 64)
        for i, ang in enumerate(angles):
            L = (6 if tall else 5) + (1 if i in (1, 3) else 0)
            th = np.radians(ang)
            for k in range(L):
                x = int(round(sx + np.sin(th) * k + (1 if ang > 0 else 0)))
                y = int(round(sy - np.cos(th) * k))
                t = 2 if k < 1 else 3 if k < L - 1 else 4
                tones[(x, y)] = max(tones.get((x, y), 0), t)
                if k < L - 1:  # blades are 2 px wide: the shaded side
                    x2 = x + (1 if ang <= 0 else -1) if abs(ang) > 20 else x + 1
                    tones.setdefault((x2, y), 2 if k < L - 2 else 3)
        # shadow on the soil under the plant
        for dx in range(-3, 5):
            p.put(px + dx, py + 1, SOIL[1])
        for (x, y) in list(tones):  # outline ring
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + ddx, y + ddy)
                if q not in tones:
                    p.put(q[0], q[1], CROP[0])
        for (x, y), t in tones.items():
            p.put(x, y, CROP[{1: 1, 2: 2, 3: 3, 4: 5}[t]] if (x, y) != (px, py) else CROP[1])

    for row, y in enumerate((14, 30, 46)):
        for i, x in enumerate(range(8, 96, 16)):
            plant(x, y - (0 if (i + row) % 2 else 2), (i + row) % 2 == 0)
    return img


def big(img, z):
    h, w, _ = img.shape
    return Image.fromarray(img).resize((w * z, h * z), Image.NEAREST)


PANELS = [("path", panel_path), ("fence", panel_fence), ("tree", panel_tree),
          ("house", panel_house), ("crops", panel_crops)]
ours = {n: f() for n, f in PANELS}

# Our panels in one row (committed).
pad = 4
Wt = sum(a.shape[1] for a in ours.values()) + pad * (len(ours) + 1)
Ht = max(a.shape[0] for a in ours.values()) + pad * 2
sheet = Image.new("RGB", (Wt, Ht), (40, 36, 44))
x = pad
for a in ours.values():
    sheet.paste(Image.fromarray(a), (x, pad))
    x += a.shape[1] + pad
sheet.save(os.path.join(HERE, "basics-1x.png"))
sheet.resize((Wt * 4, Ht * 4), Image.NEAREST).save(os.path.join(HERE, "basics-4x.png"))

# Side by side with the reference panels (git ignored folder, never committed).
if os.path.isdir(REF):
    z = 3
    rows = []
    for n, a in ours.items():
        ref = Image.open(os.path.join(REF, f"ref-{n}.png")).convert("RGB")
        rows.append((n, ref.resize((ref.width * z, ref.height * z), Image.NEAREST), big(a, z)))
    W2 = max(rr.width + oo.width for _, rr, oo in rows) + 30
    H2 = sum(rr.height for _, rr, _ in rows) + 14 * len(rows) + 10
    out = Image.new("RGB", (W2, H2), (40, 36, 44))
    d = ImageDraw.Draw(out)
    y = 4
    for n, rr, oo in rows:
        d.text((10, y), f"{n}: reference (study only) | ours", fill="white")
        y += 12
        out.paste(rr, (10, y))
        out.paste(oo, (20 + rr.width, y))
        y += rr.height + 2
    out.save(os.path.join(REF, "..", "basics-compare.png"))
print("done")
