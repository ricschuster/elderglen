"""Seed (draft) pictures of the goat and its mine cart.

    python3 art-source/runaway-cart/seed.py [--force]

After the hand pass (`hand.py`) the PNGs are the source: the script refuses to overwrite a
picture unless given `--force`.
"""
import os
import sys

import numpy as np

from kit import IDX, canvas, dot, layer, outline, over, path, spans, write

PICS = {}

# ---------------------------------------------------------------- the goat's head, no outline
HEAD = [  # profile, 22 wide; the neck leaves below columns 7 to 13
    "........WWWWWWW.......",
    ".......WWWWWWWWWW.....",
    ".......WWWWWWWWWWWW...",
    ".......WWWWWWWWWWWWWW.",
    ".......wWWWWWWWWWWWqpp",
    ".......wWWWWWWWWWWWpPp",
    ".......wWWWWWWWWWWWWp.",
    ".......swWWWWWWWWWwww.",
    ".......sswWWWWWwwwww..",
]
HORN = [  # rows -6 to 1 of the head; the darker steps are the ridges
    "....HHHH......",
    "..HHHhHHHh....",
    ".HHh...hHHH...",
    ".Hh.....hHHh..",
    ".........hHHh.",
    ".........hHHh.",
    "..........hh..",
]
FAR = ["..hhhh...", ".hhjhhh..", ".h...hjh.", "......hhh", ".......jh", ".......hh"]
EARS = {  # top left, rows
    "calm": (0, 2, ["..ww....", "pppwwWW.", ".pppwww.", "...sss.."]),
    "stir": (0, 1, ["ww......", "ppww.WW.", ".pppwww.", "...sss.."]),
    "back": (-1, 1, ["wwwww....", ".ppppwWW.", "...sssww."]),
    "up": (0, -3, ["w.......", "wpw.....", "wppw....", ".wppww..", "..wppww.", "...wwwWW", ".....wW."]),
    "flat": (-2, 3, ["...wwww...", "pppppwwWW.", ".sssssss.."]),
}
EYES = {
    "calm": (13, 1, ["sss", ".ee", ".ee"]),
    "glad": (12, 2, [".ee.", "e..e"]),
    "shut": (12, 1, ["e..", ".ee", "e.."]),
    "wide": (12, 0, [".OOO.", "OWWWO", "OWeWO", "OWWWO", ".OOO."]),
    "cross": (12, 1, ["ee..", ".eee", "..ee"]),
}
MOUTHS = {
    "calm": (14, 6, ["e.....", ".eeee."]),
    "grin": (13, 6, ["e.....", "eeeeee", ".ePPe."]),
    "open": (15, 7, ["eeee", "ePPe", ".ee."]),
    "flat": (15, 7, ["eeee"]),
    "down": (14, 7, [".eeee", "e...."]),
}
BEARDS = {
    "calm": (12, 9, ["wWWWw", "wWWws", ".wWw.", ".wWs.", "..w..", "..s.."]),
    "stir": (12, 9, ["wWWWw", "wWWws", "wWw..", "wWs..", "ws...", ".s..."]),
    "blown": (6, 9, ["...wWWWWWw", "..wWWWWws.", ".wWwwss...", "wws......."]),
    "blown2": (6, 9, ["...wWWWWWw", ".wWWWWWws.", "wwsswss...", "s........."]),
    "up": (13, 8, [".......w.", "wWW...wWw", "wWWWWWWw.", ".swWWWw..", "...sss..."]),
    "tuck": (13, 9, ["wWWww", ".wWws", "..ws."]),
}


def beard(a, x, y, kind):
    bx, by, rows = BEARDS[kind]
    return over(a, outline(layer(canvas(), rows, x + bx, y + by)))


def features(a, x, y, ear, eye, mouth):
    """Horns, eye, mouth and ear, over a head that is already part of the body's outline."""
    over(a, outline(layer(canvas(), HORN, x - 1, y - 6), "E"))
    for dx, dy, rows in (EYES[eye], MOUTHS[mouth]):
        layer(a, rows, x + dx, y + dy)
    dx, dy, rows = EARS[ear]
    return over(a, outline(layer(canvas(), rows, x + dx, y + dy)))


def finish(b, x, y, ear="calm", eye="calm", mouth="calm", hair="calm", legs=None, under=None):
    """Body layer `b` with its head at (x, y), one outline round both."""
    a = canvas()
    if under is not None:
        over(a, under)
    over(a, outline(layer(canvas(), FAR, x + 4, y - 5), "E"))
    if legs:
        over(a, outline(legs[0]))
    blown = hair.startswith("blown")
    if not blown:
        beard(a, x, y, hair)
    layer(b, HEAD, x, y)
    over(a, outline(b))
    if legs:
        over(a, outline(legs[1]))
    if blown:
        beard(a, x, y, hair)
    return features(a, x, y, ear, eye, mouth)


def shade(b, floor=None):
    """Shade W by the distance down to the lower edge of the form, light from above."""
    a = b.copy()
    h = a.shape[0] if floor is None else floor
    for y, x in zip(*np.nonzero(b == IDX["W"])):
        d = u = 0
        while y + d < h and b[y + d, x]:
            d += 1
        while y - u >= 0 and b[y - u, x]:
            u += 1
        if d + u < 9:  # a limb or an ear, too thin for the full run of steps
            a[y, x] = IDX["w" if d <= 1 else "W"]
        else:
            a[y, x] = IDX["S" if d <= 1 else "s" if d <= 3 else "w" if d <= 5 else "W"]
    return a


def tail(a, x, y, k=0):
    return layer(a, (["w..", "Ww.", "WWw", ".WW"], [".w.", "WW.", "WWw", ".WW"])[k], x, y)


def haunch(a, x, y):
    """The curve of the thigh, as on the game's goat."""
    return dot(a, "s", (x, y), (x + 1, y + 1), (x + 2, y + 2), (x + 2, y + 3), (x + 2, y + 4),
               (x + 1, y + 5))


TOP = [(22, 31), (20, 35), (19, 38), (18, 39), (18, 40), (18, 40), (18, 40), (18, 40), (19, 39),
       (19, 39), (20, 38), (22, 36)]


def neck(b, nx, ny, y1, x0, x1):
    """From under the head at (nx, ny) down to row y1, where it is x0 to x1 wide."""
    top = ny + 6
    for k in range(top, y1 + 1):
        t = (k - top) / max(1, y1 - top)
        b[k, round((nx + 7) * (1 - t) + x0 * t):round((nx + 12) * (1 - t) + x1 * t) + 1] = IDX["W"]


def in_cart(dx=0, dy=0, hx=0, hy=0, legs=None, tl=0, squash=0, **kw):
    """The goat from the cart's rim up; its body runs on down behind the cart's front."""
    b = canvas()
    y = 26 + dy
    spans(b, "W", y, [(x0 + dx - squash, x1 + dx + squash) for x0, x1 in TOP])
    nx, ny = 29 + hx, 15 + hy
    neck(b, nx, ny, y + 3, 30 + dx, 39 + dx)
    b = shade(b, 36 + min(0, dy + 2))
    haunch(b, 23 + dx, y + 2)
    tail(b, 17 + dx - squash, y - 3, tl)
    if legs:
        legs = [layer(canvas(), rows, lx, ly) for rows, lx, ly in legs]
    return finish(b, nx, ny, legs=legs, **kw)


TUCK = ["WWWWw..", "WWWWWWw", ".swwWWw", "...wWw.", "..eEe.."]
REACH = ["WWWw...", "WWWWWw.", ".swWWWw", "...swWE", "....wEe"]


def standing(hx=0, hy=5, tl=0, hd=None, low=False, **kw):
    far = canvas()
    for x in (25, 34):
        layer(far, ["ssss"] * 6 + ["sSs."] * 4 + ["eee."], x, 41)
    far = outline(far)
    b = canvas()
    spans(b, "W", 31, TOP[:8] + [(18, 39), (18, 39), (19, 39), (19, 38), (20, 36)])
    nx, ny = 29 + hx, 15 + hy
    if low:
        for k in range(12):  # the neck reaching down and forward
            b[32 + k, 33 + k // 2:39 + k] = IDX["W"]
    elif hd is None:
        neck(b, nx, ny, 34, 30, 39)
    else:
        neck(b, 29, 20, 34, 30, 39)
    b = shade(b)
    haunch(b, 23, 34)
    tail(b, 17, 28, tl)
    for x in (19, 35):
        layer(b, ["WWWw", "WWWw", "WWw.", "WWw.", "WWw.", "WWw.", "WWw.", "WWs.", "WWs.", "eEe."],
              x, 42)
    if hd is not None:
        return over(over(far, outline(b)), hd)
    return finish(b, nx, ny, under=far, **kw)


FACE = [
    "....WWWWWWW....", "...WWWWWWWWW...", "..WWWWWWWWWWW..", "..wssWWWWWssw..", "..WeeWWWWWeeW..",
    "..WeeWWWWWeeW..", "..wWWWWWWWWWw..", "...wWWWWWWWw...", "...wWWWWWWWw...", "....WWpppWW....",
    "....WWPpPWW....", "....wWWeWWw....", ".....eeWee.....", ".....wWWWw.....", "......WWw......",
    "......wWs......", ".......w.......",
]


def front_head(x, y, blink=False):
    a = canvas()
    h = ["HH...........HH", "HHH.........HHH", ".HHh.......hHH.", "..HHh.....hHH..", "...HHh...hHH...",
         "....hH...Hh...."]
    over(a, outline(layer(canvas(), h, x, y - 5), "E"))
    e = canvas()
    layer(e, ["wwww.........wwww", "ppppw.......wpppp", ".ppww.......wwpp."], x - 1, y + 1 - blink)
    over(a, outline(e))
    over(a, outline(layer(canvas(), FACE, x, y)))
    if blink:
        dot(a, "W", *[(x + i, y + 4) for i in (3, 4, 10, 11)])
    return a


def tumble(k):
    """Rolls forward a quarter turn at a time; the last one sits, unhurt and offended."""
    if k == 3:
        b = canvas()
        spans(b, "W", 33, [(33, 41), (31, 42), (29, 43), (27, 43), (26, 43), (25, 43), (24, 43),
                           (23, 42), (22, 42), (21, 42), (20, 41), (20, 41), (19, 40), (19, 39),
                           (19, 38), (19, 36), (20, 35), (21, 34)])
        neck(b, 29, 24, 36, 29, 42)
        b = shade(b)
        layer(b, ["WWw"] * 8 + ["WWs", "eEe"], 39, 42)
        layer(b, ["WWWWw", "WWWWwEe", "ssssseE"], 29, 49)
        layer(b, ["WW.", ".WW"], 16, 47)
        return finish(b, 29, 24, ear="flat", eye="cross", mouth="down")
    a = canvas()
    for x, r in ((23, ["ssS", "ssS", ".ss", ".sS", ".eE"]), (37, ["ssS.", ".ssS", ".ssS", "..ee"])):
        layer(a, r, x, 38)
    a = outline(a)
    b = canvas()
    spans(b, "W", 26, [(22, 34), (20, 38), (19, 40), (18, 41), (18, 41), (18, 41), (18, 41),
                       (18, 41), (19, 40), (19, 40), (20, 39), (22, 37)])
    spans(b, "W", 23, [(34, 40), (33, 41), (33, 42), (32, 42), (32, 42)])
    tail(b, 17, 23, 1)
    layer(b, [".WWWW", "WWWW.", "WWW..", "WW...", "Ee..."], 16, 35)
    layer(b, ["WWWW..", ".WWWW.", "..WWWW", "...WWW", "....Ee"], 38, 34)
    a = finish(b, 28, 16, ear="up" if k == 0 else "flat", eye=("wide", "shut", "wide")[k],
               mouth="open", hair="up", under=a)
    a = np.rot90(a[4:48, 10:54], -(k + 1))
    white = [IDX[c] for c in "WwsS"]
    body = np.where(np.isin(a, white), IDX["W"], 0).astype(np.uint8)
    lit = shade(body)
    a = np.where(body > 0, lit, a).astype(np.uint8)
    ys, xs = np.nonzero(a)
    out = canvas()
    return over(out, a[ys.min():ys.max() + 1, xs.min():xs.max() + 1],
                32 - (xs.max() - xs.min() + 1) // 2, 52 - (ys.max() - ys.min() + 1))


PICS["goat-ride-0"] = in_cart()
PICS["goat-ride-1"] = in_cart(ear="stir", hair="stir", tl=1)
PICS["goat-crouch"] = in_cart(dy=2, hx=1, hy=4, ear="back")
PICS["goat-rise"] = in_cart(dy=-3, hy=-4, ear="back", hair="tuck", legs=((TUCK, 40, 25), (TUCK, 37, 26)))
PICS["goat-top"] = in_cart(dy=-5, hx=1, hy=-4, eye="glad", ear="stir", tl=1,
                           legs=((REACH, 40, 24), (REACH, 37, 26)))
PICS["goat-fall"] = in_cart(dy=-6, hy=-6, ear="up", eye="wide", mouth="open", hair="up", tl=1,
                            legs=((REACH, 40, 24), (REACH, 37, 26)))
PICS["goat-land-smooth"] = in_cart(hy=-1, ear="up", eye="glad", mouth="grin", tl=1)
PICS["goat-land-hard"] = in_cart(dy=4, hx=1, hy=8, squash=1, ear="flat", eye="shut", mouth="flat",
                                 hair="tuck")
PICS["goat-eat-0"] = in_cart(eye="glad", ear="calm", mouth="flat")
PICS["goat-eat-1"] = in_cart(hy=1, eye="glad", ear="stir", mouth="calm", hair="stir")
PICS["goat-eat-pie-0"] = PICS["goat-eat-0"].copy()
PICS["goat-eat-pie-1"] = PICS["goat-eat-1"].copy()
for n, dy in (("0", 0), ("1", 1)):
    a = PICS["goat-eat-" + n]
    layer(a, (["OOO..OO", "BBAOOlG", "ABBAllO", "OOAOOGl"], ["....OO", "..OOlG", "..AllO", "..OOGl"])[dy],
          44, 20 + dy)
    layer(PICS["goat-eat-pie-" + n],
          (["..OOOO.", ".OYTYTO", "OTYTTTO", "OtPrtO.".replace("r", "P"), ".OOOO.."],
           [".......", "..OOO..", ".OYTO..", ".OtPO..", "..OO..."])[dy], 44, 19 + dy)
PICS["goat-fast-0"] = in_cart(dx=1, hx=4, hy=3, ear="back", hair="blown")
PICS["goat-fast-1"] = in_cart(dx=1, hx=4, hy=3, ear="back", hair="blown2", tl=1)
for k in range(4):
    PICS[f"goat-tumble-{k}"] = tumble(k)
PICS["goat-look-0"] = standing(hd=front_head(33, 20))
PICS["goat-look-1"] = standing(hd=front_head(33, 20, True), tl=1)
PICS["goat-hay-0"] = standing(hx=8, hy=25, low=True, ear="calm", mouth="flat", hair="tuck")
PICS["goat-hay-1"] = standing(eye="glad", mouth="flat")
PICS["goat-hay-2"] = standing(hy=6, eye="glad", mouth="calm", ear="stir", hair="stir", tl=1)
layer(PICS["goat-hay-1"], [".Y..T...", "..TY.Y.T", "TYTYTYT.", "tTYtT.YT", ".T.tTY..", "..t..T.t"], 44, 24)
layer(PICS["goat-hay-2"], ["....T.", "TYTYt.", "..tT.Y"], 45, 27)


# ---------------------------------------------------------------- the cart
def front(flip=False):
    a = canvas()
    for k in range(11):  # four planks and the taper
        x0 = 17 + (k * 4 + 5) // 11
        ch = "4321"[(0, 1, 2)[k % 3]] if k % 3 != 2 else "1"
        a[36 + k, x0:63 - x0 + 1] = IDX[ch]
    for s in (23, 39):  # iron straps
        for y in range(36, 47):
            layer(a, ["KJ"], s, y)
        for y in (37, 43):
            dot(a, "L", (s, y))
    a[33, 16:48], a[34, 16:48], a[35, 16:48] = IDX["L"], IDX["K"], IDX["J"]
    a[45:47, 20:44] = IDX["2"]
    a[46, 20:44] = IDX["0"]
    return outline(a, "0") if not flip else a


def back():
    a = canvas()
    a[30, 18:46], a[31, 17:47], a[32, 16:48], a[33:36, 17:47] = IDX["K"], IDX["J"], IDX["0"], IDX["0"]
    a[32, 19:45] = IDX["1"]
    return outline(a, "I")


def wheel(k):
    """Iron tyre and four spokes, turned an eighth of its quarter each frame, clear between."""
    a = canvas(11, 11)
    yy, xx = np.mgrid[0:11, 0:11] - 5
    r = np.hypot(xx, yy)
    a[r < 5.6] = IDX["I"]
    a[(r < 4.7)] = IDX["J"]
    a[(r < 4.7) & (xx + yy < -3)] = IDX["L"]
    a[(r < 4.7) & (xx + yy >= -3) & (xx + yy < 2)] = IDX["K"]
    a[r < 3.7] = IDX["I"]
    for q in range(4):
        t = np.pi / 2 * (q + k / 4)
        for s in (1, 2, 3):
            a[5 + round(s * np.sin(t)), 5 + round(s * np.cos(t))] = IDX["4"]
    a[5, 5] = IDX["L"]
    return a


def crash():
    a = canvas()
    for k in range(13):
        x0 = 21 - (k * 4 + 5) // 13
        a[36 + k, x0:63 - x0 + 1] = IDX["4" if k % 3 == 0 else "1" if k % 3 == 2 else "3"]
    for s in (23, 39):
        for y in range(36, 49):
            layer(a, ["KJ"], s, y)
        dot(a, "L", (s, 38), (s, 45))
    a[49, 16:48], a[50, 16:48], a[51, 16:48] = IDX["L"], IDX["K"], IDX["J"]
    a = outline(a, "0")
    a[52:] = 0
    over(a, wheel(1), 19, 27)
    over(a, wheel(2), 47, 41)
    return a


PICS["cart-front"], PICS["cart-back"], PICS["cart-crash"] = front(), back(), crash()
for k in range(4):
    PICS[f"wheel-{k}"] = wheel(k)

if __name__ == "__main__":
    for name, a in PICS.items():
        if os.path.exists(path(name)) and "--force" not in sys.argv:
            print("kept", name)
            continue
        write(name, a)
