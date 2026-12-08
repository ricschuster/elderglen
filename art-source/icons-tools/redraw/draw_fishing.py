"""RT2a scratch: fishing gear icons, hand role maps plus shaded shapes.."""
import os
import sys, math
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, ROOT + "/art-source/tools")
import px
S = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(ROOT, "art-source", "build", "review")
OUT = ROOT + "/art-source/icons-tools"

def M(ramp, o, d, m, l, s):
    return {"O": (ramp, o), "D": (ramp, d), "M": (ramp, m), "L": (ramp, l), "S": (ramp, s)}
MAT = {
    "reed": M("thatch", 2, 4, 5, 6, 7),
    "wood": M("hair", 0, 2, 2, 3, 4),
    "dark": M("hair", 0, 1, 2, 2, 3),
    "cork": M("bark", 1, 3, 4, 5, 6),
    "tin": M("silver", 0, 2, 3, 4, 5),
    "twine": M("thatch", 2, 4, 5, 6, 7),
    "steel": M("silver", 0, 1, 2, 3, 5),
    "azure": M("azure", 0, 1, 2, 3, 4),
    "red": M("fruit", 0, 1, 2, 3, 4),
    "white": {"O": ("linen", 0), "D": ("linen", 2), "M": ("linen", 3), "L": ("linen", 4), "S": ("cream", 4)},
    "gold": M("gold", 0, 1, 2, 3, 4),
    "azure": M("azure", 0, 1, 2, 3, 4),
    "crock": M("bark", 1, 2, 3, 4, 5),
    "soil": M("stone", 0, 1, 2, 3, 4),
    "bait": M("soil", 0, 1, 2, 3, 4),
    "worm": M("cloth", 1, 2, 3, 4, 5),
    "grub": M("skin", 1, 3, 3, 4, 5),
    "pale": M("linen", 0, 2, 3, 4, 4),
    "paper": M("cream", 1, 2, 3, 4, 4),
    "cord": M("leaf", 0, 2, 3, 4, 5),
    "moth": M("wool", 0, 1, 3, 4, 5),
    "line": M("linen", 1, 2, 3, 4, 4),
    "stone": M("stone", 0, 1, 2, 3, 4),
    "amber": M("amber", 0, 1, 2, 3, 4),
}
GLINT = ("cream", 4)

class C:
    def __init__(s):
        s.a = np.zeros((16, 16), np.uint8)
    def put(s, x, y, col):
        if 0 <= x < 16 and 0 <= y < 16:
            s.a[y, x] = px.INDEX_OF[col]
    def role(s, x, y, mat, r):
        s.put(x, y, MAT[mat][r] if r != "W" else GLINT)
    def ascii(s, rows, legend, ox=0, oy=0):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in ".  ":
                    continue
                v = legend[ch]
                if isinstance(v, tuple) and isinstance(v[1], str):
                    s.role(ox + x, oy + y, v[0], v[1])
                else:
                    s.put(ox + x, oy + y, v)
    def shape(s, cx, cy, rx, ry, mat, mode="sphere", clip=None, outline=True, lx=-0.6, ly=-0.7, cut=(0.88, 0.6, 0.25), extra=()):
        ins = np.zeros((16, 16), bool)
        ells = [(cx, cy, rx, ry)] + list(extra)
        own = {}
        for y in range(16):
            for x in range(16):
                for e in ells:
                    nx = (x + 0.5 - e[0]) / e[2]; ny = (y + 0.5 - e[1]) / e[3]
                    if nx * nx + ny * ny <= 1.0 and (clip is None or clip(x, y)):
                        ins[y, x] = True; own[(x, y)] = e; break
        L = np.array([lx, ly, 0.55]); L /= np.linalg.norm(L)
        for y in range(16):
            for x in range(16):
                if not ins[y, x]:
                    continue
                edge = any(not (0 <= x + dx < 16 and 0 <= y + dy < 16 and ins[y + dy, x + dx]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if edge and outline:
                    s.role(x, y, mat, "O"); continue
                e = own[(x, y)]
                nx = (x + 0.5 - e[0]) / e[2]; ny = (y + 0.5 - e[1]) / e[3]
                if mode == "cyl":
                    ny = 0.0
                nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
                i = nx * L[0] + ny * L[1] + nz * L[2]
                r = "S" if i > cut[0] else "L" if i > cut[1] else "M" if i > cut[2] else "D"
                s.role(x, y, mat, r)
        return ins

def rod(c, shaft, grip, gtop=11, tip=1, ferrule=None):
    """Diagonal rod from bottom left to top right, 2 px lit and shadow plus outlines."""
    for y in range(tip, 16):
        if y >= gtop:
            m = grip
            c.role(12 - y, y, m, "O"); c.role(13 - y, y, m, "L"); c.role(14 - y, y, m, "L")
            c.role(15 - y, y, m, "M"); c.role(16 - y, y, m, "D"); c.role(17 - y, y, m, "O")
        else:
            m = shaft
            c.role(13 - y, y, m, "O"); c.role(14 - y, y, m, "L" if y > tip + 1 else "S")
            c.role(15 - y, y, m, "D"); c.role(16 - y, y, m, "O")
    # tip cap and grip shoulder
    c.role(14 - tip, tip - 1, shaft, "O"); c.role(15 - tip, tip - 1, shaft, "O")
    c.role(13 - gtop + 1, gtop - 1, grip, "O")
    if ferrule:
        y = gtop - 1
        c.role(14 - y, y, ferrule, "S"); c.role(15 - y, y, ferrule, "M"); c.role(13 - y, y, ferrule, "O"); c.role(16 - y, y, ferrule, "O")
        c.role(13 - y, y, ferrule, "O")

def float_rw(c, ox, oy, top="red"):
    """Red and white float, 5 wide, 8 tall, top at oy."""
    c.ascii(["..o..", ".ooo.", "oSLMo", "oLMDo", "o...o", "o...o", ".o.o.", "..o.."],
            {"o": (top, "O"), "S": (top, "S"), "L": (top, "L"), "M": (top, "M"), "D": (top, "D")}, ox, oy)
    c.ascii(["", "", "", "", ".SLM", ".LMD", "..D"],
            {"S": ("white", "S"), "L": ("white", "L"), "M": ("white", "M"), "D": ("white", "D")}, ox, oy)

def bob(c, ox, oy, mat="amber"):
    c.ascii(["..o..", ".oSo.", "oSLMo", "oLMDo", ".oDo.", "..o.."],
            {"o": (mat, "O"), "S": (mat, "S"), "L": (mat, "L"), "M": (mat, "M"), "D": (mat, "D")}, ox, oy)

def line(c, pts):
    for x, y in pts:
        c.role(x, y, "line", "L")

icons = {}
# --- rods -------------------------------------------------------------
def mkrod(kind):
    c = C()
    if kind == "reed":
        rod(c, "reed", "twine", gtop=12)
        # cane nodes: dark bands across the shaft
        for y in (3, 6, 9):
            c.role(14 - y, y, "reed", "M"); c.role(15 - y, y, "reed", "O")
        # twine wrap stripes on the grip
        for y in (12, 14):
            c.role(13 - y, y, "dark", "L"); c.role(14 - y, y, "dark", "D"); c.role(15 - y, y, "dark", "O")
        line(c, [(15, 2), (15, 3), (15, 4), (15, 5), (14, 6), (14, 7)])
        # plain cork bob
        bob(c, 11, 8)
    elif kind == "hazel":
        rod(c, "wood", "cork", gtop=11, ferrule="dark")
        for y in (12, 14):
            c.role(14 - y, y, "cork", "M"); c.role(15 - y, y, "cork", "D")
        line(c, [(15, 2), (15, 3), (15, 4), (15, 5), (14, 6), (14, 7)])
        float_rw(c, 11, 7)
    elif kind in ("heron", "hearth"):
        metal = "tin" if kind == "heron" else "azure"
        rod(c, "wood" if kind == "heron" else "dark", "cork", gtop=11, ferrule=metal)
        for y in (12, 14):
            c.role(14 - y, y, "cork", "D")
        # metal ring guide on the shaft
        y = 4
        c.role(13 - y, y, metal, "O"); c.role(14 - y, y, metal, "S"); c.role(15 - y, y, metal, "M"); c.role(16 - y, y, metal, "O")
        c.role(12, 5, metal, "L"); c.role(13, 5, metal, "O"); c.role(12, 6, metal, "O")
        # reel on the upper left of the grip
        c.ascii([".ooo.", "oSLMo", "oLoDo", "oMDDo", ".ooo."],
                {"o": (metal, "O"), "S": (metal, "S"), "L": (metal, "L"), "M": (metal, "M"), "D": (metal, "D")}, 0, 5)
        if kind == "hearth":
            c.ascii(["GR", "Rg"], {"G": ("red", "S"), "R": ("red", "L"), "g": ("red", "D")}, 2, 6)
            c.role(1, 6, metal, "S"); c.role(1, 7, metal, "L")
        line(c, [(15, 2), (15, 3), (15, 4), (15, 5), (14, 6), (14, 7)])
        float_rw(c, 11, 7)
    return c.a
icons["icon-good-reed-pole"] = mkrod("reed")
icons["icon-good-hazel-rod"] = mkrod("hazel")
icons["icon-good-heron-rod"] = mkrod("heron")
icons["icon-good-hearthwell-rod"] = mkrod("hearth")

# --- baits ------------------------------------------------------------
def plain_bait():
    c = C()
    c.shape(8, 11.5, 6.6, 5.2, "crock", mode="cyl", clip=lambda x, y: y >= 7)
    c.shape(8, 7.5, 6.6, 2.6, "crock", clip=lambda x, y: True)
    c.shape(8, 7.6, 4.8, 1.6, "soil", outline=False, lx=0.6, ly=0.7)
    for x in range(3, 13):
        c.role(x, 6, "crock", "L" if x < 10 else "M")
    c.role(3, 6, "crock", "S"); c.role(4, 6, "crock", "S")
    c.ascii([
        ".....oo.....oo..",
        "....oLSo...oLSo.",
        "...oLooMo.oLoMo.",
        "...oMo.oMooMooMo",
        "...oMo..oMMo.oMo",
        "...oDo...oo..oD.",
    ], {"o": ("worm", "O"), "L": ("worm", "L"), "S": ("worm", "S"), "M": ("worm", "M"), "D": ("worm", "D")}, 0, 1)
    # glaze band
    for x in range(2, 14):
        if c.a[11, x] != px.INDEX_OF[MAT["crock"]["O"]]:
            c.role(x, 11, "crock", "O" if x > 10 else "D")
    return c.a
icons["icon-good-plain-bait"] = plain_bait()

def fine_bait():
    c = C()
    # lid propped open behind, to the upper right, a raised ring on its face
    c.shape(10.0, 3.4, 5.4, 2.9, "tin", lx=-0.4, ly=-0.8)
    c.shape(10.0, 3.4, 3.0, 1.2, "tin", outline=False, lx=0.6, ly=0.7, cut=(2, 2, 0.3))
    # deep tin seen from above: front wall, rim, dark bait
    c.shape(7.5, 12.4, 7.4, 3.4, "tin", mode="cyl", clip=lambda x, y: y >= 9, cut=(0.8, 0.5, 0.15))
    c.shape(7.5, 8.8, 7.4, 3.0, "tin")
    for x in range(3, 12):
        c.role(x, 6, "tin", "S" if x < 7 else "L")
    c.shape(7.5, 8.9, 5.6, 1.9, "soil", lx=0.6, ly=0.7, cut=(2, 2, 0.6))
    c.ascii([
        ".SL.....SL..",
        "SLLD...SLLD.",
        ".DD..SL.DD..",
        ".....LD.....",
    ], {"S": ("grub", "S"), "L": ("grub", "L"), "D": ("grub", "D")}, 2, 7)
    # a dark band round the tin
    for x in range(1, 15):
        if c.a[13, x] and c.a[13, x] != px.INDEX_OF[MAT["tin"]["O"]]:
            c.role(x, 13, "tin", "D" if x > 4 else "M")
    return c.a

icons["icon-good-fine-bait"] = fine_bait()

def salted_bait():
    c = C()
    c.shape(7, 10.6, 5.8, 4.9, "paper")
    c.ascii([
        "..o..o..o...",
        "..oSooLoMo..",
        "...oSLMDo...",
        "...ttttTt...",
        "...oSLMDo...",
    ], {"o": ("paper", "O"), "S": ("paper", "S"), "L": ("paper", "L"), "M": ("paper", "M"), "D": ("paper", "D"),
        "t": ("cloth", 3), "T": ("cloth", 1)}, 1, 0)
    c.ascii([
        "...oooo.",
        "..oDWDMo",
        ".oDMDWDo",
        "oMWDMDWDo",
        ".oooooooo",
    ], {"o": ("bait", "O"), "D": ("bait", "D"), "M": ("bait", "L"), "W": ("white", "S")}, 8, 11)
    return c.a

icons["icon-good-salted-bait"] = salted_bait()

# --- floats -----------------------------------------------------------
def wide_float():
    c = C()
    c.shape(8, 8.5, 7.5, 5.2, "red", clip=lambda x, y: y <= 8)
    c.shape(8, 8.5, 7.5, 5.2, "white", clip=lambda x, y: y >= 9)
    for x in range(1, 15):
        c.role(x, 8, "red", "O")
    c.ascii(["oo", "MD", "MD", "oo"], {"o": ("amber", "O"), "M": ("amber", "L"), "D": ("amber", "D")}, 7, 0)
    c.ascii(["oo", "MD", "oo"], {"o": ("amber", "O"), "M": ("amber", "L"), "D": ("amber", "D")}, 7, 13)
    return c.a
icons["icon-good-wide-float"] = wide_float()

def sounding_float():
    c = C()
    c.ascii(["oo", "SD", "LD"], {"o": ("red", "O"), "S": ("red", "S"), "L": ("red", "L"), "D": ("red", "D")}, 6, 0)
    c.shape(7, 6.5, 3.6, 4.2, "red", clip=lambda x, y: y <= 5)
    c.shape(7, 6.5, 3.6, 4.2, "white", clip=lambda x, y: y >= 6)
    c.ascii(["o.", "L.", "o"], {"o": ("line", "O"), "L": ("line", "L")}, 7, 10)
    # lead sounding weight
    c.shape(9.5, 13.2, 2.9, 2.8, "steel")
    line(c, [(8, 11), (9, 11)])
    return c.a
icons["icon-good-sounding-float"] = sounding_float()

# --- lures ------------------------------------------------------------
HOOK = ["..oo",
        ".oSo",
        "oL..",
        "oL.o",
        "oLLo",
        ".oo."]
HOOKL = {"o": ("tin", "O"), "S": ("tin", "S"), "L": ("tin", "L")}

def glint_lure():
    c = C()
    c.ascii([
        ".......oo.......",
        "......o..o......",
        ".......oo.......",
        "......oSLo......",
        ".....oSLLMo.....",
        "....oSWLLMDo....",
        "....oSWLMMDo....",
        "...oSWLLMRrDo...",
        "...oSLLMMrrDo...",
        "...oLLMMMDDDo...",
        "....oLMMDDDo....",
        ".....oMDDDo.....",
        "......oooo......",
    ], {"o": ("tin", "O"), "S": ("tin", "S"), "L": ("tin", "L"), "M": ("tin", "M"), "D": ("tin", "D"),
        "W": GLINT, "R": ("red", "L"), "r": ("red", "D")}, 0, 0)
    c.ascii(HOOK, HOOKL, 6, 10)
    c.ascii(["oo"], {"o": ("tin", "O")}, 7, 12)
    return c.a

icons["icon-good-glint-lure"] = glint_lure()

def moth_lure():
    c = C()
    c.ascii([
        "...o........o...",
        "....o......o....",
        ".oooo.oSDo.oooo.",
        "oSSLMooLDooLMMDo",
        "oSLeMMoLDoMMeMDo",
        "oLLMMDoLDoMMMDDo",
        ".oLMDDoLDoMDDDo.",
        "..ooooLLDDoooo..",
        "..oLMDoLDoMDDo..",
        "...oDDoLDoDDo...",
        "....ooooooooo...",
    ], {"o": ("moth", "O"), "S": ("moth", "S"), "L": ("moth", "L"), "M": ("moth", "M"), "D": ("moth", "D"),
        "e": ("amber", 2)}, 0, 1)
    c.ascii(["S", "L", "L", "L", "L", "L", "L", "L", "L"], {"S": ("wood", "S"), "L": ("wood", "L")}, 7, 3)
    c.ascii(["D", "D", "D", "D", "D", "D", "D", "D", "D"], {"D": ("wood", "D")}, 8, 3)
    c.ascii(["o", "o"], {"o": ("wood", "O")}, 0, 0) if False else None
    c.ascii(HOOK, HOOKL, 6, 10)
    return c.a

icons["icon-good-moth-lure"] = moth_lure()

def storm_lure():
    c = C()
    c.shape(6.0, 6.5, 5.6, 4.2, "azure", clip=lambda x, y: y <= 6, extra=[(11.5, 6.5, 3.6, 2.6)])
    c.shape(6.0, 6.5, 5.6, 4.2, "gold", clip=lambda x, y: y >= 7, extra=[(11.5, 6.5, 3.6, 2.6)])
    # lightning bolt down the flank
    c.ascii(["...W", "..WW", ".WWy", "WWyy", ".yy.", "y..."], {"W": ("gold", "S"), "y": ("cream", 4)}, 6, 3)
    # eye and lip at the front (left)
    c.ascii(["W", "o"], {"W": GLINT, "o": ("azure", "O")}, 3, 5)
    c.ascii(["oo.", "oSo", ".oo"], {"o": ("tin", "O"), "S": ("tin", "S")}, 0, 8)
    # forked tail
    c.ascii(["o", "oo", ".o", "oo", "o"], {"o": ("azure", "O")}, 14, 4)
    c.ascii(HOOK, HOOKL, 6, 10)
    return c.a

icons["icon-good-storm-lure"] = storm_lure()

def magpie_hook():
    c = C()
    c.ascii([
        "......oo........",
        ".....oLSo.......",
        ".....oDoSo......",
        "......oSo.......",
        "......oLo.......",
        "......oLDo......",
        "......oLDo......",
        "..oo..oLDo......",
        ".oSLo.oLDo......",
        ".oLo..oLDo......",
        ".oLDo.oLDo......",
        "..oLDooLDo......",
        "...oLDDDo.......",
        "....oooo........",
    ], {"o": ("tin", "O"), "S": ("tin", "S"), "L": ("tin", "L"), "D": ("tin", "D")}, 3, 1)
    line(c, [(10, 1), (11, 0), (12, 0)])
    c.ascii([".W.", "WWW", ".W."], {"W": GLINT}, 12, 4)
    return c.a
icons["icon-good-magpie-hook"] = magpie_hook()

def ring(c, cx, cy, r, mat, arc=None, inner=True):
    for y in range(16):
        for x in range(16):
            dx = x + 0.5 - cx; dy = y + 0.5 - cy; d = math.hypot(dx, dy)
            if arc is not None and not arc(dx, dy):
                continue
            if r + 0.5 < d <= r + 1.5 or (inner and r - 2.5 <= d < r - 1.5):
                c.role(x, y, mat, "O")
            elif r - 1.5 <= d <= r + 0.5:
                k = (-dx - dy) / (d * 1.414 + 1e-6)
                c.role(x, y, mat, "S" if k > 0.85 and d > r - 0.5 else "L" if k > 0.2 else "M" if k > -0.4 else "D")

def tangled_line():
    c = C()
    ring(c, 10.4, 10.2, 4.3, "cord")
    ring(c, 5.6, 6.0, 4.3, "cord")
    # the second loop passes over the first at the lower crossing
    ring(c, 10.4, 10.2, 4.3, "cord", arc=lambda dx, dy: dx < -1.0 and dy > -3.0 and dy < 1.0)
    line(c, [(11, 4), (12, 5)])
    bob(c, 11, 0, "red")
    c.ascii(HOOK, HOOKL, 0, 10)
    line(c, [(3, 10)])
    return c.a

icons["icon-good-tangled-line"] = tangled_line()

if "--write" in sys.argv:
    for n, a in icons.items():
        px.write_indexed(a, f"{OUT}/{n}.png")
    print("wrote", len(icons))
pal = px.variant_palette("home")
SLOT = (207, 191, 165, 255)
def rgba(a): return Image.fromarray(px.to_rgba(a, pal), "RGBA")
names = list(icons)
Z = 8
sheet = Image.new("RGBA", (7 * (16 * Z + 8), 2 * (16 * Z + 8) + 120), SLOT)
for k, n in enumerate(names):
    sheet.alpha_composite(rgba(icons[n]).resize((16 * Z, 16 * Z), Image.NEAREST), ((k % 7) * (16 * Z + 8), (k // 7) * (16 * Z + 8)))
# 1x and 3x strips below
y0 = 2 * (16 * Z + 8) + 4
for k, n in enumerate(names):
    sheet.alpha_composite(rgba(icons[n]), (4 + k * 22, y0))
    sheet.alpha_composite(rgba(icons[n]).resize((48, 48), Image.NEAREST), (4 + (k % 14) * 52, y0 + 24)) if k < 14 else None
mains = ["icon-axe-t1", "icon-can-t1", "icon-pickaxe-t2"]
for k, n in enumerate(mains):
    im = Image.open(f"{OUT}/{n}.png").convert("RGBA")
    sheet.alpha_composite(im, (4 + (14 + k) * 22, y0))
sheet.save(B + "/redraw-new-8x.png")
# set montage: 14 icons at 3x beside 3 main tools
mont = Image.new("RGBA", (17 * 52 + 4, 56), SLOT)
for k, n in enumerate(names):
    mont.alpha_composite(rgba(icons[n]).resize((48, 48), Image.NEAREST), (4 + k * 52, 4))
for k, n in enumerate(mains):
    mont.alpha_composite(Image.open(f"{OUT}/{n}.png").convert("RGBA").resize((48, 48), Image.NEAREST), (4 + (14 + k) * 52, 4))
mont.save(B + "/redraw-montage-3x.png")
print("ok")
