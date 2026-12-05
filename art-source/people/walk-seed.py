#!/usr/bin/env python3
"""FROZEN: the down and up rows of the sheets in art-source/people/walk/ carry the shape pass of
2026-12-04 (issue #1056, package 3d: the wizard's legs apart, the dwarf's hands clear of the boots).
They are the source now. Do not rerun this seed into walk/, not even with --force: it refuses.

walk-seed: the down and up walk rows for the ten bodies of note 121 (issue #1056, package 3a).

Writes one indexed sheet per layer for each body into art-source/people/walk/<people>-<f|m>/:
64 by 108, four frames by three rows of 16 by 36 cells (ruling 15), rows down, right and up,
the same layers and ramps as the sources. This package fills the down and up rows; the right
row stays empty (package 3b draws it). A shape pass (package 3c) follows, then the PNGs are the
source and this seed is frozen.

Sources (read only):
  art-source/people/*.png         the approved player sheet (16 by 32 cells), the human male:
                                  the motion template. Frames: 0 idle, 1 step (left foot
                                  lifted), 2 pass (the idle again), 3 step (right foot lifted).
  art-source/people/bodies/*.png  the ten approved, hand-shaped down idle cells (order of
                                  BODIES in bodies-seed.py): the shape of each body.

The human male's down and up rows are the approved sheet, 4 empty rows on top, pixel for
pixel (asserted). Every other body gets the template's motion on its own shape:

  bob      on a step frame everything above the legs (head, hair, shirt, belt and hips)
           drops a row; the head moves with the body only, so hats and hair still fit.
  legs     the planted leg loses its top leg row (the hips came down onto it); the lifted
           leg keeps its bottom rows up to the ankle and its boot rises by LIFT: 2 for
           human and wizard, 3 for the elf's long legs, 1 for halfling and dwarf.
  arms     the arm on the lifted side shortens by SWING rows above the cuff (the cuff and
           hand rise), the other lengthens by SWING (a sleeve row repeated, the cuff and hand
           drop), so the hands swing 4 pixels apart, as in the template. Each body keeps its
           own sleeve and hand shape: female sleeves stepping out, the wizard's sleeves past
           the hem and hands on the thighs, the 2 pixel hands of halfling and dwarf.
  up row   the back view: the template's back of head and back hair on the body's head
           offset, the elf's ear tips copied past the hair, the collar V and the belt
           buckle filled, the halfling's belly light and its overhang over the belt dropped
           (the silhouette stays as the down idle). The wizard's collar fills behind the
           neck, so the head sits low between the shoulders. As in the template the arms
           swing the other way round on the up row (the hand on the lifted side drops).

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
PAD = 4  # the approved 16 by 32 cells sit on the bottom rows (ruling 15)
OUT = os.path.join(HERE, "walk")
LAYERS = ["hair-short-back", "body", "boots", "trousers", "shirt", "hair-short-front"]
PEOPLES = ["human", "elf", "wizard", "halfling", "dwarf"]
BODIES = [(p, s) for p in PEOPLES for s in ("f", "m")]
LIFT = {"human": 2, "elf": 3, "wizard": 2, "halfling": 1, "dwarf": 1}
SWING = 2  # rows each arm shortens or lengthens: the hands end 4 pixels apart
BOB = 1
HEAD_ROWS = PAD + 16  # rows of the shared head (with the neck) in an idle cell, offset 0
DOWN, RIGHT, UP = 0, 1, 2


def idx(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def load_template():
    """The approved sheet as {layer: {(row, frame): 36 by 16 cell}}."""
    out = {}
    for k in LAYERS:
        a = px.read_indexed(os.path.join(HERE, f"{k}.png"))
        cells = {}
        for r in range(3):
            for f in range(4):
                c = np.zeros((H, W), np.uint8)
                c[PAD:] = a[r * 32:(r + 1) * 32, f * W:(f + 1) * W]
                cells[(r, f)] = c
        out[k] = cells
    return out


def load_bodies():
    strips = {k: px.read_indexed(os.path.join(HERE, "bodies", f"{k}.png")) for k in LAYERS}
    return [{k: s[:, i * W:(i + 1) * W].copy() for k, s in strips.items()}
            for i in range(len(BODIES))]


def shift(a, dy):
    out = np.zeros_like(a)
    if dy > 0:
        out[dy:] = a[:-dy]
    elif dy < 0:
        out[:dy] = a[-dy:]
    else:
        out[:] = a
    return out


def head_offset(cell, tmpl):
    hair = tmpl["hair-short-front"][(DOWN, 0)]
    for dy in range(-6, 7):
        if (shift(hair, dy) == cell["hair-short-front"]).all():
            return dy
    raise SystemExit("no head offset found: the hair moved")


# --- the back view -------------------------------------------------------------------------

def back_view(cell, tmpl, people, off):
    """The up idle cell from the down idle cell (see the docstring, "up row")."""
    c = {k: v.copy() for k, v in cell.items()}
    rows = HEAD_ROWS + off
    t_down = shift(tmpl["body"][(DOWN, 0)], off)
    t_down[rows:] = 0
    t_up = shift(tmpl["body"][(UP, 0)], off)
    t_up[rows:] = 0
    head = c["body"].copy()
    head[rows:] = 0
    ears = (head > 0) & (t_down == 0)  # the elf's ears, past the head's outline
    body = c["body"].copy()
    body[:rows] = 0
    body[:rows][t_up[:rows] > 0] = t_up[:rows][t_up[:rows] > 0]
    body[ears] = head[ears]
    c["body"] = body
    for k in ("hair-short-front", "hair-short-back"):
        c[k] = shift(tmpl[k][(UP, 0)], off)
    shirt = c["shirt"]
    ys = np.nonzero(shirt.any(axis=1))[0]
    top = ys[0]
    fill = idx("cloth", 3)
    for y in (top, top + 1):  # the collar V (and the neck behind it) becomes cloth
        for x in range(5, 11):
            v = shirt[y, x]
            if v == 0 or px.STEP_OF[v] == 2:
                shirt[y, x] = fill
    tr = c["trousers"]
    belt = np.nonzero(tr.any(axis=1))[0][0]
    for x in range(W):  # no buckle at the back
        if tr[belt, x] and px.STEP_OF[tr[belt, x]] == 4:
            tr[belt, x] = idx("wool", 1)
    if people == "halfling":  # no belly light or overhang from behind
        for y in range(top + 2, belt):
            for x in range(5, 11):
                if shirt[y, x] and px.STEP_OF[shirt[y, x]] in (2, 4):
                    shirt[y, x] = fill
        shirt[belt:, 4:12] = 0
    return c


# --- the walk -----------------------------------------------------------------------------

def leg_top(tr):
    """First leg row: the first row with the legs apart, else (the wizard's legs touch) the
    first row of the run of rows equal to row 31."""
    belt = np.nonzero(tr.any(axis=1))[0][0]
    for y in range(belt + 1, 32):
        if tr[y, 7] == 0 and tr[y, 8] == 0 and tr[y].any():
            return y
    y = 31
    while (tr[y - 1] == tr[31]).all():
        y -= 1
    return y


def strip(row):
    """Columns of the sleeve on the left of a shirt row: from the outer outline up to the
    torso's outline (not included), or with it when the row is sleeve only."""
    xs = np.nonzero(row[:8])[0]
    if len(xs) == 0:
        return None
    p0 = xs[0]
    for p1 in range(p0 + 1, 8):
        if row[p1] and px.STEP_OF[row[p1]] == 0:
            only = p1 + 1 >= 8 or row[p1 + 1] == 0
            return p0, (p1 + 1 if only else p1), only
    return None


def cuff_row(shirt):
    for y in range(H - 1, -1, -1):
        if any(shirt[y, x] and px.STEP_OF[shirt[y, x]] == 1 for x in range(6)):
            return y
    raise SystemExit("no cuff")


def move_arm(shirt, trousers, body, chin, d):
    """Left arm only (the caller mirrors): d < 0 shortens the sleeve by -d rows above the
    cuff, d > 0 lengthens it by d rows; the hand under the cuff moves with it."""
    cy = cuff_row(shirt)
    a, b, only = strip(shirt[cy])
    cuff = shirt[cy, a:b].copy()
    hand = body.copy()
    hand[:chin] = 0
    hand[:, 8:] = 0
    body[hand > 0] = 0
    if d < 0:
        for y in range(cy + d + 1, cy + 1):
            s = strip(shirt[y])
            if s:
                shirt[y, s[0]:s[1]] = 0
        y = cy + d
        s = strip(shirt[y])
        a2, b2, only2 = s
        shirt[y, a2:b2] = 0
        new = [idx("cloth", 1)] * (b2 - a2)
        new[0] = idx("cloth", 0)
        if only2:
            new[-1] = idx("cloth", 0)
        shirt[y, a2:b2] = new
    else:
        # the sleeve runs on at the cuff's columns, its fill taken from the row above
        above = shirt[cy - 1, :8]
        fills = [v for v in above if v and px.STEP_OF[v] not in (0, 1)]
        fill = fills[0] if fills else idx("cloth", 2)
        sleeve = np.array([fill if v and px.STEP_OF[v] == 1 else v for v in cuff], np.uint8)
        shirt[cy, a:b] = 0
        for i in range(d + 1):
            y = cy + i
            shirt[y, a:b] = sleeve if i < d else cuff
            # below the torso the sleeve closes its own inner side (unless the trousers do)
            if not only and b < 8 and shirt[y, b] == 0 and trousers[y, b] == 0:
                shirt[y, b] = idx("cloth", 0)
    moved = shift(hand, d)
    body[moved > 0] = moved[moved > 0]


def mirror(c):
    return {k: v[:, ::-1].copy() for k, v in c.items()}


def walk_frame(idle, people, lift_left, up_left_hand):
    """One step frame: left foot lifted when lift_left, else the right; the left hand rises
    when up_left_hand, else it drops (the other hand does the opposite)."""
    c = {k: v.copy() for k, v in idle.items()}
    lift = LIFT[people]
    head_end = np.nonzero(~idle["body"].any(axis=1))[0]
    chin = [y for y in head_end if y > 4 and idle["body"][:y].any()][0]  # first empty row
    tr = idle["trousers"]
    lt = leg_top(tr)
    # legs: built on the idle rows, then the bob drops everything above them
    upper = tr.copy()
    upper[lt:] = 0
    new_tr = shift(upper, BOB)
    boots = idle["boots"].copy()
    half = (slice(None, 8), slice(8, None))
    for side, cols in enumerate(half):
        lifted = (side == 0) == lift_left
        if not lifted:
            new_tr[lt + 1:33, cols] = tr[lt + 1:33, cols]
        else:
            n = 32 - lift - lt
            if n > 0:
                new_tr[33 - lift - n:33 - lift, cols] = tr[33 - n:33, cols]
            b = np.zeros((H, 8), np.uint8)
            b[:] = boots[:, cols]
            boots[:, cols] = shift(b, -lift)
    c["trousers"] = new_tr
    c["boots"] = boots
    for k in ("hair-short-back", "hair-short-front", "shirt"):
        c[k] = shift(idle[k], BOB)
    c["body"] = shift(idle["body"], BOB)
    chin += BOB
    # arms: left as is, the right on the mirrored cell
    d = -SWING if up_left_hand else SWING
    move_arm(c["shirt"], c["trousers"], c["body"], chin, d)
    m = mirror(c)
    move_arm(m["shirt"], m["trousers"], m["body"], chin, -d)
    c = mirror(m)
    # the hands sit over the clothes, as on the idle cell
    hands = c["body"].copy()
    hands[:chin] = 0
    for k in ("shirt", "trousers"):
        c[k][hands > 0] = 0
    return c


def build_body(cell, people, tmpl):
    off = head_offset(cell, tmpl)
    up = back_view(cell, tmpl, people, off)
    sheet = {k: np.zeros((3 * H, 4 * W), np.uint8) for k in LAYERS}

    def put(r, f, c):
        for k in LAYERS:
            sheet[k][r * H:(r + 1) * H, f * W:(f + 1) * W] = c[k]

    put(DOWN, 0, cell)
    put(DOWN, 1, walk_frame(cell, people, True, True))
    put(DOWN, 2, cell)
    put(DOWN, 3, walk_frame(cell, people, False, False))
    put(UP, 0, up)
    put(UP, 1, walk_frame(up, people, True, False))
    put(UP, 2, up)
    put(UP, 3, walk_frame(up, people, False, True))
    return sheet


def build():
    tmpl = load_template()
    bodies = load_bodies()
    out = {}
    for (people, sex), cell in zip(BODIES, bodies):
        sheet = build_body(cell, people, tmpl)
        if (people, sex) == ("human", "m"):
            # the approved sheet itself, pixel for pixel; report how close the rules come
            drift = 0
            for k in LAYERS:
                for r in (DOWN, UP):
                    for f in range(4):
                        t = tmpl[k][(r, f)]
                        drift += int((sheet[k][r * H:(r + 1) * H, f * W:(f + 1) * W] != t).sum())
                        sheet[k][r * H:(r + 1) * H, f * W:(f + 1) * W] = t
            print(f"human m: the rules differ from the approved sheet in {drift} pixels")
        out[f"{people}-{sex}"] = sheet
    # down frame 0 is the approved idle cell; the human male is the approved sheet
    for (people, sex), cell in zip(BODIES, bodies):
        for k in LAYERS:
            assert (out[f"{people}-{sex}"][k][0:H, 0:W] == cell[k]).all(), f"{people} {sex} {k}"
    for k in LAYERS:
        for r in (DOWN, UP):
            for f in range(4):
                got = out["human-m"][k][r * H:(r + 1) * H, f * W:(f + 1) * W]
                assert (got == tmpl[k][(r, f)]).all(), f"human m {k} drifted"
                assert not got[:PAD].any()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="write over existing PNGs")
    ap.add_argument("--out", default=OUT, help="folder to write to (a trial)")
    a = ap.parse_args()
    if os.path.abspath(a.out) == os.path.abspath(OUT):
        sys.exit("walk-seed is FROZEN: the down and up rows in walk/ carry the shape pass (3d) and "
                 "are the source; it refuses even with --force (--out writes a trial elsewhere)")
    sheets = build()
    n = 0
    for name, layers in sheets.items():
        d = os.path.join(a.out, name)
        os.makedirs(d, exist_ok=True)
        for k, s in layers.items():
            p = os.path.join(d, f"{k}.png")
            if os.path.exists(p) and not a.force and a.out == OUT:
                sys.exit(f"{p} exists: the PNG is the source; --force to reseed")
            px.write_indexed(s, p)
            n += 1
    print(f"wrote {n} sheets for {len(sheets)} bodies to {a.out}")


if __name__ == "__main__":
    main()
