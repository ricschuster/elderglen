"""V5a (note 136, V5): the dwarf interior set, seed (structure pass) for the library.

    python3 art-source/interiors/dwarf/seed.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/dwarf/seed.py --force    # reseed every PNG (loses hand work)
    python3 art-source/interiors/dwarf/seed.py --sheet    # rebuild set-sheet.png from the PNGs

FROZEN = True since V5b1: the shell PNGs are hand edited and are the source; the built-ins still
seed (V5b2). `render` (pilasters, rim) stays a rule.

The lamp makers' library (owner rulings 2026-12-15d), drawn on the human set's system (note 133:
16 by 48 face strips, the rim rule, 48 by 48 floor blocks cut in ninths):

- **Faces** (16x48): `face-plain-0`, `-plain-1`, `-carved`: pale dressed stone blocks in
  staggered courses under a carved band (a running key pattern), a dark plinth. The square
  pilasters are a rule in code (`pilasters`, ruling 1): every face run is cut into bays of about
  `BAY` cells and a pilaster with a capital and a base stands on each bay edge and room corner.
  `pilaster-sample` shows a 6 wide run.
- **Rims:** square rooms, a warm stone bevel (`rim_colour`); `cap-*`, `corner-out-*` are cut from
  a sample room.
- **Floors** (48x48): `flag-a` to `-d`, square dressed flags (one a cell) in warm grey `wool` with
  a few `stone` and `siding` flags; `rug-hall` (64x64, the hall's rug cells), `rug-room` (48x32)
  and `rug-long` (80x32): the woven dwarf rug, deep red field, gold key border, diamond lozenges
  (ruling 2). `doorway`, `passage`.
- **Windows** (16x32 wall pieces): `window`, a tall round headed stone window with lead lights;
  `window-night` with the night glass (`azure` 0 and 1, as every set).
- **Lamps:** `lamp`, `lamp-lit` (16x20, the brass pilaster lamp, ruling 3); `hearth`, `hearth-lit`
  (32x48, the reading nook) and `hearth-wide`, `-wide-lit` (48x48, Dunmar's living area).
- **Built-ins:** `shelf-books-0`, `-1`, `shelf-scrolls`, `shelf-ledgers` (16x36, against a wall);
  `stack-books-0`, `-1`, `stack-scrolls`, `stack-ledgers` (16x48, the free standing two deep
  cases); `shelf-side` (16x32, a case seen end on), `low-shelf` (16x32, a book chest);
  `counter-left`, `-mid`, `-mid-b`, `-right` (16x32, the 5 wide counter); `reading-table`
  (64x40); `display-case` (32x44); `kcounter`, `ksink`, `kstove` (16x32), `klarder` (16x48);
  `pantry-shelf-0`, `-1` (16x36); `stand-dwarf` (16x32, the furniture stand, note 132).

`render` composes a map's shell and returns it with the pilaster positions (the key frame hangs
the lamps on them).
"""
import importlib.util
import os
import sys

import numpy as np

FROZEN = True  # V5b1: the shell PNGs are the source now; `render` (pilasters, rim) stays a rule

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("hseed", os.path.join(HERE, "..", "human", "seed.py"))
hseed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hseed)

TS, R = hseed.TS, hseed.R
I, step_down, distance = hseed.I, hseed.step_down, hseed.distance
O, O1, VOID = hseed.O, hseed.O1, hseed.VOID


def K(s):
    return I("stone", s)  # the dressed stone: warm grey, 0 to 4


def Lw(s):
    return I("limewash", s)  # the palest dressed faces and the pilaster light


def Wo(s):
    return I("wool", s)  # the floor flags


def Sd(s):
    return I("siding", s)  # dark oak: cases, counter, tables


def Au(s):
    return I("gold", s)  # brass


def Am(s):
    return I("amber", s)


def Cl(s):
    return I("cloth", s)  # the rug's deep red


def Az(s):
    return I("azure", s)


def Gl(s):
    return I("glass", s)


def Cr(s):
    return I("cream", s)


def lit(i):
    return px.INDEX_OF.get((px.RAMP_OF[i], px.STEP_OF[i] + 1), i)


BAY = 3  # cells a bay aims at
PW = 8  # pilaster width in px

# book spines: (ramp, step); the top px of a spine takes one step lighter
BOOKS = [("cloth", 1), ("cloth", 2), ("azure", 1), ("azure", 2), ("sage", 1), ("sage", 2), ("needle", 2),
         ("gold", 1), ("amber", 1), ("bark", 3), ("wool", 2), ("linen", 2), ("fruit", 1), ("siding", 3)]


# ---------------------------------------------------------------- faces


def face(kind):
    rng = np.random.default_rng({"plain-0": 3, "plain-1": 11, "carved": 5}[kind])
    a = np.full((48, 16), K(3), np.uint8)
    a[7] = O  # under the rim lip
    a[8] = Lw(4)  # the carved band: a lit fillet, a running key, a shadow
    a[9:13] = K(2)
    for x in range(16):  # a running key (a squared meander), 8 px repeat
        m = x % 8
        for y in range(9, 13):
            r = y - 9
            if (m in (0, 1) and r < 3) or (m in (1, 2, 3) and r == 0) or (m == 3 and r < 2) or \
                    (m in (4, 5) and r > 0) or (m in (5, 6, 7) and r == 3) or (m == 7 and r > 1):
                a[y, x] = K(4) if r == 0 or m in (0, 4) else K(3)
    a[13] = K(1)
    a[14] = K(2)
    for c, y0 in enumerate((15, 22, 29, 36)):  # four courses of dressed blocks, 7 px high
        a[y0 + 6] = K(2)  # the bed joint under the course
        off = (c % 2) * 8 + (4 if kind == "plain-1" else 0)
        for jx in (off % 16, (off + 8) % 16) if c % 2 else (off % 16,):
            a[y0:y0 + 6, jx] = K(2)
        for x in range(16):
            if a[y0, x] == K(3) and rng.random() < 0.7:
                a[y0, x] = Lw(4)  # the dressed top arris catches the light
        for _ in range(3):  # tooling specks
            a[int(rng.integers(y0 + 1, y0 + 5)), int(rng.integers(0, 16))] = Lw(3)
    a[42] = K(1)
    a[43] = K(3)  # the plinth
    a[44:47] = K(2)
    a[47] = O1
    if True:  # a second carved band under the key on every face: a row of lozenges, continuous
        a[15] = Lw(4)  # a lit fillet
        a[16:22] = K(2)
        a[21] = K(1)
        for x in range(16):
            m = x % 8
            for r in range(4):  # a small lozenge: a dark cut line round a lit face, 8 px repeat
                dd = abs(m - 2) + abs(r - 1.5)
                if m < 5 and dd in (1.5, 2.5) and dd < 3:
                    a[17 + r, x] = K(1)
                elif m < 5 and dd < 1.5:
                    a[17 + r, x] = K(4) if r < 2 else K(3)
        if kind == "carved":
            a[18, 6] = Au(2)  # a gold lamp rune on the carved faces
            a[18, 14] = Au(2)
    return a


def bays(n):
    nb = max(1, int(round(n / BAY)))
    return [int(round(i * n / nb)) for i in range(nb + 1)]


def pilaster(face_px, c0, cols):
    """Square pilasters (ruling 1) on a 48 row face run picture at the absolute px columns
    `cols` (bay edges): a two step capital under the carved band, a pale outlined shaft, a stepped
    base, and a shade line on the wall to the right (V5b1: the wall cases hide all but the top
    20 px, so the capital, the shaft head and the shade must read there)."""
    w = face_px.shape[1]

    def put(y, x, v):
        if 0 <= x < w:
            face_px[y, x] = v

    for b in cols:
        for y in range(8, 47):  # the shade the pilaster throws on the wall to its right
            for j, n in ((0, 1), (1, 1), (2, 2)):
                if y < 13 and j == 2:
                    continue
                x = b + (6 if y < 13 else 4) + j - c0
                if 0 <= x < w and face_px[y, x] != O and (j < 2 or (x + y) % 2):
                    face_px[y, x] = step_down(face_px[y, x])
        for y in range(8, 47):
            if y < 10:  # the abacus, one step wider than the capital
                half, col = 6, Lw(5) if y == 8 else Lw(4)
            elif y < 15:  # the capital block, its shadow row under
                half, col = 5, Lw(4) if y < 13 else K(1)
            elif y >= 42:  # the base steps out
                half = PW // 2 + (2 if y >= 44 else 1)
                col = Lw(4) if y in (42, 44) else K(2)
            else:
                half, col = PW // 2, None
            for i in range(-half, half):
                k = i + half
                v = col
                if i == -half or i == half - 1:
                    v = O
                elif y < 15 and k == 1:
                    v = Lw(5)  # lit left edge of the capital
                elif y < 13 and i == half - 2:
                    v = K(3)
                elif col is None:  # the shaft: lit left, pale body, shaded right
                    v = Lw(5) if k < 5 else Lw(4) if k == 5 else K(2)
                    if y in (17, 39):
                        v = K(2)  # the shaft's neck and foot rings
                put(y, b + i - c0, v)
    return face_px


# ---------------------------------------------------------------- floors


TONES = [(Wo, 4)] * 9  # one dressed warm grey (V5b1: no stone olive, no pale flags)


def flags(seed_):
    """48x48: nine square dressed flags, one a cell, 1 px joints, lit top left arrises."""
    rng = np.random.default_rng(seed_)
    a = np.zeros((48, 48), np.uint8)
    for cy in range(3):
        for cx in range(3):
            ramp, s = TONES[int(rng.integers(0, len(TONES)))]
            body = ramp(s)
            y0, x0 = cy * 16, cx * 16
            a[y0:y0 + 16, x0:x0 + 16] = body
            a[y0 + 15, x0:x0 + 16] = Wo(2)
            a[y0:y0 + 16, x0 + 15] = Wo(2)
            a[y0, x0:x0 + 15] = lit(body)
            a[y0:y0 + 15, x0] = lit(body)
            a[y0 + 14, x0 + 1:x0 + 15] = step_down(body)
            a[y0 + 1:y0 + 15, x0 + 14] = step_down(body)
            for _ in range(int(rng.integers(2, 6))):  # tooling specks and wear
                y, x = int(rng.integers(y0 + 2, y0 + 13)), int(rng.integers(x0 + 2, x0 + 13))
                a[y, x] = step_down(body) if rng.random() < 0.6 else lit(body)
            if rng.random() < 0.5:  # a worn patch: a short walk of lit and dark flecks, one stone dressed
                y, x = int(rng.integers(y0 + 3, y0 + 12)), int(rng.integers(x0 + 3, x0 + 12))
                for _ in range(int(rng.integers(5, 10))):
                    a[y, x] = lit(body) if rng.random() < 0.6 else step_down(body)
                    x = min(max(x + int(rng.integers(-1, 2)), x0 + 2), x0 + 12)
                    y = min(max(y + int(rng.integers(-1, 2)), y0 + 2), y0 + 12)
            if rng.random() < 0.15:  # a hairline crack
                y, x = int(rng.integers(y0 + 3, y0 + 8)), x0 + 2
                for _ in range(int(rng.integers(5, 10))):
                    a[y, x] = step_down(body)
                    x += 1
                    y += int(rng.integers(-1, 2))
                    y = min(max(y, y0 + 2), y0 + 12)
    return a


def rug(w, h, seed_):
    """The woven dwarf rug: a dark binding, a gold key border (a real woven meander), a deep red
    field of lozenges that alternate in size and drop half a row, weft rows in two tones with a few
    dropped and doubled threads, so it reads woven and not stamped (V5b1)."""
    rng = np.random.default_rng(seed_)
    a = np.full((h, w), Cl(1), np.uint8)
    for y in range(h):
        for x in range(w):
            e = min(x, y, w - 1 - x, h - 1 - y)
            if e == 0:
                a[y, x] = O1
            elif e == 1:
                a[y, x] = Cl(0)
            elif e in (2, 4):
                a[y, x] = Au(1)
            elif e == 3:  # the woven key: 6 px repeat, gold on dark
                m = (x if min(y, h - 1 - y) < min(x, w - 1 - x) else y) % 6
                a[y, x] = Au(2) if m in (0, 1, 2) else Cl(0)
                if m == 3:
                    a[y, x] = Au(1)
            elif e == 5:
                a[y, x] = Cl(0)
            else:
                ix, iy = (x - 6) // 16, (y - 6) // 16
                big = (ix + iy) % 2 == 0
                cx = (x - 6) % 16 - 8
                if h > 20:
                    cy = ((y - 6 + (8 if ix % 2 else 0)) % 16) - 8
                else:
                    cy = y - (h - 1) / 2
                d = abs(cx) + abs(cy)
                rr = 6 if big else 5
                if rr - 1 <= d <= rr:
                    a[y, x] = Au(2) if (d == rr or not big) else Au(1)
                elif d < rr - 3:
                    a[y, x] = Am(2) if big else Au(1)
                elif d == rr - 3:
                    a[y, x] = Cl(0)
                else:
                    a[y, x] = Cl(2) if y % 2 else Cl(1)
                    if rng.random() < 0.05:  # a dropped or doubled thread
                        a[y, x] = Cl(1) if y % 2 else Cl(2)
    return a


def doorway():
    a = flags(70)
    a = a[:16, :16].copy()
    a[:, :] = np.where(a == 0, Wo(2), a)
    a[0:3] = K(4)  # a worn threshold stone
    a[3] = K(2)
    return a


def passage():
    blk = flags(71)[:16, :16]
    return np.vectorize(step_down)(blk).astype(np.uint8)


def window(night):
    """16x32: a tall round headed window, a pale dressed stone surround, lead lights."""
    a = np.zeros((32, 16), np.uint8)
    for y in range(32):
        for x in range(16):
            dx = abs(x - 7.5)
            top = 7.5 - np.sqrt(max(0.0, 7.5 ** 2 - dx ** 2)) if y < 8 else 0
            if y < top or y > 29:
                continue
            a[y, x] = O
            if dx < 6.6 and y > top + 0.8:
                a[y, x] = Lw(4) if x < 8 else K(3)  # the reveal
            if dx < 4.6 and y > top + 2.2 and y < 27:
                glass = (Az(1) if (x + y) % 5 else Az(0)) if night else (Gl(3) if x < 6 else Gl(2))
                a[y, x] = glass
                if not night and (x - y) % 7 == 0:
                    a[y, x] = Gl(3) if x >= 6 else I("glass", 3)
                if x == 8 or y in (13, 20):
                    a[y, x] = K(1)  # the lead
    a[27] = O
    a[28:30, 1:15] = Lw(4)  # the sill
    a[29, 1:15] = K(2)
    a[28:31, 0] = O
    a[28:31, 15] = O
    a[30, 0:16] = O
    return a


# ---------------------------------------------------------------- lamps and hearths


def lamp(on):
    """16x24, symmetric about the pilaster centre (between px columns 7 and 8): a brass wall
    plate and a curled bracket, a brass cup, a tall glass chimney under a brass cap (lit: a warm
    chimney, a pale flame, and a dithered glow on the stone) (V5b1)."""
    a = np.zeros((24, 16), np.uint8)

    def mir(y, x0, x1, v):
        a[y, x0:x1 + 1] = v
        a[y, 15 - x1:15 - x0 + 1] = v

    for y in range(18, 23):  # the back plate on the shaft
        mir(y, 5, 7, Au(1))
        mir(y, 5, 5, O)
    a[18, 6:10] = Au(3)
    a[20, 7:9] = Au(3)  # a rivet
    a[23, 6:10] = O
    for y, x in ((17, 4), (16, 3)):
        a[y, x], a[y, 15 - x] = Au(2), Au(2)
    a[17, 5:11] = Au(2)
    mir(15, 3, 7, Au(3))  # the cup: lit rim, body, shadow
    mir(16, 4, 7, Au(2))
    a[16, 3], a[16, 12] = Au(1), Au(1)
    mir(17, 5, 7, Au(1))
    a[15, 3], a[15, 12] = O, O
    for y in range(5, 15):  # the chimney, outlined; lit: warm
        a[y, 4], a[y, 11] = O, O
        if on:
            a[y, 5:11] = Am(4) if y < 12 else Au(4)
            a[y, 5], a[y, 10] = Am(3), Am(3)
        else:
            a[y, 5:11] = Gl(2)
            a[y, 5] = Gl(3)
            a[y, 10] = Gl(1)
    if on:
        a[5:14, 7:9] = I("bloom", 2)  # the flame, a bright core
        a[6:11, 7:9] = Au(4)
        a[5, 7:9] = I("bloom", 1)
        a[4, 7:9] = Au(2)
        a[13, 6:10] = Au(3)
    else:
        a[9:13, 7:9] = Gl(3)  # a glint, a dark wick
        a[12, 7:9] = O1
        a[7, 6] = Gl(3)
    mir(4, 4, 6, Au(2))  # the brass cap and finial
    mir(3, 5, 6, Au(3))
    a[4, 4], a[4, 11] = O, O
    mir(2, 7, 7, Au(2))
    a[1, 7:9] = O
    a[2, 6:10] = Au(2)
    if on:  # a soft dithered glow on the stone round the chimney
        for y in range(24):
            for x in range(16):
                if a[y, x] == 0:
                    d = (x - 7.5) ** 2 + ((y - 9) * 0.85) ** 2
                    if d < 30 and ((x + y) % 2 == 0 or d < 16):
                        a[y, x] = Au(4) if d < 16 else Au(3) if d < 24 else Am(3)
    return a


def hearth(w, on):
    """A big dressed stone hearth: a carved lintel with a brass rail, a deep firebox, logs,
    a brass fender. w is 32 (the nook) or 48 (Dunmar's living area); 48 px tall."""
    a = np.zeros((48, w), np.uint8)
    a[:, :] = K(3)
    a[0] = O
    a[1:4] = Lw(4)  # the mantel shelf
    a[3] = K(2)
    a[4] = O
    a[5:11] = K(2)  # the carved lintel: the running key again, bigger
    for x in range(w):
        m = x % 6
        for y in range(6, 10):
            if (m == 0) or (y == 6 and m < 3) or (m == 3 and y > 6) or (y == 9 and m >= 3):
                a[y, x] = Lw(4)
    a[11] = Au(2)  # the brass rail
    a[12] = Au(1)
    fx0, fx1 = 5, w - 5
    for y in range(13, 44):
        a[y, 0] = O
        a[y, w - 1] = O
        a[y, 1:fx0] = Lw(4) if y % 6 else K(2)  # jamb blocks
        a[y, fx1:w - 1] = K(3) if y % 6 else K(2)
        a[y, fx0 - 1] = K(1)
        a[y, fx1] = K(2)
        a[y, fx0:fx1] = I("trim", 0) if y < 22 else I("trim", 1)  # the firebox, deep
    for x in range(fx0, fx1):  # the back of the box arches
        for y in range(13, 17):
            if abs(x - (w - 1) / 2) > (w / 2 - 5) - (17 - y) * 1.5:
                a[y, x] = K(1)
    # logs on andirons
    for y in range(36, 41):
        a[y, fx0 + 2:fx1 - 2] = I("bark", 2) if y % 2 else I("bark", 3)
    a[36, fx0 + 2:fx1 - 2] = I("bark", 4)
    for x in range(fx0 + 3, fx1 - 3, 6):
        a[37:40, x] = I("bark", 1)
    if on:
        rng = np.random.default_rng(w)
        cx = (w - 1) / 2
        for y in range(20, 39):
            for x in range(fx0, fx1):
                d = abs(x - cx) / ((fx1 - fx0) / 2)
                t = (y - 20) / 19.0
                lick = 0.35 + 0.65 * t + 0.15 * np.sin(x * 1.7 + rng.random())
                if d < lick:
                    a[y, x] = I("bloom", 2) if d < lick * 0.3 and y > 28 else Au(4) if d < lick * 0.6 else \
                        Am(3) if d < lick * 0.85 else Am(2)
        a[36:41, fx0 + 2:fx1 - 2] = np.where(a[36:41, fx0 + 2:fx1 - 2] == I("bark", 2), Am(1),
                                             a[36:41, fx0 + 2:fx1 - 2])
    else:
        a[40:43, fx0 + 1:fx1 - 1] = I("wool", 3)  # cold ash
    a[41:44, fx0:fx1] = np.where(a[41:44, fx0:fx1] == 0, I("trim", 1), a[41:44, fx0:fx1])
    a[43, 1:w - 1] = Au(2)  # the brass fender
    a[44, 1:w - 1] = Au(1)
    a[44:47, 0:w] = K(2)  # the hearth stone
    a[44, 0:w] = K(4)
    a[47] = O
    a[44:48, 0] = O
    a[44:48, w - 1] = O
    return a


# ---------------------------------------------------------------- built-ins


def box(a, x0, y0, x1, y1, fill, line=O):
    a[y0:y1 + 1, x0:x1 + 1] = line
    if x1 - x0 > 1 and y1 - y0 > 1:
        a[y0 + 1:y1, x0 + 1:x1] = fill


def fill_compartment(a, y0, y1, x0, x1, kind, rng):
    """Goods on one shelf from y0 (top, inside) to y1 (the board), x0 to x1 inclusive."""
    a[y0:y1, x0:x1 + 1] = Sd(1)  # the dark back
    if kind == "books":
        x = x0
        while x <= x1:
            wd = 2 if rng.random() < 0.75 else 1
            ht = int(rng.integers(y1 - y0 - 3, y1 - y0 + 1))
            r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
            for xx in range(x, min(x + wd, x1 + 1)):
                a[y1 - ht:y1, xx] = I(r, s)
                a[y1 - ht, xx] = lit(I(r, s))
            if wd == 2 and x + 1 <= x1:
                a[y1 - ht + 2, x:x + 2] = Au(2) if rng.random() < 0.4 else a[y1 - ht + 2, x]
            x += wd + (1 if rng.random() < 0.12 else 0)
    elif kind == "scrolls":  # rolls seen end on, stacked in a pyramid
        cy = y1 - 2
        rows = [(x0 + 1, x1), (x0 + 2, x1 - 1), (x0 + 3, x1 - 2)]
        for j, (a0, a1) in enumerate(rows):
            for x in range(a0, a1, 3):
                yy = cy - j * 3
                if yy - 1 < y0:
                    continue
                a[yy - 1:yy + 1, x:x + 2] = Cr(3)
                a[yy - 1, x] = Cr(4)
                a[yy, x + 1] = Cr(2) if rng.random() < 0.7 else Cl(2)
    elif kind == "ledgers":  # thick ledgers lying in stacks, a tall one upright
        x = x0
        while x <= x1 - 3:
            wd = int(rng.integers(4, 6))
            r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
            for k in range(int(rng.integers(2, 4))):
                y = y1 - 1 - k * 2
                if y - 1 < y0:
                    break
                a[y - 1:y + 1, x:min(x + wd, x1 + 1)] = I(r, s)
                a[y - 1, x:min(x + wd, x1 + 1)] = lit(I(r, s))
                a[y, min(x + wd, x1 + 1) - 1] = Cr(4)  # the page edge
                r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
            x += wd + 1
        if x <= x1:
            a[y0 + 1:y1, x:x1 + 1] = Sd(4)
            a[y0 + 1, x:x1 + 1] = Au(2)
    elif kind == "pantry":
        x = x0
        while x <= x1 - 2:
            pick = rng.random()
            if pick < 0.4:  # a jar
                a[y1 - 6:y1, x:x + 3] = Cr(3)
                a[y1 - 6, x:x + 3] = Sd(3)
                a[y1 - 4:y1 - 1, x] = Cr(4)
                x += 4
            elif pick < 0.7:  # a sack
                a[y1 - 5:y1, x:x + 4] = I("thatch", 4)
                a[y1 - 6, x + 1:x + 3] = I("thatch", 3)
                a[y1 - 3, x:x + 4] = I("thatch", 3)
                x += 5
            else:  # a cheese
                a[y1 - 3:y1, x:x + 4] = Au(3)
                a[y1 - 3, x:x + 4] = Au(4)
                x += 5


def case_front(a, y0, kinds, seed_, wide=16):
    """A dark oak case front from row y0: a cornice with a brass line, three compartments,
    a plinth. Fills rows y0 to y0 + 35."""
    rng = np.random.default_rng(seed_)
    box(a, 0, y0, wide - 1, y0 + 35, Sd(3))
    a[y0 + 1, 1:wide - 1] = Sd(4)
    a[y0 + 2, 1:wide - 1] = Au(2)
    a[y0 + 3, 1:wide - 1] = Sd(2)
    for i, k in enumerate(kinds):
        top = y0 + 4 + i * 10
        fill_compartment(a, top, top + 8, 2, wide - 3, k, rng)
        a[top + 8, 1:wide - 1] = Sd(4)  # the shelf board
        a[top + 9, 1:wide - 1] = Sd(2)
    a[y0 + 4:y0 + 33, 1] = Sd(4)  # lit left post
    a[y0 + 4:y0 + 33, wide - 2] = Sd(2)
    a[y0 + 34, 1:wide - 1] = Sd(2)


def shelf(kind, v=0):
    """16x36: a book case against the wall."""
    a = np.zeros((36, 16), np.uint8)
    kinds = {"books": ("books", "books", "books"), "scrolls": ("scrolls", "books", "scrolls"),
             "ledgers": ("books", "ledgers", "ledgers"), "pantry": ("pantry", "pantry", "pantry")}[kind]
    case_front(a, 0, kinds, 100 + v * 7 + len(kind))
    return a


def stack(kind, v=0):
    """16x48: a free standing case two cells deep: its oak top seen from above, then the front."""
    a = np.zeros((48, 16), np.uint8)
    box(a, 0, 0, 15, 12, Sd(4))
    for y in range(1, 12):
        a[y, 1:15] = Sd(4) if y % 3 else Sd(3)  # boards along the top
    a[1, 1:15] = I("siding", 5)
    a[11, 1:15] = Au(2)  # brass edge
    kinds = {"books": ("books", "books", "books"), "scrolls": ("books", "scrolls", "scrolls"),
             "ledgers": ("ledgers", "books", "ledgers")}[kind]
    case_front(a, 12, kinds, 200 + v * 11 + len(kind))
    if v == 1:  # a small brass globe stand on top
        a[4:9, 6:10] = Au(2)
        a[4, 7:9] = Au(4)
        a[9, 7:9] = O
    return a


def shelf_side():
    """16x32: a case seen end on (the nook's west run): the side panel and a sliver of spines."""
    a = np.zeros((32, 16), np.uint8)
    box(a, 1, 0, 14, 31, Sd(3))
    a[1:31, 2:5] = Sd(4)
    a[1:31, 5] = Sd(2)
    rng = np.random.default_rng(9)
    for y0 in (2, 12, 22):  # spine ends peeking past the side
        for y in range(y0, y0 + 8):
            r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
            a[y, 6:13] = I(r, s) if y % 2 else lit(I(r, s))
        a[y0 + 8, 6:14] = Sd(4)
        a[y0 + 9, 6:14] = Sd(2)
    a[1, 1:15] = Au(2)
    return a


def low_shelf():
    """16x32: a low book chest: a slab top, one row of books, a plinth."""
    a = np.zeros((32, 16), np.uint8)
    box(a, 0, 6, 15, 31, Sd(3))
    a[7:13, 1:15] = Sd(4)
    a[7, 1:15] = I("siding", 5)
    a[12, 1:15] = Au(2)
    fill_compartment(a, 14, 27, 2, 13, "books", np.random.default_rng(31))
    a[27, 1:15] = Sd(4)
    a[28:31, 1:15] = Sd(2)
    a[2:6, 4:9] = Cl(2)  # a book laid on top
    a[2, 4:9] = Cl(3)
    a[5, 4:9] = Cr(4)
    return a


def counter(kind):
    """16x32: the 5 wide counter: a pale stone slab top, an oak front with brass bound panels."""
    a = np.zeros((32, 16), np.uint8)
    a[0:10, :] = Lw(4)
    a[0, :] = O
    a[1, :] = Lw(5)
    a[9, :] = K(2)
    a[10, :] = O
    a[11:31, :] = Sd(3)
    a[31, :] = O
    for y in range(13, 29):  # a sunk panel with brass corner straps
        a[y, 3:13] = Sd(2) if y in (13, 28) else Sd(3)
        a[y, 3] = Sd(2)
        a[y, 12] = Sd(4)
    for (y, x) in ((13, 3), (13, 12), (28, 3), (28, 12)):
        a[y, x] = Au(3)
    a[20, 7:9] = Au(2)
    if kind == "left":
        a[0:32, 0] = O
        a[11:31, 1] = Sd(4)
    if kind == "right":
        a[0:32, 15] = O
        a[11:31, 14] = Sd(2)
    if kind == "mid":  # a brass bell and a stack of slips
        a[3:6, 4:8] = Au(2)
        a[3, 5:7] = Au(4)
        a[2, 5:7] = Au(1)
        a[5:8, 10:14] = Cr(4)
        a[7, 10:14] = Cr(3)
    if kind == "mid-b":  # the lending ledger open on the slab
        a[2:8, 2:14] = Cr(4)
        a[2:8, 7:9] = Cr(3)
        for y in (3, 5):
            a[y, 3:6] = Cr(2)
            a[y, 10:13] = Cr(2)
        a[8, 2:14] = Cl(1)
    return a


def reading_table():
    """64x40: a long oak reading table, two cells deep, books open and a brass reading lamp."""
    a = np.zeros((40, 64), np.uint8)
    box(a, 0, 0, 63, 29, Sd(4))
    for y in range(1, 29):
        a[y, 1:63] = Sd(4) if (y - 1) % 7 else Sd(3)  # boards along the length
    a[1, 1:63] = I("siding", 5)
    a[28, 1:63] = Sd(3)
    a[30:34, 0:64] = Sd(2)  # the apron
    a[30, 1:63] = Sd(3)
    a[34, 0:64] = O
    a[30:34, 0] = O
    a[30:34, 63] = O
    for x0 in (2, 58):
        a[34:39, x0:x0 + 4] = Sd(2)
        a[34:39, x0] = O
        a[34:39, x0 + 3] = O
        a[39, x0:x0 + 4] = O
    for x0, y0 in ((8, 6), (36, 14)):  # open books
        a[y0:y0 + 7, x0:x0 + 12] = Cr(4)
        a[y0:y0 + 7, x0 + 5:x0 + 7] = Cr(3)
        a[y0 + 7, x0:x0 + 12] = Cr(2)
        for y in (y0 + 2, y0 + 4):
            a[y, x0 + 1:x0 + 4] = Cr(2)
            a[y, x0 + 8:x0 + 11] = Cr(2)
    a[16:21, 20:24] = Cl(2)  # a closed book
    a[16, 20:24] = Cl(3)
    lp = lamp(False)  # a small brass lamp on the table
    for y in range(lp.shape[0]):
        for x in range(lp.shape[1]):
            if lp[y, x] and 1 <= x <= 5 and y <= 14 and 52 + x < 64:
                a[y + 4, 52 + x] = lp[y, x]
    return a


def display_case():
    """32x44: a stone plinth under a brass framed glass case of finds."""
    a = np.zeros((44, 32), np.uint8)
    box(a, 0, 0, 31, 22, Gl(2), Au(1))
    a[1, 1:31] = Au(3)
    a[2:20, 1:31] = Gl(1)
    for y in range(2, 20):
        for x in range(1, 31):
            if (x - y) % 11 in (0, 1):
                a[y, x] = Gl(3)  # a glint
    finds = [((5, 8), Az(3)), ((12, 5), Cl(3)), ((19, 9), I("sage", 3)), ((25, 6), Au(3)), ((9, 14), Au(2)),
             ((22, 14), Az(2))]
    for (x, y), c in finds:
        a[y:y + 3, x:x + 3] = c
        a[y, x] = lit(c)
        a[y + 3, x:x + 3] = O1
    a[20, 1:31] = Au(2)
    a[21, 1:31] = Au(1)
    box(a, 1, 22, 30, 43, K(3))
    a[23, 2:30] = Lw(4)
    for y in range(26, 41):
        a[y, 4:28] = K(2) if y in (26, 40) else K(3)
        a[y, 4] = K(2)
        a[y, 27] = Lw(4)
    a[32, 13:19] = Au(2)  # a brass plate
    return a


def kitchen(kind):
    if kind == "klarder":
        a = np.zeros((48, 16), np.uint8)
        box(a, 0, 0, 15, 47, Sd(3))
        a[1, 1:15] = Sd(4)
        a[2, 1:15] = Au(2)
        for y0 in (4, 26):
            a[y0:y0 + 20, 2:14] = Sd(2)
            a[y0 + 1:y0 + 19, 3:13] = Sd(3)
            a[y0 + 1:y0 + 19, 3] = Sd(4)
            a[y0 + 3, 2:5] = Au(2)
            a[y0 + 16, 2:5] = Au(2)
        a[22:26, 11] = Au(3)
        a[46, 1:15] = Sd(2)
        return a
    a = np.zeros((32, 16), np.uint8)
    a[0:10, :] = K(3) if kind != "kstove" else K(1)
    a[1, :] = K(4) if kind != "kstove" else K(2)
    a[0, :] = O
    a[9, :] = K(2)
    a[10, :] = O
    a[11:31, :] = Sd(3)
    a[31, :] = O
    if kind == "kcounter":
        a[14:28, 3:13] = Sd(2)
        a[15:27, 4:12] = Sd(3)
        a[20, 10] = Au(3)
        a[3:7, 3:7] = I("bark", 3)  # a bread board
        a[4:6, 4:6] = Au(3)
    elif kind == "ksink":
        a[2:8, 2:14] = K(2)
        a[3:7, 3:13] = I("water", 3)
        a[3, 3:13] = I("water", 5)
        a[1:3, 7] = Au(2)  # the brass tap
        a[14:28, 3:13] = Sd(2)
        a[15:27, 4:12] = Sd(3)
    elif kind == "kstove":  # an iron range with a brass rail and a fire door
        a[3:7, 2:7] = K(0)
        a[3:7, 9:14] = K(0)
        a[4, 3:6] = K(2)
        a[4, 10:13] = K(2)
        a[11:31, :] = K(1)
        a[11, :] = Au(2)
        a[15:24, 4:12] = K(0)
        a[17:22, 5:11] = Am(1)
        a[18:21, 6:10] = Am(2)
        a[25:29, 2:14] = K(0)
    return a


def stand_dwarf():
    """16x32: the dwarf furniture stand (note 132): a stone plinth, a brass lectern, the catalogue."""
    a = np.zeros((32, 16), np.uint8)
    box(a, 2, 18, 13, 31, K(3))
    a[19, 3:13] = Lw(4)
    a[20:30, 12] = K(2)
    a[24, 5:11] = Au(2)
    a[12:18, 7:9] = Au(2)  # the brass post
    a[12:18, 7] = Au(3)
    for y in range(4, 12):  # the slanted lectern and the open catalogue
        x0, x1 = 2 + (11 - y) // 3, 13 - (11 - y) // 3
        a[y, x0 - 1:x1 + 2] = Au(1)
        a[y, x0:x1 + 1] = Cr(4) if y > 4 else Cr(3)
        a[y, 7:9] = Cr(3)
    a[11, 1:15] = Au(2)
    a[6, 3:6] = Cr(2)
    a[8, 10:13] = Cr(2)
    return a


# ---------------------------------------------------------------- render


def rim_colour(d):
    if d <= 1.0:
        return K(2)  # the lip
    if d <= 2.0:
        return K(3)
    if d <= R - 1.5:
        return K(2)
    if d <= R - 0.6:
        return K(4)  # the outer edge catches the light
    return O


def runs(grid, k):
    h, w = len(grid), len(grid[0])
    out = []
    for y in range(h):
        x = 0
        while x < w:
            if k[y, x] == 2:
                x0 = x
                while x < w and k[y, x] == 2:
                    x += 1
                out.append((y + 1, x0, x - x0))
            else:
                x += 1
    return out


def render(grid, face_at, floor_at, tiles, door=()):
    """The shell of a grid ('F' floor, 'W' wall, '.' void) as palette indices, and the pilasters:
    a list of (px column, floor row) per pilaster (the key frame hangs lamps on them)."""
    h, w = len(grid), len(grid[0])
    k = hseed.faces_of(grid)
    HP, WP = h * TS, w * TS
    inside = np.zeros((HP, WP), bool)
    rimable = np.zeros((HP, WP), bool)
    floorpx = np.zeros((HP, WP), bool)
    noshade = np.zeros((HP, WP), bool)
    out = np.full((HP, WP), VOID, np.uint8)
    for y in range(h):
        for x in range(w):
            sl = (slice(y * TS, y * TS + TS), slice(x * TS, x * TS + TS))
            c = grid[y][x]
            if c == "F":
                inside[sl] = True
                floorpx[sl] = True
                if (x, y) in door:
                    out[sl] = tiles["doorway"]
                    noshade[sl] = True
                else:
                    out[sl] = floor_at(x, y)
            elif c == "W" and k[y, x] >= 0:
                strip = tiles[face_at(x, y)]
                band = np.zeros((TS, TS), bool)
                if k[y, x] == 0 and not (y > 0 and k[y - 1, x] >= 0):
                    band[:R, :] = True
                if x > 0 and grid[y][x - 1] == "F":
                    band[:, :R] = True
                if x < w - 1 and grid[y][x + 1] == "F":
                    band[:, TS - R:] = True
                inside[sl] |= ~band
                rimable[sl] = band
                out[sl] = strip[k[y, x] * TS:(k[y, x] + 1) * TS]
            elif c == "W":
                rimable[sl] = True
    pils = []
    for fy, x0, n in runs(grid, k):
        cols = [(x0 + c) * TS for c in bays(n)]
        y0, x0p = (fy - 3) * TS, x0 * TS
        seg = out[y0:y0 + 48, x0p:x0p + n * TS].copy()
        seg = pilaster(seg, x0p, cols)
        keep = ~rimable[y0:y0 + 48, x0p:x0p + n * TS]
        out[y0:y0 + 48, x0p:x0p + n * TS] = np.where(keep, seg, out[y0:y0 + 48, x0p:x0p + n * TS])
        pils += [(c, fy) for c in cols]
    floorpx &= inside
    di = distance(inside, R + 1)
    for (py, pxx) in zip(*np.nonzero(rimable)):
        dd = di[py, pxx]
        out[py, pxx] = VOID if dd > R + 0.4 else rim_colour(dd)
    near = distance(~floorpx, 2)
    for (py, pxx) in zip(*np.nonzero(floorpx & (near <= 2) & ~noshade)):
        out[py, pxx] = step_down(out[py, pxx])
    return out, pils


# ---------------------------------------------------------------- the set


SAMPLE = ["..........", ".WWWWWWWW.", ".WWWWWWWW.", ".WWWWWWWW.", ".WWWWWWWW.", ".WFFFFFFW.",
          ".WFFFFFFW.", ".WWWWWWWW.", ".........."]


def sample(tiles):
    blk = tiles["flag-a"]
    out, _ = render(SAMPLE, lambda x, y: "face-plain-0" if x % 2 else "face-plain-1",
                    lambda x, y: blk[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS], tiles)
    return out


def seed_tiles(rims=True):
    t = {}
    for f in ("plain-0", "plain-1", "carved"):
        t["face-" + f] = face(f)
    for i, n in enumerate("abcd"):
        t["flag-" + n] = flags(50 + i)
    t["rug-hall"], t["rug-room"], t["rug-long"] = rug(64, 64, 1), rug(48, 32, 2), rug(80, 32, 3)
    t["doorway"], t["passage"] = doorway(), passage()
    t["window"], t["window-night"] = window(False), window(True)
    t["lamp"], t["lamp-lit"] = lamp(False), lamp(True)
    t["hearth"], t["hearth-lit"] = hearth(32, False), hearth(32, True)
    t["hearth-wide"], t["hearth-wide-lit"] = hearth(48, False), hearth(48, True)
    t["shelf-books-0"], t["shelf-books-1"] = shelf("books", 0), shelf("books", 1)
    t["shelf-scrolls"], t["shelf-ledgers"] = shelf("scrolls"), shelf("ledgers")
    t["stack-books-0"], t["stack-books-1"] = stack("books", 0), stack("books", 1)
    t["stack-scrolls"], t["stack-ledgers"] = stack("scrolls"), stack("ledgers")
    t["shelf-side"], t["low-shelf"] = shelf_side(), low_shelf()
    for kd in ("left", "mid", "mid-b", "right"):
        t["counter-" + kd] = counter(kd)
    t["reading-table"], t["display-case"] = reading_table(), display_case()
    for kd in ("kcounter", "ksink", "kstove", "klarder"):
        t[kd] = kitchen(kd)
    t["pantry-shelf-0"], t["pantry-shelf-1"] = shelf("pantry", 0), shelf("pantry", 1)
    t["stand-dwarf"] = stand_dwarf()
    if rims:
        sm = sample(t)
        for name, (cx, cy) in {"cap-top": (3, 2), "cap-left": (1, 5), "cap-right": (8, 5),
                               "cap-bottom": (3, 7), "corner-out-tl": (1, 2), "corner-out-tr": (8, 2),
                               "corner-out-bl": (1, 7), "corner-out-br": (8, 7)}.items():
            t[name] = sm[cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        t["pilaster-sample"] = sm[TS:4 * TS, 2 * TS:8 * TS].copy()
        t["sample-room"] = sm
    return t


SHEET_ROWS = [
    ["face-plain-0", "face-plain-1", "face-carved", "pilaster-sample", "window", "window-night", "lamp",
     "lamp-lit"],
    ["cap-top", "cap-left", "cap-right", "cap-bottom", "corner-out-tl", "corner-out-tr", "corner-out-bl",
     "corner-out-br", "doorway", "passage"],
    ["flag-a", "flag-b", "flag-c", "flag-d", "rug-hall", "rug-room", "rug-long"],
    ["hearth", "hearth-lit", "hearth-wide", "hearth-wide-lit", "shelf-books-0", "shelf-books-1", "shelf-scrolls",
     "shelf-ledgers", "stack-books-0", "stack-books-1", "stack-scrolls", "stack-ledgers", "shelf-side",
     "low-shelf"],
    ["counter-left", "counter-mid", "counter-mid-b", "counter-right", "reading-table", "display-case",
     "stand-dwarf"],
    ["kcounter", "ksink", "kstove", "klarder", "pantry-shelf-0", "pantry-shelf-1", "sample-room"],
    # V5d2: hand composed from the drawn pictures (hand_v5d2.py), not by this seed
    ["shelf-mixed", "shelf-half", "shelf-door", "stack-candle", "stack-slab", "rug-runner"],
]
NAMES = [n for r in SHEET_ROWS for n in r]


def sheet(tiles, gap=2):
    rows = [[tiles[n] for n in r if n in tiles] for r in SHEET_ROWS]
    wd = max(sum(t.shape[1] + gap for t in r) for r in rows) + gap
    ht = sum(max(t.shape[0] for t in r) + gap for r in rows) + gap
    out = np.zeros((ht, wd), np.uint8)
    y = gap
    for r in rows:
        x = gap
        for t in r:
            out[y:y + t.shape[0], x:x + t.shape[1]] = t
            x += t.shape[1] + gap
        y += max(t.shape[0] for t in r) + gap
    return out


def load():
    """The set as drawn: every PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    if "--sheet" in sys.argv:
        px.write_indexed(sheet(load()), os.path.join(HERE, "set-sheet.png"))
        print("wrote set-sheet.png from the PNGs")
        return
    if FROZEN and "--force" in sys.argv:
        sys.exit("FROZEN: the PNGs are the source now; --force would lose hand work")
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("%s: %d PNGs already exist and are the source now (use --force to reseed, "
                 "--sheet to rebuild set-sheet.png)" % (os.path.basename(__file__), len(there)))
    tiles = seed_tiles()
    for n, a in tiles.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    px.write_indexed(sheet(tiles), os.path.join(HERE, "set-sheet.png"))
    print(f"wrote {len(tiles)} pictures and set-sheet.png to {os.path.relpath(HERE, ROOT)}")


if __name__ == "__main__":
    main()
