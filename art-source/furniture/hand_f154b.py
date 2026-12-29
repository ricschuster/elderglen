"""F154b (note 154): the 13 festival pieces, drawn by hand, into `festival/`.

Small pieces are letter grids: one letter is one pixel, `#` is the shared outline, `.` is
empty and each piece names its other letters as palette tokens (`tools/px.py`). The wide
pieces are put together from planks, grids and a few hand set shapes on a `Canvas`. A lit
picture is the same drawing with only its flame, glass and near glow letters changed.

The first draw is done and the shape pass edited the PNGs by hand, so they are the source: this
only draws a picture that is missing and never writes over one that exists.

    python3 art-source/furniture/hand_f154b.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

OUT = os.path.join(HERE, "festival")
OAK = {"1": "H1", "2": "H2", "3": "H3", "4": "H4", "5": "H5", "6": "H6"}
WOOL = {"a": "c4", "b": "c3", "c": "c2", "d": "c1", "e": "c0"}
FROST = {"W": "w6", "X": "Q3", "Y": "Q2", "Z": "Q1", "V": "Q0"}
FLEECE = {"w": "m4", "x": "m3", "y": "m2"}
PINE = {"p": "e5", "q": "e4", "r": "e3", "s": "e2", "t": "e1"}


def rows_of(text):
    return text.strip("\n").split("\n")


class Canvas:
    def __init__(self, w, h):
        self.a = np.zeros((h, w), np.uint8)

    def dot(self, x, y, token):
        h, w = self.a.shape
        if 0 <= x < w and 0 <= y < h:
            self.a[y, x] = px.TOKEN_INDEX[token]

    def fill(self, x0, y0, x1, y1, token):
        self.a[y0:y1 + 1, x0:x1 + 1] = px.TOKEN_INDEX[token]

    def grid(self, text, colours, x=0, y=None, flip=False):
        """Letter rows at x, y (standing on the bottom row when y is None); `.` leaves what is there."""
        rows = rows_of(text) if isinstance(text, str) else text
        width = max(len(r) for r in rows)
        for i, row in enumerate(rows):
            assert len(row) == width, (i, len(row), width, row)
        if y is None:
            y = self.a.shape[0] - len(rows)
        colours = {"#": "M0", **colours}
        for dy, row in enumerate(rows):
            for dx, letter in enumerate(reversed(row) if flip else row):
                if letter == "_":
                    self.a[y + dy, x + dx] = 0
                elif letter != ".":
                    self.dot(x + dx, y + dy, colours[letter])

    def plank(self, x0, y0, x1, y1, light, mid, low, edge="M0"):
        """An outlined board: a light top and left, a low bottom and right."""
        self.fill(x0, y0, x1, y1, edge)
        self.fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, mid)
        self.fill(x1 - 1, y0 + 1, x1 - 1, y1 - 1, low)
        if y1 - y0 > 3:
            self.fill(x0 + 1, y1 - 1, x1 - 1, y1 - 1, low)
        self.fill(x0 + 1, y0 + 1, x1 - 2, y0 + 1, light)
        if x1 - x0 < 6:
            self.fill(x0 + 1, y0 + 1, x0 + 1, y1 - 2, light)

    def outline(self):
        """Every empty pixel beside a filled one becomes outline."""
        full = np.pad(self.a > 0, 1)
        near = full[:-2, 1:-1] | full[2:, 1:-1] | full[1:-1, :-2] | full[1:-1, 2:]
        self.a[near & (self.a == 0)] = px.TOKEN_INDEX["M0"]

    def stamp(self, other, x=0, y=0, flip=False):
        src = other.a[:, ::-1] if flip else other.a
        h, w = src.shape
        for dy in range(h):
            for dx in range(w):
                if src[dy, dx] and 0 <= y + dy < self.a.shape[0] and 0 <= x + dx < self.a.shape[1]:
                    self.a[y + dy, x + dx] = src[dy, dx]


def picture(text, colours, w=16, h=32, y=None):
    c = Canvas(w, h)
    c.grid(text, colours, 0, y)
    return c


# ---- Lamps ------------------------------------------------------------------------------
# A squat gourd with a crooked stem: oval eyes, warm cheeks and a one toothed smile.
GOURD = """
......###.......
.....#gh####....
......#hh#LM#...
..####hhhNM###..
.#7766#hh6#554#.
#776n6676666n54#
#766ee6676ee654#
#766ee6666ee654#
#666ee6656ee554#
#6cc66656555cc4#
#6cce666666ecc4#
#655eeteeeee544#
#5555eeeeee5544#
.#554554455444#.
..#4434444343#..
...##########...
"""
GOURD_SKIN = {"7": "F7", "6": "F6", "5": "F5", "4": "F4", "3": "F3", "n": "F4", "t": "F6", "c": "F4",
              "g": "j4", "h": "j2", "L": "L5", "M": "L3", "N": "L2"}

# A lantern under a heavy cap of snow, on an oak post tied with red wool, in a snow drift.
SNOW_LAMP = """
......####......
....##WWWX##....
...#WWWWXXXY#...
..#WWWXWXXXYY#..
.#WWXXXXXXYYYZ#.
.#XX#XYY#YY#ZZ#.
..##v##YY#v###..
...#AQQqqqrC#...
...#AQqijqrC#...
...#AQqijqrC#...
...#AQqfjqrC#...
...#AqqkkqrC#...
...#AqqkkrrC#...
..############..
..#ABBBBBBCCD#..
...##########...
.....#5443#.....
.....#5443#.....
....#abbbcc#....
....#bbbccd#....
.....#54#bc#....
.....#54#bc#....
.....#544###....
.....#5443#.....
.....#4443#.....
...###4433###...
..#WW##43##XX#..
.#WWWXXXXXXYYY#.
#WWXXXXXXYYYYZZ#
#XXXYYYYYYYZZZZ#
.##############.
"""
SNOW_COLOURS = {**OAK, **WOOL, **FROST, "A": "v4", "B": "v3", "C": "v2", "D": "v1",
                "v": "v2", "k": "m4"}

# A candle inside a crown of frosted glass, a ring of pine and berries under it, a silver foot.
FROST_CANDLE = """
.......##.......
..##..#QQ#..##..
..#Q#.#QR#.#R#..
..#QQ##QR##RS#..
..#QQRRQRRRRS#..
..#QRRRijRRSS#..
..#QRRRijRRSS#..
..#QRRRfjRRSS#..
..#QRRRfjRSSS#..
..#QTRRRnRSTS#..
..#QRTRkkRTSS#..
..#QTRRklRSTS#..
..#QRRRklRSSS#..
...#QTRklRTS#...
...#RRSklSST#...
....#RSSSST#....
..############..
.#pqoqpqqoqqrs#.
.#qrqqrpqrqors#.
..###rorrsr###..
......####......
......#AB#......
.....#ABBC#.....
......#BC#......
......#AB#......
......#AB#......
.....#ABBC#.....
...##ABBBBC##...
..#AABBBBBCCD#..
..#BBCCCCCDDD#..
...##########...
"""
CANDLE_COLOURS = {**PINE, "A": "v5", "B": "v4", "C": "v3", "D": "v2", "k": "m4", "l": "m3",
                  "o": "c3"}


def gourd(lit):
    glow = {"e": "y2"} if lit else {"e": "B0"}
    return picture(GOURD, {**GOURD_SKIN, **glow}, h=16)


def snow_lamp(lit):
    if lit:
        glass = {"Q": "y2", "q": "g4", "r": "W5", "i": "w6", "j": "y2", "f": "W4"}
    else:
        glass = {"Q": "Q3", "q": "b3", "r": "b2", "i": "b3", "j": "b3", "f": "M1"}
    return picture(SNOW_LAMP, {**SNOW_COLOURS, **glass})


def frost_candle(lit):
    if lit:
        glass = {"Q": "w6", "R": "g4", "S": "W5", "T": "Q3", "i": "y2", "j": "W5", "f": "W4",
                 "n": "W3"}
    else:
        glass = {"Q": "Q3", "R": "Q2", "S": "Q1", "T": "Q3", "i": "Q2", "j": "Q2", "f": "Q2",
                 "n": "M1"}
    return picture(FROST_CANDLE, {**CANDLE_COLOURS, **glass})


# ---- Seats ------------------------------------------------------------------------------
STRAW = {"7": "t7", "6": "t6", "5": "t5", "4": "t4", "3": "t3", "2": "t2", "a": "c4", "b": "c3",
         "c": "c2"}

# A squared bale seen from above and in front, two bands of twine, loose straws at the edges.
BALE = """
......#.........
.#####6######...
#677667776664#..
#7667b6667b654#.
#6776b6776b665##
#7666b7665b6654#
#6676b6666b5664#
#6667b6656b6554#
################
#5545c4554c4543#
#4554c5445c4434#
#5445c4544c5343#
#4454c4454c3433#
#4344c4343c3432#
#3433c3334c3323#
.##############.
"""

# A sheaf of wheat tied with red wool: the end posts of the harvest bench.
SHEAF = """
..6..7.5..
.67.76.65.
.766765654
7676675645
.767656654
.676565544
..6656554.
...66554..
..aabbbc..
...66554..
..6656544.
..6665544.
.666565444
.665655443
.665554443
.656554343
.555454333
"""


def sheaf():
    c = Canvas(12, 19)
    c.grid(SHEAF, STRAW, 1, 1)
    c.outline()
    return c


def bench_legs(c, y0):
    for x in (3, 25):
        c.plank(x, y0, x + 3, 31, "H4", "H4", "H2")


def harvest_front():
    c = Canvas(32, 32)
    c.plank(7, 5, 24, 9, "H5", "H4", "H2")
    c.plank(7, 11, 24, 15, "H5", "H4", "H2")
    c.stamp(sheaf(), 0, 0)
    c.stamp(sheaf(), 20, 0, flip=False)
    c.plank(4, 27, 27, 29, "H3", "H3", "H2")
    bench_legs(c, 23)
    c.plank(1, 16, 30, 21, "t7", "t6", "t4")
    c.plank(0, 21, 31, 25, "H6", "H4", "H2")
    c.grid("""
.6.5...6.5...6..5...6...5.
5..6.5..6...5..6..5..6.4..
.5...4.5..5.4...5..4...4.4
""", {"6": "t7", "5": "t5", "4": "t4"}, 3, 17)
    for x in (9, 22):
        c.fill(x, 17, x, 20, "c3")
    c.grid("..2...3.....2..3....2", OAK, 5, 23)
    return c


def harvest_back():
    c = Canvas(32, 32)
    c.plank(4, 27, 27, 29, "H3", "H3", "H2")
    bench_legs(c, 23)
    c.fill(5, 12, 26, 21, "t3")
    c.plank(5, 8, 26, 12, "H5", "H4", "H2")
    c.plank(5, 14, 26, 18, "H5", "H4", "H2")
    c.plank(1, 20, 30, 25, "H5", "H4", "H2")
    c.stamp(sheaf(), 0, 3)
    c.stamp(sheaf(), 20, 3)
    c.grid("3.....2...3.....2", OAK, 8, 22)
    return c


def harvest_side():
    c = Canvas(16, 48)
    for x in (1, 10):
        c.plank(x, 40, x + 3, 47, "H4", "H4", "H2")
    c.plank(3, 43, 11, 45, "H3", "H3", "H2")
    c.plank(9, 12, 14, 41, "H5", "H4", "H2")
    c.plank(0, 13, 10, 38, "t6", "t6", "t4")
    c.plank(0, 37, 14, 42, "H6", "H4", "H2")
    for y in (20, 32):
        c.fill(1, y, 9, y, "c3")
    for i, y in enumerate(range(15, 37, 2)):
        c.grid(("7..5.6..", ".5..7..4", "..7..5..", "5..4..7.")[i % 4],
               {"7": "t7", "6": "t7", "5": "t5", "4": "t4"}, 2, y)
    for y in (20, 32):
        c.fill(1, y, 9, y, "c3")
    c.stamp(sheaf(), 5, 0)
    c.stamp(sheaf(), 5, 22)
    return c


# The curled end of the sleigh's runner, rising from the ground and turning back in.
CURL = """
..###....
.#554##..
#55#443#.
#54##43#.
#54#43#..
#54#.#...
#54#.....
#54#.....
#554#....
.#554#...
..#554###
...#55444
....#3333
.....####
"""
GOLD = {"5": "g4", "4": "g3", "3": "g2", "2": "g1"}

SLEIGH_BACK = """
.........####.........
.....####aaaa####.....
..###aaaabbbbbbbb###..
.#aaabbb######bbbbcc#.
#aabb###gggggg###bbcc#
#abb#gggddddddggg#bcc#
#abb#gdWddWWddWdg#bcc#
#abb#gddWdWWdWddg#bcc#
#abb#gdddWWWWdddg#bcc#
#abb#gdWWWWWWWWdg#bcc#
#abb#gdddWWWWdddg#bcc#
#abb#gddWdWWdWddg#bcc#
#abb#gdWddWWddWdg#bcc#
"""


def sleigh(back):
    c = Canvas(32, 32)
    # Runner along the ground, a curl at each end, and two gold struts up to the seat.
    c.grid(CURL, GOLD, 0)
    c.grid(CURL, {"5": "g3", "4": "g3", "3": "g2"}, 23, flip=True)
    for y, token in ((28, "M0"), (29, "g4"), (30, "g2"), (31, "M0")):
        c.fill(9, y, 22, y, token)
    for x in (10, 18):
        c.plank(x, 24, x + 3, 29, "g3", "g3", "g2")
    c.grid(SLEIGH_BACK, {**WOOL, "g": "g3", "d": "c1", "W": "m4"}, 5, 5 if back else 2)
    if back:
        c.fill(5, 18, 26, 18, "M0")
        c.fill(10, 18, 21, 18, "g2")
    else:
        c.fill(5, 15, 26, 15, "M0")
    seat = """
####################
#wwwwxwwwwwwxwwwwxx#
#wwxwwwxwwxwwwxwxxy#
#xwwxwxwxxwwxxwxyyy#
####################
#aabbbbbbbbbbbbbccc#
#abbbbbbbbbbbbbcccc#
#gggggggggggggggggg#
#bbccccccccccccccdd#
.#ccccccccccccccdd#.
..################..
"""
    c.grid(rows_of(seat)[4 if back else 0:], {**WOOL, **FLEECE, "g": "g3"}, 6, 19 if back else 15)
    return c


def sleigh_side():
    c = Canvas(16, 48)
    c.grid("""
.........####...
........#abbb##.
.......#abbbbcc#
.......#abbbbcc#
.#######agggbcc#
#wwwxww#agcgbcc#
#wwwwwx#agcgbcc#
""", {**WOOL, **FLEECE, "g": "g3"}, 0, 0)
    rows = ["#wwxwwx#agcgbcc#", "#wxwwxx#agcgbcc#", "#wwwxwy#agcgbcc#", "#wwxwxx#agcgbcc#"]
    c.grid([rows[(i * 3 + i // 4) % 4] for i in range(24)], {**WOOL, **FLEECE, "g": "g3"}, 0, 7)
    c.grid("""
#xyxxyy#agggbcc#
#########abbbcc#
#aaaabbb#abbbcc#
#abbbbbb####ccc#
#bbbbbbbbbbbccc#
#bggggggggggggd#
#bccccccccccccd#
################
.#543#....#543#.
.#543#....#543#.
.#543#....#543#.
.#543######543#.
.#543#3333#543#.
.#543######543#.
.#543#....#543#.
.#443#....#443#.
..###......###..
""", {**WOOL, **FLEECE, "g": "g3", **GOLD}, 0, 31)
    for x in (0, 10):
        c.grid("""
.####.
#5554#
#5##4#
#5443#
.#43#.
.#43#.
""", GOLD, x, 34)
    return c


CHAIR_LEGS = """
################
#56554444443332#
################
.#543#....#432#.
.#43#......#32#.
.####......####.
"""
CHAIR_FRONT = """
....########....
..##aabbbbbc##..
.#aawwwwbbbbcc#.
.#abwwwwxbbbbc#.
#aabwwwxxbbbbcc#
#abb#wwxbbc#bcc#
#abb#wwxbbc#bcc#
#abb#wxxbdc#bcc#
#abb#wwxbbc#bcc#
#abb#xwxbbc#bcc#
#bbb#x#x#cc#bcc#
.#bc#bbbbcc#cc#.
################
#aab#ZYYYYZ#aab#
#abb#YYXYYZ#abc#
#abb#YXXXYZ#bbc#
#bbc#YYXYZV#bbc#
#bbc########bbc#
#bbc#aabbbb#bcc#
#bbc#bbbbcc#bcc#
#bcc#bccccd#ccd#
#bcccccccccccdd#
"""
CHAIR_SIDE = """
........#####...
.......#aabbb##.
......#wwwwbbcc#
......#wwwxbbcc#
.....#awwwxbbcc#
.....#abwwxbbcc#
.....#abwxxbbcc#
.....#abwwxbbcc#
.....#abxwxbbcc#
.....#bbx#xbbcc#
......#bbbbbbcc#
.####.#bbbbbbcc#
#ZYYZ########cc#
#aaabbbbbbbb#cc#
#abbbbbbbbbc#cc#
#bb##########cc#
#ab#abbbbbbbbcc#
#ab#bbbbbbbbbcc#
#bb#bbbbbbbbccc#
#bb#bbbbbbbbccc#
#bc#bbbbbbbcccd#
#bcccccccccccdd#
"""
CHAIR_BACK = """
....########....
..##aabbbbbc##..
.#aawwwwwbbbcc#.
.#abwwwwxbbbbc#.
#aabwwwwxbbbbcc#
#abbwwwxxbbbbcc#
#abbwwwwxbbbbcc#
#abbwwwxxbbbbcc#
#abbwwwwxbbbbcc#
#abbxwxxybbbbcc#
#abbx#x#ybbbbcc#
#abbbbbbbbbbbcc#
#abbbbbbbbbbbcc#
#abbbbbbbbbbccc#
#bbbbbbbbbbbccc#
#bbbbbbbbbbcccd#
#bcccccccccccdd#
"""


def chair(rows):
    return picture(rows_of(rows) + rows_of(CHAIR_LEGS), {**OAK, **WOOL, **FLEECE, **FROST})


# ---- Rug --------------------------------------------------------------------------------
STAR = """
......W......
.W....W....W.
..WW.WWW.WW..
..WW..W..WW..
....W.W.W....
..W..WWW..W..
WWWWWWWWWWWWW
..W..WWW..W..
....W.W.W....
..WW..W..WW..
..WW.WWW.WW..
.W....W....W.
......W......
"""
FIR = """
...p...
..ppr..
...p...
..ppr..
.ppprr.
..ppr..
.ppprr.
pppprrr
...M...
"""


def rug(turned):
    w, h = (32, 48) if turned else (48, 32)
    c = Canvas(w, h)
    # A thick red wool rug with fringe on its short ends, bordered cream and pine green.
    fx, fy = (0, 3) if turned else (3, 0)
    x0, y0, x1, y1 = fx, fy, w - 1 - fx, h - 1 - fy
    for i in range(1, (w if turned else h) - 1):
        for d in range(3):
            token = ("m3", "m4", "m3")[d] if i % 3 else "m1"
            for e in (d, (h if turned else w) - 1 - d):
                c.dot(*((i, e) if turned else (e, i)), token)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = min(x - x0, y - y0, x1 - x, y1 - y)
            along = x if min(y - y0, y1 - y) == d else y
            lit = min(x - x0, y - y0) == d
            if d == 0:
                t = "M0"
            elif d in (1, 2):
                t = "c4" if lit and d == 1 else ("c3" if along % 4 else "c2")
            elif d in (3, 7):
                t = "m4" if along % 3 else "m3"
            elif d in (4, 5, 6):
                on = abs(d - 5) + abs((along + 1) % 6 - 3) <= 1
                t = "m4" if on else ("e3" if lit else "e2")
            else:
                t = "c3" if (x * 2 + y) % 5 == 0 else "c2"
            c.dot(x, y, t)
    cx, cy = w // 2, h // 2
    c.grid(STAR, {"W": "m4"}, cx - 6, cy - 6)
    return c


# ---- Frost shelf ------------------------------------------------------------------------
GLOBE = """
...####...
..#XXYY#..
.#XWYYYZ#.
.#XYpYYZ#.
.#YppqYZ#.
.#WWWWXX#.
..######..
.#344332#.
.########.
"""
JAR = """
.####.
#5443#
.####.
#XYYZ#
#XYZZ#
#YYZV#
#YZZV#
######
"""
MITTENS = """
..####.###.
.#wwwx#wx#.
.#####.###.
#abbc##bbc#
#abbbc#bcc#
#abbcc#bcc#
#bbbcc#ccd#
.####..###.
"""
PARCEL = """
...##.##...
..#w#w#x#..
.##########
#abb#wx#bc#
###########
#abb#wx#bc#
#bbb#wx#cc#
#bbc#xy#cd#
###########
"""
CONE = """
...##...
..#54#..
.#5434#.
#543432#
#454323#
.#4323#.
..####..
"""


def frost_shelf():
    c = Canvas(32, 48)
    c.fill(2, 6, 29, 46, "O1")
    for x in (10, 20):
        c.fill(x, 7, x, 45, "O0")
    c.fill(4, 7, 28, 8, "O0")
    for y in (18, 31):
        c.plank(3, y, 28, y + 4, "w6", "w5", "w3")
        c.fill(4, y + 5, 27, y + 5, "O0")
    c.plank(0, 6, 4, 47, "w6", "w5", "w3")
    c.plank(27, 6, 31, 47, "w5", "w4", "w2")
    c.plank(3, 43, 28, 47, "w5", "w4", "w2")
    # A bank of snow on the top board, thicker to the left, and its icicles.
    c.plank(0, 3, 31, 7, "w6", "w5", "w3")
    c.grid("""
....########..........#####.....
..##WWWWWWWX####..####WWXXX###..
.#WWWWWXWWWWXXXX##WWWWXXXXXYYY#.
#WWWWXXXXXXXXXXXXXXXXXXXYYYYYZZ#
#XX#XXX##XX#XXXXX##XXX#YYY##YYZ#
.##.#X#..##.##X##..#X#.#Y#..##Z#
.....#........#.....#...#.....#.
""", FROST, 0, 0)
    c.grid(".XY..Z...XY.Y....XY..Z..", FROST, 4, 23)
    c.grid(".X.......X.......X......", FROST, 4, 24)
    c.grid("..XY.Y...XY..Z....XY.Z..", FROST, 4, 36)
    c.grid("..X......X........X.....", FROST, 4, 37)
    c.grid(GLOBE, {**FROST, **PINE, **OAK}, 5, 10)
    c.grid(JAR, {**FROST, **GOLD}, 19, 11)
    c.grid(MITTENS, {**WOOL, **FLEECE}, 15, 24)
    c.grid(CONE, {"5": "H4", "4": "H3", "3": "H2", "2": "H1"}, 5, 25)
    c.grid(PARCEL, {"a": "e5", "b": "e4", "c": "e3", "d": "e2", "w": "c4", "x": "c3", "y": "c2"},
           5, 35)
    c.grid(JAR, {**GOLD, "X": "c5", "Y": "c4", "Z": "c3", "V": "c2"}, 19, 36)
    return c


# ---- Market fireplace -------------------------------------------------------------------
SUN = """
.....6.....
..6..5..5..
...6#5#5...
...#665#...
.66#6554#44
...#554#...
...5#4#4...
..5..4..4..
.....4.....
"""
TAPER = """
.i.
fij
.j.
wwx
wxx
wxx
wxy
"""
TILE = ("XYYZ", "YVVZ", "YVVZ", "YZZV")
KETTLE = """
.....vv.....
.....v......
...##v###...
..#..v...#..
.##########.
#6655554443#
.##########.
.#65554443#.
.#65454432#.
.#55444332#.
..#444332#..
...######...
"""
LOGS = """
..##...##....##...
.#54###544###43##.
#5443#54443#54432#
##################
"""
FIRE = """
...f..........f...
...f..........gf..
..fg..........gf..
..gg.........fgg..
..ghf........ghf..
.fhhg...f....ghhf.
.ghhg..fgf..fghhg.
.ghhhffghgf.ghhhg.
.hhhhghhhhgfhhhhg.
.hhhhhhhhhhhhhhhh.
"""


def fireplace(lit):
    c = Canvas(32, 48)
    # The breast: whitewash with frost blue tiles in two columns and a brass sun between.
    c.plank(3, 3, 28, 18, "w6", "w5", "w3")
    c.fill(4, 4, 4, 16, "w6")
    for y in (5, 9, 13):
        for x in (5, 23):
            c.grid(TILE, FROST, x, y - 0)
    c.grid(SUN, {"6": "g4", "5": "g3", "4": "g2"}, 10, 6)
    # An oak cornice with a brass line, wider than the breast.
    c.plank(1, 0, 30, 4, "H6", "H4", "H2")
    c.fill(2, 3, 29, 3, "g3")
    # Pale dressed pillars with red panels, the dark hearth and its brass arch.
    c.fill(1, 20, 30, 42, "M0")
    c.fill(8, 22, 23, 41, "K0")
    for x, tokens in ((1, ("w6", "w5", "w4", "w3")), (25, ("w5", "w5", "w4", "w2"))):
        c.fill(x, 21, x + 5, 41, "M0")
        for i, t in enumerate(tokens):
            c.fill(x + 1 + i, 22, x + 1 + i, 40, t)
        c.fill(x + 1, 40, x + 4, 40, "w3")
        c.fill(x + 1, 36, x + 4, 36, "M0")
        c.fill(x + 1, 27, x + 4, 27, "M0")
        c.fill(x + 1, 28, x + 4, 35, "c2")
        c.fill(x + 1, 28, x + 1, 35, "c3")
        c.fill(x + 4, 28, x + 4, 35, "c1")
        c.fill(x + 2, 31, x + 3, 32, "g3")
    for x in range(8, 24):
        d = min(x - 8, 23 - x)
        top = {0: 27, 1: 25, 2: 24}.get(d, 23)
        c.fill(x, 22, x, top, "g3" if x < 16 else "g2")
        c.dot(x, top + 1, "M0")
    c.fill(8, 28, 8, 41, "g3")
    c.fill(23, 28, 23, 41, "g1")
    c.fill(9, 29, 9, 41, "M0")
    c.fill(22, 29, 22, 41, "M0")
    copper = {"6": "a4", "5": "a3", "4": "a2", "3": "a1", "2": "a0", "v": "v2"}
    if lit:
        c.fill(10, 28, 21, 40, "B1")
        c.fill(10, 34, 21, 40, "B2")
    c.grid(LOGS, {"5": "H4", "4": "H3", "3": "H2", "2": "H1"}, 7, 38)
    if lit:
        c.grid(FIRE, {"f": "W3", "g": "W5", "h": "y2"}, 7, 30)
    for y in range(28, 42):
        for x, t in ((7, "M0"), (8, "g3"), (23, "g1"), (24, "M0")):
            c.dot(x, y, t)
    c.grid(KETTLE, copper, 10, 23)
    # The mantel: heavy oak, garland and tapers on it.
    c.plank(0, 16, 31, 21, "H6", "H4", "H2")
    c.fill(1, 18, 30, 18, "H5")
    c.grid("""
#pqpqoqpqqrqpq####pqqrqpqoqqrrs#
#qprqqpqrqoqrqpqqpqoqrqqrqpqqrs#
.#q#rqsqrsrqqoqrrqrqrsqrsqr#rs#.
.#r#.####.#rsrqrsrsr#.####.#s#..
..#........########.........#...
""", {**PINE, "o": "c4"}, 0, 19)
    for x in (2, 27):
        flame = {"i": "y2", "f": "W4", "j": "W4"} if lit else None
        t = rows_of(TAPER)
        c.fill(x, 12, x + 2, 16, "M0")
        c.dot(x + 1, 12, "m4")
        c.fill(x + 1, 13, x + 1, 16, "m4")
        if flame:
            c.grid(t[:3], flame, x, 9)
        else:
            c.dot(x + 1, 11, "M1")
    # The hearth stone, worn pale at the front.
    c.plank(0, 42, 31, 47, "o5", "o4", "o2")
    for x in (10, 21):
        c.fill(x, 43, x, 46, "o1")
    return c


# ---- Wall pieces ------------------------------------------------------------------------
WREATH = """
.....######.....
...##pqpqqr##...
..#pqpprqqpqr#..
.#pqoqqrqrqoqr#.
.#qppr####qqrr#.
#pqqr#....#rqqr#
#qpr#......#qrs#
#pqq#......#rqr#
#qor#......#qos#
#pqqr#....#rqrs#
.#qprr####rqrs#.
.#rq##qrrq##rs#.
..##ab#ab#bc##..
..#abbb#b#bbcc#.
..#bbc##c##bcc#.
...##bc##bc###..
...#abc##bcc#...
...#bc#..#bc#...
...###....###...
"""


def swag(x, w, top, sag):
    """The line of a hanging rope: its y at column x."""
    t = 2 * x / (w - 1) - 1
    return top + sag * (1 - t * t)


def garland():
    c = Canvas(32, 32)
    # Needles laid along the hanging line in short strokes that lean outwards from the middle.
    for x in range(2, 30):
        y = round(swag(x, 32, 5, 9))
        thick = 3 if 5 < x < 26 else 2
        for d in range(-2, thick + 1):
            step = 0 if d <= -2 else 1 if d < 0 else 2 if d < 2 else 3
            lean = 1 if x < 16 else -1
            if d in (-2, thick) and (x + lean * d) % 3 == 0:
                continue
            c.dot(x, y + d, "e" + str(5 - step + (1 if (x * lean + d) % 4 == 0 and step else 0)))
    for x in (1, 26):
        c.grid("""
.pqqr
pqqrr
.qprs
pqrq.
.qqrs
pqrs.
.qrrs
.rqs.
..rs.
..s..
""", PINE, x, 6)
    c.outline()
    bow = """
.##..##.
#ab##bc#
#abbbcc#
.#ba#c#.
.#bc#c#.
#ab##bc#
#b#..#c#
.#....#.
"""
    c.grid(bow, WOOL, 0, 2)
    c.grid(bow, WOOL, 24, 2)
    for x, dy in ((9, 0), (10, 1), (21, 0), (22, -1)):
        c.dot(x, round(swag(x, 32, 5, 9)) + dy, "c4" if dy <= 0 else "c3")
    c.grid("""
..##..
.#54#.
#5443#
#4532#
.#43#.
..##..
""", {"5": "H5", "4": "H4", "3": "H3", "2": "H2"}, 13, 13)
    return c


LANTERN = """
...##...
..#54#..
.######.
#iklllm#
#kllllm#
#kljjlm#
#kljjlm#
#kllllm#
#kllmmn#
.######.
..#43#..
...5....
"""
LANTERN_COLOURS = (
    ({"i": "F7", "k": "c4", "l": "c3", "m": "c2", "n": "c1", "j": "c3"},
     {"i": "w6", "k": "F7", "l": "F6", "m": "F5", "n": "F4", "j": "y2"}),
    ({"i": "g4", "k": "g3", "l": "g2", "m": "g1", "n": "g0", "j": "g2"},
     {"i": "w6", "k": "y2", "l": "W5", "m": "W4", "n": "W3", "j": "w6"}),
    ({"i": "Q2", "k": "b3", "l": "b2", "m": "b1", "n": "b1", "j": "b2"},
     {"i": "w6", "k": "Q3", "l": "b4", "m": "b3", "n": "b2", "j": "y2"}),
)


def lantern_string(lit):
    c = Canvas(32, 32)
    for x in range(1, 31):
        y = round(swag(x, 32, 3, 6))
        c.dot(x, y, "t4" if x % 3 else "t5")
        c.dot(x, y + 1, "M0")
        c.dot(x, y - 1, "M0")
    hook = """
.#.
#4#
#3#
.#.
"""
    c.grid(hook, GOLD, 0, 1)
    c.grid(hook, GOLD, 29, 1)
    for i, (x, y) in enumerate(((2, 6), (12, 9), (22, 6))):
        c.grid(LANTERN, {**GOLD, **LANTERN_COLOURS[i][lit]}, x, y)
    return c


def pictures():
    yield "gourd-lamp-0", gourd(False)
    yield "gourd-lamp-0-lit", gourd(True)
    yield "snow-lamp-0", snow_lamp(False)
    yield "snow-lamp-0-lit", snow_lamp(True)
    yield "frost-glass-candle-0", frost_candle(False)
    yield "frost-glass-candle-0-lit", frost_candle(True)
    yield "hay-bale-seat-0", picture(BALE, {**STRAW, "b": "M2", "c": "M1"}, h=16)
    yield "harvest-bench-0", harvest_front()
    yield "harvest-bench-1", harvest_side()
    yield "harvest-bench-2", harvest_back()
    yield "sleigh-bench-0", sleigh(False)
    yield "sleigh-bench-1", sleigh_side()
    yield "sleigh-bench-2", sleigh(True)
    yield "fireside-chair-0", chair(CHAIR_FRONT)
    yield "fireside-chair-1", chair(CHAIR_SIDE)
    yield "fireside-chair-2", chair(CHAIR_BACK)
    yield "warm-rug-0", rug(False)
    yield "warm-rug-1", rug(True)
    yield "frost-shelf-0", frost_shelf()
    yield "market-fireplace-0", fireplace(False)
    yield "market-fireplace-0-lit", fireplace(True)
    yield "winter-wreath-0", picture(WREATH, {**PINE, **WOOL, "o": "c4"}, y=3)
    yield "pine-garland-0", garland()
    yield "lantern-string-0", lantern_string(False)
    yield "lantern-string-0-lit", lantern_string(True)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, canvas in pictures():
        path = os.path.join(OUT, name + ".png")
        if os.path.exists(path):
            print(name, "exists, left alone (the PNG is the source)")
            continue
        px.write_indexed(canvas.a, path)
        print(name, canvas.a.shape[1], canvas.a.shape[0])


if __name__ == "__main__":
    main()
