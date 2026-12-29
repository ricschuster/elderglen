"""Paint the first picture of shot `three-shares` (note 151): the elves clean out one well.

Writes art-source/film/pictures/three-shares-well.png (640x360), its strips three-shares-well-haul.png,
-scrub.png, -water.png and -drops.png, and three-shares-well.json, which says where each cell
goes. Refuses to overwrite them unless given --force; --draft PATH paints the picture alone.

Every pixel is a material and a tone on its ramp (evenglade_tools.py), then a low morning sun
that comes through the leaves in shafts moves it along the ramp. The strips are the same
painting done again with one thing changed, so they always fit.
"""

import copy
import json
import math
import sys
from functools import lru_cache

import evenglade_tools as T
import numpy as np
import paint_evenglade as E
from evenglade_tools import EVERY, NAMES, OUT, H, W, XX, YY, Frame, Scene, clean, ear, fern, hand, leaves, moss, move, noise2, rgb, shape, sheet, smoothstep, vnoise, wood
from PIL import Image

BACK = 212  # where the farthest ground meets the mist
MIST = [rgb(c) for c in "1d3a3c 2b4f4a 3e6655 587f62 789970 9cb381 c0ca93 dedca6 f4eabb".split()]
T.material("clean", [rgb(c) for c in "241f2b 3d3743 5a525a 7a7172 9a9088 b8ad9c d3c8ae ebdfbf fff6da".split()], 0.2)
WELL, RIM, HIGH = (330, 232), (70, 19), 60  # middle and half axes of the rim, height of the wall
ROPE = 372  # where the bucket's rope hangs
SCRUBBER, HAULER = 1, 2


def morning_ramps():
    """Each ramp again: green-blue in the shade of the leaves, gold where the sun gets in."""
    out = []
    skins = {NAMES[k] for k in T.SKINS}
    for i, r in enumerate(T.RAMPS):
        own = r[2]
        lum = own @ np.array([0.3, 0.59, 0.11])
        green = np.stack([lum * 0.62 + 8, lum * 0.92 + 14, lum * 0.86 + 20], 1)
        cold = np.clip(own * np.array([0.66, 0.84, 0.86]) * 0.6 + green * 0.4, 0, 255)
        if i in skins or i in (NAMES["blond"], NAMES["linen"]):
            cold = cold * 0.35 + own * np.array([0.84, 0.82, 0.84]) * 0.65
        warm = own * 0.72 + np.stack([lum * 1.35 + 8, lum * 1.06 + 4, lum * 0.56], 1) * 0.28
        steps = [cold, cold * 0.68 + own * 0.32, cold * 0.3 + own * 0.7, own * 0.5 + warm * 0.5, warm]
        out.append(np.clip(np.array(steps), 0, 255))
    return np.array(out)


def shafts(x, y):
    """How much sun comes down the slanting ways between the leaves."""
    q = x - 0.62 * y
    out = 0.0 * q
    for mid, wide, much in ((196, 58, 1.0), (108, 27, 0.9), (30, 15, 0.7), (300, 16, 0.5), (-70, 24, 0.55), (408, 24, 0.55)):
        out = np.maximum(out, much * np.exp(-(((q - mid) / wide) ** 4)))
    return out


# ---------------------------------------------------------------- the wood


def draw_deep(s):
    """The morning between the trunks: pale and gold where the sun stands in the mist."""
    v = np.interp(YY, [0, 50, 120, 180, 212, 230], [4.4, 5.2, 6.3, 7.4, 8.3, 8.0])
    v = v - 2.1 * np.clip(np.abs(XX - 236) / 260, 0, 1.7) ** 1.4
    v = v + 0.7 * noise2(H, W, 18, 54, 211) + 0.3 * noise2(H, W, 6, 22, 212)
    s.air = clean(np.clip(np.floor(v), 0, 8).astype(int), EVERY, 2)
    s.fix[:] = np.array(MIST, float)[s.air]
    r = np.random.default_rng(227)
    for row, (step, foot, wide, gap) in enumerate(((1, 214, 3, 34), (2, 218, 6, 70), (4, 226, 11, 128))):
        x = -30.0 + r.uniform(0, 30)
        while x < W + 20:
            w = wide * r.uniform(0.6, 1.4)
            lean = r.uniform(-10, 10)
            y0 = foot + r.uniform(-2, 3)
            t = np.clip((y0 - YY) / 220, 0, 1)
            mid = x + lean * t + 2.6 * vnoise(YY / 34, 0 * YY + x, 221 + row)
            half = w * (0.7 + 0.3 * (1 - t)) + w * 1.3 * np.exp(-np.maximum(0, y0 - YY) / (w * 0.8))
            half = half + 0.6 * vnoise(YY / 6, 0 * YY + x, 225)
            m = (np.abs(XX - mid) < half) & (YY < y0 + 1.5 * np.sin(XX * 0.5 + x))
            fade = np.clip(s.air - step, 0, 8)
            side = (XX - mid) < -half * 0.4
            groove = vnoise(YY / 15, (XX - mid) / 2.4 + 30, 226 + int(x) % 7) < -0.45
            fade = np.clip(fade + (side & m) * 1 - (groove & (row > 1)), 0, 8)
            s.fix[m] = np.array(MIST, float)[fade[m]]
            s.air[m] = fade[m]
            for d in (-1, 1):
                if row and r.random() < 0.75:
                    by = r.uniform(20, 104)
                    line = T.spline([(x + lean * 0.6, by, w * 0.42), (x + d * w * 3, by - 16, w * 0.26), (x + d * w * 7, by - 34, w * 0.1)])
                    for bx, byy, br in line:
                        b = np.hypot(XX - bx, YY - byy) < max(0.7, br)
                        s.fix[b] = np.array(MIST, float)[np.clip(s.air[b] - 1, 0, 8)]
            x += gap * r.uniform(0.5, 1.6)
    # Leaves far off, a pale green lace, and the shafts of sun that stand in the mist.
    lace = noise2(H, W, 5, 8, 231) + 0.7 * noise2(H, W, 13, 22, 232) - np.interp(YY, [0, 60, 128, 150], [-0.25, 0.25, 1.0, 3])
    k = lace > 0.12
    s.air[k] = np.clip(s.air[k] - 1 - (lace[k] > 0.62), 0, 8)
    ray = shafts(XX, YY) * smoothstep(222, 130, YY) * smoothstep(-20, 40, YY + 30)
    s.air = np.clip(np.floor(s.air + 1.7 * ray + 0.2 * noise2(H, W, 30, 6, 233)), 0, 8).astype(int)
    s.fix[:] = np.array(MIST, float)[s.air]


def draw_ground(s):
    """Grass and moss, worn to earth round the well, with flat stones set in it."""
    edge = 214 + 2.0 * vnoise(XX[0] / 24, 0 * XX[0] + 3, 241) + 0.8 * vnoise(XX[0] / 6, 0 * XX[0] + 9, 242)
    m = YY >= edge[None, :]
    z = np.maximum(YY - 196, 6)
    u, v = (XX - 320) / z, 420.0 / z
    n1, n2, n3 = vnoise(v * 2.7, u * 3.4 + 20, 243), vnoise(v * 7, u * 9 + 20, 244), vnoise(v * 15, u * 24 + 20, 245)
    tone = 0.7 * n1 + 0.55 * n2 + 0.4 * n3
    tone = np.where(np.abs(tone) > 0.3, np.sign(tone) * 0.55, 0) + 0.5 * (n3 > 0.55) - 0.5 * (n3 < -0.6)
    nrm = np.dstack([0.25 * n2, 0 * u + 1, 0 * u + 0.12])
    pos = np.dstack([XX, 0 * XX, YY - BACK]).astype(float)
    s.lay(m, "turf", tone, nrm, pos)
    q = np.minimum(np.hypot((XX - 344) / 158, (YY - 300) / 38), np.hypot((XX - 470) / 90, (YY - 336) / 26))
    for x, y, r in T.spline([(200, 318, 26), (130, 344, 40), (60, 372, 60)], 10):
        q = np.minimum(q, np.hypot((XX - x) / r, (YY - y) / (r * 0.36)))
    worn = m & (q + 0.2 * n2 + 0.12 * n3 < 0.95)
    s.lay(worn, "earth", 0.1 + tone * 0.8, nrm, pos)
    s.tone[worn & ~move(worn, 1, 0)] -= 1.1
    r = np.random.default_rng(247)
    for x, y, a in ((258, 298, 15), (286, 316, 18), (326, 322, 20), (366, 318, 15), (300, 334, 14), (350, 337, 17), (236, 318, 13), (232, 336, 16), (190, 330, 15), (500, 326, 15), (506, 302, 12), (488, 344, 16), (148, 350, 19)):
        d = np.hypot((XX - x) / a, (YY - y) / (a * 0.32)) + 0.16 * vnoise(YY / 2.5, XX / 6 + x, 248)
        k = m & (d < 1)
        s.lay(k, "stone", 0.2 + r.choice([-0.4, 0, 0.4]) + 0.5 * (n2 > 0.35) - 0.5 * (n2 < -0.4), (0, 1, 0.1), pos)
        s.tone[k & ~move(k, 1, 0)] += 0.8
        s.tone[k & ~move(k, -1, 0)] -= 1.7
    # Blades of grass in tufts, thicker toward us and at the edge of what is worn.
    for _ in range(620):
        x, y = int(r.integers(2, W - 3)), int(216 + 140 * r.random() ** 0.8)
        if s.mat[y, x] != NAMES["turf"] or noise2(H, W, 10, 34, 249)[y, x] < -0.1:
            continue
        for d in range(int(r.integers(2, 4))):
            h = int(r.integers(2, 3 + (y - 200) // 28))
            tilt = r.choice([-1, 0, 1])
            for j in range(h):
                T._spot(s, x + d * 2 + (tilt if j > h * 0.55 else 0), y - j, "fern" if d else "turf", 0.7 if j > h * 0.5 else -0.5)
    s.fog[m] = np.interp(YY[m], [214, 226, 246, 268], [0.74, 0.46, 0.18, 0.0])


def draw_thicket(s):
    """Low growth where the grass runs in among the trunks, so the far edge is never a line."""
    r = np.random.default_rng(251)
    for x, y, a, b in sorted(((x + r.uniform(-9, 9), 217 + r.uniform(-3, 5), r.uniform(9, 26), r.uniform(4, 13)) for x in range(-5, 650, 19)), key=lambda q: q[1]):
        if 214 < x < 262:
            b *= 0.4
        s.haze, s.ground = 0.62 - (y - 214) * 0.03, y
        n = int(a * b * 0.55)
        w, d = r.uniform(0, math.pi, n), np.sqrt(r.uniform(0, 1, n))
        px, py = x + a * d * np.cos(w), y - b * d * np.sin(w)
        leaves(s, sorted(zip(px, py, 0.9 * d * np.sin(w) - 0.3), key=lambda q: q[2]), "fern" if r.random() < 0.6 else "turf", 0.2, int(r.integers(1, 9999)))
    s.haze = 0


def draw_trees(s):
    s.ground = 236
    E.trunk(s, 142, 236, 17, 2700, lean=9, haze=0.42, roots=[[(0.5, -1.6, 0.05), (0.8, -0.6, 0.25), (1.5, 0, 0.2), (2.4, 0.15, 0.06)], [(-0.6, -1.2, 0.1), (-0.95, -0.4, 0.25), (-1.9, 0.1, 0.08)]])
    E.trunk(s, 500, 243, 22, 2720, lean=-12, haze=0.34, roots=[[(-0.5, -2, 0.05), (-0.8, -0.9, 0.25), (-1.4, -0.05, 0.22), (-2.4, 0.14, 0.06)], [(0.6, -1.2, 0.1), (0.95, -0.3, 0.25), (2, 0.1, 0.08)]])
    s.haze = 0.05
    wood(s, [(626, 116, 26), (572, 74, 16), (520, 60, 10), (470, 62, 5), (438, 74, 2)], "bark", -0.2, 2750, 34, 4, 0.9, 0.05)
    wood(s, [(20, 96, 22), (66, 58, 14), (112, 42, 8), (160, 44, 4), (186, 52, 1.5)], "bark", -0.2, 2760, 34, 4, 0.9, 0.05)
    E.trunk(s, 612, 288, 62, 2800, lean=16, roots=[
        [(-0.6, -2.2, 0.02), (-0.7, -1.3, 0.15), (-1.0, -0.5, 0.24), (-1.5, 0.02, 0.17), (-2.2, 0.16, 0.05)],
        [(-0.45, -1.3, 0.02), (-0.5, -0.5, 0.13), (-0.7, 0.1, 0.18), (-1.1, 0.42, 0.06)]])
    E.round_window(s, 588, 148, 9, 0, 2820, shut=True)
    E.trunk(s, 14, 300, 54, 2900, lean=-12, roots=[
        [(0.55, -2.4, 0.02), (0.6, -1.5, 0.15), (0.95, -0.6, 0.23), (1.4, 0.0, 0.17), (2.0, 0.12, 0.05)],
        [(0.4, -1.2, 0.02), (0.5, -0.4, 0.13), (0.7, 0.2, 0.18), (1.2, 0.44, 0.06)]])


def draw_leaves(s):
    s.ground = 288
    r = np.random.default_rng(1650)
    clumps = [(x, r.uniform(-8, 10), r.uniform(20, 34), 9, 0.2, -1.0) for x in [*range(-10, 150, 24), *range(330, 660, 26)]]
    clumps += [(x, y, z, h, 0.06, -0.1) for x, y, z, h in ((60, 40, 32, 10), (104, 30, 26, 8), (150, 46, 24, 7), (182, 56, 14, 5), (20, 58, 26, 10), (460, 66, 26, 8), (430, 80, 13, 5), (506, 50, 30, 10), (552, 60, 26, 9), (610, 40, 36, 14), (480, 22, 30, 9), (128, 8, 32, 10), (404, 6, 26, 8), (190, -2, 24, 6), (300, -4, 28, 6))]
    for cx, cy, wide, high, haze, tone in clumps:
        s.haze = haze
        n = int(wide * high * 0.62)
        a, d = r.uniform(0, 2 * math.pi, n), np.sqrt(r.uniform(0, 1, n))
        px, py = cx + wide * d * np.cos(a), cy + high * d * np.sin(a) + 0.16 * wide * (d * np.cos(a)) ** 2
        spots = sorted(zip(px, py, -1.1 * d * np.sin(a) - 0.2), key=lambda q: q[2])
        leaves(s, spots, "leaf" if r.random() < 0.4 else "fern", tone, int(r.integers(1, 9999)))
    s.haze = 0


# ---------------------------------------------------------------- the well


def ring(y, ax, ay):
    return np.hypot((XX - WELL[0]) / ax, (YY - y) / ay)


def draw_well(s):
    (cx, cy), (rx, ry) = WELL, RIM
    s.ground, s.who = cy + HIGH + ry, 0
    E.foot_shade(s, cx + 12, cy + HIGH + 4, rx * 1.22, ry * 1.25, 1.5)
    # The wall: rough stones in courses that bend round it.
    ax, ay = rx - 5, ry - 1
    low = cy + HIGH + ay * np.sqrt(np.clip(1 - ((XX - cx) / ax) ** 2, 0, 1)) + 0.8 * vnoise(XX / 5, 0 * XX, 260)
    m = (np.abs(XX - cx) <= ax) & (YY >= cy) & (YY <= low)
    round_ = np.arcsin(np.clip((XX - cx) / ax, -1, 1))
    drop = ay * np.sqrt(np.clip(1 - ((XX - cx) / ax) ** 2, 0, 1))
    up = YY - cy - drop  # rows below the rim, level all the way round
    r = np.random.default_rng(261)
    best, second = np.full((H, W), 1e9), np.full((H, W), 1e9)
    tint, kind = np.zeros((H, W)), np.zeros((H, W))
    y0 = 6.0
    for row, high in enumerate((12, 14, 13, 16, 14)):
        a = -1.7 + r.uniform(0, 0.2)
        while a < 1.7:
            wide = r.uniform(0.24, 0.46)
            du = (round_ - a - wide / 2) / (wide / 2)
            dv = (up - y0 - high / 2 - 1.2 * vnoise(round_ * 4, 0 * XX + row, 262)) / (high / 2)
            d = (np.abs(du) ** 3.2 + np.abs(dv) ** 3.2) ** (1 / 3.2)
            t = r.choice([-0.7, -0.2, 0.1, 0.5])
            near = d < best
            second = np.where(near, best, np.minimum(second, d))
            best = np.where(near, d, best)
            tint, kind = np.where(near, t, tint), np.where(near, r.random(), kind)
            a += wide
        y0 += high
    gap = best > 0.93
    h = np.where(best < 1, 1 - best**4, 0) * 2.6 + 0.5 * noise2(H, W, 3, 4, 263)
    gy, gx = np.gradient(h)
    nrm = np.dstack([np.sin(round_) - gx * 0.7, gy * 0.7 + 0.1, np.cos(round_)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    grain = noise2(H, W, 2.4, 5, 264)
    s.lay(m, "stone", tint + 0.5 * (grain > 0.45) - 0.6 * (grain < -0.5), nrm)
    s.tone[m & gap] -= 2.2
    wet = m & (np.abs(XX - 300) < 17 + 4 * vnoise(YY / 7, 0 * YY, 267)) & (up < 44 + 9 * vnoise(XX / 4, 0 * XX, 268))
    s.tone[wet] -= 0.7  # water has run down below where she scrubs
    # Moss is still thick on the side nobody has reached.
    late = smoothstep(338, 384, XX + 9 * noise2(H, W, 7, 7, 265))
    k = m & ((late + 0.5 * noise2(H, W, 5, 7, 266) + (up > 46) * 0.4) > 0.86)
    s.mat[k] = NAMES["turf"]
    s.tone[k] = s.tone[k] * 0.5 + 0.2
    s.shadow(shape([(cx - rx, cy + 8), (cx + rx, cy + 8), (cx + rx * 0.7, cy + ry + 7), (cx, cy + ry + 10), (cx - rx * 0.7, cy + ry + 7)]), 0, 5, 1.2, 1.6)
    # The dark shaft, and the ring of its far inner wall that we see over the front.
    inside = ring(cy, rx * 0.72, ry * 0.68) < 1
    lip = cy - ry * 0.68 * np.sqrt(np.clip(1 - ((XX - cx) / (rx * 0.72)) ** 2, 0, 1))
    deep = YY - lip  # how far down the inner wall this pixel looks
    s.lay(inside, "stone", 0.9 - 0.17 * deep, (0, 0.1, 1.0))
    s.dull[inside], s.sunless[inside] = 1.0, 1.0
    turn = np.arcsin(np.clip((XX - cx) / (rx * 0.72), -1, 1))
    for j, y in enumerate((6.5, 13.5, 20)):
        s.tone[inside & (np.abs(deep - y) < 0.55)] -= 1.5
        edge = np.abs((turn * 5 + 0.5 * (j % 2)) % 1 - 0.5) < 0.05
        s.tone[inside & edge & (deep > y - 7) & (deep < y)] -= 1.3
    s.mat[inside & (deep < 9) & (noise2(H, W, 3, 6, 274) > 0.25)] = NAMES["turf"]
    # The rim: long flat stones laid in a ring, worn hollow by five hundred years of rope.
    top = (ring(cy, rx, ry) < 1) & ~inside
    front = (ring(cy + 8, rx, ry) < 1) & (YY > cy) & ~(ring(cy, rx, ry) < 1)
    ang = np.arctan2((YY - cy) / ry, (XX - cx) / rx)
    ang = np.where(YY > cy, np.arctan2(1, (XX - cx) / rx / np.sqrt(np.clip(1 - ((XX - cx) / rx) ** 2, 1e-3, 1))), ang) * front + ang * ~front
    joints = [-2.9, -2.3, -1.75, -1.1, -0.45, 0.12, 0.62, 1.12, 1.6, 2.05, 2.62]
    which = np.searchsorted(joints, ang)
    tints = np.array([0.1, -0.3, 0.3, 0.0, -0.4, 0.2, -0.3, 0.1, 0.4, 0.1, 0.5, 0.1])
    worn = 0.45 * (noise2(H, W, 3, 9, 270) > 0.35) - 0.45 * (noise2(H, W, 3, 9, 271) > 0.45)
    s.lay(top, "stone", tints[which] + worn + 0.2, (0, 1, 0.12))
    out = np.dstack([(XX - cx) / rx * 0.8, 0 * XX + 0.15, np.sqrt(np.clip(1 - ((XX - cx) / rx) ** 2, 0, 1)) + 0.1])
    s.lay(front, "stone", tints[which] - 0.2 + worn, out)
    s.tone[top & ~move(top, -1, 0) & (YY > cy)] += 1.0
    s.tone[top & move(inside, -1, 0)] += 0.7
    for a in joints:
        c, d = math.cos(a), math.sin(a)
        s.stroke([(cx + c * rx * 0.73, cy + d * ry * 0.7), (cx + c * rx, cy + d * ry)], -1.9, top)
        if d > 0:
            s.stroke([(cx + c * rx, cy + d * ry), (cx + c * rx, cy + d * ry + 8)], -1.9, front)
    # Scrubbed: pale again. Not yet: green.
    done = (top | front) & (which >= 8) & (which <= 11)
    s.mat[done] = NAMES["clean"]
    k = (top | front) & ~done & (0.7 * noise2(H, W, 3.4, 7, 272) + 0.4 * noise2(H, W, 1.6, 2.4, 273) + 0.012 * (XX - cx) + 1.1 * front > 0.12)
    s.mat[k], s.tone[k] = NAMES["turf"], s.tone[k] + 0.2
    # A tongue of moss hangs from the rim on the late side.
    for x, y, n in ((388, 246, 8), (381, 249, 13), (371, 252, 7), (394, 243, 6)):
        for j in range(n):
            for d in range(-1 - (j < n / 2), 2):
                T._spot(s, x + d, y + j, "turf", 0.5 - 0.12 * j + 0.5 * (d < 0))


TROUGH = [(402, 306), (478, 303), (490, 319), (396, 323)]


def draw_trough(s, k=0):
    """The old drinking stone beside the well, filled for the first time in anybody's memory."""
    s.ground, s.who = 344, 0
    E.foot_shade(s, 446, 342, 58, 7, 1.6)
    body = shape([(392, 321), (492, 317), (489, 340), (478, 344), (408, 347), (396, 343)], False)
    g = noise2(H, W, 3, 7, 281)
    s.lay(body, "stone", 0.1 + 0.5 * (g > 0.4) - 0.6 * (g < -0.45), (-0.1, 0.1, 1.0))
    s.tone[body & ~move(body, -1, 0)] -= 1.4
    for a, b in (((430, 326), (427, 336)), ((427, 336), (431, 344)), ((468, 322), (471, 330))):
        s.stroke([a, b], -1.6, body)
    top = shape([(398, 303), (482, 300), (494, 319), (390, 323)], False)
    s.lay(top, "clean", 0.0 + 0.5 * (g > 0.3) - 0.5 * (g < -0.4), (0, 1, 0.1))
    s.tone[top & ~move(top, -1, 0)] += 0.8
    k2 = body & ((0.8 * g + (YY - 334) * 0.09 + (XX - 470) * 0.012) > 0.4)
    s.mat[k2] = NAMES["turf"]
    water = shape([(405, 306), (476, 303.5), (485, 316), (399, 319.5)], False)
    s.water = water
    s.lay(water, "clean", 0, (0, 1, 0))
    s.tone[move(water, -1, 0) & ~water] -= 0.6
    # The sky and the gold leaves lie on it, broken by rings from the last drops.
    d = np.hypot(XX - 436, (YY - 311) * 3.4)
    wave = np.sin(d / 3.1 - k * 2 * math.pi / 4) * np.exp(-d / 40) + 0.5 * vnoise(YY / 1.4, XX / 9 + 0.8 * math.sin(k * math.pi / 2), 283)
    v = 2.9 + 1.8 * wave + 1.7 * np.exp(-(((XX - 440 - (YY - 311) * 0.62) / 17) ** 2)) - 1.4 * (YY < 307.5)
    col = np.array([rgb(c) for c in "1f4a4e 2f686a 4f8f86 86b89a c9d99c fbe9a0 fffbe0".split()], float)
    s.fix[water] = col[np.clip(np.floor(v), 0, 6).astype(int)[water]]


def draw_heap(s):
    """What they have cut away: brambles, ivy and old moss, thrown up in a heap."""
    s.ground, s.who = 326, 0
    E.foot_shade(s, 118, 324, 66, 9, 1.6)
    r = np.random.default_rng(291)
    m = shape([(58, 325), (64, 310), (84, 298), (102, 285), (128, 287), (150, 301), (170, 312), (180, 325), (150, 331), (90, 332)])
    s.part(None, "turf", -1.2, 16, tex=3.0, seed=292, mask=m)

    def crest(x):
        return 326 - 40 * math.exp(-(((x - 116) / 42) ** 4))

    for _ in range(520):  # cut ivy and moss, every which way
        x = 118 + r.uniform(-60, 60)
        y = crest(x) + (330 - crest(x)) * r.random() ** 0.8
        leaves(s, [(x, y, 0)], r.choice(["fern", "turf", "turf", "leaf", "umber"]), 0.9 * (330 - y) / 40 - 0.5, int(r.integers(1, 99999)))
    for i in range(22):  # and the long arching stems of the brambles over it
        x, side = 116 + r.normal(0, 26), r.choice([-1, 1])
        y = crest(x) + r.uniform(0, 26)
        reach, high = r.uniform(20, 44) * side, r.uniform(8, 21)
        pts = [(x + reach * t, y - high * (3.0 * t - 2.5 * t * t)) for t in np.linspace(0, 1, 14)]
        pts = [(a, min(b, 332 - 0.5 * j)) for j, (a, b) in enumerate(pts)]
        s.ink([(a, b + 1) for a, b in pts], "black", -1.5)
        s.ink(pts, "rust" if i % 3 else "sap", 0.6 + 0.8 * (i % 2))
        for j in range(1, 13, 3):
            leaves(s, [(pts[j][0] - 2, pts[j][1] - 3 * (-1) ** j, 0)], "fern", 1.0, int(r.integers(1, 9999)))
    # The hook they cut with, left standing in it.
    s.limb([(166, 322, 1.7), (178, 287, 1.5)], "wood", 0.9, cast=(4, 2, 1.0))
    s.limb([(178, 287, 1.4), (181, 278, 1.5), (190, 272, 1.4), (199, 276, 0.9)], "pewter", 0.9)


def draw_plants(s):
    s.who, s.haze = 0, 0
    for x, y, size, k, t in ((214, 262, 11, 1, 0.2), (232, 258, 8, 2, 0.4), (68, 300, 15, 3, 0), (538, 300, 15, 4, 0), (556, 306, 12, 5, 0.3), (520, 286, 9, 6, 0.2), (400, 262, 8, 7, 0.2)):
        s.ground, s.haze = y, 0.12 if y < 270 else 0
        fern(s, x, y, size, 2200 + k, t)
    s.haze = 0
    r = np.random.default_rng(2240)
    for cx, cy, n in ((60, 342, 7), (546, 330, 9), (222, 286, 6), (520, 352, 6), (190, 352, 5)):
        for _ in range(n):  # small white flowers, in drifts
            x, y = round(cx + r.normal(0, 13)), round(cy + r.normal(0, 4))
            if 2 < y < H - 3 and 0 < x < W - 2 and s.mat[y, x] in (NAMES["turf"], NAMES["fern"]):
                T._spot(s, x, y + 1, "turf", -0.8)
                T._spot(s, x, y, "linen", 1.6)
                T._spot(s, x + 1, y, "linen", 0.6)


def draw_front_plants(s):
    s.who, s.haze, s.ground = 0, 0, 366
    for x, y, size, k in ((0, 366, 34, 1), (34, 372, 26, 2), (634, 366, 38, 3), (592, 374, 28, 4), (560, 374, 16, 5)):
        fern(s, x, y, size, 2300 + k, -1.6, n=9)


# ---------------------------------------------------------------- the elves


def scrubber(s, k):
    """She kneels at the rim with her sleeves rolled and puts her back into it."""
    s.who, s.ground, s.lift = SCRUBBER, 328, 0
    T.LEAN[0] = None
    E.foot_shade(s, 232, 326, 44, 6)
    bx, by = 291 + 6 * k, 239 + 2 * k
    # The far arm steadies her on the wall.
    s.limb([(253, 262, 4.4), (268, 264, 3.8), (281, 258, 3)], "wine", -0.7)
    s.limb([(279, 259, 2.5), (286, 255, 2.2)], "fair", -0.4)
    s.part([(206, 322), (196, 318), (187, 320), (185, 327), (200, 330)], "leather", -0.1, 3.5, cast=(3, 2, 1.2))
    skirt = [(228, 288), (246, 288), (258, 296), (266, 310), (268, 324), (258, 330), (232, 331), (208, 330), (198, 324), (206, 312), (216, 300)]
    s.part(skirt, "wine", 0, 13, [([(240, 290), (256, 306), (264, 326)], 2.4, 3.6), ([(232, 292), (240, 312), (246, 330)], 2.2, -3.4), ([(226, 294), (216, 312), (204, 325)], 2.4, 3.2), ([(248, 308), (252, 330)], 1.8, -2.6)], cast=(6, 3, 1.5))
    E.lean_by(238, 296, 1.6 * k)
    body = [(238, 250), (247, 247), (256, 251), (259, 262), (254, 276), (253, 290), (240, 295), (228, 291), (229, 276), (230, 260)]
    s.part(body, "linen", -0.5, 11, [([(242, 256), (239, 290)], 2, -2.4), ([(250, 258), (247, 288)], 2, 2.2)], cast=(5, 3, 1.1))
    s.part([(243, 262), (256, 262), (255, 276), (255, 290), (266, 308), (262, 320), (244, 318), (243, 292)], "slate", 0.5, 7, [([(252, 292), (254, 318)], 1.6, -2)], cast=(1, 2, 0.8))
    s.limb([(229, 290, 1.5), (241, 293, 1.5), (254, 289, 1.5)], "slate", 0.0)
    s.limb([(249, 241, 3.5), (246, 250, 4.6)], "fair", -0.7)
    f = Frame(253, 233 + 0.5 * k, 20.5, 15 + 2 * k, True)
    E.small_face(s, f, "fair", "blond", True)
    s.part(f([(-0.36, 0.28), (-0.34, 0.04), (-0.06, -0.1), (0.26, -0.07), (0.5, 0.13), (0.55, 0.46), (0.5, 0.82), (0.36, 0.98), (0.22, 0.8), (0.18, 0.5), (0.04, 0.28), (-0.16, 0.2)]), "blond", 0.5, 5, [(f([(-0.16, 0.06), (0.2, 0.12), (0.4, 0.5)]), 1.1, -2)])
    s.limb([(*p, 1.1) for p in f([(-0.33, 0.17), (-0.04, 0.12), (0.24, 0.26), (0.36, 0.5)])], "teal", 0.4)
    s.stroke(f([(0.16, 0.7), (0.32, 0.56), (0.42, 0.42), (0.52, 0.2)]), -1.8)
    s.stroke(f([(0.08, 0.34), (0.24, 0.22), (0.42, 0.08)]), -1.5)
    ear(s, f, "fair", True, 0.1)
    T.plait(s, 241, 244, -1.4, 4.0, 8, "blond", 3.0, 0.0, "teal")
    T.LEAN[0] = None
    # The near arm drives the brush along the stone.
    s.limb([(240, 260, 5.4), (256 + 3 * k, 270 + k, 4.8)], "linen", 0.2, [([(246, 260), (250, 274)], 1.4, -2)], cast=(2, 3, 1.1))
    s.limb([(255 + 3 * k, 266 + k, 1.5), (257 + 3 * k, 274 + k, 1.5)], "linen", 0.9)
    s.limb([(259 + 3 * k, 269 + k, 3.4), (bx - 9, by + 5, 2.6)], "fair", 0.3, cast=(1, 3, 1.0))
    s.part([(bx - 8, by - 2), (bx + 9, by - 3), (bx + 10, by), (bx - 7, by + 1)], "wood", 0.9, 2, smooth=False, cast=(1, 2, 1.0))
    for j in range(17):
        s.ink([(bx - 7 + j, by + 1), (bx - 7 + j - k * 0.8, by + 4)], "straw", 0.6 if j % 3 else -1.2)
    s.limb([(bx - 7, by + 2, 2.2), (bx - 3, by - 2, 2.4)], "fair", 0.5, rim=0.6)
    for j in range(4):
        s.limb([(bx - 4 + j * 2.4, by - 3.4, 1.05), (bx - 3 + j * 2.4, by + 0.4, 0.95)], "fair", 0.9 - 0.7 * (j % 2), rim=0.6)
    # Suds, which move with the brush.
    for x, y in ((12, 3), (14, 5), (11, 6), (-9, 5), (16, 3), (-12, 7), (13, 8)):
        T._spot(s, bx + x - 5 * k * (x < 0), by + y, "linen", 1.8)


def bucket(s, y):
    """An oak bucket on its rope, brimful; the mouth of the well hides what is still below."""
    (cx, cy), (rx, ry) = WELL, RIM
    front = cy + ry * 0.68 * np.sqrt(np.clip(1 - ((XX - cx) / (rx * 0.72)) ** 2, 0, 1))
    old = {n: getattr(s, n).copy() for n in ("mat", "tone", "nrm", "pos", "sunless", "dull", "own", "fix", "fog")}
    x = ROPE - 14
    s.limb([(x - 11, y, 0.9), (x - 8, y - 9, 0.9), (x, y - 14, 1.0), (x + 8, y - 9, 0.9), (x + 11, y, 0.9)], "iron", 1.2)
    s.part([(x - 12, y), (x + 12, y), (x + 9.6, y + 22), (x + 5, y + 24), (x - 5, y + 24), (x - 9.6, y + 22)], "wood", 0.6, 9, smooth=False)
    body = shape([(x - 12, y), (x + 12, y), (x + 9.6, y + 22), (x - 9.6, y + 22)], False)
    for d in (-8, -3, 3, 8):
        s.stroke([(x + d, y + 3), (x + d * 0.8, y + 23)], -1.3, body)
    for d in (6, 17):
        s.limb([(x - 11.4 + d * 0.1, y + d, 1.0), (x, y + d + 2, 1.0), (x + 11.4 - d * 0.1, y + d, 1.0)], "iron", 1.0)
    q = np.hypot((XX - x) / 11.5, (YY - y) / 3.6)
    s.lay(q < 1.08, "wood", 1.4, (0, 1, 0.2))
    w = q < 0.82
    s.fix[w] = rgb("8fc0a4")
    s.fix[w & (XX - x + (YY - y) * 2 < 3)] = rgb("fbe9a0")
    s.fix[w & (np.abs(XX - x + 4 + (YY - y)) < 2.6)] = rgb("fffbe0")
    s.fix[(q < 0.82) & (YY < y - 1.6)] = rgb("3a6f68")
    # Water runs down the staves on the sunny side.
    for d, n, c in ((-9, 15, "f4eeb4"), (-10, 8, "fffbe0"), (-5, 9, "c9d99c"), (4, 12, "a8cda6")):
        for j in range(n):
            if j % 7 != 5:
                yy, xx = round(y + 3 + j), round(x + d + j * 0.06)
                s.fix[yy, xx] = rgb(c)
    hide = YY > front
    for n, a in old.items():
        getattr(s, n)[hide] = a[hide]


STROKE = [(181, 169), (172, 180), (163, 186), (170, 177), (181, 168), (186, 161)]  # rows of the near hand and the far


def hauler(s, k):
    """He draws hand over hand; k 5 is the bucket up and the pull held."""
    s.who, s.ground, s.lift = HAULER, 300, 0
    T.LEAN[0] = None
    near, far = STROKE[k]
    E.foot_shade(s, 434, 299, 32, 5)
    # Legs, braced: one foot against the wall, one well back.
    s.limb([(437, 238, 8), (444, 264, 6), (451, 288, 4.4)], "umber", -0.6, cast=(4, 2, 1.0))
    s.part([(445, 280), (456, 280), (457, 292), (455, 298), (436, 299), (436, 295), (446, 291)], "leather", -0.5, 3.6, smooth=False, cast=(3, 1, 1.0))
    s.limb([(427, 240, 8.4), (417, 264, 6.4), (414, 290, 4.6)], "umber", 0.2, [([(410, 262), (424, 266)], 1.5, -2.2), ([(425, 244), (417, 262)], 1.8, 2)], cast=(4, 2, 1.0))
    s.part([(408, 281), (420, 281), (420, 295), (417, 302), (398, 302), (399, 298), (409, 294)], "leather", 0.1, 4, [([(408, 288), (420, 289)], 1.1, -1.8)], smooth=False, cast=(4, 1, 1.2))
    turn = (0, 1.2, 2.6, 1.0, 0.2, 2.2)[k] - 1
    E.lean_by(430, 240, turn)
    # The rope, up from the bucket through both hands; the slack falls behind his wrist.
    s.limb([(434, 188, 5), (411, 200, 4.4)], "fern", -0.9)
    T.LEAN[0] = None
    y = 206 + (45, 36, 27, 18, 9, 0)[k]
    bucket(s, y)
    x = ROPE - 14
    top = min(near, far)
    line = [(x, min(y - 14, 219)), (x + 1, top)]
    s.limb([(a, b, 1.15) for a, b in line], "straw", 0.6, rim=0.6)
    for j in range(int(top), int(min(y - 15, 219)), 4):
        off = (0, 1)[j % 2]
        s.stroke([(x - 1 + off, j + (45 - (y - 206)) % 4), (x + 1, j + 1 + (45 - (y - 206)) % 4)], -1.6)
    slack = [(x + 2, top, 1.05), (x + 9, top + 14, 1.05), (x + 13, top + 34, 1.05), (x + 21, 213 + (k % 2), 1.05), (x + 29, 221, 1.05)]
    s.limb([tuple(p) for p in T.spline(slack, 5)], "straw", 0.1, rim=0.5)
    for j, (a, b) in enumerate(((0, 0), (1.5, -2.4), (-1, -4.6))):  # and lies in a coil on the rim
        s.limb([(388 + a + 10 * math.cos(t), 224 + b + 3 * math.sin(t), 1.1) for t in np.linspace(0, 2 * math.pi, 12)], "straw", 0.1 + 0.3 * j, rim=0.8)
    # The far arm.
    E.lean_by(430, 240, turn)
    fy = far
    s.limb([(421, 190, 5), (400, (190 + fy) / 2 + 13, 4.4), (383, fy + 5, 3.4)], "fern", -0.8, cast=(2, 3, 0.8))
    T.LEAN[0] = None
    s.limb([(384, fy + 5, 2.6), (x + 6, fy + 1, 2.2)], "tan", -0.4)
    fist(s, x + 1, fy, -0.3)
    E.lean_by(430, 240, turn)
    body = [(418, 182), (429, 178), (440, 182), (447, 194), (445, 212), (443, 224), (449, 244), (447, 254), (430, 257), (414, 252), (416, 240), (420, 224), (417, 210), (413, 194)]
    s.part(body, "fern", 0.0, 13, [([(432, 228), (426, 254)], 2.4, 3.4), ([(439, 228), (442, 254)], 2.2, -3.2), ([(424, 190), (429, 220)], 2, -2.4), ([(438, 190), (435, 218)], 2, 2.2)], cast=(6, 3, 1.1))
    s.limb([(419, 224, 1.8), (431, 227, 1.8), (443, 223, 1.8)], "leather", 0.6)
    s.limb([(420, 171, 3.7), (425, 181, 5)], "tan", -0.6)
    s.part([(413, 181), (424, 186), (436, 178), (441, 183), (426, 192), (411, 187)], "ochre", 0.3, 3.4, [([(416, 184), (425, 188), (437, 181)], 1.1, -1.6)])
    f = Frame(415, 161, 20.5, -13)
    s.part([(422, 155), (429, 158), (433, 172), (440, 188), (441, 204), (436, 208), (431, 194), (425, 178), (420, 166)], "crow", 0.3, 4, [([(425, 160), (432, 180), (437, 204)], 1.1, 2)], cast=(3, 2, 0.8))
    E.small_face(s, f, "tan", "crow", True)
    s.part(f([(-0.37, 0.26), (-0.33, 0.05), (-0.08, -0.08), (0.24, -0.06), (0.48, 0.13), (0.52, 0.5), (0.4, 0.7), (0.22, 0.6), (0.2, 0.4), (0.06, 0.26), (-0.16, 0.18)]), "crow", 0.7, 5, [(f([(-0.16, 0.06), (0.2, 0.12), (0.4, 0.44)]), 1.1, -2)])
    ear(s, f, "tan", True, 0.1)
    # The near arm, its sleeve pushed up.
    ex, ey = 404, (194 + near) / 2 + 17
    s.limb([(430, 192, 6.2), (ex + 4, ey, 5.2)], "fern", 0.5, [([(420, 188), (418, 206)], 1.5, -2.4), ([(412, 192), (412, 208)], 1.2, -1.8)], cast=(2, 4, 1.1))
    s.limb([(ex + 1, ey - 4.6, 1.6), (ex + 1, ey + 4, 1.6)], "fern", 1.2)
    T.LEAN[0] = None
    s.limb([(ex, ey, 3.8), (x + 8, near + 2, 2.6)], "tan", 0.3, cast=(1, 3, 0.9))
    fist(s, x + 1, near, 0.5)


def fist(s, x, y, tone):
    """A hand shut round the rope, seen from the side of its fingers."""
    s.limb([(x + 4, y + 1, 2.6), (x + 1, y + 0.5, 3.0)], "tan", tone, rim=0.7)
    for j in range(4):
        s.limb([(x + 2, y - 3.2 + j * 2.1, 1.05), (x - 2.4, y - 2.8 + j * 2.1, 1.0)], "tan", tone + 0.6 - 0.8 * (j % 2), rim=0.6)
    s.limb([(x + 4, y - 2, 1.2), (x, y - 5, 1.0)], "tan", tone + 0.5, rim=0.6)


# ---------------------------------------------------------------- light


def shade(s):
    n = s.nrm
    sun = np.array((-0.62, 0.62, 0.42))
    sun /= np.linalg.norm(sun)
    facing = np.clip((n * sun).sum(2) + 0.12, 0, 1.1)
    q = XX - 0.62 * YY
    dapple = 0.62 * vnoise(YY / 14, q / 11 + 30, 301) + 0.38 * vnoise(YY / 6, q / 5 + 9, 302)
    flat = n[:, :, 1] > 0.8
    ray = shafts(XX + 9 * noise2(H, W, 9, 30, 303) * flat, YY) * smoothstep(20, 130, YY)
    open_ = smoothstep(-0.3, 0.2, dapple + 1.1 * ray - 0.42 + 0.2 * (s.own > 0))
    beam = 1.15 * ray * open_ * facing * (1 - 0.85 * s.sunless)
    rim = 0.5 * np.clip(-n[:, :, 0] * 0.8 + 0.3 * n[:, :, 1] - 0.35, 0, 1)  # the bright mist behind lights edges
    sky = 0.21 + 0.13 * np.clip(n[:, :, 1], 0, 1) + 0.06 * n[:, :, 2] + rim * (1 - 0.6 * s.dull)
    sky = sky * np.interp(YY, [0, 60, 200, 320, 360], [0.8, 1.0, 1.0, 0.92, 0.62])
    people = s.own > 0
    sky = sky * np.where(people, 1.25, 1.0)
    # Gold thrown back from the water onto what stands by it.
    back = 0.3 * T.toward(s.pos, (440, 10, 100), 34, 0.2, n) * (YY < 330)
    total = (sky + beam + back) * (1 - 0.28 * s.dull)
    skin = 0.5 * np.isin(s.mat, [NAMES[k] for k in T.SKINS]) * people
    level = skin + 7.4 * np.power(np.maximum(total, 0), 0.62) - 0.5 + s.tone + 0.12 * noise2(H, W, 5, 9, 640)
    cloth = ~np.isin(s.mat, [NAMES[k] for k in T.SKINS])
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), cloth, 1)
    warm = (beam + back) / (total + 0.02)
    hue = clean(np.clip(np.floor(warm * 5.6 + 0.2 + 0.25 * noise2(H, W, 5, 8, 641)), 0, 4).astype(int), EVERY, 2)
    out = RAMPS[s.mat, hue, idx]
    mist = np.array(MIST, float)[np.clip(np.interp(YY + 26 * noise2(H, W, 14, 40, 642), [0, 90, 200, 236], [4, 5, 6, 7]) - (np.abs(XX - 240 + 20 * noise2(H, W, 14, 12, 643)) > 210), 0, 8).astype(int)]
    f = np.floor(s.fog * 8 + 0.5 + 0.45 * noise2(H, W, 3, 24, 644) * (s.fog > 0.06))[:, :, None] / 8
    out = out * (1 - f) + mist * f
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


RAMPS = morning_ramps()


@lru_cache(1)
def stage():
    s = Scene(BACK)
    s.lamp, s.out = np.zeros((H, W), int), np.zeros((H, W, 3))
    draw_deep(s)
    draw_ground(s)
    draw_thicket(s)
    draw_trees(s)
    draw_leaves(s)
    draw_plants(s)
    draw_heap(s)
    draw_well(s)
    return s


REST = 5


def paint(haul=REST, scrub=0, water=0):
    s = copy.deepcopy(stage())
    hauler(s, haul)
    scrubber(s, scrub)
    draw_trough(s, water)
    draw_front_plants(s)
    return s


def main():
    names = [f"three-shares-well{n}" for n in (".png", "-haul.png", "-scrub.png", "-water.png", "-drops.png", ".json")]
    if "--draft" in sys.argv:
        Image.fromarray(shade(paint())).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    if any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    pic = shade(paint())
    Image.fromarray(pic).save(OUT / names[0])
    info = {"picture": names[0], "note": "Paste each cell at its x and y. Clear pixels leave the picture as it is. Cells abut: cell n starts at n * cell width. The strips never overlap, so their order does not matter; drops go last."}
    taken = np.zeros((H, W), bool)

    def strip(key, pics, rest, note, fps, order):
        nonlocal taken
        x, y, px, cells = T.cells_of([pic, *pics])
        assert not (px & taken).any(), key + " meets another strip"
        taken |= px
        size = sheet([cells[1:]], OUT / f"three-shares-well-{key}.png")
        info[key] = {"file": f"three-shares-well-{key}.png", "cell": size, "x": x, "y": y, "cells": len(pics), "rest": rest, "fps": fps, "order": order, "note": note}

    strip("haul", [shade(paint(haul=k)) for k in range(6)], 5, "Play once, then hold cell 5, which is the picture itself: the bucket comes up hand over hand.", 3, [0, 1, 2, 3, 4, 5])
    strip("scrub", [pic, shade(paint(scrub=1))], 0, "Back and forth while the shot lasts.", 3, [0, 1])
    strip("water", [shade(paint(water=k)) for k in range(4)], 0, "Rings and glints on the trough. Loop.", 6, [0, 1, 2, 3])
    drops = []
    x, y0 = ROPE - 14, 231
    for k in range(4):
        c = np.zeros((14, 24, 4), np.uint8)
        for dx, start in ((-6, 0), (3, 2), (8, 1)):
            t = (k + start) % 4
            yy = (0, 2, 6, 12)[t]
            for j in range((1, 2, 3, 2)[t]):
                if yy + j < 14:
                    c[yy + j, 12 + dx] = (*rgb("fffbe0" if j else "c9e2b8"), 255)
        drops.append(c)
    size = sheet([drops], OUT / "three-shares-well-drops.png")
    info["drops"] = {"file": "three-shares-well-drops.png", "cell": size, "x": x - 12, "y": y0, "cells": 4, "fps": 8, "order": [0, 1, 2, 3], "start": 2.0, "note": "Not in the picture itself. Show from the moment the bucket is up (haul cell 5)."}
    (OUT / names[-1]).write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
