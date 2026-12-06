#!/usr/bin/env python3
"""beard-derive: the six facial hair items of note 121 (package A2) on the eleven other bodies.

Reads art-source/people/walk/human-m/acc-<id>.png (seeded by beard-seed.py; after the shape
pass, package A2b, edited by hand) and writes acc-<id>.png for the other bodies, by the same
per cell translation as the face items (acc-derive.py `moves`, measured from the eyes), the
elf ear cut on the sideburns, and the float check (every piece touches the head). The child
bodies get them too, for the sheet set to be complete; no villager child wears one.
Rerun after any edit to the human male's sheets: `python3 art-source/people/beard-derive.py`.
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


seed = _load("beard_seed", "beard-seed.py")
der = _load("acc_derive", "acc-derive.py")
acc, hs, px = seed.acc, der.hs, seed.px
EAR_ITEMS = {"sideburns"}


def trim(c, limit):
    """A long beard must not cross the shirt hem (the belt rows) on a short body: drop the
    excess rows just above the last two (the tip and tie), so the taper keeps its end."""
    rows = [int(y) for y in acc.np.nonzero(c.any(axis=1))[0]]
    excess = rows[-1] - limit
    if excess <= 0:
        return c
    c = c.copy()
    for _ in range(excess):
        cut = rows[-1] - 2
        c[cut:-1] = c[cut + 1:]
        c[-1] = 0
        rows = [int(y) for y in acc.np.nonzero(c.any(axis=1))[0]]
    return c


def derive():
    mv = der.moves()
    _, ears = hs.measure()
    n = 0
    for item in seed.ORDER:
        src = acc.cells(acc.layer(f"acc-{item}", seed.REF))
        der.check_float(item, seed.REF, src)
        for body in der.BODIES:
            if body == seed.REF:
                continue
            out = {}
            shirt = acc.cells(acc.layer("shirt", body))
            for k, c in src.items():
                if c.any():
                    hem = int(acc.np.nonzero(shirt[k].any(axis=1))[0].max())
                    c = trim(c, hem - mv[body][k][0])
                c = acc.shift(c, *mv[body][k], f"{item} on {body} {k}")
                if item in EAR_ITEMS and body in ears and ears[body][k].any():
                    c = acc.np.where(ears[body][k], 0, c)
                out[k] = c
            der.check_float(item, body, out)
            px.write_indexed(acc.sheet(out), os.path.join(acc.WALK, body, f"acc-{item}.png"))
            n += 1
    print(f"derived {n} sheets: {len(seed.ORDER)} items on {len(der.BODIES) - 1} bodies")


if __name__ == "__main__":
    derive()
