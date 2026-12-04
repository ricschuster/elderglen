#!/usr/bin/env python3
"""bodies-seed: the ten bodies of note 121, down idle, side by side (issue #1056 package 2d).

A proportions study, not game art yet. Writes one indexed PNG per layer into
art-source/people/bodies/: 10 down idle cells of 16 by 32 in a row (160 by 32), in the
order of BODIES below. Stacking the same cell of every layer back to front
(hair-short-back, body, boots, trousers, shirt, hair-short-front) gives the body.

One head for everyone (note 121, "The bodies"): the head pixels (rows 0 to 15 of the body
layer) and the short hair are copied from the approved player body (art-source/people/,
down idle cell) and moved up or down by the body's head offset only. Peoples differ below
the neck, plus small head marks drawn in the body layer (elf ears, a dwarf's heavier brow,
a wizard's longer nose). Feet stay on rows 29 to 31 for every body.

Clothes are drawn once per fit (tall, middle, short, broad); female and male of a fit share
them. The female shoulder is a per-body trim of two pixels a side (the sleeve top starts a
row lower and a column in), applied to whatever shirt the fit wears.

Proportions (rows of the 16 by 32 cell; middle is the approved human male):

| Body       | Head offset | Torso rows | Hips | Legs | Shoulders (cols) | Fit    |
| ---------- | ----------- | ---------- | ---- | ---- | ---------------- | ------ |
| human f, m | 0           | 6 (15-20)  | 3    | 4    | 14 (1-14)        | middle |
| elf f, m   | -1          | 5 (14-18)  | 3    | 6    | 12 (2-13)        | tall   |
| wizard f,m | 0           | 6 (15-20)  | 3    | 4    | 14 (1-14)        | middle |
| halfling   | +3          | 5 (18-22)  | 2    | 3    | 14 (1-14)        | short  |
| dwarf f, m | +2          | 6 (17-22)  | 2    | 3    | 16 (0-15)        | broad  |

Torso rows are the shirt (shoulder row to cuff row); hips are the belt-to-crotch rows
below the belt; legs count the trouser leg rows down to the ankle row; boots are 3 rows.
The female body takes the same rows (shared clothes) with sloped shoulders (the shoulder row
three pixels narrower a side), a lash pixel at the outer corner of each eye and a softer chin.

Seed rule (art-source/README.md): run once; a shape pass follows and then the PNGs are the
source. Refuses to write over existing PNGs without --force; --out writes elsewhere.
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 16, 32
OUT = os.path.join(HERE, "bodies")
LAYERS = ["hair-short-back", "body", "boots", "trousers", "shirt", "hair-short-front"]
RAMP = {"body": "skin", "boots": "wool", "trousers": "wool", "shirt": "cloth",
        "hair-short-front": "hair", "hair-short-back": "hair"}

# Fit: torso outline column L (R = 15 - L), shirt rows, hip rows (belt excluded, crotch
# included), leg rows (ankle row included), leg columns (left leg outline), and whether
# the head sits higher (negative) or lower.
FITS = {
    "middle": dict(L=3, torso=6, hips=3, legs=4, leg_x=(3, 9), leg_w=4),
    "tall": dict(L=4, torso=5, hips=3, legs=6, leg_x=(4, 8), leg_w=4),
    "short": dict(L=3, torso=5, hips=2, legs=3, leg_x=(3, 9), leg_w=4),
    "broad": dict(L=2, torso=6, hips=2, legs=3, leg_x=(3, 9), leg_w=4),
}
# (people, sex, fit, head offset, head mark)
PEOPLES = [("human", "middle", 0, None), ("elf", "tall", -1, "ears"),
           ("wizard", "middle", 0, "nose"), ("halfling", "short", 3, None),
           ("dwarf", "broad", 2, "brow")]
BODIES = [(p, s, fit, off, mark) for p, fit, off, mark in PEOPLES for s in ("f", "m")]


def load_approved():
    src = os.path.join(HERE, "..", "people")
    return {k: px.read_indexed(os.path.join(src, f"{k}.png"))[0:H, 0:W].copy()
            for k in LAYERS}


class Cell:
    def __init__(self, ramp):
        self.ramp = ramp
        self.a = np.zeros((H, W), np.uint8)

    def put(self, row, y, x0=0):
        for dx, ch in enumerate(row):
            x = x0 + dx
            if ch != "." and 0 <= x < W and 0 <= y < H:
                self.a[y, x] = px.INDEX_OF[(self.ramp, int(ch))]

    def dot(self, x, y, ch):
        if 0 <= x < W and 0 <= y < H:
            if ch == ".":
                self.a[y, x] = 0
            else:
                self.a[y, x] = px.INDEX_OF[(self.ramp, int(ch))]


def shift(a, dy):
    out = np.zeros_like(a)
    if dy >= 0:
        out[dy:] = a[:H - dy]
    else:
        out[:dy] = a[-dy:]
    return out


def shirt_and_hands(shirt, body, fit, top):
    """The plain shirt refitted: shoulder row with the collar V, torso with a sleeve each
    side (outline, fill), cuff on the last row, hands below the cuffs in the body layer."""
    L = fit["L"]
    R = W - 1 - L
    iw = R - L - 1
    a = (iw - 2) // 2 - 1  # collar side fill
    shirt.put("00" + "3" * a + "2.." + "2" + "3" * a + "00", top, L - 1)
    for i in range(1, fit["torso"]):
        y = top + i
        cuff = i == fit["torso"] - 1
        inner = ("4" + "3" * a + "22" + "3" * a + "2") if i == 1 else ("4" + "3" * (iw - 2) + "2")
        left = "0" + ("1" if cuff else "4") + "0"
        right = "0" + ("1" if cuff else "2") + "0"
        shirt.put(left + inner + right, y, L - 2)
    hy = top + fit["torso"]
    for dy, (lt, rt) in enumerate((("04", "30"), ("03", "20"), ("00", "00"))):
        body.put(lt, hy + dy, L - 2)
        body.put(rt, hy + dy, R + 1)


def trousers_and_boots(trousers, boots, fit, belt):
    L = fit["L"]
    R = W - 1 - L
    iw = R - L - 1
    b = (iw - 2) // 2
    trousers.put("0" + "1" * b + "44" + "1" * b + "0", belt, L)
    for i in range(1, fit["hips"] + 1):
        crotch = i == fit["hips"]
        mid = "4" + "3" * ((iw - 4) // 2) + "00" + "3" * ((iw - 4) // 2) + "2" if crotch \
            else "4" + "3" * (iw - 2) + "2"
        trousers.put("0" + mid + "0", belt + i, L)
    lx, rx = fit["leg_x"]
    y0 = belt + fit["hips"] + 1
    for y in range(y0, 29):
        ankle = y == 28
        trousers.put("0" + ("11" if ankle else "43") + "0", y, lx)
        trousers.put("0" + ("11" if ankle else "32") + "0", y, rx)
    for dy, (lt, rt) in enumerate((("0210", "0210"), ("0430", "0320"), ("0000", "0000"))):
        boots.put(lt, 29 + dy, lx)
        boots.put(rt, 29 + dy, rx)


def female_shoulders(shirt, body, fit, top):
    """Sloped, narrower shoulders: the shoulder row loses its outer two pixels a side and
    the outer sleeve column starts a row lower, so the line runs down to the arm. Three
    pixels a side, the same trim on every fit's shirt."""
    L = fit["L"]
    R = W - 1 - L
    for x in (L - 1, L, R, R + 1):
        shirt.dot(x, top, ".")
    shirt.dot(L + 1, top, "0")
    shirt.dot(R - 1, top, "0")
    shirt.dot(L - 2, top + 1, ".")
    shirt.dot(R + 2, top + 1, ".")
    shirt.dot(L - 1, top + 1, "0")
    shirt.dot(R + 1, top + 1, "0")


def female_face(body, off):
    """Lashes flicking up from each eye's outer corner and a chin a pixel narrower a side."""
    body.dot(4, 9 + off, "0")
    body.dot(11, 9 + off, "0")
    body.dot(4, 10 + off, "1")
    body.dot(11, 10 + off, "1")
    body.dot(3, 13 + off, ".")
    body.dot(12, 13 + off, ".")
    body.dot(4, 13 + off, "0")
    body.dot(11, 13 + off, "0")
    body.dot(4, 14 + off, ".")
    body.dot(11, 14 + off, ".")
    body.dot(5, 14 + off, "0")
    body.dot(10, 14 + off, "0")


def mark(body, kind, off):
    if kind == "ears":  # pointed ears sweeping up and out past the hair
        ear = [(0, 7, "0"), (0, 8, "0"), (1, 8, "4"), (0, 9, "0"), (1, 9, "4"), (1, 10, "0"),
               (2, 10, "4")]
        for x, y, ch in ear:
            body.dot(x, y + off, ch)
            body.dot(W - 1 - x, y + off, "0" if ch == "0" else "3")
    elif kind == "brow":  # a heavy brow ridge over the eyes, a broader nose
        for x in (4, 5, 6, 9, 10, 11):
            body.dot(x, 9 + off, "2")
        body.dot(6, 13 + off, "3")
        body.dot(9, 13 + off, "3")
    elif kind == "nose":  # a longer nose: a shade pixel above the mouth shade
        body.dot(8, 12 + off, "3")


def make(approved, people, sex, fit_name, off, kind):
    fit = FITS[fit_name]
    c = {k: Cell(RAMP[k]) for k in LAYERS}
    head = approved["body"].copy()
    head[16:] = 0  # hands are redrawn per fit
    c["body"].a = shift(head, off)
    c["hair-short-front"].a = shift(approved["hair-short-front"], off)
    c["hair-short-back"].a = shift(approved["hair-short-back"], off)
    top = 15 + off
    shirt_and_hands(c["shirt"], c["body"], fit, top)
    trousers_and_boots(c["trousers"], c["boots"], fit, top + fit["torso"])
    if kind:
        mark(c["body"], kind, off)
    if sex == "f":
        female_shoulders(c["shirt"], c["body"], fit, top)
        female_face(c["body"], off)
    return c


def build():
    approved = load_approved()
    sheets = {k: np.zeros((H, W * len(BODIES)), np.uint8) for k in LAYERS}
    for i, b in enumerate(BODIES):
        c = make(approved, *b)
        for k in LAYERS:
            sheets[k][:, i * W:(i + 1) * W] = c[k].a
    # the human male is the approved body, pixel for pixel
    for k in LAYERS:
        assert (sheets[k][:, W:2 * W] == approved[k]).all(), f"human m {k} drifted"
    return sheets


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="write over existing PNGs")
    ap.add_argument("--out", default=OUT, help="folder to write to (a trial)")
    a = ap.parse_args()
    sheets = build()
    os.makedirs(a.out, exist_ok=True)
    for k, s in sheets.items():
        p = os.path.join(a.out, f"{k}.png")
        if os.path.exists(p) and not a.force and a.out == OUT:
            sys.exit(f"{p} exists: the PNG is the source; --force to reseed")
        px.write_indexed(s, p)
    print(f"wrote {len(sheets)} layers to {a.out}")


if __name__ == "__main__":
    main()
