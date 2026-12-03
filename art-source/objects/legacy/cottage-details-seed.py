# Cottage details seed (note 119 step 12.15 and 12.20): the water butt, the woodpile, the
# three chimney smoke puffs, the lit window overlay, and the mailbox redrawn with a bright
# flag (19 by 22, was 15 by 22: the flag has room on the right; it reads the 15 wide
# originals, so `git checkout` them before a rerun). Run once:
#   python3 objects/legacy/cottage-details-seed.py
# from art-source/. The PNGs are the source from then on and are not rewritten from here.
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "tools"))
import numpy as np  # noqa: E402
import px  # noqa: E402

LETTER = {"n": "linen", "H": "siding", "K": "stone", "X": "water", "B": "bark", "M": "timber",
          "c": "cloth", "y": "bloom", "v": "silver", "A": "paint"}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = {}

    def put(self, x, y, r, s):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[(x, y)] = (r, s)

    def get(self, x, y):
        return self.p.get((x, y))

    def outline(self, ramps="HKB"):
        edge = []
        for (x, y), (r, s) in self.p.items():
            if r not in ramps:
                continue
            if any(self.get(x + dx, y + dy) is None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge.append((x, y, r))
        for x, y, r in edge:
            self.put(x, y, r, 0)

    def save(self, name):
        a = np.zeros((self.h, self.w), np.uint8)
        for (x, y), (r, s) in self.p.items():
            a[y, x] = px.INDEX_OF[(LETTER[r], s)]
        px.write_indexed(a, os.path.join(ROOT, name + ".png"))


def water_butt():
    """A coopered oak barrel under a downpipe, standing against the wall (15 by 19)."""
    c = Canvas(15, 19)
    for y in range(8, 19):
        x0, x1 = (2, 12) if y in (8, 18) else (1, 13)
        for x in range(x0, x1 + 1):
            dx = (x - 7) / 6.5
            s = 5 if dx < -0.55 else 4 if dx < -0.1 else 3 if dx < 0.4 else 2 if dx < 0.75 else 1
            if x in (4, 7, 10):
                s = max(s - 1, 1)
            c.put(x, y, "H", s)
    for y0 in (10, 16):
        for x in range(1, 14):
            dx = (x - 7) / 6.5
            top = 4 if dx < -0.3 else 3 if dx < 0.5 else 2
            c.put(x, y0, "K", top)
            c.put(x, y0 + 1, "K", max(top - 2, 1))
    # The open top: a lit lip, then water dark at the back rim.
    for y in range(4, 11):
        for x in range(0, 15):
            d = ((x - 7) / 6.9) ** 2 + ((y - 7.5) / 2.9) ** 2
            if d <= 1.0:
                inner = ((x - 7) / 5.4) ** 2 + ((y - 7.7) / 1.9) ** 2
                if inner <= 1.0:
                    c.put(x, y, "X", 1 if y <= 6 else 2)
                else:
                    c.put(x, y, "H", 5 if x < 8 else 4)
    for x, y in ((9, 8), (10, 8), (5, 9)):
        c.put(x, y, "X", 4)
    c.put(10, 8, "X", 5)
    c.outline("H")
    # The downpipe: three wide, a bracket band, dropping into the water.
    for y in range(0, 9):
        c.put(2, y, "K", 0)
        c.put(3, y, "K", 4)
        c.put(4, y, "K", 2)
        c.put(5, y, "K", 0)
    for x in range(2, 6):
        c.put(x, 3, "K", 1)
    c.put(3, 8, "K", 3)
    c.put(4, 8, "K", 1)
    c.save("water-butt")


def woodpile():
    """Split logs stacked end on: a dark gap fill, pale faces with a ring, bark rims."""
    c = Canvas(18, 12)
    d = 6
    logs = [(0, 6), (6, 6), (12, 6), (3, 1), (9, 1)]
    # upper logs sit in the valleys, one row down into the lower pair
    logs = [(0, 6), (6, 6), (12, 6), (3, 1 + 0), (9, 1)]
    ys = {6: 6, 1: 1}
    cells = {}
    for lx, ly in logs:
        for y in range(d):
            for x in range(d):
                r2 = ((x - 2.5) ** 2 + (y - 2.5) ** 2)
                if r2 > 8.4:
                    continue
                gx, gy = lx + x, ly + y
                cells[(gx, gy)] = (x, y, r2)
    # the upper pair draw at y 1 to 6 but sit over the lower pair's top rows
    rows = {}
    for (x, y) in cells:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        for x in range(min(xs), max(xs) + 1):
            c.put(x, y, "B", 0)
    for (gx, gy), (x, y, r2) in cells.items():
        if r2 > 5.2:
            c.put(gx, gy, "B", 3 if x + y < 5 else 2)
        elif r2 > 2.6:
            c.put(gx, gy, "H", 4 if x + y < 5 else 3)
        else:
            c.put(gx, gy, "H", 6 if (x, y) in ((2, 2), (3, 2)) else 5)
    # a split crack on each face and a heart pixel
    for lx, ly in logs:
        c.put(lx + 2, ly + 2, "H", 2)
        c.put(lx + 3, ly + 3, "H", 3)
    c.save("woodpile")


def smoke():
    """Three soft puffs, a pale `linen` core in a cool `silver` grey rim, no outline."""
    for name, w, h in (("smoke-a", 6, 5), ("smoke-b", 8, 7), ("smoke-c", 11, 9)):
        c = Canvas(w, h)
        cx, cy = (w - 1) / 2, (h - 1) / 2 + 0.2
        for y in range(h):
            for x in range(w):
                d = ((x - cx) / (w / 2)) ** 2 + ((y - cy) / (h / 2)) ** 2
                if d <= 0.8:
                    core = d < 0.4 and x <= cx + 1
                    if core:
                        c.put(x, y, "n", 3)
                    else:
                        c.put(x, y, "v", 4 if d < 0.62 else 3)
        c.save(name)


def lit_window():
    """The glow of one window's two panes (8 by 4), put over the cottage's glass."""
    c = Canvas(8, 4)
    for y in range(4):
        for x in range(8):
            if x == 3:
                continue
            edge = y in (0, 3) or x in (0, 7)
            c.put(x, y, "y", 1 if edge else 2)
    c.put(1, 1, "y", 2)
    c.save("cottage-lit")


def mailbox():
    """The mailbox 19 by 22: the old box and post moved right by 2, a bright `cloth` flag."""
    for name, up in (("mailbox", False), ("mailbox-flag", True)):
        old = px.read_indexed(os.path.join(ROOT, name + ".png"))
        if old.shape[1] == 19:
            continue  # already redrawn
        a = np.zeros((22, 19), np.uint8)
        # drop the old paint flag (A ramp) and shift the rest right by 2
        flag = {px.INDEX_OF[("paint", s)] for s in range(6)}
        for y in range(22):
            for x in range(old.shape[1]):
                if old[y, x] and old[y, x] not in flag:
                    a[y, x + 2] = old[y, x]
        t = px.INDEX_OF
        if up:
            # the arm goes up past the box (iron), a bright flag plate to the right of it
            for y in range(0, 3):
                a[y, 15] = t[("stone", 2)]
            plate = [
                ("c5", "c4", "c3"),
                ("c4", "c5", "c3"),
                ("c4", "c4", "c3"),
                ("c3", "c3", "c2"),
                ("c3", "c2", None),
            ]
            for y, row in enumerate(plate):
                for k, tok in enumerate(row):
                    if tok:
                        a[y, 16 + k] = t[("cloth", int(tok[1]))]
        else:
            plate = [("c4", "c3"), ("c5", "c3"), ("c4", "c3"), ("c3", "c2")]
            for y, row in enumerate(plate):
                for k, tok in enumerate(row):
                    a[5 + y, 15 + k] = t[("cloth", int(tok[1]))]
        px.write_indexed(a, os.path.join(ROOT, name + ".png"))


if __name__ == "__main__":
    water_butt()
    woodpile()
    smoke()
    lit_window()
    mailbox()
