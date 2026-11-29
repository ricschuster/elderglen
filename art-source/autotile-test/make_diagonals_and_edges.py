import random, math
src=open('look.py').read(); src=src[:src.index('Z=3;pad=24')]
g={}; exec(src,g)
T=g['T']; W4=g['W4']; window=g['window']; shade=g['shade']; smooth=g['smooth']; disc=g['disc']
from PIL import Image, ImageDraw, ImageFont
def diamond(r): return [(dx,dy) for dx in range(-r,r+1) for dy in range(-r,r+1) if abs(dx)+abs(dy)<=r]
def morph(m,D,op):
  h=w=W4
  return [[(all if op=='e' else any)(m[min(h-1,max(0,y+dy))][min(w-1,max(0,x+dx))] for dx,dy in D) for x in range(w)] for y in range(h)]
def bits(b): return [bool(x) for x in((b>>3)&1,(b>>2)&1,(b>>1)&1,b&1)]  # tl,tr,bl,br
def base_mask(b): return g['mask'](*bits(b),0,True)
def diag_mask(b):
  tl,tr,bl,br=bits(b)
  cells=[[tl,tl,tr,tr],[tl,tl,tr,tr],[bl,bl,br,br],[bl,bl,br,br]]
  m=window(cells); c=W4//2
  if b in(6,9):
    for y in range(W4):
      for x in range(W4):
        if abs(x-c)+abs(y-c)<=9: m[y][x]=True
  D=diamond(7)
  m=morph(morph(m,D,'e'),D,'d'); m=morph(morph(m,D,'d'),D,'e')
  return m
# edge variants: straight edge pieces are 3 (bottom path), 12 (top), 5 (right), 10 (left)
EDGE={3:'h',12:'h',5:'v',10:'v'}
def edge_mask(b,v):
  m=base_mask(b)
  if v==0: return m
  rnd=random.Random(b*17+v)
  ori=EDGE[b]; c=W4//2
  # find the edge line position along the middle
  pos=rnd.choice([c-4,c-1,c+3])
  r=2 if v==1 else 3
  for y in range(W4):
    for x in range(W4):
      a,bb=(x,y) if ori=='h' else (y,x)   # a runs along the edge, bb across it
      if (a-pos)**2*0.5+(bb-c)**2<=r*r:
        if v==1: m[y][x]=not m[min(W4-1,y+1)][x] if ori=='h' else m[y][x]   # placeholder
  # simpler, explicit: v1 grass bump into path, v2 path bulge into grass, both 1-2 px deep
  m=base_mask(b)
  tl,tr,bl,br=bits(b)
  pathside = {3:+1,12:-1,5:+1,10:-1}[b]   # path is below/right (+1) or above/left (-1) of the edge
  span=range(pos-3,pos+3)
  for a in span:
    depth = 2 if abs(a-pos)<2 else 1
    for k in range(depth):
      if v==1: off=c+ (k if pathside>0 else -1-k)       # grass pushes into path
      else:    off=c+ (-1-k if pathside>0 else k)       # path pushes into grass
      val = (v==2)
      if ori=='h': m[off][a]=val
      else: m[a][off]=val
  return m
GR,PA,FR=g['ns']['GR'],g['ns']['PA'],g['ns']['FR']
TUFT=[".g.g.","gGgGg",".FgF."]
def add_tuft(im,b,seed):
  rnd=random.Random(seed); p=im.load()
  # put a small grass tuft on the grass side, overhanging the edge by a pixel
  ori=EDGE[b]; pathside={3:+1,12:-1,5:+1,10:-1}[b]; c=T//2
  a0=rnd.choice([2,6,9])
  for i,row in enumerate(TUFT):
    for j,ch in enumerate(row):
      if ch=='.': continue
      col={'g':GR[2],'G':GR[3],'F':FR}[ch]
      ac=a0+j; bc=(c-2+i) if pathside>0 else (c+1-i)
      x,y=(ac,bc) if ori=='h' else (bc,ac)
      if 0<=x<T and 0<=y<T: p[x,y]=col
  return im
def piece(m): return shade(m,T+T//2,T+T//2)
BASE={b:piece(base_mask(b)) for b in range(16)}
DIAGS=[1,2,4,8,7,11,13,14,6,9]
DIAG={b:piece(diag_mask(b)) for b in DIAGS}
EDGES={(b,v):piece(edge_mask(b,v)) for b in EDGE for v in(1,2)}
for b in EDGE: EDGES[(b,3)]=add_tuft(BASE[b].copy(),b,b*5)
# line direction per diag-capable piece: (dx,dy) between repeats along the 45 degree edge
def dirs(b):
  tl,tr,bl,br=bits(b)
  n=sum((tl,tr,bl,br))
  if b in(6,9): return [(1,-1)] if b==6 else [(1,1)]
  if n==1: q=[(-1,-1),(1,-1),(-1,1),(1,1)][[tl,tr,bl,br].index(True)]
  else: q=[(-1,-1),(1,-1),(-1,1),(1,1)][[tl,tr,bl,br].index(False)]
  return [(q[1],-q[0])] if False else [(1,1)] if q in((1,-1),(-1,1)) else [(1,-1)]
MAP=g['MAP']; H=g['H']; W=g['W']; cell=g['cell']
def block(x,y): return (cell(x-1,y-1)<<3)|(cell(x,y-1)<<2)|(cell(x-1,y)<<1)|cell(x,y)
def render(use_diag,use_edges,mark=False):
  im=Image.new('RGB',(W*T,H*T)); marks=[]
  for y in range(H+1):
    for x in range(W+1):
      b=block(x,y); pc=BASE[b]
      if use_diag and b in DIAG:
        (dx,dy),=dirs(b)
        if block(x+dx,y+dy)==b or block(x-dx,y-dy)==b:
          pc=DIAG[b]; marks.append((x,y))
      if use_edges and b in EDGE:
        v=(x*7+y*13)%5   # 0 and 4 plain, 1..3 the variants
        if v in(1,2,3): pc=EDGES[(b,v)]
      im.paste(pc,(x*T-T//2,y*T-T//2))
  return im,marks
Z=3;pad=24
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
mw,mh=W*T*Z,H*T*Z
# sheet of pieces
def strip(pcs,z=4,gap=2):
  im=Image.new('RGB',(len(pcs)*(T*z+gap)+gap,T*z+2*gap),(40,36,44))
  for i,pc in enumerate(pcs): im.paste(pc.resize((T*z,T*z),Image.NEAREST),(gap+i*(T*z+gap),gap))
  return im
s1=strip([BASE[b] for b in range(16)],3)
s2=strip([DIAG[b] for b in DIAGS],3)
s3=strip([BASE[3],EDGES[(3,1)],EDGES[(3,2)],EDGES[(3,3)],BASE[10],EDGES[(10,1)],EDGES[(10,2)],EDGES[(10,3)]],3)
maps=[("1  A, the 16 pieces only",False,False),
      ("2  A + diagonal corner pieces (used only on 45 degree runs)",True,False),
      ("3  A + diagonal corner pieces + edge variants",True,True)]
Wt=pad*2+max(mw,s1.width); Ht=pad+ (30+s1.height+pad)*3 + (mh+44+pad)*3
out=Image.new('RGB',(Wt,Ht),(236,224,196)); d=ImageDraw.Draw(out); y=pad
for lab,s in(("The 16 base pieces",s1),("10 diagonal pieces: 4 outer corners, 4 inner corners, 2 joins",s2),("Edge variants: plain, grass notch, path bulge, tuft (bottom edge, then left edge)",s3)):
  d.text((pad,y),lab,font=small,fill=(40,30,40)); out.paste(s,(pad,y+24)); y+=30+s.height+pad
for lab,ud,ue in maps:
  d.text((pad,y),lab,font=font,fill=(40,30,40))
  im,_=render(ud,ue); out.paste(im.resize((mw,mh),Image.NEAREST),(pad,y+34)); y+=mh+44+pad
out.save('diag_edges.png'); print(out.size)
