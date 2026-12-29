"""Paint shot `plates` of the story film (note 151): the stranger does the washing up.

Writes art-source/film/pictures/plates.png (640x360), plates-stack.png (13 cells, the clean stack growing),
plates-people.png (3 cells: her washing arms and the cook's drying), plates-steam.png (3 clear
cells) and plates.json, which says where each cell goes. Refuses to overwrite them unless
given --force. With --draft PATH it only saves the picture there.

Method and brushes are the kitchen's: a material and a tone at every pixel, with a facing and
a place in the room, and the lamps light them all by one rule. The strips are the same
painting done again with one thing moved, so they always fit.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_doorsill as door  # noqa: E402
import paint_kitchen as kit  # noqa: E402
from paint_kitchen import CLOTHS, FRONT, HOUSE, NAMES, PROFILE, SKINS, Frame, hand, shape, smoothstep, toward, trace  # noqa: E402
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
EVERY = np.ones((H, W), bool)
BACK = 262  # the row where this room's floor meets its back wall

if "post" not in NAMES:  # the post carriers' cloth, the same as on the bridge
    kit.material("post", kit.cloth_ramp("8a4a38"), 0.28)
    kit.material("cream", kit.cloth_ramp("e6d8b8"), 0.28)
    kit.material("grizzle", kit.cloth_ramp("aaa39f"), 0.24)
    kit.material("gown", kit.cloth_ramp("5b6272"), 0.24)
    kit.material("clay", kit.cloth_ramp("c9b697"), 0.24)

# ---------------------------------------------------------------- faces, in their few telling pixels


def dot(s, x, y, name, tone):
    x, y = round(x), round(y)
    if 0 <= x < W and 0 <= y < H:
        s.mat[y, x], s.tone[y, x] = NAMES[name], tone


def blush(s, f, m, x, y):
    cx, cy = f([(x, y)])[0]
    k = m & (np.hypot((XX - cx) / 1.25, YY - cy) < f.size * 0.085)
    s.mat[k & np.isin(s.mat, [NAMES[n] for n in ("fair", "pale", "tan")])] = NAMES["ruddy"]


def side_face(s, f, skin, brow="dark", old=False, mood="calm", shift=0.0):
    """A profile toward the frame's left, eyes cast down; shift turns it farther from us."""
    pts = [(x * (1 - shift * 0.35) - shift * 0.06 if x < 0 else x, y) for x, y in PROFILE]
    m = s.part(f(pts), skin, 0.55, f.size * 0.42, smooth=False, rim=0.3, flat=0.5)
    blush(s, f, m, -0.2, 0.67)
    s.stroke(f([(-0.36, 0.47), (-0.3, 0.5), (-0.2, 0.47)]), -3.0, m)
    s.stroke(f([(-0.32, 0.41), (-0.2, 0.4)]), -0.8, m)
    s.ink(f([(-0.38, 0.32), (-0.28, 0.28), (-0.17, 0.3)]), brow, -0.7)
    s.stroke(f([(-0.43, 0.66), (-0.37, 0.62)]), -1.2, m)
    up = 0.03 if mood == "calm" else 0.0
    s.stroke(f([(-0.42, 0.765), (-0.35, 0.77), (-0.28, 0.77 - up)]), -1.8, m)
    if old:
        s.stroke(f([(-0.3, 0.64), (-0.26, 0.73)]), -0.8, m)
    return m


def front_face(s, f, skin, yaw=0.5, eyes="open", mouth="smile", brow="dark", broad=1.05, look=0):
    """A head turned from us by yaw toward the frame's left. Look -1 lifts the eyes."""
    pts = []
    for x, y in FRONT:
        x = x * broad - yaw * 0.13 * max(0, y - 0.25)
        if x < 0 and 0.35 < y < 0.6:
            x += yaw * 0.05
        pts.append((x, y))
    m = s.part(f(pts), skin, 0.5, f.size * 0.42, rim=0.3, flat=0.5)
    c = -0.24 * yaw
    way = 1 if f.flip else -1
    blush(s, f, m, c - 0.21, 0.66)
    blush(s, f, m, c + 0.25, 0.66)
    for x, wide in ((c - 0.18 * (1 - 0.3 * yaw), 3 if yaw < 0.55 else 2), (c + 0.19, 3)):
        ex, ey = (round(v) for v in f([(x, 0.47)])[0])
        if eyes == "glad":
            for k in range(wide + 1):
                dot(s, ex + k - (wide + 1) // 2, ey + (0 if 0 < k < wide else 1), "dark", -2.8)
        for k in range(wide):
            px = ex + k - wide // 2
            if eyes != "glad":
                dot(s, px, ey - 1, "dark", -2.6)
                dot(s, px, ey, "linen", 0.6)
                dot(s, px, ey + 1, "linen", 0.2)
        if eyes != "glad":
            for dy in (0, 1) if look >= 0 else (0,):
                dot(s, ex + (way if wide > 2 else (way < 0) * -1), ey + dy, "dark", -3)
                dot(s, ex + (0 if wide > 2 else (way < 0) * -1), ey + dy, "dark", -2.6)
        s.ink(f([(x - 0.08, 0.31), (x, 0.28), (x + 0.09, 0.31)]), brow, -0.5)
    n = c - 0.05 * yaw
    s.stroke(f([(n + 0.01, 0.48), (n - 0.02, 0.62)]), 0.9, m)
    s.stroke(f([(n - 0.05, 0.6), (n - 0.06, 0.65), (n + 0.02, 0.65)]), 0.9, m)
    s.stroke(f([(n + 0.08, 0.6), (n + 0.09, 0.66)]), -1.0, m)
    s.stroke(f([(n - 0.07, 0.69), (n + 0.07, 0.69)]), -1.7, m)
    x = c * 1.05
    if mouth == "laugh":
        s.part(f([(x - 0.14, 0.76), (x + 0.15, 0.75), (x + 0.09, 0.88), (x - 0.08, 0.88)]), "wine", -2.4, 1, smooth=False, rim=0)
        s.ink(f([(x - 0.1, 0.77), (x + 0.1, 0.76)]), "linen", 0.8)
    elif mouth == "oh":
        s.ink(f([(x - 0.03, 0.8), (x + 0.05, 0.8)]), "wine", -2.6)
        s.ink(f([(x - 0.03, 0.85), (x + 0.05, 0.85)]), "wine", -1.6)
    else:
        s.stroke(f([(x - 0.15, 0.76), (x - 0.07, 0.81), (x + 0.08, 0.81), (x + 0.16, 0.755)]), -2.2, m)
        s.stroke(f([(x - 0.04, 0.88), (x + 0.05, 0.88)]), 0.5, m)
    return m


def straw_hat(s, x, y, size, turn=0, tone=0.0, dip=0.12):
    """The Brimmers' hat: a broad straw brim, a low crown and a wine red band."""
    f = Frame(x, y, size, turn)
    brim = [(-1.0, 0.5), (-0.72, 0.36), (-0.3, 0.3), (0.3, 0.3), (0.72, 0.36), (1.0, 0.5), (0.74, 0.62 + dip), (0.3, 0.68 + dip), (-0.3, 0.68 + dip), (-0.74, 0.62 + dip)]
    m = s.part(f(brim), "straw", tone + 0.3, size * 0.2, [(f([(-0.9, 0.5), (0, 0.62), (0.9, 0.5)]), 1.2, -1.0)], cast=(1, 4, 1.2))
    for k in range(5):
        s.stroke(f([(-0.8 + k * 0.4, 0.62 + dip * 0.6), (-0.68 + k * 0.4, 0.63 + dip * 0.6)]), -0.7, m)
    crown = [(-0.42, 0.5), (-0.4, 0.14), (-0.26, -0.02), (0, -0.06), (0.26, -0.02), (0.4, 0.14), (0.42, 0.5), (0, 0.58)]
    k = s.part(f(crown), "straw", tone, size * 0.36, [(f([(-0.16, 0), (-0.18, 0.3)]), 1.2, -1.2)])
    top, low = [(-0.41, 0.3), (-0.2, 0.37), (0.2, 0.37), (0.41, 0.3)], [(0.42, 0.47), (0.2, 0.55), (-0.2, 0.55), (-0.42, 0.47)]
    s.mat[shape(f(top + low), False)] = NAMES["wine"]
    s.stroke(f(low), -1.0)
    s.stroke(f([(-0.3, 0.16), (0.0, 0.2), (0.3, 0.16)]), -0.6, k)
    return m


def lock(s, x, y, a, b, turn, name, tone, cast=None):
    """One turn of a plait: a small slanted oval."""
    c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    pts = [(x + a * math.cos(q) * c - b * math.sin(q) * d, y + a * math.cos(q) * d + b * math.sin(q) * c) for q in np.arange(8) * math.pi / 4]
    return s.part(pts, name, tone, b, rim=0.8, cast=cast)


def braid(s, pts, n, name, w=4.4, tone=0.4, ring="wine"):
    """A plait down a bent line: slanted locks from either side, each lying over the last."""
    p = np.array(pts, float)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s.limb([(x, y, w * (0.8 - 0.3 * i / len(pts))) for i, (x, y) in enumerate(pts)], name, tone - 1.4, cast=(2, 2, 0.8))
    for k in range(n):
        t = seg[-1] * k / n
        x, y = np.interp(t, seg, p[:, 0]), np.interp(t, seg, p[:, 1])
        a, side = w * (1 - 0.4 * k / n), 1 if k % 2 else -1
        m = lock(s, x + side * a * 0.36, y, a * 0.95, a * 0.62, -38 * side, name, tone + 0.1 - (side > 0) * 0.5)
        s.stroke([(x + side * a * 0.9, y - a * 0.2), (x - side * a * 0.3, y + a * 0.6)], -0.9, m)
    x, y = p[-1]
    s.limb([(x - 1.4, y, 1.3), (x + 1.4, y, 1.3)], ring, 0.8)
    for lean in (-1.6, 0.6):
        s.limb([(x, y + 2, 1.5), (x + lean, y + 8, 0.6)], name, tone)


# ---------------------------------------------------------------- the scullery


def timber(s, pts, seed, z, tone=2, along="y", up=(0.0, 0.0, 1.0), cast=None):
    if cast:
        s.shadow(shape(pts, False), *cast)
    door.beam(pts, seed, tone, along)
    kit.borrow(s, EVERY, HOUSE, z, up)


CRACKS = [
    [(300, 60), (296, 70), (301, 80), (297, 92), (302, 101)],
    [(297, 92), (289, 97), (287, 105)],
    [(470, 150), (474, 160), (469, 171), (473, 180)],
    [(96, 60), (92, 72), (97, 83)],
]


def draw_wall(s):
    door.mat[:] = 0
    wall = YY < BACK
    v = 3.0 + 0.55 * noise2(H, W, 14, 26, 701) + 0.4 * noise2(H, W, 5, 8, 702)
    v -= 0.8 * np.clip((36 - YY) / 24, 0, 1)
    door.fill(wall, door.COB, v)
    for path in CRACKS:
        for x, y in trace(path):
            door.lvl[y, x] = 1
            if door.lvl[y, x + 1] > 1:
                door.lvl[y, x + 1] = 4
    low = (YY >= 196) & (YY < BACK)
    door.fill(low, door.STONE, np.zeros((H, W)))
    door.rubble(0, 660, [197, 14, 17, 13, 16, 14], 710)
    wash = low & (noise2(H, W, 9, 21, 703) + 0.35 * noise2(H, W, 3, 6, 704) > 0.5)
    door.mat[wash] = door.COB
    door.lvl[wash] = np.clip(door.lvl[wash], 1, 3)
    kit.borrow(s, EVERY, HOUSE)
    timber(s, [(0, 187), (W, 188), (W, 198), (0, 197)], 711, 4, 2, "x", cast=(0, 3, 0.9))
    timber(s, [(88, 16), (103, 16), (104, 261), (87, 261)], 712, 5, 2, cast=(4, 2, 1.0))
    timber(s, [(352, 16), (367, 16), (368, 261), (351, 261)], 713, 5, 2, cast=(-4, 2, 1.0))
    timber(s, [(367, 64), (367, 50), (404, 20), (418, 20)], 714, 5, 2, "x")
    timber(s, [(0, 8), (W, 6), (W, 25), (0, 26)], 716, 12, 2, "x", cast=(0, 7, 1.3, 2))
    for i, x in enumerate((36, 148, 262, 374, 486, 598)):
        t = (x + 13 - 320) * 0.12
        pts = [(x + t, 0), (x + 28 + t, 0), (x + 23, 12), (x + 4, 12)]
        timber(s, pts, 720 + i, 28, 2, "y", (0, -0.4, 0.8), (3, 5, 0.9))


WINDOW = (134, 222, 66, 138)


def draw_window(s):
    """Night and falling snow behind small panes, rimed at the corners."""
    x0, x1, y0, y1 = WINDOW
    s.ground = BACK
    n = np.zeros((H, W, 3))
    n[:] = (0, 0, 1)
    reveal = (XX >= x0 - 10) & (XX < x1 + 10) & (YY >= y0 - 8) & (YY < y1 + 8)
    s.lay(reveal, "cob", 0.1 + 0.5 * (noise2(H, W, 5, 6, 730) > 0.3), n)
    s.tone[reveal & (XX < x0)] += 0.9
    s.dull[reveal & (YY < y0)] = 1.4
    s.tone[reveal & (XX >= x1)] -= 0.6
    pane = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
    sky = np.interp(YY, [y0, y0 + 30, y0 + 52], [0.4, 1.6, 2.8]) + 0.5 * noise2(H, W, 5, 24, 731)
    tones = np.array([rgb(c) for c in "141a3a 1b2348 252f5a 33406e".split()], float)
    s.fix[pane] = tones[np.clip(sky, 0, 3).astype(int)][pane]
    hill = y0 + 50 + 3 * noise1(W, 18, 732) - (XX[0] - x0) * 0.06
    s.fix[pane & (YY >= hill[None, :])] = rgb("4a5a88")
    s.fix[pane & (YY >= hill[None, :] + 7 + 2 * noise1(W, 9, 733)[None, :])] = rgb("6478a6")
    r = np.random.default_rng(734)
    for _ in range(46):
        x, y = int(r.integers(x0, x1 - 1)), int(r.integers(y0, y1 - 1))
        s.fix[y, x] = rgb("a9b8da")
        if r.random() < 0.3:
            s.fix[y, x + 1] = rgb("7c8cb6")
    # Rime creeps in from each pane's lower corners; snow lies on the outer sill.
    bars_x, bars_y = (x0, 163, 192, x1), (y0, 101, y1)
    for a, b in zip(bars_x, bars_x[1:]):
        for c, d in zip(bars_y, bars_y[1:]):
            q = np.minimum(XX - a, b - XX) * 0.9 + (d - YY) * 0.8 + 3 * noise2(H, W, 2.2, 3, 735)
            m = pane & (XX >= a) & (XX < b) & (YY >= c) & (YY < d)
            s.fix[m & (q < 12)] = rgb("7f93bd")
            s.fix[m & (q < 8)] = rgb("b4c3dd")
    bank = y1 - 6 - 2.0 * noise1(W, 15, 736)
    s.fix[pane & (YY >= bank[None, :])] = rgb("c3cfe6")
    s.fix[pane & (YY >= bank[None, :] + 3)] = rgb("8c9dc6")
    for i, x in enumerate((162, 191)):
        timber(s, [(x, y0), (x + 4, y0), (x + 4, y1), (x, y1)], 740 + i, 3, 2)
    timber(s, [(x0, 100), (x1, 100), (x1, 104), (x0, 104)], 742, 3, 2, "x")
    frame = [
        [(x0 - 4, y0 - 6), (x1 + 4, y0 - 7), (x1 + 4, y0 + 1), (x0 - 4, y0 + 1)],
        [(x0 - 4, y0), (x0 + 2, y0), (x0 + 2, y1), (x0 - 4, y1)],
        [(x1 - 2, y0), (x1 + 4, y0), (x1 + 4, y1), (x1 - 2, y1)],
    ]
    for i, p in enumerate(frame):
        timber(s, p, 744 + i, 4, 2, "x" if i == 0 else "y")
    sill = [(x0 - 14, y1), (x1 + 14, y1), (x1 + 16, y1 + 9), (x0 - 16, y1 + 9)]
    timber(s, sill, 748, 12, 3, "x", cast=(0, 7, 1.2))
    s.tone[shape(sill, False) & (YY < y1 + 4)] += 1.0
    # A bar of soap in its dish and a sprig in a cup.
    s.ground = BACK + 8
    s.part([(144, 132), (164, 132), (162, 139), (146, 139)], "clay", 0.0, 4, smooth=False)
    s.part([(148, 128), (160, 127), (162, 133), (147, 133)], "straw", 0.8, 3)
    s.part([(206, 126), (216, 126), (215, 139), (207, 139)], "slate", 0.3, 5, smooth=False)
    for p in ([(210, 126), (208, 117), (203, 111)], [(212, 126), (213, 116), (218, 110)]):
        s.ink(p, "moss", 1.0)
        x, y = p[-1]
        for dx, dy in ((0, 0), (1, 0), (0, -1), (-1, 1)):
            dot(s, x + dx, y + dy, "wine", 1.4)
    keep = pane & (YY > 104) & np.isin(s.mat, [NAMES[k] for k in ("clay", "straw", "slate", "moss", "wine")])
    s.fix[keep] = -1


def draw_floor(s):
    """Worn flags, wider toward us, wet and shining before the sink."""
    r = np.random.default_rng(750)
    s.ground = BACK
    rows, eye = [262, 269, 279, 292, 309, 331, 362], 60
    tone, joint = np.zeros((H, W)), np.zeros((H, W), bool)
    cx, cz = XX.astype(float), YY.astype(float)
    wob = 0.8 * noise2(H, W, 3, 17, 751)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        in_row = (YY + wob >= a) & (YY + wob < b)
        step = 200 / np.maximum(1, YY - eye)
        u = (XX - 320) * step + 0.8 * noise2(H, W, 9, 40, 752 + k)
        edge = -420.0 + r.uniform(0, 40)
        while edge < 420:
            wide = r.uniform(42, 88)
            m = in_row & (u >= edge) & (u < edge + wide)
            if m.any():
                t = r.choice([-0.7, -0.35, 0, 0, 0.3, 0.6])
                tone[m] = t
                cx[m], cz[m] = XX[m].mean(), YY[m].mean()
                side = m & ((u < edge + step) | (YY + wob < a + 1))
                joint |= side
                tone[m & ~side & ((YY + wob < a + 2.1) | (u < edge + 2 * step))] += 0.55
                tone[m & ~side & ((YY + wob > b - 1.1) | (u > edge + wide - step))] -= 0.5
            edge += wide
    wear = 0.7 * noise2(H, W, 5, 23, 760) + 0.45 * noise2(H, W, 2.2, 8, 761)
    tone += np.where(np.abs(wear) > 0.42, np.sign(wear) * 0.55, 0)
    tone[joint] = -1.9
    nrm = np.dstack([0 * XX, 0 * XX + 1, 0 * XX + 0.12]).astype(float)
    pos = np.dstack([0.85 * XX + 0.15 * cx, np.zeros((H, W)), 0.85 * YY + 0.15 * cz - BACK])
    floor = YY >= BACK
    s.lay(floor, "flag", tone, nrm, pos)
    s.dull[floor] = np.clip((270 - YY[floor]) / 8, 0, 1) * 1.1
    # Splashes on the stones by her feet, a bright rim on each.
    for x, y, a, b in ((232, 330, 22, 4.4), (262, 339, 9, 2.2), (204, 338, 7, 1.8), (592, 312, 25, 4.6), (566, 320, 7, 1.8)):
        q = np.hypot((XX - x) / a, (YY - y) / b) + 0.16 * noise2(H, W, 2.5, 7, 762)
        s.tone[(q < 1) & floor] -= 0.7
        s.tone[(q < 0.8) & (q > 0.55) & (YY < y) & floor] += 1.8
        s.tone[(q < 1.12) & (q >= 1) & (YY > y) & floor] += 0.5


def lamp(s):
    """An oil lamp on an iron bracket by the window."""
    s.ground = BACK + 14
    s.limb([(256, 74, 1.5), (256, 116, 1.5)], "iron", 0.6)
    s.limb([(256, 112, 1.1), (247, 108, 1.1), (241, 103, 1.1)], "iron", 0.4)
    # The arm at the top carries the cap, and two rods go down from the cap to the bowl.
    s.limb([(256, 78, 1.4), (246, 77.4, 1.4)], "iron", 0.2)
    s.limb([(256, 85, 0.9), (250, 79, 0.9)], "iron", 0.0)
    for x in (234, 248):
        s.ink([(x, 81), (x, 100)], "iron", -3.0)
    s.part([(233, 100), (249, 100), (247, 107), (235, 107)], "iron", 0.2, 5, cast=(3, 3, 0.8))
    s.ink([(233, 99), (249, 99)], "iron", 2.4)
    # The flame: a leaf shape with a dark amber edge, so that it stands out from the bright wall.
    edge, amber, gold, white, blue = "9c4a1c", "e0801f", "ffc24a", "fffbe0", "7a5a6a"
    for y, row in enumerate(("....e....", "....e....", "...eae...", "...eae...", "..eaga...", "..eagae..", "..eagge..", ".eaggwae.", ".eagwwge.", ".eagwwge.", ".eagwwae.", "..eawae..", "..ebbbe..", "...ebe...")):
        for x, c in enumerate(row):
            if c != ".":
                s.glow((YY == 85 + y) & (XX == 237 + x), {"e": edge, "a": amber, "g": gold, "w": white, "b": blue}[c])
    s.part([(234, 78), (241, 73), (248, 78), (250, 82), (232, 82)], "iron", -0.4, 3, smooth=False)
    s.ink([(241, 73), (241, 71)], "iron", 0.6)
    s.tone[(np.abs(XX - 241) < 11) & (YY > 99) & (YY < 109) & (s.mat == NAMES["iron"])] -= 2.6


# ---------------------------------------------------------------- plates

GLAZE = ["clay", "linen", "cream", "clay", "slate", "linen", "clay", "rust", "cream", "linen", "teal", "clay", "cream", "linen"]


def flat_plate(s, x, y, rx, name, top=False, ry=4.2):
    """One plate lying down, its middle at (x, y)."""
    face = np.hypot((XX - x) / rx, (YY - y) / ry) <= 1
    side = (kit.move(face, 1, 0) | kit.move(face, 2, 0)) & ~face
    foot = np.hypot((XX - x) / (rx * 0.66), (YY - y - 2.6) / ry) <= 1
    n = np.dstack([(XX - x) / rx * 0.9, 0 * XX + 0.1, 0 * XX + 0.8])
    s.lay(foot & ~face, name, -1.6, n)
    s.lay(side, name, -0.5, n)
    s.lay(face, name, 0.5, (0, 0.72, 0.6))
    s.tone[face & ~kit.move(face, -1, 0)] += 0.9  # the near lip shines
    if top:
        q = np.hypot((XX - x) / rx, (YY - y) / ry)
        well = np.hypot((XX - x) / rx, (YY - y - 0.4) / ry)
        s.tone[face & (well < 0.68)] -= 0.9
        s.tone[face & (well < 0.56)] += 0.7
        s.tone[face & (q > 0.8) & (XX < x - rx * 0.3)] += 0.6


def pile(s, x, y, n, seed, rise=4.1, wob=1.0, dull=0.0):
    """A stack of n plates; the wobble is one slow sway and a small slip each time."""
    r = np.random.default_rng(seed)
    slips, sizes = r.uniform(-1.4, 1.4, 60), r.choice([17, 18, 18, 19, 20], 60)
    foot = np.hypot((XX - x - 4) / 24, (YY - y - 2) / 4.6) <= 1
    s.shadow(foot, 3, 1, 1.4, 2)
    before = s.mat.copy(), s.tone.copy(), s.own.copy()
    for k in range(n):
        dx = wob * (2.2 * math.sin(k * 0.42) + slips[k])
        flat_plate(s, x + dx, y - k * rise, sizes[k], GLAZE[(k * 5 + seed) % len(GLAZE)], k == n - 1)
    new = (s.mat != before[0]) | (s.tone != before[1]) | (s.own != before[2])
    s.tone[new] -= dull


def round_plate(s, x, y, r0, ry, turn=0, name="clay", tone=0.6, face=(-0.3, 0.35, 0.85)):
    """A plate held up, seen at a slant: r0 along, ry across, turned by some degrees."""
    a = math.radians(turn)
    u = (XX - x) * math.cos(a) + (YY - y) * math.sin(a)
    v = -(XX - x) * math.sin(a) + (YY - y) * math.cos(a)
    q = np.hypot(u / r0, v / ry)
    m = q <= 1
    s.shadow(m, 2, 4, 1.0)
    s.lay(m, name, tone, face)
    s.tone[m & (np.abs(q - 0.66) < 0.09)] -= 1.1
    s.tone[m & (q > 0.86)] += 0.5
    s.tone[m & (q > 0.88) & (XX + YY > x + y)] -= 1.5
    return m


# ---------------------------------------------------------------- the sink and the table


def draw_sink(s):
    """One long trough of stone on two piers, its rim worn hollow by elbows."""
    s.ground = 300
    s.who = 0
    for k, (x0, x1) in enumerate(((134, 162), (268, 296))):
        m = (XX >= x0) & (XX < x1) & (YY >= 250) & (YY < 302)
        s.shadow(m, 6, 2, 1.4, 3)
        door.fill(m, door.STONE, np.zeros((H, W)))
        door.rubble(x0, x1, [250, 14, 12, 14, 12], 770 + k, edge=True)
        kit.borrow(s, m, HOUSE, 32.0)
    under = (XX >= 162) & (XX < 268) & (YY >= 244) & (YY < 292)
    s.dull[under] = 2.2
    s.tone[under] -= 1.8
    # A kettle and a broom's foot live in the dark under it.
    s.part([(196, 268), (212, 264), (228, 268), (233, 280), (228, 292), (198, 292), (191, 281)], "iron", -0.6, 11)
    s.limb([(200, 268, 1), (204, 258, 1), (220, 258, 1), (225, 268, 1)], "iron", -0.4)
    s.dull[under] = 1.6
    nz, big = noise2(H, W, 2.4, 9, 771), noise2(H, W, 6, 24, 772)
    x0, x1 = 118, 308
    lip = 213 + np.round(1.6 * np.exp(-(((XX[0] - 250) / 40) ** 2)) + 0.6 * noise1(W, 14, 773))
    pos_up = np.dstack([XX, 0 * XX + 86, YY - 180 + 0.0]).astype(float)
    top = (YY >= 197) & (YY < lip[None, :]) & (XX >= x0 + (213 - YY) * 0.4) & (XX < x1 - (213 - YY) * 0.4)
    front = (YY >= lip[None, :]) & (YY < 252 + np.round(noise1(W, 11, 774))[None, :]) & (XX >= x0) & (XX < x1)
    s.shadow(front, 5, 6, 1.5, 3)
    s.lay(top, "stone", 0.2 + (nz > 0.4) * 0.6 - (nz < -0.45) * 0.6, (0, 0.95, 0.3), pos_up)
    t = 0.35 * (big > 0.3) - 0.35 * (big < -0.3) + (nz > 0.45) * 0.6 - (nz < -0.45) * 0.7
    s.lay(front, "stone", t, (0, 0.12, 1.0))
    s.tone[(YY == lip[None, :]) & front] += 1.4
    s.tone[(YY == lip[None, :] - 1) & top] += 0.7
    s.tone[front & (YY > 248)] -= 1.2
    s.tone[front & (XX < x0 + 2)] += 0.8
    s.tone[front & (XX > x1 - 3)] -= 1.0
    # Drips have darkened the face under the rim.
    for x, d in ((176, 17), (181, 9), (212, 22), (217, 13), (238, 26), (243, 15), (247, 20), (263, 11)):
        for y in range(int(lip[x]) + 1, int(lip[x]) + d):
            s.tone[y, x] -= 1.0
            s.tone[y, x + 1] -= 0.5
    for p in ([(150, 214), (153, 222), (150, 230), (155, 239)], [(287, 230), (282, 238), (284, 250)]):
        s.stroke(p, -1.6)
    hole = (YY >= 200) & (YY < 210) & (XX >= 134 + (210 - YY) * 0.4) & (XX < 294 - (210 - YY) * 0.4)
    s.lay(hole, "slate", -0.4, (0, 0.98, 0.2), pos_up)
    s.tone[hole & (YY < 202)] -= 1.8
    # Suds: a few heaped banks of small round bubbles, broken by open water.
    ripple = noise2(H, W, 1.5, 9, 775)
    s.tone[hole & (ripple > 0.35)] += 1.5
    r = np.random.default_rng(776)
    for cx, wide in ((158, 15), (206, 17), (262, 20)):
        for _ in range(int(wide * 1.7)):
            x = cx + r.normal(0, wide * 0.45)
            y = 206 - r.uniform(0, 5) * max(0, 1 - abs(x - cx) / wide)
            b = np.hypot(XX - x, (YY - y) * 1.1) < r.uniform(1.2, 2.6)
            s.lay(b & (YY < 210) & (XX > 138) & (XX < 291), "linen", r.uniform(-0.2, 1.4), (-0.2, 0.7, 0.6))


def dirty_side(s):
    """What is still to do, at the sink's far end, and a bucket below."""
    s.who, s.ground = 0, 300
    s.part([(122, 184), (150, 184), (151, 198), (146, 207), (127, 207), (120, 198)], "iron", 0.4, 11, [([(124, 190), (150, 190)], 1.2, -1.4)], cast=(4, 2, 1.0))
    s.lay(np.hypot((XX - 136) / 14, (YY - 184) / 3.2) <= 1, "iron", 0.8, (0, 0.8, 0.5))
    s.lay(np.hypot((XX - 136) / 11.5, (YY - 184) / 2) <= 1, "iron", -1.8, (0, 0.8, 0.5))
    s.limb([(139, 183, 1.2), (149, 168, 1.4)], "wood", 1.4)
    s.limb([(133, 183, 1.0), (126, 171, 1.0)], "iron", 1.8)
    s.part([(123, 164), (129, 165), (129, 173), (123, 172)], "iron", 1.6, 3)
    # Bucket on the flags.
    s.ground = 330
    b = [(52, 276), (92, 276), (88, 326), (80, 330), (64, 330), (56, 326)]
    m = s.part(b, "wood", 0.5, 18, smooth=False, cast=(-7, 3, 1.5))
    for x in (60, 68, 77, 85):
        s.stroke([(x, 280), (x + (72 - x) * 0.12, 328)], -1.4, m)
    for y in (287, 316):
        for d, t in ((0, 1.2), (1, 0.4), (2, -0.8)):
            s.ink([(54, y + d - 1), (64, y + d + 1), (80, y + d + 1), (91, y + d - 1)], "iron", t)
    s.lay(np.hypot((XX - 72) / 20, (YY - 276) / 4.6) <= 1, "wood", 1.5, (0, 0.7, 0.6))
    w = np.hypot((XX - 72) / 17.5, (YY - 276.4) / 3.2) <= 1
    s.lay(w, "slate", -0.4, (0, 1, 0.1))
    s.tone[w & (YY > 277) & (XX > 60) & (XX < 80)] += 1.4
    s.limb([(52, 278, 1.2), (57, 262, 1.2), (72, 256, 1.2), (87, 262, 1.2), (92, 278, 1.2)], "iron", 1.0)


def draw_table(s):
    s.who, s.ground = 0, 316
    for i, x in enumerate((372, 462)):
        timber(s, [(x, 230), (x + 9, 230), (x + 10, 317), (x - 1, 317)], 780 + i, 54, 2, cast=(6, 3, 1.4, 2))
    timber(s, [(380, 288), (464, 288), (464, 295), (380, 295)], 783, 52, 2, "x", cast=(3, 4, 1.0))
    top = [(366, 212), (474, 212), (482, 226), (358, 226)]
    s.shadow(shape([(358, 226), (482, 226), (478, 250), (364, 250)], False), 2, 7, 1.6, 3)
    timber(s, top, 784, 48, 3, "x", (0, 0.8, 0.3))
    s.stroke([(364, 217), (478, 217)], -1.6)
    s.stroke([(361, 221), (480, 221)], -1.0)
    timber(s, [(357, 226), (483, 226), (483, 233), (357, 233)], 785, 56, 2, "x")
    # A folded cloth and a cup hung over the edge of things.
    s.part([(444, 219), (466, 219), (470, 226), (469, 247), (460, 249), (448, 246), (443, 226)], "wine", 0.1, 5, [([(451, 226), (450, 246)], 1.6, -2), ([(461, 226), (463, 247)], 1.6, 2)], cast=(3, 3, 1.0))
    for y in (238, 241):
        s.ink([(445, y), (456, y + 2), (468, y + 1)], "linen", 0)


def draw_shelf(s):
    """Crocks and a row of cups above the table; no two alike."""
    s.who, s.ground = 0, BACK + 12
    board = [(424, 108), (548, 107), (550, 113), (423, 114)]
    timber(s, board, 790, 14, 3, "x", cast=(3, 9, 1.3))
    for x in (436, 532):
        s.part([(x, 114), (x + 5, 114), (x + 5, 119), (x, 128)], "wood", 0.3, 2, smooth=False)
    s.part([(434, 82), (450, 82), (450, 86), (456, 93), (456, 102), (451, 108), (433, 108), (428, 102), (428, 93), (434, 86)], "rust", 0.2, 11, cast=(4, 2, 0.9))
    s.ink([(429, 95), (442, 97), (455, 95)], "cream", 0.4)
    s.part([(433, 79), (451, 79), (450, 83), (434, 83)], "wood", 0.9, 2.5, smooth=False)
    s.part([(466, 92), (481, 92), (483, 108), (464, 108)], "clay", 0.2, 7, smooth=False, cast=(4, 2, 0.9))
    s.part([(465, 88), (482, 88), (483, 93), (464, 93)], "linen", 0.6, 3, cast=(0, 2, 0.7))
    s.ink([(466, 94), (481, 94)], "straw", 0.6)
    q = np.hypot((XX - 506) / 13, (YY - 94) / 13.5)
    s.shadow(q <= 1, 4, 2, 0.9)
    s.lay(q <= 1, "slate", 0.5, np.dstack([(XX - 506) / 26, (94 - YY) / 26, 0 * XX + 0.85]))
    s.tone[np.abs(q - 0.66) < 0.06] -= 0.9
    s.tone[(q <= 1) & (q > 0.88) & (XX + YY > 600)] -= 1.0
    s.part([(526, 98), (538, 98), (539, 108), (525, 108)], "ochre", 0.3, 6, smooth=False, cast=(3, 2, 0.8))
    s.limb([(539, 100, 1), (543, 103, 1), (539, 106, 1)], "ochre", 0.2)
    for x, name, d in ((458, "teal", 0), (478, "clay", 1), (499, "rust", 0), (517, "cream", 1)):
        s.ink([(x, 113), (x, 117)], "iron", 1.0)
        s.part([(x - 5, 119 + d), (x + 5, 118 + d), (x + 6, 129 + d), (x - 4, 130 + d)], name, 0.2, 5, smooth=False, cast=(3, 3, 0.8))
        s.limb([(x - 4, 121 + d, 0.9), (x - 8, 124 + d, 0.9), (x - 4, 128 + d, 0.9)], name, 0)
    # Onions and herbs from the beam.
    s.ink([(392, 26), (392, 34)], "straw", 0)
    for i in range(7):
        ox, oy = 392 + (-3, 3, 0)[i % 3], 36 + i * 4
        s.part([(ox - 4, oy + 0.6), (ox - 1, oy - 3.6), (ox + 1, oy - 3.6), (ox + 4, oy + 0.6), (ox + 1.6, oy + 3.6), (ox - 1.6, oy + 3.6)], "rust", 0.6, 3.6, cast=(3, 2, 0.6))
    r = np.random.default_rng(791)
    for x, name, n in ((44, "moss", 11), (64, "teal", 9)):
        s.ink([(x, 26), (x, 32)], "straw", 0)
        for k in range(n):
            lean, far = (k - n // 2) * 1.6 + r.uniform(-0.6, 0.6), r.integers(17, 28)
            s.ink([(x + lean * 0.15, 32), (x + lean * 0.5, 40), (x + lean * 1.3, 32 + far)], name, 0.4 + (k % 3) * 0.6 - 0.6)
            for a in range(42, 32 + int(far), 3):
                u = x + lean * (0.5 + 0.8 * (a - 40) / far)
                s.ink([(u, a), (u + (1 if (a + k) % 2 else -1), a + 1)], name, 1.0 if k % 2 else -0.4)
        s.ink([(x - 1, 34), (x + 1, 34)], "straw", 0.8)


def draw_coat(s):
    """The big post coat on its hook, still wet, and its boots below."""
    s.who, s.ground = 0, BACK + 10
    timber(s, [(566, 82), (640, 81), (640, 88), (566, 89)], 795, 6, 2, "x", cast=(0, 4, 1.0))
    s.limb([(598, 86, 1.6), (598, 93, 1.6)], "iron", 1.4)
    s.limb([(628, 86, 1.5), (628, 92, 1.4)], "iron", 1.2)
    coat = [(590, 96), (606, 96), (618, 104), (625, 126), (626, 160), (630, 196), (634, 228), (622, 233), (608, 229), (596, 233), (582, 230), (568, 232), (569, 200), (574, 162), (572, 128), (578, 104)]
    folds = [([(592, 120), (586, 170), (578, 230)], 3.4, 5), ([(602, 120), (603, 172), (600, 231)], 3, 4), ([(610, 124), (616, 176), (624, 230)], 3.2, 4.6), ([(597, 130), (593, 180), (589, 231)], 2.4, -4.4), ([(606, 130), (610, 180), (612, 229)], 2.4, -4.2)]
    s.part(coat, "post", 0.1, 15, folds, cast=(-7, 4, 1.4, 1))
    for side in (-1, 1):  # sleeves hang flat, their cuffs turned back
        x = 598 + side * 21
        s.part([(x - 6, 116), (x + 5, 116), (x + 7 + side, 150), (x + 6 + side * 2, 184), (x - 5 + side * 2, 184), (x - 7 + side, 150)], "post", 0.2 - (side > 0) * 0.4, 6, [([(x - 4, 146), (x + 5, 150)], 1.8, -2.4), ([(x, 156), (x + side, 182)], 2, 2)], cast=(-2 * side, 3, 1.0))
        s.part([(x - 6 + side * 2, 176), (x + 7 + side * 2, 176), (x + 7 + side * 2, 185), (x - 6 + side * 2, 185)], "post", 0.9, 4, smooth=False)
    cape = [(588, 95), (608, 95), (621, 103), (629, 128), (622, 137), (610, 134), (598, 139), (586, 134), (574, 137), (567, 128), (576, 103)]
    s.part(cape, "post", 0.5, 11, [([(590, 104), (583, 134)], 2.4, -3), ([(599, 104), (599, 137)], 2.2, 3), ([(608, 104), (614, 133)], 2.4, -3)], cast=(0, 5, 1.2))
    s.part([(589, 94), (598, 98), (607, 94), (606, 102), (598, 106), (590, 102)], "post", 1.0, 3.5, smooth=False)
    for y in (146, 158, 170):
        dot(s, 601, y, "ochre", 1.8)
        dot(s, 602, y, "ochre", 0.8)
    s.ink([(576, 178), (598, 181), (621, 178)], "leather", -0.4)
    # The last of the snow, still on the shoulders.
    for pts in ([(577, 103), (584, 98), (589, 97), (587, 101), (580, 106)], [(608, 97), (614, 99), (620, 104), (616, 105), (609, 101)]):
        s.part(pts, "linen", 1.0, 2, rim=0.5)
    for x, y in ((571, 236), (598, 238), (627, 237)):
        s.ink([(x, y), (x, y + 1)], "linen", 1.0)
    for x, y, t in ((584, 300, 0.2), (604, 304, 0.5)):
        s.ground = y
        kit.boot(s, x, y, "leather", True, 1.25, t, (4, 3, 1.4))


# ---------------------------------------------------------------- the two of them

SCRUB = [(0, 0), (-6, -4), (-4, 5)]  # her washing hand, one place for each cell
RUB = [(0, 0), (4, -4), (6, 3)]  # the cook's cloth


def queen(s, k):
    """Sleeves up at the sink, her back half to us; an old plain woman who knows plates."""
    s.who, s.low, s.ground = 1, False, 320
    for x, t in ((302, -0.4), (326, 0.1)):
        s.part([(x - 15, 311), (x - 5, 305), (x + 6, 305), (x + 7, 318), (x - 5, 320), (x - 17, 319)], "leather", t, 5, cast=(5, 2, 1.5))
    skirt = [(288, 200), (318, 198), (327, 206), (334, 236), (341, 276), (346, 308), (330, 314), (314, 310), (298, 314), (282, 311), (279, 280), (282, 240), (283, 212)]
    folds = [([(312, 204), (326, 252), (337, 309)], 4, 6), ([(304, 206), (309, 256), (313, 310)], 3.6, 5), ([(294, 206), (291, 256), (290, 311)], 3.4, 4.6), ([(308, 208), (318, 258), (324, 311)], 2.6, -5), ([(298, 208), (299, 258), (302, 312)], 2.6, -5), ([(322, 212), (333, 256), (342, 300)], 2.4, -3)]
    s.part(skirt, "gown", 0, 20, folds, cast=(8, 4, 1.6, 1))
    s.stroke([(281, 305), (298, 308), (314, 304), (330, 308), (345, 302)], -0.8)
    # Far arm: holds the plate up out of the water.
    s.limb([(290, 154, 7.5), (276, 172, 7), (268, 183, 6.2)], "linen", -0.3, [([(282, 158), (276, 172)], 1.8, -2.4)])
    s.limb([(268, 184, 4.2), (252, 192, 3.2), (244, 195, 2.9)], "fair", -0.3)
    round_plate(s, 226, 190, 15, 11, -24, "cream", 0.9)
    s.limb([(243, 195, 3.0), (237, 195, 2.8)], "fair", 0.2, cast=(-1, 2, 0.8))
    for j in range(4):
        s.limb([(238 - j * 0.6, 192.6 + j * 2.1, 1.25), (232.5 - j * 0.6, 192 + j * 2.1, 1.1)], "fair", 0.7 - (j % 2) * 0.7, rim=0.4)
    # Apron, seen from the side: its tie behind and its edge before.
    s.part([(284, 200), (291, 199), (291, 240), (288, 286), (277, 284), (279, 240)], "cream", 0.2, 6, [([(286, 206), (283, 284)], 2, -2.4)])
    body = [(292, 138), (307, 134), (320, 143), (328, 160), (328, 180), (320, 202), (304, 206), (287, 203), (283, 184), (281, 166), (284, 148)]
    s.part(body, "gown", 0.1, 17, [([(320, 154), (314, 178), (312, 202)], 3, -4), ([(300, 160), (296, 184), (298, 204)], 2.6, 3), ([(290, 168), (289, 200)], 2.2, -2.4)], cast=(5, 3, 1.2))
    s.part([(284, 197), (304, 201), (321, 197), (321, 203), (304, 207), (284, 203)], "cream", 0.4, 3)
    for d in (-1, 1):  # the bow at the small of her back
        s.part([(320, 201), (324 + 2 * d, 200 - 5 * d), (331 + d, 202 - 6 * d), (331, 204 - 3 * d), (323, 204)], "cream", 0.5, 3)
    s.part([(320, 203), (325, 208), (330, 224), (333, 238), (329, 239), (325, 224), (318, 208)], "cream", 0.2, 3, cast=(2, 2, 0.8))
    # Neck and collar, then the near arm across her, working.
    s.limb([(299, 130, 6.4), (302, 140, 8)], "fair", -0.6)
    s.part([(290, 139), (299, 143), (311, 135), (316, 141), (302, 150), (288, 147)], "linen", 0.3, 3.5, smooth=False)
    dx, dy = SCRUB[k]
    hx, hy = 241 + dx, 181 + dy
    ex, ey = 285 + dx * 0.35, 192 + dy * 0.4
    s.limb([(310, 152, 9), (300, 172, 8.6), (ex + 5, ey - 4, 7.6)], "linen", 0.3, [([(320, 156), (300, 166)], 2.2, -4.5), ([(312, 172), (292, 174)], 2, -4), ([(309, 182), (288, 180)], 1.6, -3.4), ([(302, 150), (290, 170)], 2.4, 3), ([(316, 166), (296, 170)], 1.8, 2.6)], cast=(3, 4, 1.1))
    s.limb([(ex + 8, ey - 10, 2.6), (ex - 2, ey + 3, 2.6)], "linen", 0.9)  # the pushed up roll
    s.limb([(ex + 5, ey - 10.5, 1.8), (ex - 4, ey + 1, 1.8)], "linen", 0.2)
    s.limb([(ex, ey - 3, 5.2), (ex * 0.5 + hx * 0.5 + 2, ey * 0.5 + hy * 0.5, 4.1), (hx + 8, hy + 1, 3.1)], "fair", 0.3, cast=(1, 3, 0.9))
    s.part([(hx - 9, hy - 1), (hx - 2, hy - 5), (hx + 4, hy - 1), (hx + 3, hy + 6), (hx - 4, hy + 8), (hx - 10, hy + 5)], "wool", 0.3, 4, [([(hx - 7, hy + 1), (hx + 1, hy + 4)], 1.4, -2)], cast=(0, 2, 0.8))
    s.limb([(hx + 7, hy + 1, 3.6), (hx + 2, hy + 0.5, 3.6)], "fair", 0.4)
    for j in range(4):
        s.limb([(hx + 1.5, hy - 2.6 + j * 2.0, 1.3), (hx - 3.5 + (j == 3), hy - 1.6 + j * 2.0, 1.15)], "fair", 0.8 - (j % 2) * 0.8, rim=0.4)
    s.limb([(hx + 5, hy - 2.5, 1.4), (hx + 0.5, hy - 4.6, 1.2)], "fair", 0.9, rim=0.4)
    # Her head, bent over the work and turned a little from us.
    f = Frame(293, 116, 29, -15)
    side_face(s, f, "fair", "grizzle", True, "calm", 0.12)
    s.part(f([(0.07, 0.46), (0.15, 0.42), (0.2, 0.5), (0.16, 0.64), (0.09, 0.64)]), "fair", 0.4, 2.4)
    s.stroke(f([(0.13, 0.5), (0.13, 0.57)]), -1.2)
    hair = [(-0.27, 0.17), (-0.26, 0.05), (-0.12, -0.06), (0.16, -0.1), (0.42, 0.04), (0.55, 0.3), (0.52, 0.58), (0.42, 0.82), (0.26, 0.9), (0.2, 0.74), (0.22, 0.52), (0.14, 0.38), (0.04, 0.44), (0.0, 0.33), (-0.07, 0.21), (-0.18, 0.15)]
    m = s.part(f(hair), "silver", 0.2, 8, flat=0.6, cast=(1, 2, 0.8))
    # Combed back with wet fingers: strands run from the brow to where the plait begins.
    for k, (x, y) in enumerate(((-0.27, 0.12), (-0.2, 0.02), (-0.08, -0.04), (0.06, -0.06), (0.22, -0.02))):
        q = 0.36 - k * 0.07
        s.stroke(f([(x, y), (x + 0.24, q - 0.12 + k * 0.03), (0.3 + k * 0.03, 0.4 - k * 0.02), (0.36 + k * 0.03, 0.76)]), (-0.7, -0.9, 0.7, -0.9, -1.0)[k], m)
    s.stroke(f([(-0.16, 0.2), (0.0, 0.32), (0.14, 0.36)]), -0.9, m)
    # Wisps the steam has let loose.
    for p in ([(0.04, 0.4), (0.02, 0.56), (0.06, 0.7)], [(0.3, 0.82), (0.36, 0.96)]):
        s.ink(f(p), "silver", 0.6)
    braid(s, [(311, 129), (318, 140), (324, 155), (327, 171), (328, 188)], 15, "silver", 5.6, 0.3)


def cook(s, k):
    """The cook of the twelfth house on her stool, glad of the company."""
    s.who, s.low, s.ground = 2, False, 326
    for pts in ([(514, 262), (506, 322)], [(548, 262), (558, 326)], [(533, 264), (534, 316)]):
        s.limb([(x, y, 2.4) for x, y in pts], "wood", 0.3, cast=(5, 3, 1.3))
    s.limb([(509, 300, 1.7), (554, 303, 1.7)], "wood", 0.6, cast=(2, 3, 0.8))
    s.part([(502, 258), (530, 254), (560, 258), (561, 265), (530, 269), (501, 265)], "wood", 0.9, 5, cast=(3, 5, 1.4))
    # Bare feet on the rung, one over the other.
    for x, y, t in ((516, 294, -0.5), (506, 293, 0.1)):
        s.limb([(x + 6, 268, 6), (x + 3, y - 3, 3.9)], "tan", t - 0.2, cast=(3, 2, 1.0))
        s.part([(x - 10, y + 1), (x - 3, y - 4), (x + 6, y - 5), (x + 7, y + 2), (x + 2, y + 5), (x - 9, y + 5)], "tan", t + 0.2, 4, cast=(2, 3, 1.0))
        for j in range(3):
            s.stroke([(x - 9 + j * 2, y + 1 + (j == 0)), (x - 9 + j * 2, y + 3)], -1.2)
    skirt = [(518, 244), (548, 242), (560, 250), (562, 266), (548, 274), (528, 276), (512, 286), (494, 285), (489, 272), (493, 256), (504, 248)]
    s.part(skirt, "moss", 0, 13, [([(540, 246), (520, 258), (504, 284)], 3, 4.6), ([(530, 248), (508, 258), (494, 278)], 2.6, 3.6), ([(546, 254), (528, 266), (516, 282)], 2.4, -4), ([(528, 254), (506, 266)], 2, -3)], cast=(4, 4, 1.5))
    s.part([(514, 246), (528, 245), (524, 262), (512, 279), (496, 279), (494, 262), (502, 251)], "cream", 0.4, 7, [([(520, 250), (508, 276)], 2, -2.8), ([(510, 252), (500, 272)], 2, 2.4)])
    body = [(520, 204), (532, 199), (546, 202), (556, 212), (558, 230), (552, 248), (534, 253), (516, 250), (511, 234), (512, 214)]
    s.part(body, "linen", 0, 12, cast=(5, 3, 1.3))
    vest = [(518, 205), (524, 212), (538, 212), (546, 203), (552, 212), (553, 232), (550, 248), (534, 252), (517, 249), (513, 233), (514, 214)]
    s.part(vest, "umber", 0.3, 12, [([(526, 214), (524, 249)], 2, -2.6), ([(544, 214), (543, 248)], 2.2, 2.4)])
    s.part([(514, 243), (532, 247), (552, 243), (552, 248), (532, 253), (514, 249)], "cream", 0.5, 3)
    s.part([(516, 247), (526, 249), (524, 258), (512, 260), (510, 252)], "cream", 0.5, 4)
    # Drying arm behind the plate, then plate, then the near arm and its cloth.
    dx, dy = RUB[k]
    px, py = 497, 226
    s.limb([(518, 212, 6), (508, 226, 5.8), (505, 234, 5)], "linen", -0.2, [([(511, 218), (512, 230)], 1.6, -2.2)])
    s.limb([(503, 235, 3.2), (499, 238, 2.8)], "tan", -0.2)
    round_plate(s, px, py, 14, 17, 14, "clay", 0.9, (-0.35, 0.3, 0.85))
    s.ink([(px - 9, py - 6), (px - 6, py - 11), (px - 1, py - 13)], "cream", 1.6)
    s.limb([(px - 3, py + 15, 1.8), (px + 5, py + 16, 2.2)], "tan", 0.2)
    for j in range(3):
        s.limb([(px - 4 + j * 3.2, py + 16, 1.35), (px - 5 + j * 3.2, py + 11, 1.2)], "tan", 0.8 - (j % 2) * 0.6, rim=0.4)
    hx, hy = px + 4 + dx * 0.8, py - 1 + dy
    cloth = [(hx - 8, hy - 5), (hx, hy - 8), (hx + 8, hy - 4), (hx + 11, hy + 6), (hx + 12, hy + 20), (hx + 8, hy + 27), (hx + 3, hy + 22), (hx - 1, hy + 11), (hx - 8, hy + 5)]
    w = s.part(cloth, "slate", 0.5, 5, [([(hx - 6, hy - 2), (hx + 2, hy + 4), (hx + 1, hy + 18)], 1.8, -2.8), ([(hx - 2, hy - 6), (hx - 5, hy + 8)], 1.4, 2)], cast=(1, 3, 1.0))
    for a in (14, 18):
        for x, y in trace([(hx, hy + a), (hx + 14, hy + a - 1)]):
            if 0 <= y < H and w[y, x]:
                s.mat[y, x] = NAMES["linen"]
    ex, ey = 541 + dx * 0.4, 233 + dy * 0.3
    s.limb([(549, 212, 7), (552, 224, 6.8), (ex + 5, ey - 1, 6.2)], "linen", 0.4, [([(545, 216), (558, 222)], 1.8, -2.6), ([(545, 226), (554, 234)], 1.6, -2.2)], cast=(1, 4, 1.2))
    s.limb([(ex + 2, ey - 6, 2.0), (ex + 1, ey + 5, 2.0)], "linen", 0.9)
    s.limb([(ex, ey, 4.2), ((ex + hx) / 2 + 4, (ey + hy) / 2 + 1, 3.4), (hx + 9, hy + 1, 2.8)], "tan", 0.3, cast=(1, 3, 1.0))
    s.limb([(hx + 7, hy + 0.6, 3.4), (hx + 3, hy, 3.4)], "tan", 0.4)
    for j in range(4):
        s.limb([(hx + 2, hy - 3 + j * 1.9, 1.25), (hx - 3 + (j in (0, 3)), hy - 2.4 + j * 1.9, 1.1)], "tan", 0.9 - (j % 2) * 0.8, rim=0.4)
    # Head, scarf and hat.
    f = Frame(528, 187, 29, -5)
    s.limb([(530, 197, 5.4), (533, 207, 6.4)], "tan", -0.6)
    s.part(f([(-0.36, 0.3), (0.1, 0.0), (0.44, 0.2), (0.5, 0.6), (0.36, 0.86), (0.2, 0.9), (-0.2, 0.6)]), "ginger", -0.5, 6, [(f([(0.3, 0.2), (0.38, 0.8)]), 1.2, -2)])
    front_face(s, f, "tan", 0.6, "glad", "laugh", "ginger")
    s.part(f([(0.27, 0.46), (0.35, 0.42), (0.4, 0.5), (0.35, 0.64), (0.28, 0.63)]), "tan", 0.4, 2.2)
    s.part(f([(-0.42, 0.44), (-0.4, 0.22), (0, 0.12), (0.4, 0.22), (0.44, 0.5), (0.33, 0.46), (0.22, 0.31), (-0.05, 0.27), (-0.28, 0.32)]), "ginger", 0.4, 3, [(f([(-0.1, 0.18), (0.24, 0.3)]), 1.0, -1.8)])
    for j, (x, y) in enumerate(((0.42, 0.72), (0.46, 0.84), (0.38, 0.92))):  # the bun, slipping
        cx, cy = f([(x, y)])[0]
        s.part([(cx - 4, cy), (cx, cy - 3.6), (cx + 4, cy), (cx, cy + 3.6)], "ginger", 0.5 - j * 0.5, 3.4, cast=(1, 1, 0.6))
    s.part([(520, 203), (530, 208), (542, 201), (547, 206), (532, 215), (518, 209)], "wine", 0.4, 3.6, [([(524, 207), (532, 211), (542, 206)], 1.2, -1.8)], cast=(1, 2, 0.8))
    s.part([(526, 210), (533, 211), (532, 221), (527, 223), (524, 216)], "wine", 0.1, 3, cast=(1, 2, 0.8))
    straw_hat(s, 530, 168, 33, -7)


# ---------------------------------------------------------------- light

LAMP = (241, BACK + 14 - 94, 16)  # x, height over the floor, distance from the wall
HEARTH = (430, 96, 300)  # out of the picture, behind us


def shade(s):
    n, p = s.nrm, s.pos
    lampy = 1.4 * toward(p, LAMP, 62, 0.35, n) + 0.24 * toward(p, LAMP, 190, 0.5, n)
    near = np.hypot(XX - 241, (YY - 94) * 1.1)
    lampy += 0.1 * np.exp(-((near / 34) ** 2)) * (p[:, :, 2] < 14)
    lampy = lampy / (1 + 0.55 * lampy) * (1 - 0.55 * s.sunless)
    hearth = 0.6 * toward(p, HEARTH, 330, 0.25, n) * (1 - 0.6 * s.sunless)
    x0, x1, y0, y1 = WINDOW
    moon = 0.3 * toward(p, (178, BACK - 102, 6), 70, 0.3, n)
    room = 0.1 + 0.05 * n[:, :, 1] + 0.03 * n[:, :, 2]
    room = room * np.interp(YY, [0, 50, 200, 300, 360], [0.5, 0.95, 1, 0.9, 0.7])
    total = (lampy + hearth + moon + room) * (1 - 0.26 * s.dull)
    total = total * np.interp(XX, [0, 90, 600, 640], [0.72, 1, 1, 0.82]) * np.interp(YY, [0, 44], [0.72, 1])
    skin = 0.4 * np.isin(s.mat, [NAMES[k] for k in SKINS]) * (s.own > 0)
    level = skin + 7.7 * np.power(np.maximum(total, 0), 0.62) - 0.35 + s.tone + 0.12 * noise2(H, W, 7, 11, 800)
    hue = (lampy * 1.25 + hearth * 0.95 - moon * 0.9) / (total + 0.02) * 3.2 + 0.35 + 0.2 * noise2(H, W, 6, 9, 801)
    idx = clean(np.clip(np.floor(level), 0, kit.STEPS - 1).astype(int), s.own == 0, 2)
    out = np.array(kit.RAMPS)[s.mat, np.clip(np.floor(hue), 0, 4).astype(int), idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the whole picture

STACK = (412, 217)
GROW = tuple(range(4, 29, 2))  # plates in each cell; the first is the picture itself


def paint(people=0, plates=GROW[0]):
    kit.BACK = BACK
    s = kit.Scene()
    draw_wall(s)
    draw_window(s)
    draw_floor(s)
    draw_shelf(s)
    draw_coat(s)
    lamp(s)
    draw_sink(s)
    dirty_side(s)
    draw_table(s)
    s.who, s.ground = 3, 316
    pile(s, *STACK, plates, 5)
    s.who = 0
    queen(s, people)
    cook(s, people)
    return s


def steam(k):
    """Warm vapour off the water: soft plumes in three thicknesses that climb and thin out."""
    w, h = STEAM_BOX[2:]
    y, x = np.mgrid[0:h, 0:w].astype(float)
    t = (h - y) / h
    out = np.zeros((h, w, 4), np.uint8)
    thick = np.zeros((h, w))
    for i, (x0, wide, tall, amp, ph) in enumerate(((22, 8, 0.86, 7, 0.2), (56, 10, 1.0, 9, 1.7), (88, 8, 0.8, 7, 3.1), (112, 6, 0.6, 5, 4.4))):
        q = ph + k * 2 * math.pi / 3
        mid = x0 + amp * t * np.sin(t * 5.2 - q) + 7 * t
        spread = wide * (0.7 + 1.5 * t)
        fade = np.clip(1 - t / tall, 0, 1) * np.clip(t * 9, 0, 1)
        puff = 0.75 + 0.35 * np.sin(t * 15 - q + i) * np.clip(t * 3, 0, 1)
        thick += np.exp(-(((x - mid) / spread) ** 2)) * fade * puff
    level = thick + 0.09 * noise2(h, w, 5, 5, 810 + k)
    for edge, a in ((0.2, 26), (0.38, 48), (0.58, 74), (0.82, 100)):
        out[level > edge] = (*rgb("f2dfbe"), a)
    return Image.fromarray(out)


STEAM_BOX = (132, 92, 134, 112)


def box_of(pics):
    d = np.zeros((H, W), bool)
    for p in pics[1:]:
        d |= (p != pics[0]).any(2)
    ys, xs = np.nonzero(d)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def main():
    names = ("plates.png", "plates-stack.png", "plates-people.png", "plates-steam.png", "plates.json")
    if "--draft" in sys.argv:
        k = int(sys.argv[sys.argv.index("--cell") + 1]) if "--cell" in sys.argv else 0
        Image.fromarray(shade(paint(k % 3, GROW[min(len(GROW) - 1, k)]))).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    if any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    pic = shade(paint())
    Image.fromarray(pic).save(OUT / "plates.png")
    info = {"picture": "plates.png", "note": "Paste in this order: people, stack, steam. Clear pixels leave the picture as it is."}
    moves = [pic, shade(paint(1)), shade(paint(2))]
    places = []
    split = 420  # she is left of it, the cook right of it
    halves = [[np.where((XX < split)[:, :, None] == left, p, pic) for p in moves] for left in (True, False)]
    boxes = [box_of(h) for h in halves]
    w, h = max(b[2] - b[0] for b in boxes), max(b[3] - b[1] for b in boxes)
    sheet = Image.new("RGBA", (w * 3, h * 2))
    for row, (who, b, half) in enumerate(zip(("queen", "cook"), boxes, halves)):
        for i, p in enumerate(half):
            sheet.paste(Image.fromarray(p[b[1] : b[3], b[0] : b[2]]), (i * w, row * h))
        places.append({"who": who, "row": row, "x": b[0], "y": b[1], "w": b[2] - b[0], "h": b[3] - b[1]})
    sheet.save(OUT / "plates-people.png")
    info["people"] = {"file": "plates-people.png", "cell": [w, h], "cells": 3, "rows": 2, "places": places, "order": [0, 1, 0, 2], "fps": 5}
    stacks = []
    for n in GROW:
        s = paint(0, n)
        q = shade(s)
        a = np.where(((q != pic).any(2) | (s.own == 3)) & (XX > 360) & (XX < 484), 255, 0)
        stacks.append(np.dstack([q, a]).astype(np.uint8))
    cover = np.max([c[:, :, 3] for c in stacks], 0) > 0
    ys, xs = np.nonzero(cover)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    kit.strip([Image.fromarray(c[y0:y1, x0:x1]) for c in stacks], OUT / "plates-stack.png")
    info["stack"] = {"file": "plates-stack.png", "cell": [x1 - x0, y1 - y0], "x": x0, "y": y0, "cells": len(GROW), "plates": list(GROW), "rest": 0, "fps": 3.6, "note": "cell k holds plates[k]; the first is the still. Go up one cell at a time and stay on the last."}
    kit.strip([steam(k) for k in range(3)], OUT / "plates-steam.png")
    x, y, w, h = STEAM_BOX
    info["steam"] = {"file": "plates-steam.png", "cell": [w, h], "x": x, "y": y, "cells": 3, "fps": 3, "alpha": "soft: blend, do not cut"}
    (OUT / "plates.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
