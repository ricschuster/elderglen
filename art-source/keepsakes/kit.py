"""Shared helpers for the hall keepsake pictures: a character key on the shared palette, a
canvas of parts that outline themselves, and the file names."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402


def _ramp(chars, ramp, top):
    """`chars` lightest first, mapped to steps `top`, top - 1 and so on of `ramp`."""
    return {c: (ramp, top - i) for i, c in enumerate(chars)}


KEY = {
    "O": ("timber", 0),                      # the warm dark outline
    **_ramp("Aabcd", "amber", 4),            # honey wood
    **_ramp("Eefgh", "hair", 5),             # dark wood
    **_ramp("54321", "cloth", 5),            # red cloth
    **_ramp("YyuU", "gold", 4),              # gold, straw, brass
    **_ramp("WwvV", "cream", 4),             # cream, pale wood
    **_ramp("BnmMN", "azure", 4),            # blue
    **_ramp("SstT", "sage", 4),              # glaucous green
    **_ramp("@%&=-", "crop", 5),             # leaf green
    **_ramp("KkjJ", "stone", 4),             # stone
    **_ramp("LliIx", "silver", 5),           # iron
    **_ramp("QqozZ", "wool", 5),             # grey wool
    **_ramp("PpFD", "linen", 4),             # white cloth
    **_ramp("HX+*", "thatch", 6),            # straw, sacking
    **_ramp("^>)<(", "water", 7),            # water (outdoor pieces)
    **_ramp("?!:", "root", 4),               # plum
    "6": ("grass", 5), "7": ("grass", 4), "8": ("grass", 3), "9": ("grass", 2),
    "r": ("fruit", 4), "R": ("fruit", 3), "%": ("crop", 4), "$": ("fruit", 2),
}
IDX = {c: px.INDEX_OF[v] for c, v in KEY.items()}
CHARS = {}
for _c, _i in IDX.items():
    CHARS.setdefault(_i, _c)
OUT = IDX["O"]


def canvas(w, h):
    return np.zeros((h, w), np.uint8)


def layer(a, rows, x, y):
    """Draw `rows` with its top left at (x, y); '.' and ' ' are skipped, '_' clears."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in ". ":
                continue
            yy, xx = y + dy, x + dx
            if 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1]:
                a[yy, xx] = 0 if ch == "_" else IDX[ch]
    return a


def outline(a):
    """The dark outline on every clear pixel that touches a filled one (4 neighbours)."""
    f = a > 0
    near = np.zeros_like(f)
    near[1:] |= f[:-1]
    near[:-1] |= f[1:]
    near[:, 1:] |= f[:, :-1]
    near[:, :-1] |= f[:, 1:]
    b = a.copy()
    b[near & ~f] = OUT
    return b


def over(a, b):
    a[b > 0] = b[b > 0]
    return a


def part(a, rows, x, y):
    """A part with its own outline, laid over what is there."""
    b = layer(canvas(a.shape[1], a.shape[0]), rows, x, y)
    return over(a, outline(b))


def dot(a, ch, *pts):
    for x, y in pts:
        a[y, x] = IDX[ch] if ch != "." else 0
    return a


def rect(a, ch, x0, y0, x1, y1):
    """Inclusive rectangle."""
    a[y0:y1 + 1, x0:x1 + 1] = IDX[ch] if ch != "." else 0
    return a


def mirror(a):
    return a[:, ::-1].copy()
