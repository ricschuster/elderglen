"""RT1 scratch: hand pixel maps per family, roles mapped per tier.."""
import sys, os
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, ROOT + "/art-source/tools")
import px
S = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(ROOT, "art-source", "build", "review")
OUT = ROOT + "/art-source/icons-tools"
exec(open(S + "/maps_main.py").read()); exec(open(S + "/maps_main_rt4.py").read())   # defines MAPS: name -> list of 16 strings

WOOD = os.environ.get("WOOD", "hair"); WO = int(os.environ.get("WO", "-1"))
TIERS = {"": "stone", "-t1": "amber", "-t2": "silver", "-t3": "gold", "-t4": "azure"}
def roles(metal, gem):
    top = 5 if metal == "silver" else 4
    r = {"O": (metal, 0), "D": (metal, 1), "M": (metal, 2), "L": (metal, 3), "S": (metal, top),
         "W": ("cream", 4),
         "o": (WOOD, 1 + WO), "k": (WOOD, 1 + WO), "d": (WOOD, 2 + WO), "e": (WOOD, 3 + WO), "m": (WOOD, 3 + WO), "l": (WOOD, 4 + WO), "h": (WOOD, 5 + WO),
         "x": ("amber", 1), "y": ("amber", 2), "z": ("amber", 3),
         # steel parts that stay steel in every tier (tapper spouts, can rose)
         "1": ("silver", 0), "2": ("silver", 1), "3": ("silver", 2), "4": ("silver", 3), "5": ("silver", 4), "6": ("silver", 5),
         # water
         "p": ("bark", 1), "q": ("bark", 3), "r": ("bark", 4), "s": ("bark", 5), "t": ("bark", 6), "u": ("cream", 4),
         "v": ("hair", 5), "w": ("hair", 4), "n": ("amber", 4),
         "a": ("water", 2), "b": ("water", 4), "c": ("water", 6)}
    if gem:
        r.update({"G": ("fruit", 3), "g": ("fruit", 1), "R": ("fruit", 4)})
    else:
        r.update({"G": (metal, 2), "g": (metal, 1), "R": (metal, 3)})
    return r
def build(m, metal, gem, fam=None):
    r = roles(metal, gem)
    if gem and fam in STUD:
        m = [list(row) for row in m]; sx, sy = STUD[fam]
        m[sy][sx], m[sy][sx+1], m[sy+1][sx], m[sy+1][sx+1] = "R", "G", "G", "g"
        m = ["".join(row) for row in m]
    a = np.zeros((16, 16), np.uint8)
    assert len(m) == 16, len(m)
    for y, row in enumerate(m):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = px.INDEX_OF[r[ch]]
    return a
icons = {}
for fam in ["axe", "hoe", "pickaxe", "can"] + (["hoeA","hoeB","hoeC"] if os.environ.get("VAR") else []):
    for suf, metal in TIERS.items():
        icons[f"icon-{fam}{suf}"] = build(MAPS[fam], metal, suf == "-t4", fam)
icons["icon-scythe"] = build(MAPS["scythe"], "silver", False)
icons["icon-tapper"] = build(MAPS["tapper"], "silver", False)
icons["icon-heavy-tapper"] = build(MAPS["heavy-tapper"], "silver", False)
icons = {k: v for k, v in icons.items() if "pickaxe" not in k}
if "--write" in sys.argv:
    for n, a in icons.items():
        px.write_indexed(a, f"{OUT}/{n}.png")
    print("wrote", len(icons))

pal = px.variant_palette("home"); SLOT=(232,200,150,255)
def rgba(a): return Image.fromarray(px.to_rgba(a, pal), "RGBA")
allp = {}
for fam in ["hoe","axe","can"]:
    for suf in TIERS: allp[f"icon-{fam}{suf}"] = icons[f"icon-{fam}{suf}"]
for suf in TIERS:
    allp[f"icon-pickaxe{suf}"] = np.array(Image.open(f"{OUT}/icon-pickaxe{suf}.png"))
for n in ["icon-scythe","icon-tapper","icon-heavy-tapper"]: allp[n]=icons[n]
names=list(allp); per=8; Z=3; W=16*Z+6
rows=(len(names)+per-1)//per
im=Image.new("RGBA",(per*W+6, rows*(W+22)+6),SLOT)
for k,n in enumerate(names):
    x=6+(k%per)*W; y=6+(k//per)*(W+22)
    a=rgba(allp[n]); im.alpha_composite(a.resize((48,48),Image.NEAREST),(x,y)); im.alpha_composite(a,(x+16,y+W))
im.save(os.environ.get("MONT", B+"/redraw-main-3x.png"))
allp.update(icons); Z=8; sel=os.environ.get("SEL","icon-axe,icon-axe-t4,icon-hoe,icon-hoe-t4,icon-pickaxe,icon-scythe,icon-can,icon-can-t4,icon-tapper,icon-heavy-tapper").split(",")
im=Image.new("RGBA",(5*(16*Z+6),2*(16*Z+6)),SLOT)
for k,n in enumerate(sel):
    im.alpha_composite(rgba(allp[n]).resize((128,128),Image.NEAREST),((k%5)*134,(k//5)*134))
im.save(B+"/redraw-main-8x.png"); print("ok")
