#!/usr/bin/env python3
"""clothes-skirts-trousers: four skirts and seven pairs of trousers for note 170, on the ten bodies.

Drawn on clothes_base.py (whole trousers, waistband, hands). The cloth is the wool ramp, which takes
the piece's colour; trim and stockings have their own ramps. Every mark is placed from the waistband,
a leg's own hem or the edge of the cloth, so it moves with the walk.
Writes people/clothes/<body>/<id>.png and icons-wear/icon-wear-<id>.png. Names and colours of the
skirts: people/clothes/skirts.json (not game content).
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clothes_base as cb  # noqa: E402

spec = importlib.util.spec_from_file_location("hats_first", os.path.join(HERE, "hats-first.py"))
hf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hf)
px, I, WOOL, CLOTH = cb.px, cb.I, cb.WOOL, cb.CLOTH


def ramp(name, *steps):
    return [I[(name, s)] for s in steps]


STOCKING = [I[("void", 0)], *ramp("stone", 0, 0, 1, 2, 2)]  # the brown of the starting trousers
CREAM = ramp("cream", 0, 1, 2, 3, 4, 4)
SILVER = ramp("silver", 0, 1, 2, 3, 4, 5)
TAN = ramp("cream", 0, 1, 2, 3, 3, 3)
GOLD = ramp("gold", 0, 1, 2, 3, 4, 4)


def swap(row, xs, to):
    """Wool pixels of one row to another ramp, shade for shade; the outline stays."""
    for x in xs:
        if 0 <= x < 16 and row[x] in WOOL[1:]:
            row[x] = to[WOOL.index(row[x])]


# ---- skirts -------------------------------------------------------------------------


def outline(body, view, frame, longer, hem_row=None):
    """{row: (first, last column)} of a skirt: today's shape, its hem `longer` rows lower or at `hem_row`."""
    woman = body[:-1] + "f"
    y, x0, x1 = cb.band(body, view, frame)
    if view == 1 and "wizard" in body:
        x1 = min(x1, 10)  # the hand that swings forward is not hip
    old = cb.split(woman, view, frame if view == 1 else 0)[1]
    rows = np.nonzero(old.any(1))[0]
    spans = [(int(np.nonzero(old[r])[0][0]), int(np.nonzero(old[r])[0][-1])) for r in rows[-2:]]
    wide, hem = spans
    if view != 1:  # the hands hide the edges of a dwarf's or halfling's
        wide = (4, 11) if "wizard" in body else (3, 12)
        hem = (wide[0] - 1, wide[1] + 1)
    low = int(rows[-1]) + (frame % 2 if view != 1 else 0)
    low = max(low + longer, y + (3 if longer >= 0 else 2))
    low = hem_row or low
    out = {}
    for r in range(y + 1, low):
        k = r - y
        out[r] = (min(x0, max(x0 - k, wide[0])), max(x1, min(x1 + k, wide[1])))
    out[low] = (min(hem[0], x0), max(hem[1], x1))
    return out


def blank(body, view, frame, belt):
    """Stockings below a belt in its own colour."""
    c = cb.cell(cb.base(body, "trousers"), view, frame).copy()
    y = cb.band(body, view, frame)[0]
    for r in range(36):
        for x in range(16):
            if c[r, x]:
                c[r, x] = (belt if r == y else STOCKING)[WOOL.index(c[r, x])]
    return c


def fill(c, spans, shade):
    """Cloth in the outline; shade(column from the left, width) gives the folds."""
    low = max(spans)
    c[min(spans):low + 1] = 0  # no leg beside the skirt
    for r, (a, b) in spans.items():
        c[r, a:b + 1] = [WOOL[0], *(WOOL[shade(x, b - a - 1)] for x in range(b - a - 1)), WOOL[0]]
        if r == low:
            c[r, a + 1:b] = WOOL[1]


def plain_skirt(body, view, frame):
    c = blank(body, view, frame, STOCKING)
    if cb.skirted(body):  # pixel for pixel the skirt these farmers wear today
        old = cb.split(body, view, frame)[1]
        if view != 1 and frame % 2:  # what a sleeve hid
            shift = np.roll(cb.split(body, view, 0)[1], 1, axis=0)
            old = np.where(old == 0, shift, old)
        c[cb.band(body, view, frame)[0] + 1:np.nonzero(old.any(1))[0][-1] + 1] = 0
        for s in range(6):
            c[old == CLOTH[s]] = WOOL[s]
        return c
    spans = outline(body, view, frame, 0)
    fill(c, spans, lambda x, n: 4 if x == 0 else 2 if x == n - 1 else (3, 2, 4)[(x - 1) % 3])
    first = min(spans)
    a, b = spans[first]
    c[first, a + 2:b - 1] = WOOL[3]
    c[max(spans), spans[max(spans)][0] + 1] = WOOL[2]
    return c


def pleated_skirt(body, view, frame):
    """Short, with sharp dark pleats and a pale band at the waist."""
    c = blank(body, view, frame, CREAM)
    spans = outline(body, view, frame, -2)
    fill(c, spans, lambda x, n: 3)
    for r, (a, b) in spans.items():  # the pleats hang straight, whatever the width of the row
        for x in range(a + 1, b):
            c[r, x] = WOOL[((3, 2, 0) if r == max(spans) else (4, 3, 1))[x % 3]]
    return c


def long_skirt(body, view, frame):
    """To the boots, in broad folds, with a gold and cream border above the hem."""
    c = blank(body, view, frame, [*WOOL[:1], *WOOL[1:2] * 5])
    spans = outline(body, view, frame, 0, 32 + frame % 2)
    if view == 1 and frame % 2 and "elf" in body:  # room for the stride
        a, b = spans[max(spans)]
        spans[max(spans)] = (a - 1, b + 1)
    fill(c, spans, lambda x, n: 4 if x < 2 else 2 if x >= n - 2 else 3)
    a, b = spans[max(spans)]
    fold = (a + b) // 2
    for r in sorted(spans)[2:-1]:
        c[r, fold] = WOOL[2]
    r = max(spans) - 2
    a, b = spans[r]
    for x in range(a + 1, b):
        c[r, x] = (CREAM[4], GOLD[2])[(x - a) % 2]
    return c


def apron_skirt(body, view, frame):
    """A full skirt with a white apron in front, tied in a bow behind."""
    c = blank(body, view, frame, CREAM)
    spans = outline(body, view, frame, 1)
    fill(c, spans, lambda x, n: 4 if x == 0 else 2 if x >= n - 2 else 3)
    rows = sorted(spans)
    y = rows[0] - 1
    if view == 0:
        half = 2 if "wizard" in body else 3
        for r in rows[:-1]:
            a, b = max(8 - half, spans[r][0] + 1), min(7 + half, spans[r][1] - 1)
            c[r, a:b + 1] = CREAM[4]
            c[r, b] = CREAM[3]
            if r == rows[-2] and body != "halfling-m":  # his belly leaves too little white for a fold
                c[r, a:b + 1] = CREAM[2]
    elif view == 1:
        for r in rows[:-1]:
            b = spans[r][1] - 1
            c[r, b - 2:b + 1] = CREAM[4] if r != rows[-2] else CREAM[2]
    else:
        c[y, 7:9] = CREAM[2]
        for r, xs in ((y, (6, 9)), (y + 1, (6, 7, 8, 9)), (y + 2, (6, 9))):
            c[r, list(xs)] = CREAM[4]
    return c


# ---- trousers -----------------------------------------------------------------------


class Legs:
    """One cell of whole trousers, with its rows counted from the waistband and from each hem."""

    def __init__(self, body, view, frame):
        self.c = cb.cell(cb.base(body, "trousers"), view, frame).copy()
        self.body, self.view, self.frame = body, view, frame
        self.short = body.startswith(("dwarf", "halfling"))
        self.top = cb.band(body, view, frame)[0]
        self.legs = self.find()

    def runs(self, r):
        on = np.nonzero(self.c[r])[0]
        parts = np.split(on, np.nonzero(np.diff(on) > 1)[0] + 1) if len(on) else []
        if self.view != 1 and len(parts) == 1 and "wizard" in self.body and r > self.top + 2:
            parts = [parts[0][parts[0] < 8], parts[0][parts[0] >= 8]]  # its legs touch
        return [p for p in parts if len(p)]

    def find(self):
        """Each leg from the hem up, as [(row, first column, last column), ...]; the near leg last."""
        fork = [r for r in range(self.top + 2, 36) if self.runs(r) and not self.hand(r)
                and (len(self.runs(r)) > 1 or self.view == 1 and len(self.runs(r)[0]) < 7
                     or self.view != 1 and not self.runs(r)[0][0] < 8 <= self.runs(r)[0][-1])]  # one leg up
        legs = [[], []]
        for r in reversed(fork):
            parts = self.runs(r)
            for p in parts:
                left = p[0] + p[-1] < 15 if self.view != 1 else len(parts) > 1 and p is parts[0]
                legs[0 if left else 1].append((r, int(p[0]), int(p[-1])))
        return [leg for leg in legs if leg]

    def hand(self, r):
        """From the side: is this row still hip, parted only by the hand in front of it?"""
        parts = self.runs(r)
        hand = cb.hands(self.body, self.view, self.frame)[r]
        return self.view == 1 and len(parts) > 1 and hand[parts[0][-1] + 1:parts[1][0]].all()

    def raised(self, leg):
        """Front and back: the leg that is up in a walk step."""
        return self.view != 1 and leg[0][0] < max(other[0][0] for other in self.legs)

    def part(self, rows):
        """From the side, standing: a dark line between two wide legs that would run together."""
        if self.view == 1 and self.frame % 2 == 0:
            for r, a, b in rows:
                self.c[r, (a + b) // 2] = WOOL[1]

    def near(self):
        return self.legs if self.view != 1 else self.legs[-1:]

    def rows(self, lo, hi):
        """(row, first, last) of every leg, `lo` to `hi` rows above its hem."""
        return [row for leg in self.legs for row in leg[lo:hi + 1]]

    def band(self, to, r=0):
        swap(self.c[self.top + r], range(16), to)

    def widen(self, r, a, b, grow_a=1, grow_b=1):
        """A leg's row, one column wider on each side asked for."""
        a2, b2 = max(0, a - grow_a), min(15, b + grow_b)
        self.c[r, a2:b2 + 1] = [WOOL[0], WOOL[4], *[WOOL[3]] * (b2 - a2 - 3), WOOL[2], WOOL[0]]

    def outer(self, a, b):
        """Which side of a leg may grow: both from the side, the outer one from front and back."""
        return (1, 1) if self.view == 1 else (1, 0) if a + b < 15 else (0, 1)


def work(t):
    """Tan patches: both knees in front, one on the seat."""
    for leg in t.near():
        k = 1 if t.short else 2
        rows = leg[k:k + 2]
        if t.view == 0 and t.frame % 2:  # the knee sinks a row, and may lie above the fork
            r, a, b = leg[0]
            if not t.raised(leg):
                rows = [(r - 1, a, b), (r - 2, a, b)]
            elif len(leg) < 4:
                rows = [(y, a, b) for y in (r - 1, r - 2) if y == r - 1 or y > t.top + 2]
        for r, a, b in rows:
            if t.view != 2:
                swap(t.c[r], range(a + 1, b), TAN)
    if t.view == 2:
        for r in (t.top + 1, t.top + 2):
            swap(t.c[r], (9, 10), [CREAM[2]] * 6)  # paler reads as a hole


def river(t):
    """Knee breeches over stockings in blue and cream hoops."""
    n = 1 if t.short else 3
    for leg in t.legs:
        for k, (r, a, b) in enumerate(leg[:n + 1]):
            if k == n:
                t.c[r, a + 1:b] = WOOL[1]
            else:
                swap(t.c[r], range(a + 1, b), CREAM if k % 2 == 0 else ramp("azure", 0, 0, 1, 1, 2, 2))
                if k == 0:
                    t.c[r, a + 1:b] = CREAM[3]


def meadow(t):
    """Wide legs that spread over the boots."""
    for leg in t.legs:
        n = 2 if t.short else 4
        for r, a, b in leg[:n]:
            t.widen(r, a, b, *t.outer(a, b))
        t.part(leg[:n])
        r, a, b = leg[0]
        ga, gb = t.outer(a, b)
        if r < 35:
            t.c[r + 1, max(0, a - ga):b + gb + 1] = WOOL[0]
            t.c[r + 1, max(0, a - ga) + 1:b + gb] = WOOL[1]


def rust(t):
    """Turned-up cuffs, pale inside."""
    for leg in t.legs:
        r, a, b = leg[0]
        ga, gb = t.outer(a, b)
        t.widen(r, a, b, ga, gb)
        swap(t.c[r], range(16) if t.view == 1 else range(a - ga, b + gb + 1), CREAM)
        for r, a, b in leg[1:2]:
            t.c[r, a + 1:b] = WOOL[1]
    t.band(CREAM)


def slate(t):
    """A silver stripe down the outside of each leg."""
    legs_from = min(r for leg in t.legs for r, _, _ in leg)
    for leg in t.near():
        for r, a, b in leg:
            x = (a + b) // 2 if t.view == 1 else a + 1 if a + b < 15 else b - 1
            t.c[r, x] = SILVER[4]
    for r in range(t.top + 1, legs_from):
        if t.hand(r):
            continue
        on = np.nonzero(t.c[r])[0]
        xs = [on[0] + 1, on[-1] - 1] if t.view != 1 else [t.near()[0][-1][1] + 1]
        for x in xs:
            if t.c[r, x] in WOOL[1:]:
                t.c[r, x] = SILVER[4]


def plum(t):
    """Full and baggy, gathered into a gold band at the ankle."""
    for leg in t.legs:
        for r, a, b in leg[1:-1] if len(leg) > 2 else leg[1:]:
            t.widen(r, a, b, *t.outer(a, b))
        t.part(leg[1:-1] if len(leg) > 2 else leg[1:])
        r, a, b = leg[0]
        t.c[r, a + 1:b] = GOLD[2]
        t.c[r, a + 1] = GOLD[3]
    t.band(GOLD)


def night(t):
    """Stars scattered on dark cloth, and a silver belt."""
    t.band(SILVER)
    for i, leg in enumerate(t.near()):
        for k in range(i + 1, len(leg), 3):
            r, a, b = leg[k]
            t.c[r, a + 1 + (k + i) % 2] = CREAM[4]
    for r, x in ((t.top + 1, 6), (t.top + 2, 9)):
        if t.c[r, x] in WOOL[1:]:
            t.c[r, x] = CREAM[4]


SKIRTS = {"plain-skirt": plain_skirt, "pleated-skirt": pleated_skirt,
          "long-skirt": long_skirt, "apron-skirt": apron_skirt}
TROUSERS = {"work-trousers": work, "river-breeches": river, "meadow-trousers": meadow,
            "rust-trousers": rust, "slate-trousers": slate, "plum-trousers": plum, "night-trousers": night}

# Icons: 0 to 5 is the cloth (wool ramp here, cloth ramp in the file, as the other icons).
LEGS = """
................
...0000000000...
..011111111110..
..044333333220..
..044333333220..
..044333333220..
..044332332220..
..044320332220..
..04320..03220..
..04320..03220..
..04320..03220..
..04320..03220..
..04320..03220..
..04320..03220..
..01110..01110..
..00000..00000..
"""


def patch(text, *edits):
    """A text grid with (row, column, new text) written over it."""
    rows = text.strip("\n").split("\n")
    for r, x, new in edits:
        rows[r] = rows[r][:x] + new + rows[r][x + len(new):]
    return "\n" + "\n".join(rows) + "\n"


ICONS = {
    "plain-skirt": """
................
................
....00000000....
....0qrrrrq0....
...0433333320...
...0432433220...
..044324332220..
..043324332420..
..043324332420..
.04332433324320.
.04332433324320.
.04332433324320.
0433324333243320
0222211111111110
.00000000000000.
................
""",
    "pleated-skirt": """
................
................
................
....00000000....
....0tttsss0....
...0314314310...
...0314314310...
..043143143140..
..043143143140..
.01431431431430.
.01431431431430.
0314314314314310
0203203203203200
00.00.00.00.00.0
................
................
................
""",
    "long-skirt": """
.....000000.....
.....011110.....
....04433220....
....04433220....
...0443323220...
...0443323220...
...0443323220...
..044332332220..
..044332332220..
..044332332220..
.04433323332220.
.04433323332220.
.0tctctctctctc0.
.04433323332220.
.01111111111110.
..000000000000..
""",
    "apron-skirt": """
................
....00000000....
..000tttttt000..
.0t00ssssss00t0.
.00.0tttttt0.00.
...04tttttt20...
..044tttttt220..
..044tttttt220..
..044tttttt220..
.0443trrrrt3220.
.0443tttttt3220.
.0443tttttt3220.
04433ssssss33220
0443333333332220
0111111111111110
.00000000000000.
""",
    "work-trousers": patch(LEGS, (2, 7, "cd"), (9, 3, "ssr"), (10, 3, "ssr"), (11, 3, "ssr"),
                           (9, 10, "ssr"), (10, 10, "ssr"), (11, 10, "ssr")),
    "river-breeches": patch(LEGS, (9, 2, "01110"), (9, 9, "01110"), (10, 2, "0tts0"), (10, 9, "0tts0"),
                            (11, 2, "0iih0"), (11, 9, "0iih0"), (12, 2, "0tts0"), (12, 9, "0tts0"),
                            (13, 2, "0iih0"), (13, 9, "0iih0"), (14, 2, "0tts0"), (14, 9, "0tts0")),
    "meadow-trousers": patch(LEGS, *[(r, 1, "044320..043220") for r in (8, 9, 10)],
                             *[(r, 0, "0443320..0433220") for r in (11, 12, 13)],
                             (14, 0, "0111110..0111110"), (15, 0, ".00000....00000.")),
    "rust-trousers": patch(LEGS, (2, 3, "sttsssssrr"), (11, 2, "01110"), (11, 9, "01110"), (12, 1, "0tttsr0"),
                           (12, 8, "0tttsr0"), (13, 1, "0sssrr0"), (13, 8, "0sssrr0"), (14, 1, "0000000"),
                           (14, 8, "0000000"), (15, 1, "......."), (15, 8, ".......")),
    "slate-trousers": patch(LEGS, *[(r, x, "E") for r in range(3, 14) for x in (3, 12)], (14, 3, "D"), (14, 12, "D")),
    "plum-trousers": patch(LEGS, (2, 3, "cddccccccb"), *[(r, 1, "044320..043220") for r in (8, 9, 10, 11)],
                           (13, 2, "0ddc0..0ddc0"), (14, 2, "01110..01110")),
    "night-trousers": patch(LEGS, (2, 3, "DEEDDDDDCC"), (4, 5, "t"), (6, 11, "t"), (5, 9, "t"), (9, 4, "t"),
                            (12, 3, "t"), (10, 11, "t"), (13, 10, "t")),
}
hf.KEY.update({"h": ("azure", 1), "i": ("azure", 2)})


def main():
    for body in cb.BODIES:
        out = os.path.join(HERE, "clothes", body)
        for name in (*SKIRTS, *TROUSERS):
            a = np.zeros_like(cb.sheet(body, "trousers"))
            for view, frame, c in cb.cells(a):
                if name in SKIRTS:
                    c[:] = SKIRTS[name](body, view, frame)
                else:
                    legs = Legs(body, view, frame)
                    TROUSERS[name](legs)
                    c[:] = legs.c
                c[cb.hands(body, view, frame)] = 0
            px.write_indexed(a, os.path.join(out, f"{name}.png"))
    for name, text in ICONS.items():
        px.write_indexed(hf.grid(text, 16, 0, 16), os.path.join(HERE, "..", "icons-wear", f"icon-wear-{name}.png"))


if __name__ == "__main__":
    main()
