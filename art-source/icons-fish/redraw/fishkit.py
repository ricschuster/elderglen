"""IR4 fish kit (note 115, "Icon drawing rules"): every fish icon is built from one spec by the
same code, so the two halves of the set (IR4a, IR4b) share one look.

Pose: the fish lies on the diagonal, tail at the bottom left, head at the top right, back to the
top left (toward the light), belly to the bottom right (in shadow). Coordinates along the fish:
`s` from the tail root (0) to the snout (`L`), `t = s / L`, and `v` across it (back positive),
`vn = v / half height` (1 on the back edge, -1 on the belly edge).

Light: the back ramp holds the back and the lit upper flank with a short shine streak behind the
head; the belly ramp holds the pale lower flank and the shadowed belly edge. Every part outlines
in the darkest step of its own ramp; a front part draws a dark line where it meets a part behind.

A spec is a dict (see `draw()`); `touch` lists final pixel edits ((x, y), (ramp, step)) or
((x, y), None) to clear, for the hand pass after the kit.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "icons-materials", "redraw"))
from iconmap import px  # noqa: E402

N, SS, OUT = 28, 4, 16


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def R(ramp, o, d, m, l, s):
    """A part ramp: outline, dark, mid, light, shine (palette steps of one ramp)."""
    return [I(ramp, k) for k in (o, d, m, l, s)]


# ---- body presets: length, back and belly half heights, peak, peduncle, snout shape ----------
TORPEDO = dict(L=11.0, hb=2.8, hl=2.6, tm=0.64, ped=0.3, nose=1.9)
DEEP = dict(L=11.0, hb=3.8, hl=3.4, tm=0.5, ped=0.26, nose=1.9)
EEL = dict(L=16.5, hb=1.25, hl=1.25, tm=0.7, ped=0.12, nose=1.6, bend=1.1, waves=1.0)
WHISKERED = dict(L=11.0, hb=2.8, hl=2.5, tm=0.7, ped=0.3, nose=2.6, tmb=0.6)
GAR = dict(L=12.0, hb=2.0, hl=2.0, tm=0.55, ped=0.4, nose=1.5, beak=2.6)
RAY = dict(L=10.0, hb=5.0, hl=5.0, tm=0.5, ped=0.12, nose=1.4, kind="ray")
SQUID = dict(L=11.0, hb=2.6, hl=2.6, tm=0.3, ped=0.7, nose=1.0, kind="squid")


def preset(base, **k):
    d = dict(base)
    d.update(k)
    return d


def fuller(b, depth=None):
    """The depth floor (IR4a2): a slim fish on the diagonal reads as a stick, so a body whose
    depth ((hb + hl) / L) is under 0.55 grows to at least 1.15 times its depth and at least 0.46
    (0.36 for a beaked gar); eels keep their own depth. `depth` in the spec sets it outright."""
    if b.get("kind") in ("ray", "squid"):
        return b
    d = (b["hb"] + b["hl"]) / b["L"]
    if depth is None:
        if d >= 0.55 or b.get("bend"):
            return b
        depth = max(d * 1.15, 0.36 if b.get("beak") else 0.46)
    b = dict(b)
    b["hb"] *= depth / d
    b["hl"] *= depth / d
    return b


class Fish:
    def __init__(self, body, angle=45.0, tail_len=3.8, zoom=1.0):
        self.b = dict(body)
        self.z = zoom
        self.L = self.b["L"]
        a = math.radians(angle)
        self.d = np.array([math.cos(a), -math.sin(a)])
        self.n = np.array([-math.sin(a), -math.cos(a)])
        self.sc = (self.L + self.b.get("beak", 0) - tail_len) / 2
        c = (np.arange(N * SS) + 0.5) / SS
        X, Y = np.meshgrid(c, c)
        self.S, self.V = self.st(X, Y)
        c1 = np.arange(N) + 0.5
        X1, Y1 = np.meshgrid(c1, c1)
        self.Sp, self.Vp = self.st(X1, Y1)

    def bendc(self, s):
        b = self.b.get("bend", 0)
        if not b:
            return 0 * s
        return b * np.sin(2 * math.pi * self.b.get("waves", 1) * s / self.L + self.b.get("phase", 0))

    def st(self, X, Y):
        px_, py_ = (X - N / 2) / self.z, (Y - N / 2) / self.z
        s = px_ * self.d[0] + py_ * self.d[1] + self.sc
        v = px_ * self.n[0] + py_ * self.n[1]
        return s, v - self.bendc(s)

    def xy(self, s, v):
        """Fish coordinates to canvas pixel coordinates (floats)."""
        v = v + self.bendc(np.asarray(s, float))
        return (N / 2 + self.z * ((s - self.sc) * self.d[0] + v * self.n[0]),
                N / 2 + self.z * ((s - self.sc) * self.d[1] + v * self.n[1]))

    def prof(self, t, tm, nose):
        t = np.clip(t, 0, 1)
        ped = self.b["ped"]
        rise = ped + (1 - ped) * np.sin(np.pi / 2 * np.clip(t / tm, 0, 1)) ** 0.8
        fall = np.sqrt(np.clip(1 - np.clip((t - tm) / (1 - tm), 0, 1) ** nose, 0, 1))
        return np.where(t < tm, rise, fall)

    def hb(self, t):
        return self.b["hb"] * self.prof(t, self.b.get("tmb", self.b["tm"]), self.b.get("noseb", self.b["nose"]))

    def hl(self, t):
        return self.b["hl"] * self.prof(t, self.b["tm"], self.b["nose"])

    def body_mask(self, S, V):
        t = S / self.L
        inside = (t >= 0) & (t <= 1)
        if self.b.get("kind") == "ray":
            return inside & (np.abs(V) <= self.ray_w(t))
        m = inside & (V <= self.hb(t)) & (V >= -self.hl(t))
        bk = self.b.get("beak", 0)
        if bk:
            m |= (S > self.L - 1) & (S <= self.L + bk) & (np.abs(V + 0.1) <= 0.75 * (1 - (S - self.L) / (bk + 1.5)) + 0.25)
        return m

    def ray_w(self, t):
        """A ray seen from above: a broad rounded diamond, wing tips at `tm`, a short snout."""
        tm = self.b["tm"]
        w = np.where(t < tm, (np.clip(t, 0, 1) / tm) ** 1.0, ((1 - np.clip(t, 0, 1)) / (1 - tm)) ** 0.85)
        return self.b["hb"] * np.maximum(w, 0.0) + 0.3

    def vn(self, S, V):
        t = S / self.L
        if self.b.get("kind") == "ray":
            return V / np.maximum(self.ray_w(t), 0.5)
        return np.where(V >= 0, V / np.maximum(self.hb(t), 0.4), V / np.maximum(self.hl(t), 0.4))


def inpoly(S, V, pts):
    m = np.zeros(S.shape, bool)
    n = len(pts)
    for i in range(n):
        s1, v1 = pts[i]
        s2, v2 = pts[(i + 1) % n]
        c = ((v1 > V) != (v2 > V)) & (S < (s2 - s1) * (V - v1) / (v2 - v1 + 1e-9) + s1)
        m ^= c
    return m


def segdist(S, V, pts):
    d = np.full(S.shape, 1e9)
    for (s1, v1), (s2, v2) in zip(pts, pts[1:]):
        ds, dv = s2 - s1, v2 - v1
        ll = ds * ds + dv * dv + 1e-9
        u = np.clip(((S - s1) * ds + (V - v1) * dv) / ll, 0, 1)
        d = np.minimum(d, np.hypot(S - s1 - u * ds, V - v1 - u * dv))
    return d


def cover(m, thr=0.45):
    return m.reshape(N, SS, N, SS).mean((1, 3)) >= thr


class Canvas:
    def __init__(self):
        self.idx = np.zeros((N, N), np.uint8)
        self.out = np.zeros((N, N), np.uint8)  # outline index per pixel
        self.edge = np.zeros((N, N), np.uint8)  # line where a front part meets one behind
        self.z = np.full((N, N), -1)
        self.k = 0

    def put(self, mask, idx, out, edge=0):
        self.k += 1
        self.idx[mask] = np.broadcast_to(idx, (N, N))[mask]
        self.out[mask] = np.broadcast_to(out, (N, N))[mask]
        self.edge[mask] = np.broadcast_to(edge, (N, N))[mask]
        self.z[mask] = self.k
        return self.k

    def tidy(self, keep=()):
        """Clean the silhouette before the outline (IR4a2): clear one pixel stubs (a pixel with
        at most one side neighbour) and fill one pixel notches (a clear pixel with three or four
        side neighbours) from a neighbour, so diagonal edges step evenly."""
        keepm = np.isin(self.z, list(keep)) if keep else np.zeros((N, N), bool)
        for _ in range(2):
            op = (self.idx > 0) & ~keepm
            pad = np.pad(op, 1)
            nbs = [(dy, dx) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))]
            cnt = sum(pad[1 + dy:N + 1 + dy, 1 + dx:N + 1 + dx].astype(int) for dy, dx in nbs)
            stub = op & (cnt <= 1)
            self.idx[stub], self.z[stub] = 0, -1
            notch = ~op & ~keepm & (cnt >= 3) & (self.idx == 0)
            for y, x in zip(*np.nonzero(notch)):
                best = None
                for dy, dx in nbs:
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < N and 0 <= xx < N and op[yy, xx] and (best is None or self.z[yy, xx] < self.z[best]):
                        best = (yy, xx)
                for arr in (self.idx, self.out, self.edge, self.z):
                    arr[y, x] = arr[best]

    def outline(self, keep=()):
        op = self.idx > 0
        pad = np.pad(op, 1)
        z = np.pad(self.z, 1, constant_values=-1)
        hole = np.zeros_like(op)
        behind = np.zeros_like(op)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = pad[1 + dy:N + 1 + dy, 1 + dx:N + 1 + dx]
            nz = z[1 + dy:N + 1 + dy, 1 + dx:N + 1 + dx]
            hole |= op & ~nb
            behind |= op & nb & (nz >= 0) & (nz < self.z)
        keepm = np.isin(self.z, list(keep)) if keep else np.zeros_like(op)
        e = behind & (self.edge > 0) & ~keepm
        self.idx[e] = self.edge[e]
        h = hole & ~keepm
        self.idx[h] = self.out[h]


# ---- parts -----------------------------------------------------------------------------------
TAILS = {
    # (s, v) in units of tail length (s) and spread (v), the root at s = 0.6
    "fork": [(0.15, 0.32), (-1.0, 1.0), (-0.6, 0.0), (-1.0, -1.0), (0.15, -0.32)],
    "lunate": [(0.15, 0.25), (-0.75, 1.15), (-0.95, 1.1), (-0.45, 0.0), (-0.95, -1.1), (-0.75, -1.15), (0.15, -0.25)],
    "fan": [(0.15, 0.3), (-0.8, 0.95), (-1.0, 0.45), (-1.05, 0.0), (-1.0, -0.45), (-0.8, -0.95), (0.15, -0.3)],
    "round": [(0.15, 0.3), (-0.6, 0.8), (-0.95, 0.45), (-1.05, 0.0), (-0.95, -0.45), (-0.6, -0.8), (0.15, -0.3)],
    "veil": [(0.15, 0.32), (-0.9, 1.15), (-1.35, 0.6), (-0.9, 0.1), (-1.25, -0.5), (-1.05, -1.05), (0.15, -0.32)],
    "heter": [(0.15, 0.32), (-1.15, 1.2), (-0.7, 0.1), (-0.7, -0.55), (0.15, -0.32)],  # upper lobe longer
}


def fin_pts(f, side, pts, grow=1.0):
    """Fin points (t, h): h above the back edge (side 1) or below the belly edge (side -1);
    `grow` scales the heights (the spec's `fingrow`, 1.5 by default)."""
    out = []
    for t, h in pts:
        h = h * grow if h > 0 else h
        base = f.hb(t) if side > 0 else f.hl(t)
        out.append((t * f.L, side * (base + h)))
    return out


FINS = {
    # name: side, points (t, h)
    "dorsal": (1, [(0.36, -0.8), (0.42, 2.3), (0.58, 1.7), (0.68, 0.0), (0.66, -0.8)]),
    "dorsal_low": (1, [(0.3, -0.8), (0.34, 1.5), (0.6, 1.1), (0.66, -0.8)]),
    "dorsal_back": (1, [(0.08, -0.8), (0.14, 2.0), (0.3, 1.2), (0.33, -0.8)]),
    "adipose": (1, [(0.12, -0.6), (0.17, 1.0), (0.22, -0.6)]),
    "anal": (-1, [(0.12, -0.8), (0.17, 1.7), (0.3, 0.6), (0.33, -0.8)]),
    "pelvic": (-1, [(0.42, -0.8), (0.46, 1.6), (0.56, 0.2), (0.56, -0.8)]),
    "fringe_b": (1, [(0.0, -0.6), (0.0, 0.8), (0.55, 0.8), (0.62, -0.6)]),
    "fringe_l": (-1, [(0.0, -0.6), (0.0, 0.8), (0.4, 0.8), (0.45, -0.6)]),
}


def draw(spec):
    """Build one fish icon, a 16 by 16 index array, from a spec:

    body: a preset dict; angle: degrees of the axis (45); back, belly, fin: R() ramps;
    tail: (kind, length, spread) or None; tailramp: R(), defaults to fin;
    fins: list of names in FINS, or (name, ramp) or (side, points, ramp) for a custom fin;
    pectoral: (t, length) of the flank fin drawn over the body, or None;
    marks: list of (kind, args) patterns on the body, see `marks()`;
    gill: t of the gill line, or None; eye: (t, vn, kind) kind 'small' or 'big' or 'glow';
    whiskers: list of (points (s, v) relative to the snout tip, ramp index, width);
    extra: a function (fish, canvas) run before the outline, for a crown, a lure, a sail;
    after: a function (fish, canvas) run after the outline; touch: final pixel edits.
    """
    if "rows" in spec:
        return from_rows(spec)
    target = spec.get("size", 15)
    z = spec.get("zoom", 1.3)
    for _ in range(4):
        a, core = render(spec, z)
        big = extent(core)
        if big == target or "zoom" in spec:
            break
        z *= (target + 0.4) / (big + 0.4)
    while big > OUT:
        z *= 0.97
        a, core = render(spec, z)
        big = extent(core)
    # whiskers must show (IR4a2): shrink a little (to two pixels under the size) until they fit
    while extent(a > 0) > OUT and big > target - 2:
        z *= 0.97
        a, core = render(spec, z)
        big = extent(core)
    return centre(a, core, spec.get("touch", ()), spec.get("shift", (0, 0)))


def from_rows(spec):
    """A hand drawn icon (IR4b2): `rows` are 16 strings of 16 letters ('.' clear), `cols` maps
    each letter to a (ramp, step); for a fish whose read needs pixel placement the kit cannot give
    (an S bent eel with a head, a fish in a boot)."""
    a = np.zeros((OUT, OUT), np.uint8)
    assert len(spec["rows"]) == OUT, len(spec["rows"])
    for y, row in enumerate(spec["rows"]):
        assert len(row) == OUT, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = I(*spec["cols"][ch])
    return a


def render(spec, zoom):
    body = spec["body"]
    tl = spec.get("tail", ("fork", 3.8, 3.0))
    body = fuller(body, spec.get("depth"))
    f = Fish(body, spec.get("angle", 45.0), tl[1] if tl else 0.5, zoom)
    cv = Canvas()
    back, belly = spec["back"], spec["belly"]
    fin = spec.get("fin", back)
    S, V = f.S, f.V

    # behind the body: tail, fins
    if tl:
        kind, ln, sp = tl
        tr = spec.get("tailramp", fin)
        g = spec.get("tailgrow", 1.2)
        # IR4a2: a wide tail says fish (a veil is long already, an eel keeps its own)
        gs = spec.get("tailspread", g if body.get("bend") else 1.25 if kind == "veil" else 1.5)
        pts = [(x * ln * g + 0.3, y * sp * gs) for x, y in TAILS[kind]]
        m = cover(inpoly(S, V, pts))
        lit = np.where(f.Vp > 0.4, tr[3], tr[2])
        rays = spec.get("tailrays", True)
        if rays:
            ray = (np.round(f.Vp * 1.0) % 2 == 0) & (f.Sp < -0.8 * ln * g) & (np.abs(f.Vp) < sp * gs * 0.7)
            lit = np.where(ray & (f.Vp <= 0.4), tr[1], lit)
        cv.put(m, lit, tr[0], tr[1])
    for fs in spec.get("fins", ["dorsal", "anal", "pelvic"]):
        if isinstance(fs, str):
            side, pts = FINS[fs]
            rr = fin
        elif len(fs) == 2:
            side, pts = FINS[fs[0]]
            rr = fs[1]
        else:
            side, pts, rr = fs
        m = cover(inpoly(S, V, fin_pts(f, side, pts, spec.get("fingrow", 1.5))))
        cv.put(m, rr[3] if side > 0 else rr[2], rr[0], rr[1])
    if spec.get("extra_back"):
        spec["extra_back"](f, cv)

    # the body: back band, lit flank, pale lower flank, shadowed belly edge, shine streak
    bm = cover(f.body_mask(S, V))
    t = f.Sp / f.L
    vn = f.vn(f.Sp, f.Vp)
    if body.get("kind") == "ray":
        col = np.where(vn > 0.45, back[3], np.where(vn > -0.2, back[2], np.where(vn > -0.7, belly[2], belly[1])))
        col = np.where((vn > 0.55) & (vn < 0.85) & (t > 0.35) & (t < 0.7), back[4], col)
    else:
        bands = spec.get("bands", (0.5, 0.1, -0.4, -0.75))
        col = np.where(vn > bands[0], back[2], np.where(vn > bands[1], back[3],
                       np.where(vn > bands[2], belly[3], np.where(vn > bands[3], belly[2], belly[1]))))
        sh = spec.get("shine", (0.5, 0.85, 0.12, 0.5))
        if sh:
            col = np.where((t > sh[0]) & (t < sh[1]) & (vn > sh[2]) & (vn < sh[3]), back[4], col)
    out = np.where(vn >= 0, back[0], belly[0])
    zb = cv.put(bm, col, out, np.where(vn >= 0, back[1], belly[1]))
    cv.body, cv.bz = bm, zb
    marks(f, cv, spec.get("marks", ()), back, belly)

    g = spec.get("gill", 0.72)
    if g and body.get("kind") not in ("ray", "squid"):
        gs = g * f.L + 0.9 * (vn ** 2)
        gm = bm & (np.abs(f.Sp - gs) < 0.55) & (vn > -0.7) & (vn < 0.75)
        cv.idx[gm] = np.where(vn[gm] >= 0, back[1], belly[1])

    pec = spec.get("pectoral", (0.62, 2.6))
    if pec:
        t0, ln = pec
        s0 = t0 * f.L
        pts = [(s0 + 0.4, -0.1 * f.b["hl"]), (s0 - ln, -0.55 * f.b["hl"] - 0.8), (s0 - ln * 0.6, -0.85 * f.b["hl"] - 0.6),
               (s0, -0.45 * f.b["hl"])]
        m = cover(inpoly(S, V, pts), 0.4)
        pr = spec.get("pecramp", fin)
        cv.put(m, pr[3], pr[0], pr[1])
    if spec.get("extra"):
        spec["extra"](f, cv)

    e = spec.get("eye", (0.86, 0.3, "small"))
    if e:
        et, ev, kind = e
        h = f.hb(et) if ev >= 0 else f.hl(et)
        x, y = f.xy(et * f.L, ev * h)
        x, y = int(x), int(y)
        dark = spec.get("eyecol", I("trim", 0))
        if kind == "big":
            cv.idx[y:y + 2, x:x + 2] = dark
            cv.idx[y, x] = I("cream", 4)
        elif kind == "glow":
            cv.idx[y:y + 2, x:x + 2] = spec.get("glowcol", I("bloom", 2))
            cv.idx[y + 1, x + 1] = dark
        else:
            cv.idx[y, x] = dark
            if spec.get("glint", True):
                cv.idx[y - 1, x] = I("cream", 4) if cv.idx[y - 1, x] else cv.idx[y - 1, x]
        cv.z[y:y + 2, x:x + 2] = np.maximum(cv.z[y:y + 2, x:x + 2], 0)

    keep = []
    for pts, col, w in spec.get("whiskers", ()):
        tip = f.L + f.b.get("beak", 0)
        pts = [(tip + a, b) for a, b in pts]
        m = cover(segdist(S, V, pts) <= w / 2, 0.3)
        keep.append(cv.put(m & (cv.idx == 0), col, col))
    if spec.get("tidy", True):
        cv.tidy(keep)
    cv.outline(keep)
    if spec.get("after"):
        spec["after"](f, cv)
    core = (cv.idx > 0) & ~np.isin(cv.z, keep)
    return cv.idx, core


def extent(core):
    ys, xs = np.nonzero(core)
    return max(ys.max() - ys.min() + 1, xs.max() - xs.min() + 1)


def centre(a, core, touch=(), shift=(0, 0)):
    """Centre the fish in the 16 by 16 icon: with its whiskers when they fit, else without them
    (whisker ends past the edge clip)."""
    if extent(a > 0) <= OUT:
        core = a > 0
    ys, xs = np.nonzero(core)
    y0, x0 = ys.min(), xs.min()
    oy = (OUT - (ys.max() + 1 - y0)) // 2 + shift[1] - y0
    ox = (OUT - (xs.max() + 1 - x0)) // 2 + shift[0] - x0
    o = np.zeros((OUT, OUT), np.uint8)
    for y, x in zip(*np.nonzero(a)):
        if 0 <= y + oy < OUT and 0 <= x + ox < OUT:
            o[y + oy, x + ox] = a[y, x]
    for (x, y), c in touch:
        o[y, x] = 0 if c is None else I(*c)
    return o


# ---- markings --------------------------------------------------------------------------------
def marks(f, cv, specs, back, belly):
    """Body patterns, only on body pixels:

    ('spots', ramp_idx, list of (t, vn)); ('stripe', idx, vn_lo, vn_hi, t0, t1);
    ('bars', idx, period, width, vn_min, t0, t1); ('scales', idx, vn_lo, vn_hi);
    ('chevrons', idx, period, t0, t1); ('speckle', idx, density, seed, vn_lo, vn_hi);
    ('plates', idx, period, vn, t0, t1).
    """
    bm = cv.body
    t = f.Sp / f.L
    vn = f.vn(f.Sp, f.Vp)
    yy, xx = np.mgrid[0:N, 0:N]
    for sp in specs:
        k, col = sp[0], sp[1]
        m = np.zeros_like(bm)
        if k == "spots":
            for st, sv in sp[2]:
                h = f.hb(st) if sv >= 0 else f.hl(st)
                x, y = f.xy(st * f.L, sv * h)
                m[int(y), int(x)] = True
        elif k == "stripe":
            m = (vn > sp[2]) & (vn <= sp[3]) & (t > sp[4]) & (t < sp[5])
        elif k == "bars":
            per, w, vmin, t0, t1 = sp[2:7]
            m = ((f.Sp % per) < w) & (vn > vmin) & (t > t0) & (t < t1)
        elif k == "scales":
            m = ((xx + yy) % 2 == 0) & ((xx - yy) % 4 == 0) & (vn > sp[2]) & (vn < sp[3]) & (t > 0.12) & (t < 0.7)
        elif k == "chevrons":
            per, t0, t1 = sp[2:5]
            m = (((f.Sp - 1.3 * np.abs(vn) * 1.5) % per) < 0.9) & (t > t0) & (t < t1) & (np.abs(vn) < 0.8)
        elif k == "speckle":
            dens, seed, lo, hi = sp[2:6]
            rng = np.random.default_rng(seed)
            m = (rng.random((N, N)) < dens) & (vn > lo) & (vn < hi) & (t > 0.05) & (t < 0.85)
        elif k == "plates":
            per, v0, t0, t1 = sp[2:6]
            m = ((f.Sp % per) < 1.0) & (np.abs(vn - v0) < 0.22) & (t > t0) & (t < t1)
        m &= bm & (cv.z == cv.bz)
        cv.idx[m] = col


# ---- shared extras ---------------------------------------------------------------------------
def poly_part(f, cv, pts, ramp, lit=True):
    m = cover(inpoly(f.S, f.V, pts))
    return cv.put(m, ramp[3] if lit else ramp[2], ramp[0], ramp[1])


def sparkles(a, pts, ramp=("gold", 4), core=("cream", 4)):
    """Small four point glints on clear pixels (legends): (x, y) centres in the 16 by 16 icon."""
    for x, y in pts:
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            if 0 <= x + dx < OUT and 0 <= y + dy < OUT and a[y + dy, x + dx] == 0:
                a[y + dy, x + dx] = I(*ramp)
        if a[y, x] == 0:
            a[y, x] = I(*core)
    return a


def stamp(cv, x, y, rows, cols):
    """Paint a small upright pixel stamp (rows of letters, '.' clear) with its top left at x, y."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                cv.idx[y + j, x + i] = cols[ch]
                cv.z[y + j, x + i] = max(cv.z[y + j, x + i], 0)
