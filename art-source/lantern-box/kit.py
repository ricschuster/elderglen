"""Shared helpers for the lantern box pictures (note 157): a character key on the shared
palette, a canvas of parts, and the file names. The helpers follow `keepsakes/kit.py`."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, "play")
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

KEY = {
    "O": ("timber", 0),  # the furniture outline
    "#": ("void", 0),    # the shadow colour of the play
    "f": ("timber", 1),  # the far leg, a thinner shadow
    # cabinet wood, darkest first
    "q": ("siding", 1), "w": ("siding", 2), "e": ("siding", 3), "r": ("siding", 4),
    "t": ("siding", 5), "T": ("siding", 6),
    # dwarf brass
    "u": ("thatch", 2), "i": ("thatch", 4), "o": ("thatch", 5), "p": ("thatch", 6),
    # iron and dwarf stone
    "I": ("silver", 1), "J": ("silver", 2), "K": ("silver", 3), "L": ("silver", 4),
    "m": ("stone", 1), "n": ("stone", 2), "b": ("stone", 3),
    # the river
    "V": ("water", 2), "W": ("water", 3), "X": ("water", 5), "Y": ("water", 6),
    # red knob
    "1": ("fruit", 1), "2": ("fruit", 2), "3": ("fruit", 3), "4": ("fruit", 4),
    # the flame's light, warm to white
    "Z": ("amber", 1), "z": ("amber", 2), "a": ("amber", 3), "A": ("amber", 4),
    "y": ("gold", 3), "g": ("gold", 4), "F": ("cream", 4),
}
IDX = {c: px.INDEX_OF[v] for c, v in KEY.items()}


def canvas(w, h):
    return np.zeros((h, w), np.uint8)


def layer(a, rows, x=0, y=0):
    """Draw `rows` with its top left at (x, y); '.' is skipped, '_' clears."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            yy, xx = y + dy, x + dx
            if ch != "." and 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1]:
                a[yy, xx] = 0 if ch == "_" else IDX[ch]
    return a


def grid(w, h, rows, x=0, y=0):
    return layer(canvas(w, h), rows, x, y)


def rect(a, ch, x0, y0, x1, y1):
    """Inclusive rectangle."""
    a[y0:y1 + 1, x0:x1 + 1] = 0 if ch == "." else IDX[ch]
    return a


def dot(a, ch, *pts):
    for x, y in pts:
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
            a[y, x] = 0 if ch == "." else IDX[ch]
    return a


def outline(a, ch="O"):
    """The outline colour on every clear pixel that touches a filled one (4 neighbours)."""
    f = a > 0
    near = np.zeros_like(f)
    near[1:] |= f[:-1]
    near[:-1] |= f[1:]
    near[:, 1:] |= f[:, :-1]
    near[:, :-1] |= f[:, 1:]
    b = a.copy()
    b[near & ~f] = IDX[ch]
    return b


def over(a, b):
    a[b > 0] = b[b > 0]
    return a


def path(name):
    """Where the picture `name` lives: the play pieces in `play/`."""
    cabinet = name.startswith(("lantern-box", "icon-"))
    return os.path.join(HERE if cabinet else PLAY, name + ".png")


def write(name, a):
    px.write_indexed(a, path(name))


def read(name):
    return px.read_indexed(path(name))
