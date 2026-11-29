# Legacy: this script only seeded art-source/objects/tree.png; the PNG is the source now.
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
LEAF = ramp([164, 156, 146, 134, 120, 104, 90], [92, 94, 94, 92, 90, 88, 80],
            [18, 28, 40, 54, 70, 86, 98])
BARK = ramp([356, 10, 20, 27, 32, 37, 42], [84, 86, 90, 90, 88, 84, 72],
            [22, 33, 46, 60, 74, 86, 94])

# ---- stamps -------------------------------------------------------------------------
# One leaf: a downward-pointing drop, 5 px wide and 7 tall. Digits are steps down from
# the leaf's highlight tone T: 0 the vertical highlight streak through the upper middle,
# 1 the body, 2 the dark right edge and tip (STEP below). Each leaf spans three tones; a
# 1 px gap ring one more step down goes round it, so every leaf keeps its own edge. Two streak
# placements, same light logic.
LEAVES = [
    [".111.",
     "11011",
     "10012",
     "10012",
     "11012",
     ".112.",
     "..2.."],
    [".111.",
     "11011",
     "11002",
     "11012",
     "11012",
     ".112.",
     "..2.."],
]

# Steps down the ramp for highlight, body and tip: a wide span so neighbouring tones
# do not blend. The gap ring sits one further step down.
STEP = (0, 1, 3)

# Crown layout: one character per leaf on a staggered grid (6 px across, 5 px down, odd
# rows shifted 3 px), so each pointed tip falls in the notch between two leaves of the
# row below. The digit is the leaf's highlight tone in LEAF; '.' is no leaf, 'x' a gap
# where a limb peeks through. Tones alternate within a row so neighbours stand apart,
# and the whole set steps down from the top left to the bottom right. Leaves are laid
# top to bottom; the egg outline is the leaves' own scalloped gap ring.
LAYOUT = [
    "...666.....",
    ".656565....",
    ".6565654...",
    "65656545...",
    "565654545..",
    "54545434...",
    "454543434..",
    "4343x343...",
    ".343433x...",
    ".x23232....",
    "..3232x....",
    "...22......",
]
LX0, LY0 = 2, 3
SHAPE = [[(c + r) % 2 for c in range(11)] for r in range(len(LAYOUT))]
JITTER = [[(0, 1, 0, -1, 0, 1, -1)[(c * 3 + r * 2) % 7] for c in range(11)]
          for r in range(len(LAYOUT))]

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
            if ch == ".":
                continue
            x = LX0 + c * 6 + (3 if r % 2 else 0)
            # Edge leaves lean out a pixel on alternate rows, so the sides scallop
            # instead of stacking into straight columns.
            if c == len(row) - len(row.lstrip(".")):
                x -= r % 2
            elif c == len(row.rstrip(".")) - 1:
                x += (r + 1) % 2
            yield r, c, ch, x, LY0 + r * 5 + JITTER[r][c]


def stamp_pixels(st, x, y):
    for dy, line in enumerate(st):
        for dx, p in enumerate(line):
            if p != "." and 0 <= x + dx < W and 0 <= y + dy < H:
                yield x + dx, y + dy, int(p)


def draw():
    img = np.zeros((H, W, 3), np.uint8)
    draw_grass(img)

    def ring(st, x, y):  # the stamp grown by 1 px (4 neighbours), minus itself
        own = {(px, py) for px, py, _ in stamp_pixels(st, x, y)}
        grown = {(px + dx, py + dy) for px, py in own
                 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        return [(px, py) for px, py in grown - own if 0 <= px < W and 0 <= py < H]

    mask = np.zeros((H, W), bool)
    for r, c, ch, x, y in leaf_cells():
        st = LEAVES[SHAPE[r][c]]
        for px, py, _ in stamp_pixels(st, x, y):
            mask[py, px] = True
        for px, py in ring(st, x, y):
            mask[py, px] = True
    mask = fill_holes(mask)

    for dy, line in enumerate(TRUNK):  # trunk first; the crown covers its fork
        for dx, p in enumerate(line):
            if p != ".":
                img[TRUNK_Y + dy, TRUNK_X + dx] = BARK[int(p)]

    img[mask] = LEAF[0]  # dark body: the gaps between leaves
    for (x, y), (ddx, ddy), n in LIMBS:
        for k in range(n):
            px, py = x + ddx * k, y + ddy * k
            if mask[py, px]:
                img[py, px] = BARK[2]
                img[py + 1, px] = BARK[0]

    # Top to bottom. A leaf's gap ring only darkens pixels no leaf has claimed yet, so
    # the tips of the row above stay in front of it; its own pixels go on top.
    leafy = np.zeros((H, W), bool)
    for r, c, ch, x, y in leaf_cells():
        if ch == "x":
            continue
        T = int(ch)
        st = LEAVES[SHAPE[r][c]]
        for px, py in ring(st, x, y):
            if not leafy[py, px]:
                img[py, px] = LEAF[max(0, T - 4)]
        for px, py, d in stamp_pixels(st, x, y):
            img[py, px] = LEAF[max(0, T - STEP[d])]
            leafy[py, px] = True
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
