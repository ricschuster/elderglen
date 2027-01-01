"""clothes_base: the waist-length shirt and the whole trousers every piece of note 170 is drawn on.

Five bodies (the -f ones) have a base shirt that runs on into a skirt, and trousers that are missing
behind it. base(body, "shirt") ends at the waist on every body, and base(body, "trousers") is whole
from waist to boots. Both are 64 by 108 sheets: 4 walk frames across, down, right and up below.
cells(sheet) walks the twelve cells. The sheets in people/walk/ are only read, never written.
"""
import functools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
CLOTH = [I[("cloth", s)] for s in range(6)]
WOOL = [I[("wool", s)] for s in range(6)]
BODIES = [f"{race}-{sex}" for race in ("human", "dwarf", "halfling", "elf", "wizard") for sex in "mf"]


@functools.lru_cache(None)
def read(body, layer):
    return px.read_indexed(os.path.join(HERE, "walk", body, f"{layer}.png"))


def sheet(body, layer):
    return read(body, layer).copy()


def cell(a, view, frame):
    return a[view * 36:view * 36 + 36, frame * 16:frame * 16 + 16]


def cells(a):
    for view in range(3):
        for frame in range(4):
            yield view, frame, cell(a, view, frame)


def skirted(body):
    return body.endswith("-f")


def skin(body, view, frame):
    """Where skin shows today, under every layer of clothes."""
    body_c, *over = [cell(sheet(body, k), view, frame) for k in ("body", "boots", "trousers", "shirt")]
    return (body_c != 0) & ~np.any([c != 0 for c in over], axis=0)


def band(body, view, frame):
    """The waistband of the base trousers: (row, first column, last column)."""
    c = cell(sheet(body, "trousers"), view, frame)
    y = int(np.nonzero(c.any(1))[0][0])
    on = c[y] != 0
    if view == 1:
        on |= skin(body, view, frame)[y] & (np.arange(16) > np.nonzero(on)[0][0])  # a hand in front of it
    xs = np.nonzero(on)[0]
    return y, int(xs[0]), int(xs[-1])


def hands(body, view, frame):
    """Skin below the waist today: cloth there is cut away, so the hands stay in front."""
    out = skin(body, view, frame)
    out[:band(body, view, frame)[0]] = False
    return out


def split(body, view, frame):
    """One cell of the base shirt as (waist-length shirt, skirt). The skirt is empty on most bodies."""
    c = cell(sheet(body, "shirt"), view, frame)
    top, skirt = c.copy(), np.zeros_like(c)
    if skirted(body):
        y = band(body, view, frame)[0]
        skirt[y + 1:] = c[y + 1:]
        for half in (slice(0, 8), slice(8, 16)):
            sleeve = np.zeros(16, bool)
            sleeve[half] = c[y, half] != 0  # beside the waistband only the sleeves are left
            r = y
            while sleeve.any() and not (c[r, sleeve] == CLOTH[1]).any():  # down to the cuff
                r += 1
                skirt[r, sleeve] = 0
        top[skirt != 0] = 0
    return top, skirt


def base(body, layer):
    """A fresh copy to draw on: see whole()."""
    return whole(body, layer).copy()


@functools.lru_cache(None)
def whole(body, layer):
    """The base shirt ending at the waist, or the trousers whole from waist to boots."""
    a = sheet(body, layer)
    if not skirted(body):
        return a
    if layer == "shirt":
        for view, frame, c in cells(a):
            c[:] = split(body, view, frame)[0]
        return a
    legs = sheet(body[:-1] + "m", "trousers")  # the same legs and boots, seen without a skirt
    for view, frame, c in cells(a):
        m = cell(legs, view, frame)
        y, x0, x1 = band(body, view, frame)
        my, mx0, mx1 = band(body[:-1] + "m", view, frame)
        hid = hands(body[:-1] + "m", view, frame)
        for r in range(y + 1, 36):
            row = m[r].copy()
            if r <= my:
                row[:] = 0
                row[mx0:mx1 + 1] = WOOL[3]
            on = np.nonzero(row)[0]
            if not len(on):
                continue
            for x in range(on[0], on[-1]):  # put back what the other body's hands cover
                if not row[x] and hid[r, x]:
                    row[x] = WOOL[3]
            if r > my and row[on[0]] != WOOL[0] and hid[r, on[0] - 1]:
                row[on[0] - 1] = WOOL[0]
            if r > my and row[on[-1]] != WOOL[0] and hid[r, on[-1] + 1]:
                row[on[-1] + 1] = WOOL[0]
            if view == 1 and r <= my + 2 and row[on[-1]] != WOOL[0]:
                row[on[-1] + 1:mx1 + 1] = WOOL[3]  # and its belly
            on = np.nonzero(row)[0]
            lo, hi = max(x0 - (r - y), on[0]), min(x1 + (r - y), on[-1])
            if r <= my or lo > on[0] or hi < on[-1] or row[on[-1]] == WOOL[3]:  # narrower hips
                row[:lo] = row[hi + 1:] = 0
                row[[lo, lo + 1, hi - 1, hi]] = WOOL[0], WOOL[4], WOOL[2], WOOL[0]
            c[r] = row
        c[hands(body, view, frame)] = 0
    return a
