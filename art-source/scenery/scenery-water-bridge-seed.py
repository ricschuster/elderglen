"""Seed for package A4's moving water, bridges and the ravine (note 147). Frozen: the PNGs had a
hand pass. `python3 scenery-water-bridge-seed.py <folder>` writes a trial."""
import math

import numpy as np

from scenery_lib import c, crack, h2, new, noise, outline, over, save, snow, stone
from scenery_shapes import beam, dot, line, poly, rect

WET = {4: ("water", 4), 5: ("water", 5), 6: ("water", 6), 7: ("water", 7), 3: ("water", 3), 2: ("water", 2)}
COLD = {2: ("water", 4), 3: ("water", 5), 4: ("water", 5), 5: ("water", 6), 6: ("shoal", 3), 7: ("water", 7)}
P = 24


def fall(w, top, face, pool, ledge, half, seed, frame, winter):
    """Falling water over a cliff face: `top` rows of stream above the lip, `face` rows of fall,
    `pool` rows of foam below the foot. `half` is the half width above and below the ledge."""
    h = top + face + pool
    foot = top + face
    pic = new(w, h)
    col = lambda t: c(*(COLD if winter else WET)[int(max(2, min(7, t)))])  # noqa: E731
    cx = w / 2
    n = noise(h, 8, 5, seed)
    nr = noise(h, 8, 5, seed + 3)

    def span(y):
        r = half[0] if y < ledge else half[1]
        if y < top + 3:
            r = half[0] - 1
        elif 0 <= y - ledge < 3:
            r = half[0] + (half[1] - half[0]) * (y - ledge + 1) / 4
        elif y >= ledge:
            r += 1.6 * (y - ledge) / (foot - ledge)
        return cx - r - 2.2 * (n[2, y] - 0.5), cx + r + 2.2 * (nr[2, y] - 0.5)
    # wet rock beside the water
    for y in range(top + 2, foot):
        a, b = span(y)
        for k in (1, 2):
            t = 0 if k == 1 else 1
            if h2(y // 3, k, seed) > 0.25 * k:
                dot(pic, int(round(a)) - k, y, c("stone", t))
                dot(pic, int(round(b)) - 1 + k, y, c("stone", t))
    # Threads: every column keeps its own tone from lip to foot, and lit scallops run down over
    # them, their front lagging from tress to tress.
    thread = [(5, 6, 5, 6, 5, 4)[int(h2(x, 7, seed) * 5.99)] for x in range(w)]
    lag, at = [], 0
    while len(lag) < w:
        ww = 4 + int(h2(at, 5, seed) * 4)
        lead = int(h2(at, 6, seed) * P)
        lag += [lead + int(2.2 * abs(i - (ww - 1) / 2)) for i in range(ww)]
        at += 1
    for y in range(h - pool + 1):
        a, b = span(min(y, foot - 1))
        for x in range(int(round(a)), int(round(b))):
            q = (y - 6 * frame + lag[x]) % P
            t = thread[x] + (1 if q < 9 else 0) + (1 if 1 < q < 5 else 0)
            if x < a + 2:
                t = max(t, 6) if x >= a + 1 else 7      # torn white edges
            elif x > b - 3:
                t = max(t - 1, 5)
            if y < top:                                    # the stream above the lip, level water
                t = 3 if (x + 2 * y + 6 * frame) % 12 > 3 else 5
                if x < a + 1 or x > b - 2:
                    t = 6
            elif y < top + 3:                              # it curls over
                t = 7 if y == top else max(t, 6)
            elif 0 <= y - ledge < 5 and ledge:             # it breaks on the ledge
                lump = math.sin(x * 0.9 + frame * math.pi / 2) + math.sin(x * 0.45 - frame * math.pi / 2)
                t = 7 if y - ledge < 3 + lump else 5
            elif 0 < ledge - y <= 2:
                t = max(t, 6)
            pic[y, x] = col(t)
    # stones at the lip and the ledge, they hold the water in
    a, b = span(top + 1)
    stone(pic, a - 1.5, top + 1, 4.5, 3.4, seed + 5)
    stone(pic, b + 1, top + 1.5, 3.6, 2.8, seed + 6)
    # the pool: rings running out from the foot, then the foam in front of the fall
    r1 = half[1] + 2
    for ring in range(3):
        g = (ring + frame / 4) / 3
        rx, ry = r1 * 0.75 + g * (w / 2 - r1 * 0.75), 2 + g * (pool - 2)
        for s in range(120):
            an = math.pi * (0.04 + 0.92 * s / 119)
            if h2(s // 11, ring, seed) > 0.25 + 0.45 * g:
                xx, yy = int(cx + rx * math.cos(an)), int(foot + 1 + ry * math.sin(an) * 0.96)
                if pic[min(h - 1, yy), min(w - 1, xx)] == 0:
                    dot(pic, xx, yy, col(6 if g < 0.5 else 5))
    stone(pic, 5.5, foot - 0.5, 5.5, 5.5, seed + 1)
    stone(pic, w - 5, foot, 5, 4.6, seed + 2)
    puffs = int(r1 * 2 / 4.2)
    for q in (1, 0):
        for k in range(puffs + 1 - q):
            ang = frame * math.pi / 2 + k * 2.4 + q
            px_ = cx - r1 + 1 + (k + q / 2) * (2 * r1 - 2) / puffs
            py = foot + (0.5 if not q else -3) + 0.9 * math.sin(ang)
            r = 3.1 + 0.7 * math.cos(ang) + (0.4 if k % 2 else 0)
            for yy in range(int(py - r) - 1, int(py + r) + 2):
                for xx in range(int(px_ - r) - 1, int(px_ + r) + 2):
                    d = math.hypot(xx + 0.5 - px_, (yy + 0.5 - py) * 1.25)
                    if d < r and yy < h:
                        low = (yy + 0.5 - py) / r + 0.35 * (xx + 0.5 - px_) / r
                        dot(pic, xx, yy, col(7 if low < 0.25 else 6 if low < 0.62 else 5))
    # spray: a few drops that jump up and out
    for k in range(6):
        g = ((frame / 4) + h2(k, 21, seed)) % 1
        side = -1 if k % 2 else 1
        xx = cx + side * (r1 * 0.5 + 6 * g + 5 * h2(k, 22, seed))
        yy = foot - 5 - 16 * g * (1 - g) - 4 * h2(k, 23, seed)
        if g < 0.8:
            dot(pic, int(xx), int(yy), col(7))
    rim(pic)
    if winter:
        ice(pic, span, top, ledge, foot, seed, w)
    return pic


def rim(pic):
    """The dark rim of the stones where they stand against nothing."""
    from scenery_lib import edge_of
    m = edge_of(np.pad(pic > 0, 1, mode="edge"))[1:-1, 1:-1]
    ramp = [c("stone", k) for k in range(1, 5)]
    pic[m & np.isin(pic, ramp)] = c("stone", 0)


def ice(pic, span, top, ledge, foot, seed, w):
    """Icicles in bunches down both sides, thick at the lip and the ledge, snow on the stones."""
    pale, mid, deep = c("lawn", 4), c("lawn", 1), c("lawn", 0)
    for side in (0, 1):
        for y0, big in ((top + 3, 1.0), (ledge + 4 if ledge else top + 22, 0.8)):
            for k in range(5):
                a = span(min(foot - 1, y0 + 4))[side]
                x = int(round(a)) + (k - 3 if side == 0 else 2 - k)
                ln = int((26 - 5 * abs(k - 2)) * big * (0.7 + 0.5 * h2(k + 5 * side, y0, seed)))
                for j in range(ln):
                    y = y0 + j - 2
                    if y >= foot - 2 or not 0 <= x < w:
                        break
                    wide = 2 if j < ln * 0.55 else 1
                    dot(pic, x, y, pale if j < ln - 3 else mid)
                    if wide == 2 and x + 1 < w:
                        pic[y, x + 1] = mid if h2(j // 4, k, seed) > 0.3 else deep
    out = snow(pic, 3, seed, where=lambda x, y: pic[y, x] in {c("stone", k) for k in range(5)}, least=5)
    pic[:] = out


for wint in (0, 1):
    for f in range(4):
        end = "-winter" if wint else ""
        save(f"waterfall-tall-{f}{end}", fall(48, 6, 84, 10, 6 + 41, (12, 16), 31, f, wint))
        save(f"waterfall-short-{f}{end}", fall(32, 5, 52, 8, 0, (9, 9), 47, f, wint))


# ---------------------------------------------------------------- rapids, flowing down the picture
ROCKS = [(12, 8, 5, 3.6), (32, 13, 5.5, 4), (20, 22, 3.6, 2.6), (42, 24, 3, 2.2), (25, 5, 2.4, 1.8)]


def rapids(frame, winter):
    w, h = 48, 32
    pic = new(w, h)
    col = lambda t: c(*(COLD if winter else WET)[int(t)])  # noqa: E731
    rng = [(x, h2(x, 3, 5), h2(x, 4, 5)) for x in range(1, w - 1)]
    for x, a, b in rng:                                    # quick threads of the current
        if a < 0.62:
            continue
        ph, ln = int(b * 16), 3 + int(a * 7)
        for y in range(h):
            fade = 1 - abs((x - 23.5) / 24) ** 4
            if (ph - y + 4 * frame) % 16 < ln and h2(x, 4, 8) < fade * 0.8:
                pic[y, x] = col(6 if (ph - y + 4 * frame) % 16 < 2 else 5 if a > 0.7 else 4)
    for k, (rx, ry, ax, ay) in enumerate(ROCKS):
        for y in range(h):                                 # two white tails and the slack between
            for x in range(w):
                dy = y - ry
                if dy > 0:
                    sway = 0.9 * math.sin((dy - 4 * frame) * math.pi / 8 + k)
                    off = abs(x + 0.5 - rx - sway) - (ax * 0.95 + dy * 0.1)
                    ln = ay * 4.4
                    if dy < ln and -1.3 < off < 0.9 - dy / ln * 0.9:
                        if (y - 4 * frame + 3 * k) % 8 < 6 - 3 * dy / ln:
                            pic[y, x] = col(7 if dy < ln * 0.55 else 6)
                d = math.hypot((x + 0.5 - rx) / (ax + 2.3), (y + 0.5 - ry + 0.5) / (ay + 2.2))
                edge = 1 + 0.13 * math.sin(x * 1.3 + frame * math.pi / 2)
                if d < edge and y < ry + ay * 0.5:
                    pic[y, x] = col(7 if d < edge - 0.12 else 6)
        stone(pic, rx, ry, ax, ay, 70 + k)
        sub = pic[max(0, int(ry - ay) - 1):int(ry + ay) + 2, int(rx - ax) - 1:int(rx + ax) + 2]
        sub[sub == 0] = 0
    if winter:
        pic = snow(pic, 3, 9, where=lambda x, y: pic[y, x] in {c("stone", k) for k in range(5)})
    return pic


for wint in (0, 1):
    for f in range(4):
        save(f"rapids-{f}{'-winter' if wint else ''}", rapids(f, wint))


# ---------------------------------------------------------------- the stone footbridge
S = {k: c("stone", k) for k in range(5)}


def stone_bridge(w):
    """The whole bridge, 74 px high: far parapet, a deck of flags 48 px deep (rows 10 to 57), the
    near parapet and one long low arch. Returns it and the near parapet alone."""
    pic, near = new(w, 74), new(w, 74)

    def parapet(p, y, face, cap=4):
        rect(p, 0, y, w, cap + face, S[3])
        rect(p, 0, y, w, 1, S[0])
        rect(p, 0, y + 1, w, cap - 2, S[4])
        rect(p, 0, y + cap - 1, w, 1, S[2])
        for x in range(0, w, 16):                         # coping joints, one per 8 px or so
            for j in (3, 12) if (x // 16) % 2 else (6,):
                rect(p, x + j, y + 1, 1, cap - 1, S[2])
                dot(p, x + j + 1, y + 1, S[4])
        for r in range((face + 3) // 4):                  # courses of the face
            yy = y + cap + 4 * r
            for x in range(w):
                if (x + 7 * (r % 2) + 3 * (x // 16 % 2) * (r % 2)) % 9 == 0:
                    rect(p, x, yy, 1, min(4, face - 4 * r), S[1])
                    if x + 1 < w:
                        rect(p, x + 1, yy, 1, min(3, face - 4 * r), S[4])
            if yy + 3 < y + cap + face:
                rect(p, 0, yy + 3, w, 1, S[2] if r else S[1])
    parapet(pic, 0, 6)
    low = pic[4:10]
    was = low.copy()
    for t in (4, 3, 2):
        low[was == S[t]] = S[t - 1]
    rect(pic, 0, 9, w, 1, S[1])
    # flags: rows of 8 px, joints broken
    rect(pic, 0, 10, w, 48, S[3])
    for r in range(6):
        y = 10 + 8 * r
        rect(pic, 0, y + 7, w, 1, S[2])
        for x in range(w):
            if (x % 16) == (3, 11, 7, 14, 5, 10)[r]:
                rect(pic, x, y, 1, 7, S[2])
                if x + 1 < w:
                    rect(pic, x + 1, y, 1, 3, S[4])
            if h2(x // 5 % (w // 5), r, 77) > 0.62 and x % 5 != 4:
                dot(pic, x, y, S[4])
            if h2(x, r, 78) > 0.93:
                dot(pic, x, y + 4, S[2])
    rect(pic, 0, 10, w, 2, S[2])                          # the far parapet's shade
    # near side
    parapet(near, 50, 7)
    rect(near, 0, 61, w, 1, S[0])
    rect(near, 0, 62, w, 12, S[2])
    ends = 15
    cx = w / 2
    for x in range(w):
        q = abs(x + 0.5 - cx) / (cx - ends)
        if q >= 1:                                         # the abutment's big blocks
            continue
        f = min(1, max(0, (q - (1 - 17 / (cx - ends))) / (17 / (cx - ends))))
        y = int(round(67 + 7 * (1 - math.sqrt(max(0, 1 - f * f)))))
        rect(near, x, y, 1, 74 - y, c("water", 1) if y < 73 else S[0])
        rect(near, x, y, 1, 1, S[0])
        rect(near, x, y - 4, 1, 4, S[3])                   # arch stones
        rect(near, x, y - 4, 1, 1, S[4])
        rect(near, x, y - 1, 1, 1, S[2])
        if x % 16 in (2, 7, 13):
            rect(near, x, y - 4, 1, 4, S[1])
        if y < 72:
            rect(near, x, y + 1, 1, 2, S[0])
    for x0 in (0, w - ends):
        for r, y in enumerate((62, 68)):
            block(near, x0 + (4 if r else 0) * (x0 > 0), y, 11 if r else ends, 7, 1, 30 + r)
    for x in range(ends + 1, w - ends - 1):                # the arch's shade on the water
        near[73, x] = c("water", 2) if h2(x // 3, 1, 6) > 0.3 else 0
        near[72, x] = c("water", 2)
    over(pic, near)
    for x0 in (0, w - 9):                                  # four end posts
        for p, y in ((pic, 0), (pic, 46), (near, 46)):
            rect(p, x0, y, 9, 13, S[0])
            rect(p, x0 + 1, y + 1, 7, 3, S[4])
            rect(p, x0 + 1, y + 4, 7, 1, S[1])
            rect(p, x0 + 2, y + 5, 5, 7, S[3])
            rect(p, x0 + 6, y + 5, 1, 7, S[2])
            rect(p, x0 + 2, y + 5, 1, 6, S[4])
            dot(p, x0, y, 0), dot(p, x0 + 8, y, 0)
    pic[:, 0][pic[:, 0] == S[1]] = S[2]
    return pic, near


from scenery_shapes import block  # noqa: E402

base, front = stone_bridge(96)
for season in ("", "-winter"):
    b, f = base.copy(), front.copy()
    if season:
        white, blue = c("lawn", 6), c("lawn", 1)
        n = noise(96, 74, 6, 5)
        for p, rows in ((b, (0, 50)), (f, (50,)), (b, (46, 46))):
            for y in rows:
                m = p[y] > 0
                p[y + 1, m] = white
                p[y + 2, m] = np.where(n[y, m] > 0.35, white, blue)
                p[y + 3, m] = np.where(n[y, m] > 0.5, blue, p[y + 3, m])
        for y in range(12, 46):                            # snow swept to the sides of the way
            for x in range(96):
                e = min(abs(y - 11), abs(49 - y))
                if n[y, x] * 7 > e + 1.2:
                    b[y, x] = white if n[y, x] * 7 > e + 2.2 else blue
    for name, p in (("stonebridge", b), ("stonebridge-front", f)):
        cut = p if name == "stonebridge" else p[44:]
        for part, x0, x1 in (("left", 0, 32), ("middle-a", 32, 48), ("middle-b", 48, 64),
                             ("right", 64, 96)):
            save(f"{name}-{part}{season}", cut[:, x0:x1])


# ---------------------------------------------------------------- the plank bridge to the Quarry
def boards(pic, y0, y1, spec, seed):
    """Boards across the way: (x, width, tone, top cut, bottom cut) each."""
    for k, (x, w, t, a, b) in enumerate(spec):
        top, bot = y0 + a, y1 - b
        rect(pic, x, top, w, bot - top, c("siding", t))
        rect(pic, x, top, 1, bot - top, c("siding", min(7, t + 1)))
        rect(pic, x + w - 1, top, 1, bot - top, c("siding", 1))
        for j in range(2):                                 # long grain
            gx = x + 2 + int(h2(k, j, seed) * max(1, w - 4))
            gy = top + int(h2(k, j + 3, seed) * (bot - top) * 0.7)
            rect(pic, gx, gy, 1, 6 + int(9 * h2(k, j, seed + 1)), c("siding", t - 1))
        for ny in (y0 + 3, y1 - 4):                        # nails
            if top < ny < bot:
                dot(pic, x + w // 2, ny, c("siding", 0))
        for cut, edge, s in ((a, top, 1), (b, bot - 1, -1)):
            if cut:                                        # broken off: splinters
                for i in range(w):
                    d = int(h2(k * 7 + i, cut, seed) * 5)
                    for q in range(d):
                        dot(pic, x + i, edge + s * q, 0)
                    dot(pic, x + i, edge + s * d, c("siding", min(7, t + 2)))
    return pic


def plank_bridge(ruined):
    w, h = 96, 80
    pic, near = new(w, h), new(w, h)
    # trestles down into the ravine, lost in the dark
    for x in (22, 70):
        beam(pic, (x, 62), (x - 4, 80), (3, 2, 1), rim=True)
        beam(pic, (x + 8, 62), (x + 12, 80), (3, 2, 1), rim=True)
        beam(pic, (x - 3, 74), (x + 11, 72), (2, 1), rim=True)
    # the bearers the boards lie on
    for y in (20, 38, 57):
        beam(pic, (3, y), (93, y), (4, 3, 2, 1), rim=True, grain=y)
    x, spec, k = 2, [], 0
    while x < 94:
        ww = min(5 + int(h2(k, 1, 4) * 3), 94 - x)
        if 94 - x - ww < 4:
            ww = 94 - x
        t = 3 + (h2(k, 2, 4) > 0.45)
        spec.append([x, ww, t, 0, 0])
        x, k = x + ww, k + 1
    if ruined:
        gone = {4: None, 5: (30, 0), 6: None, 7: (0, 26), 8: None, 9: None, 11: (0, 34), 12: (22, 0), 2: (0, 14)}
        spec = [s[:3] + (list(gone[i]) if i in gone else [0, 0]) for i, s in enumerate(spec)
                if gone.get(i, 1) is not None]
    else:
        for i in (3, 4, 8, 9, 12):                         # the mended boards, still pale
            if i < len(spec):
                spec[i][2] = 5
    boards(pic, 16, 64, spec, 12)
    if not ruined:
        rect(pic, 2, 16, 92, 1, c("siding", 2))
    # the far rail
    posts = (6, 30, 54, 78) if ruined else (5, 26, 47, 68, 89)
    if ruined:
        beam(pic, (4, 9), (24, 10), (5, 4, 2), grain=3)
        beam(pic, (52, 9), (70, 15), (5, 4, 2), grain=4)
        lean = {30: 5, 54: -2}
        for x in posts:
            beam(pic, (x + lean.get(x, 0), 3 + 2 * (x == 30)), (x, 18), (5, 4, 3, 2))
    else:
        beam(pic, (1, 9), (95, 9), (5, 4, 2), grain=3)
        for x in posts:
            beam(pic, (x + 2, 2), (x + 2, 18), (5, 4, 3, 2))
            rect(pic, x + 1, 2, 3, 1, c("siding", 6))
    # the near side: edge beam, rail and posts
    p = pic if ruined else near
    if ruined:
        beam(p, (2, 65), (42, 65), (5, 4, 3, 2), grain=6)
        beam(p, (62, 65), (94, 65), (5, 4, 3, 2), grain=7)
        for x, ln in ((6, 16), (66, 7), (88, 15)):
            beam(p, (x + 2, 68 - ln), (x + 2, 68), (5, 4, 3, 2))
        beam(p, (6, 56), (27, 62), (5, 4, 2), grain=8)
        # a board left hanging by one nail
        beam(p, (47, 58), (52, 76), (4, 3, 3, 2), grain=9)
    else:
        beam(p, (1, 65), (95, 65), (5, 4, 3, 2), grain=6)
        beam(p, (1, 57), (95, 57), (6, 5, 3), grain=8)
        for x in posts:
            beam(p, (x + 2, 51), (x + 2, 69), (6, 5, 4, 2))
            rect(p, x + 1, 51, 3, 1, c("siding", 7))
        over(pic, near)
    return pic, near[48:]


def bridge_snow(pic, near=False):
    q = snow(pic, 2, 6, where=lambda x, y: y < 24 or y > 46, least=2)
    if not near:
        n = noise(96, 80, 6, 8)
        sid = {c("siding", k) for k in range(1, 8)}
        for y in range(19, 52):
            for x in range(96):
                e = min(y - 17, 53 - y)
                if q[y, x] in sid and n[y, x] * 7 > e + 1.5:
                    q[y, x] = c("lawn", 6 if n[y, x] * 7 > e + 2.5 else 1)
    return q


for name, r in (("plankbridge-ruined", True), ("plankbridge", False)):
    b, nr = plank_bridge(r)
    save(name, b)
    save(name + "-winter", bridge_snow(b))
    if not r:
        save(name + "-front", nr)
        save(name + "-front-winter", snow(nr, 2, 6, least=2))


# ---------------------------------------------------------------- the ravine
def ravine(kind, snowy):
    """A drop 5 tiles wide running up and down the picture: a broken lip, the lit east wall and
    the shaded west one, and the dark. `middle` repeats every 32 px."""
    w, h = 80, {"top": 48, "middle": 32, "bottom": 24}[kind]
    pic = new(w, h)
    per = 32

    def wob(y, s):
        a = 2 * math.pi * y / per
        return 1.6 * math.sin(a + s) + 1.1 * math.sin(2 * a + 2.1 * s)
    y0 = {"top": 16, "middle": 0, "bottom": 0}[kind]
    for y in range(h):
        yy = (y - y0) % per
        for x in range(w):
            left = x - (2.5 + wob(yy, 1.0))
            right = (w - 1 - x) - (2.5 + wob(yy, 4.0))
            if kind == "bottom":
                cut = h - 7 - 1.5 * math.sin(x / 7) - 6 * (abs(x - 39.5) / 40) ** 6
                front = cut - y
            else:
                front = 99
            if kind == "top":
                back = y - (3 + 1.3 * math.sin(x / 5) + 7 * (abs(x - 39.5) / 40) ** 6)
            else:
                back = 99
            d = min(left, right, front, back)
            if d < 0:
                continue
            step = 1.2 * math.sin(yy * 2 * math.pi / 16 + x * 0.35)   # ledges in the walls
            if d < 1:
                t = 0
            elif d < 4:
                t = 4 if d == left or d == back or h2(x // 4, yy // 4, 3) > 0.4 else 3
            elif front < 7:
                t = 0
            elif back < 34 and kind == "top" and back <= min(left, right) * 3:
                s = back + 7 * h2(x // 9, 4, 9) + 3 * h2(x // 4, 6, 9) - 5
                strata = int(back + 7 * h2(x // 9, 4, 9) + 1.5 * h2(x // 3, 5, 9)) % 9
                t = (3 if s < 13 else 2 if s < 23 else 1)
                if strata == 0:
                    t = max(0, t - 1)
                elif strata == 1:
                    t += 1
                if back < 6:
                    t = 1
                if x in (22, 23, 51) and back > 6:
                    t = max(0, t - 1)
            elif right < left:
                s = right + step
                t = 3 if s < 9 else 2 if s < 14 else 1 if s < 19 else 0
            else:
                s = left + step
                t = 1 if s < 11 else 0
                if 5 <= s < 7:
                    t = 2
            pic[y, x] = S[min(4, t)] if t > 0 or d < 1 else c("void", 0)
    if snowy:
        for y in range(h):
            for x in range(w):
                if pic[y, x] == S[4] and (x < 9 or x > w - 9 or kind != "middle"):
                    pic[y, x] = c("lawn", 6)
    return pic


for kind in ("top", "middle", "bottom"):
    save(f"ravine-{kind}", ravine(kind, False))
    save(f"ravine-{kind}-winter", ravine(kind, True))
