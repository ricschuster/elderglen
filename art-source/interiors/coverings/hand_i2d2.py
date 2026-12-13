"""I2d2 shape pass record (note 135, 2026-12-13): the edits made on the seeded coverings.

Kept as the record of what was drawn, like `human/hand_i2c2.py`. The PNGs in this folder are the
source now; running this again rewrites sixteen of them, so it refuses without `--apply`.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import numpy as np, px
D=os.path.dirname(os.path.abspath(__file__))+'/'
def I(r,s): return px.INDEX_OF[(r,s)]
def R(r): return lambda s: I(r,s)
CR,LW,SD,BK,TH,DT,ND,WL,GD,SV,ST,SH,PT,RF,AM,TM,LN,FR=map(R,['cream','limewash','siding','bark','thatch','dirt','needle','wool','gold','silver','stone','shoal','paint','roof','amber','timber','linen','fruit'])
O=TM(0)
def put(a,x,y,v): a[y%a.shape[0], x%a.shape[1]]=v
def load(n): return px.read_indexed(D+n+'.png')
def save(n,a): px.write_indexed(a.astype(np.uint8), D+n+'.png')
def remap(a, m):
    b=a.copy()
    for k,v in m.items(): b[a==k]=v
    return b
def strip(base, top, skirt):
    a=np.full((48,16),base,np.uint8); a[0:2]=top; a[43]=skirt[0]; a[44:47]=skirt[1]; a[47]=O; return a
out={}

# ---- human
a=strip(CR(3),CR(2),(CR(4),SD(3)))
for y in range(2,43):
    for x in range(16):
        if y%4==0 and (x+y)%8==0: a[y,x]=CR(4)          # weave lights
    for x in (3,4):
        a[y,x]=LN(2) if x==3 else (LN(3) if y%2 else LN(2))   # rose ticking pair
    a[y,11]=LN(2) if y%3 else CR(3)                      # thin broken stripe
out['wallpaper-linen']=a

a=load('wallpaper-sprig')
a=remap(a,{I('leaf',2):ND(3),I('leaf',3):ND(4),I('fruit',2):PT(3)})
out['wallpaper-sprig']=a

def planks():
    a=np.full((48,48),SD(4),np.uint8)
    rng=np.random.default_rng(7)
    joints=[(4,),(28,),(14,),(40,),(22,),(8,),(34,),(18,)]
    tones=[SD(4),BK(4),SD(4),SD(4),BK(4),SD(4),SD(4),BK(4)]
    for b in range(8):
        y0=b*6
        a[y0:y0+6,:]=tones[b]
        a[y0,:]=SD(3)                       # seam above each board
        for jx in joints[b]:
            a[y0:y0+6,jx]=SD(3)
            put(a,jx+1,y0+1,SD(5))
        # grain: long thin runs
        for _ in range(3):
            gx=int(rng.integers(0,48)); gy=y0+int(rng.integers(2,5)); L=int(rng.integers(6,14))
            for i in range(L):
                if a[gy,(gx+i)%48]!=SD(3): put(a,gx+i,gy,TH(4))
        # a knot
        if b%3==1:
            kx=int(rng.integers(0,48)); put(a,kx,y0+3,SD(3)); put(a,kx+1,y0+3,TH(4)); put(a,kx-1,y0+3,TH(4))
    return a
out['floor-planks']=planks()

a=np.zeros((48,48),np.uint8)
for y in range(48):
    for x in range(48):
        dark=((x//12)+(y//12))%2
        a[y,x]=RF(3) if dark else CR(2)
        if x%12==11 or y%12==11: a[y,x]=BK(4)
        elif dark and (x%12==0 or y%12==0) and (x+y)%3: a[y,x]=RF(4)
out['floor-checker']=a

# ---- elf
a=strip(ND(5),ND(4),(ND(6),SD(3)))
rng=np.random.default_rng(3)
for x0 in (2,10):
    for y in range(2,43):
        w=1 if (y//5)%2 else 2
        for d in range(w): a[y,(x0+d+((y//9)%2))%16]=ND(4)
for _ in range(22):
    x,y=int(rng.integers(0,16)),int(rng.integers(4,41))
    if a[y,x]==ND(5): put(a,x,y,ND(6)); put(a,x+1,y,ND(6))
out['wallpaper-moss']=a

a=strip(TM(4),TM(3),(CR(3),SD(3)))
for y in range(8,40): put(a,8,y,ND(3))
for i,y in enumerate(range(10,38,4)):
    w=4-abs(i-3)//2
    for d in range(1,w+1):
        put(a,8-d,y+d//2,ND(4)); put(a,8+d,y+d//2,ND(4))
    put(a,8-w,y+w//2,ND(5)); put(a,8+w,y+w//2,ND(5))
out['wallpaper-fern']=a

def birch():
    a=np.full((48,48),BK(6),np.uint8)
    rng=np.random.default_rng(11)
    joints=[(6,30),(18,42),(2,26),(12,38),(22,46),(8,34)]
    for c in range(6):
        x0=c*8
        tone=BK(6)
        a[:,x0:x0+8]=tone
        a[:,x0]=BK(4)
        a[:,x0+1]=BK(5)
        for jy in joints[c]:
            a[jy,x0:x0+8]=BK(4)
        for _ in range(5):   # lenticels: short dark dashes across the board
            x=x0+int(rng.integers(2,6)); y=int(rng.integers(0,48))
            put(a,x,y,TM(2)); put(a,x+1,y,TM(2))
    return a
out['floor-birch']=birch()

def leaf():
    a=np.full((48,48),ND(4),np.uint8)
    rng=np.random.default_rng(5)
    for _ in range(9):   # soft moss mounds
        cx,cy=int(rng.integers(0,48)),int(rng.integers(0,48)); r=int(rng.integers(3,6))
        for dy in range(-r,r+1):
            for dx in range(-r-1,r+2):
                if dx*dx/(r+1.5)**2+dy*dy/r**2<=1: put(a,cx+dx,cy+dy,ND(5))
    for _ in range(9):   # fallen leaves, a few
        x,y=int(rng.integers(0,48)),int(rng.integers(0,48))
        v=[TH(5),AM(2),TH(5)][_%3]
        for dx,dy in [(0,0),(1,0),(2,0),(1,-1),(0,1),(1,1)]: put(a,x+dx,y+dy,v)
        put(a,x+1,y,TH(4) if v==TH(5) else AM(1)); put(a,x+3,y+1,TH(3))
    return a
out['floor-leaf']=leaf()

a=load('wallpaper-stars'); a=remap(a,{GD(4):GD(3)}); out['wallpaper-stars']=a
# ---- wizard: calm the floor stars
a=load('floor-starlit')
a=remap(a,{GD(4):GD(3),GD(1):WL(3)})
out['floor-starlit']=a

# ---- halfling
a=strip(DT(3),DT(2),(SD(5),SD(3)))
rng=np.random.default_rng(9)
for _ in range(10):   # trowel arcs in the plaster
    x,y=int(rng.integers(0,16)),int(rng.integers(4,24))
    for i in range(4): put(a,x+i,y+(1 if i in (0,3) else 0),DT(2))
a[25]=SD(5); a[26]=SD(3); a[27]=SD(2)               # dado rail
for y in range(28,43):
    a[y,:]=SD(4)
    a[y,0]=SD(3); a[y,8]=SD(3)
    a[y,1]=SD(5); a[y,9]=SD(5)
for x in (4,12):                                     # round peg heads
    a[34,x]=SD(3); a[33,x]=SD(5)
for y in range(29,43,3): put(a,6,y,TH(4)); put(a,14,y+1,TH(4))
out['wallpaper-burrow']=a

a=strip(TH(6),TH(5),(TH(7),SD(3)))
for (x,y) in [(4,12),(12,28)]:
    for dx,dy in [(0,-2),(0,2),(-2,0),(2,0),(-1,-1),(1,1),(-1,1),(1,-1)]: put(a,x+dx,y+dy,CR(4))
    put(a,x,y,GD(2))
    for i in range(3,8): put(a,x,y+i,ND(4))
    put(a,x+1,y+5,ND(4)); put(a,x+2,y+4,ND(5))
for (x,y) in [(12,8),(4,36),(9,20),(1,44-20)]:
    put(a,x,y,TH(5))
out['wallpaper-daisy']=a

def earth():
    a=np.full((48,48),TH(4),np.uint8)
    rng=np.random.default_rng(13)
    for _ in range(5):
        cx,cy=int(rng.integers(0,48)),int(rng.integers(0,48)); r=int(rng.integers(1,3))
        v=TH(5)
        for dy in range(-r,r+1):
            for dx in range(-r-2,r+3):
                if dx*dx/(r+2.5)**2+dy*dy/(r+0.5)**2<=1: put(a,cx+dx,cy+dy,v)
    for _ in range(10):
        x,y=int(rng.integers(0,48)),int(rng.integers(0,48)); put(a,x,y,TH(3)); put(a,x+1,y,TH(3))
    for _ in range(6):
        x,y=int(rng.integers(0,48)),int(rng.integers(0,48)); put(a,x,y,ST(3)); put(a,x+1,y,ST(2))
    return a
out['floor-earth']=earth()

def rush():
    a=np.zeros((48,48),np.uint8)
    for y in range(48):
        for x in range(48):
            cx,cy=x//8,y//8; lx,ly=x%8,y%8
            horiz=(cx+cy)%2==0
            k=ly if horiz else lx
            along=lx if horiz else ly
            v=TH(4) if k%4==3 else TH(5)
            if k%4==0 and along in (2,3,4,5): v=TH(6)
            a[y,x]=v
    return a
out['floor-rush']=rush()

# ---- dwarf
def slate():
    rng=np.random.default_rng(17)
    pts=[]
    for gy in range(3):
        for gx in range(3):
            pts.append((gx*16+int(rng.integers(2,14)), gy*16+int(rng.integers(2,14))))
    tones=[SV(2),SH(1),SV(2),SH(1),SV(2),SH(1),SH(1),SV(2),SH(1)]
    a=np.zeros((48,48),np.uint8); own=np.zeros((48,48),int)
    for y in range(48):
        for x in range(48):
            best=None
            for i,(px_,py) in enumerate(pts):
                dx=min(abs(x-px_),48-abs(x-px_)); dy=min(abs(y-py),48-abs(y-py))
                d=dx*dx*1.0+dy*dy*1.3
                if best is None or d<best[0]: best=(d,i)
            own[y,x]=best[1]; a[y,x]=tones[best[1]]
    for y in range(48):
        for x in range(48):
            if own[y,x]!=own[y,(x+1)%48] or own[y,x]!=own[(y+1)%48,x]: a[y,x]=SV(1)
    for y in range(48):
        for x in range(48):
            if a[y,x]!=SV(1) and a[(y-1)%48,x]==SV(1) and (x*3+y)%4: a[y,x]=SH(2)
    return a
out['floor-slate']=slate()

a=np.full((48,48),ST(1),np.uint8)
for y in range(48):
    for x in range(48):
        lx,ly=x%24,y%24
        if lx==0 or ly==0: continue
        a[y,x]=ST(2)
        if lx==1 or ly==1: a[y,x]=ST(3)
        if lx==23 or ly==23: a[y,x]=ST(1)
for cx in (0,24):
    for cy in (0,24):
        for dx,dy in [(4,4),(19,4),(4,19),(19,19)]:
            put(a,cx+dx,cy+dy,SV(4)); put(a,cx+dx+1,cy+dy+1,ST(1))
out['floor-ironplate']=a

if "--apply" not in sys.argv:
    sys.exit("record only: the PNGs are the source (--apply rewrites them)")
for n,a in out.items(): save(n,a)
print('saved',len(out))
