#!/usr/bin/env python3
"""acc-derive: the nine face items of note 121 (package A1) on the eleven other bodies.

Reads art-source/people/walk/human-m/acc-<id>.png (seeded by acc-seed.py; after the shape
pass, package A1b, edited by hand with px and the source) and writes acc-<id>.png for the
other ten adult bodies and the two child bodies:

  1. A translation per cell, measured from the eyes: the row of the body's upper iris pixel
     against the human male's in the same cell (down and side rows; the up row, which has no
     eyes, takes the down row's of the same frame), no sideways move (every body's eyes sit
     on the same columns). For the ten adult bodies this is asserted to equal hair-seed.py's
     `measure` from hair-short (0 for human and wizard, -3 for elves, +3 for halflings and
     dwarves); the children are +8.
  2. The elf ear cut (hair-seed.py's `measure`): the earring and the flower lose the pixels
     where the elf's pointed ear is, so the ear shows over them.
  3. A float check: every item piece (pixels joined side by side or corner to corner) must
     touch the body or the hair-short layers of its cell, so nothing hangs in the air.

The human male's sheets are read, never written. Rerun after any edit to them:
`python3 art-source/people/acc-derive.py`.
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


acc = _load("acc_seed", "acc-seed.py")
hs = _load("hair_seed", "hair-seed.py")
es = _load("eyes_split", "eyes-split.py")
px = acc.px
H, W = acc.H, acc.W
BODIES = es.BODIES
EAR_ITEMS = {"earring", "flower"}


def eye_rows(body):
    """{(row, frame): first row of the iris} for the down and side rows."""
    cs = acc.cells(acc.layer("eyes", body))
    return {k: int(np.nonzero(c)[0].min()) for k, c in cs.items() if c.any()}


def moves():
    ref = eye_rows(acc.REF)
    hair, _ = hs.measure()
    out = {}
    for body in BODIES:
        own = eye_rows(body)
        mv = {}
        for r in range(3):
            for f in range(4):
                k = (r if r < 2 else 0, f)
                mv[(r, f)] = (own[k] - ref[k], 0)
        if body in hair and mv != hair[body]:
            raise SystemExit(f"{body}: the eye translation differs from hair-short's")
        out[body] = mv
    return out


def pieces(m):
    """Connected pieces (8 neighbours) of a boolean mask, as lists of (y, x)."""
    seen = np.zeros_like(m)
    out = []
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]:
            continue
        stack, piece = [(y, x)], []
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            piece.append((cy, cx))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        out.append(piece)
    return out


def check_float(item, body, cs):
    under = [acc.cells(acc.layer(n, body)) for n in ("body", "eyes", "hair-short-front",
                                                     "hair-short-back")]
    for k, c in cs.items():
        head = np.zeros((H, W), bool)
        for u in under:
            head |= u[k] != 0
        near = head.copy()
        near[1:] |= head[:-1]
        near[:-1] |= head[1:]
        near[:, 1:] |= near[:, :-1].copy()
        near[:, :-1] |= near[:, 1:].copy()
        for p in pieces(c != 0):
            if not any(near[y, x] for y, x in p):
                raise SystemExit(f"{item} on {body} {k}: a piece at {p[0]} floats off the head")


def derive():
    mv = moves()
    _, ears = hs.measure()
    n = 0
    for item in acc.ORDER:
        src = acc.cells(acc.layer(f"acc-{item}", acc.REF))
        check_float(item, acc.REF, src)
        for body in BODIES:
            if body == acc.REF:
                continue
            out = {}
            for k, c in src.items():
                c = acc.shift(c, *mv[body][k], f"{item} on {body} {k}")
                if item in EAR_ITEMS and body in ears and ears[body][k].any():
                    c = np.where(ears[body][k], 0, c)
                out[k] = c
            check_float(item, body, out)
            px.write_indexed(acc.sheet(out), os.path.join(acc.WALK, body, f"acc-{item}.png"))
            n += 1
    print(f"derived {n} sheets: {len(acc.ORDER)} items on {len(BODIES) - 1} bodies from {acc.REF}")


if __name__ == "__main__":
    derive()
