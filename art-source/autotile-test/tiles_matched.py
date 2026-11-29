from PIL import Image, ImageDraw, ImageFont
import itertools, math
T=16
GR=[(62,120,58),(86,150,66),(118,178,80),(160,206,104)]   # grass ramp
PA=[(150,104,70),(196,150,98),(222,184,128),(240,212,160)] # path ramp
FR=(40,84,52)
def disc(r): return [(dx,dy) for dx in range(-r,r+1) for dy in range(-r,r+1) if dx*dx+dy*dy<=r*r+1]
D3=disc(3)
def morph(m,w,h,op):
  out=[[False]*w for _ in range(h)]
  for y in range(h):
    for x in range(w):
      vals=[m[min(h-1,max(0,y+dy))][min(w-1,max(0,x+dx))] for dx,dy in D3]
      out[y][x]= all(vals) if op=='erode' else any(vals)
  return out
def smooth(m,w,h):
  m=morph(morph(m,w,h,'erode'),w,h,'dilate')   # open: round outer corners
  m=morph(morph(m,w,h,'dilate'),w,h,'erode')   # close: round inner corners
  return m
def window(cells):  # cells: 2D bool grid -> pixel mask, cells padded by one replicated ring
  ch=len(cells); cw=len(cells[0])
  return [[cells[y//T][x//T] for x in range(cw*T)] for y in range(ch*T)]
def shade(mask,ox,oy):
  im=Image.new('RGB',(T,T)); p=im.load()
  H=len(mask); W=len(mask[0])
  g=lambda x,y: mask[min(H-1,max(0,y))][min(W-1,max(0,x))]
  for y in range(T):
    for x in range(T):
      X,Y=x+ox,y+oy
      lx,ly=x,y  # local texture coords (repeat per tile)
      if g(X,Y):
        c=PA[2]
        if not g(X-1,Y) or not g(X,Y-1): c=PA[1]          # top/left rim sits in shadow of grass
        if not g(X+1,Y) or not g(X,Y+1): c=PA[3]
        if (lx*7+ly*3)%11==0: c=PA[1]                     # pebbles
        p[x,y]=c
      else:
        c=GR[1]
        near=any(g(X+dx,Y+dy) for dx,dy in((1,0),(-1,0),(0,1),(0,-1)))
        if near: c=FR
        elif ((lx+ly*5)%9==0) or ((lx*3+ly)%13==0): c=GR[2]
        elif (lx*5+ly*2)%17==0: c=GR[0]
        p[x,y]=c
  return im
def piece_dual(tl,tr,bl,br):
  cells=[[tl,tl,tr,tr],[tl,tl,tr,tr],[bl,bl,br,br],[bl,bl,br,br]]  # pad: each corner cell repeated outward
  m=smooth(window(cells),4*T,4*T)
  D2=disc(2); h=w=4*T
  m=[[all(m[min(h-1,max(0,y+dy))][min(w-1,max(0,x+dx))] for dx,dy in D2) for x in range(w)] for y in range(h)]
  return shade(m,T+T//2,T+T//2)
def piece_blob(n):  # n: dict of 8 neighbours + centre
  cells=[[n[(dx,dy)] for dx in(-1,0,1)] for dy in(-1,0,1)]
  # pad by replicating the ring
  cells=[[cells[0][0]]+cells[0]+[cells[0][2]]]+[[r[0]]+r+[r[2]] for r in cells]+[[cells[2][0]]+cells[2]+[cells[2][2]]]
  m=smooth(window(cells),5*T,5*T)
  # blob sets draw the grass edge inside the path cell: pull the path in by 2 px
  D2=disc(2); h=w=5*T
  m=[[all(m[min(h-1,max(0,y+dy))][min(w-1,max(0,x+dx))] for dx,dy in D2) for x in range(w)] for y in range(h)]
  return shade(m,2*T,2*T)
# the 16 dual pieces
dual={}
for b in range(16):
  tl,tr,bl,br=[bool(b>>i&1) for i in(3,2,1,0)]
  dual[b]=piece_dual(tl,tr,bl,br)
# the 47 blob pieces: centre is path, corners count only with both edges
def reduce(n):
  r=dict(n)
  for cx,cy in((-1,-1),(1,-1),(-1,1),(1,1)):
    if not(n[(cx,0)] and n[(0,cy)]): r[(cx,cy)]=False
  return r
blob={}
for bits in itertools.product([False,True],repeat=8):
  keys=[(-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1)]
  n=dict(zip(keys,bits)); n[(0,0)]=True; n=reduce(n)
  k=tuple(n[k] for k in keys)
  if k not in blob: blob[k]=n
blobp={k:piece_blob(n) for k,n in blob.items()}
print('dual',len(dual),'blob',len(blobp)+1)  # +1: the plain grass tile
# a sample map
MAP=["............",
     ".PP......P..",
     ".PPPPPP.....",
     "...P..PP..P.",
     "...P...PPP..",
     ".PPPP...P...",
     ".PPPP..P....",
     "............"]
W,H=len(MAP[0]),len(MAP)
cell=lambda x,y: MAP[min(H-1,max(0,y))][min(W-1,max(0,x))]=='P'
mdual=Image.new('RGB',(W*T,H*T))
for y in range(H+1):
  for x in range(W+1):
    b=(cell(x-1,y-1)<<3)|(cell(x,y-1)<<2)|(cell(x-1,y)<<1)|cell(x,y)
    mdual.paste(dual[b],(x*T-T//2,y*T-T//2))
grass=dual[0]
mblob=Image.new('RGB',(W*T,H*T))
keys=[(-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1)]
for y in range(H):
  for x in range(W):
    if not cell(x,y):
      # a grass cell next to path: its fringe comes from the path pieces' halves; use plain grass
      mblob.paste(grass,(x*T,y*T)); continue
    n={k:cell(x+k[0],y+k[1]) for k in keys}; n[(0,0)]=True; n=reduce(n)
    mblob.paste(blobp[tuple(n[k] for k in keys)],(x*T,y*T))
# composite
Z=4; pad=24
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
def grid(pieces,cols):
  rows=math.ceil(len(pieces)/cols); g=1
  im=Image.new('RGB',(cols*(T+g)+g,rows*(T+g)+g),(40,36,44))
  for i,pc in enumerate(pieces): im.paste(pc,(g+(i%cols)*(T+g),g+(i//cols)*(T+g)))
  return im.resize((im.width*Z,im.height*Z),Image.NEAREST)
gd=grid([dual[b] for b in range(16)],4)
gb=grid([grass]+list(blobp.values()),8)
md=mdual.resize((W*T*Z,H*T*Z),Image.NEAREST); mb=mblob.resize((W*T*Z,H*T*Z),Image.NEAREST)
colw=max(gb.width,md.width)
Wt=pad*3+colw*2; Ht=pad*5+60+gb.height+md.height+40
out=Image.new('RGB',(Wt,Ht),(236,224,196)); d=ImageDraw.Draw(out)
x1,x2=pad,pad*2+colw
d.text((x1,pad),"16 pieces, drawn to match",font=font,fill=(40,30,40))
d.text((x2,pad),"47 pieces (blob) + plain grass",font=font,fill=(40,30,40))
y=pad+44
out.paste(gd,(x1,y)); out.paste(gb,(x2,y))
y+=gb.height+pad
d.text((x1,y),"the same map, built from the 16",font=small,fill=(40,30,40))
d.text((x2,y),"the same map, built from the 47",font=small,fill=(40,30,40))
y+=32
out.paste(md,(x1,y)); out.paste(mb,(x2,y))
out.save('compare_matched.png'); print(out.size)
