# Boundary seed (style target v10, note 117 "Next" item 2): the structure pass of the
# drystone wall and the hedgerow, field boundaries beside or instead of the fence (P6, P7).
# Writes, on the shared palette (existing ramps only):
#   drystone-wall.png, drystone-wall-v2.png       16 by 24, tile in a row, any order
#   drystone-wall-end-l.png, drystone-wall-end-r.png   the wall's two ends
#   hedgerow.png, hedgerow-v2.png                  16 by 32, tile in a row, any order
#   hedgerow-end-l.png, hedgerow-end-r.png         the hedge's two ends
#   hedgerow-mass.png (and -v2, -end-l, -end-r masses)  the mass maps the leaves took
#   drystone-wall-side.png, drystone-wall-side-v2.png  16 by 16, the wall running north
#                                  and south (note 119 step 11.3; written by --side)
# Run once from the repo root: python3 art-source/objects/legacy/boundary-seed.py
# It refuses to write over existing PNGs (they are the source once drawn) unless --force.
#
# The wall: flat fieldstones in irregular courses (stones 3 to 8 px long, courses 3 or 4 rows
# with a stone's top or foot sometimes a row in, rounded corners, two body tones), a row of
# upright coping stones on top (cock and hen: tall and short by turns), lit from the upper
# left on the stone ramp, moss (leaf) in the foot's chinks and on some coping tops, a few
# pale lichen dots (P7). The hedge: a laid hedge one tile deep, a lit top surface and a
# front face on a mass map, leaves from the bush's stamps on a staggered lattice, dark gaps
# and holes, laid stems (bark) at the foot, a few hawthorn blossom clusters (linen, a core
# ramp: life saturated, P1). Both are periodic on 16 px: every piece shares its seam
# columns (x 14, 15, 0, 1), so pieces join in any order.
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
A = os.path.dirname(OBJ)
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
W = 16


def K(s):
    return I[("stone", s)]


def L(s):
    return I[("leaf", s)]


def save(idx, name):
    path = os.path.join(OBJ, name + ".png")
    if os.path.exists(path) and not FORCE:
        sys.exit(f"{path} exists; it is the source now (use --force to reseed)")
    px.write_indexed(idx, path)
    print("wrote", path)


# ---------------------------------------------------------------- the wall
WH = 24
COPE_TOP, FACE_TOP = 2, 9  # coping rows 2 to 9, the face from row 9 to the foot (row 23)
COURSES = [(9, 12), (12, 16), (16, 19), (19, 23)]  # (top row, gap row): face courses
SEAM = 7  # seed of the shared seam stones


def course_stones(rng_seam, rng, lo, hi):
    """Cyclic stone runs (x0, x1) in unrolled x (x1 the gap column): one seam stone across
    x 0, the same in every piece, then the piece's own stones from its end to 16 + start."""
    a = rng_seam.randint(2, 4)  # seam stone starts at -a
    b = rng_seam.randint(2, 4)  # and ends (its gap column) at +b
    stones = [(-a, b)]
    x = b + 1
    end = W - a
    while x < end:
        n = rng.randint(3, 7)
        if end - (x + n) < 3:  # no sliver at the end
            n = end - x
        stones.append((x, x + n))
        x += n + 1
    return stones


def end_stones(rng, start, stop):
    """Stones from start to stop (stop the last stone's gap column), no seam."""
    out, x = [], start
    while x < stop:
        n = rng.randint(3, 7)
        if stop - (x + n) < 3:
            n = stop - x
        out.append((x, x + n))
        x += n + 1
    return out


def draw_stone(img, x0, x1, y0, y1, tone, rng, mask):
    """A fieldstone over x0..x1-1, y0..y1-1 (unrolled x, wrapped): lit top, dark foot and
    right side, rounded corners (gap tone), so the face reads as stones, not bricks."""
    w, h = x1 - x0, y1 - y0
    if w < 1 or h < 1:
        return
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            c = xx % W
            if not mask[yy, c]:
                continue
            s = tone
            if yy == y0:
                s = min(4, tone + 1)
            elif yy == y1 - 1 and h >= 3:
                s = 1
            if xx == x1 - 1 and w >= 3 and yy > y0:
                s = 1 if yy == y1 - 1 or tone == 2 else 2
            if xx == x0 and yy > y0 and yy < y1 - 1 and tone == 2:
                s = 3
            img[yy, c] = K(s)
    # rounded corners: the top right and foot corners go to the gap tone
    corners = [(x1 - 1, y0), (x0, y1 - 1), (x1 - 1, y1 - 1)]
    if w >= 4 and h >= 3:
        corners.append((x0, y0))
    for cx, cy in corners:
        if (w >= 3 and h >= 2) and mask[cy, cx % W]:
            img[cy, cx % W] = K(0)


def wall(seed, ends=None):
    """ends: None (a middle piece), 'l' (the wall starts at the left) or 'r' (it stops)."""
    rng_seam = random.Random(SEAM)
    rng = random.Random(seed)
    img = np.zeros((WH, W), np.uint8)
    mask = np.zeros((WH, W), bool)
    # the wall's extent per row; an end leans in a little toward the top (batter)
    for y in range(COPE_TOP, WH):
        lo, hi = 0, W
        if ends == "l":
            lo = 3 if y >= 16 else 4
        if ends == "r":
            hi = 13 if y >= 16 else 12
        mask[y, lo:hi] = True
    face = mask.copy()
    face[:FACE_TOP] = False
    img[face] = K(0)
    for ci, (y0, gap) in enumerate(COURSES):
        if ends is None:
            stones = course_stones(rng_seam, rng, y0, gap)
        else:
            full = course_stones(rng_seam, random.Random(seed * 31 + ci), y0, gap)
            seam = full[0]
            lo = int(np.nonzero(mask[gap - 1])[0].min())
            hi = int(np.nonzero(mask[gap - 1])[0].max()) + 1
            if ends == "l":  # own stones from the end to the seam stone at 16 - a
                stones = [(seam[0] + W, seam[1] + W)] + end_stones(rng, lo, seam[0] + W - 1)
            else:  # the seam stone's right part from x 0, own stones to the end
                stones = [seam] + end_stones(rng, seam[1] + 1, hi)
        for x0, x1 in stones:
            t0, t1 = y0, gap
            if gap - y0 >= 4 and rng.random() < 0.35:
                t0 += 1  # a thinner stone: its top a row in
            elif rng.random() < 0.25 and x1 - x0 >= 4:
                t1 -= 1  # or its foot a row up, a chink under it
            tone = 2 if (ci == len(COURSES) - 1 and rng.random() < 0.6) else rng.choice([2, 3, 3])
            draw_stone(img, x0, x1, t0, t1, tone, rng, mask)
    # pinning stones: a pixel of mid tone in some gaps
    ys, xs = np.nonzero((img == K(0)) & face)
    for y, x in zip(ys, xs):
        if 10 < y < 22 and rng.random() < 0.06:
            img[y, x] = K(2)
    # coping: upright stones, tall and short by turns, a row of cap pixels on the face top
    cope_rng = random.Random(SEAM + 1)
    x, tall = -1, True  # the seam slab first, the same in every piece
    slabs = []
    while x < W - 1:  # slabs fill the cycle exactly: the last gap column is x 14
        wdt = cope_rng.choice([2, 3, 3, 4])
        left = (W - 1) - x - (wdt + 1)
        if left in (1, 2) or left < 0:
            wdt = (W - 1) - x - 1
        top = COPE_TOP + (cope_rng.randint(1, 2) if tall else cope_rng.randint(3, 4))
        slabs.append((x, x + wdt, top))
        x += wdt + 1
        tall = not tall
    # fix round: the slabs are packed tight, so a gap column is dark from the lower
    # neighbour's top down (no grass seen through below it; a row of pickets otherwise)
    nxt = {i: slabs[(i + 1) % len(slabs)][2] for i in range(len(slabs))}
    for i, (x0, x1, top) in enumerate(slabs):
        gap_top = max(top, nxt[i]) + 1
        for xx in range(x0, x1 + 1):
            c = xx % W
            for yy in range(top, FACE_TOP + 1):
                if not mask[yy, c]:
                    continue
                if xx == x1:
                    img[yy, c] = K(0) if yy >= gap_top else 0
                    continue
                if yy == top:
                    s = 0
                elif yy == top + 1:
                    s = 4
                elif yy >= FACE_TOP:
                    s = 0
                elif xx == x1 - 1 and x1 - x0 >= 2:
                    s = 1 if yy > top + 2 else 2
                else:
                    s = 3 if (xx == x0 or yy < top + 3) else 2
                img[yy, c] = K(s)
    # the coping's silhouette: a slab side beside a see-through gap takes step 1 at most
    # (rule 3), inside the picture only (its left and right columns join the next piece)
    for y in range(COPE_TOP, FACE_TOP):
        for x in range(W):
            if img[y, x] and any(0 <= x + dx < W and 0 <= y + dy and img[y + dy, x + dx] == 0
                                 for dy, dx in ((0, 1), (0, -1), (-1, 0))):
                img[y, x] = K(min(1, px.STEP_OF[img[y, x]]))
    # moss and lichen (P7): moss cushions on a few coping tops and in the foot's chinks,
    # pale lichen dots on lit stones
    mrng = random.Random(seed + 101)
    for x0, x1, top in slabs:
        c = x0 % W
        if mrng.random() < 0.3 and mask[top + 1, c] and img[top + 1, c] == K(4):
            img[top + 1, c] = L(4)
            if (x0 + 1) % W != x1 % W and img[top + 1, (x0 + 1) % W] == K(4):
                img[top + 1, (x0 + 1) % W] = L(3)
    for x in range(W):
        if not mask[22, x]:
            continue
        if img[22, x] == K(0) and mrng.random() < 0.5:
            img[22, x] = L(2)
        if img[21, x] in (K(1), K(0)) and mrng.random() < 0.18:
            img[21, x] = L(3)
    lit = list(zip(*np.nonzero((img == K(3)) & face)))
    mrng.shuffle(lit)
    for y, x in lit[:2]:
        img[y, x] = L(6)
    # foot and ends: the outline tone where the wall meets nothing
    img[WH - 1][mask[WH - 1]] = K(0)
    if ends:
        for y in range(COPE_TOP, WH):
            cols = np.nonzero(img[y])[0]
            if len(cols):
                edge = cols.min() if ends == "l" else cols.max()
                if mask[y, edge]:
                    img[y, edge] = K(0)
    return img


# ---------------------------------------------------------------- the hedge
HH = 32
STAMPS = {n: px.read_indexed(os.path.join(A, "stamps", f"leaf-{n}.png")) for n in "ghk"}


def hedge_profile(ends):
    """Top row of the mass per column (bumpy, periodic) and the column span."""
    top = [4 + (1 if (x * 5) % 7 < 3 else 0) - (1 if x in (3, 4, 11) else 0) for x in range(W)]
    lo, hi = 0, W
    if ends == "l":
        lo = 2
    if ends == "r":
        hi = 14
    return top, lo, hi


def hedge_mass(ends):
    top, lo, hi = hedge_profile(ends)
    m = np.zeros((HH, W), np.uint8)
    for x in range(lo, hi):
        t = top[x]
        d = min(x - lo, hi - 1 - x) if ends else 99  # distance from the end
        if ends == "l":
            d = x - lo
        if ends == "r":
            d = hi - 1 - x
        t += {0: 7, 1: 4, 2: 2, 3: 1}.get(d, 0)  # a rounded end
        foot = HH - 1 - ({0: 3, 1: 1}.get(d, 0))
        for y in range(t, foot + 1):
            # the lit top surface (about 7 rows seen from above), the face, the dark foot
            if y < t + 4:
                z = 6
            elif y < t + 8:
                z = 5
            elif y < 17:
                z = 4
            elif y < 23:
                z = 3
            elif y < 27:
                z = 2
            else:
                z = 0
            if ends and d == 0 and z > 2:
                z -= 1  # the end's rounded side turns from the light
            m[y, x] = L(z)
    return m


def hedge(seed, ends=None):
    mass = hedge_mass(ends)
    rng = random.Random(seed)
    # base: each zone two steps down (the dark gaps between leaves), deep holes
    img = np.zeros_like(mass)
    for y, x in zip(*np.nonzero(mass)):
        img[y, x] = L(max(0, px.STEP_OF[mass[y, x]] - 3))
    # leaves: a staggered lattice, rows 3 apart bottom to top (each covers the dark edge of
    # the one above), jittered per piece except near the seam, wrapped on 16 px
    wide = np.zeros((HH, W * 3), np.uint8)
    wmass = np.tile(mass, 3)
    if ends:  # no wrap for an end: the mass is only the middle copy
        wmass[:, :W] = 0
        wmass[:, 2 * W:] = 0
    rows = list(range(26, -1, -3))
    for ri, y in enumerate(rows):
        off = (ri * 3) % 5
        for x in range(off - 2, W, 5):
            seam = x < 2 or x > 11
            r = random.Random(1000 + ri * 50 + x) if seam else rng
            name = r.choice("ghk")
            jx, jy = (0, 0) if seam else (r.randint(-1, 1), r.randint(-1, 0))
            st = STAMPS[name]
            for k in range(3):
                X, Y = x + jx + k * W, y + jy
                m = px.mass_shift(wmass, st, X, Y)
                if m is None:
                    continue
                px.paste(wide, px.zoned(st, 0, m), X, Y, clip=wmass)
    leaves = wide[:, W:2 * W]
    img[leaves > 0] = leaves[leaves > 0]
    # a few deep holes in the face (the hedge is dense but not solid)
    for _ in range(3):
        hx, hy = rng.randint(2, 12), rng.randint(15, 24)
        for dy, dx in ((0, 0), (0, 1), (1, 0)):
            if mass[hy + dy, hx + dx]:
                img[hy + dy, hx + dx] = L(0) if hy > 20 else L(1)
    # laid stems at the foot: pleachers leaning right, bark between the dark leaves
    B = lambda s: I[("bark", s)]  # noqa: E731
    # (fix round: three stems at uneven spacing, one pixel wide, not a hatch)
    for sx, n in ((1, 4), (7, 3), (12, 4)):
        for k in range(n):
            x, y = (sx + k) % W, 30 - k
            if mass[y, x] and px.STEP_OF[mass[y, x]] <= 2:
                img[y, x] = B(3 if k == n - 1 else 2)
    # hawthorn blossom: small clusters on the lit top and upper face
    N = lambda s: I[("linen", s)]  # noqa: E731
    spots = [(rng.randint(3, 12), rng.randint(6, 9)), (rng.randint(2, 13), rng.randint(12, 16))]
    for bx, by in spots:
        if mass[by, bx] and mass[by + 1, bx + 1]:
            img[by, bx] = N(4)
            img[by, bx + 1] = N(3)
            img[by + 1, bx] = N(2)
    # outline: the silhouette's edge to the leaf's darkest step (left and right edges of a
    # middle piece join the next piece, so they stay as they are)
    h, w = img.shape
    pad = np.pad(img, 1)
    pad[:, 0] = pad[:, 1] if not ends else 0
    pad[:, -1] = pad[:, -2] if not ends else 0
    if ends == "l":
        pad[:, -1] = pad[:, -2]
    if ends == "r":
        pad[:, 0] = pad[:, 1]
    edge = np.zeros_like(img, bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        edge |= pad[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] == 0
    for y, x in zip(*np.nonzero(edge & (img > 0))):
        r = px.RAMP_OF[img[y, x]]
        img[y, x] = I[(r, 0)] if r == "leaf" else I[(r, min(1, px.STEP_OF[img[y, x]]))]
    return img, mass


# ---------------------------------------------------------------- the wall's side run
# (note 119 step 11.3) The wall running north and south, seen from above: a strip of
# coping slabs at x 4 to 11 inside a dark outline at x 3 and 12, 16 tall and periodic on
# 16 px (one seam slab across the top and the foot, the same in every piece), so pieces
# stack in any order. Each slab is lit on its top row and left column, dark on its right
# and foot; some slabs are split in two; moss on a few edges, a lichen dot or two. The
# strip sits over the end pieces' coping (x 4 to 11), so a run turns into a row's end.
SIDE_LO, SIDE_HI = 4, 12  # stones at x 4..11, outline at x 3 and 12


def side(seed):
    rng = random.Random(seed)
    img = np.zeros((W, W), np.uint8)
    img[:, SIDE_LO - 1:SIDE_HI + 1] = K(0)
    img[:, SIDE_LO:SIDE_HI] = K(1)  # the chinks between slabs: one step up from the outline
    seam = random.Random(SEAM + 2)
    a, b = seam.randint(1, 2), seam.randint(1, 2)
    slabs = [(-a, b)]  # rows -a..b-1, its gap row b
    y = b + 1
    end = W - a
    while y < end:
        n = rng.randint(2, 4)
        if end - (y + n) < 2:
            n = end - y
        slabs.append((y, y + n))
        y += n + 1
    for si, (y0, y1) in enumerate(slabs):
        r = rng if si else random.Random(SEAM + 3)
        # end on upright slabs: one across, or two or three side by side, each its own width
        cuts = sorted(r.sample(range(SIDE_LO + 3, SIDE_HI - 3), r.choice([0, 0, 1])))
        edges = [SIDE_LO] + cuts + [SIDE_HI]
        for x0, x1 in zip(edges, edges[1:]):
            if x0 in cuts:
                x0 += 1  # the gap column between slabs
            t0 = y0 + (1 if r.random() < 0.3 and y1 - y0 >= 3 else 0)
            tone = r.choice([2, 2, 3])
            for yy in range(t0, y1):
                for xx in range(x0, x1):
                    st = tone
                    if yy == t0 and xx < x1 - 1:
                        st = min(4, tone + 1)
                    elif yy == y1 - 1 or xx == x1 - 1:
                        st = 1
                    img[yy % W, xx] = K(st)
            if x1 - x0 >= 3 and y1 - t0 >= 3:
                for cx, cy in ((x1 - 1, t0), (x0, y1 - 1)):
                    img[cy % W, cx] = K(1)
    # a ragged outline: some rows' outer stones a pixel in (seam rows left alone)
    for yy in range(2, W - 2):
        if rng.random() < 0.3:
            img[yy, SIDE_LO - 1] = 0
            img[yy, SIDE_LO] = K(0)
        if rng.random() < 0.3:
            img[yy, SIDE_HI] = 0
            img[yy, SIDE_HI - 1] = K(0)
    for _ in range(3):  # moss in the chinks and on the edges
        yy = rng.randint(0, W - 1)
        xx = rng.randint(SIDE_LO, SIDE_HI - 1)
        for dy, dx, s_ in ((0, 0, 2), (1, 0, 1), (0, 1, 1)):
            Y, X = (yy + dy) % W, xx + dx
            if X < SIDE_HI and img[Y, X] != 0:
                img[Y, X] = L(s_)
    for _ in range(2):  # pale lichen
        yy, xx = rng.randint(0, W - 1), rng.randint(SIDE_LO + 1, SIDE_HI - 2)
        if px.RAMP_OF[img[yy, xx]] == "stone" and px.STEP_OF[img[yy, xx]] >= 2:
            img[yy, xx] = K(4)
    return img

if __name__ == "__main__":
    if "--side" in sys.argv:  # step 11.3: the side run only
        save(side(51), "drystone-wall-side")
        save(side(53), "drystone-wall-side-v2")
        sys.exit(0)
    save(wall(11), "drystone-wall")
    save(wall(23), "drystone-wall-v2")
    save(wall(37, "l"), "drystone-wall-end-l")
    save(wall(41, "r"), "drystone-wall-end-r")
    for name, seed, ends in [("hedgerow", 5, None), ("hedgerow-v2", 9, None),
                             ("hedgerow-end-l", 13, "l"), ("hedgerow-end-r", 17, "r")]:
        img, mass = hedge(seed, ends)
        save(img, name)
        save(mass, name + "-mass")
