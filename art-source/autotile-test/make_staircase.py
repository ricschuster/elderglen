import random
src=open('look.py').read(); src=src[:src.index('Z=3;pad=24')]
ns={}; exec(src,ns)
g=ns; T=g['T']; W4=g['W4']; window=g['window']; shade=g['shade']; MAP=g['MAP']; H=g['H']; W=g['W']; cell=g['cell']
from PIL import Image, ImageDraw, ImageFont
def diamond(r): return [(dx,dy) for dx in range(-r,r+1) for dy in range(-r,r+1) if abs(dx)+abs(dy)<=r]
def morph(m,D,op):
  h=w=W4
  return [[(all if op=='e' else any)(m[min(h-1,max(0,y+dy))][min(w-1,max(0,x+dx))] for dx,dy in D) for x in range(w)] for y in range(h)]
def mask_ch(tl,tr,bl,br,r):
  cells=[[tl,tl,tr,tr],[tl,tl,tr,tr],[bl,bl,br,br],[bl,bl,br,br]]
  m=window(cells)
  diag=(tl and br and not tr and not bl) or (tr and bl and not tl and not br)
  if diag:
    c=W4//2
    for y in range(W4):
      for x in range(W4):
        if abs(x-c)+abs(y-c)<=9: m[y][x]=True
  D=diamond(r)
  m=morph(morph(m,D,'e'),D,'d'); m=morph(morph(m,D,'d'),D,'e')
  return m
GR,PA,FR=g['ns']['GR'],g['ns']['PA'],g['ns']['FR']
def tufted(im,seed):
  # break the edge: a few grass blades lean over the path edge, a few pebbles sit on the grass side
  rnd=random.Random(seed); p=im.load()
  for _ in range(40):
    x,y=rnd.randrange(T),rnd.randrange(T)
    if p[x,y]==FR:
      for dx,dy in rnd.choice([((0,-1),(0,-2)),((1,0),(2,-1)),((-1,0),(-2,-1)),((0,1),)]):
        X,Y=x+dx,y+dy
        if 0<=X<T and 0<=Y<T and p[X,Y] in PA: p[X,Y]=GR[2] if rnd.random()<.5 else FR
  for _ in range(3):
    x,y=rnd.randrange(T),rnd.randrange(T)
    if p[x,y] in PA and x+1<T: p[x,y]=PA[0]
  return im
def pieces(kind,variant=0):
  out={}
  for b in range(16):
    tl,tr,bl,br=[bool(x) for x in((b>>3)&1,(b>>2)&1,(b>>1)&1,b&1)]
    if kind=='round': m=g['mask'](tl,tr,bl,br,0,True)
    else: m=mask_ch(tl,tr,bl,br,6)
    im=shade(m,T+T//2,T+T//2)
    if kind=='tuft': im=tufted(im,b*31+variant*7)
    out[b]=im
  return out
def render(sets):
  im=Image.new('RGB',(W*T,H*T))
  for y in range(H+1):
    for x in range(W+1):
      b=(cell(x-1,y-1)<<3)|(cell(x,y-1)<<2)|(cell(x-1,y)<<1)|cell(x,y)
      ps=sets[(x*7+y*13)%len(sets)]
      im.paste(ps[b],(x*T-T//2,y*T-T//2))
  return im
Z=3;pad=24
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
cases=[("1  A as before (small round corners)",[pieces('round')]),
       ("2  Corners cut at 45 degrees",[pieces('cham')]),
       ("3  45 degree corners + 3 edge variants with tufts",[pieces('tuft',v) for v in range(3)])]
mw,mh=W*T*Z,H*T*Z
out=Image.new('RGB',(pad*2+mw,pad+(mh+44+pad)*3),(236,224,196)); d=ImageDraw.Draw(out)
for i,(lab,sets) in enumerate(cases):
  y=pad+i*(mh+44+pad)
  d.text((pad,y),lab,font=font,fill=(40,30,40))
  out.paste(render(sets).resize((mw,mh),Image.NEAREST),(pad,y+34))
out.save('stairs.png'); print(out.size)
