# Style object study (note 99, rule 11): a leafy tree drawn from hand-authored pixel
# stamps, not procedural noise. Every pixel is original; the palette comes from the
# rule-built ramps (ramp() copied from make_basics.py), never from the reference.
# Run: python3 tree.py  (writes tree-1x.png and tree-4x.png here, and, when the git
# ignored reference crop exists, compare-tree.png beside it; that file holds reference
# pixels and must never be committed).
import colorsys
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "..", "..", "docs", "reference", "stardew", "screenshots")
REF = os.path.join(SHOTS, "ref", "ref-tree.png")
W, H = 60, 92


def ramp(hs, ss, vs):
    out = []
    for h, s, v in zip(hs, ss, vs):
        r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, s / 100, v / 100)
        out.append((round(r * 255), round(g * 255), round(b * 255)))
    return out


# Rule 1 (hue bends to yellow in light, teal or red in shade), rule 2 (saturation high to
# the darkest tone). Index 0 is the darkest and doubles as the outline (rule 3). The
# darkest leaf tone is lifted off near black (value 18, not 12).
GRASS = ramp([158, 146, 124, 106, 96, 88], [88, 86, 76, 84, 82, 70], [24, 36, 50, 62, 75, 87])
LEAF = ramp([162, 154, 144, 132, 120, 106, 92], [90, 90, 88, 86, 86, 84, 78],
            [18, 27, 37, 50, 66, 84, 97])
BARK = ramp([356, 10, 20, 27, 32, 37, 42], [84, 86, 90, 90, 88, 84, 72],
            [22, 33, 46, 60, 74, 86, 94])

# ---- stamps -------------------------------------------------------------------------
# One leaf: a rounded shield 6 px wide. Digits are steps down from the leaf's top tone:
# 0 the lit top left edge, 1 the body, 2 the shaded lower right, 3 the underside that
# tucks under the lit tops of the next row. Two widths, same light logic.
LEAVES = [
    [".0000.",
     "001111",
     "011112",
     ".1223.",
     "..33.."],
    [".000..",
     "00111.",
     "011112",
     ".1223.",
     "..33.."],
]

# Crown layout: one character per leaf on a regular staggered grid (5 px across, 4 px
# down, odd rows shifted 3 px right, which lays the rows like scales). The digit is the
# leaf's top tone in LEAF; '.' is no leaf, 'x' a hole where a limb shows. The tones step
# down row by row from the top left (light) to the bottom right (shade), so the light
# reads from the layout, not from scattered spots. The outline of the egg shape (widest a
# little above the middle) comes from the leaf tips themselves.
LAYOUT = [
    "....665....",
    "..656554...",
    "..6565544..",
    ".65655454..",
    ".656545443.",
    ".55454343..",
    ".545434343.",
    ".45434x33..",
    ".434343332.",
    ".3x343232..",
    "..3432x32..",
    "..3232x2...",
    "...32322...",
    "....22.....",
]
LX0, LY0 = 1, 4
SHAPE = [[(c + 2 * r) % 3 == 0 and 1 or 0 for c in range(11)] for r in range(14)]
JITTER = [[(0, 1, 0, 0, -1)[(c * 2 + r * 3) % 5] for c in range(11)] for r in range(14)]

# Trunk and roots: digits index BARK, '.' is clear. Dark rims on both sides, a lit band
# left of centre, two darker vertical grain lines (rule 8). The fork climbs into the
# crown; the roots flare wide onto the grass. Top row sits at y = TRUNK_Y.
TRUNK = [
    "......10..........01......",
    "......120........021......",
    ".......120......0210......",
    ".......0230....02310......",
    "........02310.024310......",
    "........0124543543210.....",
    ".........01245343210......",
    ".........01245343210......",
    ".........01245243210......",
    ".........01255343210......",
    ".........01245343210......",
    ".........01245343210......",
    ".........01245243210......",
    ".........01255343210......",
    ".........01245343210......",
    ".........01245343210......",
    ".........01245243210......",
    ".........01255343210......",
    ".........01245343210......",
    "........001245343210......",
    "........0112453432100.....",
    ".......01224553432110.....",
    "......0122455534322100....",
    ".....012234555443322110...",
    "...0112234455544332211100.",
    "..011223345554443322211110",
    ".0112233.0455440.3322.1110",
    "0111220...01110...0221.010",
    ".000......0000.....00...0.",
]
TRUNK_X, TRUNK_Y = 13, 58

# Limbs glimpsed through the leaf holes: start, direction, length.
LIMBS = [((20, 57), (-1, -1), 12), ((32, 57), (1, -1), 9)]

# Grass: one flat tone with a few hand-placed blade marks (x, y, height).
BLADES = [(4, 6, 3), (13, 2, 2), (47, 3, 3), (55, 11, 2), (8, 20, 2), (52, 26, 3),
          (3, 38, 2), (56, 44, 2), (6, 66, 3), (51, 64, 2), (44, 74, 3), (9, 79, 2),
          (55, 84, 3), (37, 90, 2), (15, 89, 3), (31, 70, 2), (26, 0, 2), (39, 14, 2)]


def draw_grass(img):
    img[:, :] = GRASS[3]
    # Soft cast shadow (rule 6): one step darker, a dithered rim.
    for y in range(H):
        for x in range(W):
            e = ((x - 28) / 22) ** 2 + ((y - 83) / 7) ** 2
            if e < 0.7 or (e < 1.0 and (x + y) % 2 == 0):
                img[y, x] = GRASS[2]
    for x, y, n in BLADES:
        base = 2 if tuple(img[y, x]) == GRASS[2] else 3
        for k in range(n):
            if y + k < H:
                img[y + k, x] = GRASS[base + 1] if k == 0 else GRASS[base - 1]


def fill_holes(mask):
    out = np.zeros_like(mask)
    stack = [(x, y) for x in range(W) for y in (0, H - 1)] + \
            [(x, y) for y in range(H) for x in (0, W - 1)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < W and 0 <= y < H and not out[y, x] and not mask[y, x]:
            out[y, x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return ~out


def leaf_cells():
    for r, row in enumerate(LAYOUT):
        for c, ch in enumerate(row):
            if ch != ".":
                yield r, c, ch, LX0 + c * 5 + (3 if r % 2 else 0), LY0 + r * 4 + JITTER[r][c]


def stamp_pixels(st, x, y):
    for dy, line in enumerate(st):
        for dx, p in enumerate(line):
            if p != "." and 0 <= x + dx < W and 0 <= y + dy < H:
                yield x + dx, y + dy, int(p)


def draw():
    img = np.zeros((H, W, 3), np.uint8)
    draw_grass(img)

    mask = np.zeros((H, W), bool)
    for r, c, ch, x, y in leaf_cells():
        for px, py, _ in stamp_pixels(LEAVES[SHAPE[r][c]], x, y):
            mask[py, px] = True
    mask = fill_holes(mask)

    for dy, line in enumerate(TRUNK):  # trunk first; the crown covers its fork
        for dx, p in enumerate(line):
            if p != ".":
                img[TRUNK_Y + dy, TRUNK_X + dx] = BARK[int(p)]

    img[mask] = LEAF[1]  # body under the leaves: holes read as shade, not grass
    for (x, y), (ddx, ddy), n in LIMBS:
        for k in range(n):
            px, py = x + ddx * k, y + ddy * k
            if mask[py, px]:
                img[py, px] = BARK[2]
                img[py + 1, px] = BARK[0]

    for r, c, ch, x, y in leaf_cells():  # top to bottom, each row over the last
        if ch == "x":
            continue
        T = int(ch)
        for px, py, d in stamp_pixels(LEAVES[SHAPE[r][c]], x, y):
            img[py, px] = LEAF[max(0, T - d)]

    inner = mask.copy()  # rim: darkest leaf tone on the outer ring (rule 3)
    inner[1:] &= mask[:-1]
    inner[:-1] &= mask[1:]
    inner[:, 1:] &= mask[:, :-1]
    inner[:, :-1] &= mask[:, 1:]
    img[mask & ~inner] = LEAF[0]
    return img, mask


def big(a, z):
    return Image.fromarray(a).resize((a.shape[1] * z, a.shape[0] * z), Image.NEAREST)


if __name__ == "__main__":
    a, mask = draw()
    Image.fromarray(a).save(os.path.join(HERE, "tree-1x.png"))
    big(a, 4).save(os.path.join(HERE, "tree-4x.png"))
    if os.path.exists(REF):  # study only, git ignored
        ref = Image.open(REF).convert("RGB")
        z = 4
        out = Image.new("RGB", (W * z * 2 + 30, H * z + 24), (40, 36, 44))
        ImageDraw.Draw(out).text((10, 4), "reference (study only) | ours", fill="white")
        out.paste(ref.resize((W * z, H * z), Image.NEAREST), (10, 18))
        out.paste(big(a, z), (20 + W * z, 18))
        out.save(os.path.join(SHOTS, "compare-tree.png"))
    v = np.array([colorsys.rgb_to_hsv(*(c / 255 for c in p))[2] for p in a[mask]])
    print(f"crown: under v42 {np.mean(v < 0.42):.0%}, over v78 {np.mean(v > 0.78):.0%}")
