"""Shared helpers for the Runaway Cart pictures (note 171): a character key on the shared
palette, the canvas, the anchor and the file names. Follows `lantern-box/kit.py`."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, "play")
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

# Every goat and cart picture: the same frame, the cart's bottom centre on the rail.
W, H = 64, 56
AX, AY = 32, 52

KEY = {
    "O": ("wool", 0),  # the game goat's outline
    "e": ("hair", 0), "E": ("hair", 1),  # eye, mouth, hooves
    # the white coat, light to shade
    "W": ("cream", 4), "w": ("limewash", 4), "s": ("limewash", 3), "S": ("limewash", 2),
    "D": ("limewash", 1),
    # horn
    "H": ("cream", 3), "h": ("cream", 2), "j": ("cream", 1),
    # nose, ear, cheek
    "p": ("blossom", 1), "P": ("blossom", 0), "q": ("blossom", 2),
    # cart timber
    "0": ("timber", 0), "1": ("thatch", 1), "2": ("timber", 1), "3": ("thatch", 2),
    "4": ("timber", 2), "5": ("timber", 3),
    # dull iron
    "I": ("silver", 0), "J": ("silver", 1), "K": ("silver", 2), "L": ("silver", 3),
    # carrot, leaf, pie, hay
    "a": ("amber", 2), "A": ("siding", 4), "B": ("siding", 5), "l": ("leaf", 3), "G": ("leaf", 2),
    "t": ("thatch", 3), "r": ("fruit", 2), "R": ("fruit", 3), "T": ("thatch", 5), "Y": ("thatch", 6),
}
IDX = {c: px.INDEX_OF[v] for c, v in KEY.items()}


def canvas(w=W, h=H):
    return np.zeros((h, w), np.uint8)


def layer(a, rows, x=0, y=0):
    """Draw `rows` with its top left at (x, y); '.' is skipped, '_' clears."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            yy, xx = y + dy, x + dx
            if ch != "." and 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1]:
                a[yy, xx] = 0 if ch == "_" else IDX[ch]
    return a


def dot(a, ch, *pts):
    for x, y in pts:
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
            a[y, x] = 0 if ch in "._" else IDX[ch]
    return a


def spans(a, ch, y, rows):
    """Fill one (x0, x1) inclusive run per row, from row y down."""
    for k, (x0, x1) in enumerate(rows):
        a[y + k, x0:x1 + 1] = IDX[ch]
    return a


def outline(a, ch="O"):
    """The outline colour on every clear pixel that touches a filled one (4 neighbours)."""
    f = np.pad(a > 0, 1)
    near = f[:-2, 1:-1] | f[2:, 1:-1] | f[1:-1, :-2] | f[1:-1, 2:]
    b = a.copy()
    b[near & (a == 0)] = IDX[ch]
    return b


def over(a, b, dx=0, dy=0):
    for y, x in zip(*np.nonzero(b)):
        if 0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1]:
            a[y + dy, x + dx] = b[y, x]
    return a


def path(name):
    return os.path.join(PLAY, name + ".png")


def write(name, a):
    px.write_indexed(a, path(name))


def read(name):
    return px.read_indexed(path(name))
