"""Hand drawn leaves on a fruit tree crown (Package FT1d, note 115, 2026-12-11).

Composites a hand authored leaf list (stamps/<species>-leaves.list: a small library of leaf
grids and a placement for each leaf, back layer first) onto a base picture that holds the
crown's silhouette and the wood (for the apple the FT1b picture, git 977ed2e1). The wood
(bark pixels of the base) is kept as it is; the crown is filled with the gap tone, the leaves
are drawn in list order with a cast shade under and to the right of each (FT1e), tips may
stand up to two pixels past the silhouette (FT1e; a pointed tip one pixel wide stays, a pixel
joined by a corner only is dropped), then the hand placed tips, the outline and the branch bits.
Writes
plants/<species>.png in the warm greens (FT1f: `turf`, `meadow` 1 and the near black `olive`
for the gaps and the outline) and plants/<species>-fall.png (FT1's gold map, or the apricot's
orange, with the gaps on the olive too). The PNGs are the source
after the px cleanup that follows, so this refuses to write over them without --force;
--out <dir> writes a trial elsewhere.

    python3 art-source/plants/leaves_hand.py apple --base <ft1b.png> [--out dir] [--force]
    python3 art-source/plants/leaves_hand.py apricot --base <ft2b.png> (FT2c, git 9518f8d8)
    python3 art-source/plants/leaves_hand.py cherry --base <ft3b.png> (FT3c, git dcece4b8)
    python3 art-source/plants/leaves_hand.py orange --base <ft4b.png> (FT4c, git bea82010;
        the orange writes its greens in `DARK`, GREEN_BY)
    python3 art-source/plants/leaves_hand.py peach --base <ft5d.png> (FT5e, git c9dd3ac0;
        GREEN_BY the spring, SUMMER_BY writes peach-summer.png, FALL_BY and FALL_TIPS)
    python3 art-source/plants/leaves_hand.py pomegranate --base <ft6b.png> (FT6c, git 7395c10e;
        GREEN_BY, SUMMER_BY and FALL_BY; the sucker's tuft is restored from the base by hand)
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
TONES = {  # o (dark edge), m (body), h (highlight) as `leaf` steps
    "D": (1, 2, 3), "S": (2, 3, 4), "M": (2, 4, 5), "L": (3, 4, 5), "B": (4, 5, 6)}
GAP = 1  # the tone between leaves
REACH = 2  # how far a tip may stand past the silhouette
# FT1f (owner ruling 2026-12-11): the leaf steps above are written in the warm greens, the
# gaps and the outline on the near black `olive`, the rest version (b) of FT1e
WARM = {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 2), 3: ("meadow", 1), 4: ("turf", 3),
        5: ("turf", 4), 6: ("turf", 5)}
# FT4c: the orange's greens a step darker and a little bluer than the apple's (FT4's `DARK`):
# the olive gaps and outline, the leaves on the dark end of turf, `turf` 4 only on the brightest
GREEN_BY = {"orange": {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 1), 3: ("turf", 2),
                       4: ("meadow", 1), 5: ("turf", 3), 6: ("turf", 4)},
            # FT5e (owner 2026-12-11): the peach's spring a fresh, lighter, yellower young
            # green (the soft `meadow` 3 to 5 of `home`, no `turf` 5, which read lime); its
            # summer is SUMMER_BY
            "peach": {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 2), 3: ("meadow", 3),
                      4: ("turf", 4), 5: ("meadow", 4), 6: ("meadow", 5)},
            # FT6d (owner 2026-12-11): the pomegranate's spring a fresher, lighter young
            # green, further from its summer (no `turf` 5, which read lime); summer SUMMER_BY
            "pomegranate": {0: ("olive", 0), 1: ("olive", 0), 2: ("meadow", 2),
                            3: ("turf", 3), 4: ("turf", 4), 5: ("meadow", 4),
                            6: ("meadow", 5)}}
# FT5e: a species whose summer is its own recolour writes <species>-summer.png in this map
# (the peach: FT5c's deeper warm green near the apple, `WARM` with step 6 on `turf` 4)
SUMMER_BY = {"peach": {**WARM, 6: ("turf", 4)},
             # FT6d: deeper and warmer than FT6c's (`meadow` 0 and 1 stay warm dark greens on
             # `home-summer`, `lawn` 2 and `leaf` 5 keep their hue there), a real highlight
             "pomegranate": {0: ("olive", 0), 1: ("olive", 0), 2: ("meadow", 0),
                             3: ("lawn", 1), 4: ("meadow", 1), 5: ("leaf", 4), 6: ("leaf", 5)}}
# the fall: FT1's gold map with the gaps and the outline on the olive as well (FT1f)
FALL = {0: ("olive", 0), 1: ("olive", 0), 2: ("gold", 1), 3: ("gold", 2), 4: ("bloom", 1),
        5: ("gold", 3), 6: ("gold", 4)}
FALL_BY = {"apricot": {0: ("olive", 0), 1: ("olive", 0), 2: ("amber", 1), 3: ("amber", 2),
                       4: ("amber", 3), 5: ("bloom", 1), 6: ("amber", 4)},
           # FT3c: the cherry's deep red (FT3, FT3b): cloth on the olive, `fruit` 3 only on
           # the brightest tips
           "cherry": {0: ("olive", 0), 1: ("olive", 0), 2: ("cloth", 0), 3: ("cloth", 1),
                      4: ("cloth", 2), 5: ("cloth", 3), 6: ("fruit", 3)},
           # FT4: the orange's pale yellowing (orange-seed.py): green shade, gold lit leaves
           "orange": {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 2), 3: ("turf", 3),
                      4: ("gold", 2), 5: ("gold", 3), 6: ("gold", 4)},
           # FT5c: the peach's red (FT5b): cloth on the olive, the brightest on `fruit` 3
           "peach": {0: ("olive", 0), 1: ("olive", 0), 2: ("cloth", 0), 3: ("cloth", 1),
                     4: ("cloth", 2), 5: ("cloth", 3), 6: ("fruit", 3)},
           # FT6c: the pomegranate's gold orange (FT6, FT6b): `amber` in the shade, `gold`
           # on the lit leaves
           "pomegranate": {0: ("olive", 0), 1: ("olive", 0), 2: ("amber", 1), 3: ("amber", 2),
                           4: ("gold", 2), 5: ("amber", 3), 6: ("gold", 3)}}
# FT5c: lit tips only on the upper right (the peach's top mass, which its lean puts there):
# the brightest step inside the box (x0, x1, y0, y1) takes this colour in the fall
# (FT5e: the FT5d crown's top mass, a little right of the middle)
FALL_TIPS = {"peach": ((22, 40, 10, 27), ("cloth", 4))}


def read_list(path):
    leaves, places, bark, tips = {}, [], [], []
    lines = open(path).read().split("\n")
    k = 0
    while k < len(lines):
        ln = lines[k].strip()
        k += 1
        if not ln or ln.startswith("#"):
            continue
        p = ln.split()
        if p[0] == "leaf":
            rows = []
            while k < len(lines) and lines[k].strip():
                rows.append(lines[k].strip())
                k += 1
            leaves[p[1]] = rows
        elif p[0] == "tip":
            tips.append((int(p[1]), int(p[2])))
        elif p[0] == "bark":
            bark.append((int(p[1]), int(p[2]), int(p[3])))
        else:
            places.append((p[0], int(p[1]), int(p[2]), p[3]))
    return leaves, places, bark, tips


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("species")
    ap.add_argument("--base", required=True)
    ap.add_argument("--out")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    out_dir = a.out or HERE
    out = os.path.join(out_dir, f"{a.species}.png")
    if not a.out and os.path.exists(out) and not a.force:
        sys.exit(f"{out} is the source now (px cleanup after FT1d); --force or --out")
    base = px.read_indexed(a.base)
    leaves, places, bark, tips = read_list(os.path.join(A, "stamps", f"{a.species}-leaves.list"))
    step, is_bark = compose(base, leaves, places, tips)
    res, fall = np.zeros_like(base), np.zeros_like(base)
    summer = np.zeros_like(base) if a.species in SUMMER_BY else None
    for s in range(7):
        res[step == s] = I[GREEN_BY.get(a.species, WARM)[s]]
        fall[step == s] = I[FALL_BY.get(a.species, FALL)[s]]
        if summer is not None:
            summer[step == s] = I[SUMMER_BY[a.species][s]]
    if a.species in FALL_TIPS:
        (x0, x1, y0, y1), c = FALL_TIPS[a.species]
        box = np.zeros_like(step, dtype=bool)
        box[y0:y1, x0:x1] = True
        fall[box & (step == 6)] = I[c]
    for pic in (res, fall) if summer is None else (res, fall, summer):
        pic[is_bark] = base[is_bark]
        for x, y, s in bark:
            pic[y, x] = I[("bark", s)]
    os.makedirs(out_dir, exist_ok=True)
    px.write_indexed(res, out)
    px.write_indexed(fall, os.path.join(out_dir, f"{a.species}-fall.png"))
    if summer is not None:
        px.write_indexed(summer, os.path.join(out_dir, f"{a.species}-summer.png"))
    print("wrote", out, "and its -fall", len(places), "leaves")


def compose(base, leaves, places, tips):
    """The leaf step map (-1 empty, 0 outline, 1 gap, 2 to 6 leaf steps) and the wood mask."""
    is_bark = np.isin(base, [I[("bark", s)] for s in range(7)])
    crown = (base != 0) & ~is_bark
    h, w = base.shape
    near = np.zeros_like(crown)
    ys, xs = np.nonzero(crown)
    for y, x in zip(ys, xs):
        near[max(0, y - REACH):y + REACH + 1, max(0, x - REACH):x + REACH + 1] = True
    low = crown.nonzero()[0].max()
    near[low + 1:, :] = False
    near &= ~is_bark
    step = np.full(base.shape, -1)
    step[crown] = GAP
    for name, cx, cy, tone in places:
        g = leaves[name]
        o, m, hi = TONES[tone]
        x0, y0 = cx - len(g[0]) // 2, cy - len(g) // 2
        for dy, row in enumerate(g):
            for dx, ch in enumerate(row):
                x, y = x0 + dx, y0 + dy
                if ch == "." or not (0 <= x < w and 0 <= y < h) or not near[y, x]:
                    continue
                step[y, x] = {"o": o, "m": m, "h": hi}[ch]
        # its cast shade: the pixel under and the pixel right of each leaf pixel, outside
        # the leaf, in the gap tone (light from the upper left), so each leaf parts from the
        # ones drawn before it
        def cell(r, c):
            return g[r][c] if 0 <= r < len(g) and 0 <= c < len(g[0]) else "."
        for dy, row in enumerate(g):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                for ry, rx in ((1, 0), (0, 1)):
                    x, y = x0 + dx + rx, y0 + dy + ry
                    if cell(dy + ry, dx + rx) == "." and 0 <= x < w and 0 <= y < h \
                            and crown[y, x]:
                        step[y, x] = GAP
    # lone tip pixels past the silhouette: joined by a corner only (a pointed tip one pixel
    # wide, joined by one edge, stays)
    for _ in range(2):
        filled = step >= 0
        for y, x in zip(*np.nonzero(filled & ~crown)):
            n = sum(filled[y + dy, x + dx] for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= y + dy < h and 0 <= x + dx < w)
            if n < 1:
                step[y, x] = -1
    for x, y in tips:  # joined to the crown by an edge, not a corner alone
        f = step >= 0
        if not any(0 <= y + dy < h and 0 <= x + dx < w and f[y + dy, x + dx]
                   for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            step[y, x + (1 if x < w // 2 else -1)] = 2
        step[y, x] = 2
    filled = (step >= 0) | is_bark
    for y, x in zip(*np.nonzero(step >= 0)):
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if not (0 <= yy < h and 0 <= xx < w) or not filled[yy, xx]:
                step[y, x] = 0
                break
    return step, is_bark

if __name__ == "__main__":
    main()
