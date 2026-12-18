#!/usr/bin/env python3
"""barn-deluxe-review-fix: the F2Dr review fixes on the deluxe barn (note 137), reproducible.

Reads the F2Db pictures at commit f9299c7a with `git show` (so a rerun never applies the fixes
twice) and writes objects/barn-deluxe.png, barn-deluxe-winter.png, barn-deluxe-open.png and
barn-deluxe-open-winter.png. Size 112 by 128, anchor (56, 127), palette, the people door (x 17
to 31, rows 91 to 123), the gate rect (x 38 to 73), the roof and the cross gable unchanged.

  1. Stone end wall: the dressed stone was flat faces of stone 4 (the palest step) with a shade
     column and row, so the bay read as pale tiles, lighter than the cottage chimney and plinth
     it should match. Every stone is now shaded in the chimney's own way, the stone grid and
     joints kept: a lit top row, a body a step down, a shade column at the right and a shade
     row at the foot of tall stones. Dressed stone (quoins, jambs, lintel, base blocks): top 4,
     body 3, shade 2, the quoins with a lit left arris of 4 on the corner. Rubble: top 3, body
     2, a dark foot corner of 1 on stones three rows tall, so it reads as small stones a step
     under the dressed work, not as joint coloured gaps.
  2. Winter wall: the drift (rows 114 to 116) sat on the wall stones above the plinth and read
     as a floating band, and the left bay had lost the plinth's own top and foot snow, which the
     right bay keeps. The drift and the flecks on the joint rows (x 7 and 13 at row 95, the
     right base block at row 116) are gone; the plinth's top and foot snow come from the big
     barn's winter, as on the right. The lintel cap and the hat's crown snow stay.
  3. Vane: the barbed head and the square swallowtail were the same size and read as a wrench
     or a bone. Now an arrow: a longer head pointing west, a lit tail
     plate with a swallowtail notch, the spindle and ball on the cupola's axis.
  4. Cupola: a cast shadow from the cap's right hip onto the roof (2 px, as under the body), so
     the snow cap stands off the blanket in winter and the cap off the shingles in summer.
  5. Open pictures: every changed pixel of the closed pictures copied onto the F2Db open ones,
     so they share everything but the gate.

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/barn-deluxe-review-fix.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 112, 128
NAMES = ("barn-deluxe.png", "barn-deluxe-winter.png", "barn-deluxe-open.png",
         "barn-deluxe-open-winter.png")
BUILD = os.path.join(HERE, "..", "build")
REV = "f9299c7a"            # the F2Db pictures
BIG_REV = "a660ebaa"        # the F2Bh big barn (its winter plinth snow)


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    if not (0 <= x < W and 0 <= y < H):
        return (None, -1)
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


def load(rev, name):
    raw = subprocess.run(["git", "show", f"{rev}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(BUILD, f"f2Dr-src-{rev}-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path).copy()


# ================================================================= 1: stone end wall
WX0, WX1, WY0, WY1 = 3, 34, 84, 122      # the wall's stones (the outline column x 3 skipped)
DOOR = (17, 31, 91, 123)
PLINTH = (2, 10, 117, 123)


def in_box(x, y, box):
    x0, x1, y0, y1 = box
    return x0 <= x <= x1 and y0 <= y <= y1


def stones(img):
    """4-connected runs of stone steps 2 to 4 in the wall: (pixels, dressed)."""
    seen, out = set(), []
    for y in range(WY0, WY1 + 1):
        for x in range(WX0 + 1, WX1 + 1):
            if (x, y) in seen or in_box(x, y, DOOR) or in_box(x, y, PLINTH):
                continue
            r, s = rs(img, x, y)
            if r != "stone" or s < 2:
                continue
            comp, todo = [], [(x, y)]
            seen.add((x, y))
            while todo:
                p = todo.pop()
                comp.append(p)
                px_, py_ = p
                for q in ((px_ + 1, py_), (px_ - 1, py_), (px_, py_ + 1), (px_, py_ - 1)):
                    qx, qy = q
                    if q in seen or not (WX0 < qx <= WX1 and WY0 <= qy <= WY1):
                        continue
                    if in_box(qx, qy, DOOR) or in_box(qx, qy, PLINTH):
                        continue
                    qr, qs = rs(img, qx, qy)
                    if qr == "stone" and qs >= 2:
                        seen.add(q)
                        todo.append(q)
            dressed = any(rs(img, a, b)[1] == 4 for a, b in comp)
            out.append((comp, dressed))
    return out


def shade_wall(img):
    for comp, dressed in stones(img):
        xs = [p[0] for p in comp]
        ys = [p[1] for p in comp]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        h, w = y1 - y0 + 1, x1 - x0 + 1
        quoin = dressed and x0 == 4
        for x, y in comp:
            if dressed:
                s = 3
                if y == y0:
                    s = 4 if (x < x1 or w == 1) else 3
                elif quoin and x == x0:
                    s = 4
                elif h >= 3 and y == y1:
                    s = 2
                elif x == x1 and w >= 3:
                    s = 2
            else:
                s = 2
                if y == y0:
                    s = 3 if (x < x1 or w == 1) else 2
                elif h >= 3 and y == y1 and x == x1:
                    s = 1
            img[y, x] = c("stone", s)


# ================================================================= 2: winter wall
OLD_FLECKS = [(x, 116) for x in (32, 33, 34)] + [(7, 95), (13, 95)]
LINTEL_SNOW = ([(x, 86, 7) for x in range(10, 35)]
               + [(x, 85, 7) for x in (12, 13, 14, 21, 22, 23, 24, 30, 31)]
               + [(x, 85, 6) for x in (11, 15, 20, 25, 29, 32)])
HAT_SNOW = [(9, 91, 6), (11, 91, 7)]


def winter_wall(wint, summ, big_w):
    # the wall back to the fixed summer stones, then only the snow that sits on a ledge
    for y in range(83, 124):
        for x in range(2, 35):
            if in_box(x, y, DOOR):
                continue
            wint[y, x] = summ[y, x]
    for x, y, s in LINTEL_SNOW + HAT_SNOW:
        wint[y, x] = c("lawn", s)
    # the plinth's top and foot snow from the big barn's winter (the same plinth)
    for x, y in ([(x, 117) for x in range(2, 11)]
                 + [(x, y) for y in (122, 123) for x in range(2, 17)]):
        if rs(big_w, x, y)[0] == "lawn":
            wint[y, x] = big_w[y, x]


# ================================================================= 3, 4: vane and cap shadow
VX0 = 47
VANE = [
    #  47   52   57   62
    "....v.......vvvv..",    # 0  head barb, the tail plate
    "..vvvvvvvvvvVVv...",    # 1  the point at x 49, the shaft, the plate lit, a notch at x 62
    "....v...vv..vvvv..",    # 2  head barb, spindle, the tail plate
    ".......vVvv.......",    # 3  ball
]
VANE_CODE = {"v": ("silver", 1), "V": ("silver", 3)}
CAP_SHADE = [(64, 9), (65, 9), (65, 10), (66, 10)]


def vane(img):
    for y in range(0, 4):
        for x in range(44, 68):
            if rs(img, x, y)[0] == "silver":
                img[y, x] = 0
    for dy, row in enumerate(VANE):
        for dx, ch in enumerate(row):
            if ch != ".":
                img[dy, VX0 + dx] = c(*VANE_CODE[ch])


def cap_shade(img):
    for x, y in CAP_SHADE:
        r, s = rs(img, x, y)
        if r in ("bark", "lawn"):
            img[y, x] = c(r, max(0, s - 2))


def main():
    os.makedirs(BUILD, exist_ok=True)
    old = [load(REV, n) for n in NAMES]
    big_w = load(BIG_REV, "barn-big-winter.png")

    summ = old[0].copy()
    shade_wall(summ)
    vane(summ)
    cap_shade(summ)

    wint = old[1].copy()
    winter_wall(wint, summ, big_w)
    for x, y in OLD_FLECKS:
        if rs(wint, x, y)[0] == "lawn":
            wint[y, x] = summ[y, x]
    vane(wint)
    cap_shade(wint)

    opened, w_open = old[2].copy(), old[3].copy()
    for new, base, dst in ((summ, old[0], opened), (wint, old[1], w_open)):
        diff = new != base
        assert not diff[82:124, 38:74].any(), "a fix touched the gate"
        dst[diff] = new[diff]

    for img, name in zip((summ, wint, opened, w_open), NAMES):
        px.write_indexed(img, os.path.join(HERE, name))
    print("wrote objects/" + ", ".join(NAMES))


if __name__ == "__main__":
    main()
