#!/usr/bin/env python3
"""barn-polish: the F2P polish pass on the three barns (note 137), reproducible.

Reads all twelve barn pictures at commit d489fbe9 with `git show` (so a rerun never applies the
pass twice) and writes them back. Size 112 by 128, anchor (56, 127), palette, the people door
(x 17 to 31, rows 91 to 123) and the gate rects unchanged. Every mark is placed by hand from the
lists below; no dither, noise or generated streaks.

  1. Big barn roof (and the deluxe's, which is the same roof): the long runs of silver shingles
     near the ridge read as light bands, so a few silver shingles in each long run turn to oak
     (SILVER_TO_OAK, whole shingles from joint to joint), and no silver run is longer than
     8 px. The three moss clumps grow to mounds of 13 to 19 px with a lit top (leaf 5), a body
     and a dark foot, so they read at 1x (summer only, as F2Bh).
  2. Deluxe barn: in winter the cupola cap's right hip drops two snow steps (1 to 0, 2 to 1), a
     clear shade side against the lit ridge snow. The rubble stones' lit tops go one step up (3
     to 4) and the stones over the lintel get the same lit middles, so the rounding reads at
     1x. The step wear deepens (a darker middle on the door and gate steps, a darker chip).
  3. Base and big barn left bay: the knee brace over the hat read as two crossed sticks; it is
     one clean brace now (the right bay's, mirrored), stopping a row short so the hat has air,
     and the hat brim's dark underside loses its end pixels so it no longer butts the post.
  4. Set consistency: the people door step is worn in the middle on all three tiers (the
     deluxe's had it alone), and the plinth corner carries the deluxe's small moss clump on the
     base and big barns too.

Winter takes every summer change where the winter pixel was the summer pixel (snow kept); the
open pictures take every closed change outside the gate rect where their pixel matched, and
their open leaves are untouched (asserted).
Run from art-source/:  python3 objects/barn-polish.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "d489fbe9"            # the F2bg, F2Bh and F2Dh pictures
BUILD = os.path.join(HERE, "..", "build")
TIERS = {   # tier: (file stem, gate rect x0, x1, y0, y1)
    "base": ("barn", (41, 70, 82, 123)),
    "big": ("barn-big", (41, 70, 82, 123)),
    "deluxe": ("barn-deluxe", (38, 73, 82, 123)),
}
SUFFIX = ("", "-winter", "-open", "-open-winter")


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


def put(img, x, y, ramp, s):
    img[y, x] = c(ramp, s)


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(BUILD, f"f2P-src-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path).copy()


# ================================================================= 1: big barn roof
# (rows of the course, [(x0, x1), ...]) whole silver shingles, joint to joint, turned to oak
SILVER_TO_OAK = [
    ((41, 44), [(39, 42), (71, 74)]),
    ((46, 49), [(37, 40), (76, 79), (87, 89)]),
    ((51, 54), [(23, 25), (33, 36), (79, 82), (89, 92)]),
    ((56, 59), [(87, 90)]),
]
OAK_STEP = {("bark", 1): 1, ("bark", 2): 2, ("bark", 3): 2, ("bark", 4): 3, ("bark", 5): 3,
            ("bark", 6): 4, ("siding", 2): 2, ("siding", 3): 2, ("siding", 4): 3,
            ("siding", 5): 3, ("siding", 6): 4}

# moss mounds on the north side: (x, y, leaf step); lit top 5, body 4 and 3, foot 2 and 1
MOSS = [
    # front plane, lower right, on the butt line at row 72
    (91, 70, 4), (92, 70, 5), (93, 70, 4),
    (90, 71, 4), (91, 71, 5), (92, 71, 4), (93, 71, 4), (94, 71, 3),
    (89, 72, 3), (90, 72, 4), (91, 72, 3), (92, 72, 3), (93, 72, 3), (94, 72, 2), (95, 72, 2),
    (90, 73, 2), (91, 73, 2), (92, 73, 1), (93, 73, 2),
    # right hip near the eave
    (105, 71, 4), (106, 71, 5),
    (104, 72, 4), (105, 72, 5), (106, 72, 4), (107, 72, 3),
    (104, 73, 3), (105, 73, 3), (106, 73, 3), (107, 73, 2), (108, 73, 2),
    (105, 74, 2), (106, 74, 1), (107, 74, 2),
    # front plane, upper right, on the butt line at row 60
    (96, 59, 4), (97, 59, 4),
    (95, 60, 4), (96, 60, 5), (97, 60, 4), (98, 60, 3),
    (95, 61, 3), (96, 61, 3), (97, 61, 3), (98, 61, 2), (99, 61, 2),
    (96, 62, 2), (97, 62, 1),
]


def roof_courses(img):
    for (y0, y1), spans in SILVER_TO_OAK:
        for x0, x1 in spans:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    k = rs(img, x, y)
                    if x == x0 and k[0] in ("bark", "siding"):
                        put(img, x, y, "timber", 2)        # the joint
                    elif k in OAK_STEP:
                        put(img, x, y, "timber", OAK_STEP[k])


def moss(img):
    for x, y, s in MOSS:
        r, st = rs(img, x, y)
        if r in ("timber", "bark", "leaf") and not (r == "timber" and st == 0):
            put(img, x, y, "leaf", s)               # never the outline or the arris


# ================================================================= 2: deluxe barn
CAP_HIP = {1: 0, 2: 1}                              # winter cap right hip, two steps down
CAP_RECT = (58, 62, 5, 9)                           # x0, x1, y0, y1


def cap_shade(img):
    x0, x1, y0, y1 = CAP_RECT
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            r, s = rs(img, x, y)
            if r == "lawn" and s in CAP_HIP:
                put(img, x, y, "lawn", CAP_HIP[s])


RUBBLE_LIT = [(11, 99), (12, 99), (8, 104), (9, 104), (11, 110), (12, 110)]
STRIP_X0 = 10
STRIP_84 = "134433" + "1" + "1443" + "1" + "1344433" + "1" + "1443" + "2"
DELUXE_WEAR = (
    [(x, 124, 2) for x in range(53, 59)]            # gate step: a darker worn middle
    + [(43, 124, 1), (44, 124, 2)]                  # the chip
    + [(x, 124, 2) for x in (23, 24, 25)] + [(24, 125, 2)]   # door step
)


def deluxe(img):
    for x, y in RUBBLE_LIT:
        if rs(img, x, y) == ("stone", 3):
            put(img, x, y, "stone", 4)
    for dx, ch in enumerate(STRIP_84):
        put(img, STRIP_X0 + dx, 84, "stone", int(ch))
    for x, y, s in DELUXE_WEAR:
        put(img, x, y, "stone", s)


# ================================================================= 3: base and big left bay
# limewash x 7 to 14, rows 83 to 89, by hand (the plate shade on top, the post shade at x 7)
BAY = [
    "22233333",     # 83
    "33444443",     # 84
    "44555555",     # 85
    "45555555",     # 86
    "45555555",     # 87
    "45555555",     # 88
    "45555555",     # 89
]
# one knee brace from the corner post down to the right: (x, y) of its lit edge, the darker
# side at x + 1, its shadow on the limewash under each pixel
BRACE = [(7, 84), (8, 85), (9, 86), (10, 87)]


def left_bay(img):
    for dy, row in enumerate(BAY):
        for dx, ch in enumerate(row):
            put(img, 7 + dx, 83 + dy, "limewash", int(ch))
    for x, y in BRACE:
        put(img, x, y + 1, "limewash", 3)
        put(img, x + 1, y + 1, "limewash", 4)
    for x, y in BRACE:
        put(img, x, y, "siding", 3)
        put(img, x + 1, y, "siding", 2)
    # the hat brim's dark underside: the end pixels go, so it does not butt the post
    put(img, 7, 97, "limewash", 4)
    put(img, 13, 97, "limewash", 5)


# ================================================================= 4: set consistency
DOOR_WEAR = [(x, 124, 3) for x in (22, 26)] + [(x, 124, 2) for x in (23, 24, 25)] + [(24, 125, 2)]
PLINTH_MOSS = [(4, 121, 3), (3, 122, 3), (4, 122, 2), (5, 122, 2)]


def lower_tiers(img):
    for x, y, s in DOOR_WEAR:
        put(img, x, y, "stone", s)
    for x, y, s in PLINTH_MOSS:
        if rs(img, x, y)[0] == "stone":
            put(img, x, y, "leaf", s)


# ================================================================= assemble
def carry(new, base, dst_old, gate=None):
    """dst_old plus every pixel where new differs from base and dst_old matched base."""
    out = dst_old.copy()
    diff = (new != base) & (dst_old == base)
    if gate:
        x0, x1, y0, y1 = gate
        diff[y0:y1 + 1, x0:x1 + 1] = False
    out[diff] = new[diff]
    return out


def main():
    os.makedirs(BUILD, exist_ok=True)
    old = {t: [load(stem + s + ".png") for s in SUFFIX] for t, (stem, _) in TIERS.items()}

    # the big barn roof, worked once and carried to the deluxe where its pixels are the same
    big0 = old["big"][0]
    roof = big0.copy()
    roof_courses(roof)
    mossed = roof.copy()
    moss(mossed)

    out = {}
    for t, (stem, gate) in TIERS.items():
        o = old[t]
        shared = o[0].copy()            # changes winter shares with summer
        if t in ("big", "deluxe"):
            shared = carry(roof, big0, shared)
        if t in ("base", "big"):
            left_bay(shared)
            lower_tiers(shared)
        else:
            deluxe(shared)
        summ = shared.copy()
        if t in ("big", "deluxe"):
            summ = carry(mossed, roof, summ)        # the roof moss stays summer only
        wint = carry(shared, o[0], o[1])
        if t == "deluxe":
            cap_shade(wint)
        opened = carry(summ, o[0], o[2], gate)
        w_open = carry(wint, o[1], o[3], gate)
        x0, x1, y0, y1 = gate
        for a, b in ((o[2], opened), (o[3], w_open)):
            assert (a[y0:y1 + 1, x0:x1 + 1] == b[y0:y1 + 1, x0:x1 + 1]).all(), "open gate touched"
        out[t] = (summ, wint, opened, w_open)

    for t, (stem, _) in TIERS.items():
        for img, s in zip(out[t], SUFFIX):
            px.write_indexed(img, os.path.join(HERE, stem + s + ".png"))
    print("wrote the twelve barn pictures")


if __name__ == "__main__":
    main()
