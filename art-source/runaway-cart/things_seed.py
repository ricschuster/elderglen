"""Seed (draft) pictures of the track and the things on it.

    python3 art-source/runaway-cart/things_seed.py [--force]

After the hand pass (`things_hand.py`) the PNGs are the source: this refuses to overwrite a
picture unless given `--force`.
"""
import math
import os
import sys

import numpy as np

from things_kit import IDX, canvas, dot, layer, outline, over, path, rows, write

PICS = {}


def pad(a, n=1):
    return np.pad(a, n)


def shape(w, h, fn):
    """A picture from a function of the pixel centre giving a key character or None."""
    a = canvas(w, h)
    for y in range(h):
        for x in range(w):
            c = fn(x, y)
            if c:
                a[y, x] = IDX[c]
    return a


# ---------------------------------------------------------------- track
PICS["rail"] = rows(["M" * 16, "N" * 7 + "LL" + "N" * 7, "J" * 6 + "IKKI" + "J" * 6, "O" * 16])
PICS["rail-bell"] = rows(["M" * 16, "y" * 7 + "gg" + "y" * 7, "u" * 6 + "UzzU" + "u" * 6, "O" * 16])
SLOPES = {"down-2": -0.5, "down-1": -0.25, "level": 0, "up-1": 0.25, "up-2": 0.5}
for kind, block in (("sleeper", ["33332", "32222", "22221", "11111"]),
                    ("plank", ["k5544", "54443", "44433", "22222"])):
    for name, s in SLOPES.items():
        a = canvas(11, 11)
        t = math.atan(s)
        for y in range(11):
            for x in range(11):
                dx, dy = x - 5, y - 1
                u = dx * math.cos(t) - dy * math.sin(t)
                v = dx * math.sin(t) + dy * math.cos(t)
                i, j = math.floor(u + 2.5), math.floor(v - 0.5)
                if 0 <= i < 5 and 0 <= j < 4:
                    a[y, x] = IDX[block[j][i]]
        PICS[f"{kind}-{name}"] = outline(a)
PICS["track-end-left"] = outline(pad(rows(["nF32", "nF42", "nF32", "nF32", "nA32", "nF31", "nF42",
                                          "nF32", "FA21", "FA21"])))
PICS["track-end-right"] = outline(pad(rows(["43Fn", "42Fn", "32Fn", "42Fn", "32An", "31Fn",
                                           "42Fn", "32Fn", "21AF", "21AF"])))
PICS["trestle-top"] = outline(pad(rows([
    "3322222222211", "2111111111mmm", ".m..21111..m.", "..m.21111.m..", "...m21111m...",
    "....21111....", "....2111m....", "....2111m...."])))[:-1]
PICS["trestle-post"] = rows(["O2111mO"] * 6 + ["O2mm1mO"] + ["O2111mO"] * 9)
PICS["trestle-foot"] = outline(pad(rows([
    "...2111m...", "...2111m...", "..221111m..", ".2221111mm.", "22111111mmm"])))[1:]
a = canvas(47, 32)
for x in range(47):
    for y0, y1 in ((2, 28), (28, 2)):
        y = round(y0 + (y1 - y0) * x / 46)
        dot(a, "1", (x, y)), dot(a, "m", (x, y + 1))
PICS["trestle-brace"] = a
PICS["bell-hinge"] = outline(pad(rows([
    "..yyy...", ".yzyggJJ", ".yyOguKJ", ".yggguJI", "..uuu...", ".KJ.....", "KJ......", "J......."])))

# ---------------------------------------------------------------- bell
HALF = [3, 4, 5, 5, 5, 6, 6, 6, 7, 7, 8, 9]


def bell(turn, clap=0.0, w=35, h=42, cx=17, cy=13):
    """A cote: a small steep roof on a beam, the bell under it turned about (cx, cy)."""
    a = canvas(w, h)
    c, s = math.cos(turn), math.sin(turn)
    b = canvas(w, h)
    r = 18  # the clapper, hanging a little loose
    kx, ky = cx - r * math.sin(turn + clap), cy + r * math.cos(turn + clap)
    for y in range(h):
        for x in range(w):
            if (x - kx) ** 2 + (y - ky) ** 2 <= 5.5:
                b[y, x] = IDX["u" if x <= kx and y <= ky + 1 else "U"]
    for y in range(h):
        for x in range(w):
            dx, dy = x - cx, y - cy
            u, v = dx * c + dy * s, -dx * s + dy * c
            if 0 <= v < 5 and abs(u) < 1.2:
                b[y, x] = IDX["J"]
            k = math.floor(v - 5)
            if 0 <= k < len(HALF) and abs(u) <= HALF[k] + 0.3:
                f = u / HALF[k] * c + 0.25 * s
                ch = "u" if f > 0.62 else "g" if f > 0.12 else "y"
                if -0.72 < f < -0.38 and 1 < k < 9:
                    ch = "z"
                if k in (8,):
                    ch = {"z": "y", "y": "g", "g": "u", "u": "U"}[ch]
                b[y, x] = IDX[ch]
    for _ in range(2):  # no single pixels sticking out
        f = np.pad(b > 0, 1).astype(int)
        b[(f[:-2, 1:-1] + f[2:, 1:-1] + f[1:-1, :-2] + f[1:-1, 2:]) < 2] = 0
    over(a, outline(b))
    roof = canvas(w, h)
    layer(roof, [
        "..............22..............", "............332211............",
        "..........3332222111..........", "........33322122211111........",
        "......333221222112111111......", "....33322122211221111111mm....",
        "..3332212221122111211111mmmm..", "33322222222111111111111mmmmmmm"], 2, 1)
    layer(roof, ["4443333333333333322222", "322222222222222111111m", "m1mmmmmmm1mmmmmm1mmmmm"], 6, 9)
    return over(a, outline(roof))


PICS["bell-still"] = bell(0)
for k, (t, clap) in enumerate(((0.38, 0.1), (0, 0.12), (-0.38, -0.1))):
    PICS[f"bell-swing-{k}"] = bell(t, clap)
PICS["bell-rung"] = bell(-0.62, 0.3)

# ---------------------------------------------------------------- hanging track
PICS["chain"] = rows([".OOOO.", "OKLJIO", "OKOOIO", "OKOOIO", "OJKIIO", ".OKIO.", ".OLJO.", ".OKIO."])
PICS["chain-hook"] = outline(pad(rows([
    "..KLJ..", "..K.J..", "..KJI..", "...K...", "...KI..", "....JI.", "K...JI.", "KJ.JJI.", ".KJJI.."])))
PICS["chain-snap-0"] = layer(canvas(17, 20), [
    ".....OOOO........", "....OKLJIO.......", "....OKOOIO.......", "..n.OKOOIO..n....",
    "...n.OKO..On.....", "....W.OO.OO......", ".nn.WWW.....nn...", "....W...W........",
    "...n...WWn.......", "..n.OO..W.n......", "....OKO.OIO......", "....OKOOOIO......",
    "....OJKIIO.......", ".....OKIO........", ".....OLJO........", ".....OKIO........"], 0, 2)
PICS["chain-snap-1"] = layer(canvas(17, 20), [
    "....OOOO.........", "...OKLJIO........", "...OKOOIO........", "...OKO.OO........",
    "....OO...........", ".n............n..", "...............", "......n..........",
    "............O....", "..n........OKO...", "..........OKO....", ".....OOO.OIIO....",
    "....OKLJOOOO.....", "....OKOIO........", "....OJIIO........", ".....OOO........."], 0, 1)

# ---------------------------------------------------------------- water wheel
PICS["wheel-spoke"] = rows(["O" * 16, "3333233333323333", "1121111121111111", "O" * 16])
PICS["wheel-arm"] = rows(["O" * 20, "44434444434LL444", "33333233333KJ333", "2222222222" + "2JI222", "O" * 16])[:, :16]
PICS["wheel-arm"][0] = IDX["O"]


def disc(r, tone):
    n = 2 * r + 3
    c = r + 1

    def at(x, y):
        d = math.hypot(x - c, y - c)
        if d > r + 0.3:
            return None
        lit = 0 if d == 0 else -((x - c) + (y - c)) / (d * 1.414)
        return tone(d, lit)
    return outline(shape(n, n, at))


PICS["wheel-hub"] = disc(8, lambda d, l: "O" if 5.3 < d < 6.2 else
                         ("L" if l > 0.5 else "K" if l > -0.2 else "J") if d >= 6.2 else
                         "O" if 2.3 < d <= 3.2 else
                         ("5" if l > 0.3 else "4" if l > -0.4 else "3") if d > 3.2 else
                         "y" if l > 0 or d == 0 else "u")
RADII = (54, 59, 65, 76, 81, 86)
for r in RADII:
    n = 2 * (r + 4) + 1
    c = r + 4

    def felloe(x, y, r=r, c=c):
        d = math.hypot(x - c, y - c)
        k = d - r
        if not -3.5 <= k <= 3.5:
            return None
        lit = -((x - c) + 1.4 * (y - c)) / (d * 1.72)
        if k > 2.5 or k < -2.5:
            return "O"
        if k > 0.5:  # the outer board, lit where it faces up and left
            return "4" if lit > 0.55 else "3" if lit > -0.25 else "2"
        if k > -0.5:
            return "1"
        return "3" if lit > 0.75 else "2" if lit > -0.5 else "3"
    PICS[f"wheel-rim-{r}"] = shape(n, n, felloe)
PICS["wheel-clasp"] = outline(pad(rows(["..KL.", ".KLKJ", "KLOJJ", "KKJJI", ".JJI."])))
PICS["bucket-small"] = rows([
    "......OO......", ".....OLJO.....", "OOOOOOOOOOOOOO", "OKLLKKKKKJJJIO", ".OOOOOOOOOOOO.",
    ".O443333322 1O.".replace(" ", ""), ".OKLKKKJJJIIO.", "..O33322221O..", "..O32222211O..", "...OOOOOOOO..."])


def big_back():
    """Behind the cart: the tub's far wall and the iron bail up to the pin."""
    a = canvas(52, 76)
    b = canvas(52, 76)
    ys = [9 + round(math.asin(u / 21.5) / (math.pi / 2) / 1.55 * 52) for u in range(22)] + [62]
    for u in range(22):  # the bail: two bars that lean together and meet under the pin
        for y in range(ys[u], max(ys[u] + 1, ys[u + 1])):
            dot(b, "J", (25 - u + 1, y)), dot(b, "K", (25 - u, y))
            dot(b, "I", (26 + u + 1, y)), dot(b, "J", (26 + u, y))
    over(a, outline(b))
    pin = disc(3, lambda d, l: "O" if d == 0 else "L" if l > 0.3 else "K" if l > -0.3 else "J")
    over(a, pin, 22, 2)
    wall = canvas(52, 76)
    for y in range(53, 62):
        for x in range(4, 48):
            wall[y, x] = IDX["J" if y == 53 else "I" if y == 54 else "1" if (x - 4) % 9 else "m"]
    return over(a, outline(wall))


def big_front():
    """Under and in front of the cart's wheels: the lit floor edge and the tub below it."""
    a = canvas(52, 24)
    for k in range(20):
        in_ = 0 if k < 4 else (k - 2) // 3
        x0, x1 = 2 + in_, 49 - in_
        for x in range(x0, x1 + 1):
            ch = "M" if k == 0 else "N" if k == 1 else "J" if k == 2 else "O" if k == 3 else None
            if ch is None:
                j = (k - 4) % 4
                ch = "4322"[j] if x < 30 else "3321"[j]
                if j == 3:
                    ch = "1"
                if x < x0 + 2:
                    ch = "4" if j < 3 else "2"
                if x > x1 - 3:
                    ch = "1"
            a[k, x] = IDX[ch]
        for bx in (12, 36):
            if k > 3:
                dot(a, "K", (bx, k)), dot(a, "J", (bx + 1, k)), dot(a, "I", (bx + 2, k))
    return outline(a)


PICS["bucket-big-back"] = big_back()
PICS["bucket-big-front"] = big_front()
for f in range(3):
    def water(x, y, f=f):
        p = (x - 4 * f) % 12
        crest = (1, 1, 0, 0, 0, 1, 1, 2, 2, 2, 2, 1)[p]
        k = y - crest
        if k < 0:
            return None
        if k == 0:
            return "dddbb99bbbbd"[p]
        return "9" if k == 1 else "8" if k < 4 else "7" if k < 8 else "6"
    PICS[f"water-{f}"] = shape(36, 12, water)
PICS["splash-0"] = layer(canvas(27, 18), [
    "...........f...............", ".........d...d.............", "..........fdb..............",
    ".......d.dffdb.d...........", "........dffddb9............", "......bddfddbb9.9..........",
    ".....b9ddddbb9989.........."], 1, 11)
PICS["splash-1"] = layer(canvas(27, 18), [
    "............f............", ".....f............d......", "...........fd............", "..d.....f..db...f........",
    ".......fd......fdb...d...", "....d...db.fd.fdb........", "...fd....dbfddfb...db....", "....db...dffddb...db.....",
    "..d..db..dfddbb..db..b...", "....b.db.dfdbb9.db9.9....", "...9bddbbddddbb9b99b9....", "..98bbddbbddbb99b9998...."], 1, 5)
PICS["splash-2"] = layer(canvas(27, 18), [
    "..f.................d....", "............f............", ".........................", ".d..................d..b.",
    "....d..............b.....", ".........d...d...........", "..b...................b..", "......b....d....b........",
    ".........................", "...9..b..bb..b9..b..9....", ".99bb99bddbb99bdb99bb99.."], 1, 6)

# ---------------------------------------------------------------- signal post


def signal(turn, lamp):
    a = canvas(33, 52)
    px_, py = 9, 19
    b = canvas(33, 52)
    layer(b, ["NLK"] * 30, 8, 16)
    layer(b, ["..NLK..", ".NLLKK.", "KKKJJJI", "JJIIIII"], 6, 46)
    over(a, outline(b))
    c, s = math.cos(turn), math.sin(turn)
    arm = canvas(33, 52)
    for y in range(52):
        for x in range(33):
            u, v = (x - px_) * c + (y - py) * s, -(x - px_) * s + (y - py) * c
            if -4 <= u <= 18.5 and abs(v) <= 2.4 + (0.5 if u > 12 else 0):
                ch = "W" if 10 < u <= 14 else "v" if v < -0.9 else "x"
                if v > 1.2:
                    ch = "s" if 10 < u <= 14 else "X"
                arm[y, x] = IDX[ch]
    over(a, outline(arm))
    over(a, rows([".OO.", "OLKO", "OKJO", ".OO."]), px_ - 2, py - 2)
    glass = {"red": ("v", "x", "X"), "off": ("K", "J", "I"), "green": ("f", "c", "C")}[lamp]
    layer(a, ["..OOO..", ".OIIIO.", "OOOOOOO", "O.123.O", "O.223.O", "O.233.O", "OOOOOOO"]
          and ["...O...", "..OKO..", ".OKJIO.", "OOOOOOO", "OaaaaaO", "OaaaaaO", "OaaaaaO", "OOOOOOO"],
          px_ - 3, 7)
    for j in range(3):
        for i in range(5):
            a[11 + j, px_ - 2 + i] = IDX[glass[0] if i + j < 2 else glass[1] if i + j < 5 else glass[2]]
    return a


PICS["signal-wait"] = signal(0.5, "red")
PICS["signal-turn-0"] = signal(0.02, "off")
PICS["signal-turn-1"] = signal(-0.5, "green")
PICS["signal-passed"] = signal(-0.92, "green")

# ---------------------------------------------------------------- carrot, pie
CARROT = ["..BBiii..", ".BBiiiia.", ".BiBiiia.", ".BBiiiia.", ".BiiBia..", "..Biiia..",
          "..BBiia..", "..Biia...", "...Bia...", "...ia....", "....a...."]
PICS["carrot-0"] = outline(pad(rows(["..l...o..", "o.Gl.lo.l", "lo.l.l.lG", ".lGGllGl.", "...GGGG.."] + CARROT)))
PICS["carrot-1"] = outline(pad(rows(["...l.o...", ".o.l.lo.o", ".lo.ll.lo", "..lGGllG.", "...GGGG.."]
                                    + CARROT[:-2] + ["...ia....", "...a....."])))
PICS["carrot-pop-0"] = rows([
    "...........W...........", "...........W...........", ".....n.....W.....n.....", "......n...WzW...n......",
    ".......n..WzW..n.......", "..........WzW..........", ".........WzzzW.........", "....WWWWzzzWzzzWWWW....",
    ".........WzzzW.........", "..........WzW..........", ".......n..WzW..n.......", "......n...WzW...n......",
    ".....n.....W.....n.....", "...........W...........", "...........W..........."])
PICS["carrot-pop-1"] = rows([
    "...........W...........", "...........z...........", "....i.............lo...", "....BB...........oG....",
    ".......n.......n.......", ".......................", "...........n...........", ".Wz.......n.n.......zW.",
    "...........n...........", ".......................", ".......n.......n.......", "....lo...........iB....",
    "...oG.............B....", "...........z...........", "...........W..........."])
PICS["carrot-pop-2"] = rows([
    "...........n...........", ".......................", "..B.................l..", ".......................",
    ".......................", ".......................", ".......................", "n.....................n",
    ".......................", ".......................", ".......................", ".......................",
    "..o.................i..", ".......................", "...........n..........."])
PICS["pie"] = outline(pad(rows([
    ".......YYYTTTT........", "....TYYYYTTTTTTTt.....", "..TYYTTrrTTTrrTTTTtt..", ".TYTTTTrrTTTrrTTTTTtt.",
    "TYTrrTTTTTTTTTTTrrTttt", "YYTTYYTTYYTTYTTTtTTttt", "VtTTVtTTVtTTVtTtVttV33", ".wwwwwwwwwwwwwwwsssSS.",
    "..wWWwwwwwwwwwwsssSS..", "...sssssssssssSSSDD..."])))
PICS["pie-ledge"] = outline(pad(rows([
    "k55555555555555555544444444433", "3333333WxWxWxWxWxWxWxW22222221",
    ".......xWxWxWxWxWxWxWx........", ".......wxwxwxwxwxwxsxs........",
    "....2..xwxwxwxwxwxwxsx..1.....", ".....2..w.w.w.w.w.s.s..1......",
    "......22..............11......", "........22..........11........",
    "..........22......11..........", "............221111............"])))
for f, r in enumerate((
        ["....W.........", "...Ww....W....", "...w.....wW...", "...Ww.....w...", "....W....wW...", "...w.....W....", "..W......w...."],
        ["...W.....W....", "....W....Ww...", "....wW....w...", "...Ww....wW...", "...w.....W....", "...W.....w....", "....w....W...."],
        ["...w.....w....", "...W.....W....", "....W.....W...", "....w....Ww...", "...W.....w....", "...w.....W....", "...W......w..."])):
    PICS[f"pie-steam-{f}"] = rows(r)
PICS["pie-pop-0"] = rows([
    "...............W...............", "...............W...............", "......n........W........n......",
    ".......nn.....WzW.....nn.......", "........nn....WzW....nn........", "..............WzW..............",
    ".............WzzzW.............", "............WzzzzzW............", "..WWWWWWWWzzzzzWzzzzzWWWWWWWW..",
    "............WzzzzzW............", ".............WzzzW.............", "..............WzW..............",
    "........nn....WzW....nn........", ".......nn.....WzW.....nn.......", "......n........W........n......",
    "...............W...............", "...............W..............."])
PICS["pie-pop-1"] = rows([
    "...............W...............", "...............z...............", "....YT........................",
    "....TtV............rR..........".replace("rR..........", "....rR......"), ".....V..n.............n.rr.....",
    "..............n................", ".........r....................".ljust(31, "."), "..............................".ljust(31, "."),
    "Wzz........n.......n........zzW", "...............................", ".....................YT........",
    "..............n......tV........", "....rR..n.............n........", "....rr..................YYT....",
    "........................TtV....", "...............z...............", "...............W..............."])
PICS["pie-pop-2"] = rows([
    "...............n...............", "..T.........................r..", "...............................",
    "...............................", "...............................", "...............................",
    "...............................", "...............................", "n.............................n",
    "...............................", "...............................", "...............................",
    "...............................", "...............................", "..r.........................Y..",
    "............................V..", "...............n..............."])

# ---------------------------------------------------------------- dust, spark, star


def puffs(w, h, balls):
    a = canvas(w, h)
    for x0, y0, r in balls:
        for y in range(h):
            for x in range(w):
                d = math.hypot(x - x0, y - y0)
                if d <= r:
                    t = ((x - x0) + (y - y0)) / max(r, 1)
                    a[y, x] = IDX["w" if t < -0.3 else "s" if t < 0.7 else "S"]
    return a


PICS["dust-0"] = puffs(21, 12, [(7, 9, 2.3), (13, 9, 2.3), (10, 7, 3.3)])
PICS["dust-1"] = puffs(21, 12, [(3, 9, 2.3), (17, 9, 2.3), (7, 7, 3.3), (13, 7, 2.9)])
PICS["dust-2"] = puffs(21, 12, [(2, 8, 1.5), (18, 7, 1.5), (7, 4, 2.3), (14, 3, 1.5), (11, 8, 1.5)])
PICS["spark-0"] = rows(["...n...", "...z...", "..zWz..", "nzWWWzn", "..zWz..", "...z...", "...n..."])
PICS["spark-1"] = rows([".......", ".n...n.", "..F.F..", "...z...", "..F.F..", ".n...n.", "......."])
PICS["star-0"] = outline(pad(rows([
    ".....n.....", ".....n.....", "....nWn....", "....nWn....", ".nnnWWWzzz.", "nWWWWWWzzzF".replace("F", "z"),
    "..nnWWzzF..", "...nWzzF...", "...nz.zF...", "..nz...zF..", "..n.....F.."])))
PICS["star-1"] = outline(pad(rows([
    "...........", "...........", ".....n.....", ".....W.....", "....nWn....", "..nnWWWzz..", "...nWWzF...",
    "....zzF....", "...nz.zF...", "...........", "..........."])))

# ---------------------------------------------------------------- hay wagon
WW, WH = 96, 62
STRAND = [(0, 0), (1, 0), (2, -1), (3, -1), (4, -2)]


def hay(a, tops, bottom):
    """A heap: light from the upper left, then strands laid in rows across it."""
    xs = sorted(tops)
    for x in xs:
        for y in range(tops[x], bottom):
            d = y - tops[x]
            left = (x - xs[0]) / (xs[-1] - xs[0])
            ch = "T" if d < 5 + 5 * (1 - left) else "V" if d < 13 + 5 * (1 - left) else "t"
            a[y, x] = IDX[ch]
    for j, y in enumerate(range(min(tops.values()) + 3, bottom, 3)):
        for i, x in enumerate(range(xs[0] + 2 + (j * 5) % 8, xs[-1] - 4, 8)):
            flip = (i + j) % 3 == 0
            d = y - tops[x + 2]
            if d < 2:
                continue
            ch = "YYY.T" if d < 9 else "TTT.V" if d < 17 else "VVV.3"
            for (dx, dy), c in zip(STRAND, ch):
                if c != ".":
                    dot(a, c, (x + dx, y + (-dy if flip else dy)))
            dot(a, "t" if d < 17 else "3", (x + 1, y + 1), (x + 2, y + 1))
    return a


def lay(points):
    """Heap tops for every column between hand set points."""
    return {x: round(np.interp(x, [p[0] for p in points], [p[1] for p in points]))
            for x in range(points[0][0], points[-1][0] + 1)}


a = canvas(WW, WH)
over(a, outline(hay(canvas(WW, WH), lay([(10, 34), (16, 28), (30, 26), (44, 24), (52, 17), (60, 12), (70, 10),
                                        (78, 14), (84, 22), (88, 34)]), 44)))
for x in (8, 88):  # the corner stakes
    over(a, outline(layer(canvas(WW, WH), ["43", "32", "32", "32", "32", "32"] + ["21"] * 18, x - 1, 22)))
PICS["hay-wagon-back"] = a
f = canvas(WW, WH)
over(f, outline(hay(canvas(WW, WH), lay([(10, 39), (30, 38), (48, 39), (53, 36), (58, 31), (64, 27), (70, 25), (77, 27),
                                        (83, 32), (87, 38)]), 44)))
side = canvas(WW, WH)
for y in range(41, 54):
    for x in range(6, 91):
        j = (y - 41) % 4
        n = x + (y - 41) // 4 * 11  # each board changes tone at its own place
        side[y, x] = IDX["1" if j == 3 else "544"[j] if n < 44 else "443"[j] if n < 84 else "332"[j]]
for x in (16, 47, 78):
    layer(side, ["32"] * 13, x, 41)
over(f, outline(side))


def cartwheel(r=8):
    def tone(d, l):
        if d > r - 2:
            return "5" if l > 0.5 else "4" if l > -0.2 else "3"
        return "O" if d > r - 3 else "m"
    a = disc(r, tone)
    c = r + 1
    for k in range(-5, 6):
        dot(a, "4", (c + k, c), (c, c + k))
        if abs(k) < 4:
            dot(a, "3", (c + k, c + k), (c + k, c - k))
    return layer(a, [".K.", "KLJ", ".J."], c - 1, c - 1)


for x in (22, 72):
    over(f, cartwheel(), x - 9, WH - 19)
PICS["hay-wagon-front"] = f
BURST = [
    [(18, 22, 1, -1), (23, 18, 0, -1), (28, 20, 1, -2), (14, 25, -1, -1), (32, 24, 1, 0), (21, 24, 1, -1), (26, 25, -1, -1)],
    [(12, 13, -1, -1), (20, 8, 0, -1), (29, 9, 1, -2), (36, 15, 1, -1), (7, 21, -1, 0), (41, 23, 1, 0), (24, 15, 1, -1),
     (17, 19, 1, -1), (31, 19, -1, -1)],
    [(4, 16, 1, 1), (13, 6, 1, 0), (24, 3, -1, 1), (36, 7, 1, 1), (44, 17, -1, 1), (9, 26, 1, 0), (38, 26, 1, 1), (21, 14, 1, 1)],
]
for k, strands in enumerate(BURST):
    a = canvas(49, 32)
    for n, (x, y, dx, dy) in enumerate(strands):
        for i in range(5 if k < 2 else 4):
            dot(a, "YYTTt"[i] if n % 2 else "zYYTT"[i], (x + dx * i, y + (dy * i if abs(dy) < 2 else dy * i // 2 * 1)))
    PICS[f"straw-{k}"] = outline(a)


def save(pics):
    for name, a in pics.items():
        if os.path.exists(path(name)) and "--force" not in sys.argv:
            print("kept", name)
            continue
        write(name, a)


if __name__ == "__main__":
    save(PICS)
