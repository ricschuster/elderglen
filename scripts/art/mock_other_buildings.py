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
                c.put(x + dx - 1, y, "limewash", st + (1 if dx == 0 else 0))
            c.put(x + 2, y, "post", 1)
    c.rect(int(cx - 55), 128, int(cx + 55), 130, "limewash", 5)  # a driftwood sill
    c.rect(int(cx - 55), 131, int(cx + 55), 131, "post", 1)
    # the living crown over the ribs, as the healer's
    def crown(x, y):
        return ((x - cx) / 58.0) ** 2 + ((y - 62) / 54.0) ** 2 <= 1 and y <= 70
    for y in range(6, 71):
        for x in range(144):
            if crown(x, y):
                s_ = 4 if (x - cx) < -14 else 3 if (x - cx) < 26 else 2
                c.put(x, y, "meadow", s_)
    for k in range(-6, 7):  # ribs run up through the crown, pale and lit
        f = k / 6.5
        for t in np.linspace(0, math.pi / 2, 100):
            x = int(cx + 58 * f * math.sin(t))
            y = int(62 - 54 * math.cos(t))
            if crown(x, y) and (y + k) % 5:
                c.put(x, y, "limewash", 5)
    for _ in range(900):  # grass tufts and sandy blades
        x, y = int(r.integers(10, 134)), int(r.integers(6, 70))
        if crown(x, y):
            h = int(r.integers(3, 8))
            col = ("meadow", int(r.choice([5, 6]))) if r.random() < 0.7 else ("grain", int(r.choice([1, 2])))
            for j in range(h):
                c.put(x + int(j * 0.3 * (1 if x > cx else -1)), y - j, *col)
            if r.random() < 0.2:  # sea thrift
                c.put(x, y - h, "blossom", 1)
                c.put(x + 1, y - h, "blossom", 2)
                c.put(x, y - h - 1, "blossom", 0)
    for y in range(6, 71):
        for x in range(144):
            if crown(x, y) and not (crown(x - 1, y) and crown(x + 1, y) and crown(x, y - 1)):
                c.put(x, y, "meadow", 1)
    mb.window_round(c, 34, 96, r=5)
    mb.window_round(c, 110, 96, r=5)
    arch_door(c, 72, 130, w=22, h=34, body=("limewash", 5), hi=("limewash", 6), lo=("post", 3))
    for k in range(18):  # shells round the door
        t = math.pi * k / 17
        x, y = int(72 + 16 * math.cos(t)), int(96 - 20 * math.sin(t))
        c.put(x, y, "limewash", 6)
        c.put(x, y + 1, "blossom", 1 if k % 3 else 0)
    for sx in range(50, 96, 5):
        c.put(sx, 134, "limewash", 6)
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


# ---- Dwarf: the forge hut (10 by 7: canvas 160 by 150, the slope overhangs) -----------------------
def forge():
    c = C(160, 150, 44)
    for x in range(160):  # the slope behind
        top = 14 + int(abs(x - 60) * 0.3) + int(2 * math.sin(x * 0.2))
        for y in range(top, 70):
            s = 5 if (x + y) % 9 else 4
            if y - top < 2:
                s = 3
            c.put(x, y, "turf", s if y < 56 else 3)
    mb.stone_patches(c, 8, 24, 46, seed=4)
    mb.chimney(c, 100, 0, 62, w=24, smoke=False, cap_extra=2)
    c.rect(106, 3, 118, 4, "amber", 1)
    c.rect(108, 4, 116, 4, "gold", 2)
    c.masonry(4, 58, 155, 149, ch=6)  # squat rough walls
    for x in range(0, 160):
        c.put(x, 52, "stone", 4)
        c.put(x, 53, "stone", 3 if x % 14 else 1)
        c.put(x, 60, "stone", 0)
    for x in range(2, 158):
        for y in range(54, 60):
            c.put(x, y, "stone", 2 if (x // 9 + y) % 3 else 3)
    for px_ in (4, 150):
        c.rect(px_, 60, px_ + 5, 149, "stone", 2)
        c.rect(px_, 60, px_, 149, "stone", 4)
    c.rect(26, 84, 112, 149, "stone", 0)  # the open bay
    c.rect(28, 88, 110, 149, "void", 0)
    c.rect(22, 78, 116, 86, "post", 3)
    c.rect(22, 78, 116, 78, "post", 4)
    c.rect(22, 86, 116, 86, "post", 0)
    c.rect(22, 80, 25, 149, "post", 2)
    c.rect(113, 80, 116, 149, "post", 2)
    c.rect(22, 80, 22, 149, "post", 3)
    for y in range(120, 150):  # hearth glow
        for x in range(30, 108):
            d = abs(x - 56) / 26.0 + (149 - y) / 30.0
            if d < 0.6 or (d < 1.0 and (x + y) % 2 == 0):
                c.put(x, y, "amber", 2 if d < 0.4 else 1)
    c.rect(44, 136, 70, 149, "stone", 1)
    c.rect(46, 140, 68, 149, "amber", 3)
    c.rect(52, 144, 62, 149, "gold", 3)
    mb.anvil(c, 72, 130)
    c.box(94, 132, 110, 148, ("post", 3), ("post", 1), ("post", 4))  # quench tub
    c.rect(96, 134, 108, 138, "water", 3)
    c.rect(96, 134, 108, 134, "water", 5)
    mb.lantern(c, 126, 84)  # the lamp that stays lit
    c.box(122, 128, 144, 148, ("post", 2), ("post", 1), ("post", 3))  # ore bin
    for k in range(20):
        c.put(124 + (k * 7) % 19, 124 + (k * 3) % 5, "stone", 3 if k % 2 else 4)
        c.put(125 + (k * 5) % 17, 127 + k % 3, "gold", 2 if k % 5 == 0 else 3)
    c.rect(122, 128, 144, 128, "post", 4)
    for sx in range(0, 160, 7):
        for yy in range(62, 62 + int(abs(math.sin(sx)) * 12) + 4):
            if c.ramp_at(sx, yy) == "stone":
                c.put(sx, yy, "stone", 1)
    c.outline()
    return c


# ---- Hermit: the crooked tower (7 by 7: canvas 112 by 200) ----------------------------------------
def tower():
    W, H = 112, 200
    t = C(W, H, 45)
    cx, base, top = 54, H - 1, 74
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

    jit = np.random.default_rng(12).integers(-2, 3, 40)

    def lean(y):
        cone = 0.28 * (top - y) if y < top else 0
        return int(round(0.17 * (base - y) + 4 * math.sin((base - y) * 0.05) + jit[(base - y) // 6] + cone)) - 8

    shift_rows(t, c, lean)
    mb.window_round(c, cx + lean(100), 100, r=6)
    mb.window_round(c, cx + lean(140) + 8, 140, r=3)
    arch_door(c, cx + lean(base), base, w=20, h=34)
    for k in range(9):
        c.disc(cx - 40 + k * 10, base - 1, 3, "stone", 2 if k % 2 else 3)
    for y in range(150, 160):  # the lean-to herb garden
        for x in range(0, 30):
            if x + (y - 150) * 3 < 40:
                c.put(x, y, "post", 3 if (x + y) % 4 else 1)
    c.rect(2, 160, 3, 199, "post", 2)
    c.rect(26, 156, 27, 199, "post", 2)
    for k in range(6):  # drying bunches
        bx = 5 + k * 4
        c.line(bx, 161, bx, 166, "post", 1)
        c.rect(bx - 1, 166, bx + 1, 172, "leaf" if k % 2 else "bloom", 3 if k % 2 else 1)
    c.rect(2, 190, 30, 199, "soil", 2)
    for x in range(4, 30, 4):
        c.rect(x, 186, x + 2, 190, "leaf", 3)
    for bx, col in ((34, "glass"), (40, "azure"), (46, "emerald")):  # bottles by the door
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
                s = 4 if x < 40 else 1
            c.put(x, y, "limewash", s + 2)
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
    ("Forge hut", "10x7", forge),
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
        img.save(os.path.join(OUT, name.lower().replace("'", "").replace(" ", "-") + ".png"))
        imgs.append((f"{name} {fp}", with_people(img, human, brimmer, f"{name} {fp}")))
    appr = []
    for i, (f, lab) in enumerate(APPROVED):
        img = mb.rgba(px.read_indexed(os.path.join(OBJ, f + ".png")))
        appr.append((("approved, for comparison: " if i == 0 else "approved: ") + lab,
                     with_people(img, human, brimmer)))
    layout = [appr[:3], appr[3:], imgs[0:2], imgs[2:4], imgs[4:7]]
    for scale in (1, 3):
        mb.sheet_set(scale, f"o1-other-set-{scale}x.png", layout, fs=10)
    print(f"O1: 7 buildings in {OUT}; sheets o1-other-set-1x/3x.png in {REVIEW}")


if __name__ == "__main__":
    main()
