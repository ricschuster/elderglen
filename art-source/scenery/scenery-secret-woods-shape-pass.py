"""The hand shape pass over the Secret Woods pictures (note 147, package A3b), judged crop by crop.
It has run; the PNGs are the source now, so it refuses to run again.
"""
import numpy as np
from scenery_lib import HERE, I, os, px

FROZEN = True
if FROZEN:
    raise SystemExit("frozen: the PNGs in art-source/scenery/ are the source")

WOOD, MOSS = ("bark", "paint", "silver"), ("leaf", "moss")
ALL = ("", "-fall", "-winter")


def edit(name, do):
    for end in ALL:
        path = os.path.join(HERE, name + end + ".png")
        pic = px.read_indexed(path).copy()
        do(pic, end)
        px.write_indexed(pic, path)


def ramp(pic, x, y):
    return px.RAMP_OF[pic[y, x]] if pic[y, x] else ""


def tone(pic, x, y, rows):
    """Steps by hand, on whichever wood ramp the picture has there; `_` leaves a pixel."""
    for j, r in enumerate(rows.split()):
        for i, ch in enumerate(r):
            if ch != "_" and ramp(pic, x + i, y + j) in WOOD:
                pic[y + j, x + i] = I[(ramp(pic, x + i, y + j), int(ch))]


def unmoss(pic, x0, x1, y0, y1):
    """Bark again where a scrap of moss had an odd shape: the grain of the column above runs on."""
    for x in range(x0, x1):
        last = 0
        for y in range(y0, y1):
            if ramp(pic, x, y) in WOOD and px.STEP_OF[pic[y, x]]:
                last = pic[y, x]
            elif ramp(pic, x, y) in MOSS and last:
                pic[y, x] = last


def crumbs(pic, least=9):
    """Bare twigs that hang in the air come off."""
    seen = np.zeros(pic.shape, bool)
    for y, x in zip(*np.nonzero(pic)):
        if seen[y, x]:
            continue
        todo, part = [(y, x)], []
        seen[y, x] = True
        while todo:
            j, i = todo.pop()
            part.append((j, i))
            for b in range(max(0, j - 1), min(pic.shape[0], j + 2)):
                for a in range(max(0, i - 1), min(pic.shape[1], i + 2)):
                    if pic[b, a] and not seen[b, a]:
                        seen[b, a] = True
                        todo.append((b, a))
        if len(part) < least and all(j < pic.shape[0] - 12 for j, _ in part):
            for j, i in part:
                pic[j, i] = 0


# The oldest oak: the burr is a healed ring, not an eye.
def oak(pic, end):
    tone(pic, 69, 110, "_55555__ 5522255_ 5255525_ 5254525_ 5255224_ _522244_ __44422_")
    if end == "-winter":
        crumbs(pic)


# The hollow elder: the comb of thin splinters on the right becomes a broken slope.
TOPS = {78: 22, 79: 21, 80: 24, 81: 27, 82: 26, 83: 30, 84: 33, 85: 32, 86: 35, 87: 38, 88: 36, 89: 40, 90: 41, 91: 39, 92: 42, 93: 43}


def broken(pic, end):
    for x, top in TOPS.items():
        for y in range(top):
            if ramp(pic, x, y) in WOOD:
                pic[y, x] = 0
        for y in range(top, top + 10):
            if ramp(pic, x, y) in WOOD:
                pic[y, x] = I[(ramp(pic, x, y), 0)]
                break
    if end == "-winter":
        crumbs(pic, 60)                                   # the second bough went with the splinters


edit("elder-spreading", oak)
edit("elder-hollow", broken)
edit("elder-silver", lambda pic, end: crumbs(pic) if end == "-winter" else None)
edit("root-arch", lambda pic, end: unmoss(pic, 63, 84, 47, 64))
