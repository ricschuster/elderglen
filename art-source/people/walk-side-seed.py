#!/usr/bin/env python3
"""FROZEN: the right rows (rows 36 to 71) of the sheets in art-source/people/walk/ carry the shape
pass of 2026-12-04 (issue #1056, package 3c: the wizard's stoop and thin legs, the dwarf's barrel
chest, the elf's ear on the head, the halfling's belly under the arm, broad cuffs, heel soles).
They are the source now. Do not rerun this seed into walk/, not even with --force: it refuses.

walk-side-seed: the right-facing walk row for the ten bodies of note 121 (issue #1056, 3b).

Fills the right row (rows 36 to 71) of the sheets that walk-seed.py wrote into
art-source/people/walk/<people>-<f|m>/; the down and up rows are read and written back
unchanged. Left is the right row mirrored in the game, so only right is drawn. A shape pass
(package 3c) follows, then the PNGs are the source and this seed is frozen.

Sources (read only):
  art-source/people/*.png         the approved player sheet (16 by 32 cells), the human male:
                                  its right row is the motion template (frames 0 idle, 1 step,
                                  2 pass, 3 step; a long stride with the back heel up, the
                                  hand swung back on 1 and forward on 3, a one row bob).
  art-source/people/bodies/*.png  the ten approved down idle cells: each body's head offset,
                                  torso top and belt row (the male of each fit, so both sexes
                                  of a fit share one side shape for the clothes).

The human male's right row is the approved sheet, 4 empty rows on top, pixel for pixel
(asserted). Every other body is the template frame by frame, rebuilt on its own shape:

  head     the hair and the head (body layer down to the neck) move by the head offset only,
           so hats and hair still fit; head marks go into the body layer: the elf's ear tip
           up and back past the hair, the dwarf's brow ridge and broader nose, the wizard's
           longer nose; female: a lash flick over the eye and a softer chin.
  rows     below the neck the template is resampled row band by row band onto the body:
           torso (template rows 19 to 24) onto torso top to belt, hips (3 rows) onto 3 (human,
           elf, wizard), 2 (halfling) or 1 (dwarf), legs onto the rest down to the boots; the
           boots (3 rows, 4 on a step frame) stay. On a step frame every band starts a row
           lower (the bob), as in the template.
  stride   on a step frame the legs spread or close with leg length: the feet move apart by
           STRIDE a side (elf 2, wizard 0 as its hips sit back, halfling and dwarf close by 1
           at the feet), and the lifted back foot rises by LIFT: elf 3 (one row above the
           template), human and wizard 2 (the template), halfling and dwarf 1 (the heel a row
           lower).
  fits     elf: torso and hips a column shallower, the long legs; wizard: lower torso back a
           pixel and hips and legs back two (head and shoulders forward), 3 pixel legs, the
           hand dropped 2 rows onto the thigh with the sleeve run on; halfling: the belly
           bulging 2 pixels forward over the belt (lit in the middle), the broad hand, the
           boot a pixel longer; dwarf: chest and hips a column deeper front and back, the
           broad hand, the longer boot; female: the swung hand a pixel further out.
  hands    as on the idle cells, the hands sit over the clothes (masked under them); where
           a hand moved off its template place the sleeve fills in.

Seed rule (art-source/README.md): run once; now frozen, it refuses to write into walk/ at all;
--out writes the whole sheets elsewhere (a trial). Never touches the down
and up rows.
"""
import argparse
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("walk_seed", os.path.join(HERE, "walk-seed.py"))
ws = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ws)
px = ws.px

W, H, PAD, LAYERS, BODIES, LIFT = ws.W, ws.H, ws.PAD, ws.LAYERS, ws.BODIES, ws.LIFT
RIGHT = ws.RIGHT
HIPS = {"human": 3, "elf": 3, "wizard": 3, "halfling": 2, "dwarf": 1}
STRIDE = {"human": 0, "elf": 2, "wizard": 0, "halfling": -1, "dwarf": -1}
SPLIT = 7  # on a step frame the back leg is left of this column, the front leg right of it
FRONT = 11  # the torso's front outline column in the template
T_TORSO, T_BELT, T_LEGS = 19, 25, 28  # template rows (36 cell, idle)


def sk(s):
    return px.INDEX_OF[("skin", s)]


def cl(s):
    return px.INDEX_OF[("cloth", s)]


def step(v):
    return px.STEP_OF[v] if v else None


def elastic(n, m, e):
    """Source indices for m rows out of n: row e repeated or dropped."""
    rows = list(range(n))
    if m > n:
        return rows[:e] + [e] * (m - n) + rows[e:]
    return rows[:e] + rows[e + n - m:]


def even(n, m):
    return [round(i * (n - 1) / (m - 1)) if m > 1 else 0 for i in range(m)]


def shape(cell):
    """Torso top and belt rows of a down idle cell."""
    tt = np.nonzero(cell["shirt"].any(axis=1))[0][0]
    belt = np.nonzero(cell["trousers"].any(axis=1))[0][0]
    return int(tt), int(belt)


def shift_cols(row, x0, x1, dx):
    """Shift row[x0:x1] by dx (in place, clipped)."""
    seg = row[x0:x1].copy()
    row[x0:x1] = 0
    for i, v in enumerate(seg):
        x = x0 + i + dx
        if v and 0 <= x < len(row):
            row[x] = v


def hand_box(body, y0):
    ys, xs = np.nonzero(body[y0:])
    return (y0 + ys.min(), y0 + ys.max(), xs.min(), xs.max()) if len(xs) else None


def side_frame(t, f, people, sex, off, tt, belt):
    """One right row cell for a body from the template cell t (36 rows)."""
    b = 1 if f in (1, 3) else 0
    split = 20 + b  # body rows above this are the head (with the neck)
    # --- head: hair and head on the head offset, plus the head marks -------------------
    head = {k: ws.shift(t[k], off) for k in ("hair-short-back", "hair-short-front")}
    hb = t["body"].copy()
    hb[split:] = 0
    hb = ws.shift(hb, off)
    r0 = PAD + off + b  # template row 0 of the 32 cell, in this cell

    def mark(r, x, v):
        if 0 <= r0 + r < H and 0 <= x < W:
            hb[r0 + r, x] = v

    pupil = t["body"][PAD + b + 10, 11]
    if people == "elf":
        for r, x, s in ((7, 0, 0), (8, 0, 0), (8, 1, 3), (9, 1, 0)):
            mark(r, x, sk(s))
    if people == "dwarf":
        for r, x, s in ((9, 12, 2), (9, 13, 0), (12, 13, 4), (12, 14, 0)):
            mark(r, x, sk(s))
    if people == "wizard":
        mark(11, 14, sk(4))
        mark(11, 15, sk(0))
    if sex == "f":
        mark(9, 13, pupil)
        mark(13, 13, 0)
        mark(13, 12, sk(0))
    # --- below the neck: resample the bands ----------------------------------------------
    low = {k: t[k].copy() for k in ("shirt", "trousers", "boots", "body")}
    low["body"][:split] = 0
    hips = HIPS[people]
    src = (list(range(T_TORSO + b, T_BELT + b)), list(range(T_BELT + b, T_LEGS + b)),
           list(range(T_LEGS + b, 33 if not b else 32)))
    dst_legs = (33 if not b else 32) - (belt + hips + b)
    picks = ([src[0][i] for i in elastic(6, belt - tt, 1)],
             [src[1][i] for i in elastic(3, hips, 1)],
             [src[2][i] for i in even(len(src[2]), dst_legs)])
    rows = [r for band in picks for r in band]
    y0 = tt + b
    lt = y0 + len(picks[0]) + len(picks[1])  # first leg row
    for k, a in low.items():
        out = np.zeros_like(a)
        out[y0:y0 + len(rows)] = a[rows]
        foot = 33 if not b else 32
        out[foot:] = a[foot:]
        low[k] = out
    legs = ("trousers", "boots")
    # --- stride and lift (step frames) -------------------------------------------------
    if b:
        s = STRIDE[people]
        for y in range(lt, H):
            k = round(s * (y - lt) / (H - 1 - lt)) if s > 0 else (s if y >= 32 else 0)
            if k:
                for name in legs:
                    shift_cols(low[name][y], 0, SPLIT, -k)
                    shift_cols(low[name][y], SPLIT, W, k)
        d = LIFT[people] - 2
        mid = lt + 1
        for name in legs:
            a = low[name]
            back = a[:, :SPLIT].copy()
            if d > 0:
                a[mid:H - d, :SPLIT] = back[mid + d:]
                a[H - d:, :SPLIT] = 0
            elif d < 0:
                a[mid - d:H - 1, :SPLIT] = back[mid:H - 1 + d]
    band = (y0, lt)  # torso and hips rows
    # --- fits --------------------------------------------------------------------------
    if people == "wizard":  # 3 pixel legs: drop the third pixel of each 4 pixel run
        tr = low["trousers"]
        for y in range(lt, H):
            for x0, x1 in ((0, SPLIT), (SPLIT, W)) if b else ((0, W),):
                xs = [x for x in range(x0, x1) if tr[y, x]]
                if len(xs) == 4 and xs[-1] - xs[0] == 3:
                    shift_cols(tr[y], xs[3], xs[3] + 1, -1)
    if people == "elf":  # a column shallower: drop column 9 of torso and hips
        for k in ("shirt", "trousers", "body"):
            for y in range(*band):
                shift_cols(low[k][y], 10, W, -1)
    if people == "dwarf":  # a column deeper at the back (column 5) and front (column 10)
        for k in ("shirt", "trousers", "body"):
            for y in range(*band):
                shift_cols(low[k][y], 0, 5, -1)
                low[k][y, 4] = low[k][y, 5]
                shift_cols(low[k][y], 11, W, 1)
                low[k][y, 11] = low[k][y, 10]
    if people == "wizard":  # stoop: lower torso back a pixel, hips and legs back two
        for k in low:
            for y in range(y0 + 3, H):
                shift_cols(low[k][y], 0, W, -1 if y < y0 + len(picks[0]) else -2)
    # --- hands -------------------------------------------------------------------------
    hb_low = low["body"]
    was_hand = hb_low > 0
    box = hand_box(hb_low, 0)
    if box and people == "wizard":  # the hand drops 2 rows onto the thigh
        hy0, hy1, hx0, hx1 = box
        sh = low["shirt"]
        cuff = sh[hy0 - 1, hx0:hx1 + 1].copy()
        sleeve = sh[hy0 - 2, hx0:hx1 + 1].copy()
        for i in range(2):
            sh[hy0 - 1 + i, hx0:hx1 + 1] = np.where(sleeve > 0, sleeve, sh[hy0 - 1 + i, hx0:hx1 + 1])
        sh[hy0 + 1, hx0:hx1 + 1] = np.where(cuff > 0, cuff, sh[hy0 + 1, hx0:hx1 + 1])
        low["body"] = hb_low = ws.shift(hb_low, 2)
        box = hand_box(hb_low, 0)
    if box and sex == "f" and b:  # the swung hand a pixel further out
        hy0, hy1, hx0, hx1 = box
        dx = -1 if (hx0 + hx1) / 2 < 7.5 else 1
        for y in range(hy0, hy1 + 1):
            shift_cols(hb_low[y], 0, W, dx)
        box = hand_box(hb_low, 0)
    if box and people in ("halfling", "dwarf"):  # the broad hand: a column wider
        hy0, hy1, hx0, hx1 = box
        for y in range(hy0, hy1 + 1):
            shift_cols(hb_low[y], hx0 + 1, W, 1)
            if hb_low[y, hx0 + 2]:
                hb_low[y, hx0 + 1] = hb_low[y, hx0 + 2]
    if people == "halfling":  # the belly over the belt, lit in the middle
        sh = low["shirt"]
        for dy, w in ((2, 1), (3, 2), (4, 2)):
            y = y0 + dy
            for x in range(FRONT, FRONT + w + 1):
                v = cl(0) if x == FRONT + w else (cl(4) if dy == 3 and x == FRONT else cl(3))
                free = sh[y, x] == 0 or (x == FRONT and step(sh[y, x]) == 0)
                if hb_low[y, x] == 0 and free:
                    sh[y, x] = v
        y = y0 + len(picks[0])  # the belt: the belly hangs over its front
        for x in range(FRONT - 2, FRONT + 2):
            if hb_low[y, x] == 0:
                sh[y, x] = cl(0) if x == FRONT + 1 else cl(2)
    if people in ("halfling", "dwarf"):  # the boot a pixel longer at the toe
        bo = low["boots"]
        for y in range(H):
            for x0, x1 in ((0, SPLIT), (SPLIT, W)) if b else ((0, W),):
                xs = [x for x in range(x0, x1) if bo[y, x]]
                if len(xs) >= 3:
                    shift_cols(bo[y], xs[-1], W, 1)
                    bo[y, xs[-1]] = bo[y, xs[-2]]
    # where a hand moved away the sleeve runs on (the clothes were masked under it)
    hole = was_hand & (low["body"] == 0) & (low["shirt"] == 0) & (low["trousers"] == 0)
    low["shirt"][hole] = cl(3)
    # --- merge -------------------------------------------------------------------------
    c = dict(head)
    c["body"] = np.where(hb_low > 0, hb_low, hb)
    for k in ("shirt", "trousers", "boots"):
        c[k] = low[k]
    for k in ("shirt", "trousers"):
        c[k][hb_low > 0] = 0
    return c


def build(src):
    tmpl = ws.load_template()
    bodies = ws.load_bodies()
    males = {p: bodies[i] for i, (p, s) in enumerate(BODIES) if s == "m"}
    sheets = {}
    for (people, sex), cell in zip(BODIES, bodies):
        name = f"{people}-{sex}"
        sheet = {k: px.read_indexed(os.path.join(src, name, f"{k}.png")) for k in LAYERS}
        off = ws.head_offset(cell, tmpl)
        tt, belt = shape(males[people])
        for f in range(4):
            t = {k: tmpl[k][(RIGHT, f)] for k in LAYERS}
            c = side_frame(t, f, people, sex, off, tt, belt)
            if name == "human-m":
                drift = sum(int((c[k] != t[k]).sum()) for k in LAYERS)
                assert drift == 0, f"human m right frame {f}: the rules drift by {drift}"
                c = t
            for k in LAYERS:
                sheet[k][RIGHT * H:(RIGHT + 1) * H, f * W:(f + 1) * W] = c[k]
        sheets[name] = sheet
    for k in LAYERS:
        for f in range(4):
            got = sheets["human-m"][k][RIGHT * H:(RIGHT + 1) * H, f * W:(f + 1) * W]
            assert (got == tmpl[k][(RIGHT, f)]).all() and not got[:PAD].any(), f"human m {k}"
    return sheets


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="ignored: the seed is frozen")
    ap.add_argument("--out", default=ws.OUT, help="folder to write to (a trial)")
    a = ap.parse_args()
    before = {n: {k: px.read_indexed(os.path.join(ws.OUT, n, f"{k}.png")) for k in LAYERS}
              for n in (f"{p}-{s}" for p, s in BODIES)}
    if a.out == ws.OUT:
        sys.exit("walk-side-seed is FROZEN: the right rows in walk/ carry the shape pass (3c) and "
                 "are the source; it refuses even with --force (--out writes a trial elsewhere)")
    sheets = build(ws.OUT)
    n = 0
    for name, layers in sheets.items():
        d = os.path.join(a.out, name)
        os.makedirs(d, exist_ok=True)
        for k, s in layers.items():
            keep = np.ones(s.shape[0], bool)
            keep[RIGHT * H:(RIGHT + 1) * H] = False
            assert (s[keep] == before[name][k][keep]).all(), f"{name} {k}: down or up changed"
            px.write_indexed(s, os.path.join(d, f"{k}.png"))
            n += 1
    print(f"wrote the right row into {n} sheets for {len(sheets)} bodies in {a.out}")


if __name__ == "__main__":
    main()
