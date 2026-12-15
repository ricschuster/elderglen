"""V4a (note 136, V4): the elf interior set, seed (structure pass) for the healer.

    python3 art-source/interiors/elf/seed.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/elf/seed.py --force    # reseed every PNG (loses hand work)
    python3 art-source/interiors/elf/seed.py --sheet    # rebuild set-sheet.png from the PNGs

FROZEN = True since V4b1: the shell PNGs (faces, floors, mats, windows) are hand edited and are the
source; the rim, rib and arch rules in `render` stay code (the cap pieces are cut from them). The
built-ins are still seeded until V4b2 (then edit PNGs; `--force` is refused).

One grown look for the whole building (owner rulings 2026-12-15d), drawn on the human set's
system (note 133: 16 by 48 face strips, the rim rule, 48 by 48 floor blocks cut in ninths):

- **Faces** (16x48): `face-plain-0`, `-plain-1`, `-vine`, `-patch`: pale silver grown boards
  (two to a cell) under an arch trim, a woven reed dado panel, a silver skirting. The curved
  ribs and the arch between them are a rule in code (`arcade`, ruling 4): every face run is cut
  into bays of 2 to 4 cells, a rib stands on each bay edge (the room corners too) and the top
  edge with its trim curves down to the ribs. `arcade-sample` shows a 6 wide run.
- **Rims:** square rooms, a silver bevel (`rim_colour`); `cap-*`, `corner-out-*` are cut from
  a sample room.
- **Floors** (48x48): `board-a` to `-d`, pale boards 8 px tall with curved (cathedral) grain;
  butts inside a block, the same seam rows in every block, so any block joins any other.
  `reed-mat` (48x32, the ward) and `reed-runner` (64x16, the waiting room) are woven reed mats
  (ruling 2). `doorway`, `passage` (the floor in shade).
- **Windows** (16x32 wall pieces, section W): `window` is the outside's pointed lens window
  (pale frame, mullion cross); `window-night` the same with the night glass.
- **Built-ins:** `counter-left`, `-mid`, `-mid-b`, `-right` (16x32, the 4 wide healer
  counter), `ward-bed` (32x48, 2 by 2), `willow-screen` (16x48, woven willow on a grown curved
  frame, ruling 3), `herb-shelf-0` to `-2` (16x40, the herb pantry), `herb-rack` (16x32, the
  pantry's side run), `remedy-shelf-0`, `-1`, `linen-shelf` (16x40, waiting room and ward),
  `kcounter`, `ksink`, `kstove` (16x32), `klarder` (16x48), `plant-stand` (16x48, a living
  plant in a trough), `stand-elf` (16x32, the grown arch furniture stand, note 132 S3).

`render` composes a map's shell (the key frame calls it).
"""
import importlib.util
import os
import sys

import numpy as np

FROZEN = True  # V4b1: the shell PNGs are the source now; `render` (rim, ribs, arches) stays a rule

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


def S(s):
    return I("silver", s)  # the outside's grown walls


def C(s):
    return I("cream", s)  # the elf furniture frames


def W(s):
    return I("thatch", s)  # wicker and reed


def T(s):
    return I("timber", s)


def N(s):
    return I("needle", s)


def G(s):
    return I("turf", s)


def L(s):
    return I("limewash", s)


def Sg(s):
    return I("sage", s)


def Gl(s):
    return I("glass", s)


def K(s):
    return I("stone", s)


def lit(i):
    return px.INDEX_OF.get((px.RAMP_OF[i], px.STEP_OF[i] + 1), i)


DROP = 12  # px the arch top drops at a rib
SHIFT = 13  # strip rows (cap zone and arch trim) the arch moves down
BAY = 3  # cells a bay aims at


# ---------------------------------------------------------------- faces


def face(kind):
    rng = np.random.default_rng({"plain-0": 3, "plain-1": 11, "vine": 5, "patch": 13}[kind])
    a = np.full((48, 16), S(4), np.uint8)
    a[0:7] = S(3)
    a[7] = O  # under the rim lip
    a[8] = S(3)  # the arch trim: a grown rail that runs into the ribs
    a[9:11] = S(2)
    a[11] = O
    a[12] = S(3)  # the trim's shadow on the boards
    for x0 in (0, 8):  # two boards a cell
        a[13:30, x0] = S(3)
        a[13:30, x0 + 1] = S(5)
        for _ in range(2):
            gx, gy = int(rng.integers(x0 + 2, x0 + 7)), int(rng.integers(14, 26))
            a[gy:gy + int(rng.integers(3, 6)), gx] = S(3)
    a[29] = S(5)  # the dado rail
    a[30] = S(2)
    for y in range(31, 40):  # woven reed panel: basket weave, 4 wide stakes, 3 high reeds
        j = (y - 31) // 3
        r = (y - 31) % 3
        for x in range(16):
            if ((x // 4) + j) % 2 == 0:
                a[y, x] = (C(3), C(2), C(1))[r]
            else:
                a[y, x] = C(1) if x % 4 in (0, 3) else C(2)
    a[40] = S(2)
    a[41] = S(5)  # skirting
    a[42:46] = S(3)
    a[46] = S(2)
    a[47] = O1
    if kind == "vine":  # a living vine climbing a board seam, leaf pairs
        for y in range(14, 46):
            x = 8 + int(round(1.3 * np.sin(y / 3.0)))
            a[y, x] = N(1)
            if y % 5 == 0:
                for dx in (-2, -1) if y % 10 else (1, 2):
                    a[y - 1, x + dx] = N(3)
                    a[y, x + dx] = G(2)
        a[19, 6] = I("crop", 3) if ("crop", 3) in px.INDEX_OF else G(4)
    elif kind == "patch":  # a knot whorl in the grown board
        for y in range(17, 25):
            for x in range(9, 15):
                e = ((x - 11.5) / 2.6) ** 2 + ((y - 20.5) / 3.6) ** 2
                if 0.55 < e < 1.0:
                    a[y, x] = S(2)
                elif e <= 0.25:
                    a[y, x] = S(1)
    return a


def bays(n, salt=0):
    """Cell boundaries of the bays of an n cell face run. V4d2 (review fix 10): bay widths 2 to 4
    cells picked by a hash of the run (`salt`) so neighbouring arches differ whenever the run
    allows it; without a salt, or a run too short to split, the even partition of before."""
    if salt and n >= 4:
        for tries in range(24):
            h = (salt * 2654435761 + tries * 40503) & 0xFFFFFFFF
            parts, left = [], n
            while left > 0:
                w = 2 + (h >> (2 * len(parts))) % 3
                if left - w == 1:
                    w += 1 if w < 4 else -1
                w = min(w, left)
                if w == 1 and parts:
                    parts[-1] += 1
                    break
                parts.append(w)
                left -= w
            if all(2 <= p <= 5 for p in parts) and all(a != b for a, b in zip(parts, parts[1:])):
                b = [0]
                for p in parts:
                    b.append(b[-1] + p)
                return b
    nb = max(1, int(round(n / BAY)))
    return [int(round(i * n / nb)) for i in range(nb + 1)]


def arch_drop(c, b0, b1):
    """Drop at px column centre c inside a bay from px b0 to b1 (a round arch)."""
    m, h = (b0 + b1) / 2, (b1 - b0) / 2
    u = min(1.0, abs(c - m) / h)
    return int(round(DROP * (1 - np.sqrt(max(0.0, 1 - u * u)))))


def arch_strip(strip, drops):
    out = strip.copy()
    for c, d in enumerate(drops):
        if d:
            out[d:d + SHIFT, c] = strip[0:SHIFT, c]
            out[0:d, c] = 0
    return out


def rib(face_px, c0, ribs, drops, top_row):
    """Draw the ribs (absolute px columns of bay edges) on a face run picture (48 rows).
    A grown rib: round, lit on the left and shaded on the right, a knot or two, a root flare.
    V4d1: one step lighter than the walls (which went one step down), and a dark needle vine
    climbs each rib face from the foot to a hashed height (the outside's green, review fix 4)."""
    w = face_px.shape[1]
    for b in ribs:
        kn = [(10 + (b * 7) % 9), (24 + (b * 5) % 8)]  # knot rows, per rib
        for y in range(top_row, 47):
            flare = 2 if y >= 44 else 1 if y >= 41 else 0  # a root flare that spreads at the foot
            cols = [O, S(5)] + [S(4)] * (1 + flare) + [S(3)] * (1 + flare) + [S(3), S(2), O]
            for i, col in enumerate(cols):
                x = b - 4 - flare + i - c0
                if 0 <= x < w and y >= drops[x] + 8:
                    face_px[y, x] = col
        for ky in kn:  # a small knot: a dark eye in a ring
            for dy, dx, col in ((0, 0, S(2)), (0, 1, S(2)), (1, 0, S(3)), (-1, 0, S(3)), (1, 1, S(3)), (-1, 1, S(3))):
                x, y = b - 2 + dx - c0, ky + dy
                if 0 <= x < w and y >= drops[min(max(x, 0), w - 1)] + 10:
                    face_px[y, x] = col
        h = (b * 2654435761) & 0xFFFF
        vtop = top_row + 2 if h % 3 else 18 + h % 12  # two in three climb the full height
        side = 1 if h & 4 else -1
        for y in range(46, vtop - 1, -1):  # the vine: 1 px dark needle, winding over the rib face
            x = b - 1 + int(round(1.2 * np.sin((y + h % 7) / 3.1))) - c0
            if not (0 <= x < w) or y < drops[x] + 9:
                continue
            face_px[y, x] = N(1)
            if y % 6 == h % 6 and y < 44:  # a leaf pair, sides alternating
                side = -side
                for dx, col in ((side, N(3)), (2 * side, N(4))):
                    if 0 <= x + dx < w:
                        face_px[y - 1, x + dx] = col
                if 0 <= x + side < w:
                    face_px[y, x + side] = N(2)
    return face_px


# ---------------------------------------------------------------- floors


def boards(seed_):
    rng = np.random.default_rng(seed_)
    a = np.full((48, 48), T(3), np.uint8)
    tones = [T(3), T(3), C(2), T(3), C(2)]
    for row in range(6):
        y0 = row * 8
        butts = sorted(int(v) for v in rng.choice(np.arange(8, 41), int(rng.integers(0, 2)) + 1, replace=False))
        if len(butts) == 2 and butts[1] - butts[0] < 14:
            butts = butts[:1]
        edges = [0] + butts + [48]
        for xa, xb in zip(edges[:-1], edges[1:]):
            tone = tones[int(rng.integers(0, len(tones)))]
            a[y0 + 1:y0 + 8, xa:xb] = tone
            a[y0 + 1, xa:xb] = lit(tone)
            # curved grain: one or two shallow arcs a board
            for _ in range(int(rng.integers(1, 3))):
                ln = int(rng.integers(8, 16))
                cx = int(rng.integers(xa, xb))
                for x in range(cx - ln // 2, cx + ln // 2):
                    if xa < x < xb:
                        t = (x - cx) / (ln / 2)
                        gy = y0 + 3 + int(round(2.5 * t * t))
                        if gy < y0 + 8:
                            a[gy, x] = step_down(tone)
        a[y0] = T(2)  # the seam
        for xb in butts:
            a[y0:y0 + 8, xb] = T(2)
    return a


def reed_mat(w, h, seed_):
    """A woven reed mat: a bound edge, reeds across in pairs, the weave in two tones."""
    rng = np.random.default_rng(seed_)
    a = np.zeros((h, w), np.uint8)
    a[1:h - 1, 1:w - 1] = W(5)
    for y in range(2, h - 2):
        for x in range(2, w - 2):
            if ((x // 2) + (y // 3)) % 2:
                a[y, x] = W(4)
            if y % 3 == 0:
                a[y, x] = W(4) if a[y, x] == W(5) else W(3)
        if rng.random() < 0.15:
            a[y, int(rng.integers(3, w - 3))] = W(6)
    a[1, 1:w - 1] = W(6)
    a[h - 2, 1:w - 1] = W(3)
    a[1:h - 1, 1] = W(3)
    a[1:h - 1, w - 2] = W(3)
    a[0, 1:w - 1] = O
    a[h - 1, 1:w - 1] = O
    a[1:h - 1, 0] = O
    a[1:h - 1, w - 1] = O
    for x in range(3, w - 3, 4):  # the bound edge: stitches
        a[1, x] = W(4)
        a[h - 2, x] = W(2)
    return a


def doorway():
    a = boards(41)[0:16, 0:16].copy()
    a[5] = O
    a[6] = S(5)
    a[7] = S(4)
    a[8] = S(3)
    a[9] = O
    a[10:12] = S(0)
    for x in range(16):
        a[12, x] = S(0) if x % 2 else VOID
        a[13, x] = S(0) if x % 4 == 1 else VOID
    a[14:] = VOID
    return a


def passage():
    a = boards(43)[0:16, 0:16].copy()
    return np.vectorize(step_down)(a).astype(np.uint8)


# ---------------------------------------------------------------- windows


def window(night):
    """The outside's pointed lens window: pale silver frame, mullion cross, 12 by 28 glass."""
    a = np.zeros((32, 16), np.uint8)
    cx = 7.5
    for y in range(1, 31):
        t = (y - 15.5) / 15.0
        half = 6.6 * np.sqrt(max(0.0, 1 - t ** 1.5 if t >= 0 else 1 - (-t) ** 1.5))
        for x in range(16):
            dx = abs(x - cx)
            if dx <= half + 1.0:
                a[y, x] = O
            if dx <= half:
                a[y, x] = S(5) if x < cx else S(4)
            if dx <= half - 1.6 and 2 < y < 29:
                if night:
                    a[y, x] = I("azure", 1) if y < 14 else I("azure", 0)
                else:
                    a[y, x] = Gl(3) if y < 9 else Gl(2) if y < 21 else Gl(1)
    a[3:29, 7:9] = np.where(a[3:29, 7:9] != O, S(4), O)  # mullion
    a[15, 2:14] = np.where(a[15, 2:14] != 0, S(4), 0)  # transom
    a[16, 3:13] = np.where((a[16, 3:13] != 0) & (a[16, 3:13] != O), S(2), a[16, 3:13])
    if night:
        a[6, 10] = I("azure", 2)
        a[7, 10] = I("azure", 2)
    else:
        a[6, 10] = Gl(3)
        a[5:9, 4] = Gl(3)
    a[30, 2:14] = np.where(a[30, 2:14] != 0, S(2), 0)  # the sill shadow
    return a


# ---------------------------------------------------------------- built-ins


def box(a, x0, y0, x1, y1, fill, line=O):
    a[y0:y1 + 1, x0:x1 + 1] = line
    a[y0 + 1:y1, x0 + 1:x1] = fill


def frame_top(a, w, y0):
    """A grown curved top: a pale arch bar with a leaf pair at its crown."""
    for x in range(w):
        t = (x - (w - 1) / 2) / ((w - 1) / 2)
        y = y0 + int(round(3 * t * t))
        a[y, x] = O
        a[y + 1, x] = C(3)
        a[y + 2, x] = T(2)
    a[y0 - 1, w // 2 - 1] = N(3)
    a[y0 - 1, w // 2 + 1] = G(3)


def shelf(kind):
    """16x40 tall shelf on the back wall: grown posts, a curved top, three shelves of goods."""
    rng = np.random.default_rng({"herb-0": 1, "herb-1": 2, "herb-2": 3, "remedy-0": 4, "remedy-1": 5,
                                 "linen": 6}[kind])
    a = np.zeros((40, 16), np.uint8)
    box(a, 0, 3, 15, 39, T(2))
    a[4:39, 1] = C(3)
    a[4:39, 14] = T(3)
    a[4:39, 2:14] = T(1)
    frame_top(a, 16, 1)
    a[0:3] = np.where(a[0:3] == 0, 0, a[0:3])
    for sy in (14, 25, 36):
        a[sy, 1:15] = C(3)
        a[sy + 1, 1:15] = T(2)
        x = 2
        while x < 13:
            if kind.startswith("herb"):
                # hanging bundles under the shelf above and jars on the board
                if rng.random() < 0.5 and sy > 14:
                    col = [N(3), G(2), Sg(3), W(4)][int(rng.integers(0, 4))]
                    a[sy - 10, x + 1] = W(3)
                    a[sy - 9:sy - 5, x:x + 3] = col
                    a[sy - 5, x + 1] = step_down(col)
                    x += 4
                    continue
                wd, ht = 3, int(rng.integers(3, 6))
                col = [L(4), C(2), Sg(2), T(3)][int(rng.integers(0, 4))]
            elif kind.startswith("remedy"):
                wd, ht = 2 + int(rng.random() < 0.4), int(rng.integers(4, 8))
                col = [I("azure", 2), Sg(3), G(3), Gl(2), I("berry", 3) if ("berry", 3) in px.INDEX_OF else W(4)][
                    int(rng.integers(0, 5))]
            else:
                wd, ht = 5, int(rng.integers(3, 6))
                col = [L(5), L(4), Sg(3)][int(rng.integers(0, 3))]
            x1 = min(13, x + wd)
            a[sy - ht:sy, x:x1] = col
            a[sy - ht, x:x1] = lit(col)
            a[sy - ht:sy, x1 - 1] = step_down(col)
            if kind.startswith("remedy") and ht > 4:
                a[sy - ht - 1, x] = C(1)  # a cork
            if kind == "linen":
                for yy in range(sy - ht + 1, sy, 2):
                    a[yy, x:x1] = step_down(col)
            x = x1 + 1
    a[37:40, 1:15] = T(2)
    a[39, :] = O
    return a


def herb_rack():
    """16x32: the pantry's side run seen end on: two grown posts, a rail, herbs hanging."""
    a = np.zeros((32, 16), np.uint8)
    for x in (2, 13):
        a[4:31, x - 1] = O
        a[4:31, x] = C(3)
        a[4:31, x + 1] = T(2)
    a[3, 1:15] = O
    a[4, 1:15] = C(3)
    a[5, 1:15] = T(2)
    for i, x in enumerate((4, 7, 10)):
        col = (N(3), Sg(3), W(4))[i]
        a[6, x + 1] = W(3)
        a[7:13, x:x + 3] = col
        a[7, x:x + 3] = lit(col)
        a[12, x + 1] = step_down(col)
    a[22, 1:15] = O
    a[23, 1:15] = C(3)
    a[24, 2:14] = T(2)
    box(a, 4, 17, 7, 22, L(4))
    box(a, 9, 18, 12, 22, C(2))
    a[31, 1:15] = O
    return a


def counter(kind):
    """16x32: the healer counter, a pale grown top over curved woven front panels."""
    a = np.zeros((32, 16), np.uint8)
    l0 = 1 if kind == "left" else 0
    r0 = 14 if kind == "right" else 15
    a[8:31, l0:r0 + 1] = O
    a[9:13, l0 + 1:r0] = C(3)  # top
    a[9, l0 + 1:r0] = C(4)
    a[13, l0 + 1:r0] = T(2)
    a[14:30, l0 + 1:r0] = S(3)  # front: grown silver
    # a curved woven panel per tile
    for y in range(16, 28):
        for x in range(l0 + 2, r0 - 1):
            t = (x - 7.5) / 6.0
            if y >= 16 + int(round(3 * t * t)):
                a[y, x] = W(5) if ((x // 2) + (y // 2)) % 2 else W(4)
    a[28, l0 + 1:r0] = S(2)
    a[29, l0 + 1:r0] = S(1)
    if kind == "left":
        a[9:30, 1] = O
        a[10:29, 2] = S(4)
    if kind == "right":
        a[9:30, 14] = O
        a[10:29, 13] = S(1)
    if kind == "mid":  # a mortar and pestle
        box(a, 5, 5, 10, 9, K(3))
        a[6, 6:10] = K(1)
        a[2:6, 9] = C(3)
        a[2, 9] = O
    if kind == "mid-b":  # an open herbal and a little bottle
        a[7:10, 2:11] = L(5)
        a[7, 2:11] = O
        a[8:10, 6] = L(3)
        a[8, 3:6] = T(2)
        box(a, 11, 4, 13, 9, I("azure", 2))
        a[3, 12] = C(1)
    a[30:32] = np.where(a[30:32] == 0, 0, a[30:32])
    return a


def ward_bed():
    """32x48, 2 by 2: a grown pale frame, a curved headboard, sage blanket, pale linen."""
    a = np.zeros((48, 32), np.uint8)
    # headboard: a curved grown board standing at the back
    for x in range(2, 30):
        t = (x - 15.5) / 14.0
        top = 4 + int(round(6 * t * t))
        a[top, x] = O
        a[top + 1:18, x] = C(3)
        a[top + 1, x] = C(4)
    a[4:18, 1] = O
    a[4:18, 30] = O
    for x in (2, 29):  # the grown posts
        a[2:46, x - 1] = O
        a[2:46, x] = C(3) if x == 2 else T(2)
        a[2:46, x + (1 if x == 2 else -1)] = T(3)
        a[1, x] = N(3)
    box(a, 3, 16, 28, 43, L(5))  # mattress
    a[17:22, 6:26] = L(5)
    box(a, 7, 17, 24, 22, L(4))  # pillow
    a[18, 8:24] = L(5)
    box(a, 3, 24, 28, 43, Sg(3))  # the blanket
    a[25, 4:28] = Sg(4)
    a[26, 4:28] = L(5)  # turned back sheet
    for x in range(5, 27, 4):
        a[31:42, x] = Sg(2)
    a[42, 4:28] = Sg(1)
    a[44:46, 1:31] = O
    a[44, 3:29] = T(2)
    a[46:48, 1] = O
    a[46:48, 30] = O
    return a


def willow_screen():
    """16x48: woven willow on a grown curved frame (ruling 3)."""
    a = np.zeros((48, 16), np.uint8)
    for x in range(1, 15):
        t = (x - 7.5) / 6.5
        top = 2 + int(round(5 * t * t))
        a[top, x] = O
        a[top + 1, x] = C(3)
        for y in range(top + 2, 40):
            a[y, x] = W(4) if ((x // 2) + (y // 2)) % 2 else W(5)
            if y % 4 == 0 and x % 2:
                a[y, x] = W(3)
    a[6:46, 0] = O
    a[6:46, 1] = C(3)
    a[6:46, 14] = T(2)
    a[6:46, 15] = O
    a[40, 1:15] = O
    a[41, 2:14] = T(2)
    a[45:48, 0:2] = O
    a[45:48, 14:16] = O
    a[0:2, 7] = N(3)
    a[1, 8] = G(3)
    return a


def kitchen(kind):
    if kind == "klarder":
        a = np.zeros((48, 16), np.uint8)
        frame_top(a, 16, 2)
        box(a, 0, 5, 15, 47, C(3))
        a[6:47, 1:15] = T(3)
        a[6:47, 7:9] = O
        for x0 in (2, 9):
            for y in range(9, 43):
                for x in range(x0, x0 + 5):
                    a[y, x] = W(5) if ((x // 2) + (y // 2)) % 2 else W(4)
        a[25, 6] = C(1)
        a[25, 9] = C(1)
        return a
    a = np.zeros((32, 16), np.uint8)
    a[8:32] = O
    a[9:13, 1:15] = C(3)
    a[9, 1:15] = C(4)
    a[13, 1:15] = T(2)
    a[14:31, 1:15] = S(3)
    a[15:30, 2:7] = S(4)
    a[15:30, 9:14] = S(4)
    a[22, 6] = C(1)
    a[22, 9] = C(1)
    if kind == "ksink":
        box(a, 3, 9, 12, 12, K(1))
        a[10:12, 4:12] = Gl(1)
        a[5:9, 7] = K(2)
        a[5, 7:10] = K(2)
    if kind == "kstove":  # a small stone cook stove with a copper pot
        a[0:32] = 0
        box(a, 0, 6, 15, 31, K(2))
        a[7:12, 1:15] = K(3)
        a[7, 1:15] = K(4)
        for y in (15, 21, 27):
            a[y, 1:15] = K(1)
        box(a, 4, 17, 11, 27, VOID)
        a[24:27, 6:10] = I("gold", 3) if ("gold", 3) in px.INDEX_OF else W(6)
        box(a, 4, 2, 10, 7, W(3))
        a[3, 5:10] = W(4)
    if kind == "kcounter":
        a[7:9, 3:6] = G(3)  # a pot of greens
        a[9, 3:6] = W(3)
    return a


def plant_stand():
    """16x48: a living plant trained up a grown stake from a woven trough."""
    a = np.zeros((48, 16), np.uint8)
    box(a, 1, 36, 14, 47, W(4))
    a[37, 2:14] = W(5)
    for y in range(39, 46, 3):
        a[y, 2:14] = W(3)
    a[3:37, 7] = T(2)
    rng = np.random.default_rng(9)
    for y in range(4, 37, 3):
        side = -1 if (y // 3) % 2 else 1
        for k in range(1, 5):
            x = 7 + side * k
            col = N(3) if k < 3 else G(2)
            a[y, x] = col
            a[y - 1, x] = N(4) if k == 2 else a[y - 1, x]
        if rng.random() < 0.3:
            a[y + 1, 7 + side * 3] = L(5)  # a pale flower
    return a


def stand_elf():
    """16x32: the elf furniture stand, a grown arch (note 132 S3) with a catalogue on a ledge."""
    a = np.zeros((32, 16), np.uint8)
    for x in range(16):
        t = (x - 7.5) / 7.5
        top = 2 + int(round(8 * (1 - np.sqrt(max(0.0, 1 - t * t)))))
        for d, col in enumerate((O, C(3), C(3), T(2))):
            if 0 <= top + d < 32:
                a[top + d, x] = col
    for x in (0, 15):
        a[8:31, x] = O
    a[8:31, 1:3] = C(3)
    a[8:31, 13:15] = T(2)
    a[8:31, 3] = O
    a[8:31, 12] = O
    a[18, 3:13] = O  # the ledge
    a[19, 4:12] = C(3)
    a[20, 4:12] = T(2)
    box(a, 5, 14, 10, 18, G(2))  # the catalogue, green bound
    a[15, 6:10] = G(4)
    a[0:3, 7] = N(3)
    a[1, 8] = G(3)
    for y in range(10, 30, 4):  # a vine up the left post
        a[y, 1] = N(3)
        a[y + 1, 2] = G(3)
    a[31, 0:16] = O
    return a


# ---------------------------------------------------------------- rim and render


def rim_colour(d):
    if d <= 1.0:
        return S(2)  # the lip (V4b1: one step lighter than the seed)
    if d <= 2.0:
        return S(3)
    if d <= R - 1.5:
        return S(4)
    if d <= R - 0.6:
        return S(5)  # the outer edge catches the light
    return O


def runs(grid, k):
    """Face runs: (floor row fy, first cell x0, cells n) for every run of k == 2 wall cells."""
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


def no_trim(strip):
    """A face strip with the arch trim rows (8 to 12) filled with wall boards (V4d1, shelf runs)."""
    out = strip.copy()
    out[8:13] = strip[14:19]
    return out


def render(grid, face_at, floor_at, tiles, door=(), plain=None):
    """The shell of a grid ('F' floor, 'W' wall, '.' void) as palette indices. `face_at(x, y)`
    names the face strip of a wall cell, `floor_at(x, y)` gives the 16x16 floor cell; `door`
    holds the cells that take the doorway. `plain(fy, x0, n)` marks face runs with tall shelves in
    front (V4d1, review fix 5): there the arch trim is dropped and a full height rib stands every
    `BAY` cells, so the sliver of wall above the shelves reads as ribs, not a bare cap."""
    h, w = len(grid), len(grid[0])
    k = hseed.faces_of(grid)
    HP, WP = h * TS, w * TS
    inside = np.zeros((HP, WP), bool)
    rimable = np.zeros((HP, WP), bool)
    floorpx = np.zeros((HP, WP), bool)
    noshade = np.zeros((HP, WP), bool)
    out = np.full((HP, WP), VOID, np.uint8)
    # the arcade per face run: drops per px column and the rib columns
    drop_of = {}
    run_px = []
    flat = set()
    for fy, x0, n in runs(grid, k):
        drops = np.zeros(n * TS, int)
        if plain is not None and plain(fy, x0, n):
            b = list(range(0, n, BAY))
            if n - b[-1] < 2 and len(b) > 1:
                b.pop()
            b.append(n)
            flat |= {(fy, x0 + c) for c in range(n)}
        else:
            b = bays(n, fy * 37 + x0 * 11 + n)
            for i in range(len(b) - 1):
                for c in range(b[i] * TS, b[i + 1] * TS):
                    drops[c] = arch_drop(c + 0.5, b[i] * TS, b[i + 1] * TS)
        ribs = [(x0 + c) * TS for c in b]
        for c in range(n):
            drop_of[(fy, x0 + c)] = drops[c * TS:(c + 1) * TS]
        run_px.append((fy, x0, n, ribs, drops))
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
                fy = y + 3 - k[y, x]
                drops = drop_of[(fy, x)]
                strip = tiles[face_at(x, y)]
                strip = no_trim(strip) if (fy, x) in flat else arch_strip(strip, drops)
                band = np.zeros((TS, TS), bool)
                top_cell = not (y - k[y, x] - 1 >= 0 and k[y - k[y, x] - 1, x] >= 0)
                if top_cell:
                    for cx in range(TS):
                        lim = R + drops[cx] - k[y, x] * TS
                        if lim > 0:
                            band[:min(lim, TS), cx] = True
                if x > 0 and grid[y][x - 1] == "F":
                    band[:, :R] = True
                if x < w - 1 and grid[y][x + 1] == "F":
                    band[:, TS - R:] = True
                inside[sl] |= ~band
                rimable[sl] = band
                out[sl] = strip[k[y, x] * TS:(k[y, x] + 1) * TS]
            elif c == "W":
                rimable[sl] = True
    # the ribs over each run (a rule, ruling 4), drawn on the whole 48 px face
    for fy, x0, n, ribs, drops in run_px:
        y0, x0p = (fy - 3) * TS, x0 * TS
        seg = out[y0:y0 + 48, x0p:x0p + n * TS].copy()
        seg = rib(seg, x0p, ribs, drops, 8)
        keep = ~rimable[y0:y0 + 48, x0p:x0p + n * TS]
        out[y0:y0 + 48, x0p:x0p + n * TS] = np.where(keep, seg, out[y0:y0 + 48, x0p:x0p + n * TS])
    floorpx &= inside
    di = distance(inside, R + 1)
    for (py, pxx) in zip(*np.nonzero(rimable)):
        dd = di[py, pxx]
        out[py, pxx] = VOID if dd > R + 0.4 else rim_colour(dd)
    near = distance(~floorpx, 2)
    for (py, pxx) in zip(*np.nonzero(floorpx & (near <= 2) & ~noshade)):
        out[py, pxx] = step_down(out[py, pxx])
    return out


# ---------------------------------------------------------------- the set


SAMPLE = ["..........", ".WWWWWWWW.", ".WWWWWWWW.", ".WWWWWWWW.", ".WWWWWWWW.", ".WFFFFFFW.",
          ".WFFFFFFW.", ".WWWWWWWW.", ".........."]


def sample(tiles):
    blk = tiles["board-a"]
    return render(SAMPLE, lambda x, y: "face-plain-0" if x % 2 else "face-plain-1",
                  lambda x, y: blk[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS], tiles)


def seed_tiles(rims=True):
    t = {}
    for f in ("plain-0", "plain-1", "vine", "patch"):
        t["face-" + f] = face(f)
    for i, n in enumerate("abcd"):
        t["board-" + n] = boards(50 + i)
    t["reed-mat"], t["reed-runner"] = reed_mat(48, 32, 61), reed_mat(64, 16, 62)
    t["doorway"], t["passage"] = doorway(), passage()
    t["window"], t["window-night"] = window(False), window(True)
    for kd in ("left", "mid", "mid-b", "right"):
        t["counter-" + kd] = counter(kd)
    t["ward-bed"], t["willow-screen"] = ward_bed(), willow_screen()
    for v in range(3):
        t[f"herb-shelf-{v}"] = shelf(f"herb-{v}")
    t["herb-rack"] = herb_rack()
    t["remedy-shelf-0"], t["remedy-shelf-1"], t["linen-shelf"] = shelf("remedy-0"), shelf("remedy-1"), shelf("linen")
    for kd in ("kcounter", "ksink", "kstove", "klarder"):
        t[kd] = kitchen(kd)
    t["plant-stand"], t["stand-elf"] = plant_stand(), stand_elf()
    if rims:
        sm = sample(t)
        for name, (cx, cy) in {"cap-top": (3, 2), "cap-left": (1, 5), "cap-right": (8, 5),
                               "cap-bottom": (3, 7), "corner-out-tl": (1, 2), "corner-out-tr": (8, 2),
                               "corner-out-bl": (1, 7), "corner-out-br": (8, 7)}.items():
            t[name] = sm[cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        t["arcade-sample"] = sm[TS:4 * TS, 2 * TS:8 * TS].copy()
        t["sample-room"] = sm
    return t


SHEET_ROWS = [
    ["face-plain-0", "face-plain-1", "face-vine", "face-patch", "arcade-sample", "window", "window-night"],
    ["cap-top", "cap-left", "cap-right", "cap-bottom", "corner-out-tl", "corner-out-tr", "corner-out-bl",
     "corner-out-br", "doorway", "passage"],
    ["board-a", "board-b", "board-c", "board-d", "reed-mat", "reed-runner"],
    ["counter-left", "counter-mid", "counter-mid-b", "counter-right", "ward-bed", "ward-bed-b", "willow-screen",
     "herb-shelf-0", "herb-shelf-1", "herb-shelf-2", "herb-rack", "remedy-shelf-0", "remedy-shelf-1",
     "linen-shelf"],
    ["kcounter", "ksink", "kstove", "klarder", "plant-stand", "stand-elf", "sample-room"],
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
        sys.exit("FROZEN: the PNGs are the source now (V4b1); --force would lose hand work")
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
