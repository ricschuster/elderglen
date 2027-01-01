#!/usr/bin/env python3
"""clothes-first: the thirteen shirts and the Cream Breeches of note 170.

Each is a full sheet in the 64 by 108 layout of the base shirt or trousers, for the adult
bodies, made from that body's own sheet: the cut, shading and arm swing stay, and the pattern is
counted from the top of the cloth in each cell, so it moves with the walk. The shirt and trousers
come from clothes_base.py: shirts end at the waist on every body.
Writes people/clothes/<body>/<id>.png and icons-wear/icon-wear-<id>.png, and base-shirt.png and
base-trousers.png for the bodies whose own base shirt runs on into a skirt.
The piece's colour goes on the base layer's ramp (cloth; wool for trousers); trim is fixed.
"""
import os

import importlib.util
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("hats_first", os.path.join(HERE, "hats-first.py"))
hf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hf)
px = hf.px
import clothes_base as cb  # noqa: E402

I = px.INDEX_OF
CLOTH = [I[("cloth", s)] for s in range(6)]
LINEN = [I[("cream", s)] for s in (0, 1, 2, 3, 4, 4)]
WOOL = [I[("wool", s)] for s in range(6)]
SOCK = [I[("silver", s)] for s in (0, 1, 1, 2, 3, 4)]
GOLD = I[("gold", 3)]
BROWN = [I[("timber", s)] for s in (0, 0, 0, 1, 1, 2)]
FLAME = [I[("gold", s)] for s in (0, 1, 2, 3, 3, 4)]
ICE = [I[("azure", s)] for s in (0, 2, 2, 3, 3, 4)]
FOAM = [I[("azure", s)] for s in (0, 3, 3, 4, 4, 4)]
STAR = [I[("silver", s)] for s in (0, 3, 3, 4, 5, 5)]
GLOW = I[("bloom", 2)]
DARK = I[("timber", 0)]
hf.KEY.update({"G": ("timber", 0), "H": ("timber", 1), "N": ("timber", 2), "J": ("azure", 2), "K": ("azure", 3),
               "L": ("azure", 4), "M": ("bloom", 2)})
ALL = range(16)


def runs(row):
    """Spans of cloth between outline pixels."""
    on = [x for x in range(16) if row[x] not in (0, CLOTH[0])]
    out = []
    for x in on:
        if out and out[-1][-1] == x - 1:
            out[-1].append(x)
        else:
            out.append([x])
    return out


def swap(row, xs, to, frm=CLOTH):
    for x in xs:
        if row[x] in frm[1:]:
            row[x] = to[frm.index(row[x])]


def stripe(c, view, frame, _short):
    top = int(np.nonzero(c.any(1))[0][0])
    # From the side the arm breaks the stripes up, so there is only one.
    for y in (top + 2,) if view == 1 else (top + 2, top + 4):
        swap(c[y], range(16), LINEN)
    if view == 0:
        swap(c[top], range(16), LINEN)
    if view != 1 and frame % 2:
        Cut(c, view).sleeves(LINEN, 4, 1)  # the arm that hangs longer in a walk step


def vest(c, view, frame, _short):
    top = int(np.nonzero(c.any(1))[0][0])
    low = int(np.nonzero(c.any(1))[0][-1])
    for y in range(top, low + 1):
        r, k = c[y], y - top
        if view != 1:
            spans = runs(r)
            if k and len(spans) >= 3:
                for s in (spans[0], spans[-1]):
                    swap(r, s, LINEN)
            if view == 0 and k <= 2:
                swap(r, (6, 7, 8, 9) if k < 2 else (7, 8), LINEN)
            if view == 0 and k == 3:
                r[7] = CLOTH[1]
            if view == 0 and k in (3, 5) and r[8]:
                r[8] = GOLD
            if view == 2 and k == 4:
                for x in range(5, 11):
                    r[x] = CLOTH[1] if x not in (7, 8) else GOLD
        else:
            spans = runs(r)  # the sleeve: mid body standing, swung back or forward walking
            if frame % 2 == 0 and len(spans) == 2 and spans[1][0] - spans[0][-1] == 2 and r[spans[1][0]] == CLOTH[4]:
                swap(r, spans[1][:-1], LINEN)  # on a narrow body it touches the front edge
            for s in spans[1:-1] if frame % 2 == 0 else spans[:1] if frame == 1 and spans[1:] else spans[1:]:
                swap(r, s, LINEN)
    if view != 1:
        Cut(c, view).sleeves(LINEN, 0)  # the long arm of a walk step, down to the cuff


class Cut:
    """Where the parts of a shirt are in one cell. Rows count from the collar: row(0) is the collar.

    `lo` and `hi` are the chest's columns from the front and back (7 and 8 are its middle on every
    body); what lies outside them is sleeve. `low` is the last row of the chest,
    not counting the one that dips over a belly."""

    def __init__(self, c, view):
        self.c, self.side = c, view == 1
        self.top = int(np.nonzero(c.any(1))[0][0])
        ys = np.nonzero(np.isin(c[:, 5:11], CLOTH[1:]).sum(1) >= (2 if self.side else 4))[0]
        self.low = int(ys[-1])
        chest = max(runs(c[self.top + 2]), key=len)
        self.lo, self.hi = chest[0], chest[-1]
        self.belly = False  # the shirt dips over a halfling's belly
        if view == 0:
            above, wide = (len(max(runs(c[y]), key=len)) for y in (self.low - 1, self.low))
            self.belly = wide < above - 2
        self.low -= self.belly

    def put(self, k, xs, to):
        """Trim in place of the cloth, shade for shade, in row k."""
        if self.top + k <= self.low:
            swap(self.c[self.top + k], xs, to)

    def dot(self, k, xs, colour):
        for x in xs:
            if self.top + k <= self.low and self.c[self.top + k, x] in CLOTH[1:]:
                self.c[self.top + k, x] = colour

    def cuffs(self, to):
        """The darkest cloth shade is only used for the end of a sleeve."""
        self.c[self.c == CLOTH[1]] = to[3]

    def sleeves(self, to, skip, rows=36):
        """Front and back: the sleeves from `skip` rows below the shoulder down to the hand, or `rows` of them."""
        for y in range(self.top + 2 + skip, min(36, self.top + 2 + skip + rows)):
            swap(self.c[y], [x for x in ALL if x < self.lo or x > self.hi], to)

    @property
    def last(self):
        return self.low - self.top


def plain(_c, _view, _frame, _short):
    """The base shape as it is."""


def smock(c, view, _frame, _short):
    """Wide linen collar, a gathered row under it, loose hem over the waistband."""
    s = Cut(c, view)
    s.cuffs(LINEN)
    s.put(0, ALL, [LINEN[4]] * 6)  # the palest cream: the darker ones read as bare shoulders
    if view != 1:
        s.put(1, range(s.lo, s.hi + 1), [LINEN[4]] * 6)
        for x in range(s.lo, s.hi + 1):  # a dark line where it meets the neck
            y = s.top + (c[s.top, x] == 0)
            if view == 2 or c[s.top, x] == 0 or 0 in c[s.top, x - 1:x + 2]:
                c[y, x] = CLOTH[1]
        s.dot(2, range(s.lo, 8, 2), CLOTH[1])
        s.dot(2, range(s.hi, 7, -2), CLOTH[1])


def river(c, view, _frame, _short):
    """A pale wave along a long hem, and a pale neck."""
    s = Cut(c, view)
    s.cuffs(FOAM)
    for x in ALL:
        s.put(s.last - (x % 4 in (1, 2)), [x], FOAM)
    if view == 0:
        s.put(0, (6, 9), FOAM)
        s.put(1, (7, 8), FOAM)


def barley(c, view, _frame, _short):
    """Brown braces, meeting in a Y behind, and short sleeves over linen ones."""
    s = Cut(c, view)
    if view == 1:
        s.put(0, (7, 8), BROWN)
        return
    s.sleeves(LINEN, 1)
    left = 5 if max(runs(c[s.low]), key=len)[0] < 5 else 6  # one in from the edge at the waist
    for k in range(s.last + 1):
        x = min(left + max(k - 1, 0), 7) if view == 2 else left
        s.put(k, (x, 15 - x), BROWN)


def embergrain(c, view, _frame, _short):
    """Flames rising from the hem, and a gold collar."""
    s = Cut(c, view)
    s.put(0, ALL, FLAME)
    s.put(s.last, ALL, FLAME)
    if s.belly:
        swap(c[s.low + 1], ALL, FLAME)
    if view == 1:
        return
    s.put(s.last - 1, (s.lo, 7, 8, s.hi), FLAME)
    if s.last > 3:
        s.put(s.last - 2, (7, 8), FLAME)


def blouse(c, view, _frame, _short):
    """Puffed sleeves, linen ruffle down the front, drawn in at the waist."""
    s = Cut(c, view)
    s.cuffs(LINEN)
    s.put(0, ALL, LINEN)
    s.dot(s.last, ALL, CLOTH[1])
    if view == 1:
        return
    if view == 0:
        s.put(1, range(6, 10), LINEN)
        s.put(2, (7, 8), LINEN)
    c[s.top:s.top + 3][np.isin(c[s.top:s.top + 3], LINEN[1:4])] = LINEN[4]  # paler than skin
    for y in (s.top + 1, s.top + 2):  # one pixel wider than the arm, where the cell has room
        xs = np.nonzero(c[y])[0]
        for x, out, shade in ((xs[0], -1, CLOTH[5]), (xs[-1], 1, CLOTH[3])):
            if 0 <= x + out < 16:
                c[y, x + out], c[y, x] = CLOTH[0], shade
            elif c[y, x - out] in CLOTH[1:]:
                c[y, x - out] = shade


def jerkin(c, view, frame, _short):
    """An open jerkin laced over a pale shirt, with a belt."""
    s = Cut(c, view)
    if view == 1:
        vest(c, view, frame, _short)
    else:
        s.sleeves(LINEN, 0)
    if view == 0:
        for k in range(s.last):
            s.put(k, (7, 8), BROWN if k == 2 or k == 4 else LINEN)
            if k:
                s.dot(k, (6, 9), CLOTH[1])
    s.put(s.last, ALL, BROWN)
    if view == 0:
        c[s.low, 7:9] = GOLD


def snowdrift(c, view, _frame, _short):
    """A high collar and a knitted ice-blue yoke."""
    s = Cut(c, view)
    s.cuffs(ICE)
    if view == 0:
        c[s.top, [x for x in range(5, 11) if not c[s.top, x]]] = CLOTH[3]
    s.put(1, ALL if view == 1 else range(s.lo, s.hi + 1), ICE)
    if view != 1:
        s.put(2, [x for x in range(s.lo, s.hi + 1) if min(x, 15 - x) % 2], ICE)


def lantern(c, view, _frame, _short):
    """A lit lantern on the chest."""
    s = Cut(c, view)
    s.cuffs(BROWN)
    s.put(0, ALL, BROWN)
    if view == 0:
        s.dot(1, (7, 8), DARK)
        for k in (2, 3):
            s.dot(k, (6, 9), DARK)
            s.dot(k, (7, 8), GLOW)
        s.dot(4, range(6, 10), DARK)  # on the shortest shirts the waistband is its foot


def night(c, view, _frame, _short):
    """A few stars, a silver belt and a long hem."""
    s = Cut(c, view)
    s.cuffs(STAR)
    s.put(s.last - 1, ALL, SOCK)
    if view == 1:
        return
    if view == 0:
        s.put(0, ALL, STAR)
        s.dot(s.last - 1, (7, 8), GOLD)
    stars = ((1, s.lo + 1), (2, s.hi - 1), (3, 6)) if view == 0 else ((1, s.hi - 1), (2, s.lo + 1), (3, 9))
    for k, x in stars:
        if k < s.last - 1:
            s.dot(k, (x,), STAR[5])


def honey(c, view, _frame, _short):
    """Honeycomb all over the chest, brown collar and cuffs."""
    s = Cut(c, view)
    s.cuffs(BROWN)
    s.put(0, ALL, BROWN)
    if view != 1:
        for k in range(1, s.last + 1):
            s.dot(k, [x for x in range(s.lo, s.hi + 1) if (x + 2 * (k % 2)) % 4 == 1], CLOTH[1])


def breeches(c, _view, _frame, short):
    cuff = 31 if short else 29  # short legs show more cream and less stocking
    for y in range(cuff + 1, 33):
        swap(c[y], range(16), SOCK, WOOL)
    for x in range(16):
        if c[cuff, x] in WOOL[1:]:
            c[cuff, x] = WOOL[1]


PIECES = {"stripe-shirt": ("shirt", stripe), "rose-vest": ("shirt", vest),
          "cream-breeches": ("trousers", breeches),
          "plain-shirt": ("shirt", plain), "field-smock": ("shirt", smock), "river-tunic": ("shirt", river),
          "barley-shirt": ("shirt", barley), "embergrain-shirt": ("shirt", embergrain),
          "plum-blouse": ("shirt", blouse), "moss-jerkin": ("shirt", jerkin),
          "snowdrift-shirt": ("shirt", snowdrift), "lantern-shirt": ("shirt", lantern),
          "night-tunic": ("shirt", night), "honey-shirt": ("shirt", honey)}
LONG = {"field-smock", "river-tunic", "night-tunic"}  # one row longer, over the waistband
ICONS = {
    "stripe-shirt": """
....000..000....
..00tts00stt00..
.04440tsst04430.
0444430tt0433330
0444333003333220
0sstsssssssssrr0
0440433333330220
0440433333330220
0ss0tssssssr0rr0
0110433333320110
.00.43333332000.
...0tssssssr0...
...0433333320...
...0433333220...
...0222222220...
....00000000....
""",
    "rose-vest": """
................
....000..000....
...0440tt0430...
...0443ts0330...
..04443ts03330..
..04443tr03320..
..044333003320..
...043330c320...
...0433302220...
...043330c320...
...0433302220...
..0433330c3320..
..043113021120..
..043333033220..
..022222022220..
...0000000000...
""",
    "cream-breeches": """
................
...0000000000...
..01111dd11110..
..044333333220..
..044333333220..
..044333333220..
.04433332332220.
.04433320332220.
.0443320.033220.
.0443320.033220.
.0443320.033220.
.0111d0..0111d0.
..0BCB0..0BCB0..
..0CDC0..0CDC0..
..0BCB0..0BCB0..
..00000..00000..
"""}


SHIRT = """
....000..000....
..004430033300..
.04444300333320.
0444433333333220
0444333333333220
0440433333330220
0440433333330220
0440433333330220
0440433333330220
0110433333320110
.00043333332000.
...0433333320...
...0433333320...
...0433333220...
...0222222220...
....00000000....
"""


def on_shirt(rows):
    """The plain shirt's icon with some rows drawn anew."""
    grid = SHIRT.strip().split("\n")
    for y, row in rows.items():
        grid[y] = row
    return "\n".join(grid)


ICONS.update({
    "plain-shirt": SHIRT,
    "field-smock": on_shirt({
        1: "..00tts00stt00..", 2: ".04ttts00sstt20.", 3: "0444rssrrssr3220",
        5: "0440515151510220", 6: "0440151515150220", 9: "0ss0433333320rr0",
        13: "..043333333220..", 14: "..022222222220..", 15: "...0000000000..."}),
    "river-tunic": on_shirt({
        1: "..00LLK00KLL00..", 2: ".04444L00L33320.", 9: "0LL0433333320KK0",
        11: "...04LL33LL20...", 12: "...0L33LL33L0..."}),
    "barley-shirt": on_shirt({
        1: "..004H3003H300..", 2: ".0444H3003H3320.", 3: "04444H3333H33220", 4: "04443H3333H33220",
        5: "01104H3333H20110", 6: "0ss04H3333H20rr0", 7: "0ss04H3333H20rr0", 8: "0ss04H3333H20rr0",
        9: "0qq04H3333H20qq0", 10: ".0004H3333H2000.", 11: "...04H3333H20...", 12: "...04H3333H20...",
        13: "...04d3333d20..."}),
    "embergrain-shirt": on_shirt({
        1: "..00ddc00cdd00..", 9: "0110433dd3320110", 10: ".000d33dd33d000.", 11: "...0dd3dd3dd0...",
        12: "...0dddeeddd0...", 13: "...0ddeeeedc0...", 14: "...0cccccccc0..."}),
    "plum-blouse": on_shirt({
        1: ".000tts00stt000.", 2: "04555ss00sr43320", 3: "045554tttts33220", 4: "0455443ts3333220",
        5: "0444043ts3202220", 6: ".04404333320220.", 7: ".0ss04333320rr0.", 8: ".00004333320000.",
        9: "....01111110....", 10: "...0433333320..."}),
    "moss-jerkin": on_shirt({
        2: ".04444100133320.", 3: "0444431ts1333220", 4: "0444331HH1333220", 5: "0tt0431ts1320ss0",
        6: "0tt0431ts1320ss0", 7: "0tt0431HH1320ss0", 8: "0tt0431ts1320ss0", 9: "0qq0431ts1320qq0",
        10: ".000431ts132000.", 11: "...0HHHddHHH0...", 12: "...0431ts1320...", 13: "...0431ts1320...",
        14: "...0221sr1220..."}),
    "snowdrift-shirt": on_shirt({
        0: "....00000000....", 1: "..000555544000..", 2: ".04444111133320.", 4: "0KKKKKKKKKKKKJJ0",
        5: "0440K3K33K3K0220", 6: "04404K3KK3K20220", 9: "0KK0433333320JJ0"}),
    "lantern-shirt": on_shirt({
        1: "..00HHH00HHH00..", 2: ".0444HH00HH3320.", 4: "0444333GG3333220", 5: "044043GGGG320220",
        6: "044043GMMG320220", 7: "044043GMMG320220", 8: "044043GMMG320220", 9: "0HH043GGGG320HH0"}),
    "night-tunic": on_shirt({
        1: "..00EED00DEE00..", 3: "04444F3333333220", 5: "044043333F320220", 7: "04404F3333320220",
        9: "0EE0433F33320DD0", 10: ".000DEEddEED000."}),
    "honey-shirt": on_shirt({
        1: "..00NNH00HNN00..", 2: ".0444NH00HN3320.", 5: "0440331333130220", 6: "0440331333130220",
        7: "0440313131310220", 8: "0440133313330220", 9: "0HH0133313330HH0", 10: ".00031313131000.",
        11: "...0331333130...", 12: "...0331333130...", 13: "...0313131310..."}),
})


def longer(c, body, view, frame):
    """One more row of cloth, over the waistband; the hands stay in front."""
    y, x0, x1 = cb.band(body, view, frame)
    if view == 0 and c[y, 7:9].all():  # the belly is there already
        return
    row = np.full(16, CLOTH[3], np.uint8)
    row[[x0, x0 + 1, x1 - 1, x1]] = CLOTH[0], CLOTH[4], CLOTH[2], CLOTH[0]
    free = (c[y] == 0) & ~cb.hands(body, view, frame)[y]
    for x in range(x0, x1 + 1):
        if free[x]:
            c[y, x] = row[x]


def main():
    for body in cb.BODIES:
        out = os.path.join(HERE, "clothes", body)
        os.makedirs(out, exist_ok=True)
        if cb.skirted(body):
            for layer in ("shirt", "trousers"):
                px.write_indexed(cb.base(body, layer), os.path.join(out, f"base-{layer}.png"))
        for name, (layer, draw) in PIECES.items():
            a = cb.base(body, layer)
            for view, frame, c in cb.cells(a):
                if name in LONG:
                    longer(c, body, view, frame)
                draw(c, view, frame, body.startswith(("dwarf", "halfling")))
            px.write_indexed(a, os.path.join(out, f"{name}.png"))
    for name, text in ICONS.items():
        px.write_indexed(hf.grid(text, 16, 0, 16), os.path.join(HERE, "..", "icons-wear", f"icon-wear-{name}.png"))


if __name__ == "__main__":
    main()
