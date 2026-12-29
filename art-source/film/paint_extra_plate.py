"""Paint shot `extra-plate` of the story film (note 151): one plate too many.

The end of the table in `four-shares`, close: a laid place, a candle, and a chair pulled
out and turned toward us before the shut door. Writes art-source/film/pictures/extra-plate.png (640x360,
without the plate and the hand that brings it), extra-plate-hand.png, extra-plate-set.png,
extra-plate-shade.png, extra-plate-candle.png and extra-plate.json with their places.
Refuses to overwrite them unless given --force. `--draft PATH` paints one picture with
the plate in place, to look at.

The tools, the timber and the table come from paint_four_shares.py.
"""

import json
import sys

import numpy as np
from PIL import Image

import paint_four_shares as hall
from paint_four_shares import BACK, EVERY, HOUSE, NAMES, OUT, RAMPS, STEPS, H, W, XX, YY
from paint_four_shares import Scene, board, borrow, candle, clean, curve, door, dot, noise2, rgb, shape, smoothstep, timber, toward, trace

HIGH = 150  # the table top over the floor, at this nearer scale
CANDLE = (372, 240, 50, 2.3)  # x, foot, height of the wax, size
PLATE = (226, 263, 62)  # centre and half width
PLATE_WHO, HAND_WHO = 1, 2
START = (-46, -20)  # where the hand comes in, from where it ends

# ---------------------------------------------------------------- the room behind


def draw_wall(s):
    door.mat[:] = 0
    door.fill(YY < BACK, door.COB, 2.7 + 0.5 * noise2(H, W, 17, 30, 701) + 0.4 * noise2(H, W, 6, 10, 702))
    for path in ([(196, 20), (190, 36), (197, 50), (192, 66), (199, 82)], [(192, 66), (182, 74), (179, 84)], [(626, 40), (620, 58), (627, 72)]):
        for x, y in trace(path):
            door.lvl[y, x] = 0
            door.lvl[y, x + 1] = min(5, door.lvl[y, x + 1] + 1)
    low = (YY >= 134) & (YY < BACK)
    door.fill(low, door.STONE, np.zeros((H, W)))
    door.rubble(0, 660, [135, 24, 20, 27, 22, 26], 703)
    borrow(s, EVERY, HOUSE)
    timber(s, [(0, 120), (W, 119), (W, 134), (0, 135)], 704, 5, 2, "x", cast=(3, 7, 1.0))
    hall.draw_night(s, 78, 146, 24, 88)
    timber(s, [(296, 0), (320, 0), (321, BACK), (295, BACK)], 705, 10, 2, cast=(5, 3, 1.1))
    timber(s, [(296, 64), (296, 44), (246, 0), (222, 0)], 706, 9, 2, "x", cast=(4, 6, 1.0))
    draw_door(s)
    draw_pegs(s)


def draw_door(s):
    x0, x1, y0 = 470, 590, 18
    s.ground, s.lift = BACK, 0
    m = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < BACK)
    s.lay(m, "void", 0, (0, 0, 1))
    x = x0
    for i, w in enumerate((25, 22, 27, 21, 25)):
        timber(s, [(x, y0), (x + w - 2, y0), (x + w - 2, BACK), (x, BACK)], 710 + i, 2, 2)
        x += w
    for y in (48, 190):  # long hinges and their nails
        s.limb([(x1 - 2, y, 3), (x0 + 34, y, 2)], "iron", 0.5, cast=(1, 3, 0.9))
        for x in (506, 531, 556, 580):
            dot(s, x, y, "iron", 2.4)
            dot(s, x, y + 1, "iron", -1)
    s.limb([(480, 122, 1.8), (493, 122, 1.8)], "iron", 0.8, cast=(1, 3, 0.9))  # the latch, down
    s.limb([(482, 116, 1.6), (482, 130, 1.6)], "iron", 0.4)
    for i, p in enumerate([
        [(x0 - 16, y0 - 4), (x0, y0 - 4), (x0, BACK), (x0 - 16, BACK)],
        [(x1, y0 - 4), (x1 + 16, y0 - 4), (x1 + 16, BACK), (x1, BACK)],
        [(x0 - 23, -2), (x1 + 23, -3), (x1 + 23, y0 - 1), (x0 - 23, y0)],
    ]):
        timber(s, p, 716 + i, 6, 2, "x" if i == 2 else "y", cast=(4, 4, 1.1))


def draw_pegs(s):
    """Two pegs. The host's hat has one of them; the other is free."""
    s.ground, s.lift = BACK, 0
    timber(s, [(338, 56), (442, 55), (442, 66), (338, 67)], 720, 5, 3, "x", cast=(3, 5, 1.1))
    for x in (364, 418):
        s.limb([(x, 61, 3), (x + 1, 66, 2.8), (x + 1, 71, 3.4)], "wood", 1.4, cast=(5, 6, 1.2))
        s.stroke([(x - 1, 69), (x + 1, 69)], 1.2)
    # The hat hangs by the inside of its crown, so we look at the top of it.
    q = np.hypot((XX - 365) / 17, (YY - 83) / 20.5 + (XX - 365) * 0.004)
    s.shadow(q <= 1, 7, 7, 1.3, 2)
    away = np.dstack([(XX - 365) / 40, (83 - YY) / 40, 0 * XX + 0.9])
    s.lay(q <= 1, "straw", 0.2, away)
    turn = np.arctan2(YY - 83, XX - 365)
    s.tone[(q <= 1) & (np.abs(q - 0.8) < 0.03) & (np.sin(turn * 11) > -0.2)] -= 0.7
    s.tone[(q <= 1) & (q > 0.93) & (np.sin(turn - 0.8) > 0)] -= 1.0
    c = np.hypot((XX - 366) / 9.4, (YY - 82) / 11)
    s.shadow(c <= 1, 3, 3, 1.0, 1)
    s.lay(c <= 1, "wine", 0.5, away)
    s.tone[(c <= 1) & (np.sin(turn - 0.8) > 0.2)] -= 0.9
    s.part([], "straw", 0.5, 7, mask=c <= 0.78)


def draw_floor(s):
    hall.draw_floor(s)
    under = (YY > 300) & (XX < 440)
    s.tone[under] -= (1.1 * smoothstep(446, 400, XX))[under]


# ---------------------------------------------------------------- the chair

SEAT = [(448, 284), (512, 316), (574, 284), (510, 252)]  # front left, front right, back right, back left


def on_seat():
    """Where each pixel lies on the seat, 0 to 1 along the front and toward the back."""
    (ax, ay), (bx, by), _, (dx, dy) = SEAT
    m = np.linalg.inv(np.array([[bx - ax, dx - ax], [by - ay, dy - ay]], float))
    return m[0, 0] * (XX - ax) + m[0, 1] * (YY - ay), m[1, 0] * (XX - ax) + m[1, 1] * (YY - ay)


def spindle(s, a, b, r, tone=0.0, bulge=1.2, cast=None):
    """A turned rail, thicker at its middle, with two scored rings."""
    (ax, ay), (bx, by) = a, b
    mid = ((ax + bx) / 2, (ay + by) / 2)
    s.limb([(ax, ay, r), (*mid, r * bulge), (bx, by, r)], "wood", tone, cast=cast)


def slat(s, y0, y1, high, tone):
    """One bent slat of the back between its two posts."""
    t = (260 - y0) / 150
    (ax, ay), (bx, by) = (511 + 5 * t, y0), (571 + 8 * t, y0 + 25 - 5 * t)
    top = [(ax + (bx - ax) * t, ay + (by - ay) * t - high * np.sin(np.pi * t)) for t in np.linspace(0, 1, 12)]
    low = [(ax + (bx - ax) * t, ay + (by - ay) * t + (y1 - y0) - high * 0.35 * np.sin(np.pi * t)) for t in np.linspace(1, 0, 12)]
    m = s.part(top + low, "wood", tone, 6, smooth=False, flat=0.6, cast=(12, -2, 1.1, 2))
    grain = noise2(H, W, 1.6, 26, 730 + y0)
    s.tone[m] += (0.7 * (grain > 0.42) - 0.7 * (grain < -0.42))[m]


def chair(s):
    """Pulled out and turned to the table, as if whoever it is for had just come in."""
    s.who, s.lift, s.ground = 0, 0, 356
    under = shape([(452, 346), (514, 372), (586, 340), (522, 318)], False) & (YY > BACK)
    s.shadow(under, 18, 6, 1.6, 5)
    s.dull[under] = 1.8
    s.sunless[under] = 1
    s.ground = 330
    s.limb([(511, 262, 4.6), (510, 330, 4.2)], "wood", -0.7)  # far back leg
    spindle(s, (454, 326), (510, 306), 2.4, -0.8)
    s.ground = 342
    spindle(s, (510, 300), (572, 326), 2.4, -0.7)
    s.limb([(572, 290, 5), (577, 350, 4.4)], "wood", -0.2, cast=(10, 3, 1.3))
    spindle(s, (514, 352), (573, 324), 2.6, -0.3)
    # Back posts, raked a little, with a knob on each.
    s.ground = 340
    for x0, y0, x1, y1 in ((511, 260, 516, 104), (572, 288, 580, 126)):
        s.limb([(x0, y0, 5), ((x0 + x1) / 2, (y0 + y1) / 2, 4.6), (x1, y1, 4.2)], "wood", 0.3, cast=(13, -2, 1.1, 2))
        s.limb([(x1, y1 + 1, 3), (x1 + 0.2, y1 - 3, 2.8)], "wood", 0.0)
        s.limb([(x1 + 0.4, y1 - 8, 4.6), (x1 + 0.4, y1 - 9, 4.4)], "wood", 0.6)
        for y in (y1 + 8, y1 + 11):
            s.stroke([(x1 - 4, y), (x1 + 4, y)], -1.3)
    slat(s, 122, 139, 7, 0.5)
    slat(s, 162, 177, 5, 0.3)
    slat(s, 202, 216, 4, 0.1)
    # The rush seat: four triangles of twisted strands that meet at the middle.
    s.ground = 352
    m = shape(SEAT, False)
    s.shadow(m, 0, 8, 1.4, 3)
    u, v = on_seat()
    du, dv = np.abs(u - 0.5), np.abs(v - 0.5)
    across = dv > du
    k = np.where(across, dv, du) * 2
    strand = (k * 9) % 1
    twist = np.sin((np.where(across, u, v) * 17 + np.floor(k * 9) * 0.37) * 2 * np.pi) > 0.7
    tone = 0.5 - 1.2 * (strand < 0.34) + 0.5 * (strand > 0.72) - 0.6 * twist - 0.8 * (np.abs(du - dv) < 0.022) - 0.7 * (k < 0.18)
    pos = np.dstack([XX, 0 * XX + 88, YY - BACK + 88]).astype(float)
    dip = np.dstack([-(u - 0.5) * 0.3, 0 * XX + 0.95, 0.2 + (v - 0.5) * 0.3])
    s.lay(m, "straw", tone, dip, pos)
    front = shape([(446, 283), (512, 315), (576, 283), (577, 291), (512, 325), (446, 292)], False) & ~m
    s.lay(front, "straw", -0.3 - 0.9 * ((XX + YY // 3) % 4 == 0), (-0.45, 0.2, 0.85), pos)
    # Front legs come up through the corners.
    for x, y, foot in ((451, 284, 352), (512, 317, 372)):
        s.limb([(x, y - 2, 5.2), (x, y + 20, 5.4), (x + 1, foot, 4.4)], "wood", 0.4, cast=(8, 3, 1.2))
        s.lay(np.hypot((XX - x) / 5, (YY - y + 4) / 3) <= 1, "wood", 1.4, (0, 0.9, 0.4))
        for yy in (y + 16, y + 19):
            s.stroke([(x - 5, yy), (x + 5, yy)], -1.2)
    spindle(s, (455, 326), (509, 352), 3, 0.3, cast=(3, 5, 1.0))


# ---------------------------------------------------------------- the laid place


def dish(s, x, y, r0):
    """A deep glazed plate: a rolled rim, a blue ring under the glaze, the flame's own shine."""
    s.who, s.ground, s.lift = PLATE_WHO, y, HIGH
    ry = r0 * 0.36
    q = np.hypot((XX - x) / r0, (YY - y) / ry)
    foot = np.hypot((XX - x) / (r0 * 0.98), (YY - y - 5) / (ry * 0.98)) <= 1
    k = r0 / PLATE[2]
    s.shadow(foot | (q <= 1), -5, 5, 2.0, 2, 1)
    nx, nz = (XX - x) / r0, (YY - y) / ry
    s.lay(foot & (YY > y), "glaze", -1.5, np.dstack([nx * 0.6, 0 * XX - 0.1, 0 * XX + 0.7]))
    # The rim leans inward, so its far side faces us and the light.
    slope = np.where(q > 0.62, -0.5, 0.0) + np.where((q > 0.5) & (q <= 0.62), -0.95, 0.0) + np.where(q > 0.94, 0.7, 0.0)
    nrm = np.dstack([nx * slope, 0 * XX + 0.85, nz * slope + 0.15])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    s.lay(q <= 1, "glaze", 0.1, nrm)
    ring = (q > 0.79) & (q < 0.86)
    s.mat[ring] = NAMES["blue"]
    s.tone[ring] += 0.6
    s.tone[(q <= 1) & (q > 0.955) & (YY > y)] += 1.1
    s.tone[(q <= 0.62) & (q > 0.575)] -= 0.9
    s.tone[(q <= 0.52) & (q > 0.49) & (YY > y)] += 0.7
    # Shine: the flame twice, once in the well and once along the rim.
    for wide, high, more in ((17, 4.2, 0.7), (9, 1.9, 1.1)):
        s.tone[np.hypot((XX - x - r0 * 0.2) / (wide * k), (YY - y) / (high * k)) < 1] += more
    turn = np.degrees(np.arctan2(nz, nx))
    s.tone[(q > 0.9) & (q < 0.96) & (np.abs(turn + 24) < 15)] += 2.4
    s.tone[(q > 0.9) & (q < 0.96) & (np.abs(turn - 158) < 9)] += 1.4
    # A chip in the rim, long since worn smooth.
    s.tone[np.hypot((XX - x - r0 * 0.52) / 3, (YY - y - ry * 0.84) / 1.6) < 1] -= 1.6


def eaten(s, x, y):
    """Somebody has eaten already: smears, a crust and a spoon left in a plate of the same set."""
    dish(s, x, y, 33)
    s.own[s.own == PLATE_WHO] = 0
    s.who = 0
    well = np.hypot((XX - x) / 19, (YY - y) / 6.4)
    smear = (well < 1) & (noise2(H, W, 2, 7, 790) + 0.5 * (well - 0.6) > 0.05)
    s.mat[smear] = NAMES["crust"]
    s.tone[smear] = 0.2
    s.limb([(x + 5, y - 1, 2.0), (x + 18, y - 6, 1.5), (x + 38, y - 14, 1.7)], "pewter", 0.5, cast=(-2, 4, 1.4, 1))
    s.part(curve([(x - 7, y + 2), (x - 4, y - 3), (x + 4, y - 4), (x + 8, y - 1), (x + 4, y + 3), (x - 3, y + 5)]), "pewter", 0.6, 4, smooth=False, cast=(-2, 2, 1.2, 1))
    s.part([(x - 13, y + 1), (x - 11, y - 8), (x - 3, y - 10), (x - 1, y - 4), (x - 6, y - 3), (x - 8, y + 2)], "crust", 0.5, 4, tex=0.8, seed=791, cast=(-3, 3, 1.4, 1))
    s.stroke([(x - 8, y + 1), (x - 6, y - 3), (x - 2, y - 4)], 2.2)
    for dx, dy in ((14, 3), (18, 0), (37, 5), (41, 2)):
        dot(s, x + dx, y + dy, "crust", 1.2)


def cup(s, x, y):
    s.who, s.ground, s.lift = 0, y, HIGH
    s.limb([(x + 12, y - 30, 2.6), (x + 22, y - 29, 2.6), (x + 23, y - 16, 2.4), (x + 14, y - 9, 2.2)], "glaze", 0.0, cast=(-3, 4, 1.2))
    body = [(x - 14, y - 38), (x + 14, y - 38), (x + 15, y - 24), (x + 13.5, y - 8), (x + 10, y - 2), (x + 10, y + 1), (x + 5, y + 3), (x - 5, y + 3), (x - 10, y + 1), (x - 10, y - 2), (x - 13.5, y - 8), (x - 15, y - 24)]
    m = s.part(body, "glaze", 0, 14, smooth=False, cast=(-9, 5, 1.8, 2))
    for y0, c in ((30, "blue"), (27, "blue")):
        ring = m & (np.abs(YY - (y - y0 + 3.2 * np.sqrt(np.clip(1 - ((XX - x) / 15.5) ** 2, 0, 1)))) < 0.9)
        s.mat[ring] = NAMES[c]
    # A turned foot, glazed like the rest, with a thin warm line where the board shines back.
    s.stroke([(x - 10, y - 3), (x, y - 0.5), (x + 10, y - 3)], -1.2, m)
    s.stroke([(x - 5, y + 2), (x + 5, y + 2)], 0.9, m)
    s.stroke([(x + 9, y - 22), (x + 9, y - 12)], 2.0, m)
    s.stroke([(x + 10, y - 21), (x + 10, y - 15)], 1.4, m)
    lip = np.hypot((XX - x) / 14.5, (YY - y + 38) / 4.8)
    s.lay(lip <= 1, "glaze", 1.0, (0, 0.6, 0.8))
    s.lay(lip <= 0.84, "glaze", -3.0, (0.5, 0.2, 0.8))
    s.lay((lip <= 0.84) & (YY > y - 37), "glaze", -4.0, (0, 0.6, 0.5))


def cloth(s, x, y):
    """A square of linen folded in three, its stripe on the outside, and the spoon laid across."""
    s.who, s.ground, s.lift = 0, y, HIGH
    whole = [(x - 25, y - 9), (x + 19, y - 13), (x + 30, y + 9), (x - 17, y + 15)]
    s.shadow(shape(whole, False), -4, 5, 1.7, 2)
    for k, (dx, dy, tone) in enumerate(((1, 3, -0.9), (0, 1, -0.2), (0, -2, 0.3))):
        pts = [(px + dx * (1 - k * 0.3), py + dy) for px, py in whole]
        m = shape(pts, False)
        weave = 0.35 * (noise2(H, W, 2, 6, 770 + k) > 0.4)
        s.lay(m, "linen", tone + weave, (0.05, 0.95, 0.2))
        edge = m & ~hall.move(m, -1, 0)
        s.tone[edge] -= 1.2
        s.tone[hall.move(edge, -1, 0) & m] += 0.6
    for off, name in ((0.16, "blue"), (0.23, "blue"), (0.82, "wine")):
        a = (x - 25 + 44 * off, y - 11 - 4 * off)
        b = (x - 17 + 47 * off, y + 12 - 6 * off)
        s.ink([a, b], name, 0.6)
    s.stroke([(x - 23, y - 4), (x + 23, y - 8)], -0.6)
    s.stroke([(x - 23, y - 3), (x + 23, y - 7)], 0.5)
    # The spoon, pewter, its bowl toward the plate's far side.
    a, b = (x - 9, y + 13), (x + 7, y - 13)
    s.limb([(*a, 2.0), (x - 3, y + 3, 1.5), (*b, 1.5)], "pewter", 0.2, cast=(-2, 2, 1.4, 1))
    bowl = curve([(b[0] - 5, b[1] - 3), (b[0] - 3, b[1] - 9), (b[0] + 3, b[1] - 13), (b[0] + 8, b[1] - 11), (b[0] + 7, b[1] - 4), (b[0] + 1, b[1] + 1)])
    m = s.part(bowl, "pewter", 0.4, 5, smooth=False, cast=(-3, 3, 1.4, 1))
    inner = np.hypot((XX - b[0] - 1.6) / 4.2, (YY - b[1] + 6) / 4.4) <= 1
    s.nrm[inner & m] = (-0.35, 0.8, -0.1)
    s.tone[inner & m] -= 0.8
    s.stroke([(b[0] + 5, b[1] - 9), (b[0] + 6, b[1] - 5)], 1.8, m)


def bread(s, x, y):
    """The heel of a loaf, cut side to the light."""
    s.who, s.ground, s.lift = 0, y, HIGH
    crust = [(x - 30, y - 10), (x - 26, y - 23), (x - 12, y - 30), (x + 6, y - 29), (x + 20, y - 23), (x + 24, y - 10), (x + 20, y + 2), (x - 4, y + 5), (x - 24, y + 1)]
    m = s.part(crust, "crust", 0.1, 16, [([(x - 16, y - 27), (x - 10, y - 14)], 2.4, 3), ([(x - 6, y - 29), (x, y - 16)], 2, -2.6)], tex=0.9, seed=780, cast=(-8, 5, 1.9, 2))
    flour = m & (noise2(H, W, 2, 4, 781) > 0.45) & (YY < y - 12)
    s.tone[flour] += 1.0
    q = np.hypot((XX - x - 14) / 12.5, (YY - y + 11) / 15.5 + (XX - x - 14) * 0.012)
    s.lay(q <= 1, "crust", 0.4, (0.6, 0.3, 0.7))
    holes = noise2(H, W, 1.8, 2.4, 782)
    s.lay(q <= 0.86, "wax", 0.0 - 1.1 * (holes > 0.42) + 0.5 * (holes < -0.45), (0.6, 0.3, 0.7))
    for dx, dy, big in ((31, 5, 1), (37, 1, 0), (27, 9, 0), (42, 8, 1), (34, 11, 0), (-34, 6, 0)):
        for i in range(2 + big):
            dot(s, x + dx + i, y + dy, "crust", 1.4 - i * 0.5)
        dot(s, x + dx, y + dy + 1, "wood", -2)


def wax(s):
    """The candle has burnt a good while: wax down its side and in its dish."""
    x, y, tall, k = CANDLE
    s.who, s.ground, s.lift = 0, y, HIGH
    s.limb([(x + 15, y - 2, 2), (x + 25, y - 6, 2), (x + 32, y - 3, 2), (x + 30, y + 3, 2), (x + 17, y + 3, 2)], "iron", 0.4, cast=(2, 3, 1.4, 1))
    candle(s, x, y, tall, 790, k)
    s.ground, s.lift = y, HIGH
    for dx, a, b, r in ((-5, 0.02, 0.62, 1.7), (-2.4, 0.04, 0.36, 1.5), (3.6, 0.02, 0.48, 1.8), (5, 0.1, 0.9, 1.5)):
        s.limb([(x + dx, y - tall * (1 - a), r * 0.8), (x + dx, y - tall * (1 - b), r)], "wax", 0.4, rim=0.8)
        s.limb([(x + dx, y - tall * (1 - b), r * 1.25), (x + dx, y - tall * (1 - b) + 1, r * 1.2)], "wax", 0.8, rim=0.8)
    s.part([(x - 11, y + 1), (x - 5, y - 3), (x + 6, y - 2), (x + 11, y + 1), (x + 5, y + 4), (x - 6, y + 4)], "wax", 0.0, 3)
    s.limb([(x - 4.4, y - 3, 2), (x + 4.4, y - 3, 2)], "wax", 0.4)
    top = np.hypot((XX - x) / 5.4, (YY - y + tall) / 2) <= 1
    s.fix[top] = rgb("ffe39a")
    s.fix[np.hypot((XX - x) / 3, (YY - y + tall) / 1.1) <= 1] = rgb("fff6d0")


# ---------------------------------------------------------------- the hand


def fingers(s, loose=False):
    """What goes under the plate, so painted before it."""
    s.who, s.ground, s.lift = HAND_WHO, 276, HIGH
    drop = 5 if loose else 0
    for k, pts in enumerate((((152, 270), (166, 276), (180, 280)), ((148, 274), (160, 281), (175, 282)), ((141, 278), (153, 289), (169, 289)))):
        (x0, y0), (x1, y1), (x2, y2) = pts
        m = s.limb([(x0, y0, 5.2), (x1, y1 + drop * 0.6, 4.7), (x2 - 3, y2 + drop, 4.3), (x2, y2 + drop, 2.8)], "fair", 0.1, cast=(0, 2, 0.8, 1))
        s.stroke([(x1 - 3, y1 + 5 + drop * 0.6), (x2 - 1, y2 + 4 + drop)], -1.4, m)  # its underside
        s.stroke([(x1 - 2, y1 - 2 + drop * 0.6), (x1 + 5, y1 - 2 + drop * 0.8)], 0.9, m)
        if k:  # the dark between it and the finger behind
            s.ink([(x0 + 8, y0 + 1), (x1 + 1, y1 - 5 + drop * 0.6), (x2 - 2, y2 - 5 + drop)], "wood", -1.6)


def hand_and_sleeve(s, loose=False):
    """A small square hand, a turned linen cuff and a mended wool sleeve."""
    s.who, s.ground, s.lift = HAND_WHO, 282, HIGH
    s.limb([(112, 278, 9), (128, 274, 9.4), (146, 270, 11.4), (151, 270, 9.6), (156, 271, 6.4)], "fair", 0.2, [([(150, 262), (138, 266)], 2, -1.2)], cast=(-3, 8, 1.6, 3))
    for x, y in ((152, 266), (149, 272), (143, 277)):  # knuckles
        s.stroke([(x - 1, y + 1), (x + 1, y)], 0.8)
    up = -4 if loose else 0
    s.limb([(136, 262, 6.4), (150, 255 + up, 5.2), (162, 252 + up, 4.9), (172, 254 + up, 4.0)], "fair", 0.5, cast=(1, 4, 1.4, 1))
    s.stroke([(160, 249 + up), (161, 252 + up), (160, 255 + up)], -0.6)
    s.part([(168, 250 + up), (174, 250 + up), (176, 253 + up), (172, 255 + up), (168, 253 + up)], "pale", 1.3, 2)  # the nail
    s.stroke([(140, 268), (147, 262)], -1.0)
    s.ground = 300
    sleeve = [(-12, 272), (20, 262), (52, 257), (84, 258), (103, 263), (109, 276), (106, 291), (90, 300), (62, 310), (30, 326), (-12, 344)]
    folds = [([(92, 258), (82, 276), (84, 300)], 4, 5), ([(72, 257), (60, 280), (64, 308)], 4, -5), ([(46, 258), (44, 286), (52, 312)], 5, 6), ([(24, 262), (18, 292), (28, 324)], 4.5, -5.5), ([(4, 268), (0, 300), (6, 334)], 5, 5)]
    m = s.part(sleeve, "moss", 0.1, 24, folds, cast=(-4, 12, 1.8, 4))
    patch = s.part([(30, 284), (50, 279), (56, 298), (37, 305)], "rust", 0.0, 4, smooth=False, mask=shape([(30, 284), (50, 279), (56, 298), (37, 305)], False) & m)
    for x, y in ((32, 281), (38, 280), (44, 278), (52, 283), (55, 290), (52, 301), (45, 304), (38, 306), (33, 298), (30, 291)):
        s.ink([(x, y), (x + 1, y + 1)], "linen", 0.2)
    assert patch.any()
    cuff = [(92, 257), (108, 260), (118, 266), (121, 277), (118, 289), (106, 297), (94, 299), (98, 280)]
    s.part(cuff, "linen", 0.1, 9, [([(104, 260), (108, 278), (104, 296)], 2.4, -3), ([(113, 264), (115, 278), (112, 292)], 2, 2)], cast=(4, 4, 1.4, 1))
    s.stroke([(118, 267), (120, 277), (117, 288)], -0.9)


# ---------------------------------------------------------------- light


def shade(s):
    n, p = s.nrm, s.pos
    x, y, tall, k = CANDLE
    spot = (x, HIGH + tall + 13, y - BACK + HIGH)
    glow = 1.5 * toward(p, spot, 118, 0.32, n)
    glow = glow / (1 + 0.28 * glow)
    behind = smoothstep(60, 12, p[:, :, 2]) * smoothstep(4, 30, p[:, :, 1])
    glow = glow * (1 - 0.5 * behind * smoothstep(330, 480, XX)) * (1 - 0.72 * s.sunless)
    glow = glow * (1 - 0.8 * smoothstep(HIGH - 4, HIGH - 40, p[:, :, 1]) * smoothstep(470, 400, XX))
    rest = 0.3 * toward(p, (120, 260, 420), 330, 0.35, n)  # the other candles, down the table
    room = 0.09 + 0.05 * n[:, :, 1] + 0.04 * n[:, :, 2]
    room = room * np.interp(XX, [0, 100, 480, 640], [0.8, 1, 0.95, 0.6]) * np.interp(YY, [0, 60, 300, 360], [0.7, 1, 1, 0.75])
    total = (glow + rest + room) * (1 - 0.2 * s.dull)
    skin = 0.8 * np.isin(s.mat, [NAMES["fair"], NAMES["pale"]])
    level = 7.4 * np.power(np.maximum(total, 0), 0.62) - 0.3 + s.tone + skin + 0.12 * noise2(H, W, 7, 11, 810)
    hue = (glow * 1.3 + rest * 0.7) / (total + 0.02) * 3.4 + 0.3 + 0.2 * noise2(H, W, 6, 9, 811)
    idx = np.clip(np.floor(level), 0, STEPS - 1).astype(int)
    idx = clean(idx, s.own == 0, 2)
    out = np.array(RAMPS)[s.mat, np.clip(np.floor(hue), 0, 4).astype(int), idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the picture and its files


def paint(plate=True, hand=True):
    s = Scene()
    s.table = HIGH
    hall.LEAN[0] = None
    draw_wall(s)
    draw_floor(s)
    chair(s)
    s.who, s.lift, s.ground = 0, 0, 360
    timber(s, [(372, 318), (400, 318), (398, 362), (376, 362)], 740, 150, 1)
    board(s, -80, 408, 214, 306, 26, 741, 17, 4)
    eaten(s, 15, 235)
    bread(s, 122, 236)
    wax(s)
    cup(s, 314, 240)
    cloth(s, 332, 279)
    if hand:
        fingers(s, not plate)
    if plate:
        dish(s, *PLATE)
    if hand:
        hand_and_sleeve(s, not plate)
    return s


FLAME = [(CANDLE[0], CANDLE[1] - CANDLE[2], CANDLE[3])]


def cut(pic, m, box):
    x0, y0, x1, y1 = box
    out = np.dstack([pic, np.where(m, 255, 0).astype(np.uint8)])
    out[~m] = 0
    return out[y0:y1, x0:x1]


def side_by_side(cells, name):
    Image.fromarray(np.concatenate(cells, 1)).save(OUT / name)


def main():
    names = ["extra-plate.png", "extra-plate.json"] + [f"extra-plate-{k}.png" for k in ("hand", "set", "shade", "candle")]
    draft = "--draft" in sys.argv
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    both = paint()
    lit = shade(both)
    if draft:
        Image.fromarray(hall.flames(lit, 0, FLAME)).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    bare = shade(paint(False, False))
    laid_scene, empty_scene = paint(True, False), paint(False, True)
    laid, empty = shade(laid_scene), shade(empty_scene)
    Image.fromarray(hall.flames(bare, 0, FLAME)).save(OUT / "extra-plate.png")
    # One box for all: everything that the hand, the plate or their shade changes.
    change = [(a != bare).any(2) for a in (lit, laid)] + [empty_scene.own == HAND_WHO]
    ys, xs = np.nonzero(np.any(change, 0))
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    x0, y0, x1, y1 = box
    side_by_side([cut(lit, both.own > 0, box), cut(empty, empty_scene.own == HAND_WHO, box)], "extra-plate-hand.png")
    side_by_side([cut(lit, change[0], box), cut(laid, change[1], box)], "extra-plate-set.png")
    # The shade the plate drags along the board while it is still in the air.
    dark = change[0] & (both.own == 0)
    fall = (bare.astype(float).sum(2) - lit.astype(float).sum(2)) / np.maximum(1, bare.astype(float).sum(2))
    under = both.own > 0
    alpha = np.where(dark, np.clip(fall, 0, 0.7) * 200, 0) + np.where(under, 90, 0)
    shadow = np.dstack([np.full((H, W, 3), rgb("17101f"), np.uint8), (np.round(alpha / 30) * 30).astype(np.uint8)])
    Image.fromarray(shadow[y0:y1, x0:x1]).save(OUT / "extra-plate-shade.png")
    info = {
        "picture": "extra-plate.png",
        "note": "The picture has no plate and no hand. Move the shade and hand cell 0 from start to end, then show set cell 0 (hand and plate at rest), then set cell 1 (the plate alone) with hand cell 1 drawn back to start.",
        "hand": {"file": "extra-plate-hand.png", "cell": [x1 - x0, y1 - y0], "cells": 2, "start": [x0 + START[0], y0 + START[1]], "end": [x0, y0]},
        "set": {"file": "extra-plate-set.png", "cell": [x1 - x0, y1 - y0], "cells": 2, "x": x0, "y": y0},
        "shade": {"file": "extra-plate-shade.png", "cell": [x1 - x0, y1 - y0], "cells": 1, "start": [x0 + START[0], y0 + 4], "end": [x0, y0]},
        "candle": hall.flame_strip(bare, FLAME, OUT / "extra-plate-candle.png"),
    }
    (OUT / "extra-plate.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
