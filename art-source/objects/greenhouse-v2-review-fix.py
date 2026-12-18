#!/usr/bin/env python3
"""greenhouse-v2-review-fix: the F4r review fixes on the greenhouse (note 137, rulings 3 and 8).

Reads the four F4b pictures at commit 1f34c45a with `git show` (so a rerun never applies the fixes
twice; no file in build/ is needed) and writes objects/greenhouse-v2.png, -winter, -ruin and
-ruin-winter and the spec's fanWindow. Size 96 by 112, anchor (48, 111), footprint, door bay,
door rows, step rows, frame geometry and palette unchanged.

  1. The fanlight: only its upper panes were bright and a middle ring, five bars and a double
     rim filled the rest, so at 1x it read as a broken half arch. Redrawn from a hand string:
     a light iron rim with a dark line inside, six clear panes, five bars, a solid hub, glass
     down to the transom; the crown a row lower (63), so the tie beam no longer sits on it.
     The same shape in the ruin, with its breaks.
  2. The ruin's winter floor was a flat white sheet: the back wall's shadow, hand placed drifts,
     stones with snow caps and bare faces, a few places where earth shows, shade behind the base.
  3. The front glass: a flat dark strip over a band of sky read as a landscape, not a glass
     house. The upper lights are sky with the back plants' crowns rising into them, the band
     under the transom is the dim inside; the gable is calm sky.
  4. Depth: the front barge throws a shade on the gable glass, the roof's thin bars a step
     lighter; in the ruin the back frame is thinned to 1 px, so the front gable stands forward.
  5. The ruin's summer floor: evenly scattered bright stones made noise. One heap under the back
     wall's gap, a sunken flag, the sash, two small groups; tops a step down, fewer weeds.
  6. The door's kick panels: a step down, a thin bead, so they read as iron, not a blue box.
  7. See-through pixels by the step, at two gable posts and in the ruin's snapped transom
     filled; a loose rafter bit in the air gone; the ferns redrawn (still busy, left to the hand
     round); the gaps by rule in the ruin's bar snow closed.
  Winter takes every summer change where the F4b winter matched its summer.

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/greenhouse-v2-review-fix.py
"""
import io
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "1f34c45a"            # the F4b pictures
STEM = "greenhouse-v2"
I = px.INDEX_OF
W, H = 96, 112
EAVE0, TRANS, RAIL, PEAK, D = 59, 74, 86, 33, 32
FLOOR0, BASE0, DOOR1 = 80, 99, 108
POST_X = {0, 1, 15, 16, 31, 32, 47, 48, 63, 64, 79, 80, 94, 95}


def c(ramp, s):
    return I[(ramp, int(s))]


def ramp(v):
    return px.RAMP_OF[v] if v else None


def step(v):
    return px.STEP_OF[v] if v else 0


def load(sfx):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{STEM}{sfx}.png"], cwd=HERE,
                         check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


def ye(x):
    """The front barge's row at column x; the back barge is D rows higher."""
    xx = x if x < 48 else 95 - x
    return int(round(EAVE0 - (EAVE0 - PEAK) * (xx + 0.5) / 48))


def on_bar(x, y):
    """On one of the roof's thin bars (parallel to the barge, every 8 rows)."""
    return ye(x) - y in (8, 16, 24)


def stamp(img, x0, y0, art, key, mask=None):
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            x, y = x0 + i, y0 + j
            if ch in key and 0 <= x < W and (mask is None or mask[y, x]):
                img[y, x] = key[ch]


# ================================================================= 1: the fanlight
# the left half, x 28 to 39, rows 63 to 73; the right half mirrors it a step down.
# K rim, o the dark line inside it, g glass, b bar, h hub's edge, H hub
FAN = ["        KKKK",
       "      KKoooo",
       "    KKoggggb",
       "   KooGbgggb",
       "  KogggbgggB",
       "  Koggggbggb",
       " KobggggbggB",
       " Kogbbgggbgb",
       "KoggggbgghHH",
       "KogggggbhHHH",
       "KogggggghHHH"]
FAN_TOP = 63


def fan_cells():
    for j, row in enumerate(FAN):
        for i, ch in enumerate(row):
            if ch != " ":
                yield 28 + i, FAN_TOP + j, ch.lower() if ch in "GB" else ch, False
                yield 51 - i, FAN_TOP + j, ch.lower() if ch in "GB" else ch, True


def fan_box():
    """The fan's old place: inside the jambs' spandrels, between the beam and the transom."""
    return [(x, y) for y in range(62, TRANS) for x in range(26, 54)]


def jamb_tops(img):
    for y in (62, 63, 64):
        for x, s in ((31, 2), (32, 0), (47, 2), (48, 0)):
            img[y, x] = c("silver", s)
    img[62, 39], img[62, 40] = c("silver", 3), c("silver", 2)          # the keystone


def fan_repaired(a):
    for x, y in fan_box():
        a[y, x] = c("sage", 0 if y == 62 else 1)
    jamb_tops(a)
    for x, y, ch, right in fan_cells():
        a[y, x] = {"K": c("silver", 3 if right else 4), "o": c("silver", 0),
                   "g": c("glass", 3 if y < 70 else 2), "b": c("silver", 1),
                   "h": c("silver", 0), "H": c("silver", 2 if right else 3)}[ch]


def fan_ruin(a, winter):
    src = a.copy()

    def wall(x, y):                           # the back wall behind: the nearest stone in the row
        for d in range(1, 30):
            for xx in (x + d, x - d):
                if 28 <= xx < 62 and ramp(src[y, xx]) in ("stone", "lawn"):
                    return src[y, xx]
        return c("stone", 2)

    for x, y in fan_box():
        if y < 68:
            a[y, x] = 0
        elif ramp(src[y, x]) not in ("stone", "lawn") or (
                y > 69 and ramp(src[y, x]) == "lawn"):
            a[y, x] = wall(x, y)
    jamb_tops(a)
    for x, y, ch, right in fan_cells():
        if ch == "g" or (x == 40 and ch == "b"):
            continue
        if right and ((ch in "Ko" and y >= 67) or (ch == "b" and x > 40)):
            continue                          # the right quarter of the rim and two bars gone
        a[y, x] = {"K": c("silver", 2 if right else 3), "o": c("silver", 0),
                   "b": c("silver", 1), "h": c("silver", 0),
                   "H": c("silver", 1 if right else 2)}[ch]
    for x, y in ((44, 72), (45, 72), (46, 73), (47, 73)):              # a bar hanging loose
        a[y, x] = c("silver", 0)
    if winter:
        for x, y, ch, right in fan_cells():
            if ch == "K" and y < 68 and a[y, x] and a[y - 1, x] == 0:
                a[y - 1, x] = c("lawn", 2 if right else 7)


# ================================================================= 3: the front glass
# the back plants' crowns in the upper lights, rows 62 + digit, x 2 to 93 (a letter is 10 up)
CROWN = ("aa987789aabbbaa9877678899ab" "99876543210" "0000000000000000" "0123456789"
         "aabba98778899abbaa988789abba")
SKY_BANDS = [(4, 72, 4, 9), (19, 72, 3, 8), (58, 72, 3, 8), (67, 72, 4, 9), (83, 72, 3, 9)]
BACK_LIT = [(6, 76, 3), (11, 77, 2), (27, 76, 2), (50, 77, 3), (59, 76, 2), (67, 77, 3),
            (75, 76, 2), (88, 76, 2)]          # dim leaves under the transom
GLINTS = [(8, 69, 3), (87, 68, 3), (53, 78, 2), (4, 79, 3), (19, 78, 2), (84, 78, 3)]


def front_glass(a):
    def is_glass(x, y):
        return ramp(a[y, x]) in ("glass", "sage")

    crown = CROWN.ljust(92, "a")
    sky = np.zeros((H, W), bool)
    for x in range(2, 94):
        top = 62 + int(crown[x - 2], 16)
        left = 62 + int(crown[max(0, x - 3)], 16)
        for y in range(62, TRANS):
            if not is_glass(x, y):
                continue
            if y < top:
                a[y, x] = c("glass", 1)
                sky[y, x] = True
            else:
                a[y, x] = c("sage", 2 if y == top and left >= top else 1)
        for y in range(TRANS + 1, 88):         # the band of sky under the transom
            if is_glass(x, y) and not 33 <= x <= 46:
                a[y, x] = c("sage", 1)
    for x0, y0, w, n in SKY_BANDS:             # the sky's reflection, broad soft bands
        for k in range(n):
            for x in range(x0 + k, x0 + k + w):
                if sky[y0 - k, x]:
                    a[y0 - k, x] = c("glass", 2)
    for x0, y, n in BACK_LIT:
        for x in range(x0, x0 + n):
            if ramp(a[y, x]) == "sage":
                a[y, x] = c("sage", 2)
    for x0, y0, n in GLINTS:
        for k in range(n):
            if ramp(a[y0 - k, x0 + k]) in ("glass", "sage", "crop"):
                a[y0 - k, x0 + k] = c("glass", 3)


FROND = ["   L   M  ",
         " LL M LM  ",
         "LLMMMLMMD ",
         " MLMMMMDDD",
         "LLMMMDDDdD",
         "MMDMMDDddd"]


def ferns(a):
    key = {"L": c("crop", 3), "M": c("crop", 2), "D": c("crop", 1), "d": c("crop", 0)}
    crop = np.array([[ramp(v) == "crop" for v in row] for row in a])
    for x0 in (7, 49, 73):
        for y in range(87, 93):
            for x in range(x0, x0 + 10):
                if crop[y, x]:
                    a[y, x] = c("crop", 1 if y < 91 else 0)
        stamp(a, x0, 87, FROND, key, crop)


# ================================================================= 4: depth
def gable_and_roof(a):
    for x in range(2, 94):
        for y in range(ye(x) + 3, EAVE0):      # the gable: calm sky, the barge's shade
            if ramp(a[y, x]) == "sage":
                a[y, x] = c("glass", 1)
            if y <= ye(x) + 4 and (ramp(a[y, x]) == "glass" or a[y, x] == 0):
                a[y, x] = c("glass", 0)
        for y in range(ye(x) - D + 2, ye(x)):  # crowns left in the roof's corners
            if ramp(a[y, x]) == "sage":
                a[y, x] = c("glass", 2 if x < 48 else 1)


def light_bars(a):
    for x in range(2, 94):
        if x in POST_X:
            continue
        for k in (8, 16, 24):
            y = ye(x) - k
            if ramp(a[y, x]) == "silver" and y not in (27, 42):
                a[y, x] = c("silver", 2 if x < 48 else 1)


def thin_back_frame(a):
    for x in range(3, 93):
        if x not in POST_X and ramp(a[28, x]) == "silver" and not on_bar(x, 28):
            a[28, x] = 0
    for b in (16, 32, 64, 80):
        for y in range(ye(b) - D + 2, ye(b)):
            if a[y, b] == c("silver", 0) and not on_bar(b, y) and y not in (27, 42):
                a[y, b] = 0
    for x in range(81, 92):                    # the loose rafter bit in the air
        for y in range(29, 35):
            if ramp(a[y, x]) == "silver" and not on_bar(x, y):
                a[y, x] = 0


# ================================================================= 6: the door's kick panels
KICK = ["2222221", "1111110", "1222210", "1211100", "1211100", "1211100", "1211100", "1211100",
        "1100000", "1111110"]                  # rows 98 to 107, one leaf


def kick(a):
    for j, row in enumerate(KICK):
        for i, ch in enumerate(row):
            for x0 in (33, 40):
                a[98 + j, x0 + i] = c("silver", ch)


# ================================================================= 2, 5: the ruin's floor
# T lit top, s top, f face, d dark face, h its shadow on the ground
HEAP = ["       TTTs         ",
        "      TTsssd  ss    ",
        "   ss ssffdd sssf   ",
        "  sssfdffdTTssffd   ",
        " TTssfdd TTsssdfd s ",
        "TsssffdhsTsssffdssfd",
        "sssfffd sssfffddsffd",
        "sfffddhhfffffdhhfddh",
        " hhhh  hhhhhh  hhh  "]
PAIR = ["  Tss   ",
        " Tsssf  ",
        " sfffdss",
        " fffddsfd",
        "  hhhhhhh"]
LONE = [" ss ",
        "ssfd",
        "fffd",
        " hhh"]
FLAG = ["sssssssss ",
        "sffffdffff",
        "sfffdfffffd",
        "  ffdffffd",
        "   dddddd "]
SLAB = [" sssss ",
        "sfffffd",
        "ffffffd",
        " ddddd "]
SASH = ["   aaaaaaaaaaaaa",
        "  a.....a.....a ",
        " a.....a.....a  ",
        "aaaaaaaaaaaaaa  "]
ROCKS = [(13, 80, HEAP), (83, 82, PAIR), (70, 91, LONE), (6, 91, LONE)]
FLAGS = [(35, 89, FLAG), (35, 102, SLAB)]
WALL_SHADE = "2232221222332222122232222332122222123222232212222233222122223322212223222322122223222232"
DRY = [(37, 83, 4), (34, 84, 11), (36, 85, 7), (39, 95, 5), (35, 96, 8), (69, 84, 5),
       (67, 85, 11), (72, 86, 7), (20, 93, 6), (18, 94, 10), (21, 95, 4), (78, 95, 7),
       (75, 96, 8), (38, 107, 5)]
DAMP = [(54, 94, 5), (51, 95, 11), (50, 96, 9), (54, 97, 6), (9, 85, 4), (7, 86, 6)]
WEEDS = [(43, 94, ["l  l", " ml ", " mm "]), (56, 84, [" l ", "lml", " m "]),
         (25, 96, [" l l ", "lmlm ", " mm  "]), (77, 92, ["  l", "lm ", "m  "]),
         (42, 105, ["l  l", " ml ", " mm "])]
# the snow's drifts: (x0, row, the foot's row offset per column); a lit top, a soft shaded front
# that ends at the foot, so each mound stands before the next
DRIFTS = [(34, 86, "1122233333222"), (33, 93, "33332221110000"), (36, 97, "0011122222"),
          (49, 84, "001122222211000"), (50, 94, "3322211111222"), (65, 84, "2221110001112223"),
          (66, 90, "0011222333332221100"), (77, 94, "32221110001111"), (4, 86, "00112222110"),
          (17, 92, "0001112222211"), (5, 94, "221110001"), (33, 103, "0011222211100"),
          (35, 106, "32221110001")]
# places where the earth shows through thin snow: e earth, d damp earth, w a soft snow edge
EARTHS = [(36, 80, [" ddeeddde ", "wdeeeeedw ", "  wweeww  "]),
          (67, 80, ["ddeddddedd ", " wdeeedeeew", "    wweww  "]),
          (52, 95, ["   www    ", " weeedew  ", "wdeeeeeedw", " wwddeww  "]),
          (19, 96, [" wweww ", "weeedew", " wddww "]),
          (40, 100, [" wweww", "weeedw", " www  "])]
FRONT_SHADE = "1121122111221112211112211221112211221112112211122112211211122112211222112112211122112211"


def floor_mask(a):
    """The floor's pixels: everything in its place but the frame and the vines in front of it."""
    m = np.zeros((H, W), bool)
    sash = {(50 + i, 87 + j) for j, row in enumerate(SASH) for i, ch in enumerate(row) if ch == "a"}
    for y in range(FLOOR0, DOOR1 + 1):
        for x in range(3, 93):
            if y >= BASE0 and not 33 <= x <= 46:
                continue
            r = ramp(a[y, x])
            if r in ("timber", "bark"):
                continue
            if r == "leaf" and not (11 <= x <= 58 or 68 <= x <= 83 or y >= BASE0):
                continue                       # the vines' leaves
            if r == "silver" and ((x, y) not in sash or (
                    ramp(a[85, x]) == "silver" and ramp(a[92, x]) == "silver")):
                continue
            m[y, x] = True
    return m


def runs(img, lst, r):
    for x0, y, n, s in lst:
        for x in range(x0, x0 + n):
            img[y, x] = c(r, s)


def floor_summer():
    f = np.full((H, W), c("post", 2), np.uint8)
    runs(f, [(*e, 3) for e in DRY], "post")
    runs(f, [(*e, 1) for e in DAMP], "post")
    for x in range(3, 93):
        for y in range(FLOOR0, FLOOR0 + int(WALL_SHADE[(x - 3) % len(WALL_SHADE)])):
            f[y, x] = c("post", 1)
    key = {"T": c("stone", 4), "s": c("stone", 3), "f": c("stone", 2), "d": c("stone", 1),
           "h": c("post", 1)}
    for x, y, art in FLAGS:
        stamp(f, x, y, art, key)
    stamp(f, 50, 87, SASH, {"a": c("silver", 1)})
    for x, y, s in ((54, 88, 2), (55, 88, 2), (54, 89, 2), (60, 88, 3)):   # a corner of glass
        f[y, x] = c("glass", s)
    for x, y, art in ROCKS:
        stamp(f, x, y, art, key)
    for x, y, art in WEEDS:
        stamp(f, x, y, art, {"l": c("leaf", 4), "m": c("leaf", 3)})
    return f


def floor_winter():
    f = np.full((H, W), c("lawn", 7), np.uint8)
    for x0, y0, foot in DRIFTS:
        for i, ch in enumerate(foot):
            y = y0 + int(ch)
            f[y - 2, x0 + i] = c("lawn", 3)
            f[y - 1, x0 + i] = c("lawn", 2)
            f[y, x0 + i] = c("lawn", 1)
    for x in range(3, 93):
        n = int(WALL_SHADE[(x - 3) % len(WALL_SHADE)])
        for y in range(FLOOR0, FLOOR0 + n):
            f[y, x] = c("lawn", 0 if y == FLOOR0 else 1)
        if not 33 <= x <= 46:                  # the hollow behind the front base
            for y in range(BASE0 - int(FRONT_SHADE[(x - 3) % len(FRONT_SHADE)]), BASE0):
                f[y, x] = c("lawn", 1)
    for x, y, art in EARTHS:
        stamp(f, x, y, art, {"e": c("post", 2), "d": c("post", 1), "w": c("lawn", 2)})
    for y in range(BASE0, DOOR1 + 1):          # the doorway's left cheek throws a shade
        f[y, 33] = c("lawn", 1)
    stamp(f, 50, 87, SASH, {"a": c("silver", 2), ".": c("lawn", 2)})
    key = {"T": c("lawn", 7), "s": c("lawn", 5), "f": c("stone", 3), "d": c("stone", 2),
           "h": c("lawn", 0)}
    for x, y, art in ROCKS:
        stamp(f, x, y, art, key)
    return f


def rail_snow(w, s):
    for x in range(17, 63):
        if (x < 31 or x > 48) and ramp(s[RAIL, x]) == "silver" and ramp(s[85, x]) != "silver":
            w[85, x] = c("lawn", 7)


# ================================================================= 7: small repairs
def step_ends(a):
    for x, s in ((31, 2), (48, 1)):
        if a[110, x] == 0:
            a[110, x] = c("stone", s)


def transom_gap(a):
    for x in range(5, 11):
        if a[TRANS, x] == 0 or ramp(a[TRANS, x]) == "lawn":
            up = a[TRANS + 1, x]
            a[TRANS, x] = up if ramp(up) == "stone" else c("stone", 2)


def close_bar_snow(w):
    for x in range(7, W - 1, 11):
        for y in range(1, EAVE0):
            if w[y, x] == 0 and ramp(w[y + 1, x]) == "silver" and any(
                    ramp(w[y + d, x + e]) == "lawn" for d in (-1, 0, 1) for e in (-1, 1)):
                w[y, x] = c("lawn", 7 if x < 48 else 2)


def main():
    s0, w0 = load(""), load("-winter")
    s1 = s0.copy()
    front_glass(s1)
    fan_repaired(s1)
    ferns(s1)
    gable_and_roof(s1)
    light_bars(s1)
    kick(s1)
    step_ends(s1)
    w1 = np.where(w0 == s0, s1, w0)

    r0, v0 = load("-ruin"), load("-ruin-winter")
    r1, v1 = r0.copy(), v0.copy()
    mask = floor_mask(r0)
    for img, winter in ((r1, False), (v1, True)):
        thin_back_frame(img)
        light_bars(img)
        transom_gap(img)
        fan_ruin(img, winter)
        floor = floor_winter() if winter else floor_summer()
        m = floor_mask(img) if winter else mask
        if winter:                             # the old floor's dead weeds
            m[83:BASE0, 5:91] |= np.isin(img[83:BASE0, 5:91], [c("leaf", s) for s in range(7)])
        img[m] = floor[m]
        step_ends(img)
    rail_snow(v1, r1)
    close_bar_snow(v1)

    for sfx, img in (("", s1), ("-winter", w1), ("-ruin", r1), ("-ruin-winter", v1)):
        px.write_indexed(img, os.path.join(HERE, f"{STEM}{sfx}.png"))
    path = os.path.join(HERE, f"{STEM}-spec.json")
    with open(path) as fh:
        spec = json.load(fh)
    spec["fanWindow"].update(radius=11.5, crownRow=FAN_TOP)
    with open(path, "w") as fh:
        json.dump(spec, fh, indent=2)
        fh.write("\n")
    print("wrote", STEM, "summer, winter, ruin, ruin-winter and the spec's fanWindow (F4r)")


if __name__ == "__main__":
    main()
