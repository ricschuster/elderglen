"""V6b2 (note 136, V6): one-off hand shape pass on the Outpost built-ins, plus the flag hollows.
Run once; the PNGs are the source afterwards (seed.py stays frozen, its built-in functions are no
longer used). Writes counter-outpost, pigeonholes, pigeonholes-r, crates-a/-b, notice-wall,
notice-side, board-news, board-orders, bench, display-trader, and softens the worn hollows of
flag-a..d and doorway (same rng draws as the seed, so nothing else in the flags moves).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location("kseed", os.path.join(HERE, "seed.py"))
ks = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ks)
px = ks.px
K, Lw, Sd, Au, Am, Cl, Az, Cr, Th, Bk, Wo = ks.K, ks.Lw, ks.Sd, ks.Au, ks.Am, ks.Cl, ks.Az, ks.Cr, ks.Th, ks.Bk, ks.Wo
O, O1, I, box, lit, dn = ks.O, ks.O1, ks.I, ks.box, ks.lit, ks.step_down
Lin = lambda s: I("linen", s)  # noqa: E731


def save(name, a):
    px.write_indexed(a, os.path.join(HERE, name + ".png"))


def put(a, y, x, v):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = v


# ------------------------------------------------------------------ small things


def sack(a, x0, y1, w, h, seed_):
    rng = np.random.default_rng(seed_)
    top = y1 - h
    for y in range(top + 3, y1):
        t = (y - top - 3) / max(1, h - 4)
        half = (w / 2) * (0.62 + 0.38 * np.sin(min(1, t * 1.25 + 0.1) * np.pi / 2))
        cx = x0 + w / 2
        for x in range(int(np.floor(cx - half)), int(np.ceil(cx + half))):
            put(a, y, x, Th(3))
    m = (a[top:y1, x0:x0 + w] != 0)
    for y in range(top, y1):
        row = [x for x in range(x0, x0 + w) if a[y, x] == Th(3)]
        if not row:
            continue
        a[y, row[0]] = Th(4)
        a[y, row[-1]] = Th(2)
        put(a, y, row[0] - 1, Bk(1))
        put(a, y, row[-1] + 1, Bk(1))
    for x in range(x0 + 1, x0 + w - 1):
        if a[y1 - 1, x] == Th(3):
            a[y1 - 1, x] = Th(2)
    for _ in range(w * h // 18):  # weave flecks
        yy, xx = int(rng.integers(top + 4, y1 - 1)), int(rng.integers(x0 + 2, x0 + w - 2))
        if a[yy, xx] == Th(3):
            a[yy, xx] = Th(4) if rng.random() < 0.5 else Th(2)
    cx = x0 + w // 2
    a[top:top + 3, cx - 1:cx + 2] = Th(3)  # the gathered neck
    a[top, cx - 1:cx + 2] = Th(4)
    a[top + 2, cx - 2:cx + 3] = Bk(3)  # the cord
    a[top + 1, cx - 2] = Th(4)
    a[top + 1, cx + 2] = Th(2)
    put(a, top - 1, cx - 1, Bk(1))
    put(a, top - 1, cx, Bk(1))
    put(a, top - 1, cx + 1, Bk(1))
    put(a, y1 - h // 2, x0 + w // 2 - 1, Cr(4))  # a stencil mark
    put(a, y1 - h // 2, x0 + w // 2, Cr(4))
    put(a, y1 - h // 2 + 1, x0 + w // 2, Cl(2))


def crate(a, x0, y0, w, h, tag=None, rope=True, plank=Sd(3)):
    box(a, x0, y0, x0 + w - 1, y0 + h - 1, plank)
    a[y0 + 1, x0 + 1:x0 + w - 1] = Sd(5)
    a[y0 + h - 2, x0 + 1:x0 + w - 1] = Sd(2)
    a[y0 + 1:y0 + h - 1, x0 + 1] = Sd(4)
    a[y0 + 1:y0 + h - 1, x0 + w - 2] = Sd(2)
    for y in range(y0 + 4, y0 + h - 2, 4):  # plank joints
        a[y, x0 + 1:x0 + w - 1] = Sd(2)
    a[y0:y0 + h, x0] = O
    for yy in (y0 + 2, y0 + h - 3):  # nails
        put(a, yy, x0 + 2, K(4))
        put(a, yy, x0 + w - 3, K(4))
    if rope:
        for x in range(x0 + 1, x0 + w - 1):
            put(a, y0 + h // 2, x, Bk(4) if x % 2 else Bk(3))
        a[y0 + 1:y0 + h - 1, x0 + w // 2] = Bk(3)
        put(a, y0 + h // 2, x0 + w // 2, Bk(4))
        put(a, y0 + h // 2 + 1, x0 + w // 2 + 1, Bk(2))
    if tag:
        tx, ty = x0 + 2, y0 + 2
        a[ty:ty + 4, tx:tx + 5] = Cr(4)
        a[ty, tx:tx + 5] = Cr(3)
        a[ty + 1, tx + 1:tx + 4] = tag
        a[ty + 2, tx + 1:tx + 3] = O1


def parcel(a, x0, y0, w, h, seal=True, tone=None):
    tone = tone or Th(3)
    box(a, x0, y0, x0 + w - 1, y0 + h - 1, tone, Bk(1))
    a[y0 + 1, x0 + 1:x0 + w - 1] = lit(tone)
    a[y0 + h - 2, x0 + 1:x0 + w - 1] = dn(tone)
    a[y0 + 1:y0 + h - 1, x0 + w // 2] = Bk(3)
    a[y0 + h // 2, x0 + 1:x0 + w - 1] = Bk(3)
    if seal:
        a[y0 + h // 2 - 1:y0 + h // 2 + 1, x0 + w // 2 + 1:x0 + w // 2 + 3] = Cl(2)


# ------------------------------------------------------------------ counter


def counter():
    a = np.zeros((32, 96), np.uint8)
    # base: rough stone ends and plinth, iron strapped oak planks between
    a[15:32, :] = K(2)
    for x0, x1 in ((0, 8), (88, 96)):  # stone piers with rough blocks
        for y0, y1 in ((15, 22), (22, 27), (27, 32)):
            a[y0:y1, x0:x1] = K(3) if (y0 + x0) % 2 else K(2)
            a[y0, x0:x1] = lit(a[y0 + 1, x0])
            a[y1 - 1, x0:x1] = K(1)
        a[15:32, x1 - 1 if x0 == 0 else x0] = K(1)
    a[27:32, 8:88] = K(2)  # a plinth of rough stone under the oak
    for x in range(8, 88, 11):
        a[27:32, x] = K(1)
    for x in range(8, 88, 7):
        a[27, x:x + 4] = K(3)
    a[15:27, 8:88] = Sd(3)
    for x in range(8, 88, 6):  # plank joints
        a[15:27, x] = Sd(2)
        a[15:27, x + 1] = Sd(4)
    for y in (18, 23):  # iron straps with rivets and a ring pull
        a[y:y + 2, 8:88] = K(1)
        a[y, 8:88] = K(2)
        for x in range(10, 88, 6):
            a[y, x] = K(4)
    for x in (30, 58):
        a[17:25, x:x + 3] = K(1)  # a vertical iron band
        a[20:22, x + 1] = Au(3)
    a[15, 8:88] = Sd(2)
    a[31, :] = O
    a[27:32, 0] = O
    a[27:32, 95] = O
    # the top: a heavy oak slab, overhanging, grain, a lit front edge
    a[8:15, 0:96] = Sd(3)
    a[8, :] = O
    a[9, 1:95] = Sd(5)
    a[10, 1:95] = Sd(4)
    a[13, 1:95] = Sd(2)
    a[14, :] = O
    a[8:15, 0] = O
    a[8:15, 95] = O
    rng = np.random.default_rng(3)
    for _ in range(40):
        y, x = int(rng.integers(10, 13)), int(rng.integers(2, 90))
        a[y, x:x + int(rng.integers(3, 7))] = Sd(2) if rng.random() < 0.6 else Sd(4)
    for x in (12, 40, 68, 84):
        a[11, x] = K(4)
    # the brass bell on a block
    a[6:8, 16:22] = Sd(2)
    a[2:6, 17:21] = Au(3)
    a[1, 18:20] = Au(4)
    a[0, 18:20] = Au(2)
    a[6, 17:21] = Au(2)
    a[3, 17] = Au(4)
    a[5, 16] = a[5, 21] = Au(2)
    a[6, 15] = Au(3)  # the push
    # a rolled ledger spine and the open ledger
    a[3:8, 34:54] = Cr(4)
    a[3, 34:54] = Cr(3)
    a[7, 34:54] = Cl(1)
    a[3:8, 43:45] = Cr(2)
    for y in (4, 6):
        a[y, 36:42] = Cr(2)
        a[y, 46:52] = Cr(2)
    a[4, 36:39] = Cl(2)
    a[5, 46:50] = Cr(2)
    # a quill in a pot, slips
    a[4:8, 58:62] = Az(2)
    a[3, 58:62] = Az(3)
    a[0:4, 60] = Cr(4)
    a[0:2, 61] = Cr(3)
    a[5:8, 64:69] = Cr(3)
    a[5, 64:69] = Cr(4)
    a[7, 64:69] = Cr(2)
    # two wrapped parcels, one with a seal
    parcel(a, 72, 2, 12, 6, True)
    parcel(a, 85, 4, 8, 4, False, Th(2))
    a[4:6, 86:90] = Cr(4)
    # a small brass scale, left end
    a[3:8, 5] = Au(2)
    a[2, 2:9] = Au(3)
    a[3:5, 2:4] = Au(2)
    a[3:5, 7:9] = Au(2)
    a[5, 3] = Au(1)
    a[5, 8] = Au(1)
    return a


# ------------------------------------------------------------------ pigeonhole cases in the arch


def case(seed_):
    """64x48: a case sitting inside the left arch recess (the picture stands 16 px into the floor,
    its foot is the key frame's row 4); the top follows the arch head with the shade left around it;
    the stone right of the arch gets a low parcel shelf."""
    rng = np.random.default_rng(seed_)
    a = np.zeros((48, 64), np.uint8)
    cx, spring, rad = 23.5, 31, 12

    def top_y(x):
        dx = abs(x - cx)
        return int(round(spring - np.sqrt(max(0.0, rad * rad - dx * dx)) + 3 - 16))

    X0, X1, Y1 = 13, 34, 47
    for x in range(X0, X1 + 1):
        t = top_y(x)
        a[t:Y1 + 1, x] = Sd(3)
        a[t, x] = O
        a[t + 1, x] = Sd(5)
        if x > X0 and top_y(x - 1) < t:
            a[top_y(x - 1):t, x - 1] = O
        if x < X1 and top_y(x + 1) < t:
            a[top_y(x + 1):t, x + 1] = O
    a[top_y(X0):Y1 + 1, X0] = O
    a[top_y(X1):Y1 + 1, X1] = O
    a[Y1, X0:X1 + 1] = O
    a[44:47, X0 + 1:X1] = Sd(2)  # the plinth
    a[44, X0 + 1:X1] = Sd(4)
    a[46, X0 + 1:X1] = Sd(1)
    for x in (X0 + 1, X1 - 1):
        a[top_y(x) + 2:44, x] = Sd(4) if x == X0 + 1 else Sd(2)
    cols = [(14, 19), (21, 26), (28, 33)]
    for r in range(4):
        y1 = 43 - r * 9
        y0 = y1 - 7
        for ci, (c0, c1) in enumerate(cols):
            if r == 3 and ci != 1:
                continue
            a[y0:y1 + 1, c0:c1 + 1] = Sd(1)
            a[y1 + 1, c0 - (0 if ci == 0 else 1):c1 + (1 if ci < 2 else 0) + 1] = Sd(4)
            roll = rng.random()
            n = int(rng.integers(1, 3))
            if roll < 0.62:  # standing letters
                for k in range(n):
                    lx = c0 + 1 + k * 3
                    h = int(rng.integers(4, 7))
                    tone = Cr(4) if rng.random() < 0.6 else Lin(3)
                    a[y1 - h + 1:y1 + 1, lx:lx + 2] = tone
                    a[y1 - h + 1, lx:lx + 2] = Cr(2)
            elif roll < 0.85:  # a tied bundle
                a[y1 - 3:y1 + 1, c0:c1 + 1] = Cr(3)
                a[y1 - 1, c0:c1 + 1] = Bk(3)
                a[y1 - 3, c0:c1 + 1] = Cr(4)
            a[y0, c0:c1 + 1] = Sd(1)
    a[8:11, 22:25] = Au(2)  # a brass boss on the head
    a[8, 23] = Au(4)
    # the low parcel shelf on the stone to the right of the arch
    sx0, sx1 = 41, 62
    a[24:48, sx0:sx1 + 1] = 0
    for yb in (33, 41):
        a[yb:yb + 2, sx0:sx1 + 1] = Sd(4)
        a[yb + 1, sx0:sx1 + 1] = Sd(2)
    a[33:48, sx0:sx0 + 2] = Sd(3)
    a[33:48, sx1 - 1:sx1 + 1] = Sd(2)
    a[47, sx0:sx1 + 1] = O
    a[34:41, sx0 + 2:sx1 - 1] = Sd(1)
    a[42:47, sx0 + 2:sx1 - 1] = Sd(1)
    a[32, sx0:sx1 + 1] = O
    a[33, sx0:sx1 + 1] = Sd(5)
    parcel(a, 43, 35, 8, 6, True)
    parcel(a, 52, 37, 8, 4, False, Th(2))
    parcel(a, 43, 42, 9, 4, False, Th(4))
    parcel(a, 54, 43, 7, 4, True, Th(4))
    # on top: a tied stack and a sack
    parcel(a, 43, 26, 10, 6, True)
    sack(a, 52, 32, 9, 8, 9)
    return a


# ------------------------------------------------------------------ benches


def bench():
    """64x28: a heavy oak settle from the front: solid ends, a high panelled back, a deep seat."""
    a = np.zeros((28, 64), np.uint8)
    # high back
    box(a, 4, 0, 59, 15, Sd(3))
    a[1, 5:59] = Sd(5)
    a[2, 5:59] = Sd(4)
    for x0 in (7, 24, 41):  # three raised panels
        box(a, x0, 5, x0 + 14, 14, Sd(2), Sd(1))
        a[6, x0 + 1:x0 + 14] = Sd(3)
        a[6:14, x0 + 1] = Sd(3)
        a[13, x0 + 1:x0 + 14] = Sd(4)
        a[6:14, x0 + 13] = Sd(4)
        a[8, x0 + 4:x0 + 11] = Sd(3)
    a[4, 5:59] = Sd(2)
    # solid ends with finials
    for x0 in (0, 59):
        box(a, x0, 3, x0 + 4, 26, Sd(3))
        a[4:26, x0 + 1] = Sd(4) if x0 == 0 else Sd(4)
        a[4:26, x0 + 3] = Sd(2)
        a[1:3, x0 + 1:x0 + 4] = Sd(4)
        a[0, x0 + 1:x0 + 4] = O
        a[1, x0 + 2] = Au(3)
    a[25, 0:5] = Sd(2)
    a[25, 59:64] = Sd(2)
    # seat and apron
    box(a, 5, 15, 58, 19, Sd(4))
    a[16, 6:58] = Sd(5)
    a[18, 6:58] = Sd(3)
    a[19, 5:59] = O
    a[20:25, 5:59] = Sd(2)
    a[20, 5:59] = Sd(1)
    for x in range(8, 58, 9):
        a[21:24, x] = Sd(3)
    a[24, 5:59] = O
    a[25:27, 6:10] = Sd(2)
    a[25:27, 54:58] = Sd(2)
    return a


# ------------------------------------------------------------------ boards


def pin(a, y, x, col=None):
    put(a, y, x, col if col is not None else Au(3))


def sheet(a, x0, y0, w, h, tone, kind, rng):
    a[y0:y0 + h, x0:x0 + w] = tone
    a[y0 + h - 1, x0:x0 + w] = dn(tone)
    a[y0, x0:x0 + w] = lit(tone)
    if w >= 7 and rng.random() < 0.5:
        put(a, y0, x0 + w - 1, 0 if False else dn(tone))  # a torn corner shade
        put(a, y0 + 1, x0 + w - 1, dn(tone))
    if kind == "text":
        for y in range(y0 + 2, y0 + h - 1, 2):
            n = int(rng.integers(max(2, w // 2), max(3, w - 2)))
            a[y, x0 + 1:x0 + 1 + n] = Cr(2) if tone != Th(4) else Th(2)
    elif kind == "head":
        a[y0 + 1:y0 + 3, x0 + 1:x0 + w - 1] = O1
        for y in range(y0 + 4, y0 + h - 1, 2):
            a[y, x0 + 1:x0 + w - 1] = Cr(2)
    pin(a, y0, x0 + w // 2 + int(rng.integers(-1, 2)), Au(3) if rng.random() < 0.6 else Cl(3))


def frame(w, h, face, dark=False, roof=0):
    a = np.zeros((h, w), np.uint8)
    f, fl, fd = (Sd(1), Sd(2), O1) if dark else (Sd(2), Sd(4), Sd(1))
    box(a, 0, roof, w - 1, h - 1, face, O)
    a[roof + 1, 1:w - 1] = fl
    a[roof + 1:h - 1, 1] = fl
    a[roof + 2:h - 2, 2] = f
    a[h - 2, 1:w - 1] = fd
    a[roof + 1:h - 1, w - 2] = fd
    a[roof + 2, 2:w - 2] = fd
    for (y, x) in ((roof + 2, 2), (roof + 2, w - 3), (h - 3, 2), (h - 3, w - 3)):
        put(a, y, x, Au(2) if dark else K(4))
    return a


def pinwall(w, h, seed_, density, dark_frame=False):
    """A pinned wall: sheets of mixed sizes and tones, overlapping, not on a grid."""
    rng = np.random.default_rng(seed_)
    a = frame(w, h, Th(3))
    a[2:h - 2, 3:w - 3] = Th(3)
    placed = []
    tones = [Cr(4), Cr(4), Lin(3), Th(4), Cr(3), I("linen", 4)]
    tries = 0
    while len(placed) < density and tries < 400:
        tries += 1
        pw, ph = int(rng.integers(4, min(11, w - 8))), int(rng.integers(5, min(12, h - 6)))
        x0, y0 = int(rng.integers(4, w - pw - 3)), int(rng.integers(4, h - ph - 3))
        if any(abs(x0 - px_) < 4 and abs(y0 - py_) < 4 for px_, py_, *_ in placed):
            continue
        placed.append((x0, y0, pw, ph))
        sheet(a, x0, y0, pw, ph, tones[int(rng.integers(0, len(tones)))], ["text", "text", "head", "blank"][int(rng.integers(0, 4))], rng)
    return a


def news_board():
    """24x32: a small shingled hood, a weathered oak frame, sheets of different sizes pinned on."""
    w, h = 24, 32
    a = frame(w, h, Th(3), roof=7)
    a[9:h - 2, 3:w - 3] = Th(3)
    # the hood: a peaked shingle roof with a drip edge
    for y in range(0, 8):
        x0 = max(0, 9 - y * 2)
        a[y, x0:w - x0] = Sd(2) if y % 2 else Sd(1)
        a[y, x0] = O
        a[y, w - 1 - x0] = O
    a[0, 8:16] = O
    a[7, :] = O
    for y in range(1, 7):
        for x in range(max(1, 9 - y * 2 + 1), min(w - 1, w - (9 - y * 2) - 1), 4):
            a[y, x] = Sd(3)
    a[6, 1:w - 1] = Sd(4)
    a[5, 5:19] = Sd(3)
    rng = np.random.default_rng(21)
    sheet(a, 4, 10, 10, 12, Cr(4), "head", rng)  # the broadsheet
    sheet(a, 15, 10, 5, 7, Lin(3), "text", rng)
    sheet(a, 16, 18, 4, 5, Th(4), "text", rng)
    sheet(a, 5, 23, 7, 5, Cr(3), "text", rng)
    sheet(a, 13, 24, 7, 4, Cr(4), "blank", rng)
    a[24:26, 14:19] = Cl(1)  # a red seal band
    return a


def orders_board():
    """24x32: a darker oak frame, a carved gold header, sealed order slips tied with cord."""
    w, h = 24, 32
    a = frame(w, h, Sd(1), dark=True)
    a[2:h - 2, 3:w - 3] = Sd(1)
    a[3:8, 3:w - 3] = Sd(2)  # the carved header plank
    a[3, 3:w - 3] = Sd(4)
    a[7, 3:w - 3] = O1
    for x in range(5, w - 5, 3):
        a[4:7, x] = Au(2)  # carved rune strokes
        a[4, x] = Au(4)
    a[5, 5:w - 5] = Au(2)
    for i, (y, x0, ww, hh) in enumerate(((10, 4, 9, 9), (12, 14, 6, 7), (21, 5, 7, 8), (20, 14, 6, 9))):
        a[y:y + hh, x0:x0 + ww] = Cr(3) if i % 2 else Cr(4)
        a[y, x0:x0 + ww] = Cr(4)
        a[y + hh - 1, x0:x0 + ww] = Cr(2)
        a[y + 2, x0 + 1:x0 + ww - 1] = Cr(2)
        a[y + 4, x0 + 1:x0 + ww - 2] = Cr(2)
        a[y + hh - 3:y + hh - 1, x0 + ww // 2:x0 + ww // 2 + 2] = Cl(2)  # a wax seal
        a[y + hh - 4:y + hh - 2, x0 + ww // 2 - 1] = Cl(1)
        put(a, y, x0 + 1, Au(3))
    return a


# ------------------------------------------------------------------ crates and display


def crates_a():
    a = np.zeros((32, 32), np.uint8)
    crate(a, 1, 19, 22, 13, Cl(2))
    crate(a, 21, 22, 10, 10, Az(2), rope=False)
    sack(a, 2, 19, 11, 13, 5)
    parcel(a, 15, 11, 10, 8, True)
    return a


def crates_b():
    a = np.zeros((32, 32), np.uint8)
    crate(a, 2, 21, 28, 11, Au(2), rope=False)
    crate(a, 4, 11, 14, 10, Cl(2))
    sack(a, 19, 21, 11, 11, 12)
    a[5:11, 7:13] = Th(3)  # a flat letter box
    a[5, 7:13] = Th(4)
    a[9:11, 9:11] = Cr(4)
    a[6:9, 14] = Cr(4)
    return a


def display():
    a = np.zeros((40, 32), np.uint8)
    # the slate on two posts, behind the goods
    a[14:24, 6:8] = Sd(2)
    a[14:24, 24:26] = Sd(2)
    box(a, 3, 0, 28, 15, Sd(3))
    a[1, 4:28] = Sd(5)
    a[2:14, 4:28] = Sd(2)
    a[3:14, 5:27] = K(1)  # the slate
    a[3, 5:27] = K(2)
    a[3:14, 5] = K(2)
    for i, x in enumerate(range(7, 26, 3)):  # seven day marks in chalk
        a[5, x:x + 2] = Cr(4)
        a[6, x] = Cr(3)
        h = (3, 5, 2, 4, 5, 3, 2)[i]
        a[8:8 + h, x] = Cr(2)
    a[11, 7:25] = Cr(3)
    a[11, 13:16] = Au(3)
    a[12, 13:16] = Au(2)  # the market day underlined in gold
    # the table
    box(a, 0, 24, 31, 28, Sd(4))
    a[25, 1:31] = Sd(5)
    a[27, 1:31] = Sd(3)
    a[29:37, 1:31] = Cr(3)
    for x in range(2, 30, 4):
        a[29:37, x] = Cr(2)
    a[36, 1:31] = Cr(2)
    a[37:40, 2:5] = Sd(2)
    a[37:40, 27:30] = Sd(2)
    # goods on the table: cloth bolt, jar, pot, bread basket, a small crate
    a[18:24, 2:8] = Cl(2)
    a[18, 2:8] = Cl(3)
    a[20, 2:8] = Cl(1)
    a[19:24, 9:13] = I("azure", 2)
    a[18, 10:12] = Az(3)
    a[17, 10:12] = Au(3)
    a[20:24, 14:21] = Th(3)
    a[20, 14:21] = Th(4)
    a[21, 15:20] = Am(2)
    a[22, 14:21] = Th(2)
    a[18:24, 22:29] = Au(2)
    a[18, 22:29] = Au(4)
    a[19:21, 24:27] = Au(3)
    return a


# ------------------------------------------------------------------ flag hollows


def soft_hollow(a, rng, x0, y0, w, h, body):
    """Same rng draws as `ks.hollow`, softer: no outline. A few darker flecks scattered inside the
    dish, a lit lower rim only."""
    if w < 17 or h < 15:
        return
    cx, cy = int(rng.integers(x0 + 8, x0 + w - 8)), int(rng.integers(y0 + 7, y0 + h - 7))
    rx, ry = int(rng.integers(6, 10)), int(rng.integers(3, 5))
    ph = rng.random(6) * 0.5
    m = np.zeros(a.shape, bool)
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            ang = np.arctan2((y - cy) / ry, (x - cx) / rx)
            lim = 1.0 + 0.35 * (np.sin(ang * 3 + ph[0] * 6) * ph[1])
            if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) < lim and x0 + 1 < x < x0 + w - 2 and y0 + 1 < y < y0 + h - 2:
                m[y, x] = True
    soft = np.random.default_rng(int(cx * 131 + cy))
    for y, x in zip(*np.nonzero(m)):
        if (not m[y - 1, x] or not m[y, x - 1]) and rng.random() < 0.6:
            pass  # the dark upper rim outline is dropped
        elif (not m[y + 1, x] or not m[y, x + 1]) and rng.random() < 0.6:
            a[y, x] = lit(body)
    for y, x in zip(*np.nonzero(m)):  # a slightly darker, thin dithered patch inside
        if m[y - 1, x] and m[y, x - 1] and m[y + 1, x] and m[y, x + 1] and soft.random() < 0.3:
            a[y, x] = dn(body)


def flags_soft():
    ks.hollow = soft_hollow
    out = {}
    for i, n in enumerate("abcd"):
        out["flag-" + n] = ks.flags(60 + i, ks.LAYOUTS[i])
    out["doorway"] = ks.doorway()
    return out


def main():
    soft = flags_soft()
    for n, a in soft.items():
        save(n, a)
    save("counter-outpost", counter())
    c = case(12)
    save("pigeonholes", c)
    save("pigeonholes-r", c[:, ::-1].copy())
    save("crates-a", crates_a())
    save("crates-b", crates_b())
    save("notice-wall", pinwall(48, 32, 7, 9))
    save("notice-side", pinwall(16, 32, 8, 4))
    save("board-news", news_board())
    save("board-orders", orders_board())
    save("bench", bench())
    save("display-trader", display())
    print("wrote the V6b2 built-ins and the softened flags")


if __name__ == "__main__":
    main()
