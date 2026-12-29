"""Paint shot `evenglade` of the story film (note 151): the elves are packing to leave.

Writes art-source/film/pictures/evenglade.png (640x360), evenglade-doors.png, evenglade-people.png,
evenglade-lantern.png, evenglade-leaves.png and evenglade.json, which says where each cell
goes. Refuses to overwrite them unless given --force; --draft PATH paints the picture alone.

Every pixel is a material and a tone on its ramp, with a facing and a place (see
evenglade_tools.py). The blue evening, each open door and the lantern then move it along
the ramp. The strips are the same painting done again with one thing changed, so they
always fit.
"""

import copy
import json
import math
import sys
from functools import lru_cache

import evenglade_tools as T
import numpy as np
from evenglade_tools import EVERY, NAMES, OUT, H, W, XX, YY, Frame, Scene, clean, ear, fern, hand, leaves, moss, move, noise2, rgb, shape, sheet, smoothstep, toward, vnoise, wood
from PIL import Image

BACK = 226  # where the farthest ground meets the mist


# ---------------------------------------------------------------- the evening's colours

MIST = [rgb(c) for c in "16203f 1b2a4b 223658 2b4565 365672 446880 557a8c 698d98 80a0a4".split()]


def dusk_ramps():
    """Each ramp again: blue where only the evening reaches it, gold where a lamp does."""
    out = []
    skins = {NAMES[k] for k in T.SKINS}
    for i, r in enumerate(T.RAMPS):
        own = r[2]
        lum = own @ np.array([0.3, 0.59, 0.11])
        blue = np.stack([lum * 0.56 + 7, lum * 0.80 + 10, lum * 0.98 + 27], 1)
        cold = np.clip(own * np.array([0.5, 0.68, 0.86]) * 0.55 + blue * 0.45, 0, 255)
        if i in skins:  # living faces keep some of their red in any light
            cold = cold * 0.35 + own * np.array([0.74, 0.7, 0.8]) * 0.65
        if i == NAMES["silver"]:
            cold = cold * 0.6 + own * np.array([0.6, 0.62, 0.72]) * 0.4
        warm = own * 0.62 + np.stack([lum * 1.4 + 6, lum * 0.92, lum * 0.5], 1) * 0.38
        steps = [cold, cold * 0.68 + own * 0.32, cold * 0.32 + own * 0.68, own * 0.55 + warm * 0.45, warm]
        out.append(np.clip(np.array(steps), 0, 255))
    return np.array(out)


# ---------------------------------------------------------------- the wood behind


def draw_deep(s):
    """The evening between the trunks: blue above, pale where the mist lies."""
    v = np.interp(YY, [0, 60, 120, 170, 205, 226, 240], [2.4, 3.6, 5.2, 6.6, 7.8, 8.6, 8.2])
    v = v - 2.0 * np.clip(np.abs(XX - 392) / 190, 0, 1.6) ** 1.3
    v = v + 0.75 * noise2(H, W, 16, 60, 11) + 0.35 * noise2(H, W, 6, 26, 12)
    s.air = clean(np.clip(np.floor(v), 0, 8).astype(int), EVERY, 2)
    s.fix[:] = np.array(MIST, float)[s.air]
    # Far trunks, each row a little nearer and a little darker than the mist it stands in.
    r = np.random.default_rng(20)
    for row, (step, foot, wide, gap) in enumerate(((1, 229, 4, 40), (2, 233, 8, 84), (4, 240, 14, 150))):
        x = -20.0 + r.uniform(0, 20)
        while x < W + 20:
            w = wide * r.uniform(0.7, 1.35)
            lean = r.uniform(-8, 8)
            y0 = foot + r.uniform(-2, 3)
            t = np.clip((y0 - YY) / 230, 0, 1)
            mid = x + lean * t + 2.2 * vnoise(YY / 38, 0 * YY + x, 21 + row)
            half = w * (0.72 + 0.28 * (1 - t)) + w * 1.5 * np.exp(-np.maximum(0, y0 - YY) / (w * 0.75)) * 0.8
            half = half + 0.6 * vnoise(YY / 6, 0 * YY + x, 25)
            m = (np.abs(XX - mid) < half) & (YY < y0 + 1.5 * np.sin(XX * 0.5 + x))
            fade = np.clip(s.air - step, 0, 8)
            side = (XX - mid) * np.sign(392 - x) > half * 0.45  # the side the mist lights
            groove = vnoise(YY / 17, (XX - mid) / 2.6 + 30, 26 + int(x) % 7) < -0.45
            fade = np.clip(fade + (side & m) * 1 - (groove & (row > 0)), 0, 8)
            s.fix[m] = np.array(MIST, float)[fade[m]]
            s.air[m] = np.maximum(fade[m], 0)
            for side_ in (-1, 1):  # a bough or two high up
                if row and r.random() < 0.7:
                    by = r.uniform(24, 96)
                    q = [(x + lean * 0.6, by, w * 0.42), (x + side_ * w * 3, by - 14, w * 0.28), (x + side_ * w * 6.5, by - 40, w * 0.12)]
                    line = T.spline(q)
                    for bx, byy, br in line:
                        b = np.hypot(XX - bx, YY - byy) < max(0.7, br)
                        s.fix[b] = np.array(MIST, float)[np.clip(s.air[b], 0, 8 - step) - (s.air[b] > 1)]
            x += gap * r.uniform(0.55, 1.5)
    s.fog[:] = 0


# Tiny lights at the feet of trees too far off to paint: x, foot, height, and whether lit.
FAR_LIGHTS = [(352, 229, 5), (418, 226, 4), (437, 232, 7), (470, 224, 3), (331, 205, 2), (384, 222, 3), (441, 214, 3), (163, 229, 4)]


def draw_far_lights(s):
    for x, y, h in FAR_LIGHTS:
        w = 2 if h > 4 else 1
        for dy in range(h + 2):
            for dx in range(-2, w + 2):
                if (dx in (-2, w + 1)) and not 1 < dy < h:
                    continue
                yy, xx = y - dy + 1, x + dx
                s.fix[yy, xx] = s.fix[yy, xx] * 0.8 + np.array(rgb("f0a95c")) * 0.2
        for dy in range(h):
            for dx in range(w):
                if dy == h - 1 and w == 2 and dx == 1:
                    continue
                s.fix[y - dy, x + dx] = rgb("ffd890" if dy else "f2b264")


def draw_ground(s):
    """Moss and leaf mould, and the trodden way that comes round from the doors to the cart."""
    edge = 231 + 2.0 * vnoise(XX[0] / 22, 0 * XX[0] + 3, 41) + 0.7 * vnoise(XX[0] / 6, 0 * XX[0] + 9, 42)
    m = YY >= edge[None, :]
    z = np.maximum(YY - 214, 6)
    u, v = (XX - 320) / z, 420.0 / z
    n1, n2, n3 = vnoise(v * 3.1, u * 3.6 + 20, 43), vnoise(v * 7, u * 9 + 20, 44), vnoise(v * 15, u * 22 + 20, 45)
    tone = 0.75 * n1 + 0.55 * n2 + 0.4 * n3
    tone = np.where(np.abs(tone) > 0.3, np.sign(tone) * 0.62, 0) + 0.5 * (n3 > 0.55) - 0.5 * (n3 < -0.6)
    nrm = np.dstack([0.25 * n2, 0 * u + 1, 0 * u + 0.12])
    pos = np.dstack([XX, 0 * XX, YY - BACK]).astype(float)
    s.haze = 0.0
    s.lay(m, "turf", tone, nrm, pos)
    # The way: worn earth with a few flat stones trodden into it.
    way = np.full((H, W), 9.0)
    for pts in (WAY, WAY_B, WAY_C):
        line = T.spline(pts, 12)
        for x, y, r in line:
            way = np.minimum(way, np.hypot((XX - x) / r, (YY - y) / (r * 0.4)))
    worn = m & (way + 0.22 * n2 + 0.16 * n3 < 0.92)
    s.lay(worn, "earth", 0.35 + tone * 0.8, nrm, pos)
    rim = worn & ~move(worn, 1, 0)
    s.tone[rim] -= 1.1
    s.tone[worn & ~move(worn, -1, 0)] += 0.7
    r = np.random.default_rng(47)
    for x, y, a in STONES:
        q = np.hypot((XX - x) / a, (YY - y) / (a * 0.33)) + 0.16 * vnoise(YY / 2.5, XX / 6 + x, 48)
        k = q < 1
        s.lay(k, "stone", 0.2 + r.choice([-0.4, 0, 0.4]) + 0.5 * (n2 > 0.35) - 0.5 * (n2 < -0.4), (0, 1, 0.1), pos)
        s.tone[k & ~move(k, 1, 0)] += 0.9
        s.tone[k & ~move(k, -1, 0)] -= 1.8
    # Mist in the hollows, thick far off and gone before it reaches us.
    s.fog[m] = np.interp(YY[m], [230, 242, 262, 290], [0.72, 0.46, 0.2, 0.0])


WAY = [(266, 276, 34), (300, 288, 46), (352, 298, 56), (430, 322, 84), (560, 352, 120)]
WAY_B = [(600, 296, 30), (560, 308, 44), (500, 322, 60)]
WAY_C = [(352, 298, 40), (392, 270, 24), (404, 250, 13), (396, 240, 8), (404, 233, 5)]
STONES = [(286, 282, 10), (309, 289, 13), (340, 297, 12), (374, 306, 16), (352, 318, 13), (404, 292, 9), (418, 318, 14), (398, 264, 6), (404, 252, 4), (590, 312, 14), (560, 318, 11)]


def veil(s, y, deep, much, seed, x0=-50, x1=700):
    """A low bank of mist laid over all that is painted so far, ragged along the top."""
    top = y - deep * (0.55 + 0.45 * vnoise(XX / 46, 0 * XX, seed)) - 3 * vnoise(XX / 13, 0 * XX + 5, seed + 1)
    ends = smoothstep(x0, x0 + 70, XX) * smoothstep(x1, x1 - 70, XX)
    k = np.clip((YY - top) / deep, 0, 1) * np.clip((y + deep * 0.6 - YY) / (deep * 0.6), 0, 1) * ends
    k = np.floor(k * 4 + 0.35 * noise2(H, W, 3, 15, seed + 2)) / 4
    k = np.clip(k, 0, 1) * much
    s.fog = np.where(s.fix[:, :, 0] >= 0, s.fog, 1 - (1 - s.fog) * (1 - k))
    soft = s.fix[:, :, 0] >= 0
    s.fix[soft] = (s.fix * (1 - k[:, :, None]) + np.array(MIST[7]) * k[:, :, None])[soft]


# ---------------------------------------------------------------- the great trees


def trunk(s, x, foot, w, seed, lean=0.0, haze=0.0, roots=(), swell=1.0, taper=0.76):
    s.ground, s.haze = foot, haze
    low = foot + 0.16 * w * np.sqrt(np.clip(1 - ((XX - x) / (w * 1.1)) ** 2, 0, 1))
    foot_shade(s, x, foot + 2, w * 1.5, w * 0.2, 1.3)
    path = [(x + lean, -40, w * taper), (x + lean * 0.7, foot * 0.35, w * (taper + 0.02)), (x + lean * 0.2, foot * 0.72, w * 0.88 * swell), (x, foot - 0.1 * w, w * swell), (x, foot + w, w * 1.06 * swell)]
    m = wood(s, path, "bark", 0, seed, 46, 6.4 * max(0.7, w / 80), 1.0, 0.035, only=YY < low)
    s.pos[m, 2] += 0
    got = m.copy()
    for i, pts in enumerate(roots):
        k = wood(s, [(x + a * w, foot + b * w, c * w) for a, b, c in pts], "bark", 0.15, seed + 20 + i, 30, 4.6 * max(0.7, w / 80), 0.85, 0.05, cast=(3, 3, 1.1))
        got |= k
    moss(s, got & (YY > foot - 1.5 * w), seed + 60, 0.16)
    return got


def spill(s, m, i):
    """Marks what shines when lamp i burns."""
    s.lamp[m] = i


def doorway(s, x, foot, w, h, i, seed, leaf=1, shut=False, inside="shelf"):
    """An arched door in the living wood. An open one shows the lamplight of the room."""
    arch = [(x - w, foot), (x - w, foot - h * 0.62), (x - w * 0.8, foot - h * 0.84), (x, foot - h), (x + w * 0.8, foot - h * 0.84), (x + w, foot - h * 0.62), (x + w, foot)]
    top = T.spline([(*p, 1) for p in arch[1:-1]], 6)
    pts = [(x - w, foot), *[(a, b) for a, b, _ in top], (x + w, foot)]
    m = shape(pts, False)
    # Two roots have grown up round it and met at the top.
    rim = w * 0.24
    for d in (-1, 1):
        way = [(x + d * w * 1.5, foot + 4, rim * 1.3), (x + d * w * 1.16, foot - h * 0.25, rim), (x + d * w * 1.14, foot - h * 0.62, rim), (x + d * w * 0.8, foot - h * 0.9, rim * 0.95), (x + d * w * 0.3, foot - h * 1.03, rim * 0.85), (x - d * w * 0.15, foot - h * 1.07, rim * 0.6)]
        wood(s, way, "bark", 0.7, seed + (d > 0), 16, 2.6, 0.7, 0.05, cast=(2, 2, 1.0))
    m &= shape(pts, False)
    if shut:
        q = (XX - x) / w
        board = np.floor((q + 1) * 2.5)
        t = np.array([0.1, -0.4, 0.3, -0.2, 0.2, 0])[np.clip(board, 0, 5).astype(int)]
        grain = vnoise(YY / 15, XX / 1.7, seed + 5)
        t = t + 0.6 * (grain > 0.4) - 0.6 * (grain < -0.45)
        t = np.where(((q + 1) * 2.5) % 1 < 2.5 / w, -2.0, t)
        s.lay(m, "wood", t - 0.5, (0.0, 0.1, 1.0))
        inner = np.clip(1 - T.depth_in(m, 4) / 4, 0, 1)
        s.dull[m] = np.maximum(s.dull[m], 1.7 * inner[m])
        for f in (0.26, 0.66):
            s.ink([(x - w * 0.9, foot - h * f), (x + w * 0.35, foot - h * f)], "iron", 1.2)
            s.ink([(x - w * 0.9, foot - h * f + 1), (x + w * 0.35, foot - h * f + 1)], "iron", -0.6)
        s.ink([(x + w * 0.6, foot - h * 0.45), (x + w * 0.6, foot - h * 0.4)], "ochre", 1.6)
        return m
    # The room beyond: brightest where its lamp hangs, then the wall, then the floor.
    lx, ly = x + leaf * w * 0.1, foot - h * 0.66
    v = 3.7 - np.hypot((XX - lx) / (w * 0.75), (YY - ly) / (h * 0.36)) * 1.55 + 0.4 * noise2(H, W, 4, 5, seed + 9)
    v = np.where(YY > foot - h * 0.13, 1.9 - np.abs(XX - x) / w, v)
    idx = np.clip(np.floor(v), 0, 3).astype(int)
    lit = np.array([rgb(c) for c in "b8683a df934a f5be6c ffe3a4".split()], float)
    dim = np.array([rgb(c) for c in "141b31 182139 1c2740 212e47".split()], float)
    s.lay(m, "void", 0, (0, 0, 1))
    s.fix[m], s.out[m] = lit[idx[m]], dim[np.clip(idx, 0, 2)[m]]
    spill(s, m, i)

    def thing(k, a, b):
        k = k & m
        s.fix[k], s.out[k] = rgb(a), rgb(b)

    if inside == "shelf":
        thing((np.abs(YY - (foot - h * 0.5)) < 0.8) & (XX * leaf < x * leaf), "8a4a2c", "10162a")
        for dx, hh in ((0.62, 3), (0.42, 5), (0.2, 3)):
            cx = x - leaf * w * dx
            thing((np.abs(XX - cx) < 1.4) & (YY < foot - h * 0.5) & (YY > foot - h * 0.5 - hh - 1), "a65c34", "121930")
    else:  # a chair left standing, and a bare peg rail
        thing((np.abs(XX - (x + w * 0.1)) < 1) & (YY > foot - h * 0.42) & (YY < foot - 3), "8a4a2c", "10162a")
        thing((np.abs(XX - (x + w * 0.62)) < 1) & (YY > foot - h * 0.2) & (YY < foot - 2), "8a4a2c", "10162a")
        thing((np.abs(YY - (foot - h * 0.2)) < 1.1) & (XX > x + w * 0.1) & (XX < x + w * 0.7), "8a4a2c", "10162a")
        thing((np.abs(YY - (foot - h * 0.76)) < 0.6) & (np.abs(XX - x) < w * 0.6), "c07a40", "151d34")
    # The door itself, swung back against the frame and seen nearly edge on.
    a, b = x + leaf * w, x + leaf * w * 0.52
    d = shape([(a, foot - h * 0.68), (b, foot - h * 0.8), (b, foot + 1.5), (a, foot)], False) & m
    s.fix[d] = -1
    s.lamp[d] = 0
    s.lay(d, "wood", 0.2 + 0.7 * (vnoise(YY / 13, XX / 1.6, seed + 3) > 0.3), (-leaf * 0.85, 0.1, 0.5))
    s.tone[d & ~move(d, 0, leaf)] += 1.3
    return m


def round_window(s, x, y, r, i, seed, shut=False, haze=0.0):
    """A knot hole grown wide, glazed, with a rim of its own bark."""
    s.haze = haze
    q = np.hypot(XX - x, (YY - y) * 0.96) + 0.5 * vnoise(YY / 5, XX / 5, seed)
    ring = [(x + (r + 2.2) * math.cos(a), y + (r + 2.2) * math.sin(a), max(1.4, r * 0.3)) for a in np.linspace(0.4, 0.4 + 2 * math.pi, 14)]
    wood(s, ring, "bark", 0.8, seed, 9, 2.4, 0.6, 0.08, cast=(2, 3, 1.0))
    m = q < r
    v = 2.9 - np.hypot(XX - x + r * 0.2, YY - y - r * 0.2) / r * 1.7
    idx = np.clip(np.floor(v), 0, 2).astype(int)
    lit = np.array([rgb(c) for c in "d98a45 f7bd68 ffe19c".split()], float)
    dim = np.array([rgb(c) for c in "1a2440 202d4c 293a5a".split()], float)
    s.lay(m, "void", 0, (0, 0, 1))
    bars = m & ((np.abs(XX - x) < 0.6) | (np.abs(YY - y) < 0.6))
    if shut:
        s.fix[m] = dim[idx[m]]
        s.fix[bars] = rgb("121829")
        return
    s.fix[m], s.out[m] = lit[idx[m]], dim[idx[m]]
    s.fix[bars], s.out[bars] = rgb("7a4329"), rgb("121829")
    spill(s, m, i)


def root_steps(s, x, foot, w, n, seed, drift=0.0):
    """Roots lie across the slope one below another, and the earth between them is trodden flat."""
    for k in range(n):
        y = foot + 3 + k * (4.2 + k * 1.1)
        a = w * (1.15 + 0.22 * k)
        cx = x + drift * k
        tread = np.hypot((XX - cx) / a, (YY - y - 1) / (4.5 + k)) < 1
        s.lay(tread & (YY < y + 2), "earth", 0.8 + 0.5 * (noise2(H, W, 2, 6, seed) > 0.3), (0, 1, 0.1), np.dstack([XX, 0 * XX + 2, YY - BACK]).astype(float))
        pts = [(cx - a * 1.1, y - 1.5, 1.2), (cx - a * 0.5, y + 1.6 + (k % 2), 2.3 + 0.35 * k), (cx + a * 0.35, y + 2.2 - (k % 2), 2.1 + 0.4 * k), (cx + a * 1.12, y - 1, 1.1)]
        s.ground = y + 3
        wood(s, pts, "bark", 0.5, seed + 3 * k, 18, 2.6, 0.6, 0.08, cast=(1, 3, 1.3))


def draw_trees(s):
    # A lesser one, back in the mist.
    s.who = 0
    trunk(s, 482, 248, 25, 700, lean=6, haze=0.5, roots=[[(-0.74, -1.95, 0.02), (-0.8, -1.2, 0.22), (-1.3, -0.2, 0.26), (-2.2, 0.1, 0.12)], [(0.64, -2.05, 0.02), (0.7, -1.3, 0.22), (1.2, -0.3, 0.26), (2.3, 0.06, 0.1)]])
    doorway(s, 480, 248, 7, 25, 3, 710, 1)
    round_window(s, 490, 196, 4, 3, 712, haze=0.5)
    s.haze = 0.5
    root_steps(s, 480, 248, 9, 1, 715)
    veil(s, 262, 26, 0.42, 720)
    # The great one in the middle, with its door open and two windows lit.
    B = [
        [(-0.57, -2.45, 0.02), (-0.62, -1.7, 0.16), (-0.95, -0.7, 0.26), (-1.45, -0.05, 0.2), (-2.3, 0.22, 0.1), (-2.9, 0.26, 0.03)],
        [(0.57, -2.25, 0.02), (0.62, -1.5, 0.16), (0.98, -0.6, 0.27), (1.5, 0.04, 0.2), (2.1, 0.16, 0.12), (2.9, 0.12, 0.03)],
        [(-0.74, -1.55, 0.02), (-0.8, -0.8, 0.13), (-0.92, -0.1, 0.24), (-1.12, 0.32, 0.16), (-1.55, 0.56, 0.05)],
        [(0.77, -1.50, 0.02), (0.84, -0.75, 0.12), (0.95, 0.0, 0.2), (1.15, 0.36, 0.13), (1.65, 0.5, 0.04)],
    ]
    s.haze = 0.1
    trunk(s, 268, 268, 52, 800, lean=-10, haze=0.1, roots=B)
    s.haze = 0.0
    s.ground = 268
    doorway(s, 268, 270, 17, 62, 1, 810, 1)
    round_window(s, 250, 171, 8, 1, 820)
    round_window(s, 285, 133, 6, 1, 830)
    root_steps(s, 268, 268, 19, 3, 840, 3)
    # The one on the right runs out of the picture. Its door will be the last to go dark.
    C = [
        [(-0.64, -2.25, 0.02), (-0.7, -1.5, 0.14), (-0.98, -0.6, 0.22), (-1.4, -0.02, 0.17), (-1.95, 0.12, 0.09), (-2.5, 0.12, 0.02)],
        [(-0.55, -1.45, 0.02), (-0.6, -0.7, 0.11), (-0.74, -0.05, 0.17), (-0.86, 0.24, 0.11), (-1.2, 0.4, 0.03)],
        [(0.28, -1.65, 0.02), (0.3, -0.9, 0.12), (0.42, -0.1, 0.2), (0.4, 0.3, 0.16), (0.62, 0.5, 0.06)],
    ]
    trunk(s, 604, 292, 80, 900, lean=14, roots=C)
    s.ground = 292
    doorway(s, 588, 294, 21, 82, 2, 910, -1, inside="chair")
    round_window(s, 617, 166, 10, 2, 920)
    round_window(s, 560, 134, 7, 0, 930, shut=True)
    root_steps(s, 588, 293, 23, 2, 940, -2)
    # The nearest, whose people have gone: its door is shut and its window dark.
    A = [
        [(0.46, -2.65, 0.02), (0.5, -1.9, 0.14), (0.86, -0.9, 0.22), (1.12, -0.2, 0.2), (1.62, 0.02, 0.13), (2.2, 0.03, 0.04)],
        [(0.57, -1.55, 0.02), (0.62, -0.8, 0.12), (0.84, -0.1, 0.2), (1.0, 0.22, 0.15), (1.5, 0.36, 0.05)],
        [(-0.55, -1.55, 0.02), (-0.6, -0.8, 0.14), (-0.62, 0.0, 0.22), (-0.7, 0.36, 0.16), (-0.9, 0.5, 0.06)],
    ]
    trunk(s, 30, 314, 86, 1000, lean=-16, roots=A)
    s.ground = 314
    doorway(s, 44, 317, 25, 100, 0, 1010, 1, shut=True)
    round_window(s, 78, 168, 11, 0, 1020, shut=True)
    root_steps(s, 44, 315, 27, 2, 1040, 3)


def draw_boughs(s):
    """Heavy boughs reach across between the trees; the trunks are painted over their ends."""
    s.ground, s.haze = 292, 0.12
    for i, pts in enumerate([
        [(270, 84, 19), (310, 54, 14), (340, 34, 11), (392, 26, 7), (450, 6, 4), (490, -20, 3)],
        [(262, 100, 17), (228, 66, 13), (196, 44, 10), (160, 36, 7), (120, 10, 4)],
        [(600, 124, 24), (552, 84, 17), (506, 56, 12), (462, 50, 8), (424, 34, 4), (396, 32, 1.5)],
        [(40, 116, 24), (88, 80, 17), (128, 58, 11), (170, 58, 7), (204, 70, 4), (226, 68, 1.5)],
    ]):
        s.haze = 0.12 if i < 2 else 0.0
        wood(s, pts, "bark", -0.4, 1100 + 9 * i, 34, 4, 0.9, 0.05)


def draw_leaves(s):
    """The leaves close the picture at the top, in clumps with the evening showing between."""
    s.ground = 292
    r = np.random.default_rng(1150)
    clumps = [(x, r.uniform(-6, 18), r.uniform(20, 34), 9, 0.25, -1.3) for x in range(-10, 660, 26)]
    clumps += [(x, y, z, h, 0.1, -0.5) for x, y, z, h in ((150, 34, 30, 9), (190, 56, 20, 7), (214, 74, 13, 5), (118, 16, 32, 10), (352, 22, 26, 8), (398, 34, 24, 8), (430, 40, 22, 7), (404, 48, 12, 5), (466, 40, 26, 9), (505, 18, 32, 10), (330, 4, 30, 9), (446, 8, 28, 9), (232, 12, 30, 9), (276, 4, 26, 8), (640, 26, 36, 14), (0, 34, 34, 14), (38, 14, 34, 12), (590, 12, 36, 12), (172, 72, 12, 5))]
    for cx, cy, wide, high, haze, tone in clumps:
        s.haze = haze
        n = int(wide * high * 0.62)
        a, d = r.uniform(0, 2 * math.pi, n), np.sqrt(r.uniform(0, 1, n))
        px, py = cx + wide * d * np.cos(a), cy + high * d * np.sin(a) + 0.16 * wide * (d * np.cos(a)) ** 2
        spots = sorted(zip(px, py, -1.1 * d * np.sin(a) - 0.2), key=lambda q: q[2])
        leaves(s, spots, "leaf" if r.random() < 0.55 else "turf", tone, int(r.integers(1, 9999)))
    # Some have turned already.
    s.haze = 0
    for cx, cy, n in ((176, 60, 10), (402, 42, 9), (470, 44, 8), (120, 26, 6), (36, 26, 7), (618, 34, 8), (346, 26, 5)):
        leaves(s, [(cx + r.normal(0, 12), cy + r.normal(0, 5), 0) for _ in range(n)], "gold", 0.1, int(r.integers(1, 9999)))


def draw_plants(s):
    s.who, s.haze = 0, 0
    for x, y, size, k, t in ((176, 292, 13, 1, 0), (208, 286, 10, 2, 0.2), (334, 276, 11, 3, 0.2), (350, 280, 8, 4, 0), (520, 296, 14, 5, 0), (536, 300, 11, 6, 0.3), (632, 318, 17, 7, 0.2), (4, 338, 20, 8, 0), (112, 340, 13, 9, 0.2)):
        s.ground = y
        s.haze = 0.12 if y < 290 else 0
        fern(s, x, y, size, 1200 + k, t)
    # Leaves on the ground, thicker where the boughs hang over.
    r = np.random.default_rng(1240)
    for _ in range(260):
        x, y = int(r.integers(0, W)), int(230 + 128 * r.random() ** 0.7)
        if s.mat[y, x] in (NAMES["turf"], NAMES["earth"], NAMES["stone"]) and noise2(H, W, 12, 40, 1241)[y, x] > -0.15:
            name = ("gold", "leaf", "rust")[int(r.choice([0, 0, 1, 2]))]
            for d in range(1 + (y > 262) + (y > 320)):
                s.mat[y, min(W - 1, x + d)], s.tone[y, min(W - 1, x + d)] = NAMES[name], 0.5 + 0.7 * (d == 0)


def draw_front_plants(s):
    """The bank we look over: ferns and long leaves, dark against the clearing."""
    s.who, s.haze, s.ground = 0, 0, 366
    for x, y, size, k in ((-4, 364, 34, 1), (30, 370, 27, 2), (636, 364, 36, 3), (598, 372, 28, 4), (150, 372, 18, 5), (556, 370, 17, 6)):
        fern(s, x, y, size, 1300 + k, -1.5, n=9)


# ---------------------------------------------------------------- what goes with them


def foot_shade(s, x, y, a, b, much=1.5):
    """The soft dark a thing leaves on the ground it stands on."""
    q = np.hypot((XX - x) / a, (YY - y) / b) + 0.12 * noise2(H, W, 3, 7, 70)
    k = np.clip((1.25 - q) * 2.2, 0, 1) * (s.fix[:, :, 0] < 0)
    s.dull = np.maximum(s.dull, much * k)
    s.sunless = np.maximum(s.sunless, k)
    s.tone -= 0.9 * k


def plank(s, pts, tone=0.0, seed=1, up=(0, 0.1, 1.0), along="x", name="wood", cast=None):
    m = shape(pts, False)
    if cast:
        s.shadow(m, *cast)
    g = vnoise(YY / 1.6, XX / 16, seed) if along == "x" else vnoise(YY / 16, XX / 1.6, seed)
    s.lay(m, name, tone + 0.6 * (g > 0.38) - 0.6 * (g < -0.42), up)
    s.tone[m & ~move(m, 1, 0)] += 0.9
    s.tone[m & ~move(m, -1, 0)] -= 1.0
    return m


def wheel(s, x, y, r, tone=0.0, spokes=10, turn=0.2):
    a = np.arctan2(YY - y, XX - x)
    d = np.hypot((XX - x) * 1.06, YY - y)
    for k in range(spokes):
        b = turn + 2 * math.pi * k / spokes
        s.limb([(x + 4 * math.cos(b), y + 4 * math.sin(b), 1.35), (x + (r - 3) * math.cos(b) / 1.06, y + (r - 3) * math.sin(b), 1.0)], "wood", tone + 0.3 * math.sin(b * 2), rim=0.7)
    rim = (d <= r) & (d > r - 4.2)
    n = np.dstack([np.cos(a) * 0.5 * np.sign(d - r + 2.1), -np.sin(a) * 0.5 * np.sign(d - r + 2.1), 0 * d + 0.8])
    s.lay(rim, "wood", tone + 0.4 * (np.floor(a * 6 / math.pi) % 2) - 0.2, n)
    s.lay(rim & (d > r - 1.2), "iron", tone + 0.6, n)
    s.part([(x - 4, y - 1), (x - 1, y - 4), (x + 3, y - 3), (x + 4, y + 1), (x + 1, y + 4), (x - 3, y + 3)], "wood", tone + 0.6, 4)
    s.lay(np.hypot(XX - x, YY - y) < 1.6, "iron", tone + 1.4, (0, 0, 1))


def draw_cart(s):
    s.who, s.haze, s.ground = 0, 0, 340
    foot_shade(s, 500, 336, 78, 7)
    wheel(s, 512, 306, 25, -1.6, turn=0.0)
    s.limb([(446, 280, 1.8), (443, 334, 1.6)], "wood", -0.2, cast=(3, 2, 1.0))
    # What is loaded already, from the back forward.
    s.part([(520, 236), (546, 234), (552, 240), (552, 272), (516, 272), (515, 241)], "umber", 1.1, 6, smooth=False)  # a tall clothes chest
    for y in (246, 262):
        s.limb([(516, y, 1.1), (552, y, 1.1)], "iron", 0.6)
    s.part([(514, 238), (520, 231), (547, 230), (554, 237), (553, 242), (515, 243)], "umber", 1.8, 5, smooth=False)
    for i, (x, y, name) in enumerate(((556, 262, "wool"), (553, 254, "plum"))):  # blankets, folded over the tail
        s.part([(x - 9, y - 4), (x + 8, y - 5), (x + 12, y), (x + 9, y + 8), (x - 9, y + 8)], name, 1.3 + 0.3 * i, 5, [([(x - 8, y + 2), (x + 10, y + 1)], 1.3, -2)], cast=(1, 2, 0.8))
    # A young tree, its roots in a wrapped ball of earth: they will plant it where they land.
    s.part([(484, 258), (490, 252), (502, 252), (508, 258), (507, 272), (485, 272)], "hide", 1.0, 8, [([(492, 252), (489, 272)], 1.4, -2), ([(501, 252), (503, 272)], 1.4, -2)], cast=(2, 2, 1.0))
    s.limb([(486, 257, 1.1), (506, 257, 1.1)], "straw", 0.4)
    s.limb([(496, 253, 1.3), (497, 236, 1.0), (494, 214, 0.7)], "bark", 2.2)
    for a, b in (((496, 240), (486, 228)), ((497, 236), (508, 222)), ((495, 226), (503, 212)), ((495, 222), (487, 212))):
        s.ink([a, b], "bark", 2.0)
    r = np.random.default_rng(77)
    spots = [(x + r.normal(0, 3.4), y + r.normal(0, 2.8), 0) for x, y in ((485, 226), (508, 220), (504, 210), (486, 210), (494, 207), (495, 216)) for _ in range(6)]
    leaves(s, spots, "fern", 2.6, 78)
    # The basket, with the neck of a jar in it.
    s.part([(471, 256), (479, 256), (480, 262), (470, 262)], "clay", 0.5, 3, smooth=False)
    b = s.part([(462, 260), (484, 260), (482, 275), (464, 275)], "straw", 0.9, 7, smooth=False, cast=(2, 2, 1.0))
    s.tone[b & ((XX // 2 + YY // 2) % 2 == 0)] -= 0.9
    s.limb([(461, 260, 1.3), (485, 260, 1.3)], "straw", 0.7)
    # The cart: a bed on two wheels, two rails, and a shaft let down on the grass.
    plank(s, [(430, 276), (568, 276), (568, 284), (430, 284)], 1.0, 71, cast=(2, 7, 1.4))
    for x in (434, 470, 520, 560):
        plank(s, [(x, 262), (x + 5, 262), (x + 5, 285), (x, 285)], 1.1, 72 + x, along="y", cast=(2, 1, 0.8))
    plank(s, [(430, 264), (568, 264), (568, 269), (430, 269)], 1.3, 73, cast=(1, 3, 0.9))
    s.limb([(560, 281, 2.6), (592, 306, 2.3), (630, 334, 2.0)], "wood", 1.4, cast=(0, 6, 1.2))
    s.limb([(622, 324, 1.6), (636, 320, 1.6)], "wood", 0.7)
    wheel(s, 498, 312, 28, 1.0)
    # The bent pole the lantern hangs from.
    s.limb([(450, 284, 1.9), (451, 232, 1.7), (449, 206, 1.5), (442, 194, 1.3), (433, 192, 1.1), (431, 194, 0.9)], "wood", 0.7, cast=(2, 1, 0.8))
    for y in (268, 280):
        s.limb([(447.5, y, 1.0), (453.5, y, 1.0)], "straw", 0.8)


def draw_lantern(s, swing=0):
    """A ship's lantern: brass, a round glass in a cage of rings, made to burn in a gale."""
    s.who, s.ground = 9, 340
    f = Frame(HOOK[0], HOOK[1] + 15, 30, 0)
    turn = math.radians(-9 * swing)
    c, n = math.cos(turn), math.sin(turn)

    def at(pts):
        return [(HOOK[0] + x * c - y * n, HOOK[1] + x * n + y * c, *r) for x, y, *r in pts]

    del f
    s.limb(at([(-3, 5, 0.9), (-3.4, 1.5, 0.9), (0, -1, 0.9), (3.4, 1.5, 0.9), (3, 5, 0.9)]), "ochre", 1.2, rim=0.4)
    s.part(at([(-2.6, 4), (2.6, 4), (3.4, 6.5), (7.4, 10), (7.4, 12), (-7.4, 12), (-7.4, 10), (-3.4, 6.5)]), "ochre", 0.7, 5, smooth=False)
    glass = shape(at([(-6, 12), (6, 12), (6.8, 18), (6, 25), (-6, 25), (-6.8, 18)]), True)
    hx, hy = at([(0, 19.5)])[0]
    d = np.hypot((XX - hx) / 5.2, (YY - hy) / 6.4)
    for edge, col in ((9, "d97f33"), (1.05, "f3a94c"), (0.75, "ffd98a"), (0.42, "fff6d2")):
        s.glow(glass & (d < edge), col)
    for x in (-5.8, 0.2, 5.8):
        s.fix[_line(at([(x, 12), (x * 1.12, 18.5), (x, 25)])) & (np.abs(d) > (0.5 if x == 0.2 else 0))] = rgb("7c4a26" if abs(x) > 1 else "c9843f")
    s.fix[_line(at([(-6.6, 18.5), (6.6, 18.5)])) & (d > 0.6)] = rgb("8f5529")
    s.part(at([(-7, 25), (7, 25), (8, 29), (-8, 29)]), "ochre", 0.6, 4, smooth=False)
    s.stroke(at([(-7, 25.6), (7, 25.6)]), 1.2)


def _line(pts):
    m = np.zeros((H, W), bool)
    for x, y in T.trace(pts):
        m[y, x] = True
    return m


def draw_trunk(s):
    """The open trunk; behind its rim the folded linen, beside it the harp and the rug."""
    s.who, s.ground, s.haze = 0, 342, 0
    # The harp, wrapped to the shoulder and corded; its neck and a few strings still show.
    s.limb([(340, 340, 3), (355, 300, 2.2), (359, 278, 2.0), (357, 273, 1.6)], "sap", 0.8, cast=(6, 3, 1.3))
    s.limb([(357, 276, 2.4), (350, 284, 2.2), (341, 285, 2.0), (332, 284, 2.2), (324, 291, 2.6), (321, 300, 2.8), (322, 322, 3)], "sap", 1.3)
    for k in range(6):
        x = 326 + k * 5
        s.ink([(x, 289 - (k > 4) * 5 + (k == 0) * 2), (x + 1, 314)], "linen", 1.4)
    s.part([(318, 311), (331, 316), (346, 309), (357, 312), (354, 325), (347, 343), (326, 345), (319, 338), (316, 322)], "wool", 0.8, 9, [([(330, 314), (327, 328), (331, 344)], 2, -3), ([(346, 311), (341, 326), (338, 344)], 2.2, 3), ([(318, 320), (336, 326), (354, 318)], 1.6, -2.2)], cast=(6, 3, 1.5))
    s.limb([(317, 324, 1.0), (335, 329, 1.0), (354, 323, 1.0)], "leather", 1.0)
    s.limb([(320, 336, 1.0), (335, 339, 1.0), (350, 335, 1.0)], "leather", 1.0)
    # The lid stands open behind.
    lid = [(247, 312), (250, 290), (254, 284), (310, 283), (314, 289), (314, 312)]
    s.shadow(shape(lid, False), 5, 2, 1.3)
    plank(s, lid, -0.6, 81, (0, -0.1, 1.0))
    for x in (260, 300):
        s.limb([(x, 285, 1.4), (x, 311, 1.4)], "iron", 0.2)
    s.limb([(252, 285, 1.6), (311, 284, 1.6)], "wood", 1.0)
    s.lay(shape([(246, 311), (316, 311), (314, 320), (248, 320)], False), "void", 1, (0, 1, 0))
    for x, w, y, name in ((252, 24, 309, "linen"), (253, 22, 305, "blue"), (280, 30, 310, "teal"), (282, 26, 306, "linen"), (283, 25, 302, "wine")):
        s.part([(x, y - 2), (x + 3, y - 4), (x + w - 3, y - 4), (x + w, y - 2), (x + w, y + 8), (x, y + 8)], name, 0.4, 3, smooth=False, cast=(1, 1, 0.6))
        s.stroke([(x + 1, y + 1), (x + w - 1, y + 1)], -1.0)
    box = plank(s, [(245, 316), (317, 316), (315, 344), (247, 344)], 0.1, 82, cast=(6, 3, 1.5))
    s.stroke([(246, 330), (316, 330)], -1.6, box)
    s.stroke([(246, 331), (316, 331)], 0.7, box)
    for x in (259, 302):
        s.limb([(x, 317, 1.8), (x, 343, 1.8)], "iron", 0.5)
    s.part([(277, 315), (285, 315), (285, 324), (277, 324)], "ochre", 0.9, 2, smooth=False)
    s.stroke([(281, 319), (281, 321)], -3)
    s.limb([(246, 317, 1.3), (316, 317, 1.3)], "wood", 1.2)
    # The rug, rolled and tied, with the old pattern showing at its edge.
    s.ground = 354
    m = s.limb([(300, 354, 6.0), (358, 350, 5.8)], "wine", 0.7, cast=(3, 5, 1.6))
    for x, name in ((314, "ochre"), (317, "blue"), (342, "ochre"), (345, "blue")):
        k = m & (np.abs(XX - x - (YY - 352) * 0.35) < 1.1)
        s.mat[k] = NAMES[name]
    for x in (308, 330, 352):
        s.stroke([(x, 345), (x + 3, 360)], -1.8, m)
    q = np.hypot((XX - 299.5) / 5.2, (YY - 354) / 6.4)
    s.lay(q < 1, "wine", 0.6, (-0.7, 0.2, 0.7))
    a = np.arctan2(YY - 354, (XX - 299.5) * 1.2) / (2 * math.pi)
    s.tone[(q < 1) & ((q * 2.6 + a) % 1 < 0.4)] -= 1.9


# ---------------------------------------------------------------- the elves

GOODBYE, PACKER, LOADER = 1, 2, 3


def small_face(s, f, skin, brow, side=False, eyes="down", mouth=0):
    """A face this far off is a few pixels: lids, brows, the lit nose with its shade, a mouth."""
    way = 1 if f.flip else -1
    if side:
        m = s.part(f(T.PROFILE), skin, 0.4, f.size * 0.42, smooth=False, rim=0.2, flat=0.45)
        x, y = T.lean(f([(-0.27, 0.46)]))[0]
        x, y = round(x), round(y)
        for dx, dy, by in ((0, 0, -2.6), (-way, 0, -2.6), (-2 * way, -1, -1.6), (0, -1, -0.7), (-way, -2, 0.0)):
            s.tone[y + dy, x + dx] += by
        for dx in (0, 1, 2):
            T.dot(s, x - way * (dx - 1), y - 4 + (dx == 0), brow, 0.0, True)
        x, y = T.lean(f([(-0.36, 0.78)]))[0]
        for dx, by in ((0, -2.0), (1, -1.6), (2, -0.8)):
            s.tone[round(y), round(x) - way * dx] += by
        T.blush(s, f, m, -0.16, 0.66)
        return m
    pts = [(x - 0.075 * max(0, y - 0.25) + (0.03 if x < 0 and 0.35 < y < 0.6 else 0), y) for x, y in T.FRONT]
    m = s.part(f(pts), skin, 0.4, f.size * 0.42, rim=0.2, flat=0.45)
    x, y = T.lean(f([(-0.14, 0.47)]))[0]  # the bridge of the nose
    x, y = round(x), round(y)
    for d, wide in ((way, 2), (-way, 3)):  # the far eye, then the near one
        x0 = x + d * 2
        for k in range(wide):
            xx = x0 + d * k
            if eyes == "down":
                s.tone[y + (1 if k < wide - 1 else 0), xx] -= 2.7
            else:
                s.tone[y, xx] -= 2.7
                T.dot(s, xx, y + 1, "dark" if k == (0 if d == way else 1) else "linen", -2 if k == (0 if d == way else 1) else 0, True)
            T.dot(s, xx, y - 4 + (k == wide - 1), brow, 0.5, True)
    for k in range(1, 5):  # lit ridge, shaded side
        s.tone[y + k, x + (way if k > 2 else 0)] += 0.7
        s.tone[y + k, x - way] -= 0.8
    s.tone[y + 5, x + way] -= 1.6
    s.tone[y + 5, x] -= 1.6
    for k, by in ((-1, -1.7), (0, -2.1), (1, -2.1), (2, -1.2)):
        s.tone[y + 8 - (mouth if k in (-1, 2) else 0), x - way * k] += by
    s.tone[y + 9, x] += 0.5
    T.blush(s, f, m, 0.12, 0.66)
    return m


def lean_by(x, y, turn, dx=0):
    T.LEAN[0] = (x, y, turn, dx) if turn or dx else None


def goodbye(s, k):
    """She has shut her door for good, and lays her hand on the tree."""
    s.who, s.ground, s.haze, s.lift = GOODBYE, 324, 0, 0
    lean_by(150, 320, -0.9 * k)
    foot_shade(s, 154, 321, 24, 4)
    T.LEAN[0] = None
    for x in (143, 156):
        s.part([(x - 7, 319), (x - 2, 315), (x + 5, 315), (x + 5, 323), (x - 6, 323)], "leather", -0.2, 3, smooth=False, cast=(2, 1, 1.0))
    lean_by(150, 320, -0.9 * k)
    # The far arm hangs; the near one is raised to the bark.
    gown = [(143, 236), (152, 234), (159, 240), (160, 262), (164, 292), (168, 318), (150, 321), (136, 318), (139, 292), (141, 264), (140, 246)]
    s.part(gown, "slate", 0.0, 12, [([(150, 262), (147, 290), (143, 318)], 2, 3), ([(156, 262), (157, 318)], 2, -3)], cast=(4, 2, 1.2))
    s.limb([(147, 227, 3.6), (150, 236, 4.6)], "pale", -0.7)
    cloak = [(148, 231), (158, 233), (166, 243), (170, 266), (174, 294), (179, 317), (166, 321), (155, 318), (156, 292), (154, 262), (148, 244)]
    s.part(cloak, "plum", 0.2, 10, [([(160, 240), (163, 278), (166, 319)], 2.4, 3.6), ([(155, 244), (159, 284), (160, 318)], 1.8, -3), ([(166, 250), (171, 290), (174, 316)], 1.8, -2.6)], cast=(3, 2, 1.0))
    # Long pale hair down her back, tied low.
    f = Frame(144, 216 + 0.6 * k, 21, -12 - 4 * k)
    small_face(s, f, "pale", "grey", True)
    s.part(f([(-0.34, 0.26), (-0.28, 0.06), (-0.04, -0.06), (0.26, -0.04), (0.48, 0.14), (0.52, 0.5), (0.4, 0.8), (0.24, 0.78), (0.2, 0.5), (0.1, 0.36), (-0.1, 0.26)]), "silver", 0.6, 5, [(f([(-0.16, 0.08), (0.16, 0.16), (0.38, 0.6)]), 1.1, -2)])
    ear(s, f, "pale", True, 0.08)
    s.part([(141, 234), (149, 238), (158, 233), (163, 239), (150, 245), (140, 240)], "plum", 0.7, 4, [([(143, 237), (150, 241), (160, 237)], 1.2, -1.8)])
    s.part([(150, 212), (157, 212), (161, 224), (164, 238), (166, 256), (164, 274), (160, 270), (157, 252), (153, 236), (150, 224)], "silver", 0.2, 5, [([(155, 214), (160, 236), (163, 270)], 1.3, -2.4), ([(158, 216), (163, 244)], 1.0, 1.6)], cast=(2, 2, 0.8))
    s.limb([(157, 256, 1.2), (166, 255, 1.2)], "wine", 0.9)
    s.limb([(150, 243, 4.8), (136, 247, 4.1), (127, 236, 3.4)], "slate", 0.5, [([(138, 242), (136, 252)], 1.4, -2.2)], cast=(1, 3, 1.0))
    T.LEAN[0] = None
    s.limb([(127, 236, 3.5), (125, 233, 3.5)], "linen", 0.3)
    s.limb([(125, 233, 2.1), (122, 228, 1.9)], "pale", 0.5)
    for i in range(4):  # the palm flat, the fingers spread a little on the bark
        s.limb([(121.6, 227.5, 1.3), (116.4 + i * 1.5, 222.6 - (1.6 if i in (1, 2) else 0.4), 0.8)], "pale", 0.9 - 0.6 * (i % 2), rim=0.5)
    s.limb([(122.5, 228, 1.4), (125.4, 224.4, 0.8)], "pale", 0.7, rim=0.4)


def packer(s, k):
    """She kneels and lays the last of the linen in, smoothing each fold."""
    s.who, s.ground, s.haze, s.lift = PACKER, 346, 0, 0
    T.LEAN[0] = None
    skirt = [(196, 306), (212, 303), (226, 312), (238, 326), (243, 340), (236, 347), (214, 348), (190, 349), (172, 347), (168, 340), (178, 330), (188, 318)]
    s.part(skirt, "moss", 0, 13, [([(210, 306), (222, 326), (236, 344)], 2.6, 4), ([(203, 308), (204, 330), (206, 347)], 2.4, -3.6), ([(198, 310), (188, 332), (174, 345)], 2.4, 3.4), ([(214, 316), (222, 346)], 2, -3)], cast=(5, 3, 1.5))
    s.part([(160, 341), (170, 338), (178, 342), (177, 348), (163, 349)], "leather", 0, 3.5, cast=(3, 2, 1.2))
    lean_by(206, 312, 1.3 * k)
    body = [(199, 270), (208, 267), (217, 271), (221, 284), (218, 300), (219, 311), (206, 314), (195, 310), (196, 296), (195, 282)]
    s.part(body, "teal", 0.1, 11, [([(207, 274), (205, 308)], 2, -2.6), ([(214, 278), (212, 306)], 2, 2.6)], cast=(5, 3, 1.1))
    s.limb([(195, 308, 1.5), (207, 311, 1.5), (219, 308, 1.5)], "leather", 0.6)
    s.limb([(208.4, 261, 2.7), (206.4, 270, 3.9)], "fair", -0.9)
    s.stroke([(205, 264), (213, 265.5)], -1.0)  # the shade of the jaw
    f = Frame(213.5, 255, 20.5, 14 + 2 * k, True)
    s.part([(200, 266), (208, 271), (217, 266), (221, 272), (209, 278), (197, 273)], "linen", 0.3, 2.4, smooth=False)
    small_face(s, f, "fair", "chestnut", mouth=1)
    s.part(f([(-0.36, 0.32), (-0.34, 0.08), (-0.08, -0.08), (0.24, -0.06), (0.46, 0.14), (0.5, 0.46), (0.38, 0.76), (0.26, 0.66), (0.24, 0.4), (0.06, 0.2), (-0.16, 0.18)]), "chestnut", 0.5, 5, [(f([(-0.16, 0.06), (0.2, 0.12), (0.4, 0.5)]), 1.1, -2)])
    ear(s, f, "fair", True, 0.2)
    T.plait(s, 201, 266, -0.9, 3.9, 9, "chestnut", 3.2, 0.5)
    # Both arms reach into the trunk with a folded cloth between them.
    hx, hy = 246, 296 + 2.5 * k
    T.LEAN[0] = None
    s.limb([(214, 277, 4.6), (228, 291 + k, 4.2), (hx - 6, hy, 3.4)], "teal", -0.2, cast=(2, 3, 1.0))
    s.part([(hx - 4, hy - 2), (hx + 4, hy - 7), (hx + 24, hy - 6), (hx + 28, hy - 1), (hx + 24, hy + 5), (hx, hy + 6)], "linen", 0.6, 5, [([(hx, hy), (hx + 24, hy - 1)], 1.3, -2.2)], cast=(2, 4, 1.2))
    s.stroke([(hx + 2, hy + 3), (hx + 24, hy + 2)], -1.0)
    s.limb([(203, 278, 5.2), (213, 298 + k, 4.6), (hx - 9, hy + 5, 3.6)], "teal", 0.5, [([(207, 294), (219, 296)], 1.5, -2.4)], cast=(2, 3, 1.1))
    s.limb([(hx - 9, hy + 5, 3.7), (hx - 6, hy + 5, 3.6)], "linen", 0.4)
    hand(s, hx - 3, hy + 5, "fair", -8, 0.72, 0.2, 0.7)


def loader(s, k):
    """He sets a small chest on the cart, close under the lantern."""
    s.who, s.ground, s.haze, s.lift = LOADER, 340, 0, 0
    T.LEAN[0] = None
    foot_shade(s, 384, 339, 26, 4)
    s.limb([(388, 288, 7), (394, 312, 5), (397, 330, 3.8)], "umber", -0.5, cast=(-3, 1, 1.0))
    s.part([(392, 327), (401, 327), (411, 333), (411, 337), (392, 338)], "leather", -0.4, 3.4, smooth=False, cast=(-2, 1, 1.0))
    s.limb([(381, 288, 7.4), (379, 313, 5.4), (374, 333, 4)], "umber", 0.1, [([(374, 308), (386, 311)], 1.4, -2)], cast=(-3, 1, 1.0))
    s.part([(369, 318), (379, 318), (379, 332), (389, 338), (388, 342), (369, 342), (368, 334)], "leather", 0.2, 4, [([(369, 324), (379, 325)], 1.1, -1.8)], smooth=False, cast=(-3, 1, 1.2))
    lean_by(384, 292, 1.2 * k)
    body = [(376, 230), (386, 227), (396, 230), (402, 241), (399, 258), (398, 270), (403, 290), (402, 300), (386, 303), (370, 300), (371, 288), (376, 270), (374, 256), (372, 240)]
    s.part(body, "blue", 0.2, 13, [([(386, 274), (381, 300)], 2.4, 3.6), ([(393, 274), (396, 300)], 2.2, -3.4), ([(380, 236), (383, 266)], 2, -2.2), ([(394, 238), (390, 266)], 2, 2.2)], cast=(-5, 2, 1.1))
    s.limb([(375, 270, 1.8), (387, 273, 1.8), (398, 269, 1.8)], "leather", 0.6)
    s.part([(386, 270), (390, 270), (390, 275), (386, 275)], "ochre", 1.2, 1.5, smooth=False)
    s.limb([(388, 220, 3.8), (386, 230, 5.2)], "tan", -0.6)
    s.part([(377, 227), (386, 232), (396, 226), (400, 233), (387, 240), (374, 234)], "wool", 0.5, 3.4, [([(379, 232), (388, 236), (397, 231)], 1.1, -1.6)])
    f = Frame(390.5, 214.5, 20.5, 8 + 2 * k, True)
    s.part([(380, 207), (386, 210), (385, 220), (381, 231), (376, 240), (374, 234), (376, 218)], "dark", 0.3, 4, [([(381, 206), (378, 234)], 1.1, 2)], cast=(-2, 2, 0.8))
    small_face(s, f, "tan", "dark")
    s.part(f([(-0.37, 0.3), (-0.34, 0.06), (-0.08, -0.08), (0.26, -0.06), (0.48, 0.14), (0.5, 0.5), (0.34, 0.6), (0.24, 0.38), (0.06, 0.2), (-0.16, 0.18)]), "dark", 0.7, 5, [(f([(-0.16, 0.06), (0.2, 0.12), (0.4, 0.44)]), 1.1, -2)])
    ear(s, f, "tan", True, 0.2)
    # The chest, held from below, comes down the last hand's breadth.
    T.LEAN[0] = None
    cy = 250 + 3.5 * k
    s.limb([(396, 236, 5), (409, 251 + k, 4.4), (417, cy + 6, 3.5)], "blue", -0.3, cast=(1, 3, 1.0))
    plank(s, [(414, cy - 8), (446, cy - 8), (446, cy + 9), (414, cy + 9)], 0.2, 91, cast=(1, 3, 1.2))
    s.part([(412, cy - 9), (416, cy - 14), (443, cy - 14), (448, cy - 9), (448, cy - 7), (412, cy - 7)], "wood", 0.9, 4, smooth=False)
    for x in (420, 440):
        s.limb([(x, cy - 13, 1.0), (x, cy + 9, 1.0)], "iron", 0.7)
    s.part([(428, cy - 8), (433, cy - 8), (433, cy - 3), (428, cy - 3)], "ochre", 1.2, 1.5, smooth=False)
    s.limb([(379, 238, 5.6), (390, 259 + k, 5), (408, cy + 9, 3.8)], "blue", 0.6, [([(384, 254), (396, 255)], 1.6, -2.6), ([(398, 256), (402, 266)], 1.2, -1.8)], cast=(1, 4, 1.1))
    s.limb([(408, cy + 9, 3.9), (411, cy + 9.4, 3.8)], "linen", 0.4)
    hand(s, 414, cy + 10, "tan", -6, 0.8, 0.1, 0.6)


# ---------------------------------------------------------------- light

DOORS = {1: (268, 34, 268 - BACK + 8, 62, 1.15), 2: (588, 44, 292 - BACK + 10, 74, 1.1), 3: (480, 12, 248 - BACK + 4, 26, 0.9)}
HOOK = (432, 196)  # where the ship's lantern hangs


def shade(s, burning=(1, 2, 3), swing=0):
    n, p = s.nrm, s.pos
    # The pale gap in the trees is behind everything, so it lights edges; the sky lights tops.
    gap = np.array((392.0, 120.0, -60.0)) - p
    gap /= np.linalg.norm(gap, axis=2, keepdims=True)
    back = np.clip((n * gap).sum(2) + 0.1, 0, 1) * (1 - 0.4 * s.dull)
    sky = 0.12 + 0.12 * np.clip(n[:, :, 1], 0, 1) + 0.05 * n[:, :, 2] + 0.3 * back
    front = 0.07 * np.clip(-0.35 * n[:, :, 0] + 0.5 * n[:, :, 1] + 0.7 * n[:, :, 2], 0, 1)  # open sky behind us
    sky = (sky + front) * np.interp(YY, [0, 70, 200, 330, 360], [0.72, 0.95, 1, 0.95, 0.7])
    people = (s.own > 0)
    glow = np.zeros((H, W))
    for i, (x, up, z, reach, power) in DOORS.items():
        light = power * toward(p, (x, up, z), reach, 0.12, n)
        light = light * smoothstep(-14, 6, p[:, :, 2] - z + 10)  # a door lights only what lies before it
        near = (1 - 0.8 * s.sunless) * (s.own != 9)
        if i in burning:
            glow += light * near
    lx, ly = HOOK[0] + swing * 3, 338 - HOOK[1] - 22
    lantern = 0.95 * toward(p, (lx, ly, 338 - BACK + 4), 44, 0.25, n) * (1 - 0.75 * s.sunless)
    glow += lantern
    glow = glow / (1 + 0.25 * glow)
    sky = sky * np.where(people & (s.own < 9), 1.45, 1.0)
    total = (sky + glow) * (1 - 0.3 * s.dull)
    skin = 0.6 * np.isin(s.mat, [NAMES[k] for k in T.SKINS]) * people
    level = 0.25 * people + skin + 7.9 * np.power(np.maximum(total, 0), 0.66) - 0.35 + s.tone + 0.12 * noise2(H, W, 5, 9, 640)
    cloth = ~np.isin(s.mat, [NAMES[k] for k in T.SKINS])
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), cloth, 1)
    warm = glow / (total + 0.02)
    hue = np.clip(np.floor(warm * 5.4 + 0.1 + 0.25 * noise2(H, W, 5, 8, 641)), 0, 4).astype(int)
    hue = clean(hue, EVERY, 2)
    out = RAMPS[s.mat, hue, idx]
    mist = np.array(MIST, float)[np.clip(np.interp(YY, [0, 90, 200, 236], [3, 4, 5, 6]), 0, 8).astype(int)]
    f = np.floor(s.fog * 8 + 0.5)[:, :, None] / 8 * (1 - 0.6 * np.clip(warm, 0, 1))[:, :, None]
    out = out * (1 - f) + mist * f
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    for i in DOORS:
        if i not in burning:
            k = own & (s.lamp == i)
            out[k] = s.out[k]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


RAMPS = dusk_ramps()

# ---------------------------------------------------------------- the whole picture


def scenery():
    s = Scene(BACK)
    s.lamp, s.out = np.zeros((H, W), int), np.zeros((H, W, 3))
    draw_deep(s)
    draw_far_lights(s)
    draw_ground(s)
    draw_boughs(s)
    draw_trees(s)
    draw_leaves(s)
    draw_plants(s)
    return s


@lru_cache(1)
def stage():
    return scenery()


def paint(pose=(0, 0, 0), swing=0):
    s = copy.deepcopy(stage())
    goodbye(s, pose[0])
    draw_cart(s)
    draw_trunk(s)
    packer(s, pose[1])
    loader(s, pose[2])
    draw_lantern(s, swing)
    draw_front_plants(s)
    return s


# ---------------------------------------------------------------- movement and files

ORDER = [3, 1, 2]  # the far door goes first, then the middle one, then the one by the cart
WHO = ["the elf who says goodbye", "the elf at the trunk", "the elf at the cart"]
LEAF = [["01100", "11110", "00111"], ["00110", "01110", "11000"], ["00000", "11111", "01000"], ["11000", "01110", "00110"]]
FALLS = [  # where each leaf starts and ends, when, and how far it sways
    {"from": [352, 40], "to": [318, 330], "start": 0.0, "seconds": 11, "sway": 12},
    {"from": [214, 66], "to": [196, 300], "start": 2.5, "seconds": 10, "sway": 9},
    {"from": [458, 48], "to": [416, 352], "start": 4.2, "seconds": 12, "sway": 14},
    {"from": [120, 30], "to": [138, 338], "start": 5.6, "seconds": 11, "sway": 10},
    {"from": [392, 44], "to": [366, 300], "start": 7.4, "seconds": 11, "sway": 11},
]


def leaf_cells():
    out = []
    for name in ("d8a24a", "a9b05a"):
        row = []
        for stamp in LEAF:
            c = np.zeros((3, 5, 4), np.uint8)
            for j, line in enumerate(stamp):
                for i, on in enumerate(line):
                    if on == "1":
                        c[j, i] = (*[int(v * (1.0 if j < 2 else 0.62)) for v in rgb(name)], 255)
            row.append(c)
        out.append(row)
    return out


def main():
    names = ("evenglade.png", "evenglade-doors.png", "evenglade-people.png", "evenglade-lantern.png", "evenglade-leaves.png", "evenglade.json")
    draft = "--draft" in sys.argv
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    s = paint()
    pic = shade(s)
    if draft:
        Image.fromarray(pic).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    Image.fromarray(pic).save(OUT / "evenglade.png")
    info = {"picture": "evenglade.png", "note": "Paste each cell at its x and y. Clear pixels leave the picture as it is. Order: doors, people, lantern, leaves."}

    dark = [shade(s, [d for d in DOORS if d not in ORDER[: k + 1]]) for k in range(3)]
    x, y, door_px, cells = T.cells_of([pic, *dark])
    size = sheet([cells[1:]], OUT / "evenglade-doors.png")
    info["doors"] = {"file": "evenglade-doors.png", "cell": size, "x": x, "y": y, "cells": 3, "note": "Each cell holds the doors before it: far tree, middle tree, tree by the cart."}

    rows, places, moved = [], [], []
    states = [[d for d in DOORS if d not in ORDER[:k]] for k in range(4)]  # none out, one, two, all
    for who in range(3):
        poses = [s] + [paint(tuple(k if i == who else 0 for i in range(3))) for k in (1, 2)]
        frames = [[shade(q, on) for q in poses] for on in states]
        px = np.any([(f[k] != f[0]).any(2) for f in frames for k in (1, 2)], 0)
        ys, xs = np.nonzero(px)
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        for other in moved:
            assert not (other & px).any(), "two elves' cells meet"
        moved.append(px)
        row = []
        for f in frames:
            for q in f:
                c = np.dstack([q, np.where(px, 255, 0).astype(np.uint8)])
                c[~px] = 0
                row.append(c[box[1] : box[3], box[0] : box[2]])
        rows.append(row)
        places.append({"row": who, "who": WHO[who], "x": int(box[0]), "y": int(box[1])})
    size = sheet(rows, OUT / "evenglade-people.png")
    info["people"] = {"file": "evenglade-people.png", "cell": size, "frames": 3, "states": 4, "places": places, "note": "Column = doors out (0 to 3) * 3 + frame, so the ground they uncover is lit as the doors are. Play frames 0 1 2 1, about a second and a half each."}

    x, y, px, cells = T.cells_of([pic, shade(paint(swing=1)), shade(paint(swing=-1))])
    gone = [shade(paint(swing=k), []) for k in (0, 1, -1)]
    print("lantern pixels that would still show door light:", int(((gone[1] != shade(paint(swing=1))).any(2) & px).sum()))
    assert not (px & np.any(moved, 0)).any(), "the lantern's cell meets an elf's"
    size = sheet([[cells[1], cells[0], cells[2]]], OUT / "evenglade-lantern.png")
    info["lantern"] = {"file": "evenglade-lantern.png", "cell": size, "x": x, "y": y, "cells": 3, "hook": list(HOOK), "note": "Left, hanging straight, right. Play 0 1 2 1; cell 1 is the picture itself."}

    size = sheet(leaf_cells(), OUT / "evenglade-leaves.png")
    info["leaves"] = {"file": "evenglade-leaves.png", "cell": size, "frames": 4, "rows": 2, "falls": FALLS, "note": "Falling leaves, not in the picture itself. Turn through the frames, about three a second."}
    (OUT / "evenglade.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
