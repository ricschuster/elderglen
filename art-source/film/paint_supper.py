"""Paint shot `supper` of the story film (note 151): Oriel's table in Evenglade.

Writes art-source/film/pictures/supper.png (640x360), supper-fire.png, supper-people.png and supper.json,
which says where each cell goes. Refuses to overwrite them unless given --force; --draft
PATH paints the picture alone.

Every pixel is a material and a tone on its ramp, with a facing and a place (see
evenglade_tools.py). The candles and the hearth then move it along the ramp. The strips are
the same painting done again with one thing changed, so they always fit.
"""

import json
import math
import sys

import evenglade_tools as T
import numpy as np
from evenglade_tools import EVERY, HOUSE, NAMES, OUT, H, W, XX, YY, Frame, Scene, borrow, clean, dot, door, ear, face, hand, leaves, move, noise2, rgb, shape, sheet, smoothstep, toward, vnoise, wood
from PIL import Image

BACK = 226  # where the floor meets the root wall
TABLE = 56  # how high the table top stands over the floor
CX, CY, RX, RY = 322, 240, 172, 36  # the round top
FIRE = (56, 216)  # the foot of the hearth fire
CANDLES = [(228, 233, 15, 1.0), (376, 252, 21, 1.15), (438, 228, 11, 1.0)]  # x, foot on the table, wax, size
ELF_A, DWARF, ORIEL, ELF_B, CARRIER = 1, 2, 3, 4, 5


# ---------------------------------------------------------------- the room in the tree


def draw_wall(s):
    """The hollow of the tree: old smooth wood, its grain drawn up to a crown overhead."""
    s.who = 0
    m = YY < BACK + 4
    up = np.clip((BACK - YY) / BACK, 0, 1)
    fan = (XX - 322) * (1 + 0.55 * up**2) + 9 * vnoise(YY / 46, XX / 70, 11)
    g = vnoise(YY / 60, fan / 7.5, 12)
    g2 = vnoise(YY / 34, fan / 4.4, 13)
    big = vnoise(YY / 50 + 3, fan / 34, 14)
    t = 0.5 * np.sign(big) * (np.abs(big) > 0.3) + 0.55 * (g > 0.42) - 0.5 * (np.abs(g + 0.1) < 0.06) - 0.25 * (g2 < -0.7)
    t = t - 1.3 * up**2.2
    n = np.dstack([-(XX - 322) / 520 - 0.35 * np.clip(big, -1, 1), -0.45 * up, 0 * up + 0.9])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    s.lay(m, "sap", t, n)
    for x, y, r in ((160, 96, 5), (404, 44, 4), (600, 60, 5), (470, 82, 4)):  # knots
        d = np.hypot(XX - x, (YY - y) * 0.62)
        s.tone[d < r] -= 0.9
        s.tone[(d < r * 0.45)] -= 1.0
        s.tone[(d > r) & (d < r + 1.1)] += 0.8


def draw_ribs(s):
    """Living roots stand round the wall and meet above, like the ribs of a boat turned over."""
    s.ground = BACK + 4
    ribs = [
        ([(122, 236, 13), (118, 180, 9), (126, 110, 8), (158, 46, 7), (214, 8, 6), (270, -16, 6)], 1),
        ([(212, 236, 8), (208, 170, 6), (214, 104, 5.5), (236, 46, 5), (276, 2, 5)], 2),
        ([(504, 236, 13), (500, 176, 9.5), (494, 116, 8), (470, 54, 7), (420, 12, 6), (372, -14, 6)], 3),
        ([(426, 236, 7), (432, 160, 5.5), (424, 96, 5), (402, 44, 5), (368, 4, 5)], 4),
        ([(646, 240, 20), (634, 170, 14), (628, 96, 12), (596, 30, 10), (548, -12, 9)], 5),
        ([(-6, 240, 18), (6, 170, 12), (4, 96, 11), (34, 30, 9), (84, -12, 8)], 6),
    ]
    for pts, k in ribs:
        m = wood(s, pts, "bark", 0.35, 100 + 7 * k, 34, 3.6, 0.65, 0.05, cast=(5 if pts[0][0] > 60 else 7, 1, 1.2, 3))
        s.tone[m] -= 1.0 * np.clip((60 - YY[m]) / 60, 0, 1)
        s.pos[m, 2] = 10
    # One root crosses overhead; the pans hang from it.
    rail = [(112, 62, 6), (170, 47, 5), (240, 44, 4.6), (322, 37, 4.2), (400, 43, 4.6), (460, 46, 5), (508, 62, 6)]
    m = wood(s, rail, "bark", 0.6, 160, 30, 3.0, 0.65, 0.06, cast=(1, 7, 1.1, 2))
    s.pos[m, 2] = 26


def pan(s, x, y, r, kind="pan", tone=0.0):
    s.who = 0
    s.limb([(x, y, 0.8), (x, y + 4, 0.8)], "iron", 0.8)
    if kind == "pan":  # a frying pan by its handle
        s.limb([(x, y + 3, 1.3), (x, y + 15, 1.5)], "iron", 0.8, cast=(5, 3, 0.9))
        cy = y + 14 + r
        m = np.hypot(XX - x, YY - cy) <= r
        s.shadow(m, 7, 5, 1.2, 2)
        d = np.hypot(XX - x, YY - cy) / r
        n = np.dstack([(XX - x) / r * 0.6, -(YY - cy) / r * 0.6, 0 * d + 0.7])
        s.lay(m, "copper", tone + 0.1, n)
        s.tone[m & (np.abs(d - 0.82) < 0.05)] -= 1.0
        s.tone[m & (d < 0.8) & (np.hypot(XX - x + r * 0.3, YY - cy + r * 0.3) < r * 0.28)] += 1.4
        s.pos[m, 2] = 24
    else:  # a pot, mouth up, by its bail
        for d in (-1, 1):
            s.limb([(x, y + 4, 0.8), (x + d * r * 0.8, y + 9, 0.8), (x + d * r, y + 15, 0.8)], "iron", 0.8)
        pts = [(x - r, y + 14), (x + r, y + 14), (x + r * 1.02, y + 20), (x + r * 0.86, y + 15 + r * 1.25), (x, y + 17 + r * 1.35), (x - r * 0.86, y + 15 + r * 1.25), (x - r * 1.02, y + 20)]
        m = s.part(pts, "copper", tone, r * 0.8, cast=(7, 5, 1.2))
        s.lay(np.hypot((XX - x) / (r * 1.05), (YY - y - 14.5) / 2.2) <= 1, "copper", tone + 1.4, (0, 0.6, 0.8))
        s.lay(np.hypot((XX - x) / (r * 0.86), (YY - y - 14.7) / 1.2) <= 1, "void", 1, (0, 1, 0))
        s.stroke([(x - r * 0.5, y + 19), (x - r * 0.6, y + 14 + r)], 1.5, m)


def draw_hanging(s):
    s.ground = BACK + 26
    pan(s, 172, 50, 11, "pan")
    pan(s, 200, 49, 8, "pan", 0.3)
    pan(s, 226, 48, 11, "pot")
    pan(s, 262, 46, 7, "pan", 0.2)
    pan(s, 444, 48, 9, "pan", 0.1)
    # Herbs and a string of onions.
    r = np.random.default_rng(170)
    for x, name, n in ((388, "moss", 10), (478, "fern", 9)):
        s.ink([(x, 46), (x, 54)], "straw", 0)
        for k in range(n):
            lean, far = (k - n // 2) * 1.5 + r.uniform(-0.6, 0.6), r.integers(12, 21)
            s.ink([(x + lean * 0.15, 54), (x + lean * 0.5, 60), (x + lean * 1.2, 54 + far)], name, 0.2 + (k % 3) * 0.6 - 0.6)
        s.ink([(x - 1, 56), (x + 1, 56)], "straw", 0.8)
    # The horn of an old carrier, kept polished, on its strap.
    s.ink([(410, 47), (405, 62)], "leather", 0.6)
    s.ink([(410, 47), (420, 60)], "leather", 0.6)
    s.limb([(420, 61, 1.2), (422, 68, 1.6), (415, 74, 2.1), (406, 72, 2.8), (400, 64, 3.8)], "ochre", 0.9, cast=(4, 4, 1.0))
    s.lay(np.hypot((XX - 399) / 4.2, (YY - 62) / 3) <= 1, "ochre", 1.9, (-0.4, 0.7, 0.5))
    s.lay(np.hypot((XX - 399) / 2.8, (YY - 62) / 1.8) <= 1, "void", 1, (0, 0, 1))


def draw_floor(s):
    """Broad flags, worn; and a round rug plaited from old cloth."""
    rows = [226, 232, 240, 251, 265, 283, 306, 334, 370]
    r = np.random.default_rng(180)
    tone, joint = np.zeros((H, W)), np.zeros((H, W), bool)
    wob = 0.8 * noise2(H, W, 3, 17, 181)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        row = (YY + wob >= a) & (YY + wob < b)
        px = 170 / np.maximum(1, YY - 60)
        u = (XX - 320) * px + 0.8 * noise2(H, W, 9, 40, 182 + k)
        edge = -440.0 + r.uniform(0, 40)
        while edge < 440:
            wide = r.uniform(36, 76)
            m = row & (u >= edge) & (u < edge + wide)
            tone[m] = r.choice([-0.6, -0.3, 0, 0.2, 0.5])
            side = m & ((u < edge + px) | (YY + wob < a + 1))
            joint |= side
            tone[m & ~side & (YY + wob < a + 2.1)] += 0.5
            tone[m & ~side & (YY + wob > b - 1.1)] -= 0.5
            edge += wide
    wear = 0.7 * noise2(H, W, 5, 23, 190) + 0.45 * noise2(H, W, 2.2, 8, 191)
    tone += np.where(np.abs(wear) > 0.42, np.sign(wear) * 0.5, 0)
    tone[joint] = -1.7
    pos = np.dstack([XX, 0 * XX, YY - BACK]).astype(float)
    s.lay(YY >= BACK, "flag", tone, (0, 1, 0.12), pos)
    q = np.hypot((XX - 326) / 236, (YY - 309) / 48) + 0.006 * noise2(H, W, 2, 5, 192)
    rug = (q < 1) & (YY >= BACK)
    s.shadow(rug, 0, 2, 1.0, 1)
    ring = np.floor(q * 11).astype(int)
    turn = np.arctan2((YY - 309) * 4.9, XX - 326)
    plait = vnoise((turn + 4) * (2 + ring * 2.6), ring * 5.0, 193) > 0.05
    for k, name in enumerate(("ochre", "wine", "wool", "blue", "wine", "wool", "moss", "wool", "wine", "blue", "wool")):
        m = rug & (ring == k)
        s.lay(m, name, -0.5 + 0.55 * plait, (0, 1, 0.12), pos)
    s.tone[rug & ((q * 11) % 1 < 0.13)] -= 0.8


def draw_hearth(s):
    """A hearth of river stones built in between two roots."""
    s.who, s.ground = 0, BACK + 4
    m = (XX > 6) & (XX < 112) & (YY > 112) & (YY < 236)
    m &= YY > 112 + ((XX - 58) / 54) ** 4 * 14
    s.shadow(m, 6, 0, 1.2, 3)
    door.mat[:] = 0
    door.fill(m, door.STONE, np.zeros((H, W)))
    door.rubble(6, 112, [112, 14, 16, 15, 17, 16, 15, 17, 16], 201, edge=True)
    door.mat[~m] = 0
    borrow(s, m, HOUSE, 8.0)
    s.warmed = np.zeros((H, W), bool)
    # The mouth is a round arch with its own ring of stones.
    d = np.hypot((XX - 58) / 36, (np.minimum(YY, 180) - 180) / 40)
    mouth = (d < 1) & (YY < 234)
    ring = (d >= 1) & (d < 1.24) & (YY < 182)
    a = np.arctan2(180 - YY, (XX - 58) * 1.1)
    k = np.floor(a / math.pi * 9)
    s.lay(ring, "stone", 0.5 + 0.5 * (k % 2) - 0.3 * (k % 3), (0, 0.2, 1))
    s.tone[ring & ((a / math.pi * 9) % 1 < 0.1)] = -1.8
    s.tone[ring & (d < 1.05)] += 0.8
    s.lay(mouth, "stone", -1.6 + 0.6 * (noise2(H, W, 5, 9, 203) > 0.2) - 1.5 * np.clip((190 - YY) / 40, 0, 1), (0, 0.2, 1))
    s.pos[mouth, 2] = 2
    s.warmed |= mouth
    slab = shape([(8, 231), (110, 231), (118, 243), (0, 243)], False)
    s.shadow(shape([(0, 243), (118, 243), (118, 248), (0, 248)], False), 1, 4, 1.4, 2)
    s.lay(slab, "flag", 0.3 + 0.5 * (noise2(H, W, 3, 12, 204) > 0.4), (0, 1, 0.1), np.dstack([XX, 0 * XX + 5, YY - BACK]).astype(float))
    s.lay(shape([(0, 243), (118, 243), (118, 248), (0, 248)], False), "stone", 0.0, (0, 0.2, 1))
    # The mantel is a root laid flat, crowded with crocks.
    b = wood(s, [(-4, 116, 5.4), (40, 111, 5.0), (84, 113, 4.8), (120, 117, 4.4)], "bark", 0.9, 205, 28, 2.8, 0.6, 0.04, cast=(2, 7, 1.4))
    s.pos[b, 2] = 18
    s.ground = BACK + 18
    for x, y, r, h, name in ((20, 108, 7, 16, "clay"), (38, 107, 5, 11, "blue"), (74, 109, 6.5, 13, "linen"), (92, 110, 4.5, 9, "clay")):
        s.part([(x - r * 0.6, y - h), (x + r * 0.6, y - h), (x + r * 0.6, y - h * 0.85), (x + r, y - h * 0.5), (x + r * 0.8, y), (x - r * 0.8, y), (x - r, y - h * 0.5), (x - r * 0.6, y - h * 0.85)], name, 0.4, r * 0.8, smooth=False, cast=(4, 2, 1.0))
        s.limb([(x - r * 0.62, y - h, 1.0), (x + r * 0.62, y - h, 1.0)], name, 1.2)
    # A kettle on its crane, and the logs.
    s.ground = BACK + 6
    s.limb([(24, 152, 1.2), (60, 152, 1.2)], "iron", 0.8)
    s.limb([(58, 152, 0.8), (58, 164, 0.8)], "iron", 1.0)
    s.part([(50, 165), (66, 165), (70, 172), (69, 181), (62, 186), (54, 186), (47, 181), (46, 172)], "iron", 0.4, 9)
    s.limb([(69, 175, 1.6), (74, 171, 1.2), (76, 168, 1.0)], "iron", 0.7)
    for pts, k in (([(32, 226, 3.6), (76, 221, 3.4)], 0), ([(82, 226, 3.8), (38, 220, 3.2)], 0.4), ([(38, 229, 3.4), (78, 229, 3.6)], 0.8)):
        s.limb(pts, "wood", -0.8 + k, rim=0.5)
    s.warmed |= (np.hypot((XX - 58) / 40, (YY - 222) / 14) < 1) & (YY < 234)


def draw_window(s):
    """A knot hole glazed round: outside, the blue wood and the last doors still lit."""
    s.who, s.ground = 0, BACK
    x, y, r = 558, 112, 33
    d = np.hypot(XX - x, YY - y)
    pane = d < r
    v = np.interp(YY, [y - r, y, y + r], [0.4, 2.0, 4.2]) + 0.6 * noise2(H, W, 6, 26, 210)
    tones = np.array([rgb(c) for c in "17213f 1e2c4d 284062 365672 48697f".split()], float)
    idx = clean(np.clip(np.floor(v), 0, 4).astype(int), pane, 2)
    s.fix[pane] = tones[idx[pane]]
    s.own[pane] = 0
    for tx, w, k in ((536, 4, 1), (549, 2, 2), (576, 7, 0), (588, 2, 1), (563, 2, 2)):
        t = (np.abs(XX - tx + 1.2 * np.sin(YY / 9.0)) < w * (1 + 0.8 * np.clip((YY - 124) / 14, 0, 1) ** 2)) & pane & (YY < 136 + k * -2)
        s.fix[t] = tones[np.clip(idx - 2 + (k == 2), 0, 4)[t]]
    s.fix[pane & (YY > 135)] = rgb("22344a")
    s.fix[pane & (YY > 139)] = rgb("1b2a3c")
    for tx, ty, h in ((576, 134, 7), (536, 134, 4), (551, 133, 2)):
        s.fix[(np.abs(XX - tx) < (1.6 if h > 4 else 1)) & (YY <= ty) & (YY > ty - h)] = rgb("ffd48a")
    for q in ([(x, y - r), (x, y + r)], [(x - r, y + 2), (x + r, y + 2)]):
        s.limb([(*p, 1.5) for p in q], "wood", 0.6, only=pane)
    ring = [(x + (r + 4) * math.cos(a), y + (r + 4) * math.sin(a), 5.6) for a in np.linspace(1.2, 1.2 + 2 * math.pi, 26)]
    m = wood(s, ring, "bark", 0.7, 212, 20, 2.8, 0.6, 0.05, cast=(4, 6, 1.2))
    s.pos[m, 2] = 8


def draw_dresser(s):
    """Under the window: a low cupboard with pears, plates and a jug."""
    s.who, s.ground = 0, BACK + 14
    door.mat[:] = 0
    body = [(522, 182), (632, 182), (632, 240), (522, 240)]
    s.shadow(shape(body, False), -5, 3, 1.4, 3)
    for k, x in enumerate((522, 558, 595)):
        door.beam([(x, 186), (x + 37, 186), (x + 37, 238), (x, 238)], 220 + k, 2)
    borrow(s, EVERY, HOUSE, 16.0)
    for x in (558, 595):
        s.stroke([(x, 187), (x, 238)], -2)
    for x in (550, 603):
        s.limb([(x, 208, 1.6), (x, 211, 1.6)], "ochre", 1.0)
    door.beam([(516, 176), (640, 176), (640, 186), (516, 186)], 224, 3, "x")
    borrow(s, EVERY, HOUSE, 20.0, (0, 0.3, 0.9))
    s.tone[(YY >= 176) & (YY < 179) & (XX >= 516) & (s.mat == NAMES["wood"])] += 0.9
    s.ground = BACK + 18
    for k in range(4):  # plates in a stack
        s.limb([(608, 174 - k * 3, 1.5), (630, 174 - k * 3, 1.5)], "linen", 0.6 - (k % 2) * 0.6, cast=(1, 1, 0.8) if k == 0 else None)
    # Pears: "after the pears", some of them say.
    for x, y, t in ((560, 162, 0), (569, 160, 0.4), (578, 162, 0.1), (565, 156, 0.5), (573, 155, 0.2)):
        s.part([(x - 4, y + 2), (x - 2.6, y - 2), (x - 1.2, y - 6), (x + 1.2, y - 6), (x + 2.6, y - 2), (x + 4, y + 2), (x + 2, y + 5), (x - 2, y + 5)], "gold" if t != 0.4 else "leaf", 0.9 + t, 4)
        s.ink([(x, y - 7), (x + 1, y - 9)], "bark", 0)
    s.part([(551, 163), (587, 163), (583, 172), (577, 176), (561, 176), (555, 172)], "blue", 0.6, 7, smooth=False, cast=(-3, 2, 1.0))
    s.limb([(551, 163, 1.2), (587, 163, 1.2)], "blue", 1.5)
    s.part([(528, 156), (540, 156), (539, 161), (543, 168), (541, 176), (527, 176), (525, 168), (529, 161)], "clay", 0.6, 7, smooth=False, cast=(-3, 2, 1.0))
    s.limb([(541, 159, 1.1), (546, 163, 1.1), (543, 171, 1.1)], "clay", 0.6)


# ---------------------------------------------------------------- the table


def seats(s):
    """Under the board, in its shade: stools, boots, and the stump it stands on."""
    s.who, s.lift = 0, 0
    q = np.hypot((XX - CX) / (RX * 0.96), (YY - CY - TABLE) / (RY + 4))
    k = np.clip((1.1 - q) * 3.5, 0, 1)
    s.dull = np.maximum(s.dull, 1.9 * k)
    s.sunless = np.maximum(s.sunless, k)
    s.tone -= 0.8 * k * (YY > BACK)
    s.ground = 288
    for x, name in ((160, "plum"), (180, "plum"), (244, "umber"), (264, "umber"), (398, "moss"), (416, "moss"), (468, "umber"), (488, "umber")):
        y = 288 + (x * 7) % 5
        s.limb([(x, 236, 8), (x + 1, y - 7, 5)], name, -0.6)
        s.part([(x - 6, y - 8), (x + 6, y - 8), (x + 8, y), (x + 5, y + 3), (x - 6, y + 3), (x - 8, y)], "leather", -0.5, 5, cast=(3, 2, 1.0))
    s.ground = 304
    stump = [(306, 262, 25), (304, 284, 21), (304, 299, 25)]
    wood(s, stump, "bark", -0.6, 240, 22, 3.6, 0.9, 0.05, cast=(4, 3, 1.4), only=YY < 306 + 5 * np.sqrt(np.clip(1 - ((XX - 304) / 30) ** 2, 0, 1)))
    legs = np.zeros((H, W), bool)
    for i, pts in enumerate([
        [(286, 288, 2), (278, 298, 6), (262, 304, 4), (246, 306, 1.6)],
        [(322, 288, 2), (334, 298, 6), (352, 304, 4), (372, 307, 1.6)],
        [(300, 292, 2), (298, 306, 7), (290, 316, 4.5), (276, 322, 1.6)],
    ]):
        legs |= wood(s, pts, "bark", -0.7, 250 + i, 18, 3.0, 0.8, 0.06, cast=(2, 3, 1.3))
    s.dull[legs], s.sunless[legs] = 1.5, 0.8


def draw_top(s):
    s.who, s.lift = 0, TABLE
    q = np.hypot((XX - CX) / RX, (YY - CY) / RY)
    top = q <= 1
    rim = ~top & (np.hypot((XX - CX) / RX, (np.maximum(YY - 9, CY) - CY) / RY) <= 1) & (YY >= CY) & (np.abs(XX - CX) <= RX)
    s.shadow(rim, 0, 8, 1.6, 3)
    pos = np.dstack([XX, 0 * XX + TABLE, YY - BACK + TABLE]).astype(float)
    # One slice of a great tree: rings run round it, and three long cracks run in.
    v = q + 0.03 * vnoise(np.arctan2(YY - CY, (XX - CX) * RY / RX) * 3 + 9, q * 3, 260)
    rings = vnoise(v * 21, 0 * v + 4, 261)
    grain = vnoise(v * 48, np.arctan2(YY - CY, (XX - CX) * RY / RX) * 4 + 12, 262)
    t = 0.45 * (rings > 0.25) - 0.5 * (rings < -0.35) + 0.4 * (grain > 0.5) - 0.4 * (grain < -0.55)
    s.lay(top, "wood", 0.2 + t, (0, 1, 0.1), pos)
    for a, n in ((0.5, 0.5), (2.5, 0.42), (5.3, 0.3)):
        s.stroke([(CX + RX * k * math.cos(a), CY + RY * k * math.sin(a)) for k in (1 - n, 1 - n / 2, 0.99)], -1.4, top)
    s.lay(rim, "wood", -0.4 + 0.5 * (noise2(H, W, 9, 3, 263) > 0.35) - 0.5 * (noise2(H, W, 9, 3, 263) < -0.4), np.dstack([(XX - CX) / RX * 0.8, 0 * XX + 0.1, 0 * XX + 0.8]), pos)
    s.tone[top & ~move(top, -1, 0) & (YY > CY)] += 1.3
    s.tone[rim & ~move(rim, -1, 0)] -= 1.2
    s.top = top


def on(s, y):
    s.who, s.lift, s.ground = 0, TABLE, y
    T.LEAN[0] = None


def plate(s, x, y, r, name="clay", food=None, seed=1, tone=0.3):
    on(s, y)
    q = np.hypot((XX - x) / r, (YY - y) / (r * 0.36))
    m = q <= 1
    s.shadow(m, 1, 2, 1.4, 1)
    s.lay(m, name, tone, (0, 0.95, 0.3))
    s.tone[(q > 0.8) & m & (YY < y)] += 0.6
    s.tone[(q > 0.86) & m & (YY > y)] += 1.0
    s.tone[(q > 0.62) & (q < 0.76)] -= 0.8
    if food:
        k = noise2(H, W, 2, 3, seed)
        s.lay(q < 0.66, "umber", 0.8 + 0.9 * (k > 0.2), (0, 1, 0.1))
        s.lay((q < 0.6) & (k > 0.55), "gold", 1.2, (0, 1, 0.1))
        s.lay((q < 0.6) & (k < -0.6), "fern", 1.0, (0, 1, 0.1))


def mug(s, x, y, name="wood", size=1.0, side=1):
    on(s, y)
    w, h = 4.6 * size, 11 * size
    s.limb([(x + side * w, y - h + 2.5, 1), (x + side * (w + 3.4 * size), y - h + 4, 1), (x + side * (w + 3 * size), y - 4, 1), (x + side * w, y - 3, 1)], name, 0.4)
    s.part([(x - w, y - h), (x + w, y - h), (x + w, y - 1), (x + w * 0.6, y + 0.6), (x - w * 0.6, y + 0.6), (x - w, y - 1)], name, 0.4, 4 * size, smooth=False, cast=(2, 2, 1.3))
    s.lay(np.hypot((XX - x) / (w + 0.3), (YY - y + h) / (1.7 * size)) <= 1, name, 1.4, (0, 0.6, 0.8))
    s.lay(np.hypot((XX - x) / (w - 1), (YY - y + h) / size) <= 1, "void", 1, (0, 1, 0))


def candle(s, x, y, tall, size, seed):
    on(s, y)
    q = np.hypot((XX - x) / (8 * size), (YY - y) / (3 * size))
    s.shadow(q <= 1, 0, 2, 1.0, 1)
    s.limb([(x + 7 * size, y, size), (x + 11 * size, y - size, size), (x + 10 * size, y + 2 * size, size), (x + 7 * size, y + size, size)], "copper", 1.0)
    s.lay(q <= 1, "copper", 0.8, (0, 1, 0.2))
    s.tone[(q <= 1) & (q > 0.75) & (YY > y)] += 1.2
    w = 2.2 * size
    m = s.part([(x - w, y - tall), (x + w, y - tall), (x + w, y), (x - w, y)], "wax", 0.8, 3 * size, smooth=False)
    r = np.random.default_rng(seed)
    for side in (-1, 1):  # runs of wax
        n = tall * r.uniform(0.4, 0.8)
        s.limb([(x + side * w, y - tall + 1, 0.9 * size), (x + side * w * 1.1, y - tall + n, 1.2 * size)], "wax", 1.0 - (side > 0) * 0.8)
    s.fix[m & (YY <= y - tall + 2)] = rgb("ffe9b0")
    s.fix[m & (YY == round(y - tall + 3))] = rgb("f7c877")


def draw_supper(s):
    plate(s, 188, 231, 12, "clay", "stew", 3)
    plate(s, 262, 222, 11, "clay", "stew", 5)
    plate(s, 404, 219, 11, "clay", "stew", 7)
    plate(s, 466, 236, 12, "clay", "stew", 9)
    mug(s, 210, 245, "wood", 1.0, -1)
    mug(s, 462, 254, "wood", 1.0)
    # A loaf, cut, with its knife; and a crock of butter.
    on(s, 253)
    d = 172
    s.part([(d + a, b) for a, b in ((236, 246), (242, 239), (258, 238), (268, 243), (269, 250), (262, 254), (240, 254))], "crust", 0.4, 8, cast=(1, 3, 1.4))
    s.lay(np.hypot((XX - d - 240) / 5, (YY - 247.5) / 6.4) <= 1, "wax", 0.5, (-0.5, 0.3, 0.8))
    for x in (d + 250, d + 257):
        s.stroke([(x, 240), (x + 3, 246)], 1.4)
        s.stroke([(x + 1, 240), (x + 4, 246)], -0.9)
    s.limb([(d + 230, 260, 1.2), (d + 238, 259, 1.2)], "wood", 0.4, cast=(0, 1, 1.0))
    s.ink([(d + 239, 259), (d + 250, 260)], "pewter", 1.8)
    for x, y in ((448, 252), (398, 250), (246, 250), (226, 252)):
        for dx, dy in ((0, 0), (3, 1), (5, -1)):
            dot(s, x + dx, y + dy, "crust", 1.6)


def the_place(s):
    """The one plate too many: clean, square to its chair, and nobody's."""
    # The cloth, folded in three, lies left of the plate.
    on(s, 263)
    fold = shape([(291, 256), (309, 255), (307, 265), (287, 266)], False)
    s.shadow(fold, 1, 2, 1.4, 1)
    s.lay(fold, "linen", 1.3, (0, 1, 0.2))
    s.stroke([(290, 259), (308, 258)], -1.1, fold)
    s.stroke([(289, 262), (307, 261.4)], -1.1, fold)
    s.ink([(288, 264), (307, 263)], "wine", 1.0)
    s.stroke([(287, 266), (307, 265)], -1.4, fold)
    x, y, r = 330, 260, 19
    q = np.hypot((XX - x) / r, (YY - y) / (r * 0.36))
    m = q <= 1
    s.shadow(m, 1, 3, 1.6, 1)
    s.lay(m, "linen", 1.0, (0, 0.95, 0.3))
    s.tone[m & (q > 0.86) & (YY > y)] += 1.2
    s.tone[m & (q > 0.9) & (YY < y)] += 0.4
    s.tone[(q > 0.6) & (q < 0.7) & (YY < y)] -= 1.6
    s.tone[(q > 0.6) & (q < 0.7) & (YY >= y)] -= 0.6
    band = (q > 0.77) & (q < 0.84)
    s.mat[band], s.tone[band] = NAMES["blue"], 1.2
    # Spoon and cup.
    s.limb([(355, 256, 0.8), (357, 264, 0.9)], "pewter", 1.6, cast=(1, 1, 1.0))
    s.lay(np.hypot((XX - 354.6) / 2.4, (YY - 254.6) / 2.2) <= 1, "pewter", 2.0, (0, 0.9, 0.4))
    mug(s, 349, 249, "pewter", 1.1)


CHAIR = (284, 336)  # the middle of its foot on the floor


def draw_chair(s):
    """It has been drawn out and turned a little, so that whoever comes need only sit down."""
    s.who, s.lift, s.ground = 0, 0, 342
    a = math.radians(24)
    f, r = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))

    def p(fwd, side, up):
        x, z = fwd * f[0] + side * r[0], fwd * f[1] + side * r[1]
        return CHAIR[0] + x * 1.3, CHAIR[1] + z * 0.42 - up

    seat_h, back_h = 41, 104
    q = [p(a_, b_, 0) for a_, b_ in ((-26, -25), (25, -23), (25, 23), (-26, 25))]
    m = shape([(x + 3, y + 2) for x, y in q], False)
    k = np.clip(T.blur(m.astype(float), 3) * 1.3, 0, 1)
    s.dull, s.sunless = np.maximum(s.dull, 1.7 * k), np.maximum(s.sunless, k)
    s.tone -= 0.8 * k

    def post(fwd, side, top, w, tone, lean=0.0):
        s.limb([(*p(fwd, side, 0), w * 0.8), (*p(fwd, side, seat_h), w), (*p(fwd - lean, side, top), w * 0.9)], "wood", tone, cast=(3, 1, 1.0))

    def rung(a_, b_, up, w=1.5, tone=0.4):
        s.limb([(*p(*a_, up), w), (*p(*b_, up), w)], "wood", tone, cast=(1, 2, 0.9))

    post(-23, -21, back_h, 2.5, 0.4, 7)  # far back post
    post(22, -20, seat_h, 2.3, 0.2)
    rung((-23, -21), (22, -20), 16, 1.4, 0.0)
    rung((-23, -21), (-23, 21), 14, 1.4, 0.1)
    # The back: three bowed slats between the posts.
    for up, h in ((58, 8), (75, 8), (92, 10)):
        ln = 7 * (up - seat_h) / (back_h - seat_h)
        a0, a1, mid = p(-23 - ln, -21, up), p(-23 - ln, 21, up), p(-26 - ln, 0, up + 2.5)
        b0, b1, mib = p(-23 - ln, -21, up - h), p(-23 - ln, 21, up - h), p(-26 - ln, 0, up - h + 1.5)
        m = shape([a0, mid, a1, b1, mib, b0], False)
        s.shadow(m, 3, 2, 1.0)
        g = vnoise(YY / 1.7, XX / 9, 270 + up)
        s.lay(m, "wood", 0.9 + 0.5 * (g > 0.35) - 0.5 * (g < -0.4), (0.72, 0.15, 0.68))
        s.tone[m & ~move(m, 1, 0)] += 1.0
        s.tone[m & ~move(m, -1, 0)] -= 1.0
    # The seat of plaited rush, four triangles that meet in the middle.
    seat = [p(-24, -22, seat_h), p(24, -22, seat_h), p(24, 22, seat_h), p(-24, 22, seat_h)]
    m = shape(seat, False)
    front = shape([seat[3], seat[2], (seat[2][0], seat[2][1] + 5), (seat[3][0], seat[3][1] + 5)], False) | shape([seat[1], seat[2], (seat[2][0], seat[2][1] + 5), (seat[1][0], seat[1][1] + 5)], False)
    s.shadow(m | front, 2, 9, 1.5, 2)
    s.lay(front, "wood", 0.2, (0.2, 0.1, 0.95))
    px, py = (XX - CHAIR[0]) / 1.3, (YY - (CHAIR[1] - seat_h)) / 0.42
    u, v = px * f[0] + py * f[1], px * r[0] + py * r[1]
    side = np.abs(u) > np.abs(v)
    weave = np.where(side, np.abs(u), np.abs(v)) / 3.2
    s.lay(m, "straw", 1.3 + 0.35 * side - 0.9 * (weave % 1 < 0.34), (0, 1, 0.15), np.dstack([XX, 0 * XX + seat_h, YY + seat_h - BACK]).astype(float))
    s.tone[m & (np.abs(np.abs(u) - np.abs(v)) < 1.6)] -= 0.9
    s.tone[front & ~move(front, 1, 0)] += 1.1
    post(-23, 21, back_h, 2.6, 0.9, 7)  # near back post
    post(22, 20, seat_h + 1, 2.5, 0.8)
    rung((-23, 21), (22, 20), 17, 1.5, 0.6)
    rung((22, -20), (22, 20), 12, 1.5, 0.6)
    for side_ in (-21, 21):  # turned knobs
        x, y = p(-30, side_, back_h + 2)
        s.part([(x - 3, y), (x - 2, y - 3), (x + 2, y - 3), (x + 3, y), (x + 2, y + 2.4), (x - 2, y + 2.4)], "wood", 1.1, 3)


# ---------------------------------------------------------------- those at the table

FAR = (6, -9, 0.9, 4)


def sit(s, who, x, turn=0, ground=272):
    s.who, s.lift, s.ground = who, 0, ground
    T.LEAN[0] = (x, 226, turn, 0)


def reach(s, who, x, y, turn=0):
    s.who, s.lift, s.ground = who, TABLE, y
    T.LEAN[0] = (x, 226, turn, 0)


def stool(s, x):
    s.who, s.lift, s.ground = 0, 0, 284
    for dx in (-14, 14):
        s.limb([(x + dx * 0.8, 248, 2.2), (x + dx, 282, 2.0)], "wood", 0.2, cast=(3, 2, 1.0))
    s.part([(x - 20, 243), (x, 240), (x + 20, 243), (x + 20, 249), (x, 252), (x - 20, 249)], "wood", 0.6, 4, cast=(2, 4, 1.2))


def elf_a(s):
    """She leans in to hear, her chin on her hand, already smiling."""
    sit(s, ELF_A, 172, 4)
    f = Frame(176, 126, 26, 4, True)
    body = [(158, 152), (170, 148), (184, 149), (195, 156), (199, 176), (198, 210), (203, 238), (150, 244), (149, 210), (150, 176), (152, 160)]
    s.part(body, "plum", 0.1, 14, [([(172, 156), (170, 210)], 2.4, -2.8), ([(186, 160), (189, 214)], 2.6, 3), ([(160, 160), (158, 220)], 2.2, 2.4)], cast=FAR)
    s.limb([(174, 134, 5.2), (173, 147, 6.8)], "pale", -0.4)
    s.part([(160, 151), (173, 158), (187, 150), (191, 154), (174, 165), (156, 156)], "linen", 0.2, 3, smooth=False)
    # Hair in a plaited crown.
    s.part(f([(-0.3, 0.2), (0.1, -0.1), (0.44, 0.06), (0.52, 0.44), (0.4, 0.74), (0.2, 0.7)]), "blond", 0, 5)
    face(s, f, "pale", 0.5, "open", "smile", "ochre")
    s.part(f([(-0.37, 0.32), (-0.35, 0.08), (-0.1, -0.08), (0.22, -0.07), (0.45, 0.12), (0.48, 0.5), (0.32, 0.46), (0.2, 0.26), (-0.04, 0.17), (-0.22, 0.2)]), "blond", 0.5, 5, [(f([(-0.2, 0.1), (0.14, 0.1), (0.4, 0.4)]), 1.2, -1.8)])
    for i in range(8):
        a = math.radians(196 + i * 20)
        x, y = f([(0.04 + 0.42 * math.cos(a), 0.2 + 0.3 * math.sin(a))])[0]
        s.part([(x - 2.6, y), (x, y - 2.2), (x + 2.6, y), (x, y + 2)], "blond", 0.9 - 0.7 * (i % 2), 2.4)
    ear(s, f, "pale", True, 0.24)


def elf_a_arms(s):
    reach(s, ELF_A, 172, 236, 4)
    s.limb([(156, 160, 6.2), (149, 188, 5.6), (164, 206, 4.8)], "plum", 0.4, [([(143, 184), (157, 186)], 1.6, -2.2)], cast=(2, 5, 1.1))
    s.limb([(164, 207, 4.7), (167, 209, 4.7)], "linen", 0.4)
    hand(s, 170, 211, "pale", 16, 0.85, 0.3, 0.6)
    T.LEAN[0] = None
    s.limb([(198, 164, 5.8), (207, 190, 5.4), (194, 184, 4.6)], "plum", 0.5, [([(200, 186), (213, 187)], 1.5, -2.2)], cast=(1, 4, 1.0))
    s.limb([(193, 183.4, 4.5), (190, 182, 4.4)], "linen", 0.6)
    hand(s, 187, 180, "pale", 206, 0.85, 0.3, 0.7)


def dwarf(s, k):
    """He has a toast to make, and has been making it for some time."""
    sit(s, DWARF, 250, 2)
    f = Frame(250, 140, 28, 3, True)
    s.part(f([(-0.5, 0.5), (-0.46, 0.1), (-0.16, -0.12), (0.2, -0.12), (0.5, 0.12), (0.56, 0.6), (0.44, 0.9), (-0.4, 0.9)]), "chestnut", -0.4, 7, tex=1.2, seed=9, cast=FAR)
    body = [(226, 160), (238, 154), (264, 154), (276, 161), (283, 178), (284, 228), (216, 228), (217, 178)]
    s.part(body, "slate", 0.1, 20, [([(270, 166), (274, 212)], 3, 3.4), ([(230, 166), (226, 212)], 3, -3)], cast=FAR)
    face(s, f, "ruddy", 0.3, "glad", "laugh", "chestnut", 0.06, broad=1.16)
    s.part(f([(-0.46, 0.34), (-0.4, 0.04), (-0.1, -0.1), (0.2, -0.08), (0.44, 0.1), (0.48, 0.42), (0.3, 0.2), (0, 0.17), (-0.26, 0.22)]), "chestnut", 0.5, 4, [(f([(0, 0), (0.3, 0.16)]), 1.2, -1.6)], tex=0.8, seed=11)
    ear(s, f, "ruddy", False, 0.38)
    beard = f([(-0.45, 0.62), (-0.32, 0.76), (-0.1, 0.92), (0.06, 0.92), (0.3, 0.76), (0.44, 0.56), (0.54, 0.9), (0.46, 1.34), (0.22, 1.72), (0.0, 1.86), (-0.24, 1.7), (-0.46, 1.3), (-0.5, 0.9)])
    s.part(beard, "chestnut", 0.6, 9, [(f([(x, 0.9), (x * 1.1, 1.2), (x * 0.5, 1.75)]), 1.1, 2.4 if i % 2 else -2.4) for i, x in enumerate((-0.36, -0.2, -0.05, 0.12, 0.28))], cast=(1, 4, 1.2))
    s.limb([(*p, 1.6) for p in f([(-0.14, 1.56), (0.12, 1.57)])], "copper", 1.4)
    s.part(f([(-0.3, 0.74), (-0.12, 0.68), (-0.02, 0.71), (0.12, 0.68), (0.32, 0.76), (0.4, 0.9), (0.2, 0.8), (-0.02, 0.77), (-0.24, 0.8), (-0.38, 0.88)]), "chestnut", 1.1, 2)
    # The arm with the cup, up over the talk.
    T.LEAN[0] = None
    dx, dy = -1.5 * k, -4 * k
    s.limb([(230, 172, 8.6), (216, 170 + dy * 0.4, 7), (219 + dx, 146 + dy, 5.6)], "slate", 0.4, [([(218, 160), (214, 174)], 1.7, -2.4)], cast=(4, -3, 1.0, 3))
    s.limb([(214 + dx, 143 + dy, 2), (225 + dx, 142 + dy, 2)], "hide", 0.8)
    s.limb([(219 + dx, 140 + dy, 3.3), (219 + dx, 135 + dy, 3.2)], "ruddy", 0.2)
    x, y = 220 + dx, 113 + dy
    s.part([(x - 8, y), (x + 8, y), (x + 7, y + 19), (x - 7, y + 19)], "wood", 0.7, 7, smooth=False, cast=(3, -3, 0.9, 3))
    for j in (4, 15):
        s.limb([(x - 7.6, y + j, 0.9), (x + 7.6, y + j, 0.9)], "copper", 1.2)
    s.part([(x - 9, y), (x - 5, y - 4), (x, y - 3), (x + 5, y - 5), (x + 9, y), (x + 6, y + 3), (x - 5, y + 2)], "linen", 0.7, 2.5)
    hand(s, x - 4, y + 16, "ruddy", -10, 0.95, 0.1, 0.5)


def dwarf_hand(s):
    reach(s, DWARF, 250, 222, 2)
    s.limb([(277, 172, 7.8), (285, 194, 7.2), (276, 209, 6)], "slate", 0.3, [([(276, 190), (293, 192)], 1.8, -2.6)], cast=(2, 4, 1.1))
    s.limb([(275, 211, 5.8), (273, 212, 5.6)], "hide", 0.6)
    s.part([(260, 209), (264, 206), (271, 207), (273, 213), (268, 217), (261, 216), (258, 213)], "ruddy", 0.5, 4, cast=(0, 2, 1.0))
    for j in range(3):
        s.stroke([(260 + j * 1.6, 210 + j * 2.1), (264 + j * 1.6, 210 + j * 1.8)], -1.3)


def oriel(s, k):
    """An old carrier who cannot see an empty plate without filling it."""
    sit(s, ORIEL, 334, 0, 266)
    T.LEAN[0] = (334, 226, -3 - (0, 0.4, 0.8, 1)[k], 0)
    f = Frame(328, 90, 29, -5)
    coat = [(302, 119), (318, 111), (348, 111), (364, 119), (371, 140), (369, 170), (370, 228), (300, 228), (303, 170), (301, 140)]
    s.part(coat, "ochre", 0, 19, [([(357, 124), (358, 210)], 3, 3.2), ([(311, 126), (310, 206)], 3, -2.8)], cast=FAR)
    s.limb([(330, 94, 6.2), (332, 108, 8)], "fair", -0.4)
    # The blue collar of the post, turned up, and its brass buttons.
    s.part([(313, 114), (322, 107), (332, 117), (344, 106), (353, 113), (347, 126), (333, 122), (318, 127)], "blue", 0.5, 4, [([(318, 114), (331, 121), (346, 113)], 1.3, -2)], cast=(1, 3, 0.9))
    apron = [(319, 132), (347, 131), (351, 150), (357, 172), (361, 228), (308, 228), (311, 172), (315, 150)]
    s.part(apron, "linen", 0.3, 11, [([(326, 150), (321, 206)], 2.4, -2.8), ([(343, 150), (347, 208)], 2.4, 2.6), ([(334, 160), (334, 210)], 2, -1.6)], cast=(1, 2, 0.8))
    s.limb([(311, 171, 1.6), (334, 174, 1.6), (357, 171, 1.6)], "linen", 0.9)
    for y in (142, 158):
        for x in (308, 361):
            s.limb([(x, y, 1.6), (x + 0.5, y, 1.6)], "ochre", 2.0)
    # Grey curls, a broad face, and lines that all come from laughing.
    s.part(f([(-0.36, 0.3), (-0.4, 0.02), (-0.12, -0.16), (0.24, -0.15), (0.52, 0.08), (0.56, 0.46), (0.42, 0.72), (0.2, 0.7)]), "silver", -0.5, 5, tex=1.6, seed=31)
    face(s, f, "fair", 0.45, "glad", "laugh", "silver", 0.03, old=True, broad=1.1)
    s.part(f([(-0.42, 0.34), (-0.46, 0.06), (-0.2, -0.17), (0.18, -0.18), (0.5, 0.02), (0.54, 0.4), (0.4, 0.5), (0.28, 0.26), (0.02, 0.17), (-0.22, 0.2)]), "silver", 0.0, 5, tex=1.0, seed=32)
    curls = [(-0.4, 0.3), (-0.42, 0.1), (-0.28, -0.05), (-0.1, -0.13), (0.1, -0.15), (0.28, -0.08), (0.42, 0.06), (0.5, 0.24), (0.5, 0.44), (0.4, 0.58), (-0.24, 0.16), (-0.06, 0.08), (0.12, 0.08), (0.28, 0.16), (0.36, 0.34)]
    for i, (x, y) in enumerate(curls):  # short curls, each its own small round
        x, y = f([(x, y)])[0]
        s.part([(x - 3.4, y), (x - 1, y - 3), (x + 2.4, y - 2.4), (x + 3.4, y + 1), (x + 0.6, y + 3), (x - 2.4, y + 2.4)], "silver", 0.6 - 0.45 * (i % 3), 3, cast=(0, 1, 0.7))
    ear(s, f, "fair", False, 0.32)
    for x, y, a in ((-0.36, 0.52, -1), (0.2, 0.52, 1)):
        s.stroke(f([(x, y + 0.03), (x + a * 0.05, y + 0.08)]), -0.8)


#: How high the dish still is in each of Oriel's cells.
DOWN = (8, 4.5, 1.5, 0)


def oriel_dish(s, k):
    """The big dish comes down in the middle of everything."""
    dy = 2.5 - DOWN[k]
    reach(s, ORIEL, 334, 222, 0)
    T.LEAN[0] = None
    x, y = 326, 208 + dy
    q = np.hypot((XX - x) / 33, (YY - y) / 7.6)
    base = np.hypot((XX - x) / 28, (YY - 221) / 7) < 1
    s.shadow(base & s.top, 2, 3, 1.5, 2)
    if DOWN[k]:  # the dish is still in the air: its shade lies under it too
        s.dull[base & s.top] = np.maximum(s.dull[base & s.top], 0.9 + 0.35 * (np.hypot((XX - x) / 24, (YY - 220) / 5)[base & s.top] < 1))
        s.sunless[base & s.top] = 1
    s.part([(x - 33, y), (x + 33, y), (x + 29, y + 9), (x + 20, y + 14), (x - 20, y + 14), (x - 29, y + 9)], "copper", 0.5, 11, smooth=False)
    s.lay(q <= 1, "copper", 1.5, (0, 0.7, 0.6))
    n1, n2 = noise2(H, W, 2.6, 4, 41), noise2(H, W, 2, 3, 42)
    food = q < 0.87
    s.lay(food, "crust", 0.9 + 0.7 * (n1 > 0.2) - 0.7 * (n1 < -0.4), (0, 0.9, 0.3))
    s.lay(food & (n2 > 0.5), "gold", 1.7, (0, 0.9, 0.3))
    s.lay(food & (n2 < -0.55), "fern", 1.2, (0, 0.9, 0.3))
    s.lay(food & (n1 > 0.6), "wine", 1.6, (0, 0.9, 0.3))
    for ox, oy in ((-12, -3), (3, -5), (15, -2), (-2, 1)):  # dumplings heaped in the middle
        s.part([(x + ox - 6, y + oy + 1), (x + ox - 3, y + oy - 3), (x + ox + 3, y + oy - 3), (x + ox + 6, y + oy + 1), (x + ox + 3, y + oy + 3), (x + ox - 3, y + oy + 3)], "wax", 0.5, 4, cast=(1, 1, 0.8))
    s.stroke([(x - 29, y + 9), (x, y + 11), (x + 29, y + 9)], 0.9)
    # Sleeves pushed up, a cloth in each hand.
    for d, sx, sy, ex, ey in ((-1, 308, 126, 288, 160), (1, 360, 126, 377, 160)):
        hx, hy = x + d * 34, y + 2
        s.limb([(sx, sy, 7.6), (ex, ey + dy * 0.5, 6.6), (ex + d * -1, ey + 8 + dy * 0.6, 6)], "ochre", 0.3, [([(ex - 7, ey - 6), (ex + 7, ey - 3)], 1.7, -2.6), ([(sx - 5, sy + 14), (sx + 6, sy + 16)], 1.5, -1.8)], cast=(2, 4, 1.1))
        s.limb([(ex - 5, ey + 8 + dy * 0.6, 2.6), (ex + 5, ey + 8 + dy * 0.6, 2.6)], "linen", 0.8)
        s.limb([(ex - d, ey + 11 + dy * 0.7, 4.4), (hx, hy - 8, 3)], "fair", 0.3)
        # A folded cloth over the rim, one corner hanging; the hand holds dish and cloth from the outside.
        cloth = [(-10, -5), (-3, -7), (4, -6), (6, 0), (6, 6), (7, 13), (1, 10), (-4, 11), (-8, 7), (-9, 0)]
        s.part([(hx + d * a, hy + b) for a, b in cloth], "blue", 0.5, 4, [([(hx - d * 6, hy - 5), (hx - d * 5, hy + 8)], 1.0, -2), ([(hx + d * 4, hy + 3), (hx + d * 4, hy + 11)], 1.0, 2)], smooth=False, cast=(1, 2, 0.9))
        s.stroke([(hx - d * 8, hy + 5), (hx - d * 4, hy + 9), (hx + d * 1, hy + 8), (hx + d * 6, hy + 11)], 1.2)
        s.limb([(hx, hy - 8, 3), (hx + d * 1.6, hy - 4, 3.7), (hx + d * 2.6, hy + 0.5, 3.2)], "fair", 0.4, cast=(1, 1, 0.6))
        for j in range(4):  # fingers, one under the other, round the side
            yy = hy - 2 + j * 2.4
            s.limb([(hx + d * (4.4 - 0.5 * j), yy, 1.35), (hx - d * 0.5, yy + 1.2, 1.35), (hx - d * (3.6 - 0.6 * j), yy + 1.0, 1.0)], "fair", 0.7 - 0.9 * (j % 2), rim=0.4)
        s.limb([(hx - d * 0.5, hy - 6.4, 1.6), (hx - d * 4.4, hy - 5, 1.35), (hx - d * 7.4, hy - 3.6, 1.1)], "fair", 1.0, rim=0.5)  # the thumb on top


def elf_b(s, k):
    """He has laughed until he has to hold on to the table."""
    sit(s, ELF_B, 408, 5 + 2.5 * k)
    f = Frame(406, 126, 27, 9)
    s.part([(394, 112), (408, 106), (420, 112), (424, 130), (424, 156), (418, 172), (404, 164), (397, 140)], "crow", -0.2, 7, [([(418, 122), (419, 164)], 1.3, 2)], cast=FAR)
    body = [(390, 153), (404, 149), (420, 151), (431, 159), (435, 180), (435, 226), (381, 226), (382, 184), (383, 162)]
    s.part(body, "moss", 0.2, 15, [([(406, 158), (407, 212)], 2.4, -2.6), ([(420, 162), (422, 212)], 2.6, 3), ([(393, 162), (392, 210)], 2.2, 2.4)], cast=FAR)
    s.limb([(407, 134, 5.4), (407, 147, 7)], "tan", -0.5)
    s.part([(393, 151), (407, 160), (421, 151), (425, 155), (408, 168), (389, 156)], "wool", 0.3, 3, smooth=False)
    face(s, f, "tan", 0.4, "glad", "laugh", "crow")
    s.part(f([(-0.4, 0.32), (-0.36, 0.06), (-0.08, -0.09), (0.24, -0.06), (0.45, 0.16), (0.46, 0.52), (0.32, 0.36), (0.14, 0.2), (-0.14, 0.2)]), "crow", 0.6, 5, [(f([(-0.2, 0.06), (0.2, 0.14), (0.4, 0.4)]), 1.2, -2)])
    ear(s, f, "tan", True, 0.27)


def elf_b_arms(s, k):
    turn = 5 + 2.5 * k
    reach(s, ELF_B, 408, 222, turn)
    s.limb([(431, 164, 6.2), (440, 186, 5.6), (424, 178, 4.8)], "moss", 0.4, [([(433, 182), (446, 184)], 1.6, -2.4)], cast=(1, 4, 1.0))
    s.limb([(423, 177.6, 4.7), (420, 176.6, 4.6)], "linen", 0.5)
    hand(s, 417, 176, "tan", 200, 0.9, 0.4, 0.6)
    T.LEAN[0] = None
    s.limb([(386, 164, 6), (381, 189, 5.6), (388, 205, 4.8)], "moss", 0.3, [([(374, 185), (388, 187)], 1.6, -2.4)], cast=(1, 4, 1.0))
    s.limb([(388, 206, 4.7), (390, 208, 4.6)], "linen", 0.5)
    hand(s, 391, 210, "tan", 30, 0.85, 0.5, 0.6)


def carrier(s):
    """The youngest, with the satchel still on: there was no time to take it off."""
    sit(s, CARRIER, 476, -4, 278)
    f = Frame(470, 136, 26, -7)
    body = [(456, 162), (468, 157), (484, 157), (495, 164), (501, 184), (502, 214), (506, 240), (452, 240), (451, 210), (450, 180)]
    s.part(body, "teal", 0.3, 15, [([(489, 170), (492, 220)], 2.6, 3.2), ([(462, 170), (460, 216)], 2.4, -2.8)], cast=FAR)
    s.limb([(473, 145, 5.2), (474, 156, 6.8)], "brown", -0.3)
    s.part([(457, 160), (468, 155), (475, 163), (486, 155), (493, 160), (488, 170), (474, 173), (461, 169)], "gold", 0.6, 4, [([(462, 163), (475, 168), (488, 162)], 1.4, -2)])
    strap = s.part([(456, 164), (462, 162), (504, 224), (498, 229)], "leather", 0.5, 3, smooth=False, cast=(1, 2, 0.8))
    s.stroke([(460, 164), (501, 225)], -0.8, strap)
    s.part([(474, 187), (481, 185), (484, 191), (477, 194)], "ochre", 1.6, 2, smooth=False)
    s.part(f([(-0.4, 0.34), (-0.44, 0.02), (-0.14, -0.16), (0.24, -0.16), (0.52, 0.08), (0.54, 0.5), (0.4, 0.66), (0.2, 0.6)]), "crow", 0, 5, tex=1.6, seed=51)
    face(s, f, "brown", 0.55, "glad", "laugh", "crow", 0.0)
    s.part(f([(-0.42, 0.34), (-0.46, 0.04), (-0.2, -0.17), (0.2, -0.18), (0.5, 0.04), (0.54, 0.44), (0.38, 0.5), (0.26, 0.28), (0.0, 0.17), (-0.24, 0.22)]), "crow", 0.6, 5, tex=2.0, seed=52)
    ear(s, f, "brown", False, 0.27)


def carrier_arms(s):
    reach(s, CARRIER, 476, 240, -4)
    T.LEAN[0] = None
    s.limb([(456, 176, 6), (448, 200, 5.4), (454, 216, 4.6)], "teal", 0.5, [([(441, 196), (455, 198)], 1.5, -2.2)], cast=(2, 4, 1.0))
    s.limb([(454, 217, 4.4), (455, 219, 4.3)], "linen", 0.5)
    hand(s, 455, 222, "brown", 118, 0.75, 0.3, 0.9)
    s.limb([(499, 178, 6.2), (508, 204, 5.6), (490, 221, 4.6)], "teal", 0.3, [([(501, 200), (515, 203)], 1.6, -2.4)], cast=(2, 5, 1.1))
    s.limb([(489, 222, 4.4), (487, 223, 4.3)], "linen", 0.4)
    hand(s, 484, 225, "brown", 158, 0.85, 0.2, 0.7)
    s.ink([(482, 222), (472, 230)], "wood", 1.6)  # the spoon has stopped on its way
    s.ink([(471, 231), (470, 232)], "wood", 2.2)
    # The satchel hangs down by the stool.
    s.who, s.lift, s.ground = CARRIER, 0, 286
    bag = [(494, 226), (524, 224), (528, 232), (527, 254), (520, 260), (498, 261), (491, 254)]
    s.part(bag, "leather", 0.3, 9, cast=(4, 4, 1.5))
    s.part([(493, 226), (525, 224), (529, 232), (526, 244), (510, 248), (494, 245)], "leather", 0.8, 6, cast=(0, 2, 1.0))
    s.part([(507, 243), (514, 243), (514, 251), (507, 251)], "ochre", 1.5, 2, smooth=False)


# ---------------------------------------------------------------- light


def shade(s, flicker=0.0):
    """Candles on the table and the hearth on the left; the corners stay brown and quiet."""
    n, p = s.nrm, s.pos
    glow = np.zeros((H, W))
    for x, y, tall, size in CANDLES:
        spot = (x, TABLE + tall + 6 * size, y - BACK + TABLE)
        glow += 1.0 * size * toward(p, spot, 60, 0.4, n)
    glow = glow / (1 + 0.2 * glow)
    under = smoothstep(TABLE - 2, TABLE - 22, p[:, :, 1]) * (np.hypot((XX - CX) / (RX * 1.15), (YY - CY - TABLE) / (RY * 2.0)) < 1)
    glow = glow * (1 - 0.8 * under) * (1 - 0.7 * s.sunless)
    x, y, w, h = FIRE_BOX
    near = np.minimum(np.minimum(XX - x, x + w - 1 - XX) / 20, np.minimum(YY - y, y + h - 1 - YY) / 16)
    ember = 1.35 * toward(p, (FIRE[0] + 4, 16, 14), 92, 0.25, n) * (1 - 0.6 * s.sunless)
    ember = ember * np.where(s.warmed, 0.62, 1) * (1 + flicker * smoothstep(0.05, 1, near))
    # A little of all that comes back from the wall behind us and finds the chair.
    back = 0.42 * toward(p, (350, 80, 260), 200, 0.4, n) * (1 - 0.45 * s.sunless)
    room = (0.14 + 0.05 * n[:, :, 1] + 0.05 * n[:, :, 2]) * np.interp(YY, [0, 60, 200, 300, 360], [0.6, 0.95, 1.0, 0.9, 0.65])
    total = (glow + ember + back + room) * (1 - 0.2 * s.dull)
    skin = 0.5 * np.isin(s.mat, [NAMES[k] for k in T.SKINS]) * (s.own > 0)
    level = skin + 7.6 * np.power(np.maximum(total, 0), 0.62) - 0.3 + s.tone + 0.12 * noise2(H, W, 7, 11, 640)
    rich = np.isin(s.mat, [NAMES[k] for k in ("plum", "slate", "ochre", "moss", "teal", "blue", "gold", "copper", "clay", "leather", "crust", "chestnut")])
    level = np.where(rich & (level > 5), 5 + (level - 5) * 0.5, level)  # dyed cloth keeps its colour near a flame
    hue = ((glow + ember) * 1.3 + back * 0.9) / (total + 0.02) * 3.4 + 0.45 + 0.08 * noise2(H, W, 6, 9, 641)
    cloth = ~np.isin(s.mat, [NAMES[k] for k in T.SKINS])
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), cloth, 3)
    hue = clean(np.clip(np.floor(hue), 0, 4).astype(int), EVERY, 2)
    out = np.array(T.RAMPS)[s.mat, hue, idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    # A gray fleck where two folds of Oriel's apron cross: it takes the linen on its left.
    for y in range(144, 151):
        for x in range(333, 345):
            if s.mat[y, x] == NAMES["linen"] and out[y, x, 0] - out[y, x, 2] < 65:
                out[y, x] = out[y, x - 1]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


FIRE_BOX = (0, 150, 122, 100)  # x, y, width, height of the hearth's cell

# Half width, height, lean and curl of the three shapes a candle flame takes.
TONGUES = [(2.1, 11, 0.4, 0.3), (1.9, 12.4, -0.8, 0.5), (2.3, 9.8, 0.9, -0.4)]
# Foot, half width, height, lean and curl of each tongue in the hearth, a row for each cell.
HEARTH = [
    [(42, 5, 10, -2, 0.6), (50, 8, 22, -4, 1.0), (59, 10, 30, 3, -1.6), (70, 7, 16, 4, 1.0), (77, 4, 8, 2, -0.5)],
    [(43, 6, 14, 2, -0.6), (53, 10, 28, -4, 1.6), (64, 8, 20, 4, 1.0), (72, 6, 21, -2, -1.2), (78, 4, 7, -1, 0.4)],
    [(41, 5, 11, 1, 0.5), (50, 7, 18, 3, -1.0), (58, 9, 25, -3, 1.5), (68, 9, 27, 3, 1.4), (76, 5, 11, 2, -0.6)],
]


def flames(pic, k):
    out = pic.copy()
    heat = np.zeros((H, W))
    foot = 224
    for bx, wide, tall, lean, curl in HEARTH[k]:
        t = np.clip((foot - YY) / tall, 0, 1)
        mid = bx + lean * t**1.5 + curl * np.sin(t * 5)
        w = wide * np.sqrt(np.clip(1 - t, 0, 1)) * (0.75 + 0.5 * np.sin(np.pi * np.clip(t * 1.6, 0, 1)))
        body = 1 - np.abs(XX - mid) / np.maximum(0.3, w)
        body = np.where((YY <= foot) & (YY > foot - tall), np.clip(body, 0, 1) * (1.15 - 0.75 * t), 0)
        heat = np.maximum(heat, body) + 0.3 * np.minimum(heat, body)
    heat = heat + 0.05 * noise2(H, W, 4, 3, 412 + k) * (heat > 0.05)
    for edge, colour in ((0.06, "b8431b"), (0.2, "e0701f"), (0.38, "f7a02f"), (0.58, "ffcb5c"), (0.9, "fff0b8")):
        out[heat > edge] = rgb(colour)
    r = np.random.default_rng(420)
    for _ in range(26):  # embers under the logs
        x, y = int(r.integers(36, 82)), int(r.integers(223, 231))
        c = ("a83a1a", "d2571f", "f08a2e", "ffc552")[int((r.random() + k * 0.33) % 1 * 4)]
        out[y, x : x + int(r.integers(1, 4))] = rgb(c)
    for i, (x, y, tall, size) in enumerate(CANDLES):
        wide, high, lean, curl = (v * size for v in TONGUES[(k + i) % 3])
        y0 = y - tall
        t = np.clip((y0 - YY) / high, 0, 1)
        mid = x + lean * t**1.4 + curl * np.sin(t * 5)
        w = wide * np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.8 * (1.12 - 0.42 * t)
        body = np.where((YY <= y0) & (YY > y0 - high), 1 - np.abs(XX - mid) / np.maximum(0.42, w + 0.45), -1)
        glow = body * (1.1 - 0.5 * np.abs(t - 0.35))
        for edge, c in ((0.0, "e0701f"), (0.24, "f7a02f"), (0.44, "ffcb5c"), (0.68, "fff0b8")):
            out[glow > edge] = rgb(c)
        out[(np.abs(XX - x) <= 0.5 * size) & (YY <= y0) & (YY > y0 - 2.4 * size)] = rgb("5a2f2a")
    return out


# ---------------------------------------------------------------- the whole picture


def paint(pose=(0, 0, 0)):
    """pose: Oriel's arms, the laughing elf, the dwarf's cup; the first 0 to 3, the others 0 or 1."""
    s = Scene(BACK)
    T.LEAN[0] = None
    draw_wall(s)
    draw_window(s)
    draw_hearth(s)
    draw_ribs(s)
    draw_floor(s)
    draw_dresser(s)
    draw_hanging(s)
    stool(s, 168)
    stool(s, 484)
    oriel(s, pose[0])
    elf_a(s)
    elf_b(s, pose[1])
    dwarf(s, pose[2])
    carrier(s)
    T.LEAN[0] = None
    seats(s)
    draw_top(s)
    draw_supper(s)
    for i, c in enumerate(CANDLES):
        candle(s, *c, 300 + i)
    elf_a_arms(s)
    dwarf_hand(s)
    elf_b_arms(s, pose[1])
    carrier_arms(s)
    oriel_dish(s, pose[0])
    T.LEAN[0] = None
    the_place(s)
    draw_chair(s)
    return s


# ---------------------------------------------------------------- movement and files

WHO = ["Oriel's arms and the dish", "the elf who laughs", "the dwarf's cup"]


def main():
    names = ("supper.png", "supper-fire.png", "supper-people.png", "supper.json")
    draft = "--draft" in sys.argv
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    s = paint()
    pic = flames(shade(s), 0)
    if draft:
        Image.fromarray(pic).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    Image.fromarray(pic).save(OUT / "supper.png")
    info = {"picture": "supper.png", "note": "Paste each cell at its x and y. Clear pixels leave the picture as it is. No flame shares a pixel with anybody, so the fires may keep their own time."}

    burn = [pic] + [flames(shade(s, f), k) for k, f in ((1, -0.14), (2, 0.12))]
    fire_px = np.any([(b != pic).any(2) for b in burn], 0)
    x, y, w, h = FIRE_BOX
    boxes = [("the hearth", x, y, w, h)] + [(f"candle {i + 1}", round(c[0] - 6 * c[3]), round(c[1] - c[2] - 14 * c[3]), math.ceil(12 * c[3]) + 1, math.ceil(15 * c[3]) + 1) for i, c in enumerate(CANDLES)]
    rows, places, seen = [], [], np.zeros((H, W), bool)
    for i, (who, x, y, w, h) in enumerate(boxes):
        k = np.s_[y : y + h, x : x + w]
        seen[k] = True
        rows.append([np.dstack([b[k], np.where(fire_px[k], 255, 0).astype(np.uint8)]) * fire_px[k][:, :, None] for b in burn])
        places.append({"row": i, "who": who, "x": x, "y": y})
    assert not (fire_px & ~seen).any(), "a flame reaches past its cell"
    size = sheet([[c.astype(np.uint8) for c in r] for r in rows], OUT / "supper-fire.png")
    info["fire"] = {"file": "supper-fire.png", "cell": size, "frames": 3, "places": places}

    # Oriel's arm crosses the laughing elf, so the other two are painted for every cell of the dish.
    look = {pose: flames(shade(paint(pose)), 0) for pose in [(k, *a) for k in range(len(DOWN)) for a in ((0, 0), (1, 0), (0, 1))]}
    x, y, px, cells = T.cells_of([look[k, 0, 0] for k in range(len(DOWN))])
    assert not (px & fire_px).any(), "the dish meets a flame"
    rows, places, moved = [cells], [{"row": 0, "who": WHO[0], "x": x, "y": y}], []
    for i, a in ((1, (1, 0)), (2, (0, 1))):
        px = np.any([(look[(k, *a)] != look[k, 0, 0]).any(2) for k in range(len(DOWN))], 0)
        # A sleeve that passes behind a flame gives way to it; that may cost a few pixels, no more.
        print(WHO[i], "gives way to a flame in", int((px & fire_px).sum()), "pixels")
        assert (px & fire_px).sum() < 16 and not any((px & m).any() for m in moved), f"{WHO[i]}: the cell meets another"
        px &= ~fire_px
        moved.append(px)
        ys, xs = np.nonzero(px)
        row = []
        for q in [look[(k, *b)] for k in range(len(DOWN)) for b in ((0, 0), a)]:
            c = np.dstack([q, np.where(px, 255, 0).astype(np.uint8)])
            c[~px] = 0
            row.append(c[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1])
        rows.append(row)
        places.append({"row": i, "who": WHO[i], "x": int(xs.min()), "y": int(ys.min())})
    size = sheet(rows, OUT / "supper-people.png")
    info["people"] = {"file": "supper-people.png", "cell": size, "frames": 2, "dish": {"cells": len(DOWN), "fps": 10, "higher": list(DOWN)}, "places": places, "note": "Row 0: Oriel's dish comes down once and stays (frames 0 1 2 3, then 3); paste it first. Rows 1 and 2: column = 2 * Oriel's frame + own frame. The elf goes 0 1 0 1 at about half a second. The cup goes up, holds, and comes back."}
    (OUT / "supper.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
