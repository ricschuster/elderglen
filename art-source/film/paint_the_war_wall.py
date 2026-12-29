"""Paint shot `the-war`, first picture (story film, note 151): "But the road ran on, toward a war."

Gray evening on the wall walk of Highsill. Seven tired soldiers rest where they happen to be.
No enemy, no wounds; only smoke, far off. Writes art-source/film/pictures/the-war-wall.png (640x360), the
strips the-war-wall-smoke/-cloak/-breath/-steam.png and the-war-wall.json with their places.
Refuses to overwrite them unless given --force; `--draft PATH` paints the picture alone.
"""

import math
import sys

import evenglade_tools as T
import numpy as np
import war_tools as K
from evenglade_tools import EVERY, HOUSE, NAMES, OUT, H, W, XX, YY, borrow, clean, door, move, noise2, rgb, shape
from PIL import Image
from war_tools import Close, Head, big_face

FLOOR = 256
SKY = [rgb(c) for c in ("464a5e", "52576b", "61667a", "737788", "888993", "a09c99", "b9ad9d")]
SMOKES = [(236, 119, 1.0, 0.0), (322, 124, 0.7, 2.1), (516, 121, 1.15, 4.0)]  # foot, size, phase
REST = {"cloak": 0, "pair": 0, "young": 0, "mender": 0}

# ---------------------------------------------------------------- far off


def sky_level():
    v = np.interp(YY, [0, 50, 95, 125], [0.6, 1.9, 3.8, 5.6])
    return v + 0.75 * noise2(H, W, 9, 90, 11) + 0.4 * noise2(H, W, 4, 34, 12)


def far(k=0):
    """Sky, smoke and hills; k is the cell of the drifting smoke, of eight."""
    v = sky_level()
    idx = clean(np.clip(np.floor(v), 0, 6).astype(int), EVERY, 2)
    out = np.array(SKY, float)[idx]
    phase = 2 * math.pi * k / 8
    for x0, y0, size, ph in SMOKES:
        up = np.clip(y0 - YY, 0, 200).astype(float)
        mid = x0 + 0.0024 * up**2 * size + 0.10 * up + 2.2 * size * np.sin(up / 13 - phase + ph) * np.clip(up / 40, 0, 1)
        half = size * (1.8 + 0.115 * up) + 1.7 * size * np.sin(up / 7.5 - phase + ph * 2) * np.clip(up / 30, 0, 1) + 1.1 * np.sin(up / 4.1 - 2 * phase + ph)
        q = np.abs(XX - mid) / np.maximum(half, 0.8)
        torn = 0.5 + 0.5 * np.sin(up / 10.5 - phase + 2.1 * np.sin(XX / 9.0 + ph) + ph)  # holes that climb with it
        thin = np.clip(1.25 - up / 120, 0, 1) - 0.32 * torn * np.clip(up / 70, 0, 1)
        core = (q < 0.62 - 0.2 * np.sin(up / 9 - phase + ph)) & (thin > 0.62) & (YY < y0)
        body = (q < 0.45 + 0.6 * np.clip(thin, 0, 1)) & (thin > 0.12) & (YY < y0)
        near = np.where(core, 2, np.where(body, 1, 0))
        drop = clean(near, EVERY, 2)
        j = np.clip(idx - drop, 0, 6)
        out = np.where((drop > 0)[:, :, None], np.array(SKY, float)[j] * 0.96, out)
    for base, amp, cell, seed, c, c2 in ((116, 9, 46, 21, "5b6072", "636879"), (126, 8, 33, 22, "464b5e", "4e5366"), (137, 7, 40, 23, "343a4a", "3b4252")):
        ridge = base + amp * noise2(4, W, 4, cell, seed)[0] + 2.0 * noise2(4, W, 4, 9, seed + 40)[0]
        m = YY >= ridge[None, :]
        out[m] = rgb(c)
        out[m & (noise2(H, W, 3, 26, seed + 60) > 0.35)] = rgb(c2)
    return out


# ---------------------------------------------------------------- the wall

MERLONS = [(-20, 196), (346, 458), (566, 660)]
TOP, SILL = 82, 142


def draw_wall(s):
    s.z = 0
    m = YY >= SILL
    for a, b in MERLONS:
        m |= (XX >= a) & (XX < b) & (YY >= TOP)
    # The corner tower rises behind the first merlon.
    t = (XX < 78) & (YY >= 26)
    door.mat[:] = 0
    door.fill(t, door.STONE, np.zeros((H, W)))
    door.rubble(-14, 78, [28, 18, 16, 19, 17], 31)
    borrow(s, t & (door.mat > 0), HOUSE, -30.0)
    s.lay(shape([(48, 40), (54, 36), (60, 40), (60, 66), (48, 66)], False), "void", 1, (0, 0, 1))
    s.tone[t & (XX > 56)] -= 0.9
    for i in range(5):
        y0 = 26 - i * 9
        cone = shape([(-60 + i * 14, y0 + 5), (88 - i * 12, y0 + 5), (76 - i * 12, y0 - 6), (-50 + i * 14, y0 - 6)], False)
        s.lay(cone, "plum", -0.6 + 0.5 * (noise2(H, W, 3, 5, 32 + i) > 0.2), (0.25, 0.5, 0.8))
        s.tone[cone & ((XX + i * 5) % 11 < 1)] -= 1.0
        s.tone[cone & (YY == y0 + 5)] -= 1.6
    door.mat[:] = 0
    door.fill(m & (YY < FLOOR + 4), door.STONE, np.zeros((H, W)))
    door.rubble(-10, 650, [TOP + 8, 26, 25, 27, 24, 28, 26, 24], 33)
    borrow(s, m & (YY < FLOOR + 4), HOUSE)
    s.tone[m] = np.clip(s.tone[m] * 0.62, -1.9, 1.5)
    # Coping: broad flat stones, worn on the edge where people lean.
    r = np.random.default_rng(34)
    for a, b, y in [(a, b, TOP) for a, b in MERLONS] + [(196, 346, SILL), (458, 566, SILL)]:
        x = a - 4 if y == TOP else a
        end = b + 4 if y == TOP else b
        while x < end:
            w = min(r.uniform(26, 44), end - x)
            w = end - x if end - x - w < 12 else w
            top = shape([(x + 2, y - 5), (x + w - 1, y - 5), (x + w, y), (x, y)], False)
            side = shape([(x, y), (x + w - 1, y), (x + w - 2, y + 9), (x + 1, y + 9)], False)
            k = r.choice([-0.4, 0, 0.4])
            s.lay(side, "stone", 0.2 + k + 0.5 * (noise2(H, W, 3, 9, 35) > 0.3), (0, 0.1, 1))
            s.lay(top, "stone", 0.7 + k, (0, 1, 0.25))
            s.tone[side & (YY == y + 8)] -= 1.4
            s.tone[side & (XX >= x + w - 2)] -= 1.5
            x += w
        s.dull[(XX >= a) & (XX < b) & (YY >= y + 9) & (YY < y + 14)] = 2.4
    for a, b in ((196, 204), (458, 466)):  # the merlons' reveals, in shade
        s.dull[(XX >= a) & (XX < b) & (YY < SILL) & (YY > TOP)] = 0


def draw_floor(s):
    rows = [FLOOR, 264, 276, 293, 316, 345, 385]
    r = np.random.default_rng(40)
    tone, joint = np.zeros((H, W)), np.zeros((H, W), bool)
    wob = 1.0 * noise2(H, W, 3, 19, 41)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        row = (YY + wob >= a) & (YY + wob < b)
        px = 210 / np.maximum(1, YY - 100)
        u = (XX - 300) * px + 1.0 * noise2(H, W, 9, 40, 42 + k)
        edge = -640.0 + r.uniform(0, 60)
        while edge < 640:
            wide = r.uniform(50, 110)
            m = row & (u >= edge) & (u < edge + wide)
            tone[m] = r.choice([-0.5, -0.2, 0, 0.2, 0.4])
            side = m & ((u < edge + 1.2 * px) | (YY + wob < a + 1.2))
            joint |= side
            tone[m & ~side & (YY + wob < a + 2.4)] += 0.5
            tone[m & ~side & (YY + wob > b - 1.2)] -= 0.5
            edge += wide
    wear = 0.7 * noise2(H, W, 5, 27, 50) + 0.45 * noise2(H, W, 2.4, 9, 51)
    tone += np.where(np.abs(wear) > 0.42, np.sign(wear) * 0.45, 0)
    tone[joint] = -1.6
    m = YY >= FLOOR
    s.lay(m, "stone", tone - 0.5, (0, 0.8, 0.5))
    s.dull[m] = np.maximum(s.dull, np.clip((FLOOR + 12 - YY) / 6, 0, 2.2))[m]


def spear(s, foot, head, seed=0):
    s.z = 14
    (ax, ay), (bx, by) = foot, head
    d = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / d, (by - ay) / d
    s.limb([(ax, ay, 2.0), (bx, by, 1.8)], "hide", 0.1 + seed * 0.3, cast=(5, 3, 1.0))
    s.limb([(bx - ux * 2, by - uy * 2, 2.4), (bx + ux * 6, by + uy * 6, 2.0)], "pewter", -0.5)
    p = lambda a, b: (bx + ux * a - uy * b, by + uy * a + ux * b)  # noqa: E731
    m = s.part([p(5, -1), p(11, -4), p(27, 0), p(11, 4), p(5, 1)], "pewter", 0.6, 3, smooth=False, cast=(4, 2, 0.8))
    s.stroke([p(7, 0), p(25, 0)], -1.1, m)


# ---------------------------------------------------------------- the soldiers


def boots(s, x, y, q, name="leather", tone=0.0):
    s.part([(x - 8 * q, y - 14), (x + 5 * q, y - 14), (x + 7 * q, y - 5), (x + 17 * q, y - 1), (x + 18 * q, y + 4), (x - 7 * q, y + 4), (x - 9 * q, y - 4)], name, tone, 6, [([(x - 6 * q, y - 9), (x + 6 * q, y - 8)], 1.6, -2.4)], cast=(5, 4, 1.4, 2))
    s.stroke([(x - 7 * q, y + 3), (x + 17 * q, y + 3)], -1.6)


def fist(s, x, y, skin, way, tone=0.4, size=1.0):
    """Fingers closed round something that lies across them."""
    a = math.radians(way)
    ux, uy = math.cos(a), math.sin(a)
    s.part([(x - 7 * ux * size - 5 * uy, y - 7 * uy * size + 5 * ux), (x - 7 * ux * size + 5 * uy, y - 7 * uy * size - 5 * ux), (x + 2 * ux + 6 * uy, y + 2 * uy - 6 * ux), (x + 2 * ux - 6 * uy, y + 2 * uy + 6 * ux)], skin, tone - 0.2, 5, cast=(1, 2, 1.0))
    for i in range(4):
        o = (i - 1.5) * 3.1 * size
        bx, by = x - uy * o, y + ux * o
        s.limb([(bx - ux, by - uy, 1.9 * size), (bx + 5.5 * ux * size, by + 5.5 * uy * size, 1.7 * size)], skin, tone + 0.3 - 0.4 * (i % 2), rim=1.0, cast=(0, 1, 0.7))


def tousle(s, f, name, tone, seed, ends=9, back=True):
    """Short hair in tufts from the crown."""
    n = f.size
    r = np.random.default_rng(seed)
    crown = (0.16, -0.05)
    s.part(f([(-0.36, 0.25), (-0.39, 0.1), (-0.24, -0.06), (0.06, -0.10), (0.36, 0.0), (0.52, 0.26), (0.48, 0.6), (0.38, 0.66), (0.36, 0.38), (0.25, 0.22), (0.02, 0.13), (-0.18, 0.13), (-0.28, 0.17)]), name, tone, n * 0.14, tex=0.8, seed=seed, cast=(0, 2, 0.6))
    for i in range(ends):
        u = -0.36 + i * 0.09 + r.uniform(-0.02, 0.02)
        v = 0.17 + 1.0 * max(0, u - 0.05) ** 1.3 + r.uniform(0.0, 0.08)
        s.limb([(*q, w * n / 46) for q, w in zip(f([crown, ((u + crown[0]) / 2 - 0.05, 0.2 * max(0, u)), (u, v - 0.06), (u - 0.03, v)]), (1.6, 3.0, 2.3, 0.7))], name, tone + float(r.choice([-0.4, 0.1, 0.6])), rim=0.9)
    T.ear(s, f, SKIN[0], False, 0.31)


SKIN = ["fair"]


def lookout(s, k):
    """She has the watch, and leans on it. Seen from behind."""
    s.z = 16
    # All her weight is on the right leg; the other only touches the stones.
    boots(s, 293, 277, 1, tone=-0.6)
    boots(s, 256, 272, -1, tone=-0.7)
    s.limb([(292, 200, 13), (292, 266, 9)], "ash", -1.2)
    s.limb([(266, 200, 13), (258, 260, 8.5)], "ash", -1.2)
    f = Head(284, 66, 33, 20, 6, True)
    s.limb([(283, 78, 9), (283, 96, 11)], "tan", -0.9)
    s.part(f([(-0.3, 0.06), (0.0, -0.1), (0.3, 0.02), (0.44, 0.3), (0.4, 0.66), (0.22, 0.9), (-0.12, 0.92), (-0.34, 0.66), (-0.42, 0.34)]), "dark", 0.3, 9, tex=0.5, seed=60)
    m = s.mat == NAMES["dark"]
    K.strands(s, m, [f([(0.0, -0.06), (u, 0.3), (u * 0.5, 0.8)]) for u in (-0.32, -0.2, -0.06, 0.1, 0.24, 0.34)], (-1.0, 0.8), 61)
    # The cloak, and its edge that the wind keeps lifting.
    a = 2 * math.pi * k / 6
    lift, w2 = 7 * math.sin(a), 5 * math.sin(a - 1.3)
    edge = [(318, 108), (322 + 0.2 * w2, 140), (331 + 0.7 * w2, 172 - 0.3 * lift), (343 + 1.1 * w2, 200 - 0.8 * lift), (352 + 1.2 * w2, 222 - lift), (336 + 0.6 * w2, 232 - 0.5 * w2), (330, 250), (323, 266), (323, 266)]
    body = [(268, 94), (284, 90), (300, 95), (313, 102), *edge, (306, 263), (291, 268), (276, 262), (260, 263), (240, 257), (240, 257), (243, 226), (252, 190), (250, 150), (245, 122), (249, 105), (257, 98)]
    folds = [([(262, 108), (266, 170), (252, 252)], 4, -5), ([(300, 112), (288, 186), (272, 258)], 4, 4.5), ([(308, 108), (307, 180), (312 + 0.4 * w2, 254)], 4, -5), ([(314, 120), (324 + 0.6 * w2, 170), (340 + w2, 214 - 0.8 * lift)], 3.4, -4.6), ([(252, 112), (257, 184), (244, 250)], 3, 4), ([(258, 196), (284, 208), (314, 190)], 4, 3.4), ([(256, 124), (258, 146)], 3, -3)]
    m = s.part(body, "cloak", 0.0, 13, folds, cast=(5, 4, 1.3, 3), tex=0.5, seed=62)
    s.stroke(T.spline([(246, 250), (282, 257), (316, 258)], 8), -0.9, m)
    # Hood down on her back.
    s.part([(254, 100), (268, 92), (283, 96), (300, 91), (314, 100), (304, 118), (284, 128), (264, 118)], "cloak", 0.5, 9, [([(262, 104), (284, 118), (306, 104)], 2.6, -4.4)], cast=(0, 4, 1.2))
    K_patch(s, [(292, 196), (308, 194), (310, 212), (294, 214)], "ash", m)
    T.plait(s, 283, 84, 0.5, 6.4, 7, "dark", 5.4, 0.7, "wine")


def K_patch(s, pts, name, on, thread="linen"):
    m = shape(pts, False) & on
    s.mat[m] = NAMES[name]
    s.tone[m & ~move(m, -1, 0)] -= 1.0
    line = T.trace([*pts, pts[0]])
    for i, (x, y) in enumerate(line):
        if i % 4 < 1 and on[y, x]:
            T.dot(s, x, y, thread, 0.0, True)


def pair(s, k):
    """He would like to move his arm, and will not, because she is asleep."""
    b = -k
    s.z = 26
    # Her body first, turned a little to him; then his; then one cloak over both.
    SKIN[0] = "fair"
    s.part([(404, 214 + b), (420, 207 + b), (442, 214 + b), (454, 240), (458, 300), (400, 304), (396, 240)], "slate", -0.2, 13, [([(438, 220), (446, 290)], 3, 4), ([(420, 216), (424, 290)], 3, -3.6)], cast=(6, 4, 1.4, 3))
    s.part([(336, 214 + b), (352, 203 + b), (384, 202 + b), (402, 212 + b), (410, 240), (408, 302), (328, 302), (328, 240)], "ash", 0.1, 15, [([(350, 214), (346, 280)], 3, -4), ([(392, 214), (398, 280)], 3, 4)], cast=(6, 4, 1.4, 3))
    for x in (352, 362, 372, 382):  # quilting
        s.stroke([(x, 212 + b), (x - 1, 244)], -0.9)
    s.limb([(368, 184 + b, 9), (369, 204 + b, 11)], "ruddy", -0.7)
    s.part([(348, 208 + b), (358, 199 + b), (369, 206 + b), (384, 198 + b), (393, 207 + b), (384, 217 + b), (368, 220 + b), (354, 216 + b)], "dusk", 0.2, 5, [([(354, 208 + b), (369, 212 + b), (388, 207 + b)], 1.7, -2.6)], cast=(0, 3, 1.0))
    f = Head(362, 176 + b, 34, 24, -5, jaw=1.06)
    s.part(f([(0.0, 0.0), (0.34, 0.0), (0.53, 0.26), (0.5, 0.62), (0.36, 0.72), (0.2, 0.4)]), "silver", -0.8, 6, tex=1.0, seed=63, cast=(3, 3, 1.0))
    SKIN[0] = "ruddy"
    big_face(s, f, "ruddy", 0.45, -0.4, 0.9, "calm", "slate", "ash", 1.5, 0.004, 1.0, 0.8, 1.1, pinch=0.4)
    beard = s.part(f([(-0.36, 0.68), (-0.28, 0.74), (-0.22, 0.86), (-0.1, 0.89), (0.02, 0.86), (0.08, 0.74), (0.2, 0.68), (0.34, 0.54), (0.4, 0.66), (0.32, 0.9), (0.12, 1.08), (-0.1, 1.1), (-0.28, 1.0), (-0.36, 0.86)]), "silver", -0.2, 5, cast=(0, 2, 0.9))
    K.strands(s, beard, [f([(u, 0.86), (u * 0.7 - 0.04, 1.04)]) for u in (-0.28, -0.18, -0.06, 0.06, 0.18, 0.28)], (-1.0, 0.7), 64)
    s.part(f([(-0.3, 0.77), (-0.2, 0.71), (-0.02, 0.70), (0.09, 0.77), (-0.1, 0.765)]), "silver", 0.5, 2)
    tousle(s, f, "silver", -0.3, 65)
    # Her head on his shoulder.
    g = Head(404, 192 + b, 33, 30, -27, jaw=0.95)
    s.part(g([(-0.1, -0.08), (0.3, -0.06), (0.56, 0.2), (0.6, 0.7), (0.5, 1.12), (0.3, 1.1), (0.2, 0.6)]), "chestnut", -0.5, 7, cast=(4, 4, 1.2))
    SKIN[0] = "fair"
    big_face(s, g, "fair", 0.0, 0, 0, "calm", "umber", "chestnut", 1.0, 0.004, 0.7)
    # Plainly grown at any size: the fold from nose to mouth, the hollow under the cheekbone, the tired line below the eye.
    skin = s.mat == NAMES["fair"]
    hollow = shape(g.on([(0.24, 0.70), (0.33, 0.62), (0.44, 0.54), (0.44, 0.74), (0.34, 0.88), (0.25, 0.84)], 0.22), True) & skin
    s.tone[hollow] -= 0.75
    line = np.zeros((H, W))
    for pts, by in (([(0.075, 0.655), (0.125, 0.70), (0.15, 0.76), (0.15, 0.82)], -1.7), ([(0.10, 0.55), (0.18, 0.565), (0.26, 0.545)], -1.2)):
        for x, y in {(round(a), round(b)) for a, b in T.trace(T.spline(g.on(pts, 0.27), 5))}:
            for d in (0, 1):  # two pixels wide, or the cleaning of the light takes it away again
                line[y, x + d] = by
    s.tone += np.where(skin | (s.mat == NAMES["ruddy"]), line, 0)
    m = s.part(g([(-0.38, 0.3), (-0.42, 0.1), (-0.24, -0.08), (0.08, -0.13), (0.4, -0.02), (0.57, 0.26), (0.6, 0.66), (0.52, 1.02), (0.42, 0.96), (0.42, 0.6), (0.34, 0.36), (0.2, 0.2), (0.0, 0.11), (-0.2, 0.13), (-0.32, 0.22)]), "chestnut", 0.4, 6, cast=(0, 2, 0.7))
    K.strands(s, m, [g([(-0.1, -0.03), (0.2 + d, 0.06 - d * 0.4), (0.4 + d, 0.4), (0.46 + d, 0.9)]) for d in (0, 0.06, 0.12)], (-1.0, 0.8), 66)
    s.limb([(*p, r) for p, r in zip(g([(-0.1, 0.05), (-0.24, 0.24), (-0.27, 0.42)]), (1.4, 1.5, 0.6))], "chestnut", 0.7)
    for q in ([(0.33, 0.30), (0.40, 0.46), (0.43, 0.70)], [(0.40, 0.28), (0.47, 0.50), (0.49, 0.86)], [(0.38, 0.62), (0.44, 0.82), (0.45, 0.98)]):
        s.ink(T.spline(g(q), 5), "silver", -2.1)
    # The cloak they share, and what sticks out of it.
    s.z = 36
    boots(s, 322, 322, -1, tone=0.1)
    boots(s, 350, 330, -1, tone=0.3)
    boots(s, 414, 326, 1, tone=0.0)
    cover = [(330, 236 + b), (352, 230 + b), (380, 236 + b), (408, 228 + b), (436, 232 + b), (456, 244), (462, 286), (458, 316), (458, 316), (441, 312), (425, 321), (411, 315), (396, 325), (382, 318), (364, 329), (349, 321), (331, 325), (314, 314), (314, 314), (319, 264)]
    folds = [([(352, 238), (338, 280), (328, 316)], 5, 6), ([(372, 244), (362, 290), (358, 322)], 4, -5.5), ([(396, 240), (394, 290), (384, 320)], 5, 6), ([(422, 238), (424, 290), (416, 316)], 4, -5.5), ([(446, 246), (448, 300)], 4, 5), ([(336, 244), (376, 254), (410, 240), (448, 246)], 3, -4)]
    m = s.part(cover, "dusk", 0.0, 13, folds, cast=(5, 5, 1.4, 3), tex=0.5, seed=67)
    s.stroke(T.spline([(332, 240 + b), (352, 234 + b), (380, 240 + b), (408, 232 + b), (436, 236 + b), (454, 247)], 6), 0.9, m)
    K_patch(s, [(368, 272), (386, 270), (388, 290), (370, 292)], "ash", m)
    # His hand holds its edge up at her chin.
    s.limb([(372, 246 + b, 6), (384, 238 + b, 5)], "ash", 0.3)
    fist(s, 392, 235 + b, "ruddy", -8, 0.3, 0.85)


def young(s, k):
    """A grown man, bone tired; his arms lie across his knees and nothing holds his head up but habit."""
    b = -k
    s.z = 22
    SKIN[0] = "olive"
    s.part([(182, 214 + b), (200, 201 + b), (240, 200 + b), (258, 213 + b), (268, 256), (270, 306), (174, 306), (174, 256)], "cloak", -0.5, 16, [([(192, 216), (184, 300)], 3, 4), ([(250, 216), (260, 300)], 3, -4), ([(206, 212), (204, 236)], 3, -3), ([(236, 212), (240, 236)], 3, 3)], cast=(6, 4, 1.4, 3))
    boots(s, 202, 313, 1, tone=-0.1)
    boots(s, 242, 317, 1, tone=0.1)
    s.limb([(206, 246, 14), (201, 304, 9.5)], "umber", -0.1, [([(194, 262), (216, 257)], 2, -3), ([(193, 286), (210, 288)], 1.8, -2.4)], cast=(3, 3, 1.1))
    s.limb([(242, 248, 14), (242, 308, 9.5)], "umber", 0.2, [([(232, 264), (254, 260)], 2, -3), ([(234, 290), (251, 291)], 1.8, -2.4)], cast=(3, 3, 1.1))
    s.limb([(222, 190 + b, 10), (221, 206 + b, 13)], "olive", -0.7)
    s.part([(198, 208 + b), (208, 198 + b), (221, 206 + b), (236, 197 + b), (247, 207 + b), (237, 217 + b), (221, 221 + b), (206, 216 + b)], "ash", 0.2, 5, [([(204, 207 + b), (221, 213 + b), (242, 206 + b)], 1.7, -2.6)], cast=(0, 3, 1.0))
    f = Head(225, 182 + b, 34, 26, 8, True, wide=0.88, jaw=1.12)
    s.part(f([(0.0, 0.0), (0.32, 0.0), (0.48, 0.24), (0.46, 0.58), (0.34, 0.7), (0.2, 0.4)]), "crow", -0.5, 6, tex=1.0, seed=68, cast=(3, 3, 1.0))
    big_face(s, f, "olive", 0.4, -0.4, 0.7, "calm", "umber", "crow", 1.45, 0.0, 0.8, 0.8, 1.15, pinch=0.5)
    beard = s.part(f([(-0.33, 0.68), (-0.26, 0.755), (-0.2, 0.87), (-0.08, 0.89), (0.02, 0.87), (0.09, 0.76), (0.2, 0.72), (0.31, 0.52), (0.36, 0.64), (0.33, 0.86), (0.13, 1.03), (-0.1, 1.05), (-0.27, 0.98), (-0.33, 0.84)]), "crow", 0.1, 4, tex=1.2, seed=79, cast=(0, 1, 0.8))
    s.tone[beard & (noise2(H, W, 1.6, 2, 83) > 0.5)] += 1.2
    s.part(f([(-0.26, 0.775), (-0.18, 0.725), (-0.02, 0.715), (0.08, 0.775), (-0.09, 0.765)]), "crow", 0.3, 2)
    tousle(s, f, "crow", 0.3, 69)
    # Upper arms from the shoulder, forearms crossed on the knees, one hand hanging.
    s.limb([(256, 220 + b, 12), (264, 242 + b, 10.5), (222, 249 + b, 8.5)], "ash", 0.2, [([(252, 234), (272, 244)], 2, -3.2), ([(240, 238), (244, 256)], 1.8, -2.8)], cast=(1, 5, 1.3, 2))
    s.limb([(186, 220 + b, 12), (179, 243 + b, 10.5), (230, 243 + b, 8)], "ash", 0.5, [([(171, 234), (190, 246)], 2, -3.2), ([(202, 234), (208, 252)], 1.8, -2.8)], cast=(1, 5, 1.3, 2))
    s.limb([(229, 243 + b, 6), (238, 246 + b, 5.6)], "olive", 0.0, cast=(0, 2, 0.9))
    for i in range(4):
        s.limb([(238 + i * 1.6 - 2, 244 + b + i, 2.2), (244 + i * 0.4 - 2, 251 + b + i * 0.8, 2.0), (243 - i * 1.4, 257 + b - i * 0.4, 1.6)], "olive", 0.5 - 0.4 * (i % 2), rim=0.9, cast=(0, 1, 0.7))


def old_guard(s):
    """She stands because her knees like it better. Arms under the cloak."""
    s.z = 12
    SKIN[0] = "deep"
    boots(s, 590, 284, -1, tone=-0.7)
    f = Head(604, 72, 33, 34, 3)
    body = [(576, 108), (590, 96), (622, 96), (642, 106), (652, 160), (654, 280), (572, 282), (574, 220), (570, 160)]
    m = s.part(body, "ash", -0.2, 17, [([(590, 112), (584, 200), (580, 276)], 4, -5), ([(612, 150), (606, 276)], 4, 4.6), ([(626, 112), (632, 276)], 4, -5), ([(578, 152), (606, 160), (640, 146)], 4, 5), ([(580, 166), (606, 172), (640, 160)], 3, -4)], cast=(5, 4, 1.3, 3), tex=0.5, seed=70)
    s.stroke([(598, 170), (594, 280)], -1.6, m)
    s.limb([(605, 84, 9), (606, 100, 11)], "deep", -0.8)
    s.part([(582, 104), (592, 94), (606, 102), (624, 92), (636, 102), (626, 114), (606, 119), (590, 114)], "dusk", 0.3, 6, [([(590, 104), (606, 110), (628, 102)], 2, -3)], cast=(0, 3, 1.1))
    big_face(s, f, "deep", 0.8, -0.6, 0.0, "calm", "umber", "silver", 1.1, 0.0, 1.0, 0.9)
    cap = s.part(f([(-0.42, 0.24), (-0.38, 0.04), (-0.14, -0.13), (0.2, -0.13), (0.46, 0.04), (0.54, 0.3), (0.52, 0.72), (0.4, 0.74), (0.38, 0.36), (0.2, 0.22), (-0.1, 0.2), (-0.28, 0.22)]), "silver", -0.5, 6, tex=1.2, seed=71, cast=(0, 2, 0.8))
    K.strands(s, cap, [f([(0.1, -0.1), (0.36, 0.1), (0.46, 0.6)]), f([(0.0, -0.1), (-0.3, 0.1)])], (-0.9, 0.8), 72)
    T.ear(s, f, "deep", False, 0.3)


def mender(s, k):
    """The strap has been mended before; it will do again."""
    s.z = 60
    SKIN[0] = "pale"
    # A crate to sit on.
    for i in range(3):
        T.timber(s, [(44, 292 + i * 21), (122, 292 + i * 21), (122, 311 + i * 21), (44, 311 + i * 21)], 80 + i, 50, 2, "x", cast=(5, 3, 1.1) if i == 0 else None)
    s.tone[(s.pos[:, :, 2] == 50)] += 1.3
    s.mat[(s.pos[:, :, 2] == 50) & (s.mat == NAMES["wood"])] = NAMES["hide"]
    s.z = 60
    # Cloak pushed back off the arms.
    s.part([(58, 204), (76, 194), (100, 198), (104, 260), (100, 312), (90, 347), (90, 347), (72, 344), (56, 351), (42, 346), (26, 352), (26, 352), (26, 300), (40, 240)], "cloak", -0.3, 16, [([(66, 210), (50, 280), (40, 340)], 4, 5), ([(82, 206), (72, 280), (64, 342)], 4, -5), ([(94, 230), (88, 330)], 4, 5)], cast=(6, 5, 1.4, 3), tex=0.5, seed=73)
    boots(s, 172, 352, 1, tone=0.1)
    s.limb([(96, 294, 17), (160, 288, 14), (168, 342, 9.5)], "umber", -0.3, [([(148, 278), (172, 296)], 2.4, -4), ([(158, 312), (176, 316)], 2, -3)], cast=(4, 6, 1.4, 2))
    body = [(74, 206), (92, 196), (120, 198), (136, 210), (142, 240), (136, 276), (138, 303), (138, 303), (120, 306), (100, 303), (72, 308), (72, 308), (70, 262)]
    m = s.part(body, "slate", 0.1, 16, [([(118, 206), (122, 290)], 3, 4), ([(92, 206), (88, 290)], 3, -4)], cast=(5, 4, 1.3, 2), tex=0.5, seed=74)
    for x in (98, 108, 118, 128):
        s.stroke([(x, 212), (x + 1, 268)], -0.9, m)
    belt = s.part([(72, 270), (136, 268), (134, 278), (72, 281)], "leather", 0, 4, smooth=False, cast=(0, 2, 1.0))
    s.stroke([(74, 279), (133, 276)], -0.8, belt)
    f = Head(130, 170, 38, 34, 17, True)
    s.limb([(116, 184, 10), (108, 204, 13)], "pale", -0.7)
    s.part([(86, 204), (96, 194), (110, 202), (126, 198), (134, 208), (122, 219), (106, 220), (92, 214)], "cloak", 0.4, 6, [([(92, 204), (108, 211), (130, 207)], 2, -3)], cast=(0, 3, 1.1))
    s.part(f([(0.0, 0.0), (0.34, -0.04), (0.56, 0.22), (0.56, 0.62), (0.36, 0.8), (0.2, 0.4)]), "ginger", -0.6, 7, cast=(-3, 4, 1.1))
    big_face(s, f, "pale", 0.3, -0.5, 0.9, "calm", "moss", "ginger", 1.0, 0.0, 0.35, pinch=-0.3)
    top = s.part(f([(-0.37, 0.27), (-0.4, 0.08), (-0.22, -0.09), (0.1, -0.13), (0.4, -0.02), (0.56, 0.24), (0.56, 0.58), (0.44, 0.66), (0.36, 0.4), (0.2, 0.2), (0.0, 0.1), (-0.2, 0.12), (-0.3, 0.2)]), "ginger", 0.2, 6, cast=(0, 2, 0.7))
    K.strands(s, top, [f([(-0.14, -0.02), (0.14 + d, 0.03 - d * 0.5), (0.38 + d * 0.6, 0.26), (0.48 + d * 0.5, 0.56)]) for d in (0, 0.06, 0.12, 0.18)], (-1.0, 0.8), 75)
    T.ear(s, f, "pale", False, 0.31)
    # Plait, forward over the shoulder.
    px, py = f([(0.5, 0.66)])[0]
    T.plait(s, px + 2, py + 5, 0.8, 7, 6, "ginger", 5.2, 0.3, "wine")
    # The strap over her knee, both ends hanging, a buckle on one.
    s.z = 74
    strap = [(140, 336, 3.4), (142, 300, 3.6), (150, 274, 3.8), (164, 268, 3.8), (180, 276, 3.6), (187, 300, 3.4), (186, 328, 3.2)]
    m = s.limb(strap, "leather", 0.7, cast=(3, 3, 1.2))
    s.stroke([p[:2] for p in strap], -0.9, m)
    s.part([(179, 326), (193, 326), (193, 341), (179, 341)], "pewter", 0.6, 2, smooth=False, cast=(2, 2, 1.0))
    s.part([(183, 330), (189, 330), (189, 337), (183, 337)], "umber", -2, 2, smooth=False)
    # Hands: one holds it down, one draws the thread.
    up = (0, 9, 16)[k]
    s.limb([(82, 216, 13), (90, 252, 11.5), (134, 266, 8.5)], "slate", 0.4, [([(80, 246), (100, 254)], 2.4, -4), ([(108, 252), (112, 268)], 2, -3)], cast=(3, 6, 1.4, 2))
    s.limb([(132, 266, 7), (138, 266, 6.4)], "linen", 0.2)
    fist(s, 147, 268, "pale", 12, 0.3)
    s.limb([(130, 216, 11.5), (152, 244 - up * 0.3, 10), (164, 247 - up * 0.8, 7.5)], "slate", 0.6, [([(144, 234), (160, 244)], 2, -3.4)], cast=(3, 6, 1.3, 2))
    s.limb([(164, 247 - up * 0.8, 6.4), (168, 248 - up * 0.9, 5.8)], "linen", 0.3)
    hx, hy = 173, 251 - up
    s.part([(hx - 6, hy - 5), (hx + 2, hy - 6), (hx + 7, hy - 1), (hx + 5, hy + 5), (hx - 3, hy + 6), (hx - 7, hy + 2)], "pale", 0.4, 5, cast=(1, 2, 1.0))
    for i in range(3):
        s.limb([(hx + 2 - i, hy + i * 2.6 - 1, 1.8), (hx + 7 - i * 2, hy + 5 + i * 1.6, 1.5)], "pale", 0.7 - 0.4 * (i % 2), rim=0.9)
    s.ink([(hx + 5, hy + 7), (163, 268)], "linen", 1.0)


def with_bowl(s):
    """The first warm thing today."""
    s.z = 60
    SKIN[0] = "brown"
    # An upturned barrel to sit on.
    s.part([(552, 296), (612, 296), (618, 326), (612, 362), (552, 362), (546, 326)], "hide", -0.9, 18, smooth=False, cast=(-6, 4, 1.4, 3))
    for y in (308, 344):
        s.limb([(548, y, 2.6), (582, y + 3, 2.6), (616, y, 2.6)], "iron", 0.6)
    s.part([(590, 204), (612, 212), (628, 250), (640, 320), (644, 362), (596, 362), (588, 290)], "cloak", -0.4, 14, [([(604, 220), (616, 300), (620, 356)], 4, -5), ([(620, 250), (632, 350)], 4, 5)], cast=(5, 4, 1.3, 2), tex=0.5, seed=76)
    boots(s, 500, 353, -1, tone=0.1)
    boots(s, 524, 358, -1, tone=0.3)
    s.limb([(576, 292, 17), (512, 288, 14), (504, 342, 9.5)], "leather", -0.5, [([(500, 278), (524, 296)], 2.4, -4), ([(496, 314), (514, 318)], 2, -3)], cast=(-3, 6, 1.4, 2))
    s.limb([(580, 300, 17), (532, 296, 14), (528, 348, 9.5)], "leather", -0.2, [([(520, 288), (544, 304)], 2.4, -4), ([(520, 320), (538, 322)], 2, -3)], cast=(-3, 6, 1.4, 2))
    body = [(536, 212), (552, 200), (584, 200), (604, 210), (610, 250), (610, 303), (610, 303), (590, 307), (568, 303), (541, 308), (541, 308), (536, 262), (532, 236)]
    m = s.part(body, "dusk", 0.1, 17, [([(556, 210), (552, 290)], 3, 4), ([(588, 210), (594, 290)], 3, -4)], cast=(5, 4, 1.3, 2), tex=0.5, seed=77)
    for x in (550, 561, 572):
        s.stroke([(x, 214), (x + 1, 270)], -0.9, m)
    belt = s.part([(543, 268), (607, 266), (607, 276), (544, 279)], "leather", 0.1, 4, smooth=False, cast=(0, 2, 1.0))
    s.stroke([(545, 277), (606, 274)], -0.8, belt)
    s.limb([(558, 190, 11), (563, 208, 14)], "brown", -0.7)
    f = Head(548, 180, 39, 30, -12, jaw=1.05)
    s.part(f([(0.0, 0.0), (0.34, 0.0), (0.54, 0.26), (0.52, 0.62), (0.36, 0.76), (0.2, 0.4)]), "crow", -0.4, 7, tex=1.2, seed=78, cast=(4, 4, 1.1))
    big_face(s, f, "brown", 0.35, -0.4, 0.9, "smile", "umber", "crow", 1.3, 0.008, 0.6, 1.0, 1.15)
    beard = s.part(f([(-0.36, 0.7), (-0.28, 0.76), (-0.22, 0.88), (-0.1, 0.9), (0.02, 0.88), (0.09, 0.76), (0.2, 0.7), (0.34, 0.52), (0.4, 0.66), (0.33, 0.88), (0.14, 1.04), (-0.1, 1.07), (-0.28, 0.99), (-0.35, 0.86)]), "crow", 0.3, 5, tex=1.2, seed=79, cast=(0, 2, 0.9))
    s.tone[beard & (noise2(H, W, 1.6, 2, 80) > 0.45)] += 1.6
    s.part(f([(-0.3, 0.78), (-0.2, 0.715), (-0.02, 0.705), (0.1, 0.78), (-0.1, 0.765)]), "crow", 0.5, 2)
    tousle(s, f, "crow", 0.3, 81)
    s.part([(536, 210), (546, 199), (562, 208), (584, 198), (600, 208), (590, 222), (566, 227), (546, 221)], "ash", 0.4, 7, [([(546, 209), (564, 217), (592, 209)], 2.2, -3.4)], cast=(0, 3, 1.2))
    # Arms, and the bowl in both hands.
    s.z = 78
    s.limb([(540, 222, 11), (520, 250, 9.5), (506, 246, 7.5)], "dusk", 0.2, [([(512, 240), (528, 252)], 2.2, -3.6)], cast=(1, 5, 1.3, 2))
    bx, by = 497, 240
    s.part([(bx - 19, by - 6), (bx + 19, by - 6), (bx + 16, by + 5), (bx + 7, by + 12), (bx - 7, by + 12), (bx - 16, by + 5)], "wood", 0.4, 9, smooth=False, cast=(3, 6, 1.4, 2))
    s.lay(np.hypot((XX - bx) / 19.5, (YY - by + 6) / 5) <= 1, "wood", 1.2, (0, 0.7, 0.6))
    s.lay(np.hypot((XX - bx) / 16.5, (YY - by + 6) / 3.6) <= 1, "crust", 0.0 + 0.8 * (noise2(H, W, 2, 4, 82) > 0.2), (0, 0.9, 0.4))
    s.limb([(604, 222, 13), (606, 260, 11.5), (530, 258, 8.5)], "dusk", 0.5, [([(594, 252), (616, 262)], 2.4, -4), ([(564, 250), (568, 268)], 2, -3)], cast=(0, 6, 1.4, 2))
    s.limb([(530, 257, 7), (524, 254, 6.4)], "linen", 0.2)
    for q, x0 in ((-1, bx + 16), (1, bx - 15)):
        for i in range(4):
            s.limb([(x0 - q * 0, by - 1 + i * 3.4, 2.3), (x0 + q * (9 - i * 1.2), by + 1.5 + i * 3.2, 1.9)], "brown", 0.7 - 0.4 * (i % 2), rim=1.0, cast=(0, 1, 0.8))
    s.limb([(bx + 24, by + 9, 6), (bx + 17, by + 3, 5)], "brown", 0.3)
    s.limb([(bx + 18, by - 2, 2.4), (bx + 11, by - 7, 1.9)], "brown", 0.9, rim=0.8)


def things(s):
    """What seven people put down when they sit."""
    spear(s, (470, 274), (448, 38))
    spear(s, (480, 278), (468, 60), 1)
    spear(s, (166, 268), (178, 44))
    spear(s, (558, 270), (576, 30))
    s.z = 20
    # An iron cap and a pail by the wall, a plain round shield face to the stones.
    s.part([(468, 296), (470, 282), (480, 273), (493, 272), (503, 280), (506, 296)], "pewter", -0.3, 11, smooth=True, cast=(4, 4, 1.3, 2))
    s.limb([(465, 296, 2), (486, 299, 2), (508, 296, 2)], "pewter", 0.2)
    s.stroke([(487, 273), (487, 295)], 0.9)


def shade(s, pic):
    """Light from a gray sky, over the wall and from the left."""
    n = s.nrm
    d = np.array([-0.42, 0.72, 0.55])
    d = d / np.linalg.norm(d)
    lit = np.clip((n @ d + 0.35) / 1.35, 0, 1)
    rim = np.clip(n[:, :, 1] - 0.55, 0, 1) * 1.4
    total = (0.15 + 0.47 * lit + 0.18 * rim) * (1 - 0.24 * s.dull)
    skin = np.isin(s.mat, [NAMES[q] for q in T.SKINS])
    dark = np.isin(s.mat, [NAMES["deep"], NAMES["brown"]])
    level = 6.3 * np.power(np.maximum(total, 0), 0.68) + s.tone * 0.92 + 0.5 * skin + 0.5 * dark
    stone = s.mat == NAMES["stone"]
    level = level - 0.7 * stone
    hue = 0.55 + 1.15 * lit + 0.5 * skin
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), EVERY, 2)
    hue = clean(np.clip(np.floor(hue), 0, 2).astype(int), EVERY, 2)
    out = np.array(T.RAMPS)[s.mat, hue, idx]
    # The evening takes the colour down and lays a little blue in the shade.
    lum = out @ np.array([0.3, 0.59, 0.11])
    cool = np.stack([lum * 0.93, lum * 0.97, lum * 1.12 + 3], 2)
    keep = np.where(skin, 0.95, np.where(stone, 0.42, 0.68))[:, :, None]
    out = out * keep + cool * (1 - keep)
    own = s.own < 0
    out[own] = pic[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def scene(pose=None):
    p = {**REST, **(pose or {})}
    s = Close(0)
    T.LEAN[0] = None
    s.own[:] = -1  # nothing here yet but the far country
    draw_wall(s)
    draw_floor(s)
    things(s)
    old_guard(s)
    lookout(s, p["cloak"])
    young(s, p["young"])
    pair(s, p["pair"])
    mender(s, p["mender"])
    with_bowl(s)
    return s


def steam(pic, k):
    """Three thin threads off the bowl, of eight cells."""
    out = pic.astype(float)
    ph = 2 * math.pi * k / 8
    for x0, a, size in ((490, 0.0, 1.0), (499, 2.2, 1.25), (505, 4.1, 0.8)):
        up = np.clip(233 - YY, 0, 60).astype(float)
        mid = x0 + 3.4 * np.sin(up / 6.5 - ph + a) * np.clip(up / 14, 0.1, 1) + up * 0.12
        wide = 1.1 + up * 0.055
        far_ = 34 * size + 5 * math.sin(ph + a)
        m = (np.abs(XX - mid) < wide) & (up > 1) & (up < far_)
        thick = np.where(up < far_ * 0.45, 0.34, 0.18)
        out = np.where(m[:, :, None], out * (1 - thick[:, :, None]) + np.array(rgb("d9d6d2")) * thick[:, :, None], out)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def main():
    draft = "--draft" in sys.argv
    names = [f"the-war-wall{q}" for q in (".png", "-smoke.png", "-cloak.png", "-breath.png", "-steam.png", ".json")]
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    s = scene()
    rest = steam(shade(s, far(0)), 0)
    if draft:
        Image.fromarray(rest).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    pic = shade(s, far(0))
    Image.fromarray(rest).save(OUT / "the-war-wall.png")
    # Smoke only moves where the sky is free; whoever stands before it hides it.
    sky = s.own < 0
    base = far(0)
    x, y, m, row = K.cells([np.clip(np.round(far(k)), 0, 255).astype(np.uint8) for k in range(8)], only=sky)
    info = {
        "picture": "the-war-wall.png", "size": [W, H],
        "note": "Paste each cell at its place; column 0 is the picture at rest. No strip shares a pixel with another, so each keeps its own time.",
        "layers": ["smoke", "cloak", "breath", "steam"],
        "smoke": {"file": "the-war-wall-smoke.png", "cell": T.sheet([row], OUT / "the-war-wall-smoke.png"), "at": [x, y], "frames": 8, "fps": 4, "order": list(range(8)), "note": "loops"},
    }
    del base
    taken = m.copy()
    waves = [pic] + [shade(scene({"cloak": k}), far(0)) for k in range(1, 6)]
    # Where the cloak uncovers sky the smoke would show through at its first cell only; those
    # pixels belong to the cloak and lie over the smoke.
    x, y, m, row = K.cells(waves)
    info["cloak"] = {"file": "the-war-wall-cloak.png", "cell": T.sheet([row], OUT / "the-war-wall-cloak.png"), "at": [x, y], "frames": 6, "fps": 6, "order": list(range(6)), "note": "loops; a pause of half a second at 0 now and then"}
    assert not (m & taken).any(), "cloak meets smoke"
    taken |= m
    rows, places = [], []
    # Her hand passes before the man who breathes: those pixels are hers, or his would show as holes in it.
    hers = K.cells([pic] + [shade(scene({"mender": k}), far(0)) for k in (1, 2)], only=~taken)[2]
    for who, poses, fps, note in (
        ("pair", [1], 0, "slow breath: 0 for 1.6 s, 1 for 1.6 s"),
        ("young", [1], 0, "slow breath: 0 for 1.4 s, 1 for 1.4 s, begun half a second later"),
        ("mender", [1, 2], 5, "draws the thread once: 0, then 1 2 2 2 1 0, at about 1.5 s"),
    ):
        x, y, m, row = K.cells([pic] + [shade(scene({who: k}), far(0)) for k in poses], only=~taken & ~hers if who != "mender" else ~taken)
        taken |= m
        rows.append(row)
        places.append({"row": len(rows) - 1, "who": who, "x": x, "y": y, "frames": len(row), "fps": fps, "note": note})
        print(who, x, y, flush=True)
    info["breath"] = {"file": "the-war-wall-breath.png", "cell": T.sheet(rows, OUT / "the-war-wall-breath.png"), "places": places}
    x, y, m, row = K.cells([steam(pic, k) for k in range(8)])
    assert not (m & taken).any(), "steam meets another strip"
    info["steam"] = {"file": "the-war-wall-steam.png", "cell": T.sheet([row], OUT / "the-war-wall-steam.png"), "at": [x, y], "frames": 8, "fps": 6, "order": list(range(8)), "note": "loops"}
    K.save_json("the-war-wall.json", info)


if __name__ == "__main__":
    main()
