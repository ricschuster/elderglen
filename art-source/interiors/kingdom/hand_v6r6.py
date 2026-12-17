"""V6r6 (note 136, ruined hall key frame): the V6r5 fixes (piece edits) and the floor marks round. Run once (the PNGs in `ruin/`
and `marks-v6r6.json` are the source afterwards; `seed_ruin.py`, `hand_v6r2.py`, `hand_v6r4.py` and earlier scripts stay FROZEN).

Refuses to run twice: it only runs while the pieces it rewrites still hash to the V6r4 result.
Explicit rects, spans, polylines and pixel lists only (no noise, no random), existing palette indices only.
Pieces: `table-wreck` re-hued (silvered brown), both cold hearths (brighter hood lip, wider ash fan), `board-ruin` (wider scraps),
the wall vines (a darker green, dry brown and half dry variants, `vine-*-d`, `-dry`, `-half`).
Marks: `marks-v6r6.json`, [x, y, op] with op d darker, s two darker, k crack (stone 1), u lighter, l dry leaf, m dark leaf. Every
mark below is written out by hand: row spans (y, x0, x1), column spans (x, y0, y1), polylines through listed vertices.
"""
import hashlib
import json
import os
import sys

import numpy as np

import hand_v6r2 as h2

Canvas, over, R, sr, px, OUT = h2.Canvas, h2.over, h2.R, h2.sr, h2.px, h2.OUT
S1, S2, S3, S4 = (R[("stone", i)] for i in (1, 2, 3, 4))
HERE = os.path.dirname(os.path.abspath(__file__))
V6R4_NAMES = ["table-wreck", "hearth-cold", "hearth-wide-cold", "board-ruin", "vine-wall", "vine-corner"]
V6R4_HASH = "14f6da5031e3c5abc933a053286d882c827cfbedb243ca1d0ea6d2f03de42951"


def v6r4_hash():
    h = hashlib.sha256()
    for n in sorted(V6R4_NAMES):
        h.update(n.encode())
        h.update(open(os.path.join(OUT, n + ".png"), "rb").read())
    return h.hexdigest()


def ld(n):
    return sr.load("ruin/" + n).copy()


# ---------- pieces ----------
def table_wreck():
    """Silvered brown: the lit timber steps become wool steps (grey brown, no olive after the dim); timber 2 and darker stay."""
    a = ld("table-wreck")
    a[a == R[("timber", 3)]] = R[("wool", 3)]
    a[a == R[("timber", 4)]] = R[("wool", 4)]
    return a


def hearth(n, w):
    a = ld(n)
    x0, x1 = 6, w - 7
    a[19, x0:x1 + 1] = S4  # a bright hood lip (one step up, the full width)
    for x in range(x0 + 3, x1 - 2):
        if a[18, x] == S2:
            a[18, x] = S3
    # the ash fan on the floor in front: four rows, hand stepped, a pale crest of specks
    rows = [(41, 3, w - 4, S2), (42, 2, w - 3, S2), (43, 3, w - 4, S2), (44, 6, w - 7, S2), (45, 11, w - 12, S2)]
    for y, xa, xb, v in rows:
        a[y, xa:xb + 1] = v
    for y, xa, xb in [(41, 6, w - 7), (42, 5, w - 6), (43, 8, w - 9), (44, 11, w - 12)]:
        a[y, xa:xb + 1] = S3
    for x, y in [(8, 41), (13, 42), (w // 2, 41), (w // 2 + 4, 43), (w - 14, 42), (w - 9, 43), (w // 2 - 5, 44), (w // 2 + 1, 45)]:
        a[y, x] = S4
    return a


def board():
    a = ld("board-ruin")
    B0, C3, C2 = R[("bark", 0)], R[("cream", 3)], R[("cream", 2)]
    for y in range(8, 14):  # scrap A, one px wider on the left
        a[y, 5] = B0
        a[y, 6] = C3
    for y in range(18, 22):  # scrap C, wider on the left
        a[y, 4] = B0
        a[y, 5] = C3
    for y in (25, 26):  # the fallen scrap E, wider on the left
        a[y, 19] = B0
        a[y, 20] = C2
    B2 = R[("bark", 2)]
    a[9, 6] = B2
    a[11, 6] = B2
    a[19, 5] = B2
    return a


LEAF_DARK = {1: 1, 2: 1, 3: 2, 4: 3}
LEAF_DRY = {1: R[("timber", 1)], 2: R[("timber", 2)], 3: R[("post", 2)], 4: R[("bark", 4)]}


def vine_variant(a, kind):
    b = a.copy()
    h = a.shape[0]
    for y in range(h):
        for x in range(a.shape[1]):
            v = int(a[y, x])
            if not v or px.RAMP_OF[v] != "leaf":
                continue
            s = px.STEP_OF[v]
            dry = kind == "dry" or (kind == "half" and y >= h // 2)
            b[y, x] = LEAF_DRY[s] if dry and s in LEAF_DRY else R[("leaf", LEAF_DARK.get(s, s))]
    return b


# ---------- marks ----------
M = {"crack": [], "drift": [], "stain": [], "scuff": [], "leaf": []}


def rows(kind, op, *specs):
    for y, x0, x1 in specs:
        M[kind] += [[x, y, op] for x in range(x0, x1 + 1)]


def cols(kind, op, *specs):
    for x, y0, y1 in specs:
        M[kind] += [[x, y, op] for y in range(y0, y1 + 1)]


def pts(kind, op, *ps):
    M[kind] += [[x, y, op] for x, y in ps]


def poly(kind, op, *vs):
    """A crack through the listed vertices, one px wide (a step walk between each pair)."""
    for (xa, ya), (xb, yb) in zip(vs, vs[1:]):
        n = max(abs(xb - xa), abs(yb - ya), 1)
        for i in range(n + 1):
            M[kind].append([round(xa + (xb - xa) * i / n), round(ya + (yb - ya) * i / n), op])


def marks():
    # ---- dust drifts (d): thick in corners, thin along walls, ragged ends; none on the aisle x 400 to 464 ----
    # great hall, corners then wall feet (north, south, west, east)
    rows("drift", "d", (98, 162, 181), (99, 162, 176), (100, 162, 172), (101, 162, 168), (102, 162, 166), (103, 162, 164))  # NW
    rows("drift", "d", (98, 683, 702), (99, 688, 702), (100, 692, 702), (101, 696, 702), (102, 698, 702), (103, 700, 702), (104, 701, 702))  # NE
    rows("drift", "d", (287, 162, 181), (286, 162, 176), (285, 162, 172), (284, 162, 168), (283, 162, 166), (282, 162, 164))  # SW
    rows("drift", "d", (287, 684, 702), (286, 690, 702), (285, 694, 702), (284, 697, 702), (283, 699, 702), (282, 701, 702))  # SE
    rows("drift", "d", (98, 186, 197), (98, 206, 213), (99, 208, 211), (98, 224, 229), (98, 268, 285), (99, 271, 281), (98, 296, 306),
         (98, 322, 334), (99, 325, 331), (98, 342, 351))
    rows("drift", "d", (98, 520, 531), (98, 558, 566), (99, 560, 564), (98, 600, 617), (99, 604, 612), (98, 636, 641), (98, 656, 670), (99, 660, 667))
    rows("drift", "d", (286, 192, 203), (286, 230, 236), (285, 232, 234), (286, 268, 280), (286, 300, 312), (285, 303, 308))
    rows("drift", "d", (286, 520, 533), (286, 560, 571), (285, 562, 568), (286, 596, 606), (286, 636, 652), (285, 640, 648))
    cols("drift", "d", (161, 104, 122), (161, 138, 150), (162, 140, 146), (161, 236, 246), (161, 258, 270), (162, 262, 267),
         (702, 110, 124), (702, 142, 152), (701, 146, 150), (702, 240, 252), (702, 262, 276), (701, 264, 272))
    # north recess
    rows("drift", "d", (49, 369, 380), (50, 369, 376), (51, 369, 373), (52, 369, 371), (49, 484, 494), (50, 488, 494), (51, 491, 494), (52, 493, 494))
    cols("drift", "d", (369, 62, 74), (369, 80, 86), (494, 58, 70), (494, 76, 82), (493, 78, 80))
    # entry hall, the two bays
    rows("drift", "d", (479, 354, 372), (478, 354, 368), (477, 354, 364), (476, 354, 360), (475, 354, 357))
    rows("drift", "d", (479, 492, 510), (478, 496, 510), (477, 500, 510), (476, 503, 510), (475, 506, 510))
    cols("drift", "d", (353, 426, 444), (354, 448, 470), (510, 426, 444), (509, 450, 468))
    rows("drift", "d", (383, 306, 318), (382, 306, 314), (381, 306, 311), (380, 306, 309))
    rows("drift", "d", (383, 548, 558), (382, 552, 558), (381, 555, 558), (380, 556, 558))
    # Hearth room (wood)
    rows("drift", "d", (112, 17, 34), (113, 17, 30), (114, 17, 26), (115, 17, 22), (116, 17, 19), (271, 17, 36), (270, 17, 30), (269, 17, 25),
         (268, 17, 21), (267, 17, 19), (113, 118, 126), (114, 122, 126), (115, 124, 126), (271, 112, 126), (270, 116, 126), (269, 119, 126),
         (268, 122, 126), (267, 124, 126))
    rows("drift", "d", (112, 44, 58), (112, 70, 80), (113, 72, 78), (112, 98, 112), (113, 102, 108), (271, 50, 64), (270, 53, 60), (271, 84, 96))
    cols("drift", "d", (17, 126, 140), (17, 166, 178), (17, 206, 222), (18, 214, 218))
    # the Last Seat (chequer)
    rows("drift", "d", (112, 826, 846), (113, 830, 846), (114, 834, 846), (115, 838, 846), (116, 841, 846), (117, 843, 846),
         (112, 737, 744), (113, 737, 741), (271, 737, 752), (270, 737, 748), (269, 737, 744), (268, 737, 740), (271, 838, 846), (270, 842, 846), (269, 844, 846))
    rows("drift", "d", (112, 760, 775), (112, 792, 806))
    cols("drift", "d", (737, 120, 134), (737, 150, 170), (737, 230, 246))
    # Foragers' Shelf (wood)
    rows("drift", "d", (336, 161, 180), (337, 161, 174), (338, 161, 168), (339, 161, 164), (336, 292, 302), (337, 296, 302), (338, 299, 302),
         (463, 161, 182), (462, 161, 176), (461, 161, 170), (460, 161, 166), (459, 161, 163), (463, 286, 302), (462, 292, 302), (461, 296, 302), (460, 299, 302))
    rows("drift", "d", (336, 196, 206), (336, 228, 242), (337, 231, 238), (336, 268, 280), (463, 208, 222), (463, 244, 262), (462, 248, 258))
    cols("drift", "d", (161, 404, 420), (161, 436, 446), (302, 342, 358), (302, 424, 440))
    # Larder
    rows("drift", "d", (336, 561, 578), (337, 561, 572), (338, 561, 567), (339, 561, 564), (336, 690, 702), (337, 694, 702), (338, 697, 702),
         (339, 699, 702), (340, 701, 702), (463, 561, 578), (462, 561, 572), (461, 561, 567), (460, 561, 563), (463, 682, 702), (462, 688, 702),
         (461, 693, 702), (460, 696, 702), (459, 699, 702), (458, 701, 702))
    rows("drift", "d", (336, 596, 610), (336, 640, 656), (337, 643, 652), (463, 596, 606), (463, 628, 642))
    cols("drift", "d", (561, 342, 356), (561, 426, 440))

    # ---- cracks: along flag joints (rows 143, 191, 239; columns 16n minus 1), then off across a flag, with branches ----
    K = "crack"
    poly(K, "k", (176, 143), (206, 143), (212, 148), (219, 152)); poly(K, "k", (206, 143), (203, 150), (205, 157))
    poly(K, "k", (290, 143), (335, 143), (339, 147)); poly(K, "k", (320, 143), (318, 150), (323, 156), (322, 163))
    poly(K, "k", (494, 143), (520, 143), (524, 149)); poly(K, "k", (610, 143), (650, 143), (655, 138), (662, 136))
    poly(K, "k", (640, 143), (643, 152), (641, 160))
    poly(K, "k", (176, 191), (196, 191), (200, 196), (199, 205)); poly(K, "k", (184, 191), (181, 185))
    poly(K, "k", (176, 239), (210, 239), (214, 245), (213, 255), (218, 262)); poly(K, "k", (200, 239), (197, 247))
    poly(K, "k", (230, 239), (255, 239), (259, 234), (266, 232))
    poly(K, "k", (290, 239), (334, 239), (337, 246), (345, 252))
    poly(K, "k", (512, 239), (548, 239), (552, 246), (550, 256), (556, 262)); poly(K, "k", (530, 239), (527, 247))
    poly(K, "k", (590, 239), (630, 239), (634, 233), (640, 231)); poly(K, "k", (610, 239), (612, 246), (609, 254))
    poly(K, "k", (662, 239), (698, 239))
    poly(K, "k", (207, 100), (207, 122), (211, 130), (210, 142)); poly(K, "k", (303, 150), (303, 172), (299, 180), (300, 190))
    poly(K, "k", (543, 100), (543, 118), (540, 126)); poly(K, "k", (639, 166), (639, 180), (644, 187)); poly(K, "k", (687, 194), (687, 236), (690, 238))
    poly(K, "k", (232, 112), (240, 118), (244, 126), (250, 128)); poly(K, "k", (336, 206), (344, 214), (346, 224))
    poly(K, "k", (598, 104), (606, 110), (608, 120)); poly(K, "k", (668, 206), (661, 214), (660, 224))
    poly(K, "k", (176, 160), (188, 164), (196, 172))
    # entry hall, recess, passages
    poly(K, "k", (356, 312), (366, 316), (372, 324)); poly(K, "k", (392, 300), (396, 309))
    poly(K, "k", (470, 330), (478, 336), (484, 344), (483, 352)); poly(K, "k", (500, 300), (494, 308), (496, 318))
    poly(K, "k", (362, 440), (370, 446), (371, 456)); poly(K, "k", (490, 420), (486, 430), (492, 436))
    poly(K, "k", (372, 60), (378, 66), (382, 74)); poly(K, "k", (488, 70), (484, 78), (486, 88))
    poly(K, "k", (132, 190), (145, 191), (150, 196)); poly(K, "k", (708, 206), (718, 206), (722, 210))
    poly(K, "k", (310, 400), (322, 400), (326, 405)); poly(K, "k", (520, 392), (534, 392), (538, 397))
    poly(K, "k", (320, 350), (326, 356)); poly(K, "k", (520, 340), (526, 348), (524, 358))
    # Larder (stone)
    poly(K, "k", (576, 356), (592, 356), (596, 362), (595, 372)); poly(K, "k", (640, 400), (660, 400), (665, 394), (668, 388))
    poly(K, "k", (600, 440), (608, 446), (606, 456)); poly(K, "k", (680, 350), (686, 358))
    # wood and chequer rooms (two steps darker)
    poly(K, "s", (30, 130), (34, 140), (33, 152), (37, 160)); poly(K, "s", (72, 190), (78, 198), (76, 210), (82, 216))
    poly(K, "s", (100, 250), (104, 258)); poly(K, "s", (24, 236), (30, 244), (28, 252))
    poly(K, "s", (40, 160), (64, 160), (66, 164)); poly(K, "s", (84, 226), (104, 226), (106, 230))
    poly(K, "s", (752, 144), (768, 144), (770, 150), (770, 160)); poly(K, "s", (800, 176), (816, 176), (818, 184), (824, 190))
    poly(K, "s", (776, 228), (792, 228), (795, 236)); poly(K, "s", (820, 128), (820, 144), (825, 150))
    poly(K, "s", (180, 356), (200, 356), (204, 362), (203, 372)); poly(K, "s", (250, 420), (262, 420), (266, 426), (268, 436))
    poly(K, "s", (220, 440), (232, 444)); poly(K, "s", (174, 400), (182, 408), (180, 418))

    # ---- stains and damp patches: a d rim, an s core ----
    S = "stain"
    rows(S, "d", (279, 304, 322), (280, 300, 328), (281, 298, 330), (282, 298, 332), (283, 299, 331), (284, 300, 330), (285, 302, 326), (286, 306, 320))
    rows(S, "s", (282, 310, 320), (283, 308, 322), (284, 308, 320), (285, 312, 318))
    rows(S, "d", (121, 626, 638), (122, 622, 644), (123, 620, 648), (124, 620, 650), (125, 621, 649), (126, 622, 646), (127, 626, 642), (128, 630, 638))
    rows(S, "s", (123, 630, 640), (124, 628, 642), (125, 630, 640))
    rows(S, "d", (262, 176, 184), (263, 174, 187), (264, 173, 188), (265, 174, 187), (266, 176, 184))
    rows(S, "s", (264, 178, 183))
    rows(S, "d", (100, 330, 342), (101, 328, 346), (102, 330, 344), (103, 334, 340))
    rows(S, "d", (320, 358, 372), (321, 356, 378), (322, 356, 380), (323, 358, 380), (324, 360, 378), (325, 364, 374))
    rows(S, "s", (322, 362, 372), (323, 362, 374), (324, 366, 372))
    rows(S, "d", (459, 472, 486), (460, 470, 490), (461, 470, 492), (462, 472, 490), (463, 476, 486))
    rows(S, "d", (236, 22, 36), (237, 20, 40), (238, 20, 42), (239, 22, 40), (240, 26, 36)); rows(S, "s", (238, 26, 36))
    rows(S, "d", (140, 836, 846), (141, 834, 846), (142, 833, 846), (143, 834, 846), (144, 836, 846), (145, 840, 846))
    rows(S, "d", (443, 272, 296), (444, 270, 300), (445, 270, 301), (446, 272, 300), (447, 276, 296)); rows(S, "s", (445, 278, 292))
    rows(S, "d", (421, 600, 616), (422, 598, 620), (423, 598, 621), (424, 600, 618), (425, 604, 614)); rows(S, "s", (423, 604, 614))
    rows(S, "d", (362, 310, 326), (363, 308, 330), (364, 308, 331), (365, 310, 328), (366, 314, 324)); rows(S, "s", (364, 314, 324))
    rows(S, "d", (200, 150, 158), (201, 148, 160), (202, 148, 160), (203, 150, 158))  # the west passage mouth

    # ---- scuffs on the old walk lines (thin, short dashes; pale ones are 1 px streaks under a joint) ----
    C = "scuff"
    rows(C, "d", (190, 132, 139), (196, 142, 150), (203, 134, 141), (208, 146, 154), (196, 180, 188), (199, 198, 207), (194, 214, 221),
         (201, 288, 297), (197, 312, 320), (194, 336, 344), (200, 352, 360), (198, 368, 376), (196, 488, 497), (200, 504, 511), (197, 520, 528),
         (194, 616, 625), (199, 636, 644), (201, 652, 660), (196, 672, 680), (392, 306, 314), (398, 318, 326), (404, 308, 317),
         (410, 322, 330), (396, 336, 344), (392, 514, 522), (398, 526, 534), (404, 516, 524), (410, 530, 538), (400, 544, 552),
         (190, 708, 716), (196, 718, 726), (204, 710, 718), (208, 722, 730))
    cols(C, "d", (404, 300, 306), (458, 330, 336), (402, 360, 366), (462, 390, 395))
    rows(C, "u", (146, 300, 304), (146, 346, 350), (194, 232, 236), (194, 476, 481), (242, 180, 185), (242, 600, 605), (146, 640, 644),
         (194, 150, 154), (194, 168, 172), (194, 676, 680))

    # ---- dry leaf flecks near the two roof holes, in the shaft pools and under the holes ----
    L = "leaf"
    pts(L, "l", (236, 154), (237, 155), (249, 160), (262, 152), (266, 164), (244, 168), (258, 158), (270, 170), (232, 162), (254, 172), (240, 100),
        (247, 102), (262, 101), (556, 152), (562, 160), (575, 154), (576, 155), (588, 150), (592, 162), (570, 168), (582, 170), (566, 150),
        (598, 158), (560, 102), (572, 100), (586, 103))
    pts(L, "m", (238, 158), (252, 166), (264, 158), (246, 150), (572, 158), (584, 166), (564, 164), (590, 156), (250, 102), (578, 101))


def main():
    if v6r4_hash() != V6R4_HASH:
        sys.exit("hand_v6r6.py: the ruin pieces are no longer the V6r4 result; this one-shot has already run")
    out = {"table-wreck": table_wreck(), "hearth-cold": hearth("hearth-cold", 32), "hearth-wide-cold": hearth("hearth-wide-cold", 48),
           "board-ruin": board()}
    for base in ("vine-wall", "vine-corner"):
        a = ld(base)
        for kind, suffix in (("dark", "-d"), ("dry", "-dry"), ("half", "-half")):
            out[base + suffix] = vine_variant(a, kind)
        out[base + "-dry-m"] = out[base + "-dry"][:, ::-1].copy()
        out[base + "-d-m"] = out[base + "-d"][:, ::-1].copy()
        out[base + "-half-m"] = out[base + "-half"][:, ::-1].copy()
    for n, a in out.items():
        px.write_indexed(a, os.path.join(OUT, n + ".png"))
    marks()
    flat = []
    for kind, lst in M.items():
        flat += lst
    json.dump(flat, open(os.path.join(HERE, "marks-v6r6.json"), "w"))
    print("V6r6: wrote %d ruin pieces; marks %d pixels: %s" % (len(out), len(flat), {k: len(v) for k, v in M.items()}))


if __name__ == "__main__":
    main()
