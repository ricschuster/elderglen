# Style object study (note 99, rule 11): a leafy tree drawn from hand-authored pixel
# stamps, not procedural noise. Every pixel is original; the palette comes from the
# rule-built ramps (ramp() copied from make_basics.py), never from the reference.
# Run: python3 tree.py  (writes tree-1x.png and tree-4x.png here, and, when the git
# ignored reference crop exists, compare-tree.png beside it; that file holds reference
# pixels and must never be committed).
import colorsys
import os
from collections import deque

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
# the darkest tone). Index 0 is the darkest and doubles as the outline (rule 3).
GRASS = ramp([158, 146, 124, 106, 96, 88], [88, 86, 76, 84, 82, 70], [24, 36, 50, 62, 75, 87])
LEAF = ramp([160, 152, 142, 132, 122, 110, 94], [92, 90, 88, 86, 86, 84, 80],
            [12, 22, 34, 50, 68, 88, 99])
BARK = ramp([352, 8, 18, 26, 32, 38, 44], [86, 82, 92, 94, 92, 88, 74],
            [18, 26, 36, 50, 64, 78, 90])

# ---- stamps -------------------------------------------------------------------------
# Leaves: digits are steps down from the leaf's top tone, '.' is clear. Each leaf is a
# pointed shield: a lit tip at the top left, a middle body, a dark V underneath that the
# next row's leaves half cover (rule 11). Four shapes, two leaning each way.
LEAVES = [
    [".00..",
     "00113",
     "0112.",
     ".123.",
     "..3.."],
    ["..00.",
     "31100",
     ".2110",
     ".321.",
     "..3.."],
    ["..0..",
     ".001.",
     "00113",
     ".123.",
     "..3.."],
    [".000..",
     "001113",
     ".0122.",
     "..23..",
     "..3..."],
]

# Canopy layout: one character per leaf on a staggered lattice (5 px across, 4 px down,
# odd rows shifted 2 px). The digit is the leaf's top tone in LEAF; '.' is no leaf, 'x'
# is a hole in the leaves where the dark body and a limb show through. The light comes
# from the top left: lit and middle leaves alternate in the upper crown so each leaf
# reads on its own, the lower third sinks into the shadow mass.
LAYOUT = [
    "...646....",
    "..64646...",
    ".6465656..",
    ".46464645.",
    "6465656454",
    "5646464545",
    "4565454x43",
    "5454545434",
    "45x4343434",
    "343x434343",
    ".434x34343",
    ".3x4343x3.",
    "..343x34..",
    "...3.x.3..",
]
LX0, LY0 = 2, 4          # lattice origin
LEAF_SHAPE = [[(c * 3 + r * 2 + (r // 2)) % 4 for c in range(10)] for r in range(15)]
JITTER = [[((c * 5 + r * 3) % 3) - 1 for c in range(10)] for r in range(15)]  # -1, 0, 1 px

# Trunk and roots: digits index BARK, '.' is clear. Dark rim on both sides, a lit band
# just left of centre (rule 8), a few dark grain streaks, and a fork whose limbs climb
# into the lower crown. Top row sits at y = TRUNK_Y.
TRUNK = [
    ".10.........01..",
    ".120.......021..",
    "..120.....0210..",
    "..0230...02310..",
    "...02310023410..",
    "...01234334520..",
    "....01234543210.",
    "....0134543210..",
    ".....01345320...",
    ".....01345320...",
    ".....01245320...",
    ".....01345420...",
    ".....01355320...",
    ".....01345320...",
    ".....01245310...",
    ".....01345320...",
    ".....01355320...",
    ".....01345420...",
    ".....01345320...",
    ".....01245320...",
    "....001345321...",
    "....0123453210..",
    "...01234553210..",
    "...012345543210.",
    "..0122345543321.",
    ".012233455443210",
    "0123.03455430210",
    "0110..0110...010",
]
TRUNK_X, TRUNK_Y = 19, 60

# Limbs seen through the leaf holes: (x, y) start, direction, length. Lit top pixel,
# dark underside.
LIMBS = [((26, 60), (-1, -1), 13), ((32, 60), (1, -1), 10), ((19, 49), (-1, -1), 6),
         ((14, 46), (0, -1), 5)]


def grass_tile():
    """A 16 by 16 grass tile (rule 4): fine noise, bulk in the low middle tones."""
    r = np.random.default_rng(11)
    t = np.zeros((16, 16, 3), np.uint8)
    for y in range(16):
        for x in range(16):
            q = r.random()
            k = 3 if q < 0.46 else 2 if q < 0.80 else 4 if q < 0.92 else 1
            t[y, x] = GRASS[k]
    for _ in range(14):  # short blades: lit tip over a darker root
        x, y = int(r.integers(0, 16)), int(r.integers(0, 14))
        t[y, x] = GRASS[5 if r.random() < 0.2 else 4]
        t[y + 1, x] = GRASS[2]
    return t


def shade_grass(img, cx, cy, rx, ry):
    """Rule 6: the cast shadow steps the grass down its own ramp (two in the core,
    one on a dithered rim)."""
    lut = {c: i for i, c in enumerate(GRASS)}
    for y in range(H):
        for x in range(W):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            steps = 2 if e < 0.55 else 1 if e < 1.0 and (x + y) % 2 == 0 else 0
            i = lut.get(tuple(int(v) for v in img[y, x]))
            if steps and i is not None:
                img[y, x] = GRASS[max(0, i - steps)]


def fill_holes(mask):
    out = np.zeros_like(mask)
    q = deque((x, y) for x in range(W) for y in (0, H - 1))
    q.extend((x, y) for y in range(H) for x in (0, W - 1))
    while q:
        x, y = q.popleft()
        if 0 <= x < W and 0 <= y < H and not out[y, x] and not mask[y, x]:
            out[y, x] = True
            q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    return ~out


def leaf_cells():
    for r, row in enumerate(LAYOUT):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            x = LX0 + c * 5 + (2 if r % 2 else 0)
            y = LY0 + r * 4 + JITTER[r][c]
            yield r, c, ch, x, y


def draw():
    img = np.tile(grass_tile(), (H // 16 + 1, W // 16 + 1, 1))[:H, :W].copy()
    shade_grass(img, 28, 84, 20, 6)

    # Canopy footprint: the union of every cell's stamp, holes included, then filled.
    mask = np.zeros((H, W), bool)
    for r, c, ch, x, y in leaf_cells():
        st = LEAVES[LEAF_SHAPE[r][c]]
        for dy, line in enumerate(st):
            for dx, p in enumerate(line):
                if p != "." and 0 <= x + dx < W and 0 <= y + dy < H:
                    mask[y + dy, x + dx] = True
    mask = fill_holes(mask)

    # Trunk first; the crown covers its fork.
    for dy, line in enumerate(TRUNK):
        for dx, p in enumerate(line):
            if p != ".":
                img[TRUNK_Y + dy, TRUNK_X + dx] = BARK[int(p)]

    # Dark body under the leaves, so holes read as shadow, not grass.
    img[mask] = LEAF[1]
    for (x, y), (ddx, ddy), n in LIMBS:
        for k in range(n):
            px, py = x + ddx * k, y + ddy * k
            if mask[py, px]:
                img[py, px] = BARK[2]
                if mask[py + 1, px]:
                    img[py + 1, px] = BARK[0]

    # Leaves top to bottom: each covers the dark V of the row above.
    for r, c, ch, x, y in leaf_cells():
        if ch == "x":
            continue
        T = int(ch)
        st = LEAVES[LEAF_SHAPE[r][c]]
        for dy, line in enumerate(st):
            for dx, p in enumerate(line):
                px, py = x + dx, y + dy
                if p != "." and 0 <= px < W and 0 <= py < H:
                    # '3' is the dark gap under a leaf: always the two darkest tones.
                    # Shadow-side leaves keep a narrower body step so they still read on the
                    # dark body.
                    if p == "3":
                        tone = 2 if T >= 6 else 1 if T >= 4 else 0
                    elif p == "2" and T <= 4:
                        tone = T - 1
                    else:
                        tone = max(0, T - int(p))
                    img[py, px] = LEAF[tone]

    # Rim (rule 3): the darkest leaf tone on the outermost ring of the crown.
    inner = mask.copy()
    inner[1:] &= mask[:-1]
    inner[:-1] &= mask[1:]
    inner[:, 1:] &= mask[:, :-1]
    inner[:, :-1] &= mask[:, 1:]
    img[mask & ~inner] = LEAF[0]
    return img


def big(a, z):
    return Image.fromarray(a).resize((a.shape[1] * z, a.shape[0] * z), Image.NEAREST)


if __name__ == "__main__":
    a = draw()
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
    canopy = [colorsys.rgb_to_hsv(*(v / 255 for v in p))[2] for p in a[4:66, 2:56].reshape(-1, 3)
              if p[1] > p[0]]
    v = np.array(canopy)
    print(f"canopy-ish greens: under v42 {np.mean(v < 0.42):.0%}, over v78 {np.mean(v > 0.78):.0%}")
