"""greenhouse-v2-seed: the greenhouse (note 137, F4a, rulings 3 and 8), an old kingdom glass house.

Writes objects/greenhouse-v2.png, greenhouse-v2-winter.png, greenhouse-v2-ruin.png and
greenhouse-v2-ruin-winter.png (96 by 112) and objects/greenhouse-v2-spec.json. The old
greenhouse.png and greenhouse-ruin.png stay as they are; the game switches over at F6.

Ruling 3: a glass house left from the kingdom's time, like the hall: a fieldstone base and iron
glazing bars. Ruling 8: gable end to the front. One big glass gable faces the viewer over an
iron tie beam; below it the front wall is six bays of 16 px (main posts on the tile lines, so the
centre post stands under the peak) under an arcade of round arched heads on the transom. The
door fills the 3rd bay (x 32 to 47, the 3rd tile) and its arch is the fan window: a double iron
line with spokes and a keystone. So the door is one bay of a regular arcade, a little left of
the peak's centre post, and reads as meant. A wheel window (oculus) sits on the centre line in
the gable. The glass roof runs back from the gable in the game's top-down oblique view: two
planes behind the barge edges, rafters parallel to the gable, purlins and the ridge going up the
picture, the back gable edge 32 rows above the front one. Light from the upper left: the left
plane lit, the right in shade.

Repaired: whole glass, sky sheen in the upper panes, plants in green behind the glass in the
lower panes (crop and sage ramps, which keep their colour in the winter palette: the house is
warm). Winter: snow on the base ledge, on the roof panes between the bars, on the tie beam, the
transom and the barge tops, the finial and the step.
Ruin (frame only, ruling 8, Stardew checked): no glass, no door leaves. The same frame drawn
with breaks: bars missing, a sagging tie beam end, a bent post, a broken barge and fan window, a
fallen rafter on the floor. Through the frame: the back base wall, the rubble floor (broken flags,
stones, earth), the side wall tops, the back frame; the ground shows through the rest
(transparent). Vines on the base and up the frame. Winter: the vines bare (stems only), snow on
the floor, the base tops and the frame's tops.

Footprint 6 by 4 tiles: the bottom 64 rows (48 to 111) are 96 wide; the house rises to row 0.
Anchor bottom centre (48, 111). Door bay x 32 to 47 (leaves x 33 to 46), rows 75 to 108, a
stone step rows 109 to 111. Numbers in objects/greenhouse-v2-spec.json.

The seed of the shape pass (F4b). Run from art-source/:
    python3 objects/greenhouse-v2-seed.py
Structure pass only: masses, ramps, materials, silhouette. Once F4b has run, set FROZEN = True.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = False
STEM = "greenhouse-v2"
I = px.INDEX_OF

for _s in (".png", "-winter.png", "-ruin.png", "-ruin-winter.png"):
    if FROZEN and os.path.exists(os.path.join(HERE, STEM + _s)) and "--force" not in sys.argv:
        sys.exit(f"{STEM}{_s} exists; it is the source now (use --force to reseed)")

W, H = 96, 112


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


# ---------------------------------------------------------------- geometry
GROUND = 111            # anchor row
FOOT0 = 48              # the footprint's first row
BASE0 = 99              # the front base's coping (rows 99 to 100), courses 101 to 111
EAVE0, EAVE1 = 59, 61   # the iron tie beam across the front at the eave
TRANS = 74              # the transom (door top row is TRANS + 1)
RAIL = 86               # the glazing rail in the plain bays
PEAK = 33               # the barge's top row at the centre post
D = 32                  # how far the roof runs back on screen
OCX, OCY, OCR = 47.5, 47, 6.5   # the gable's wheel window
POSTS = [(0, 1), (15, 16), (31, 32), (47, 48), (63, 64), (79, 80), (94, 95)]
BAYS = [(a[1] + 1, b[0] - 1) for a, b in zip(POSTS, POSTS[1:])]   # glass between posts
DOORBAY = 2             # the 3rd bay, x 33 to 46
DOOR0, DOOR1 = TRANS + 1, 108   # the door leaves' rows
STEP0 = 109             # the stone step rows 109 to 111
BACK0, BACK1 = 68, 79   # the back base wall, seen in the ruin through the frame


def ye(x):
    """The barge's top row at column x (the front gable's edge), symmetric about 47.5."""
    xx = x if x < 48 else 95 - x
    return int(round(EAVE0 - (EAVE0 - PEAK) * (xx + 0.5) / 48))


def yb(x):
    """The back gable's edge (the roof's back edge)."""
    return ye(x) - D


def arch(cx, r, x):
    """The arch line's row at column x for an arch of radius r springing from the transom."""
    d = x - cx
    if abs(d) > r:
        return None
    return TRANS - int(round(math.sqrt(max(0.0, r * r - d * d))))


# ---------------------------------------------------------------- the iron frame
def frame(img, ruin):
    """The iron frame on top of whatever is under it. Same geometry in both states; the ruin
    leaves out the broken pieces and bends a few. Returns the list of bar top pixels (for snow)."""
    tops = []

    def iron(x, y, s=0):
        if 0 <= x < W and 0 <= y < H:
            img[y, x] = c("silver", s)

    gone = set()
    if ruin:
        # broken pieces: (kind, key) pairs left out
        gone = {("rafter", (1, 1)), ("rafter", (2, 2)), ("rafter", (1, 3)), ("purlin", 79),
                ("barge", "r"), ("arch", 4), ("arch", 5), ("mullion", 3), ("rail", 4),
                ("rail", 1), ("spoke", 0), ("spoke", 3), ("spoke", 4), ("oculus", "r")}

    # roof: back edge, rafters (parallel to the barge), purlins, ridge
    for x in range(W):
        side = 0 if x < 48 else 1
        if not (ruin and side == 1 and 66 <= x <= 84):
            iron(x, yb(x), 1 if side == 0 else 0)
            iron(x, yb(x) + 1, 0)
            tops.append((x, yb(x)))
        for k in (1, 2, 3):
            if ("rafter", (side + 1, k)) in gone and (x % 48) > 12:
                continue
            y = ye(x) - 8 * k
            iron(x, y, 0)
            tops.append((x, y))
            if side == 0:
                iron(x, y - 1, 2) if img[y - 1, x] and px.RAMP_OF[img[y - 1, x]] != "silver" else None
    for x in (16, 31, 64, 79):
        if ("purlin", x) in gone:
            continue
        for y in range(yb(x) + 2, ye(x)):
            iron(x, y, 0)
    for y in range(yb(47), PEAK):          # the ridge: lit left, dark right
        iron(47, y, 2)
        iron(48, y, 0)
    # the side eaves and the corner posts, full height
    for y in range(yb(0), GROUND + 1):
        if y >= BASE0:
            break
        iron(0, y, 2)
        iron(1, y, 0)
        iron(94, y, 1)
        iron(95, y, 0)

    # the front barge: 2 px, lit top on the left half
    for x in range(W):
        if ("barge", "r") in gone and 70 <= x <= 79:
            continue
        y = ye(x)
        iron(x, y, (2 if ruin else 3) if x < 48 else 1)
        iron(x, y + 1, 0)
        if not ruin:
            iron(x, y + 2, 1)                # a heavier edge against the glass
        tops.append((x, y))
    if ruin:                                # the broken barge's end hangs down a little
        for (x, y) in ((80, ye(80) + 2), (81, ye(81) + 2), (69, ye(69) + 2)):
            iron(x, y, 0)
    # the finial at the peak
    for y in range(PEAK - 5, PEAK):
        iron(47, y, 2)
        iron(48, y, 0)
    for (x, y, s) in ((46, PEAK - 4, 1), (49, PEAK - 4, 0), (47, PEAK - 6, 3), (48, PEAK - 6, 1),
                      (46, PEAK - 3, 0), (49, PEAK - 3, 0)):
        iron(x, y, s)
    tops.append((47, PEAK - 6))
    tops.append((48, PEAK - 6))

    # the tie beam at the eave (the ruin's right end sags)
    for x in range(W):
        sag = 0
        if ruin and 66 <= x <= 86:
            sag = int(round(3 * math.sin(math.pi * (x - 66) / 20)))
        iron(x, EAVE0 + sag, 3 if x < 48 else 2)
        iron(x, EAVE0 + 1 + sag, 1)
        iron(x, EAVE1 + sag, 0)
        tops.append((x, EAVE0 + sag))
    # rivets on the tie beam
    for x in range(6, W - 4, 8):
        iron(x, EAVE0 + 1, 2)

    # the gable: posts up to the barge, the wheel window
    for (a, b) in POSTS[1:-1]:
        for y in range(ye(a) + 2, EAVE0):
            if (a, b) == (47, 48) and abs(y - OCY) <= OCR + 0.5:
                continue
            iron(a, y, 2 if a < 48 else 1)
            iron(b, y, 0)
    for t in range(64):
        ang = 2 * math.pi * t / 64
        x, y = OCX + OCR * math.cos(ang), OCY - OCR * math.sin(ang)
        if ("oculus", "r") in gone and -0.9 < math.sin(ang) < 0.2 and math.cos(ang) > 0:
            continue
        iron(int(round(x)), int(round(y)), 2 if math.cos(ang) < -0.2 and math.sin(ang) > -0.3 else 0)
    for t in range(8):                      # spokes and hub
        ang = math.pi * t / 4
        if ruin and t in (1, 6):
            continue
        for r in range(2, 6):
            iron(int(round(OCX + r * math.cos(ang))), int(round(OCY - r * math.sin(ang))), 0)
    for (x, y) in ((47, 47), (48, 47), (47, 46), (48, 46)):
        iron(x, y, 1 if x == 47 else 0)

    # the front wall: posts, transom, rails, mullions, arches
    for i, (a, b) in enumerate(POSTS):
        for y in range(EAVE1 + 1, BASE0):
            bend = 0
            if ruin and (a, b) == (79, 80) and y < 84:
                bend = -int((84 - y) / 7)        # the bent post leans left at the top
            iron(a + bend, y, 2 if a < 90 else 1)
            iron(b + bend, y, 0)
    for x in range(W):
        bay = next((i for i, (a, b) in enumerate(BAYS) if a <= x <= b), None)
        if bay is None:
            continue
        if not (ruin and 66 <= x <= 72):    # the ruin's transom is snapped in the 5th bay
            iron(x, TRANS, 0)
            tops.append((x, TRANS))
        if bay != DOORBAY and ("rail", bay) not in gone:
            iron(x, RAIL, 0)
            tops.append((x, RAIL))
    if ruin:                                # the snapped transom end hangs down
        for (x, y) in ((65, 75), (65, 76), (66, 77), (73, 75), (73, 76)):
            iron(x, y, 0)
    for i, (a, b) in enumerate(BAYS):
        if i == DOORBAY:
            continue
        mx = (a + b) // 2
        y0 = TRANS + 1
        if ("mullion", i) in gone:
            y0 = 92                          # a stub left at the foot
        for y in range(y0, BASE0):
            iron(mx, y, 0)
    for i, (a, b) in enumerate(BAYS):
        cx = (a + b) / 2
        if ("arch", i) in gone:
            continue
        for x in range(a, b + 1):
            y = arch(cx, 7, x)
            if y is not None:
                iron(x, y, 1 if x < cx else 0)
                if i == DOORBAY:
                    iron(x, y - 1, 2 if x < cx else 1)       # the fan window: a double line
                    tops.append((x, y - 1))
                else:
                    tops.append((x, y))
        if i == DOORBAY:                    # spokes and keystone
            for k, ang in enumerate((150, 120, 90, 60, 30)):
                if ("spoke", k) in gone:
                    continue
                for r in range(2, 7):
                    x = cx + r * math.cos(math.radians(ang))
                    y = TRANS - r * math.sin(math.radians(ang))
                    iron(int(round(x)), int(round(y)), 0)
            for (x, y, s) in ((39, TRANS - 9, 3), (40, TRANS - 9, 2), (39, TRANS - 8, 2),
                              (40, TRANS - 8, 1), (39, TRANS - 1, 1), (40, TRANS - 1, 0)):
                iron(x, y, s)
            tops.append((39, TRANS - 9))
            tops.append((40, TRANS - 9))
    return tops


# ---------------------------------------------------------------- the stone base
# stone widths per course, hand set (left to right); a 0 is a narrow end stone
COURSES = [
    (BASE0 + 2, 4, [7, 9, 6, 8, 5, 9, 7, 10, 6, 8, 7, 9, 6]),
    (BASE0 + 6, 4, [4, 8, 10, 7, 9, 6, 8, 7, 9, 10, 5, 8, 6]),
    (BASE0 + 10, 3, [9, 6, 8, 10, 7, 8, 9, 6, 10, 7, 8, 9]),
]


def stones(img, x0, x1, y0, rows, widths, shade, lower=0):
    """A course of fieldstones from x0 to x1 (mortar stone 1, lit top left)."""
    x, k = x0, 0
    while x <= x1:
        w = widths[k % len(widths)]
        k += 1
        xe = min(x1, x + w - 1)
        for yy in range(y0 + lower, y0 + rows):
            for xx in range(x, xe + 1):
                s = 3 if shade == 0 else 2
                if yy == y0 + lower and xx < xe:
                    s += 1
                if xx == xe or yy == y0 + rows - 1:
                    s = 1                    # mortar
                elif xx == xe - 1 or yy == y0 + rows - 2:
                    s = min(s, 2)
                if (xx * 5 + yy * 3 + k) % 11 == 0 and s == 3:
                    s = 2                    # a pit in the face
                img[yy, xx] = c("stone", s)
        x = xe + 1


def base(img, x0=0, x1=W - 1, top=BASE0, breaks=()):
    """The front base: a coping (lit top, a shadow line under the lip) and three courses."""
    for x in range(x0, x1 + 1):
        if x0 == 0 and 33 <= x <= 46:
            continue                         # the doorway
        img[top, x] = c("stone", 4 if x < 86 else 3)
        img[top + 1, x] = c("stone", 3 if x < 86 else 2)
        if x % 11 == 0:
            img[top + 1, x] = c("stone", 1)
    for (y0, rows, widths) in COURSES:
        for (a, b) in ((x0, 32), (47, x1)):
            stones(img, a, b, y0, rows, widths[(a // 16):] + widths[:(a // 16)], 1 if a > 80 else 0)
    for x in range(x0, x1 + 1):          # the right end's shade
        if x >= 90:
            for y in range(top, GROUND + 1):
                if img[y, x]:
                    img[y, x] = c("stone", max(1, px.STEP_OF[img[y, x]] - 1))
    for (bx0, bx1, depth) in breaks:      # broken places: the top stones gone, rubble below
        for x in range(bx0, bx1 + 1):
            dd = depth - (1 if x in (bx0, bx1) else 0)
            for y in range(top, top + dd):
                # the floor behind shows through the gap
                img[y, x] = c("soil", 3) if (x + y) % 5 == 0 else c("stone", 2)
            img[top + dd, x] = c("stone", 3)
            img[top + dd + 1, x] = c("stone", 2)


def step(img):
    for x in range(31, 49):
        img[STEP0, x] = c("stone", 4)
        img[STEP0 + 1, x] = c("stone", 3)
        img[STEP0 + 2, x] = c("stone", 2 if x < 47 else 1)
    img[STEP0 + 1, 39] = c("stone", 1)
    img[STEP0 + 2, 39] = c("stone", 1)


# ---------------------------------------------------------------- the repaired house
# plants inside, seen through the front glass: (centre x, top row, half width, kind)
PLANTS = [
    (5, 82, 4, "bush"), (11, 77, 3, "cane"), (20, 84, 5, "bush"), (27, 80, 3, "cane"),
    (37, 88, 6, "bush"), (54, 72, 8, "tree"), (66, 83, 4, "bush"), (73, 78, 3, "cane"),
    (84, 75, 6, "tree"), (91, 84, 3, "bush"),
]
SHEEN = [(4, 72, 6), (19, 97, 9), (22, 80, 5), (52, 96, 10), (68, 76, 6), (83, 97, 7),
         (6, 57, 7), (24, 56, 8), (60, 50, 6), (30, 46, 4)]


def glass_front(img):
    """The glass of the front wall and gable: sky sheen above, the dim inside, plants below."""
    for x in range(2, 94):
        for y in range(ye(x) + 2, BASE0):
            if y >= DOOR0 and 33 <= x <= 46:
                continue
            s = 3 if y < 70 else 2
            img[y, x] = c("shoal", s if x < 60 else s - (1 if y > 66 else 0))
    for x in range(2, 94):                  # the arch heads read a little lighter
        for i, (a, b) in enumerate(BAYS):
            if a <= x <= b:
                cx = (a + b) / 2
                y = arch(cx, 7, x)
                if y is not None:
                    for yy in range(y, TRANS):
                        img[yy, x] = c("glass", 3 if i == DOORBAY else 2)
    for (x0, y0, n) in SHEEN:               # sheen streaks, up to the right
        for k in range(n):
            x, y = x0 + k, y0 - k
            if 2 <= x < 94 and ye(x) + 2 <= y < BASE0 and px.RAMP_OF[img[y, x]] in ("shoal", "glass"):
                img[y, x] = c("glass", 3)
                if px.RAMP_OF[img[y, min(93, x + 1)]] == "shoal":
                    img[y, min(93, x + 1)] = c("glass", 2)
    # plants: a bench shadow and leaves in crop and sage
    for (cx, top, hw, kind) in PLANTS:
        for x in range(cx - hw - 1, cx + hw + 2):
            if not 2 <= x < 94 or 33 <= x <= 46:
                continue
            d = abs(x - cx) / (hw + 1)
            if kind == "tree":
                yt = top + int(round(6 * d * d))
            elif kind == "cane":
                yt = top + int(round(10 * d))
            else:
                yt = top + int(round(5 * d * d))
            for y in range(yt, BASE0):
                s = 3 if y < yt + 2 else 2
                if x > cx + hw // 2:
                    s -= 1
                if y > 94:
                    s = 1
                img[y, x] = c("crop", s)
            if (x + top) % 3 == 0 and yt + 1 < BASE0:
                img[yt + 1, x] = c("crop", 4)
        if kind == "tree":                  # a citrus: fruit dots
            for (dx, dy) in ((-3, 4), (2, 3), (4, 7), (-1, 8)):
                x = cx + dx
                if 2 <= x < 94 and not 33 <= x <= 46:
                    img[top + dy, x] = c("bloom", 1)
        if kind == "cane":                  # a bean cane: a flower or two
            img[top + 3, cx] = c("fruit", 3)
    for x in range(2, 94):                  # the bench edge
        if 33 <= x <= 46:
            continue
        img[96, x] = c("sage", 1)
        img[97, x] = c("sage", 0)
        img[98, x] = c("sage", 1)


def glass_roof(img):
    """The roof planes: the left lit, the right in shade; a sheen near the ridge."""
    for x in range(2, 94):
        for y in range(yb(x) + 2, ye(x)):
            if x < 48:
                depth = (ye(x) - y) / D
                s = 3 if depth > 0.55 else 2
                img[y, x] = c("glass", s)
            else:
                depth = (ye(x) - y) / D
                img[y, x] = c("shoal", 2 if depth > 0.4 else 1)
    for (x0, y0, n) in ((6, 40, 5), (22, 30, 6), (35, 20, 5), (12, 48, 3)):
        for k in range(n):
            x, y = x0 + k, y0 + k
            if yb(x) + 2 <= y < ye(x) and img[y, x] == c("glass", 2):
                img[y, x] = c("glass", 3)
    for (x0, y0, n) in ((55, 24, 4), (70, 36, 5), (84, 44, 3)):
        for k in range(n):
            x, y = x0 + k, y0 - k
            if yb(x) + 2 <= y < ye(x) and px.RAMP_OF[img[y, x]] == "shoal":
                img[y, x] = c("shoal", 3)


def door(img):
    """A pair of glazed iron leaves with a kick panel and brass handles."""
    for y in range(DOOR0, DOOR1 + 1):
        for x in range(33, 47):
            img[y, x] = c("glass", 2 if y < 96 else 1)
    for (x0, x1) in ((33, 39), (40, 46)):
        for y in range(DOOR0, DOOR1 + 1):
            img[y, x0] = c("silver", 2 if x0 == 33 else 1)
            img[y, x1] = c("silver", 0)
        for x in range(x0, x1 + 1):
            img[DOOR0, x] = c("silver", 1)
            img[95, x] = c("silver", 0)
            for y in range(98, DOOR1 + 1):
                img[y, x] = c("silver", 1)
            img[97, x] = c("silver", 0)
            img[98, x] = c("silver", 2)
            img[DOOR1, x] = c("silver", 0)
        for y in range(DOOR0 + 1, 95):         # a glazing bar down each leaf
            img[y, x0 + 3] = c("silver", 0)
    for (x0, y0, n) in ((34, 88, 5), (41, 84, 5)):
        for k in range(n):
            if img[y0 - k, x0 + k] == c("glass", 2):
                img[y0 - k, x0 + k] = c("glass", 3)
    for y in (100, 103, 106):                 # rivets on the kick panels
        img[y, 35] = img[y, 38] = img[y, 41] = img[y, 44] = c("silver", 3)
    img[92, 38] = c("gold", 3)
    img[92, 41] = c("gold", 2)
    img[93, 38] = c("gold", 1)
    img[93, 41] = c("gold", 1)


def repaired():
    img = np.zeros((H, W), np.uint8)
    glass_roof(img)
    glass_front(img)
    door(img)
    frame(img, False)
    base(img)
    step(img)
    return img


# ---------------------------------------------------------------- the ruin
# vines: (start x, start y, list of (dx, dy) steps) climbing or hanging; leaves along them
VINES = [
    (2, 98, [(0, -1)] * 10 + [(1, -1), (0, -1), (0, -1), (1, -1)] * 4 + [(0, -1)] * 12
     + [(1, 0)] * 6 + [(1, 1), (1, 0), (1, 0)] * 3),
    (14, 98, [(1, -1), (0, -1), (0, -1)] * 5),
    (62, 98, [(0, -1), (1, -1), (0, -1)] * 7 + [(0, -1)] * 10),
    (64, EAVE1 + 1, [(1, 1), (0, 1), (0, 1), (1, 1)] * 3),
    (88, 98, [(0, -1), (-1, -1), (0, -1)] * 4),
    (20, EAVE1 + 1, [(0, 1), (0, 1), (1, 1)] * 3),
    (8, BACK0, [(1, -1), (0, -1), (1, 0)] * 3),
    (74, BACK0, [(-1, -1), (0, -1), (0, -1)] * 4),
]
# rubble lumps on the floor: (x, y, w, h)
RUBBLE = [(6, 92, 5, 3), (14, 85, 4, 2), (24, 95, 6, 3), (50, 90, 4, 2), (58, 96, 7, 3),
          (70, 84, 5, 2), (83, 93, 6, 3), (40, 82, 3, 2), (30, 88, 3, 2), (77, 97, 4, 2)]
FLAGS = [(4, 84, 8, 4), (18, 90, 9, 4), (44, 92, 8, 4), (62, 86, 7, 4), (80, 86, 9, 4),
         (32, 82, 7, 3), (50, 83, 6, 3)]


def floor(img):
    """The rubble floor between the back base and the front base, and in the doorway."""
    for x in range(2, 94):
        for y in range(BACK1 + 1, GROUND + 1):
            if y >= BASE0 and not 33 <= x <= 46:
                continue
            # old stone floor gone grey and dusty, earth showing in patches
            patch = (x // 6 + y // 4) % 5 == 0 or (x * 7 + y * 3) % 23 == 0
            if y <= BACK1 + 2:
                img[y, x] = c("stone", 1)     # the back wall's shadow on the floor
            elif patch:
                img[y, x] = c("soil", 3 if (x + y) % 4 else 2)
            else:
                img[y, x] = c("stone", 2 if (x * 5 + y * 7) % 13 else 1)
    for (x0, y0, w, h) in FLAGS:              # broken flags, cracked
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if (x == x0 + w - 1 and y == y0) or (x == x0 and y == y0 + h - 1):
                    continue                  # chipped corners
                img[y, x] = c("stone", 4 if y == y0 else 3)
            img[y, x0 + w - 1] = c("stone", 2) if img[y, x0 + w - 1] else 0
        img[y0 + 1, x0 + w // 2] = c("stone", 1)
        img[y0 + 2, x0 + w // 2 + 1] = c("stone", 1)
    for (x0, y0, w, h) in RUBBLE:             # stone lumps, lit tops
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                edge = x in (x0, x0 + w - 1) and y == y0
                if edge:
                    continue
                s = 4 if y == y0 else (3 if x < x0 + w - 1 else 2)
                img[y, x] = c("stone", s)
        for x in range(x0, x0 + w):
            if y0 + h <= GROUND:
                img[y0 + h, x] = c("soil", 1)
    for (x, y) in ((9, 88), (36, 93), (55, 88), (88, 90), (27, 84), (68, 94), (40, 104), (36, 99)):
        img[y, x] = c("leaf", 3)               # weeds
        img[y - 1, x] = c("leaf", 4)
        img[y, x + 1] = c("leaf", 2)
    # the fallen rafter across the floor
    for k in range(22):
        x, y = 54 + k, 97 - int(k * 0.45)
        img[y, x] = c("silver", 0)
        img[y - 1, x] = c("silver", 2)


def back_wall(img):
    """The back base wall and the side walls' tops, and the back frame's posts."""
    stones(img, 0, 95, BACK0 + 2, 5, [8, 6, 9, 7, 10, 5, 8], 1)
    stones(img, 0, 95, BACK0 + 7, 5, [5, 9, 7, 8, 6, 10, 7], 1)
    for x in range(W):
        img[BACK0, x] = c("stone", 3)
        img[BACK0 + 1, x] = c("stone", 2)
    for (bx0, bx1) in ((20, 28),):           # a gap in the back wall
        for x in range(bx0, bx1 + 1):
            for y in range(BACK0, BACK0 + 4 + (1 if bx0 < x < bx1 else 0)):
                img[y, x] = 0
            img[BACK0 + 5, x] = c("stone", 3)
    for y in range(BACK0, BASE0):            # the side walls' tops, running back
        for (x, s) in ((0, 4), (1, 3), (2, 2), (93, 2), (94, 3), (95, 2)):
            img[y, x] = c("stone", s)
    # the back frame: tie beam and posts (shaded), seen through the front frame
    for x in range(2, 94):
        if not 40 <= x <= 52:
            img[EAVE0 - D, x] = c("silver", 1)
            img[EAVE0 - D + 1, x] = c("silver", 0)
    for (a, b) in POSTS[1:-1]:
        for y in range(EAVE0 - D + 2, BACK0):
            if (a, b) == (31, 32) and y < 45:
                continue                      # a back post broken off
            img[y, a] = c("silver", 1)
            img[y, b] = c("silver", 0)


def vines(img, winter):
    for (x, y, steps) in VINES:
        path = [(x, y)]
        for (dx, dy) in steps:
            x, y = x + dx, y + dy
            path.append((x, y))
        for k, (x, y) in enumerate(path):
            if not (0 <= x < W and 0 <= y < H):
                continue
            img[y, x] = c("timber", 2 if k % 4 else 1) if winter else c("leaf", 1)
            if winter:
                if k % 6 == 3 and x + 1 < W and img[y, x + 1] == 0:
                    img[y, x + 1] = c("timber", 1)    # a bare twig
                continue
            if k % 3 == 0:                     # a leaf clump either side
                for (dx, dy, s) in ((-1, 0, 3), (1, 0, 2), (-1, -1, 4), (0, -1, 3), (1, 1, 2)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H:
                        img[yy, xx] = c("leaf", s)


def ruin(winter):
    img = np.zeros((H, W), np.uint8)
    back_wall(img)
    floor(img)
    frame(img, True)
    base(img, breaks=((8, 13, 2), (66, 77, 4), (88, 92, 1)))
    for (x0, y0, w) in ((64, BASE0 + 4, 3), (78, BASE0 + 3, 2), (6, BASE0 + 1, 2)):
        for x in range(x0, x0 + w):            # fallen stones on the broken places
            img[y0, x] = c("stone", 4)
    step(img)
    vines(img, winter)
    return img


# ---------------------------------------------------------------- winter
def snow_repaired(a):
    out = a.copy()
    # the roof panes: snow between the bars (lit left, shade right), glass shows at the eave edge
    for x in range(2, 94):
        for y in range(yb(x) + 2, ye(x)):
            if px.RAMP_OF[a[y, x]] == "silver":
                continue
            if (ye(x) - y) % 8 == 1 and (x * 3) % 7 < 4:
                continue                       # a melt line above each rafter
            out[y, x] = c("lawn", 7 if x < 48 else 2)
            if x >= 48 and (ye(x) - y) % 8 in (6, 7):
                out[y, x] = c("lawn", 1)     # the shade under each bar on the right plane
    # bar tops: the barge, the tie beam, the transom, the fan's crown, the finial, the ledge, step
    for x in range(W):
        out[ye(x), x] = c("lawn", 7 if x < 48 else 6)
        out[EAVE0, x] = c("lawn", 7 if x < 86 else 5)
        out[BASE0, x] = c("lawn", 7 if x < 86 else 5) if a[BASE0, x] else 0
        if a[TRANS, x] and px.RAMP_OF[a[TRANS, x]] == "silver" and x % 7 != 3:
            out[TRANS - 1, x] = c("lawn", 6)
    # snow banked against the glass on the ledge, in runs (hand set)
    for (x0, x1) in ((2, 9), (12, 22), (25, 31), (48, 55), (58, 70), (74, 84), (87, 93)):
        for x in range(x0, x1 + 1):
            out[BASE0 - 1, x] = c("lawn", 6 if x < 86 else 3)
    for (x, y) in ((47, PEAK - 6), (48, PEAK - 6), (47, PEAK - 7)):
        out[y, x] = c("lawn", 7)
    for x in range(31, 49):
        out[STEP0, x] = c("lawn", 7 if x < 46 else 5)
    return out


def snow_ruin(a, tops):
    out = a.copy()
    # snow on the floor, the rubble and flags poking through
    for x in range(2, 94):
        for y in range(BACK1 + 1, GROUND + 1):
            if y >= BASE0 and not 33 <= x <= 46 and not px.RAMP_OF[a[y, x] or 1] == "soil":
                continue                       # the front base is not floor
            r = px.RAMP_OF[a[y, x]] if a[y, x] else None
            s = px.STEP_OF[a[y, x]] if a[y, x] else 0
            up = px.RAMP_OF[a[y - 1, x]] if a[y - 1, x] else None
            if r == "soil" or (r == "stone" and s <= 2 and y > BACK1 + 2):
                # snow lies in drifts; the lumps and flags stand out of it
                drift = (x // 5 + y // 3) % 4 != 0
                if drift or r == "soil":
                    out[y, x] = c("lawn", 6 if (x + 2 * y) % 11 == 0 else 7)
            elif r == "stone" and s == 4 and y < BASE0:
                out[y, x] = c("lawn", 7)       # the tops of lumps and flags
            elif r == "stone" and y <= BACK1 + 2:
                out[y, x] = c("lawn", 5)       # in the back wall's shadow
            elif r == "leaf":
                out[y, x] = c("lawn", 6)
    # the base tops: front coping, back coping, side tops
    for x in range(W):
        for y in (BASE0, BACK0):
            if out[y, x] and px.RAMP_OF[out[y, x]] == "stone":
                out[y, x] = c("lawn", 7 if x < 86 else 5)
    for y in range(BACK0, BASE0):
        for x in (0, 1, 94):
            out[y, x] = c("lawn", 7 if x < 2 else 5)
    # the frame's tops: a snow pixel on top of each bar where it lies open
    for (x, y) in tops:
        if y - 1 >= 0 and px.RAMP_OF[a[y, x]] == "silver":
            above = a[y - 1, x]
            if above == 0 or px.RAMP_OF[above] in ("soil", "stone", "leaf"):
                out[y - 1, x] = c("lawn", 7 if x < 48 else 6)
            elif px.RAMP_OF[above] == "silver" and px.STEP_OF[above] >= 2:
                out[y - 1, x] = c("lawn", 7)
    for x in range(31, 49):
        out[STEP0, x] = c("lawn", 7 if x < 46 else 5)
    return out


rep = repaired()
tops = frame(np.zeros((H, W), np.uint8), True)
r_sum, r_win = ruin(False), ruin(True)
for name, im in ((".png", rep), ("-winter.png", snow_repaired(rep)),
                 ("-ruin.png", r_sum), ("-ruin-winter.png", snow_ruin(r_win, tops))):
    px.write_indexed(im, os.path.join(HERE, STEM + name))
spec = {
    "comment": "Greenhouse (note 137, F4a, rulings 3 and 8), objects/greenhouse-v2.png, -winter, "
    "-ruin and -ruin-winter (the ruin is the frame only). An old kingdom glass house, gable end to "
    "the front: a fieldstone base, iron glazing bars, a glass roof running back. All numbers in the "
    "picture's pixels. The bottom 64 rows (48 to 111) are the 6 by 4 tile footprint, 96 wide; the "
    "house rises to row 0. Anchor bottom centre. No overhang past the footprint's width. The door "
    "is the 3rd tile of the front row (doorTile, x 32 to 47): the leaves x 33 to 46, rows 75 to "
    "108 (doorRowTop 75), a stone step rows 109 to 111. In the ruin the doorway is open, the "
    "frame the same geometry.",
    "width": W,
    "height": H,
    "anchor": {"x": W // 2, "y": GROUND},
    "solid": {"x": 0, "y": FOOT0, "w": W, "h": GROUND - FOOT0 + 1},
    "footprint": {"w": 6, "h": 4},
    "footprintRows": {"first": FOOT0, "last": GROUND},
    "doorTile": {"x": 2, "y": 3},
    "doorX": {"first": 32, "last": 47},
    "door": {"x": 33, "y": DOOR0, "w": 14, "h": DOOR1 - DOOR0 + 1},
    "doorRows": {"first": DOOR0, "last": GROUND},
    "doorRowTop": DOOR0,
    "step": {"x": 31, "y": STEP0, "w": 18, "h": GROUND - STEP0 + 1},
    "fanWindow": {"cx": 39.5, "springRow": TRANS, "radius": 7},
    "peak": {"x": 47.5, "row": PEAK},
}
with open(os.path.join(HERE, STEM + "-spec.json"), "w") as f:
    json.dump(spec, f, indent=2)
print("wrote", STEM, "summer, winter, ruin, ruin-winter and spec", rep.shape)
