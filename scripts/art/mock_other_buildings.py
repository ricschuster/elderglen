#!/usr/bin/env python3
"""Other buildings, outsides: rough mock-ups (note 138, O1). Rough mock-ups to judge a direction
(silhouette, material, scale, set coherence): no seeds, no shape pass, no export, no game change.

Draws, on the `home` palette, reusing the helpers of mock_buildings.py, into
art-source/build/mock/other/: fisher's hut, forest farmstead, beach elf house, forge hut,
hermit's tower, mine mouth, quarry tent. Review sheets in art-source/build/review/:
o1-other-set-1x.png and o1-other-set-3x.png: a first row of approved final pictures for
comparison (smithy, healer, library, burrow-gardener, barn from art-source/objects/), then the
seven, each beside a standing human and a Brimmer (halfling) on the game ground shadow.
Sprites are anchored at their bottom edge.

    python3 scripts/art/mock_other_buildings.py
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import C, px  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(mb.ROOT, "art-source", "build", "mock", "other")
REVIEW = mb.REVIEW
WALK = os.path.join(mb.ROOT, "art-source", "people", "walk")
OBJ = os.path.join(mb.ROOT, "art-source", "objects")


def smoke(c, x, y, n=6):
    for k in range(n):
        c.put(x + int(math.sin(k * 1.3) * 3), y - k * 2, "wool", 3 if k < 4 else 2)
        c.put(x + 1 + int(math.sin(k * 1.3) * 3), y - k * 2, "wool", 2)


def reeds(c, x0, x1, y, n, seed):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x = int(r.integers(x0, x1))
        h = int(r.integers(5, 12))
        for k in range(h):
            c.put(x + (k > h - 3), y - k, "grass", 3 if k > 2 else 1)
        if h > 8:
            c.put(x, y - h, "dirt", 1)


def arch_door(c, cx, base, w=20, h=34, body=("post", 3), hi=("post", 4), lo=("post", 1)):
    """A person height arched plank door with a stone surround."""
    half = w // 2
    top = base - h + half
    for y in range(base - h - 2, base + 1):
        for x in range(cx - half - 2, cx + half + 3):
            def ins(rr):
                return abs(x - cx) <= rr and (y >= top or (x - cx) ** 2 + (y - top) ** 2 <= rr * rr + rr * 0.6)
            if ins(half + 2):
                c.put(x, y, "stone", 1)
            if ins(half + 1):
                c.put(x, y, "stone", 3 if x < cx else 2)
            if ins(half - 1):
                k = (x - (cx - half)) % 5
                c.put(x, y, *(lo if k == 4 else hi if k == 0 else body))
    c.rect(cx - half - 3, base, cx + half + 3, base, "stone", 2)
    c.rect(cx + half - 5, base - h // 2, cx + half - 4, base - h // 2 + 1, "gold", 3)
    for yy in (top + 3, base - 7):
        c.rect(cx - half + 1, yy, cx + half - 1, yy, "stone", 1)


def figure(folder, hair):
    """Row 0 frame 0 (facing down) of the layers present, stacked: back hair, body, trousers,
    boots, shirt, eyes, front hair. A 16 by 36 RGBA image."""
    order = [hair + "-back", "body", "trousers", "boots", "shirt", "eyes", hair + "-front"]
    out = np.zeros((36, 16), np.uint8)
    for n in order:
        p = os.path.join(WALK, folder, n + ".png")
        if os.path.exists(p):
            a = px.read_indexed(p)[:36, :16]
            out = np.where(a > 0, a, out)
    return mb.rgba(out)


def shift_rows(src, dst, fn):
    for y in range(src.h):
        sh = fn(y)
        for x in range(src.w):
            if src.a[y, x] and 0 <= x + sh < dst.w:
                dst.a[y, x + sh] = src.a[y, x]


def burrow_mound(c, cx, half, top, shoulder, face_top, base, seed=3):
    """The approved burrow-gardener recipe: mb.mound with a dark soil face (dirt recoloured to soil)
    set with stones, and crop rows, flowers and leafy tufts growing over the turf top."""
    mb.mound(c, cx, half, top, shoulder, face_top, base)
    r = np.random.default_rng(seed)
    for y in range(c.h):
        for x in range(c.w):
            if c.ramp_at(x, y) == "dirt":
                c.put(x, y, "soil", int(px.STEP_OF[c.a[y, x]]))
    for _ in range(60):  # stones in the soil face
        x, y = int(r.integers(cx - half + 4, cx + half - 4)), int(r.integers(face_top + 3, base - 6))
        if c.ramp_at(x, y) == "soil" and c.ramp_at(x + 3, y) == "soil":
            k = float(r.choice([1.5, 2, 2.5]))
            c.disc(x, y, k, "stone", 3)
            c.put(x - 1, y - 1, "stone", 4)
            c.rect(int(x - k), int(y + k), int(x + k), int(y + k), "stone", 1)
    for k, y in enumerate(range(top + 8, shoulder - 6, 7)):  # roof garden rows
        for x in range(cx - half + 12, cx + half - 8):
            if c.ramp_at(x, y) == "turf" and c.ramp_at(x, y + 2) == "turf":
                c.put(x, y, "soil", 3)
                c.put(x, y + 1, "soil", 3)
                c.put(x, y + 2, "soil", 1)
                if x % 5 == k % 5:
                    c.put(x, y - 2, "crop", 4)
                    c.put(x, y - 1, "crop", 3)
                    c.put(x + 1, y - 1, "crop", 4)
                if x % 9 == 4 and k % 2:
                    c.put(x, y - 2, "bloom", 1 + (x // 9) % 2)


# ---- Brimmer: the fisher's hut (10 by 7: canvas 160 by 140) ---------------------------------------
def fisher():
    c = C(160, 140, 41)
    burrow_mound(c, 98, 56, 20, 48, 58, 98)
    mb.window_round(c, 124, 76)
    mb.chimney(c, 84, 8, 38, w=12, smoke=False)
    smoke(c, 90, 6)
    # the plank frontage on stilts over the reeds, red tile eave strip as the approved store
    c.planks(6, 94, 118, 127, "post", 3, 4, 2, pitch=5, vertical=True)
    c.rect(4, 127, 120, 129, "post", 1)
    mb.shingles(c, 0, 124, 84, 94, "roof", 4, 3, 2)
    c.rect(0, 95, 124, 95, "post", 0)
    for sx in (12, 44, 76, 108):
        c.rect(sx, 130, sx + 3, 139, "post", 2)
        c.rect(sx, 130, sx, 139, "post", 3)
        c.rect(sx - 1, 138, sx + 4, 139, "wet", 2)
    c.rect(46, 100, 100, 122, "post", 0)
    mb.bay_goods(c, 48, 102, 98, 120)
    c.rect(44, 99, 102, 100, "post", 4)
    c.rect(44, 122, 102, 124, "post", 4)
    mb.front_door(c, 16, 126, 14, 26, ("post", 2), ("post", 3), ("post", 1), glass_top=False)
    mb.bracket_sign(c, 122, 100, "wide", ("cloth", 3), ("cloth", 4), 14, ("linen", 3))
    c.rect(120, 130, 158, 133, "post", 3)  # the jetty
    c.rect(120, 130, 158, 130, "post", 4)
    c.rect(120, 134, 158, 134, "post", 1)
    for sx in (126, 140, 154):
        c.rect(sx, 135, sx + 2, 139, "post", 2)
    for sx in (132, 152):  # nets drying on poles
        c.rect(sx, 98, sx + 1, 129, "post", 3)
    for y in range(102, 118):
        for x in range(134, 152):
            if (x + y) % 3 == 0 or (x - y) % 4 == 0:
                c.put(x, y, "linen", 3 if y < 110 else 2)
    for tx in (126, 140):  # eel traps
        c.disc(tx + 4, 124, 4, "thatch", 4)
        c.rect(tx, 124, tx + 8, 127, "thatch", 3)
        c.rect(tx, 126, tx + 8, 126, "thatch", 1)
    reeds(c, 0, 160, 139, 36, 5)
    c.outline()
    return c


# ---- Brimmer: the forest farmstead (9 by 5: canvas 144 by 112) ------------------------------------
def farmstead():
    c = C(144, 112, 42)
    burrow_mound(c, 72, 68, 18, 52, 62, 104, seed=9)
    mb.window_round(c, 14, 78, flower_box=[("cloth", 4), ("gold", 3)])
    mb.window_round(c, 130, 78)
    mb.chimney(c, 28, 6, 40, w=10, smoke=False)
    smoke(c, 33, 4)
    mb.door_round(c, 36, 104, ("cloth", 2), ("cloth", 3), ("cloth", 1))
    # the byre front as the approved barn: limewash cob, oak framing, thatch
    c.rect(54, 66, 120, 111, "limewash", 4)
    for x in range(54, 121):
        for y in range(66, 112):
            if (x + y) % 7 == 0:
                c.put(x, y, "limewash", 3)
    for x in (54, 87, 119):
        c.rect(x, 66, x + 1, 111, "post", 2)
    c.rect(54, 98, 120, 99, "post", 2)
    for y in range(52, 68):  # thatch roof
        tt = (y - 52) / 15
        for x in range(int(60 - 8 * tt) - 0, int(114 + 8 * tt) + 1):
            c.put(x, y, "thatch", 5 if (x + y) % 3 else 4 if y > 58 else 6)
    c.rect(50, 67, 124, 68, "thatch", 3)
    c.rect(50, 69, 124, 69, "thatch", 1)
    c.rect(68, 78, 106, 111, "post", 0)
    c.rect(70, 80, 104, 111, "void", 0)
    c.rect(70, 92, 104, 95, "post", 3)  # the half door counter
    c.rect(70, 92, 104, 92, "post", 4)
    c.rect(70, 96, 104, 96, "post", 1)
    for x in (70, 87, 103):
        c.rect(x, 80, x + 1, 111, "post", 2)
    c.rect(66, 76, 108, 79, "post", 4)
    mb.crate(c, 110, 100, 10, 10)
    c.disc(134, 100, 8, "grain", 1)  # hay rick
    c.rect(126, 100, 142, 111, "grain", 1)
    for k in range(40):
        c.put(126 + (k * 5) % 17, 92 + (k * 7) % 19, "grain", 0 if k % 3 else 2)
    c.rect(126, 111, 142, 111, "post", 1)
    for x in range(0, 24, 8):  # paddock gate and fence
        c.rect(x, 94, x + 1, 111, "post", 2)
    c.rect(0, 98, 23, 99, "post", 3)
    c.rect(0, 104, 23, 105, "post", 3)
    c.outline()
    return c


# ---- Elf: the beach house (9 by 7: canvas 144 by 140) ---------------------------------------------
def beach_elf():
    """The healer's grown shape on the shore: a living crown (dune grass and thrift) over bowed
    driftwood ribs, reed screens between the ribs, an arched door ringed with shells."""
    c = C(144, 140, 43)
    cx = 72
    r = np.random.default_rng(7)
    # the body: bowed ribs with woven reed screens between them
    def bow(y):
        return 50 + 6 * math.sin((y - 64) / 66.0 * math.pi)
    for y in range(64, 130):
        hw = bow(y)
        for x in range(int(cx - hw), int(cx + hw) + 1):
            c.put(x, y, "sage", 2 if (x + (y // 4) * 2) % 5 else 1)
            if (y // 4 + x // 3) % 7 == 0:
                c.put(x, y, "sage", 3)
    nrib = 7
    for k in range(nrib):
        f = -1 + 2 * k / (nrib - 1)
        for y in range(60, 131):
            x = int(cx + f * bow(y))
            for dx, st in ((0, 5), (1, 4), (2, 2)):
                c.put(x + dx - 1, y, "cream", {5: 4, 4: 3, 2: 2}[st] if dx else 4)
            c.put(x + 2, y, "post", 1)
    c.rect(int(cx - 55), 128, int(cx + 55), 130, "cream", 4)  # a driftwood sill
    c.rect(int(cx - 55), 131, int(cx + 55), 131, "post", 1)
    # the living crown over the ribs, as the healer's
    def crown(x, y):
        """An irregular living crown: a low broad dome and a taller second lobe on the right,
        lumpy, overhanging the walls at the bottom like the healer's leaf roofs."""
        if y > 72 + int(2 * math.sin(x * 0.7)):
            return False
        out = False
        for ccx, rx, ry in ((cx - 8, 58, 46), (cx + 32, 30, 66)):
            dx, dy = (x - ccx) / rx, (y - 66) / ry
            ang = math.atan2(dy, dx)
            lump = 1 + 0.07 * math.sin(5 * ang + 1) + 0.05 * math.sin(11 * ang)
            over = 1 + 0.10 * max(0.0, dy) ** 2
            if (dx / over) ** 2 + dy ** 2 <= lump ** 2:
                out = True
        return out
    for y in range(2, 74):
        for x in range(144):
            if crown(x, y):
                s_ = 3 if (x - cx) < -14 else 2 if (x - cx) < 26 else 1
                c.put(x, y, "meadow", s_)
    for k in range(-6, 7):  # ribs run up through the crown, pale and lit
        f = k / 6.5
        for t in np.linspace(0, math.pi / 2, 100):
            x = int(cx + 58 * f * math.sin(t))
            y = int(66 - (46 if f < 0.3 else 62) * math.cos(t))
            if crown(x, y) and (y + k) % 5:
                c.put(x, y, "cream", 4)
    for _ in range(1500):  # grass tufts and sandy blades
        x, y = int(r.integers(10, 134)), int(r.integers(6, 70))
        if crown(x, y):
            h = int(r.integers(2, 5))
            col = ("meadow", int(r.choice([3, 4, 5]))) if r.random() < 0.7 else ("grain", int(r.choice([1, 2])))
            for j in range(h):
                c.put(x + int(j * 0.3 * (1 if x > cx else -1)), y - j, *col)
            if r.random() < 0.2:  # sea thrift
                c.put(x, y - h, "blossom", 1)
                c.put(x + 1, y - h, "blossom", 2)
                c.put(x, y - h - 1, "blossom", 0)
    for y in range(2, 74):
        for x in range(144):
            if crown(x, y) and not (crown(x - 1, y) and crown(x + 1, y) and crown(x, y - 1)):
                c.put(x, y, "meadow", 1)
    mb.window_round(c, 34, 96, r=5)
    mb.window_round(c, 110, 96, r=5)
    arch_door(c, 72, 130, w=22, h=34, body=("cream", 4), hi=("cream", 4), lo=("post", 3))
    for k in range(18):  # shells round the door
        t = math.pi * k / 17
        x, y = int(72 + 16 * math.cos(t)), int(96 - 20 * math.sin(t))
        c.put(x, y, "cream", 4)
        c.put(x, y + 1, "blossom", 1 if k % 3 else 0)
    for sx in range(50, 96, 5):
        c.put(sx, 134, "cream", 4)
        c.put(sx + 1, 134, "blossom", 1)
    c.line(116, 70, 124, 70, "post", 2)  # a pole from the crown, the glass float hanging
    c.rect(124, 70, 124, 90, "post", 1)
    c.disc(124, 98, 6, "azure", 3)
    c.disc(123, 97, 3.5, "azure", 4)
    c.put(121, 95, "glass", 3)
    c.ring(124, 98, 6.3, "azure", 1)
    for gx in (4, 12, 128, 136):
        for k in range(5):
            c.put(gx + (k % 2), 138 - k, "meadow", 5)
    c.outline()
    return c


# ---- Dwarf: the forge hut (10 by 7: canvas 160 by 150, sunk into the Mountain slope) --------------
FORGE_DOOR_X = (32, 47)  # the map door: third tile from the left of the 10 tile footprint
ACX, ASPR = 56, 112      # arch centre x, springing line y


def _arch_in(x, y, rx, ry):
    if y >= ASPR:
        return abs(x - ACX) <= rx
    return ((x - ACX) / rx) ** 2 + ((y - ASPR) / ry) ** 2 <= 1


def forge(open_=True):
    c = C(160, 150, 44)
    top = lambda x: int(16 + 0.36 * abs(x - 112) + 3 * math.sin(x * 0.2))
    # the squat rough masonry face, then the slope and the banks over it
    c.masonry(0, 62, 159, 149, ch=6)
    for x in range(160):  # the slope behind and above: turf over rock
        for y in range(top(x), 66):
            s = 3 if (x * 5 + y * 3) % 7 else 2
            if (x + y) % 11 == 0:
                s = 4
            if y - top(x) < 2:
                s = 5
            c.put(x, y, "turf", s if y < 52 else 2)
    mb.stone_patches(c, 14, 24, 56, seed=4, big=1.2)
    for x in range(160):  # bare rock ledge where the slope meets the face
        for y in range(58, 68):
            if (x * 3 + y * 5) % 11 < 7 and y > 58 + int(3 * math.sin(x * 0.3)):
                c.put(x, y, "stone", 2 if (x + y) % 3 else 3)
        c.put(x, 66, "stone", 1)
    bank = lambda y: 9 + int(12 * (149 - y) / 87)
    for y in range(62, 150):  # banks of rock and turf down both sides
        for x in range(160):
            if x < bank(y) + int(2 * math.sin(y * 0.4)) or x > 159 - bank(y) - int(2 * math.sin(y * 0.5 + 1)):
                low = y > 120
                v = c.rng.random()
                c.put(x, y, "stone" if (low and v < 0.7) or v < 0.25 else "turf", 2 if v < 0.3 else 2 if v < 0.75 else 3)
    for x in list(range(0, 18)) + list(range(142, 160)):
        for y in range(70, 150):
            if c.ramp_at(x, y) == "turf" and (x * 7 + y * 3) % 17 == 0:
                c.disc(x, y, 2, "stone", 3)
    # the chimney rising out of the slope
    mb.chimney(c, 112, 0, 62, w=24, smoke=False, cap_extra=2)
    # the wide dwarf cut arch: dressed voussoirs, jamb stones, a carved keystone
    for y in range(ASPR - 52, 150):
        for x in range(0, 112):
            if _arch_in(x, y, 36, 38) and not _arch_in(x, y, 28, 30):
                ang = math.atan2(ASPR - y, x - ACX) if y < ASPR else None
                if ang is not None:
                    seg = int(ang / (math.pi / 11))
                    s = 4 if seg % 2 else 3
                    if (ang / (math.pi / 11)) % 1 < 0.08:
                        s = 1
                else:
                    s = 4 if ((y - ASPR) // 8) % 2 == (x < ACX) else 3
                    if (y - ASPR) % 8 == 7:
                        s = 1
                if not _arch_in(x, y, 36, 38) or (y < ASPR and not _arch_in(x, y + 1, 36, 38)):
                    s = 4
                c.put(x, y, "stone", s)
    c.rect(ACX - 5, ASPR - 40, ACX + 5, ASPR - 29, "stone", 4)  # keystone, carved
    c.rect(ACX - 5, ASPR - 40, ACX - 5, ASPR - 29, "stone", 1)
    c.rect(ACX + 5, ASPR - 40, ACX + 5, ASPR - 29, "stone", 1)
    for k in range(4):
        c.put(ACX - k, ASPR - 36 + k, "stone", 0)
        c.put(ACX + k, ASPR - 36 + k, "stone", 0)
        c.put(ACX - k, ASPR - 36 - k + 6, "stone", 0)
        c.put(ACX + k, ASPR - 36 - k + 6, "stone", 0)
    c.rect(ACX - 40, 149, ACX + 40, 149, "stone", 1)  # the step
    inside = [(x, y) for y in range(ASPR - 32, 150) for x in range(0, 112) if _arch_in(x, y, 28, 30)]
    if open_:
        for x, y in inside:  # dark inside
            c.put(x, y, "void", 0)
        for x, y in inside:  # back wall and hearth glow
            d = abs(x - 44) / 24.0 + (149 - y) / 36.0
            if d < 0.55 or (d < 0.95 and (x + y) % 2 == 0):
                c.put(x, y, "amber", 2 if d < 0.4 else 1)
            elif y > 100 and (x // 6 + y // 6) % 5 == 0:
                c.put(x, y, "stone", 0)
        c.rect(32, 132, 52, 149, "stone", 1)  # the forge hearth
        c.rect(34, 138, 50, 149, "amber", 3)
        c.rect(38, 142, 46, 149, "gold", 3)
        c.rect(30, 126, 54, 131, "stone", 2)
        c.rect(30, 126, 54, 126, "stone", 4)
        mb.anvil(c, 58, 128)
        c.box(76, 134, 88, 148, ("post", 3), ("post", 1), ("post", 4))  # quench tub
        c.rect(78, 136, 86, 139, "water", 3)
        c.rect(78, 136, 86, 136, "water", 5)
        # the doors swung back flat against the stone either side, heavy timber with iron
        for lx0, lx1 in ((1, 24), (88, 111)):
            c.rect(lx0, 84, lx1, 149, "post", 3)
            for x in range(lx0, lx1 + 1, 5):
                c.rect(x, 84, x, 149, "post", 1)
            c.rect(lx0, 84, lx1, 85, "post", 4)
            c.rect(lx0, 148, lx1, 149, "post", 1)
            c.rect(lx0, 84, lx0, 149, "post", 1)
            c.rect(lx1, 84, lx1, 149, "post", 1)
            for yy in (94, 126):
                c.rect(lx0, yy, lx1, yy + 2, "stone", 1)
                c.rect(lx0, yy, lx1, yy, "stone", 3)
                for x in range(lx0 + 2, lx1, 5):
                    c.put(x, yy + 1, "stone", 4)
        c.rect(23, 100, 24, 104, "stone", 0)  # hinges
        c.rect(88, 100, 89, 104, "stone", 0)
    else:
        for x, y in inside:  # the closed leaves: heavy timber, iron straps, ring
            k = (x - (ACX - 28)) % 5
            c.put(x, y, "post", 1 if k == 4 else 4 if k == 0 else 3)
            if x in (ACX - 1, ACX):
                c.put(x, y, "post", 0)
        for yy in (ASPR - 22, ASPR - 2, ASPR + 22):
            for x in range(ACX - 28, ACX + 29):
                if _arch_in(x, yy, 28, 30):
                    c.put(x, yy, "stone", 1)
                    c.put(x, yy + 1, "stone", 3 if x % 4 else 4)
                    c.put(x, yy + 2, "stone", 0)
        for x, y in inside:
            if (x - ACX) % 9 == 4 and y % 6 == 3:
                c.put(x, y, "stone", 4)  # rivets
        c.ring(ACX - 6, 124, 3.5, "stone", 4)
        c.ring(ACX + 6, 124, 3.5, "stone", 4)
        c.rect(ACX - 7, 119, ACX - 5, 120, "stone", 2)
        c.rect(ACX + 5, 119, ACX + 7, 120, "stone", 2)
    # a lamp that stays lit, beside the arch (open) 
    if open_:
        mb.lantern(c, 126, 76)
    # the chimney mouth: bright when open, a faint glow when shut
    if open_:
        c.rect(118, 3, 130, 4, "amber", 1)
        c.rect(120, 4, 128, 4, "gold", 2)
    else:
        c.rect(120, 3, 128, 3, "amber", 0)
        c.rect(122, 3, 126, 3, "amber", 1)
    # put-out props while the counter serves
    if open_:
        mb.crate(c, 3, 134, 20, 15)  # an ore crate heaped
        for k in range(14):
            c.put(5 + (k * 5) % 15, 132 + (k * 3) % 4, "stone", 3 if k % 2 else 4)
            c.put(6 + (k * 7) % 13, 133 + k % 3, "gold", 2 if k % 4 == 0 else 3)
        c.rect(118, 118, 119, 149, "post", 2)  # sign board on a post
        c.box(108, 100, 132, 118, ("post", 3), ("post", 1), ("post", 4))
        c.rect(116, 104, 124, 106, "stone", 1)  # an anvil glyph
        c.rect(118, 107, 122, 108, "stone", 1)
        c.rect(117, 109, 123, 111, "stone", 1)
        c.rect(120, 94, 120, 100, "post", 1)
        c.rect(131, 130, 158, 133, "post", 4)  # a bench with tools and lamps for sale
        c.rect(131, 134, 158, 134, "post", 1)
        for lx in (134, 154):
            c.rect(lx, 135, lx + 1, 149, "post", 2)
        for k, lx in enumerate((135, 142, 149)):
            c.rect(lx, 121, lx + 4, 129, "stone", 1)  # lamps
            c.rect(lx + 1, 123, lx + 3, 127, "amber", 3)
            c.rect(lx + 2, 124, lx + 2, 126, "gold", 3)
            c.rect(lx + 1, 119, lx + 3, 120, "stone", 2)
        for tx in (136, 144, 152):  # tools laid in front
            c.rect(tx, 126, tx + 1, 129, "post", 2)
    c.outline()
    return c


# ---- Hermit: the crooked tower (7 by 7: canvas 112 by 200) ----------------------------------------
def tower():
    W, H = 144, 200
    t = C(W, H, 45)
    cx, base, top = 70, H - 1, 74
    ts = C(W, H, 46)
    ts.masonry(0, top, W - 1, base, ch=6)
    for y in range(top, base + 1):
        tt = (y - top) / (base - top)
        hw = int(22 + 8 * tt)
        for x in range(cx - hw, cx + hw + 1):
            s = int(px.STEP_OF[ts.a[y, x]]) if ts.a[y, x] else 3
            d = (x - (cx - hw)) / max(1, 2 * hw)
            s = min(4, s + 1) if d < 0.2 else max(1, s - 1) if d > 0.7 else s
            t.put(x, y, "stone", s)
    r = np.random.default_rng(8)
    for _ in range(260):  # moss, thick low down
        y = int(base - abs(r.normal(0, 40)))
        x = int(cx + r.normal(0, 22))
        if y >= top and t.ramp_at(x, y) == "stone":
            t.rect(x, y, x + int(r.integers(1, 4)), y + 1, "leaf", int(r.integers(2, 5)))
    eave, tip = top, 4  # the slate cone
    for y in range(tip, eave + 4):
        tt = (y - tip) / (eave + 3 - tip)
        hw = int(2 + 32 * tt ** 1.1)
        for x in range(cx - hw, cx + hw + 1):
            row, v = (y - tip) // 5, (y - tip) % 5
            u = (x + (3 if row % 2 else 0)) % 7
            s = 3
            if v == 4 or u == 0:
                s = 2
            elif v == 0:
                s = 4
            if x < cx - hw * 0.35:
                s = min(5, s + 1)
            t.put(x, y, "silver", s)
    for x in range(cx - 34, cx + 35):
        if t.ramp_at(x, eave + 3) == "silver":
            t.put(x, eave + 3, "silver", 1)
    c = C(W, H, 47)
    OX = 12

    jit = np.random.default_rng(12).integers(-2, 3, 40)

    def lean(y):
        cone = 0.14 * (top - y) if y < top else 0
        return int(round(0.17 * (base - y) + 4 * math.sin((base - y) * 0.05) + jit[(base - y) // 6] + cone)) - 8

    shift_rows(t, c, lean)
    mb.window_round(c, cx + lean(100), 100, r=6)
    mb.window_round(c, cx + lean(140) + 8, 140, r=3)
    arch_door(c, cx + lean(base), base, w=20, h=34)
    for k in range(9):
        c.disc(cx - 40 + k * 10, base - 1, 3, "stone", 2 if k % 2 else 3)
    for y in range(150, 160):  # the lean-to herb garden
        for x in range(OX, OX + 30):
            if x - OX + (y - 150) * 3 < 40:
                c.put(x, y, "post", 3 if (x + y) % 4 else 1)
    c.rect(OX + 2, 160, OX + 3, 199, "post", 2)
    c.rect(OX + 26, 156, OX + 27, 199, "post", 2)
    for k in range(6):  # drying bunches
        bx = OX + 5 + k * 4
        c.line(bx, 161, bx, 166, "post", 1)
        c.rect(bx - 1, 166, bx + 1, 172, "leaf" if k % 2 else "bloom", 3 if k % 2 else 1)
    c.rect(OX + 2, 190, OX + 30, 199, "soil", 2)
    for x in range(OX + 4, OX + 30, 4):
        c.rect(x, 186, x + 2, 190, "leaf", 3)
    for bx, col in ((OX + 34, "glass"), (OX + 40, "azure"), (OX + 46, "emerald")):  # bottles by the door
        c.rect(bx, 190, bx + 3, 199, col, 1)
        c.rect(bx + 1, 186, bx + 2, 189, col, 1)
    c.outline()
    return c


# ---- Dwarf: the mine mouth (5 by 4: canvas 80 by 80) -----------------------------------------------
def mine():
    c = C(80, 80, 48)
    for y in range(6, 72):  # the cliff, grass on its top as the approved cliff cave
        for x in range(80):
            top = 6 + int(abs(x - 40) * 0.15) + int(2 * math.sin(x * 0.5))
            if y >= top:
                c.put(x, y, "stone", 3 if (x + y * 2) % 9 else 2)
                if y - top < 3:
                    c.put(x, y, "grass", 4 if (x + y) % 2 else 3)
    r = np.random.default_rng(3)
    for _ in range(60):
        x, y = int(r.integers(0, 80)), int(r.integers(12, 70))
        if c.ramp_at(x, y) == "stone":
            c.rect(x, y, x + int(r.integers(2, 7)), y, "stone", int(r.choice([1, 4])))
    c.rect(0, 70, 79, 79, "dirt", 3)
    ac = C(80, 80, 1)  # dressed portal
    mb.ashlar(ac, 14, 26, 66, 71, ch=4, bw=9)
    for y in range(26, 72):
        for x in range(14, 67):
            if 28 <= x <= 52 and y >= 38:
                continue
            c.put(x, y, "stone", int(px.STEP_OF[ac.a[y, x]]))
    c.rect(12, 24, 68, 24, "stone", 0)
    c.rect(12, 25, 68, 26, "stone", 4)
    c.rect(12, 38, 68, 38, "stone", 1)
    for x in range(18, 64, 6):  # carved lintel marks
        c.rect(x, 30, x + 2, 34, "stone", 1)
        c.put(x + 1, 32, "stone", 4)
    c.rect(29, 39, 51, 71, "void", 0)
    c.rect(29, 39, 31, 71, "post", 2)
    c.rect(49, 39, 51, 71, "post", 2)
    c.rect(29, 39, 51, 42, "post", 3)
    c.rect(29, 39, 51, 39, "post", 4)
    c.rect(29, 39, 29, 71, "post", 3)
    c.line(30, 55, 38, 42, "post", 2)
    c.line(50, 55, 42, 42, "post", 2)
    mb.lantern(c, 62, 30)
    for x in range(34, 80):  # the rail to the cart stop
        c.put(x, 69, "stone", 4)
        c.put(x, 74, "stone", 4)
    for x in range(36, 80, 5):
        c.rect(x, 68, x + 1, 76, "post", 2)
    c.rect(75, 66, 79, 77, "post", 1)
    c.rect(75, 66, 79, 68, "post", 3)
    c.outline()
    return c


# ---- Dwarf: the quarry tent (5 by 4: canvas 80 by 80) ----------------------------------------------
def quarry():
    c = C(80, 80, 49)
    c.masonry(8, 52, 72, 79, ch=5)  # the low dry stone wall
    c.rect(8, 52, 72, 52, "stone", 4)
    c.rect(8, 52, 8, 79, "stone", 1)
    apex = 8
    for y in range(apex, 55):  # the oiled canvas ridge tent
        tt = (y - apex) / (54 - apex)
        hw = int(2 + 34 * tt)
        for x in range(40 - hw, 40 + hw + 1):
            s = 3 if x < 40 + hw * 0.2 else 2
            if (x - 40) % 11 == 0:
                s = 1
            if y == apex or abs(abs(x - 40) - hw) <= 1:
                s = 4 if x < 40 else 5
            c.put(x, y, "cream", {1: 1, 2: 2, 3: 3, 4: 4, 5: 1}[s])
            if (x * 7 + y * 13) % 29 == 0:
                c.put(x, y, "post", 4)
    c.line(40, apex, 4, 54, "post", 2)
    c.line(40, apex, 76, 54, "post", 1)
    c.rect(39, 2, 40, apex, "post", 3)
    for y in range(38, 80):  # the tent door, a slit at person height
        hw = max(2, int((y - 36) * 0.34)) if y < 54 else 8
        for x in range(40 - hw, 40 + hw + 1):
            c.put(x, y, "void", 0)
        c.put(40 - hw - 1, y, "post", 1)
        c.put(40 + hw + 1, y, "post", 1)
    for k in range(9):  # stone ringed fire
        a = k * math.pi * 2 / 9
        c.disc(66 + 6 * math.cos(a), 72 + 3 * math.sin(a), 1.8, "stone", 3 if k % 2 else 2)
    c.rect(64, 69, 68, 72, "amber", 3)
    c.rect(65, 66, 67, 70, "gold", 3)
    c.put(66, 64, "amber", 2)
    c.rect(11, 38, 12, 66, "post", 3)  # pick against the wall
    c.rect(7, 36, 17, 38, "stone", 1)
    c.rect(7, 36, 17, 36, "stone", 4)
    ac = C(80, 80, 3)  # stack of dressed blocks
    mb.ashlar(ac, 0, 0, 20, 14, ch=5, bw=10)
    for y in range(15):
        for x in range(21):
            c.put(2 + x, 64 + y, "stone", int(px.STEP_OF[ac.a[y, x]]))
    c.outline()
    return c


BUILDINGS = [
    ("Fisher's hut", "10x7", fisher),
    ("Forest farmstead", "9x5", farmstead),
    ("Beach elf house", "9x7", beach_elf),
    ("Forge hut, open", "10x7", lambda: forge(True)),
    ("Forge hut, shut", "10x7", lambda: forge(False)),
    ("Hermit's tower", "7x7", tower),
    ("Mine mouth", "5x4", mine),
    ("Quarry tent", "5x4", quarry),
]
APPROVED = [("smithy", "smithy"), ("healer", "healer"), ("library", "library"),
            ("burrow-gardener", "burrow"), ("barn", "barn")]


def with_people(img, human, brimmer, label=""):
    """The building, then a human and a Brimmer standing on the same ground line."""
    gap = 10
    out = Image.new("RGBA", (max(img.width + gap + 44, len(label) * 7 + 12), img.height), (0, 0, 0, 0))
    out.alpha_composite(img, (0, 0))
    x = img.width + gap
    out.alpha_composite(human, (x, img.height - 36))
    out.alpha_composite(brimmer, (x + 22, img.height - 36))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(REVIEW, exist_ok=True)
    human = figure("human-m", "hair-short")
    brimmer = figure("halfling-f", "hair-bob")
    imgs = []
    for name, fp, fn in BUILDINGS:
        img = mb.rgba(fn().a)
        img.save(os.path.join(OUT, name.lower().replace("'", "").replace(",", "").replace(" ", "-") + ".png"))
        if name.startswith("Forge"):  # review only: mark the map door tile (third tile from the left)
            img = img.copy()
            for x in range(FORGE_DOOR_X[0], FORGE_DOOR_X[1] + 1):
                img.putpixel((x, img.height - 1), (255, 0, 255, 255))
            for x in (FORGE_DOOR_X[0], FORGE_DOOR_X[1]):
                for y in range(img.height - 5, img.height):
                    img.putpixel((x, y), (255, 0, 255, 255))
        imgs.append((f"{name} {fp}", with_people(img, human, brimmer, f"{name} {fp}")))
    appr = []
    for i, (f, lab) in enumerate(APPROVED):
        img = mb.rgba(px.read_indexed(os.path.join(OBJ, f + ".png")))
        appr.append((("approved, for comparison: " if i == 0 else "approved: ") + lab,
                     with_people(img, human, brimmer)))
    layout = [appr[:3], appr[3:], imgs[0:2], imgs[2:3], imgs[3:5], imgs[5:8]]
    for scale in (1, 3):
        mb.sheet_set(scale, f"o1-other-set-{scale}x.png", layout, fs=10)
    print(f"O1 round 2: 7 buildings (forge open and shut = 8 pictures) in {OUT}; sheets o1-other-set-1x/3x.png in {REVIEW}")


if __name__ == "__main__":
    main()
