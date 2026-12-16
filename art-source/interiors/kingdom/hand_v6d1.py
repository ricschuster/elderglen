"""V6d1 (note 136, V6): fixes for the V6c review, edited into the PNGs in place. Run once (the
remaps are not idempotent); the PNGs are the source afterwards.

Must 1: flags warm (wool -> warm grey and tan), rare dark slabs, the runner field cloth red.
Must 2: crates-a, -b redrawn and a new crates-c (barrel and deal crate; grey sacks and a sage crate;
        trunk, jug and planks), so no group repeats.
Should 4: the notice walls are sheets pinned on bare rough stone (no backing board); the plain
        faces lift toward the outside's pale blocks, joints kept dark.
Should 5: trader slate with seven day letters and a gold underline. Should 6: five different
        order slips and a lettered carved header. Should 8: counter front, two straps, wide planks,
        one lock. Nice 9: the second pigeonhole case is its own stock, with a drawer unit.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6b2 as h  # noqa: E402

ks, px = h.ks, h.px
K, Wo, Sd, Au, Am, Cl, Az, Cr, Th, Bk, O, O1 = h.K, ks.Wo, h.Sd, h.Au, h.Am, h.Cl, h.Az, h.Cr, h.Th, h.Bk, h.O, h.O1
I, lit, dn, box, put = h.I, h.lit, h.dn, h.box, h.put
Sv = lambda s: I("silver", s)  # noqa: E731
Sg = ks.Sg


def load(n):
    return px.read_indexed(os.path.join(HERE, n + ".png")).copy()


def save(n, a):
    px.write_indexed(a, os.path.join(HERE, n + ".png"))


def label(m):
    """4-connected labels of a boolean mask."""
    lab = np.zeros(m.shape, int)
    n = 0
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x]:
            continue
        n += 1
        st = [(y, x)]
        lab[y, x] = n
        while st:
            cy, cx = st.pop()
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and m[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = n
                    st.append((ny, nx))
    return lab, n


def remap(a, table):
    out = a.copy()
    for src, dst in table.items():
        out[a == src] = dst
    return out


# ------------------------------------------------------------------ Must 1: flags and runner

WARM = {Wo(0): K(0), Wo(1): K(1), Wo(2): K(2), Wo(3): K(3), Wo(4): Cr(2), Wo(5): Cr(3)}


def flags():
    for i, n in enumerate("abcd"):
        a = remap(load("flag-" + n), WARM)
        if n in "bd":  # a rare dark slab: a middling one, not the big one
            rects = [r for r in ks.LAYOUTS[i] if 300 <= r[2] * r[3] <= 700]
            x0, y0, w, hh = rects[len(rects) // 2]
            sub = a[y0:y0 + hh, x0:x0 + w].copy()
            was_lit_edge = sub == Cr(2)
            new = remap(sub, {K(3): K(2), Cr(2): K(2), Cr(3): K(3), K(2): K(1)})
            new[0, :][was_lit_edge[0, :]] = K(3)
            new[:, 0][was_lit_edge[:, 0]] = K(3)
            a[y0:y0 + hh, x0:x0 + w] = new
        save("flag-" + n, a)
    save("doorway", remap(load("doorway"), WARM))
    save("passage", remap(load("passage"), WARM))
    r = load("rug-runner")  # the field: red weft (the outside's banner cloth)
    save("rug-runner", remap(r, {Bk(4): Cl(2), Th(4): Cl(1)}))


# ------------------------------------------------------------------ Should 4: face lift, notice walls

JOINT_ROWS = (23, 24, 35, 36, 45, 46, 47)


def lift(a, rows_off=0, seed_=1):
    """Lift block bodies toward the outside's pale stone: whole K2 blocks (flood regions) go to K3, a few
    K3 to K4. Joint rows and the dark flecks stay, so the joints read dark."""
    rng = np.random.default_rng(seed_)
    out = a.copy()
    prot = np.zeros(a.shape, bool)
    for r in JOINT_ROWS:
        if 0 <= r - rows_off < a.shape[0]:
            prot[r - rows_off] = True
    for tone, up, p in ((K(2), K(3), 0.72), (K(3), K(4), 0.22)):
        lab, n = label((a == tone) & ~prot)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() > 30 and rng.random() < p:
                out[m] = up
    return out


def faces():
    for n in ("face-plain-0", "face-plain-1", "face-plain-2", "face-window"):
        a = load(n)
        body = a[14:, :]
        a[14:, :] = lift(np.vstack([np.zeros((14, 16), np.uint8), body]), 0, hash(n) % 97)[14:]
        save(n, a)


def stone_base(w, seed_):
    a = ks.blocks(w, seed_)[14:46].copy()
    return lift(a, 14, seed_)


def pins(a, rng, n, w, hh):
    tones = [Cr(4), Cr(4), I("linen", 3), Th(4), Cr(3), I("linen", 4)]
    placed, tries = [], 0
    while len(placed) < n and tries < 400:
        tries += 1
        pw, ph = int(rng.integers(4, min(11, w - 7))), int(rng.integers(5, min(12, hh - 8)))
        x0, y0 = int(rng.integers(3, w - pw - 2)), int(rng.integers(4, hh - ph - 4))
        if any(abs(x0 - a_) < 4 and abs(y0 - b_) < 4 for a_, b_ in placed):
            continue
        placed.append((x0, y0))
        a[y0 + 1:y0 + ph + 1, x0 + 1:x0 + pw + 1] = np.where(a[y0 + 1:y0 + ph + 1, x0 + 1:x0 + pw + 1] != 0,
                                                              K(1), 0)  # the sheet's shadow on the stone
        h.sheet(a, x0, y0, pw, ph, tones[int(rng.integers(0, len(tones)))],
                ["text", "text", "head", "blank"][int(rng.integers(0, 4))], rng)
        if rng.random() < 0.3:  # a nail and a loop of cord, as a sheet tied on
            put(a, y0 + ph - 1, x0 + 1, Bk(3))


def notice(w, seed_, n):
    a = stone_base(w, seed_)
    a[:, 0] = K(1)
    a[:, w - 1] = K(1)
    a[31, :] = K(1)
    a[30, 1:w - 1] = np.where(a[30, 1:w - 1] == K(1), K(1), K(2))
    pins(a, np.random.default_rng(seed_ + 9), n, w, 32)
    return a


# ------------------------------------------------------------------ Should 8: counter front


def counter_front():
    a = load("counter-outpost")
    a[15:27, 8:88] = Sd(3)
    for x in range(8, 88, 13):  # wide planks, one joint and one lit edge each
        a[15:27, x] = Sd(2)
        a[15:27, x + 1] = Sd(4)
    rng = np.random.default_rng(5)
    for _ in range(26):  # grain
        y, x = int(rng.integers(16, 26)), int(rng.integers(9, 86))
        a[y, x:x + int(rng.integers(2, 6))] = Sd(2) if rng.random() < 0.7 else Sd(4)
    for y in (18, 23):  # two straps
        a[y:y + 2, 8:88] = K(1)
        a[y, 8:88] = K(2)
        for x in range(14, 88, 13):
            a[y, x] = K(4)
    a[15, 8:88] = Sd(2)
    a[19:24, 45:51] = Au(2)  # one lock plate, with a keyhole
    a[19, 45:51] = Au(4)
    a[23, 45:51] = Au(1)
    a[21:23, 47] = K(0)
    a[21, 48] = K(0)
    save("counter-outpost", a)


# ------------------------------------------------------------------ Must 2: crates


def barrel(a, x0, y1, w, hh):
    top = y1 - hh
    for y in range(top, y1):
        t = (y - top) / (hh - 1)
        half = w / 2 - 0.7 + 1.1 * np.sin(t * np.pi)
        cx = x0 + w / 2
        for x in range(int(np.floor(cx - half)), int(np.ceil(cx + half))):
            put(a, y, x, Sd(3))
    for y in range(top, y1):
        row = [x for x in range(x0 - 2, x0 + w + 2) if 0 <= x < a.shape[1] and a[y, x] == Sd(3)]
        if row:
            a[y, row[0]] = Sd(4)
            a[y, row[-1]] = Sd(2)
            for yy in (y,):
                put(a, yy, row[0] - 1, O)
                put(a, yy, row[-1] + 1, O)
            for x in row[2::3]:
                a[y, x] = Sd(2)
    for y in (top + 3, y1 - 4):  # iron hoops
        for x in range(x0 - 2, x0 + w + 2):
            if 0 <= x < a.shape[1] and a[y, x] != 0 and a[y, x] != O:
                a[y, x] = K(2)
                a[y + 1, x] = K(1)
        put(a, y, x0 + 2, K(4))
    a[top:top + 2, x0 + 2:x0 + w - 2] = Sd(5)  # the lid, lit
    a[top, x0 + 2:x0 + w - 2] = O
    a[y1 - 1, x0 + 1:x0 + w - 1] = O


def rope_coil(a, x0, y0, w=9, hh=5):
    for y in range(hh):
        for x in range(w):
            d = np.hypot((x - w / 2 + .5) / (w / 2), (y - hh / 2 + .5) / (hh / 2))
            if d <= 1.0 and d > 0.38:
                put(a, y0 + y, x0 + x, Bk(5) if (x + y) % 3 else Bk(4))
            elif d <= 1.0:
                put(a, y0 + y, x0 + x, Bk(1))
    a[y0 + hh - 1, x0 + 2:x0 + w - 2] = Bk(3)


def tint(a, x0, y0, x1, y1, table):
    a[y0:y1, x0:x1] = remap(a[y0:y1, x0:x1], table)


def crates():
    a = np.zeros((32, 32), np.uint8)  # a: a barrel, a pale deal crate and a rope coil
    barrel(a, 0, 32, 14, 21)  # (the counter hides the lower right, so the stack goes up)
    h.crate(a, 15, 22, 17, 10, Az(2), rope=False, plank=Sd(5))
    tint(a, 15, 22, 32, 32, {Sd(2): Sd(4), Sd(3): Sd(5), Sd(4): Sd(6)})
    h.crate(a, 17, 12, 13, 10, Cl(2), rope=True, plank=Sd(5))
    tint(a, 17, 12, 30, 22, {Sd(2): Sd(4), Sd(3): Sd(5), Sd(4): Sd(6)})
    rope_coil(a, 20, 7)
    save("crates-a", a)
    b = np.zeros((32, 32), np.uint8)  # b: two grey sacks and a sage painted crate
    h.sack(b, 0, 32, 13, 16, 31)
    h.sack(b, 10, 32, 11, 12, 33)
    tint(b, 0, 14, 22, 32, {Th(2): Sv(2), Th(3): Sv(3), Th(4): Sv(4)})
    h.crate(b, 20, 21, 12, 11, None, rope=False)
    tint(b, 20, 21, 32, 32, {Sd(2): Sg(2), Sd(3): Sg(3), Sd(4): Sg(4), Sd(5): Sg(4)})
    b[25, 21:31] = Sg(2)
    b[24, 24:28] = Bk(3)
    save("crates-b", b)
    c = np.zeros((32, 32), np.uint8)  # c: an iron bound trunk, a jug, leaning planks
    box(c, 0, 19, 23, 31, Sd(2), O)
    c[20, 1:23] = Sd(3)
    c[21:30, 1:23] = Sd(2)
    for x in (4, 19):
        c[19:32, x:x + 2] = K(1)
        c[19:32, x] = K(2)
        c[22, x] = K(4)
        c[28, x] = K(4)
    c[17:19, 1:23] = Sd(3)  # the lid
    c[17, 1:23] = O
    c[18, 1:23] = Sd(4)
    c[22:26, 10:14] = Au(2)
    c[22, 10:14] = Au(4)
    c[23:25, 11] = K(0)
    for i, x in enumerate((25, 27, 29)):  # three planks leaning on the wall
        c[4 + i * 2:32, x:x + 2] = Sd(5) if i != 1 else Sd(4)
        c[4 + i * 2:32, x] = Sd(6)
        c[4 + i * 2:32, x + 1] = Sd(3)
        c[4 + i * 2, x:x + 2] = O
        c[8 + i * 3, x] = K(4)
    for y in range(7, 17):  # an amphora on the trunk
        t = (y - 7) / 9
        half = 1.5 + 3.2 * np.sin(min(1, t * 1.15) * np.pi * .8) if y > 9 else 1.8
        for x in range(int(8 - half), int(8 + half)):
            put(c, y, x, Am(2))
        put(c, y, int(8 - half), Am(3))
        put(c, y, int(8 + half) - 1, Am(1))
    c[6, 6:10] = Am(3)
    c[10, 5:12] = np.where(c[10, 5:12] != 0, Am(1), 0)
    save("crates-c", c)


# ------------------------------------------------------------------ Should 5 and 6: slate, orders

GLYPH = {"M": "101111111101101", "T": "111010010010010", "W": "101101111111101", "F": "111100110100100",
         "S": "011100010001110", "A": "010101111101101", "K": "101101110101101"}


def glyph(a, y0, x0, ch, col):
    g = GLYPH[ch]
    for i, c in enumerate(g):
        if c == "1":
            put(a, y0 + i // 3, x0 + i % 3, col)


def trader():
    a = load("display-trader")
    a[0:16, :] = 0
    a[14:24, 6:8] = Sd(2)
    a[14:24, 24:26] = Sd(2)
    box(a, 0, 0, 31, 15, Sd(3))  # a heavier frame, two rows lit
    a[1:3, 1:31] = Sd(5)
    a[3:14, 1:31] = Sd(2)
    a[13, 1:31] = Sd(1)
    a[3:13, 2:30] = K(1)
    a[3, 2:30] = K(2)
    a[3:13, 2] = K(2)
    for i, ch in enumerate("MTWTFSS"):
        glyph(a, 4, 3 + i * 4, ch, Cr(3) if i != 3 else Cr(4))
    a[10, 3:29] = Cr(1)
    a[10, 15:18] = Cr(1)
    a[10:12, 14:19] = Au(3)  # the market day (Thursday) underlined in gold, two rows
    a[11, 14:19] = Au(2)
    save("display-trader", a)


def orders():
    w, hh = 24, 32
    a = h.frame(w, hh, Sd(1), dark=True)
    a[2:hh - 2, 3:w - 3] = Sd(1)
    a[3:10, 3:w - 3] = Sd(2)  # the carved header plank, a word on it
    a[3, 3:w - 3] = Sd(4)
    a[9, 3:w - 3] = O1
    for i, ch in enumerate("TASK"):
        glyph(a, 4, 5 + i * 4, ch, Au(2))
        for k, c in enumerate(GLYPH[ch]):
            if c == "1" and k < 3:
                put(a, 4, 5 + i * 4 + k, Au(4))
    # slip 1: big cream sheet, a red wax seal
    a[11:20, 4:13] = Cr(4)
    a[11, 4:13] = Cr(4)
    a[19, 4:13] = Cr(2)
    for y in (13, 15):
        a[y, 5:11] = Cr(2)
    a[17:19, 7:9] = Cl(3)
    a[16:17, 8] = Cl(2)
    # slip 2: small, folded, linen, a diagonal fold
    a[13:20, 14:20] = I("linen", 3)
    a[13, 14:20] = I("linen", 4)
    a[19, 14:20] = I("linen", 2)
    for k in range(6):
        put(a, 13 + k, 14 + k, I("linen", 2))
    a[15, 15:18] = Cr(2)
    # slip 3: brown paper wrapped in string
    a[21:30, 5:13] = Th(4)
    a[21, 5:13] = Th(5)
    a[29, 5:13] = Th(2)
    a[21:30, 8] = Bk(3)
    a[24, 5:13] = Bk(3)
    a[24, 8] = Bk(1)
    put(a, 23, 9, Bk(3))
    # slip 4: tall cream slip with a red border and a black stamp
    a[21:29, 14:20] = Cr(3)
    a[21:29, 14] = Cl(3)
    a[21:29, 19] = Cl(3)
    a[21, 14:20] = Cl(3)
    a[28, 14:20] = Cl(3)
    a[23:25, 16:18] = O1
    a[26, 15:19] = Cr(1)
    for y, x in ((11, 5), (13, 15), (21, 6), (21, 15)):
        put(a, y, x, Au(3))
    save("board-orders", a)


# ------------------------------------------------------------------ Nice 9: second case


def drawer_unit(a, x0, x1, y_top):
    a[24:48, x0:x1 + 1] = 0
    y1 = 47
    box(a, x0, y_top, x1, y1, Sd(3))
    a[y_top + 1, x0 + 1:x1] = Sd(5)
    for i, y in enumerate((y_top + 3, y_top + 8)):
        a[y:y + 4, x0 + 2:x1 - 1] = Sd(2)
        a[y, x0 + 2:x1 - 1] = Sd(4)
        a[y + 3, x0 + 2:x1 - 1] = Sd(1)
        a[y + 1:y + 3, (x0 + x1) // 2 - 1:(x0 + x1) // 2 + 2] = Au(3)
    a[y1 - 2:y1, x0 + 2:x1 - 1] = Sd(1)
    h.parcel(a, x0 + 3, y_top - 6, 9, 6, False, Th(4))
    h.parcel(a, x0 + 11, y_top - 4, 8, 4, True)


def second_case():
    c = h.case(31)
    # skip the middle cubby of the second row, and empty one on the third
    for r, ci in ((1, 1), (2, 0)):
        y1 = 43 - r * 9
        y0 = y1 - 7
        cols = [(14, 19), (21, 26), (28, 33)]
        c0, c1 = cols[ci]
        c[y0:y1 + 1, c0:c1 + 1] = Sd(1)
        c[y1 + 1, c0 - (0 if ci == 0 else 1):c1 + (1 if ci < 2 else 0) + 1] = Sd(4)
    drawer_unit(c, 41, 62, 33)
    save("pigeonholes-r", c[:, ::-1].copy())


def main():
    flags()
    faces()
    save("notice-wall", notice(48, 7, 8))
    save("notice-side", notice(16, 8, 3))
    counter_front()
    crates()
    trader()
    orders()
    second_case()
    ks.SHEET_ROWS[3].count("crates-c") or None
    px.write_indexed(ks.sheet(ks.load()), os.path.join(HERE, "set-sheet.png"))
    print("V6d1 hand edits written")


if __name__ == "__main__":
    main()
