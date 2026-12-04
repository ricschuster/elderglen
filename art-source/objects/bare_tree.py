"""bare_tree: the bold bare winter tree (note 120 snow redo ruling 7, package 35).

Shared by oak-winter-seed.py and birch-winter-seed.py. A few limbs fork upward into fewer,
clearly readable branches (no lacy twig haze): each branch walks from its start in half
pixel steps, bending a little, forks after a set length into two (now and then three)
children turned towards the sky, and the last branches run on until they leave the leafy
tree's crown outline, so the bare tree keeps the leafy tree's size. Width tapers from the
limb (two or three pixels) to one pixel tips.

Bark is the `paint` ramp (in `home-winter` a warm pink brown, paint 2 to 5), lit on the
left: a three pixel limb paint 4, 3, 2 from left to right, two pixels paint 4 and 2, a one
pixel branch paint 2. Snow lines the top of every branch and limb that is not near vertical:
lawn 7 (white) on the bark and, over limbs and flat runs, a lawn 0 cap (soft blue) above it, so the white does not
vanish on the snow ground (package 15: lawn 7 alone vanished).

Gust split: the mass map is the outer one pixel branches (the last level) and their snow;
the wood layer is the rest, so nothing doubles.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

P = px.NAMES.index("paint 0")
B = px.NAMES.index("bark 0")
S = px.NAMES.index("lawn 0")
L = px.NAMES.index("leaf 0")
UP = -90.0
CAP = 0  # the snow cap step on the lawn ramp


def bark_to_paint(idx):
    """The drawn bark ramp moved onto the paint ramp, step for step (B6 to paint 5)."""
    out = idx.copy()
    for i in range(7):
        out[idx == B + i] = P + min(i, 5)
    return out


class Bare:
    def __init__(self, pic, crown, keep, seed, last_width=1):
        """pic: the picture to draw on (the kept wood); crown: the leafy crown mask the
        branches fill; keep: pixels never drawn over (the kept trunk and limbs)."""
        self.pic = pic
        self.H, self.W = pic.shape
        self.rng = np.random.default_rng(seed)
        grown = crown.copy()
        grown[1:, :] |= crown[:-1, :]
        grown[:-1, :] |= crown[1:, :]
        grown[:, 1:] |= crown[:, :-1]
        grown[:, :-1] |= crown[:, 1:]
        self.crown = grown
        self.keep = keep.copy()
        self.level = np.full(pic.shape, -1, int)  # branch level of a drawn pixel
        self.width = np.zeros(pic.shape, int)
        self.slope = np.zeros(pic.shape)  # angle off vertical, degrees
        self.last = 99
        self.last_width = last_width

    def inside(self, p):
        x, y = int(round(p[0])), int(round(p[1]))
        return 0 <= x < self.W and 0 <= y < self.H and self.crown[y, x]

    def put(self, x, y, step, level, width, slope):
        if not (0 <= x < self.W and 0 <= y < self.H) or self.keep[y, x]:
            return
        if self.pic[y, x] and self.width[y, x] > width:
            return  # a thicker branch wins
        if self.pic[y, x] and self.width[y, x] == width and self.pic[y, x] - P < step:
            return  # same width: the lighter step wins (the lit side)
        self.pic[y, x] = P + step
        self.level[y, x] = level
        self.width[y, x] = width
        self.slope[y, x] = slope

    def stamp(self, p, a, width, level):
        d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
        slope = abs(np.degrees(np.arctan2(abs(d[0]), abs(d[1]))))  # 0 vertical, 90 flat
        x, y = int(round(p[0])), int(round(p[1]))
        if width == 1:
            self.put(x, y, 2, level, 1, slope)
            return
        steps = [4, 2] if width == 2 else [4, 3, 2]
        if slope < 50:  # upright: across in x, lit on the left
            x0 = int(np.floor(p[0] - (width - 1) / 2 + 0.5))
            for i, s in enumerate(steps):
                self.put(x0 + i, y, s, level, width, slope)
        else:  # lying: across in y, lit on top
            y0 = int(np.floor(p[1] - (width - 1) / 2 + 0.5))
            for i, s in enumerate(steps):
                self.put(x, y0 + i, s, level, width, slope)

    def room(self, p, a):
        """How far a straight run from p at angle a stays inside the crown."""
        d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
        n = 0
        while n < 200 and self.inside(np.array(p, float) + 0.5 * (n + 1) * d):
            n += 1
        return n / 2

    def walk(self, p, a, length, width, level, bend=3.0, sag=0.0):
        p = np.array(p, float)
        a0 = a
        for _ in range(int(length * 2)):
            # sag turns the heading downward, clockwise on the right, anticlockwise on the left
            a += self.rng.uniform(-bend, bend) + (sag if np.cos(np.radians(a0)) >= 0 else -sag)
            a = a0 + float(np.clip(a - a0, -16, 16))
            q = p + 0.5 * np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
            if not self.inside(q):
                return p, a, False
            p = q
            self.stamp(p, a, width, level)
        return p, a, True

    def branch(self, p, a, width, level, length, last, spread=(18, 34), lift=0.25,
               three=0.2, droop=0.0, shrink=0.72):
        """Grow a branch and its forks. Levels below `last` fork after `length`; the
        last level runs on to the crown outline (at most 3 times `length`)."""
        self.last = last
        final = level >= last
        w = self.last_width if final else width
        room = self.room(p, a)
        if level > 0 and room < 3:
            return  # no stars of stubs at the crown edge
        # Fork a share of the way to the crown edge, so forks spread out along the run.
        run = min(room, length * 2.5) if final else min(length, room * self.rng.uniform(0.4, 0.55))
        end, a, ok = self.walk(p, a, run, w, level, bend=2.0 if final else 3.0,
                               sag=droop if final else 0.0)
        if final or not ok:
            return
        n = 3 if self.rng.random() < three else 2
        if n == 2:
            s = self.rng.uniform(*spread)
            off = self.rng.uniform(-0.35, 0.35) * s
            kids = [a - s + off, a + s + off]
        else:
            s = self.rng.uniform(*spread) * 1.2
            kids = [a - s, a + self.rng.uniform(-6, 6), a + s]
        for ca in kids:
            ca = ca + (UP - ca) * lift  # turned towards the sky
            ca = float(np.clip(ca, -172, -8))  # never down
            self.branch(end, ca, max(1, width - 1), level + 1, length * shrink, last,
                        spread, lift, three, droop, shrink)

    def tidy(self):
        """One pixel branches as clean lines: drop stair corners (an L of three) and
        2 by 2 blobs."""
        pic = self.pic

        def filled(x, y):
            return 0 <= x < self.W and 0 <= y < self.H and pic[y, x] > 0

        for y in range(self.H):
            for x in range(self.W):
                if self.width[y, x] != 1 or pic[y, x] == 0:
                    continue
                for dx, dy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                    if (filled(x + dx, y) and filled(x, y + dy) and not filled(x - dx, y)
                            and not filled(x, y - dy)):
                        pic[y, x] = 0
                        self.width[y, x] = 0
                        self.level[y, x] = -1
                        break
        # A filled 2 by 2 block loses a one pixel branch pixel.
        for y in range(self.H - 1):
            for x in range(self.W - 1):
                if pic[y:y + 2, x:x + 2].all():
                    for v, u in [(y, x), (y, x + 1), (y + 1, x), (y + 1, x + 1)]:
                        if self.width[v, u] == 1:
                            pic[v, u] = 0
                            self.width[v, u] = 0
                            self.level[v, u] = -1
                            break

    def snow(self, top, bottom, limb_slope=None, min_slope=28):
        """Snow along the top of every branch not near vertical: lawn 7 on the bark, a
        lawn 0 cap above limbs and flat runs. A kept limb pixel (no slope known) takes snow where its top
        is a flat run of two or more pixels. Returns the snow mask and, per snow pixel,
        the level of the branch it lies on."""
        pic = self.pic
        tree = pic > 0
        white = np.zeros(pic.shape, bool)
        owner = np.full(pic.shape, -1, int)
        wide = np.zeros(pic.shape, bool)  # snow on a limb or a two pixel branch
        for y in range(max(top, 2), bottom):
            for x in range(1, self.W - 1):
                if not tree[y, x] or tree[y - 1, x]:
                    continue
                if self.level[y, x] >= 0:
                    ok = self.slope[y, x] >= min_slope
                else:
                    ok = ((tree[y, x - 1] and not tree[y - 1, x - 1])
                          or (tree[y, x + 1] and not tree[y - 1, x + 1]))
                if ok:
                    white[y - 1, x] = True
                    owner[y - 1, x] = self.level[y, x]
                    wide[y - 1, x] = self.level[y, x] < 0 or self.width[y, x] >= 2
        cap = np.zeros(pic.shape, bool)
        # The cap over limbs and over flat runs of snow (two or more side by side), so a
        # diagonal one pixel branch is not drawn three pixels thick.
        flat = wide | (white & (np.roll(white, 1, 1) | np.roll(white, -1, 1)))
        cap[:-1, :] = flat[1:, :] & ~tree[:-1, :] & ~white[:-1, :]
        pic[white] = S + 7
        pic[cap] = S + CAP
        own_cap = np.full(pic.shape, -1, int)
        own_cap[:-1, :] = owner[1:, :]
        owner = np.where(cap, own_cap, owner)
        return white | cap, owner

    def write(self, name, snow_owner, out=HERE):
        """Write name.png, name-wood.png and name-mass.png to out (beside this module by
        default). Bending: the last level branches and the snow on them."""
        pic = self.pic
        bends = (pic > 0) & ((self.level >= self.last) | (snow_owner >= self.last))
        px.write_indexed(pic, os.path.join(out, f"{name}.png"))
        px.write_indexed(np.where(bends, 0, pic).astype(np.uint8),
                         os.path.join(out, f"{name}-wood.png"))
        px.write_indexed(np.where(bends, L + 4, 0).astype(np.uint8),
                         os.path.join(out, f"{name}-mass.png"))
        return int(bends.sum())
