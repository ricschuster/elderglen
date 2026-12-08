"""RT2b scratch: weapon icons, hand role maps written per tier.."""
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
TIERS = {"copper": "amber", "iron": "silver", "gold": "gold", "hearthsilver": "azure"}

def roles(metal, gem):
    top = 5 if metal == "silver" else 4
    r = {"O": (metal, 0), "D": (metal, 1), "M": (metal, 2), "L": (metal, 3), "S": (metal, top),
         "W": ("cream", 4),
         "o": ("hair", 0), "d": ("hair", 2), "l": ("hair", 3), "h": ("hair", 4), "k": ("hair", 1),
         "q": ("bark", 1), "p": ("bark", 3), "P": ("bark", 4), "r": ("bark", 5),
         "b": ("linen", 3), "B": ("linen", 1), "e": ("bark", 2),
         "f": ("leaf", 1), "F": ("leaf", 4), "j": ("leaf", 6)}
    if gem:
        r.update({"G": ("fruit", 3), "g": ("fruit", 1), "R": ("fruit", 4)})
    else:
        r.update({"G": (metal, 2), "g": (metal, 1), "R": (metal, 3)})
    return r

def build(m, metal, gem):
    r = roles(metal, gem)
    a = np.zeros((16, 16), np.uint8)
    assert len(m) == 16, len(m)
    for y, row in enumerate(m):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = px.INDEX_OF[r[ch]]
    return a

exec(open(S + "/maps_weapons.py").read())

icons = {}
WOODMAP = str.maketrans({"O": "o", "D": "d", "M": "d", "L": "l", "S": "h", "W": "h", "G": "d", "g": "k", "R": "l"})
def plain(m):
    return [row.translate(WOODMAP) for row in m]
icons["icon-good-pocket-sling"] = build(plain(MAPS["sling"]), "amber", False)
for t, metal in TIERS.items():
    icons[f"icon-good-{t}-sling"] = build(MAPS["sling"], metal, t == "hearthsilver")
for t, metal in TIERS.items():
    icons[f"icon-good-{t}-rolling-pin"] = build(MAPS["pin"], metal, t == "hearthsilver")
icons["icon-good-hazel-switch"] = build(MAPS["hazel"], "amber", False)
for t, metal in TIERS.items():
    icons[f"icon-good-{t}-switch"] = build(MAPS["switch"], metal, t == "hearthsilver")

if "--write" in sys.argv:
    for n, a in icons.items():
        px.write_indexed(a, f"{OUT}/{n}.png")
    print("wrote", len(icons))
pal = px.variant_palette("home")
SLOT = (207, 191, 165, 255)
def rgba(a): return Image.fromarray(px.to_rgba(a, pal), "RGBA")
names = list(icons)
Z = 8
sheet = Image.new("RGBA", (7 * (16 * Z + 8), 2 * (16 * Z + 8) + 90), SLOT)
for k, n in enumerate(names):
    sheet.alpha_composite(rgba(icons[n]).resize((16 * Z, 16 * Z), Image.NEAREST), ((k % 7) * (16 * Z + 8), (k // 7) * (16 * Z + 8)))
y0 = 2 * (16 * Z + 8) + 4
mains = ["icon-axe-t1", "icon-good-heron-rod", "icon-can-t1"]
for k, n in enumerate(names):
    sheet.alpha_composite(rgba(icons[n]), (4 + k * 22, y0))
for k, n in enumerate(mains):
    sheet.alpha_composite(Image.open(f"{OUT}/{n}.png").convert("RGBA"), (4 + (14 + k) * 22, y0))
sheet.save(B + "/redraw-new-8x.png")
mont = Image.new("RGBA", (17 * 52 + 4, 56), SLOT)
for k, n in enumerate(names):
    mont.alpha_composite(rgba(icons[n]).resize((48, 48), Image.NEAREST), (4 + k * 52, 4))
for k, n in enumerate(mains):
    mont.alpha_composite(Image.open(f"{OUT}/{n}.png").convert("RGBA").resize((48, 48), Image.NEAREST), (4 + (14 + k) * 52, 4))
mont.save(B + "/redraw-montage-3x.png")
print("ok")
