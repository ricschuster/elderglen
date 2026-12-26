"""Hearthwell's gardens and lit windows (note 147, W2), drawn on the shared palette.

- Fences, hedges and garden walls are the approved ones (fence-sq, hedgerow, drystone-wall),
  copied so that a `scenery` marker can name them; every season's sibling goes with them.
- Garden beds are planks round soil with the approved crop and flower pictures in rows, other
  plants each season, and stubs under snow in winter.
- `<building>-lit.png` in art-source/objects is the glass of a building picture, lit: only `glass`
  pixels change, so nothing standing in a window is painted over.
- `inn-fall.png`: the inn's turf is on the `turf` ramp, which stays green in fall; its neighbours'
  is on `leaf`. The fall sibling puts it on `leaf`, a little mottled as theirs are.

Run once: python3 art-source/scenery/scenery-village-seed.py. The PNGs are the source.
"""
import os
import shutil

import numpy as np

from scenery_lib import I, c, h2, new, noise, over, px

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SEASONS = ("spring", "summer", "fall", "winter")


def read(rel):
    return px.read_indexed(os.path.join(SRC, rel))


def save(idx, rel):
    px.write_indexed(idx, os.path.join(SRC, rel))


def copies():
    for new_name, old in {
        "garden-fence-left": "fence-sq-left", "garden-fence-mid": "fence-sq-mid",
        "garden-fence-right": "fence-sq-right", "garden-fence-post": "fence-sq-post",
        "garden-hedge-a": "hedgerow", "garden-hedge-b": "hedgerow-v2",
        "garden-hedge-left": "hedgerow-end-l", "garden-hedge-right": "hedgerow-end-r",
        "garden-wall-a": "drystone-wall", "garden-wall-b": "drystone-wall-v2",
        "garden-wall-left": "drystone-wall-end-l", "garden-wall-right": "drystone-wall-end-r",
    }.items():
        for s in ("", *(f"-{s}" for s in SEASONS)):
            path = os.path.join(SRC, "objects", f"{old}{s}.png")
            if os.path.exists(path):
                shutil.copy(path, os.path.join(SRC, "scenery", f"{new_name}{s}.png"))


def bed(w, h, salt, winter):
    """A raised bed `w` by `h`: a plank rim, the near plank 5 px high, and raked soil."""
    a = new(w, h)
    a[:, :] = c("soil", 2)
    for y in range(h):
        for x in range(w):
            n = h2(x, y, salt)
            if y % 8 == 6 and n < 0.8:
                a[y, x] = c("soil", 1)
            elif y % 8 == 2 and n < 0.4:
                a[y, x] = c("soil", 3)
            if winter and h2(x // 3, y // 2, salt + 1) < 0.9:
                a[y, x] = c("cream", 4 if n < 0.75 else 3)
    a[0:2, :] = c("timber", 3)
    a[2, :] = c("timber", 0)
    a[:, 0] = a[:, -1] = c("timber", 0)
    a[:, 1] = c("timber", 3)
    a[:, -2] = c("timber", 1)
    a[-6, :] = c("timber", 0)
    a[-5, :] = c("timber", 4)
    a[-4:-1, :] = c("timber", 2)
    a[-1, :] = c("timber", 0)
    for x in range(w):
        if h2(x, 3, salt) < 0.3:
            a[-3, x] = c("timber", 1)
    for x in (0, 1, w - 2, w - 1):
        a[-7:, x] = c("timber", 0 if x in (0, w - 1) else 3)
    if winter:
        a[0:2, 1:-1] = c("cream", 4)
        a[-5, 1:-1] = c("cream", 4)
    a[0, 0] = a[0, -1] = 0
    return a


def planted(rows, w, h, tall, salt, winter):
    """The bed with rows of crop pictures, the foot of row `n` at its third of the soil."""
    out = new(w, h + tall)
    over(out, bed(w, h, salt, winter), 0, tall)
    n = len(rows)
    for r, names in enumerate(rows):
        foot = tall + 4 + round((h - 10) * (r + 1) / n)
        step = (w - 6) / len(names)
        for k, name in enumerate(names):
            if not name:
                continue
            p = read(f"crops/{name}.png")
            if winter:
                p = snowed(p, salt + k)
            ys, _ = np.nonzero(p)
            x = round(3 + step * (k + 0.5)) - p.shape[1] // 2
            over(out, p[:ys.max() + 1], x, foot - ys.max() - 1)
    return out


def snowed(p, salt):
    """A plant left standing: its leaves brown, snow on the top edge."""
    out = p.copy()
    for y, x in zip(*np.nonzero(p)):
        ramp, step = px.RAMP_OF[p[y, x]], px.STEP_OF[p[y, x]]
        out[y, x] = c("bark", min(3, step))
        if y == 0 or not p[y - 1, x]:
            out[y, x] = c("cream", 4)
    return out


BEDS = {
    # The gardener's and the retired pair's vegetables.
    "veg-bed-a": ((48, 30), 10, {
        "spring": [["parsnip-g3"] * 4, ["cauliflower-ripe"] * 3],
        "summer": [["tomato-ripe"] * 4, ["red-cabbage-ripe"] * 3],
        "fall": [["artichoke-ripe"] * 4, ["pumpkin-ripe"] * 3],
        "winter": [["kale-g2", "", "kale-g2", ""], ["", "kale-g2", ""]]}),
    "veg-bed-b": ((48, 30), 18, {
        "spring": [["green-bean-g3"] * 4, ["kale-ripe"] * 3],
        "summer": [["green-bean-ripe"] * 4, ["radish-ripe"] * 4],
        "fall": [["corn-ripe"] * 4, ["beet-ripe"] * 4],
        "winter": [["", "kale-g2", "", "kale-g2"], ["kale-g2", "", ""]]}),
    "flower-bed-a": ((32, 16), 14, {
        "spring": [["tulip-ripe"] * 3],
        "summer": [["poppy-ripe", "cornflower-ripe", "poppy-ripe"]],
        "fall": [["dahlia-ripe", "zinnia-ripe", "dahlia-ripe"]],
        "winter": [["", "zinnia-g3", ""]]}),
    "flower-bed-b": ((48, 16), 16, {
        "spring": [["cornflower-ripe", "tulip-ripe", "cornflower-ripe", "tulip-ripe"]],
        "summer": [["sunflower-ripe", "zinnia-ripe", "sunflower-ripe", "zinnia-ripe"]],
        "fall": [["zinnia-ripe", "dahlia-ripe", "sunflower-ripe", "zinnia-ripe"]],
        "winter": [["zinnia-g3", "", "", "zinnia-g3"]]}),
    # The healer's herbs.
    "herb-bed": ((48, 16), 10, {
        "spring": [["garlic-g3", "kale-g3", "tulip-g3", "garlic-g3"]],
        "summer": [["cornflower-ripe", "garlic-ripe", "kale-g3", "cornflower-ripe"]],
        "fall": [["garlic-ripe", "kale-ripe", "ember-berry-ripe", "garlic-g3"]],
        "winter": [["kale-g2", "", "kale-g2", ""]]}),
}


def beds():
    for salt, (name, ((w, h), tall, by)) in enumerate(BEDS.items()):
        for s in SEASONS:
            pic = planted(by[s], w, h, tall, 40 + salt * 7, s == "winter")
            save(pic, f"scenery/{name}{'' if s == 'summer' else '-' + s}.png")


def tub():
    """The flower tub in fall and winter: ember colours, then bare twigs under snow."""
    base = read("scenery/flower-tub.png")
    fall, winter = base.copy(), base.copy()
    for y, x in zip(*np.nonzero(base)):
        ramp, step = px.RAMP_OF[base[y, x]], px.STEP_OF[base[y, x]]
        if ramp in ("siding", "post", "timber", "bark", "stone", "glass"):
            continue
        if ramp != "crop":
            fall[y, x] = c("amber" if h2(x, y, 9) < 0.6 else "bloom", max(2, step))
        winter[y, x] = c("needle", min(3, step))
        if y == 0 or not base[y - 1, x] or h2(x // 2, y // 2, 5) < 0.3:
            winter[y, x] = c("cream", 4)
    save(fall, "scenery/flower-tub-fall.png")
    save(winter, "scenery/flower-tub-winter.png")


HOUSES = ("inn", "hatter", "store", "smithy", "sawmill", "healer", "library", "outpost",
          "burrow-young", "burrow-retired", "burrow-gardener", "long-table-restored",
          # The outlying homes (W2b); the forge has a fire and no glass.
          "farmstead", "hermit-tower", "fisher-hut", "beach-elf-house")


def windows():
    """Each building's glass, lit from inside: warm, brightest low in the middle of the pane."""
    glass = [i for (r, _), i in I.items() if r == "glass"]
    for n in HOUSES:
        a = read(f"objects/{n}.png")
        on = np.isin(a, glass)
        out = new(a.shape[1], a.shape[0])
        for y, x in zip(*np.nonzero(on)):
            up = int(on[max(0, y - 5):y, x].sum())
            step = px.STEP_OF[a[y, x]]
            # The pane's own light streaks stay as a paler touch.
            out[y, x] = c("bloom", 2) if up < 2 or step >= 5 else c("bloom", 1)
            if up >= 5 and h2(x // 2, y // 2, 3) < 0.35:
                out[y, x] = c("bloom", 2)
        save(out, f"objects/{n}-lit.png")


def inn_fall():
    a = read("objects/inn.png")
    out = a.copy()
    H, W = a.shape
    n = noise(W, H, 9, 71) * 0.6 + noise(W, H, 4, 72) * 0.4
    for y, x in zip(*np.nonzero(a)):
        if px.RAMP_OF[a[y, x]] != "turf" or y > 100:
            continue
        s = px.STEP_OF[a[y, x]]
        if s == 3:
            s = 4 if n[y, x] > 0.6 else 2 if n[y, x] < 0.4 else 3
        elif s == 2 and n[y, x] > 0.62:
            s = 3
        elif s == 1:
            s = 2 if n[y, x] > 0.45 else 0
        out[y, x] = c("leaf", s)
    save(out, "objects/inn-fall.png")


if __name__ == "__main__":
    copies()
    beds()
    tub()
    windows()
    inn_fall()
