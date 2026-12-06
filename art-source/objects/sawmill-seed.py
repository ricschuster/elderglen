"""sawmill-seed: the Brimmer sawmill (note 126, SW1).

Writes objects/sawmill.png and objects/sawmill-winter.png (224 by 208). The drawing is the owner's
MB3 sawmill3() (scripts/art/mock_buildings.py), copied here and compacted to the 14 by 10 tile
lot (note 127: 41, 66, door tile (48, 75)): a long low turf burrow mound with two round windows
and a chimney, a shingle eave with bargeboard, a plank house end with a carved door surround and
porch, two open workshop bays (a saw blade and log piles on the left, a lumber stack on the
right), pierced beam trim, a hat peg and the wide hat bracket sign. The mock was 240 wide with
the house end at the far left (door x 36) and the millrace and waterwheel at 196 to 240. Here the
door is at x 120 (house 92 to 150), so the workshop is split to both sides of it: nothing is
scaled and no column was cut. The wheel and the race are left out: note 127 puts the wheel beside
the lot at x 56 to 58, so it is its own piece. The frame runs 12 to 204 (was 8 to 192), the mound
is centred on 108 with the mock's half width 94, windows at 38 and 178 (was 30 and 170), the
chimney at 108, the sign at 120 (was 100), the saw blade at 52 (was 116), the log piles at 20 to
68 (was 80 to 124), the lumber stack at 154 to 202 (was 124 to 188, 14 columns of boards
trimmed to fit between the house and the end post), the peg at x 86 (was 62).
Winter sibling: snow on the mound top, the chimney cap, the eaves, the sign, the lumber stack and
the log piles; no speckle.
Anchor: the door's foot step (120, 207); door tile (48, 75), lot x 41, y 66, 14 by 10 tiles.

The seed of the shape pass (SW1b). Run from art-source/:
    python3 objects/sawmill-seed.py
Once SW1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = True  # SW1b ran; the PNGs are the source now
NAMES = ("sawmill",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")


LEDGE = {"hair", "cloth", "azure", "sage", "linen", "gold", "roof", "post", "shingle", "siding"}


def sawmill():
    C, math = mb.C, mb.math
    c = C(224, 208, 35)
    mb.mound(c, 108, 94, 44, 74, 104, 150, footing=False)
    mb.window_round(c, 38, 118)
    mb.window_round(c, 178, 118)
    mb.chimney(c, 108, 22, 66, w=12)
    x0, x1 = 12, 204
    mb.shingles(c, x0 - 3, x1 + 3, 124, 138, "shingle", 4, 3, 2, scallop=8)
    c.rect(x0 - 3, 139, x1 + 3, 140, "post", 2)
    c.rect(x0 - 3, 139, x1 + 3, 139, "post", 4)
    mb.bargeboard(c, x0 - 3, x1 + 3, 141)
    c.rect(x0, 148, x1, 207, "wall", 0)
    for y in range(148, 208):
        for x in range(x0, x1 + 1):
            if (x * 3 + y) % 5 == 0:
                c.put(x, y, "soil", 0)
    # the house end in the middle: planks, a carved door surround and a timber porch
    hl, hr = 92, 150
    c.planks(hl, 148, hr, 207, "siding", 4, 5, 3, pitch=4)
    mb.door_round(c, 120, 206, ("amber", 3), ("amber", 4), ("amber", 1))
    for dy in range(176, 207, 4):  # carved dentils up the door surround
        c.rect(98, dy, 100, dy + 1, "post", 4)
        c.rect(140, dy, 142, dy + 1, "post", 4)
    c.rect(98, 170, 142, 172, "post", 2)
    for dx in range(98, 143, 3):
        c.put(dx, 173, "post", 1)
        c.put(dx, 174, "post", 3)
    mb.shingles(c, hl, hr + 4, 154, 164, "shingle", 4, 3, 2, scallop=8)
    c.rect(hl, 165, hr + 4, 166, "post", 2)
    mb.bargeboard(c, hl, hr + 4, 167)
    # two open workshop bays, left and right of the house
    for (bl, br, rl, rr) in ((x0, hl - 2, 20, 86), (hr + 2, x1, 156, 198)):
        for sy in (172, 178):
            c.rect(rl, sy, rr, sy + 6, "post", 2)
        c.rect(bl, 182, br, 188, "post", 2)
        c.rect(bl, 182, br, 182, "post", 4)
        c.rect(bl, 189, br, 192, "post", 1)
        c.rect(rl, 170, rr + 4, 181, "bark", 3)
        c.rect(rl, 170, rr + 4, 170, "bark", 5)
        c.rect(rr, 170, rr + 4, 181, "dirt", 3)
    c.disc(52, 170, 11, "stone", 3)
    c.ring(52, 170, 10, "stone", 4)
    c.disc(52, 170, 2, "stone", 1)
    for k in range(12):
        a = k * math.pi / 6
        c.put(round(52 + 11.5 * math.cos(a)), round(170 + 11.5 * math.sin(a)), "stone", 4)
    for px_ in (x0, 52, hl, hr, x1 - 5):
        mb.carved_post(c, px_, 148, 207)
    for (bl, br) in ((x0, hl - 1), (hr + 1, x1)):
        c.rect(bl, 148, br, 153, "post", 2)
        c.rect(bl, 148, br, 148, "post", 4)
        c.rect(bl, 153, br, 153, "post", 0)
    for k in range(6):  # pierced trim along the front beams
        c.rect(24 + k * 12, 150, 27 + k * 12, 151, "post", 4)
    for k in range(4):
        c.rect(158 + k * 12, 150, 161 + k * 12, 151, "post", 4)
    for row, n in enumerate((4, 5, 3)):
        for k in range(n):
            mb.logs_end(c, 24 + k * 8 + row * 4, 202 - row * 7, 4)
    c.rect(154, 190, 202, 205, "siding", 5)
    for y in range(190, 206, 3):
        c.rect(154, y, 202, y, "siding", 3)
    c.rect(154, 190, 202, 190, "siding", 7)
    c.rect(154, 205, 202, 205, "siding", 1)
    c.rect(154, 190, 154, 205, "siding", 1)
    c.rect(202, 190, 202, 205, "siding", 1)
    mb.hat_peg(c, 86, 190, 2)
    mb.bracket_sign(c, 120, 112, "wide", ("post", 3), ("post", 4), 14, ("cloth", 3))
    c.outline()
    return c.a.copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    top = {}
    for x in range(w):
        for y in range(h):
            if a[y, x] and px.RAMP_OF[a[y, x]] != "wool":
                top[x] = y
                break
    # the mound (and chimney cap): a cap from each column's top edge, thick on the crown
    for x in range(w):
        y0 = top.get(x)
        if y0 is None or y0 > 122:
            continue
        depth = int(round(2 + 5 * max(0.0, 1 - (y0 - 30) / 60)))
        depth += (x * 5) % 3 - 1
        if 100 <= x <= 117 and y0 < 44:
            depth = 3  # the chimney's cap
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) is None:
                break
            out[y, x] = S7 if d < depth else S5
        out[y0, x] = S7
    # ledges with open air above: the sign's hat, the hats on posts and pegs, the lumber stack
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    # the eaves: the top band of each shingle run
    for x in range(w):
        for y in range(1, h - 1):
            if ramp(x, y) == "shingle" and ramp(x, y - 1) != "shingle":
                out[y, x] = S7
                if ramp(x, y + 1) == "shingle":
                    out[y + 1, x] = S5
    # the log piles: a cap on each top row of log ends
    for y in range(160, h):
        for x in range(w):
            if ramp(x, y) == "bark" and ramp(x, y - 1) not in ("bark", "dirt") and y > 180 and x < 90:
                out[y, x] = S7
                if ramp(x, y + 1) == "bark":
                    out[y + 1, x] = S5
    return out


a = sawmill()
px.write_indexed(a, os.path.join(HERE, "sawmill.png"))
px.write_indexed(snow(a), os.path.join(HERE, "sawmill-winter.png"))
print("wrote sawmill and sawmill-winter", a.shape)
