#!/usr/bin/env python3
"""FROZEN: the PNGs in art-source/people/bodies/ carry the shape pass of 2026-12-04 (issue #1056,
package 2e-b: wizard neck and sloped shoulders, hand outlines, smoothed female sleeves, the
halfling belly, an elf leg gap). They are the source now. Do not rerun this seed, not even
with --force: it would erase that hand pass.

bodies-seed: the ten bodies of note 121, down idle, side by side (issue #1056 packages 2d, 2e).

A proportions study, not game art yet. Writes one indexed PNG per layer into
art-source/people/bodies/: 10 down idle cells of 16 by 36 (ruling 15) in a row (160 by 36),
in the order of BODIES below. Stacking the same cell of every layer back to front
(hair-short-back, body, boots, trousers, shirt, hair-short-front) gives the body.

One head for everyone (note 121, "The bodies"): the head pixels and the short hair are
copied from the approved player body (art-source/people/, down idle cell, put on the bottom
32 rows of the taller cell) and moved up or down by the body's head offset only. Peoples
differ below the neck, plus small head marks drawn in the body layer (elf ears, a dwarf's
heavier brow, a wizard's longer nose). Feet stay on rows 33 to 35 for every body.

Five fits (ruling 17): tall (elf), middle (human), lean (wizard), short (halfling), short
and broad (dwarf). Clothes are drawn once per fit; the female body of a fit takes a female
mask of them (ruling 18): sloped shoulders (three pixels narrower a side on the shoulder
row), the last two arm rows and the hands a pixel further out, the waist and hips a pixel
wider a side. The hands sit over the clothes (the clothes are masked under them).

Proportions (rows of the 16 by 36 cell; middle is the approved human male, 4 rows down;
head offset against the human, negative is up; hair top is the first hair row):

| Body       | Head | Hair top | Shirt rows | Belt | Hips | Legs | Shoulders | Hands (f) | Fit    |
| ---------- | ---- | -------- | ---------- | ---- | ---- | ---- | --------- | --------- | ------ |
| human f, m | 0    | 5        | 6 (19-24)  | 25   | 3    | 4    | 14 (1-14) | 2 (1)     | middle |
| elf f, m   | -3   | 2        | 6 (16-21)  | 22   | 3    | 7    | 12 (2-13) | 3 (2)     | tall   |
| wizard f,m | 0    | 5        | 6 (18-23)  | 24   | 3    | 5    | 12 (2-13) | 4 (3)     | lean   |
| halfling   | +3   | 8        | 5 (22-26)  | 27   | 2    | 3    | 14 (1-14) | 2-3 (1-2) | short  |
| dwarf f, m | +3   | 8        | 6 (22-27)  | 28   | 1    | 3    | 16 (0-15) | 2-3 (1-2) | broad  |

Shirt rows run from the shoulder row to the hem; hips are the rows below the belt down to
the crotch; legs count the trouser leg rows down to the ankle (row 32); boots are rows 33
to 35. Hands give the skin column of the left hand (male, female in brackets). The wizard
stoops: the shoulder row sits level with the chin (the shirt tucks behind it, no neck), the
torso narrows to 6 columns at the waist, the legs are 3 wide, and the sleeves run 2 rows past the hem,
so the hands hang on the thighs. The halfling's belly bows the torso out to 16 columns on
rows 24 and 25, lit in the middle, and hangs over the belt; halflings and dwarves have
2 pixel hands and 5 pixel boots. The dwarf's shoulders are the full 16 columns and taper
in to the hands. Female of every fit: lashes at the outer eye corners and a softer chin.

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

W, H = 16, 36
PAD = 4  # the approved 16 by 32 cell sits on the bottom rows (ruling 15)
OUT = os.path.join(HERE, "bodies")
LAYERS = ["hair-short-back", "body", "boots", "trousers", "shirt", "hair-short-front"]
RAMP = {"body": "skin", "boots": "wool", "trousers": "wool", "shirt": "cloth",
        "hair-short-front": "hair", "hair-short-back": "hair"}

# A fit, for the male body (the female body is derived, ruling 18):
#   off    head offset from the approved head's place in the 16 by 36 cell (rows 4 to 19)
#   top    shoulder row (the neck row; one row higher on the stooped wizard)
#   rows   per shirt row below the shoulder row: (torso outline col, sleeve outline col);
#          None as the torso col is a sleeve only row (long arms past the hem)
#   belly  shirt rows (index into rows) with the halfling's lit belly
#   hip    trouser outline col (belt and hip rows); hips: rows below the belt, crotch in
#   legs   (left leg col, right leg col, leg width); legs run down to the ankle on row 32
#   overhang  the belly hangs over the middle of the belt (halfling)
#   hand   hand width in skin pixels; boot: boot width; feet always on rows 33 to 35
FITS = {
    "middle": dict(off=0, top=19, rows=[(3, 1)] * 5, hip=3, hips=3, legs=(3, 9, 4),
                   hand=1, boot=4),
    "tall": dict(off=-3, top=16, rows=[(4, 2)] * 5, hip=4, hips=3, legs=(4, 8, 4),
                 hand=1, boot=4),
    "lean": dict(off=0, top=18, rows=[(4, 2)] * 3 + [(5, 3)] * 2 + [(None, 3)] * 2,
                 hip=5, hips=3, legs=(5, 8, 3), hand=1, boot=4),
    "short": dict(off=3, top=22, rows=[(3, 1), (2, 0), (2, 0), (3, 1)], belly=(1, 2),
                  hip=3, hips=2, legs=(3, 9, 4), hand=2, boot=5, overhang=True),
    "broad": dict(off=3, top=22, rows=[(2, 0)] * 3 + [(3, 1)] * 2, hip=3, hips=1,
                  legs=(3, 9, 4), hand=2, boot=5),
}
# (people, fit, head mark)
PEOPLES = [("human", "middle", None), ("elf", "tall", "ears"), ("wizard", "lean", "nose"),
           ("halfling", "short", None), ("dwarf", "broad", "brow")]
BODIES = [(p, s, fit, mark) for p, fit, mark in PEOPLES for s in ("f", "m")]


def load_approved():
    src = os.path.join(HERE, "..", "people")
    out = {}
    for k in LAYERS:
        a = np.zeros((H, W), np.uint8)
        a[PAD:] = px.read_indexed(os.path.join(src, f"{k}.png"))[0:32, 0:W]
        out[k] = a
    return out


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
            self.a[y, x] = 0 if ch == "." else px.INDEX_OF[(self.ramp, int(ch))]


def shift(a, dy):
    out = np.zeros_like(a)
    if dy >= 0:
        out[dy:] = a[:H - dy]
    else:
        out[:dy] = a[-dy:]
    return out


def female_rows(fit):
    """Ruling 18: the last two arm rows move a pixel out (the hands follow), and where a
    row has torso the torso widens with it, so the waist and hips widen a pixel."""
    rows = list(fit["rows"])
    for i in (len(rows) - 2, len(rows) - 1):
        t, s = rows[i]
        if s >= 1:
            rows[i] = (None if t is None else t - 1, s - 1)
    return rows


def shirt_and_hands(shirt, body, fit, rows, top):
    """The plain shirt refitted row by row: shoulder row with the collar V, torso rows with
    a sleeve each side (outline, fill, outline; the inner outline shared with the torso),
    the cuff on the last arm row, the hands below the cuffs in the body layer."""
    t0 = rows[0][0]
    iw = W - 2 * t0 - 2
    a = (iw - 2) // 2 - 1  # collar side fill
    shirt.put("00" + "3" * a + "2.." + "2" + "3" * a + "00", top, t0 - 1)
    belly = fit.get("belly", ())
    for i, (t, s) in enumerate(rows, start=1):
        y = top + i
        cuff = i == len(rows)
        if t is not None:
            iw = W - 2 * t - 2
            if i == 1:
                k = (iw - 2) // 2 - 1
                inner = "4" + "3" * k + "22" + "3" * k + "2"
            elif i - 1 in belly:  # the belly: lit in the middle, rounder than the chest
                k = (iw - 4) // 2
                inner = "4" + "3" * k + ("44" if i - 1 == belly[0] else "43") + "3" * k + "2"
            elif belly and i - 1 > belly[-1]:  # under the belly, in its shade
                inner = "4" + "3" + "2" * (iw - 4) + "3" + "2"
            else:
                inner = "4" + "3" * (iw - 2) + "2"
            shirt.put("0" + inner + "0", y, t)
        shirt.put("0" + ("1" if cuff else "4") + "0", y, s)
        shirt.put("0" + ("1" if cuff else "2") + "0", y, W - 3 - s)
    s = rows[-1][1]
    hy = top + len(rows) + 1
    hands = ((("04", "30"), ("03", "20"), ("00", "00")) if fit["hand"] == 1 else
             (("043", "340"), ("032", "230"), (".00", "00.")))
    for dy, (lt, rt) in enumerate(hands):
        body.put(lt, hy + dy, s)
        body.put(rt, hy + dy, W - len(rt) - s)


def trousers_and_boots(trousers, boots, fit, hip, belt):
    iw = W - 2 * hip - 2
    b = (iw - 2) // 2
    trousers.put("0" + "1" * b + "44" + "1" * b + "0", belt, hip)
    for i in range(1, fit["hips"] + 1):
        crotch = i == fit["hips"]
        k = (iw - 4) // 2
        mid = "4" + "3" * k + "00" + "3" * k + "2" if crotch else "4" + "3" * (iw - 2) + "2"
        trousers.put("0" + mid + "0", belt + i, hip)
    lx, rx, lw = fit["legs"]
    lpat = {4: ("0430", "0320", "0110"), 3: ("040", "020", "010")}[lw]
    for y in range(belt + fit["hips"] + 1, 33):
        ankle = y == 32
        trousers.put(lpat[2] if ankle else lpat[0], y, lx)
        trousers.put(lpat[2] if ankle else lpat[1], y, rx)
    bw = fit["boot"]
    if bw == 4:
        lb = rb = ("0210", "0430", "0000")
        rb = ("0210", "0320", "0000")
        bl, br = (lx, rx) if lw == 4 else (lx - 1, rx)
    else:  # broad feet: a pixel wider, out to the side
        lb = ("02210", "04330", "00000")
        rb = ("02210", "03320", "00000")
        bl, br = lx - 1, rx
    for dy in range(3):
        boots.put(lb[dy], 33 + dy, bl)
        boots.put(rb[dy], 33 + dy, br)


def female_shoulders(shirt, rows, top):
    """Sloped, narrower shoulders: the shoulder row loses its outer two pixels a side and
    the outer sleeve column starts a row lower, so the line runs down to the arm."""
    t = rows[0][0]
    r = W - 1 - t
    for x in (t - 1, t, r, r + 1):
        shirt.dot(x, top, ".")
    shirt.dot(t + 1, top, "0")
    shirt.dot(r - 1, top, "0")
    shirt.dot(t - 2, top + 1, ".")
    shirt.dot(r + 2, top + 1, ".")
    shirt.dot(t - 1, top + 1, "0")
    shirt.dot(r + 1, top + 1, "0")


def female_face(body, off):
    """Lashes flicking up from each eye's outer corner and a chin a pixel narrower a side."""
    for x, y, ch in ((4, 9, "0"), (11, 9, "0"), (4, 10, "1"), (11, 10, "1"), (3, 13, "."),
                     (12, 13, "."), (4, 13, "0"), (11, 13, "0"), (4, 14, "."), (11, 14, "."),
                     (5, 14, "0"), (10, 14, "0")):
        body.dot(x, y + off, ch)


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


def make(approved, people, sex, fit_name, kind):
    fit = FITS[fit_name]
    off = PAD + fit["off"]  # head rows, counted from the 16 by 32 approved cell
    c = {k: Cell(RAMP[k]) for k in LAYERS}
    head = approved["body"].copy()
    head[PAD + 16:] = 0  # hands are redrawn per fit
    c["body"].a = shift(head, fit["off"])
    c["hair-short-front"].a = shift(approved["hair-short-front"], fit["off"])
    c["hair-short-back"].a = shift(approved["hair-short-back"], fit["off"])
    rows = female_rows(fit) if sex == "f" else fit["rows"]
    top = fit["top"]
    shirt_and_hands(c["shirt"], c["body"], fit, rows, top)
    torso = sum(1 for t, _ in rows if t is not None) + 1
    hip = fit["hip"] - (1 if sex == "f" else 0)
    trousers_and_boots(c["trousers"], c["boots"], fit, hip, top + torso)
    if fit.get("overhang"):  # the halfling's belly hangs over the belt in the middle
        c["shirt"].put("022220", top + torso, 5)
    if kind:
        mark(c["body"], kind, off)
    if sex == "f":
        female_shoulders(c["shirt"], rows, top)
        female_face(c["body"], off)
    # the shirt tucks behind the chin (the stooped wizard), the hands sit over the clothes
    chin = off + 14
    head_px = c["body"].a.copy()
    head_px[chin + 1:] = 0
    c["shirt"].a[head_px > 0] = 0
    hands = c["body"].a.copy()
    hands[:off + 16] = 0
    for k in ("shirt", "trousers"):
        c[k].a[hands > 0] = 0
    return c


def build():
    approved = load_approved()
    sheets = {k: np.zeros((H, W * len(BODIES)), np.uint8) for k in LAYERS}
    for i, b in enumerate(BODIES):
        c = make(approved, *b)
        for k in LAYERS:
            sheets[k][:, i * W:(i + 1) * W] = c[k].a
    # the human male is the approved body, pixel for pixel, 4 rows down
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
