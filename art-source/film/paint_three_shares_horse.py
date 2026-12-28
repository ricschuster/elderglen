"""Paint the third picture of shot `three-shares` (note 151): the horse kept saddled every night.

Writes art/film/three-shares-horse.png (640x360, the plains without the walkers),
three-shares-horse-walk.png (twelve cells of the horse and the one who leads it), -fire.png,
-grass.png, -still.png (all of it at rest, for looking at) and three-shares-horse.json, which
says where each cell goes. Refuses to overwrite them unless given --force; --draft PATH paints
the still alone.

Every pixel is a material and a tone on its ramp (evenglade_tools.py), moved along it by the
sky before sunrise, the glow in the east (right) and one small fire. The legs are reckoned,
not guessed: a hoof on the ground goes back eight pixels a cell, as far as the horse goes on.
"""

import json
import math
import sys

import evenglade_tools as T
import numpy as np
import paint_evenglade as E
from evenglade_tools import EVERY, NAMES, OUT, H, W, XX, YY, Frame, Scene, clean, move, noise2, rgb, shape, sheet, smoothstep, spline, vnoise
from PIL import Image

BACK = 172  # the horizon
G = 322  # the row the hooves stand on
STEP, CELLS = 8, 12
CX = 300  # where the middle of the horse stands on the painting canvas
T.material("bay", [rgb(c) for c in "1c1118 37201f 5a3024 7f452b a35d34 c17a42 d99a58 ebbd7c f8dfae".split()], 0.14)
T.material("points", [rgb(c) for c in "120f17 1d171f 2b2129 3b2d31 4f3d3d 68524c 88705f ab9178 cdb798".split()], 0.2)
T.material("red", [rgb(c) for c in "240f19 471823 6f2129 97302f b84438 cf6246 e08a5c eeb381 f9dcae".split()], 0.12)
T.material("dry", [rgb(c) for c in "17171f 2a2a2a 434034 615a3e 857a4c a99c5e c9bc79 e2d69a f5edc4".split()], 0.2)
RAMPS = E.dusk_ramps()
SKY = [rgb(c) for c in "141d3f 1c2b52 294067 3c587a 587386 7f8f8e aea494 d5b08c efbd84 fbd59a".split()]
FIRE = (168, 252)


# ---------------------------------------------------------------- the plains


def draw_sky(s):
    v = np.interp(YY, [0, 60, 110, 145, 172], [0.4, 2.0, 3.9, 5.8, 7.2])
    v = v + 2.4 * np.exp(-(((XX - 520) / 210.0) ** 2) - ((172 - YY) / 62.0) ** 2) - 1.0 * (1 - XX / W)
    v = v + 0.35 * noise2(H, W, 9, 90, 601)
    # Long thin clouds, dark above and lit from under toward the east.
    c = noise2(H, W, 5, 95, 602) + 0.5 * noise2(H, W, 2.4, 34, 603)
    cloud = (c > 0.62) & (YY > 28) & (YY < 150)
    v = v - 0.9 * cloud + 1.9 * (cloud & ~move(cloud, -1, 0)) * (XX / W)
    k = clean(np.clip(np.floor(v), 0, 9).astype(int), EVERY, 2)
    s.fix[:] = np.array(SKY, float)[k]
    r = np.random.default_rng(604)
    for _ in range(60):
        x, y = int(r.integers(0, 520)), int(120 * r.random() ** 1.6)
        if k[y, x] < 3:
            s.fix[y, x] = np.array(SKY, float)[min(9, k[y, x] + int(r.integers(2, 5)))]
    # Far hills, each fold a little nearer.
    for i, (y, amp, wide, col) in enumerate(((160, 9, 90, "6d8088"), (166, 6, 60, "4f6a78"), (171, 4, 44, "3c5765"))):
        top = y - amp * vnoise(XX / wide, 0 * XX + 3 * i, 605 + i) - 1.4 * vnoise(XX / 14, 0 * XX + 3 * i, 608 + i)
        m = YY > top
        s.fix[m] = rgb(col)
        glow = m & (YY < top + 1.2) & (XX > 330)
        s.fix[glow] = np.array(rgb(col)) * 0.6 + np.array(rgb("f0b987")) * 0.4


def draw_ground(s):
    top = 172 + 1.5 * vnoise(XX / 50, 0 * XX, 610)
    m = YY >= top
    z = np.maximum(YY - 160, 5)
    u, v = (XX - 320) / z, 520.0 / z
    n1, n2, n3 = vnoise(v * 1.7, u * 1.5 + 20, 611), vnoise(v * 5, u * 5 + 20, 612), vnoise(v * 13, u * 26 + 20, 613)
    n4 = vnoise(YY / 3.0, XX / 3.2, 614)
    tone = 0.45 * n1 + 0.5 * n2 + 0.45 * n3
    tone = np.where(np.abs(tone) > 0.3, np.sign(tone) * 0.55, 0) + 0.4 * (n4 > 0.5) - 0.4 * (n4 < -0.55)
    nrm = np.dstack([0.35 * n1 + 0.2 * n2, 0 * u + 1, 0 * u + 0.2])
    s.lay(m, "turf", tone - 0.2, nrm, np.dstack([XX, 0 * XX, YY - BACK]).astype(float))
    dry = m & (0.9 * n1 + 0.7 * n2 + 0.3 * n3 > 0.1)
    s.mat[dry] = NAMES["dry"]
    # The road, two old ruts, comes in on the right and goes off into the glow.
    road = np.full((H, W), 9.0)
    for x, y, a in spline([(520, 372, 74), (560, 322, 52), (600, 280, 34), (604, 246, 21), (578, 218, 12), (562, 198, 6.5), (566, 184, 3.2), (574, 175, 1.6)], 14):
        road = np.minimum(road, np.hypot((XX - x) / a, (YY - y) / (a * 0.42)))
    worn = m & (road + 0.14 * n2 + 0.12 * n3 < 0.94)
    s.lay(worn, "earth", 0.5 + tone * 0.6, nrm, np.dstack([XX, 0 * XX, YY - BACK]).astype(float))
    s.tone[worn & ~move(worn, 1, 0)] -= 1.0
    s.tone[worn & (np.abs(road - 0.5) < 0.1)] -= 0.8  # the ruts
    s.fog[m] = np.interp(YY[m], [172, 182, 204, 236], [0.7, 0.46, 0.2, 0.0])
    # Grass: strokes that grow toward us, bent by the wind from the left.
    r = np.random.default_rng(615)
    for _ in range(2600):
        x, y = int(r.integers(0, W)), int(180 + 180 * r.random() ** 0.75)
        if y >= H or s.mat[y, x] == NAMES["earth"] or noise2(H, W, 9, 40, 616)[y, x] < -0.35:
            continue
        s.haze = float(s.fog[y, x])
        h = 1 + (y - 176) / 26 * r.uniform(0.6, 1.3)
        name = "dry" if s.mat[y, x] == NAMES["dry"] else "turf"
        for j in range(int(h)):
            T._spot(s, x + int(j * j * 0.05 + j * 0.25), y - j, name, -0.5 + 1.3 * j / max(1, h))
    s.haze = 0


def tent(s, x, foot, w, h, seed, tone=0.0, haze=0.0, name="wool", door=0):
    """A round felt tent: a low wall, a domed roof, a smoke hole and ropes laid over."""
    s.who, s.ground, s.haze, s.lift = 0, foot, haze, 0
    E.foot_shade(s, x + 3, foot + 1, w * 1.12, w * 0.13, 1.3)
    wall = [(x - w, foot - h * 0.5), (x + w, foot - h * 0.5), (x + w * 0.97, foot), (x + w * 0.5, foot + w * 0.09), (x - w * 0.5, foot + w * 0.09), (x - w * 0.97, foot)]
    s.part(wall, name, tone - 0.1, w * 0.8, smooth=False, flat=0.9, tex=0.5, seed=seed)
    n = max(3, int(w / 7))
    for i in range(1, n):  # felt hangs in shallow folds
        a = x + w * math.sin(-1.4 + 2.8 * i / n)
        s.stroke([(a, foot - h * 0.45), (a + (i % 3 - 1), foot + w * 0.05)], -0.8)
    roof = [(x - w * 1.08, foot - h * 0.47), (x - w * 0.72, foot - h * 0.76), (x - w * 0.24, foot - h * 0.98), (x + w * 0.2, foot - h), (x + w * 0.7, foot - h * 0.78), (x + w * 1.08, foot - h * 0.47), (x + w * 0.5, foot - h * 0.42), (x - w * 0.5, foot - h * 0.42)]
    m = s.part([(a, b) for a, b, _ in spline([(*p, 1) for p in roof[:6]], 6)] + roof[6:], name, tone + 0.3, w * 0.7, smooth=False, flat=0.6, tex=0.6, seed=seed + 1, cast=(0, max(1, int(h * 0.06)), 1.0, 1.2))
    for q in (-0.75, -0.3, 0.2, 0.66):
        line = [(x + w * 0.1 * q, foot - h * 0.97), (x + w * 0.75 * q, foot - h * 0.74), (x + w * 1.08 * q, foot - h * 0.44)]
        s.stroke(line, -1.3, m)
        if w > 24:
            s.stroke([(a - 1, b) for a, b in line], 0.8, m)
    s.part([(x - w * 0.17, foot - h * 0.95), (x + w * 0.15, foot - h * 0.97), (x + w * 0.12, foot - h * 1.07), (x - w * 0.13, foot - h * 1.05)], "umber", tone - 0.3, 3, smooth=False)
    if w > 20:  # a band worked in red along the eaves
        for a in range(int(x - w * 0.96), int(x + w * 0.96)):
            b = foot - h * 0.45 + 2 + w * 0.05 * (1 - ((a - x) / w) ** 2)
            for d in range(2 if w > 34 else 1):
                yy = int(b + d)
                if 0 <= a < W:
                    s.mat[yy, a] = NAMES["red"]
                    s.tone[yy, a] += 0.4 - 0.7 * d - 0.6 * ((a // 3) % 2)
    if door:
        a = x + door * w * 0.42
        d = w * 0.2
        s.part([(a - d, foot - h * 0.4), (a + d, foot - h * 0.4), (a + d, foot + w * 0.08), (a - d, foot + w * 0.08)], "red", tone - 0.5, 4, [([(a, foot - h * 0.38), (a + 1, foot)], 1.4, -2)], smooth=False)
    s.haze = 0


HERD = [  # small horses as they stand far off: grazing, looking, half behind another
    ["..............", "........##....", "........###...", ".########.##..", "##########....", "#.########....", "..##....##....", "..#.#...#.#...", "..#.#...#.#..."],
    ["..............", "..............", ".########.....", "###########...", "#.#######.##..", "..##...##..##.", "..#.#..#.#..##", "..#.#..#.#..#.", ".............."],
    ["......##......", ".....###......", "...##.##......", "......#######.", "......########", "......#######.", ".....##....##.", ".....#.#..#.#.", ".....#.#..#.#."],
]


def draw_herd(s):
    r = np.random.default_rng(620)
    spots = [(338, 190, 0), (352, 193, 1), (371, 189, 1), (383, 195, 2), (404, 191, 0), (318, 197, 1), (430, 196, 1), (447, 192, 2), (292, 191, 1), (360, 199, 0), (416, 200, 1), (478, 190, 1)]
    for x, y, k in sorted(spots, key=lambda q: q[1]):
        rows = HERD[k]
        base = [rgb("2e3c48"), rgb("3b3f48"), rgb("4a4a4c"), rgb("31343f")][int(r.integers(0, 4))]
        for j, line in enumerate(rows):
            for i, c in enumerate(line):
                if c == "#":
                    up = j == 0 or rows[j - 1][i] != "#"
                    s.fix[y - 8 + j, x + i] = np.array(base) * (1.0 if not up else 0.55) + (np.array(rgb("d8a583")) * 0.45 if up else 0)
        s.fix[y + 1, x + 2 : x + 11] = s.fix[y + 1, x + 2 : x + 11] * 0 + np.array(rgb("33473f"))


def sitter(s):
    """Somebody by the fire who has seen this every night, and never the horse led out."""
    s.who, s.ground, s.lift, s.haze = 3, 256, 0, 0
    x, y = 134, 256
    E.foot_shade(s, x, y, 15, 3, 1.2)
    s.part([(x - 10, y), (x - 9, y - 14), (x - 4, y - 24), (x + 3, y - 24), (x + 8, y - 14), (x + 14, y - 7), (x + 15, y + 1), (x, y + 2)], "teal", 0.0, 8, [([(x + 1, y - 20), (x - 1, y)], 1.6, -2.4)], cast=(-4, 1, 1.0))
    s.limb([(x + 3, y - 18, 3), (x + 9, y - 10, 2.4), (x + 14, y - 10, 1.8)], "teal", 0.4)
    s.limb([(x + 15, y - 10, 1.4), (x + 16, y - 10, 1.4)], "tan", 0.5)
    s.part([(x - 3, y - 26), (x - 3, y - 32), (x + 1, y - 35), (x + 5, y - 32), (x + 5.5, y - 28), (x + 3, y - 24), (x, y - 24)], "tan", 0.3, 3)
    s.part([(x - 4, y - 25), (x - 5, y - 32), (x - 1, y - 37), (x + 4, y - 36), (x + 6, y - 32), (x + 1, y - 31), (x, y - 25)], "umber", 0.3, 3)
    s.tone[y - 29, x + 4] -= 2.2


def draw_camp(s):
    tent(s, 528, 192, 10, 12, 631, haze=0.42)
    tent(s, 250, 200, 15, 18, 632, haze=0.36, name="hide")
    tent(s, 214, 211, 22, 25, 633, haze=0.2, door=1)
    tent(s, 494, 214, 20, 22, 634, haze=0.16, name="hide", door=-1)
    tent(s, 62, 246, 62, 68, 635, door=1)
    # Poles for airing saddle cloths, empty now; a pile of packs.
    s.who, s.ground = 0, 262
    x, y = FIRE
    E.foot_shade(s, x, y + 2, 14, 3, 0.8)
    s.part([(x - 48 + 146, 258), (x + 104, 250), (x + 114, 249), (x + 120, 258), (x + 112, 262), (x + 100, 262)], "hide", 0.2, 6, cast=(3, 1, 1.0))
    s.limb([(x + 100, 255, 0.9), (x + 119, 254, 0.9)], "leather", 0.8)
    sitter(s)
    s.who = 0
    for a in np.linspace(0.2, 6.1, 9):  # stones round the fire
        s.part([(x + 13 * math.cos(a) + dx, y + 3.6 * math.sin(a) + dy) for dx, dy in ((-3, 0), (-1, -2.4), (2, -2.2), (3, 0.6), (0, 1.6))], "stone", 0.2, 2.4)
    for a, b in (((-8, 1), (7, -3)), ((-6, -3), (9, 1)), ((-2, 2), (2, -5))):
        s.limb([(x + a[0], y + a[1], 1.5), (x + b[0], y + b[1], 1.2)], "umber", -0.4)


TONGUES = [
    [(-5, 2.6, 8, -1.5), (1, 3.6, 16, 2.0), (6, 2.2, 7, 1.0)],
    [(-4, 3.0, 11, 1.0), (2, 3.4, 13, -2.0), (6, 2.4, 9, -1.0)],
    [(-6, 2.2, 7, 1.0), (0, 3.8, 15, -2.0), (5, 2.8, 11, 2.0)],
    [(-4, 2.8, 9, -2.0), (1, 3.2, 18, 1.0), (7, 2.0, 6, 0.5)],
]


def flames(pic, k):
    out = pic.copy()
    x, y = FIRE
    for grow_, col in ((1.35, "c8542a"), (1.0, "f09a3e"), (0.62, "ffd77c"), (0.3, "fff6cf")):
        for a, half, tall, lean in TONGUES[k]:
            t = (y - 1 - YY) / (tall * (0.55 + 0.45 * grow_))
            mid = x + a + lean * np.clip(t, 0, 1) ** 2 * 2
            wide = half * grow_ * np.sin(np.pi * np.clip(0.18 + 0.82 * t, 0, 1)) ** 0.8
            m = (t >= 0) & (t < 1) & (np.abs(XX - mid) <= wide)
            out[m] = rgb(col)
    r = np.random.default_rng(640 + k)
    for _ in range(3):
        sx, sy = x + int(r.integers(-6, 9)), y - int(r.integers(17, 30))
        out[sy, sx] = rgb("f5a950")
    return out


def front_grass(s, k):
    """The tall grass we look through, dark along the bottom; the wind goes over it."""
    s.who, s.ground, s.haze = 5, 366, 0
    r = np.random.default_rng(650)
    for _ in range(330):
        x = float(r.uniform(-10, W + 10))
        clump = 0.5 + 0.5 * math.sin(x / 31.0) * math.sin(x / 73.0 + 1)
        if x > 470 and r.random() < 0.7:
            continue
        y0, h = 362 + r.uniform(0, 6), r.uniform(9, 17) + 17 * clump * r.random()
        bend = r.uniform(1, 7) + 2.4 * math.sin(k * math.pi / 2 - x / 60.0)
        tone, name = r.uniform(-2.2, -0.6), "dry" if r.random() < 0.55 else "turf"
        for j in range(int(h)):
            t = j / h
            T._spot(s, x + bend * t * t, y0 - j, name, tone + 1.3 * t * t)
        if h > 24:  # a seed head
            for j in range(4):
                T._spot(s, x + bend + (j % 2), y0 - h - j + 1, "dry", tone + 1.8)


# ---------------------------------------------------------------- the walk


def at(x, y, *r):
    """From the horse's own measure (middle of the barrel, up from the ground) to the canvas."""
    return (CX + x, G - y, *r)


def places(pts):
    return [at(*p) for p in pts]


def knee(a, b, la, lb, way):
    """Where two bones of these lengths meet between a and b, bent toward way (1 is forward)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = min(math.hypot(dx, dy), la + lb - 0.05)
    q = (la * la - lb * lb + d * d) / (2 * d)
    h = math.sqrt(max(0, la * la - q * q))
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    return (a[0] + ux * q - uy * h * way, a[1] + uy * q + ux * h * way)


def hoof_at(j, lift, first=30, last=7):
    """Hoof along and up, and how far through the swing it is (None while it stands)."""
    j %= CELLS
    if j <= last:
        return first - STEP * j, 0.0, None, j / last
    p = (j - last) / (CELLS - last)
    a = first - STEP * last
    q = p * p * (3 - 2 * p) * 0.75 + p * 0.25
    return a + (first - a) * q, lift * math.sin(math.pi * p) ** 0.9, p, 1.0


def pastern(p, st, reach=10.5):
    """From the hoof back up to the fetlock."""
    if p is None:
        a = 34 - 12 * smoothstep(0.75, 1.0, st)
    else:
        a = np.interp(p, [0, 0.25, 0.6, 1], [5, -46, -12, 36])
    a = math.radians(float(a))
    return -reach * math.sin(a), reach * math.cos(a), math.degrees(a)


def hoof(s, x, y, ang, tone):
    """A hoof as a short boot-shaped wedge; level on the ground, tipped in the air."""
    c, n = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = [(-4.5, 0), (5.5, 0), (3, 6), (-3.2, 6)]
    s.part([at(x + a * c + b * n, y - a * n + b * c) for a, b in pts], "points", tone + 0.5, 3, smooth=False, rim=0.6)


def muscle(s, pts, tone, folds):
    """A mass that lies on the body and turns with it, not a plate laid over it."""
    old, was = s.nrm.copy(), (s.own == 1) & (s.mat == NAMES["bay"])
    m = s.part(pts, "bay", tone, 20, folds, flat=0.42, rim=0.0)
    deep = np.clip(T.depth_in(m, 9) / 9, 0, 1)[:, :, None]
    k = m & was
    mix = old * (1 - 0.6 * deep) + s.nrm * 0.6 * deep
    s.nrm[k] = (mix / np.linalg.norm(mix, axis=2, keepdims=True))[k]


def foreleg(s, j, near, bob):
    tone = 0.1 if near else -1.4
    hx, hy, p, st = hoof_at(j, 11)
    x0 = 37 if near else 42
    fx, fy, ang = pastern(p, st)
    fet = (x0 + hx + fx, hy + fy + 3)
    elbow = (x0 - 2 + 0.24 * hx, 63 + bob + (0 if p is None else 2 * math.sin(math.pi * p)))
    if p is None:
        k = (elbow[0] + (fet[0] - elbow[0]) * 0.54 + 0.8, elbow[1] + (fet[1] - elbow[1]) * 0.54)
    else:
        k = knee(elbow, fet, 29.5, 26, 1)
    black = "points"
    # Cannon and pastern, black to the knee; then the forearm with its muscle.
    s.limb(places([(*k, 4.1), (k[0] + (fet[0] - k[0]) * 0.3, k[1] + (fet[1] - k[1]) * 0.3, 3.1), (k[0] + (fet[0] - k[0]) * 0.8, k[1] + (fet[1] - k[1]) * 0.8, 3.0), (*fet, 3.9)]), black, tone + 0.5)
    s.limb(places([(*fet, 3.7), (x0 + hx - 0.5, hy + 5, 3.3)]), black, tone + 0.5)
    hoof(s, x0 + hx, hy, 0 if p is None else (34 - ang) * 0.8, tone)
    s.limb(places([(elbow[0] - 1, elbow[1] + 5, 11), (elbow[0] + (k[0] - elbow[0]) * 0.35, elbow[1] + (k[1] - elbow[1]) * 0.35, 8.0), (elbow[0] + (k[0] - elbow[0]) * 0.8, elbow[1] + (k[1] - elbow[1]) * 0.8, 5.0), (*k, 4.7)]), "bay", tone, [(places([(elbow[0] + 2, elbow[1] + 4), (elbow[0] + (k[0] - elbow[0]) * 0.7 + 1, elbow[1] + (k[1] - elbow[1]) * 0.7)]), 1.6, 2.4)] if near else ())
    s.limb(places([(*k, 4.5), (k[0] + (fet[0] - k[0]) * 0.18, k[1] + (fet[1] - k[1]) * 0.18, 3.7)]), black, tone + 0.9)


def hindleg(s, j, near, bob):
    tone = 0.0 if near else -1.4
    hx, hy, p, st = hoof_at(j, 9)
    x0 = -52 if near else -46
    fx, fy, ang = pastern(p, st)
    fet = (x0 + hx + fx, hy + fy + 3)
    hip = (x0 + 11, 93 + bob)
    tilt = 0.4 * -hx / 30
    if p is not None:
        tilt += 0.62 * math.sin(math.pi * p) ** 1.2
    hock = (fet[0] + 31 * math.sin(tilt) - 1.5, fet[1] + 31 * math.cos(tilt))
    stifle = knee(hip, hock, 28, 34, 1)
    white = near
    s.limb(places([(*hock, 4.6), (hock[0] + (fet[0] - hock[0]) * 0.35, hock[1] + (fet[1] - hock[1]) * 0.35, 3.5), (hock[0] + (fet[0] - hock[0]) * 0.8, hock[1] + (fet[1] - hock[1]) * 0.8, 3.3), (*fet, 4.1)]), "points", tone + 0.5)
    s.limb(places([(*fet, 4.0), (x0 + hx - 0.5, hy + 5, 3.4)]), "linen" if white else "points", tone + (0.3 if white else 0.5))
    hoof(s, x0 + hx, hy, 0 if p is None else (34 - ang) * 0.8, tone)
    # Thigh, gaskin, and the point of the hock behind.
    s.limb(places([(*stifle, 12), (stifle[0] + (hock[0] - stifle[0]) * 0.45, stifle[1] + (hock[1] - stifle[1]) * 0.45, 8.2), (stifle[0] + (hock[0] - stifle[0]) * 0.85, stifle[1] + (hock[1] - stifle[1]) * 0.85, 5.0), (*hock, 4.9)]), "bay", tone, [(places([(stifle[0] - 3, stifle[1]), (hock[0] + 3, hock[1] + 8)]), 1.8, 2.4)] if near else ())
    s.limb(places([(hock[0] - 2.2, hock[1] + 2.5, 2.0), (hock[0] - 0.4, hock[1] - 4, 3.6)]), "points", tone + 0.8)
    return hip, stifle, hock


def horse(s, j):
    s.who, s.ground, s.lift, s.haze = 1, G, 0, 0
    T.LEAN[0] = None
    beat = math.cos(4 * math.pi * (j - 1) / CELLS)  # the head goes down twice in a stride
    bob = 0.8 * math.cos(4 * math.pi * j / CELLS)
    nod = 2.6 * beat
    # Far legs first: left hind falls first, then left fore, right hind, right fore.
    tail(s, j, bob)
    hindleg(s, j, False, bob)
    foreleg(s, j - 3, False, bob)

    def b(pts):
        return places([(x, y + bob, *r) for x, y, *r in pts])

    trunk = [(31, 119), (18, 114), (2, 111), (-16, 113), (-32, 117.5), (-46, 114), (-58, 105), (-63, 93), (-61, 80), (-50, 70), (-34, 61), (-14, 55), (6, 52), (24, 51), (38, 55), (52, 65), (60, 79), (60, 92), (50, 108)]
    s.part(b(trunk), "bay", 0.0, 26, [
        (b([(33, 114), (44, 98), (55, 82)]), 3.0, 4.5),  # the blade of the shoulder
        (b([(25, 110), (30, 90), (28, 66)]), 3.0, -4.5),
        (b([(-24, 104), (-32, 84), (-30, 68)]), 4.0, -5.0),  # the hollow of the flank
        (b([(-36, 112), (-50, 100), (-56, 84)]), 4.0, 3.0)], flat=0.75)
    # Neck and head, which nod together from the withers.
    px, py = 82 + 0.4 * nod, 143 - nod

    def n(pts):
        return places([(x + 0.4 * nod * t, y + bob * (1 - t) - nod * t, *r) for x, y, t, *r in pts])

    neck = [(25, 119, 0), (42, 130, 0.3), (59, 141, 0.65), (74, 147, 0.95), (83, 145.5, 1), (89, 136, 1), (84, 124, 1), (77, 113, 0.7), (70, 99, 0.35), (63, 84, 0.05), (50, 74, 0), (34, 86, 0)]
    s.part(n(neck), "bay", 0.1, 17, [
        (n([(80, 128, 1), (68, 108, 0.6), (54, 88, 0.1)]), 2.4, -3.0),  # the groove above the windpipe
        (n([(72, 138, 0.9), (56, 120, 0.45), (42, 102, 0.1)]), 5.0, 2.6)], flat=0.8, rim=0.8)
    head(s, px, py, j, nod)
    mane(s, n, j)
    # Tack, and then the near legs over the girth and belly.
    hip, stifle, _ = hindleg(s, j - 6, True, bob)
    thigh = [(-34, 116 + bob), (-48, 113 + bob), (-59, 104 + bob), (-63, 90 + bob), (stifle[0] - 24, stifle[1] + 8), (stifle[0] - 14, stifle[1] - 9), (stifle[0] + 2, stifle[1] - 11), (stifle[0] + 11, stifle[1] - 2), (stifle[0] + 9, stifle[1] + 12), (-24, 100 + bob)]
    muscle(s, places(thigh), 0.1, [(places([(-42, 108 + bob), (stifle[0] - 8, stifle[1] + 8), (stifle[0] - 3, stifle[1] - 6)]), 4.4, 2.6), (places([(-54, 100 + bob), (stifle[0] - 17, stifle[1] + 4)]), 3.0, -2.2)])
    foreleg(s, j - 9, True, bob)
    shoulder = [(33, 116), (46, 106), (58, 92), (60, 80), (52, 68), (42, 60), (30, 60), (26, 74), (27, 96)]
    muscle(s, b(shoulder), 0.1, [(b([(36, 112), (47, 96), (56, 82)]), 3.4, 2.4), (b([(34, 100), (40, 80), (38, 64)]), 3.4, -2.0)])
    saddle(s, b, j)
    reins(s, px, py, j, nod)


def face_frame(px, py, nod):
    a = math.radians(54 + 1.5 * nod)
    d, f = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
    return lambda u, v, *r: at(px + d[0] * u + f[0] * v, py + d[1] * u + f[1] * v, *r)


def head(s, px, py, j, nod):
    h = face_frame(px, py, nod)
    s.part([h(-1, 2.5), h(-7, 2.5), h(-14, 4.5), h(-8, 7.5), h(0, 7)], "bay", -1.2, 3, smooth=False)  # the far ear
    outline = [(-3, 4), (4, 7.6), (12, 9), (20, 8), (30, 5.8), (39, 5.4), (45, 4.6), (48.5, 1), (48, -3), (45.5, -5), (44, -8), (40, -8), (32, -6.4), (24, -9), (16, -13), (7, -13.5), (0, -9), (-4, -2)]
    m = s.part([h(*p) for p in outline], "bay", 0.8, 10, [
        ([h(12, -5), h(20, -4), h(34, -1)], 1.8, 2.8),  # the long cheek bone
        ([h(26, -4.5), h(40, -3)], 1.4, -2.0), ([h(20, -10), h(10, -11)], 1.6, 2.0)], flat=0.8, rim=0.6)
    dark = m & (np.hypot(XX - h(47, -2)[0], YY - h(47, -2)[1]) < 9.5 + 1.2 * noise2(H, W, 2, 2, 660))
    s.mat[dark], s.tone[dark] = NAMES["points"], s.tone[dark] + 1.0
    for u in np.arange(6, 34, 0.5):  # a narrow blaze down the front of the face
        x, y = h(u, 7.4 - 0.06 * max(0, u - 12))[:2]
        for k in range(2 if u < 16 else 1):
            T.dot(s, x - k, y + k * 0.6, "linen", 0.8, True)
    ex, ey = (round(v) for v in h(14.5, 4)[:2])
    for dx, dy, name, t in ((-2, 0, "points", -1), (-1, -1, "points", -1.6), (0, -1, "points", -1.6), (1, 0, "points", -1.6), (-1, 0, "points", -2.4), (0, 0, "points", -2.4), (0, 1, "points", -2), (1, 1, "points", -1.6), (-1, 1, "points", -1.0)):
        T.dot(s, ex + dx, ey + dy, name, t, True)
    T.dot(s, ex, ey, "linen", 2.6, True)
    s.stroke([h(10, 6.6), h(17, 6.2)], 0.9, m)  # brow
    x, y = (round(v) for v in h(43.5, 2)[:2])
    for dx, dy in ((0, 0), (1, 0), (0, -1), (1, 1)):
        T.dot(s, x + dx, y + dy, "points", -2.6, True)
    s.stroke([h(47.5, -3.4), h(39.5, -4.4)], -2.2, m)
    # The near ear, forward, listening.
    s.part([h(1, -1), h(-5, -1.2), h(-15, 3), h(-9, 5.6), h(0, 5)], "bay", 0.6, 3, smooth=False)
    s.stroke([h(-2, 2.4), h(-11, 3.2)], -1.7)
    # Bridle: cheek strap, brow band, nose band, bit ring.
    for line in ([h(-1, 3), h(8, -3), h(24, -5), h(38, -4.6)], [h(5, 8), h(7, 0), h(3, -9)], [h(28, 6.4), h(27, 0), h(26, -8)]):
        s.limb([(*p, 0.95) for p in line], "leather", 1.0, rim=0.5)
    s.limb([h(38 + 2 * math.cos(t), -4.4 + 2 * math.sin(t), 0.6) for t in np.linspace(0, 6.3, 9)], "pewter", 1.0, rim=0)


def mane(s, n, j):
    sway = 1.6 * math.sin(4 * math.pi * (j - 2) / CELLS)
    top = [(28, 120, 0), (43, 132, 0.3), (59, 143.5, 0.65), (74, 149.5, 0.95), (83, 147.5, 1)]
    r = np.random.default_rng(662)
    low = []
    for i, (x, y, t) in enumerate([(79, 135, 1), (73, 134, 0.95), (68, 124, 0.8), (62, 126, 0.7), (56, 115, 0.55), (50, 118, 0.45), (44, 108, 0.3), (39, 112, 0.2), (32, 109, 0.05)]):
        low.append((x + sway * (0.5 + 0.5 * (i % 2)) - 1, y - 0.4 * abs(sway), t))
    pts = n(top) + n(low)
    m = s.part(pts, "points", 0.5, 6, smooth=False, tex=0.8, seed=663, cast=(1, 2, 0.8))
    for i in range(17):  # locks
        q = i / 16
        a = n([(29 + 52 * q, 120 + 29 * q ** 0.8, q)])[0]
        ln = r.uniform(9, 17)
        s.stroke([a, (a[0] - 1.5 - sway * 0.5, a[1] + ln * 0.5), (a[0] - 1 + sway, a[1] + ln)], (-1.1, 1.0, 0.5)[i % 3], m)
    # The forelock, blown a little to one side.
    s.part(n([(79, 148, 1), (85, 148, 1), (92, 143, 1), (95 + 0.4 * sway, 137.5, 1), (90, 139.5, 1), (84, 142, 1)]), "points", 0.9, 3, smooth=False)


def tail(s, j, bob):
    sw = 3.2 * math.sin(2 * math.pi * (j + 1) / CELLS)
    line = [(-56, 106 + bob, 3.2), (-65, 100 + bob, 4.6), (-70 + 0.3 * sw, 84, 6.0), (-71 + 0.7 * sw, 64, 6.6), (-70 + 1.1 * sw, 46, 5.4), (-72 + 1.7 * sw, 32, 2.2), (-74 + 2.0 * sw, 26, 0.8)]
    q = [tuple(p) for p in spline(line, 5)]
    m = s.limb(places(q), "points", 0.2)
    for d, t in ((-3, 1.0), (-1, -1.0), (1.4, 0.8), (3.4, -1.1)):
        s.stroke([at(x + d * (0.4 + 0.6 * r / 6.6), y) for x, y, r in q[2:]], t, m)


def saddle(s, b, j):
    # The red blanket, folded double, with a worn yellow border.
    cloth = [(31, 119.5), (20, 116), (4, 113), (-14, 114.5), (-23, 117), (-25, 100), (-24, 82), (-8, 79), (10, 78), (25, 80), (28, 98)]
    m = s.part(b(cloth), "red", 0.2, 12, [(b([(-16, 112), (-17, 82)]), 2.2, 2.6), (b([(23, 112), (21, 82)]), 2.2, -2.6), (b([(-8, 100), (-10, 81)]), 1.6, -2.2)], smooth=False, flat=0.6, cast=(1, 3, 1.1))
    for d, name in ((3.4, "ochre"), (6.6, "ochre")):
        line = b([(-24.5 + d * 0.3, 100), (-23.5 + d * 0.7, 82 + d), (-8, 79 + d), (10, 78 + d), (25 - d * 0.7, 80 + d), (28 - d * 0.6, 98)])
        for x, y in T.trace(line):
            if m[y, x]:
                s.mat[y, x] = NAMES[name]
                s.tone[y, x] += 0.2 if (x // 2) % 3 else -0.9
    # A second, grey one rolled behind the saddle and tied.
    s.limb(b([(-19, 121, 5.4), (-15, 116, 5.6), (-14, 107, 5.0)]), "grey", 0.4, [(b([(-19, 123), (-13, 107)]), 1.2, 1.6)], cast=(1, 2, 0.8))
    for x, y in ((-18.5, 119), (-14, 110)):
        s.limb(b([(x - 5, y - 1, 0.8), (x + 5, y + 1.6, 0.8)]), "leather", -0.4, rim=0.3)
    # The girth, then flap, seat, pommel and cantle, polished where legs have rubbed.
    s.limb(b([(14, 84, 2.4), (17, 66, 2.2), (18, 51, 2.0)]), "leather", -0.5, cast=(1, 1, 0.8))
    s.part(b([(-6, 114), (20, 116), (22, 104), (19, 88), (8, 84), (-1, 90), (-5, 102)]), "leather", 0.3, 9, [(b([(2, 112), (4, 92)]), 2.0, -2.2)], cast=(1, 3, 1.1))
    s.part(b([(26, 116), (28, 124), (25, 128), (21, 127), (16, 119.5), (6, 116.5), (-3, 119), (-8, 126), (-12, 126), (-12, 119), (-6, 112), (8, 109), (20, 111)]), "leather", 1.0, 5, [(b([(20, 117), (6, 113.5), (-6, 116)]), 1.6, 2.2)], cast=(0, 3, 1.0))
    s.stroke(b([(24, 127), (17, 119.6), (7, 116.6), (-2, 118.6), (-8, 125)]), 1.3)
    s.part(b([(-1, 108), (9, 107), (8, 98), (0, 99)]), "hide", 0.4, 3, smooth=False)  # a patch, sewn on long ago
    s.stroke(b([(0, 107), (8, 106), (7, 99)]), -1.2)
    # Stirrup, swinging a very little.
    q = 1.4 * math.sin(2 * math.pi * j / CELLS)
    s.limb(b([(9, 108, 1.2), (10, 88, 1.2), (10 + q, 74, 1.1)]), "leather", 1.2, cast=(1, 1, 0.8))
    x = 10 + q
    s.limb(b([(x, 74, 0.9), (x - 4, 69, 0.9), (x - 5, 63, 1.0), (x + 5, 63, 1.0), (x + 4, 69, 0.9), (x, 74, 0.9)]), "iron", 1.2, rim=0.4)


HAND = (139, 76)  # where the leader's near hand holds the reins


def hand_at(j):
    return HAND[0] + 1.2 * math.sin(2 * math.pi * j / CELLS), HAND[1] + 0.8 * math.cos(4 * math.pi * j / CELLS)


def reins(s, px, py, j, nod):
    """Both reins, brought over the head and hanging slack from bit to hand."""
    h = face_frame(px, py, nod)
    bx, by = h(38, -4.4)[:2]
    hx, hy = at(*hand_at(j))
    for d, t in ((3.5, -0.4), (0, 1.0)):
        pts = [(bx + (hx - bx) * q, by + (hy - by) * q + (9 + d) * 4 * q * (1 - q), 0.75) for q in np.linspace(0, 1, 12)]
        s.limb(pts, "leather", t, rim=0.3)


# ---------------------------------------------------------------- the one who leads


LX = 164  # where she walks, in the horse's measure


def leader_leg(s, j, near):
    tone = 0.0 if near else -1.2
    j %= CELLS
    x0 = LX + (0 if near else 2)
    if j <= 6:
        fx, fy, p = 24 - STEP * j, 0.0, None
        tip = 16 if j == 0 else (0 if j < 5 else (-14 if j == 5 else -30))
    else:
        p = (j - 6) / 6
        q = p * p * (3 - 2 * p) * 0.75 + p * 0.25
        fx, fy = -24 + 48 * q, 8 * math.sin(math.pi * p) ** 0.8
        tip = float(np.interp(p, [0, 0.3, 0.7, 1], [-34, -38, 0, 18]))
    a = math.radians(tip)
    c, n = math.cos(a), math.sin(a)
    # Tipped feet turn on the heel or on the ball, whichever stays on the ground.
    pivot = (-4, 0) if tip > 0 else (6, 0)

    def ft(u, v):
        u, v = u - pivot[0], v - pivot[1]
        return at(x0 + fx + pivot[0] + u * c - v * n, fy + pivot[1] + u * n + v * c)

    ax, ay = ft(-1.5, 9)
    ankle = (ax - CX, G - ay)
    hip = (LX - 1, 66)
    k = knee(hip, ankle, 30, 29.5, 1)
    s.limb(places([(*hip, 7.6), (hip[0] + (k[0] - hip[0]) * 0.6, hip[1] + (k[1] - hip[1]) * 0.6, 6.0), (*k, 5.0)]), "umber", tone)
    s.limb(places([(*k, 5.2), (k[0] + (ankle[0] - k[0]) * 0.4 - 0.8, k[1] + (ankle[1] - k[1]) * 0.4, 5.4), (*ankle, 3.6)]), "leather", tone + 0.1, [(places([(k[0] - 1, k[1] - 4), (ankle[0], ankle[1] + 2)]), 1.4, -1.8)])
    s.limb(places([(k[0] - 5, k[1] - 3, 1.3), (k[0] + 4.4, k[1] - 3.4, 1.3)]), "hide", tone + 0.8, rim=0.4)
    s.part([ft(-6, 0), ft(9, 0), ft(9.6, 2.6), ft(5, 5.6), ft(2, 10), ft(-5, 10)], "leather", tone + 0.1, 3.4, smooth=False)
    s.stroke([ft(-5, 0.6), ft(9, 0.6)], -1.4)


def leader(s, j):
    """She walks ahead in a quilted coat the colour of the grass, and looks where they are going."""
    s.who, s.ground, s.lift = 2, G, 0
    T.LEAN[0] = None
    up = 1.0 * math.cos(4 * math.pi * (j - 3) / CELLS)
    sw = math.cos(2 * math.pi * j / CELLS)  # 1 when the near foot is ahead

    def b(pts):
        return places([(LX + x, y + up, *r) for x, y, *r in pts])

    # The far arm swings with the near leg.
    s.limb(b([(3, 103, 5.4), (4 + 9 * sw, 86, 4.6), (10 + 14 * sw, 72 + 3 * sw, 3.6)]), "moss", -1.2)
    s.limb(b([(11 + 14 * sw, 70 + 3 * sw, 2.6), (13 + 15 * sw, 66 + 3 * sw, 2.4)]), "brown", -0.6)
    leader_leg(s, j - 6, False)
    leader_leg(s, j, True)
    # The coat: to the knee, belted, split at the side, edged with fleece.
    sk = 4 * sw
    coat = [(-9, 107), (0, 111), (9, 108), (13, 98), (12, 84), (11, 76), (14, 62), (18 + sk, 45), (8 + sk * 0.6, 42), (-4, 41), (-15 + sk * 0.5, 43), (-14, 60), (-11, 76), (-12, 90)]
    s.part(b(coat), "moss", 0.1, 13, [
        (b([(-4, 74), (-8, 58), (-10 + sk * 0.5, 44)]), 2.0, 3.2), (b([(5, 74), (8, 58), (9 + sk * 0.6, 44)]), 2.0, -3.2), (b([(0, 72), (0, 56), (1, 43)]), 1.8, -2.6),
        (b([(5, 104), (3, 84)]), 2.0, 2.2), (b([(-7, 100), (-5, 80)]), 1.8, -2.0)], cast=None)
    s.limb(b([(-15 + sk * 0.5, 43, 1.7), (-4, 41, 1.8), (8 + sk * 0.6, 42, 1.8), (18 + sk, 45, 1.7)]), "wool", 0.9, rim=0.8)
    s.limb(b([(-11.5, 77, 1.9), (0, 75, 1.9), (11.5, 77, 1.9)]), "leather", 0.7, rim=0.5)
    s.part(b([(-10, 76), (-3, 75), (-3, 66), (-10, 67)]), "leather", 0.4, 3, smooth=False, cast=(1, 1, 0.8))  # a pouch at her hip
    # Neck, shawl, head in a felt cap with its flaps tied up; one long braid.
    s.limb(b([(3, 116, 3.6), (1, 108, 5)]), "brown", -0.5)
    s.part(b([(-11, 106), (-5, 111), (4, 113), (10, 109), (12, 103), (3, 100), (-8, 101)]), "ochre", 0.3, 4, [(b([(-9, 106), (2, 104), (11, 106)]), 1.2, -2.0)], cast=(0, 2, 0.9))
    hx, hy = b([(5, 121)])[0]
    f = Frame(hx, hy, 19.5, -2, True)
    E.small_face(s, f, "brown", "crow", True, eyes="open")
    s.part(f([(-0.1, 0.2), (0.2, 0.2), (0.46, 0.2), (0.48, 0.5), (0.36, 0.72), (0.2, 0.64), (0.1, 0.44)]), "crow", 0.6, 4)
    ear_ = f([(0.1, 0.44), (0.16, 0.44), (0.16, 0.58), (0.1, 0.58)])
    s.part(ear_, "brown", 0.6, 2, smooth=False)
    s.part(f([(-0.42, 0.24), (-0.4, 0.02), (-0.18, -0.2), (0.12, -0.24), (0.4, -0.06), (0.52, 0.26), (0.2, 0.24), (-0.1, 0.24)]), "wine", 0.4, 6, [(f([(0.0, -0.2), (0.06, 0.18)]), 1.1, -1.8)], cast=(0, 1, 0.8))
    s.limb([(*p, 1.8) for p in f([(-0.42, 0.24), (-0.05, 0.22), (0.25, 0.22), (0.53, 0.27)])], "wool", 0.8, rim=0.7)
    bw = 1.2 * math.sin(2 * math.pi * (j - 1) / CELLS)
    x, y = b([(-6, 112)])[0]
    T.plait(s, x, y, -0.35 + 0.18 * bw, 4.0, 7, "crow", 3.0, 0.7, "red")
    # The near arm goes back to the reins, elbow a little bent.
    hx, hy = hand_at(j)
    s.limb([*b([(-3, 102, 6.0)]), at(LX - 13, 88 + up, 5.2), at(hx + 5, hy + 2, 3.8)], "moss", 0.5, [(places([(LX - 14, 93), (LX - 10, 84)]), 1.4, -2.2)], cast=(1, 3, 1.0))
    s.limb([at(hx + 5.6, hy + 2.6, 3.7), at(hx + 4.4, hy + 1.8, 3.7)], "wool", 0.7)
    s.limb([at(hx + 2, hy + 0.8, 2.7), at(hx, hy, 2.8)], "brown", 0.5)
    for k in range(3):
        s.stroke([at(hx - 2, hy + 1.6 - 1.6 * k), at(hx + 1.4, hy + 1.8 - 1.6 * k)], -1.0)
    s.limb([at(hx, hy - 2, 0.8), at(hx + 1, hy - 9, 0.8), at(hx - 1, hy - 15, 0.8)], "leather", 0.8, rim=0.3)  # the spare end


# ---------------------------------------------------------------- light


def shade(s, walkers=False):
    n, p = s.nrm, s.pos
    sky = 0.16 + 0.15 * np.clip(n[:, :, 1], 0, 1) + 0.07 * np.clip(n[:, :, 2], 0, 1) + (0.02 if walkers else 0)
    east = np.array((0.9, 0.36, -0.12 if walkers else -0.3))
    east /= np.linalg.norm(east)
    dawn = 0.62 * np.clip((n * east).sum(2) + 0.06, 0, 1) * (1 - 0.65 * s.sunless)
    fire = np.zeros((H, W))
    if not walkers:
        dawn = dawn * (0.55 + 0.45 * XX / W)
        far = np.hypot(XX - FIRE[0], (YY - FIRE[1]) * 1.7)
        fire = 0.85 * T.toward(p, (FIRE[0], 9, FIRE[1] - BACK + 1), 30, 0.35, n) * (1 - 0.7 * s.sunless) * smoothstep(170, 40, far)
        sky = sky * np.interp(YY, [172, 300, 345, 360], [1.05, 1.0, 0.85, 0.7])
    total = (sky + dawn + fire) * (1 - 0.28 * s.dull)
    skin = 0.8 * np.isin(s.mat, [NAMES[k] for k in T.SKINS])
    level = skin + 7.9 * np.power(np.maximum(total, 0), 0.64) - 0.35 + s.tone - 0.9 * np.isin(s.mat, [NAMES['points'], NAMES['bay']]) + 0.1 * noise2(H, W, 5, 9, 640)
    cloth = ~np.isin(s.mat, [NAMES[k] for k in T.SKINS])
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), cloth, 1)
    warm = (dawn * 0.8 + fire * 1.2) / (total + 0.02)
    hue = clean(np.clip(np.floor(warm * 4.6 + (0.9 if walkers else 0.3) + 0.2 * noise2(H, W, 5, 8, 641)), 0, 4).astype(int), EVERY, 2)
    out = RAMPS[s.mat, hue, idx]
    f = np.floor(s.fog * 8 + 0.5 + 0.4 * noise2(H, W, 2, 30, 642) * (s.fog > 0.06))[:, :, None] / 8
    mist = np.array(rgb("5d7680")) * (1 - XX / W)[:, :, None] + np.array(rgb("a39a8e")) * (XX / W)[:, :, None]
    mist = np.floor(mist / 9) * 9
    out = out * (1 - f) + mist * f
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the whole picture


def plains():
    s = Scene(BACK)
    s.lamp, s.out = np.zeros((H, W), int), np.zeros((H, W, 3))
    draw_sky(s)
    draw_ground(s)
    draw_herd(s)
    draw_camp(s)
    return shade(s)


def walkers(j):
    """One cell of the walk on the whole canvas, clear where nothing is painted."""
    s = Scene(BACK)
    horse(s, j)
    leader(s, j)
    m = s.own > 0
    pic = np.dstack([shade(s, True), np.where(m, 255, 0).astype(np.uint8)])
    # The shade under them: see-through, thickest under each foot that stands.
    dark = np.exp(-(((XX - CX + 2) / 74.0) ** 2) - ((YY - G - 2) / 5.0) ** 2) * 0.9
    dark = np.maximum(dark, np.exp(-(((XX - CX - LX) / 26.0) ** 2) - ((YY - G - 1) / 3.6) ** 2) * 0.8)
    k = ~m & (dark + 0.16 * noise2(H, W, 1.6, 7, 670) > 0.42)
    k2 = k & (dark + 0.16 * noise2(H, W, 1.6, 7, 670) > 0.72)
    pic[k] = (*rgb("141a26"), 70)
    pic[k2] = (*rgb("141a26"), 120)
    return pic


def grass(k):
    s = Scene(BACK)
    front_grass(s, k)
    m = s.own == 5
    return np.dstack([shade(s), np.where(m, 255, 0).astype(np.uint8)])


REST = {"cell": 3, "x": 270}  # the still: this cell, with the horse's middle here


def lay(pic, cell, x, y):
    im = Image.fromarray(pic).convert("RGBA")
    big = Image.new("RGBA", im.size)
    big.paste(Image.fromarray(cell), (x, y))
    return np.array(Image.alpha_composite(im, big).convert("RGB"))


def still(plate, cell):
    pic = lay(flames(plate, 0), cell, REST["x"] - CX, 0)
    return lay(pic, grass(0), 0, 0)


def main():
    names = [f"three-shares-horse{n}" for n in (".png", "-walk.png", "-fire.png", "-grass.png", "-still.png", ".json")]
    if "--draft" in sys.argv:
        Image.fromarray(still(plains(), walkers(REST["cell"]))).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    if any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    bare = plains()
    plate = flames(bare, 0)
    Image.fromarray(plate).save(OUT / names[0])
    cells = [walkers(j) for j in range(CELLS)]
    ys, xs = np.nonzero(np.any([c[:, :, 3] > 0 for c in cells], 0))
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    size = sheet([[c[y0:y1, x0:x1] for c in cells]], OUT / names[1])
    info = {"picture": names[0], "still": names[4], "note": "The picture is the plains without the walkers; the still is everything at rest. Order: picture, fire, walk, grass. Cells abut: cell n starts at n * cell width."}
    first = 72  # so that three and a half seconds end with both still in the picture
    info["walk"] = {"file": names[1], "cell": size, "y": y0, "cells": CELLS, "order": list(range(CELLS)), "fps": 9, "step": STEP, "x": first, "rest": {"cell": REST["cell"], "x": REST["x"] - (CX - x0)},
                    "note": "The horse and its leader walk right together. For cell count c from 0: draw cell c % 12 with its left edge at x + 8 * c. The step must be 8 whole pixels a cell or the feet slide; change only fps to change the pace (9 is 72 pixels a second, so 3.5 seconds go 252 pixels). Start later in the count, or shift x, to place them. Half clear pixels under them are their shade."}
    x, y, _, f = T.cells_of([plate, *(flames(bare, k) for k in range(4))])
    size = sheet([f[1:]], OUT / names[2])
    info["fire"] = {"file": names[2], "cell": size, "x": x, "y": y, "cells": 4, "rest": 0, "fps": 7, "order": [0, 2, 1, 3], "note": "Cell 0 is the picture itself."}
    g = [grass(k) for k in range(4)]
    top = int(np.nonzero(np.any([c[:, :, 3] > 0 for c in g], 0))[0].min())
    size = sheet([[c[top:] for c in g]], OUT / names[3])
    info["grass"] = {"file": names[3], "cell": size, "x": 0, "y": top, "cells": 4, "rest": 0, "fps": 3, "order": [0, 1, 2, 3], "note": "The near grass, over the walkers; not in the picture itself. The wind goes from left to right."}
    Image.fromarray(still(bare, cells[REST["cell"]])).save(OUT / names[4])
    (OUT / names[5]).write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
