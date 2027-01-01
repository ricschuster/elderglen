"""Helpers for the track and the things on it: `kit.py` with more colours, its own folder
(`things/`), and how the strips (rail, spoke, arm) are laid along a line."""
import os

import numpy as np

import kit
from kit import IDX, canvas, dot, layer, outline, over, px  # noqa: F401

THINGS = os.path.join(kit.HERE, "things")
MORE = {
    "N": ("silver", 4), "M": ("silver", 5),  # the rail's light
    "U": ("gold", 0), "u": ("gold", 1), "g": ("gold", 2), "y": ("gold", 3), "z": ("gold", 4),
    "X": ("cloth", 1), "x": ("cloth", 3), "v": ("cloth", 4),  # signal red
    "C": ("emerald", 0), "c": ("emerald", 1), "o": ("leaf", 4),
    "6": ("water", 1), "7": ("water", 2), "8": ("water", 3), "9": ("water", 4),
    "b": ("water", 5), "d": ("water", 6), "f": ("water", 7),
    "m": ("thatch", 0), "F": ("siding", 6), "n": ("siding", 7), "k": ("timber", 4),
    "i": ("shingle", 6), "Q": ("limewash", 0), "V": ("thatch", 4),
}
IDX.update({c: px.INDEX_OF[v] for c, v in MORE.items()})


def path(name):
    return os.path.join(THINGS, name + ".png")


def write(name, a):
    os.makedirs(THINGS, exist_ok=True)
    px.write_indexed(a, path(name))


def read(name):
    return px.read_indexed(path(name))


def rows(text):
    """A picture from its rows, no outline."""
    w = max(len(r) for r in text)
    return layer(canvas(w, len(text)), text)


def strip(a, s, x0, y0, x1, y1, top=0):
    """Lay strip `s` from (x0, y0) to (x1, y1), its row `top` on the line. One strip column per
    pixel column, never rotated; steeper than 45 degrees it is laid by rows, turned once."""
    steep = abs(y1 - y0) > abs(x1 - x0)
    if steep:
        x0, y0, x1, y1 = y0, x0, y1, x1
    if x0 > x1:
        x0, y0, x1, y1 = x1, y1, x0, y0
    for n, x in enumerate(range(round(x0), round(x1) + 1)):
        y = int(np.floor(y0 + (y1 - y0) * (x - x0) / max(1e-9, x1 - x0) + 0.5)) - top
        for k in range(s.shape[0]):
            v = s[k, n % s.shape[1]]
            yy, xx = (x, y + k) if steep else (y + k, x)
            if v and 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1]:
                a[yy, xx] = v
    return a
