import importlib.util, math
spec=importlib.util.spec_from_file_location('t','tiles.py')
src=open('tiles.py').read(); src=src[:src.index('# the 16 dual pieces')]
ns={}; exec(src,ns)
T=ns['T']; smooth=ns['smooth']; window=ns['window']; shade=ns['shade']; disc=ns['disc']
from PIL import Image, ImageDraw, ImageFont
W4=4*T
def erode(m,r):
  D=disc(r); h=w=W4
  return [[all(m[min(h-1,max(0,y+dy))][min(w-1,max(0,x+dx))] for dx,dy in D) for x in range(w)] for y in range(h)]
def OR(a,b): return [[a[y][x] or b[y][x] for x in range(W4)] for y in range(W4)]
def mask(tl,tr,bl,br,inset,join):
  cells=[[tl,tl,tr,tr],[tl,tl,tr,tr],[bl,bl,br,br],[bl,bl,br,br]]
  diag=(tl and br and not tr and not bl) or (tr and bl and not tl and not br)
  if diag and not join:
    a=mask(tl,False,False,br and False,inset,join) if tl else mask(False,tr,False,False,inset,join)
    b=mask(False,False,False,br,inset,join) if br else mask(False,False,bl,False,inset,join)
    return OR(a,b)
  m=window(cells)
  if diag and join:  # a neck across the corner point
    c=W4//2; r=6+inset
    for y in range(W4):
      for x in range(W4):
        if (x-c)**2+(y-c)**2<=r*r: m[y][x]=True
  m=smooth(m,W4,W4)
  if inset: m=erode(m,inset)
  return m
def pieces(inset,join):
  out={}
  for b in range(16):
    tl,tr,bl,br=[bool(b>>i&1) for i in(3,2,1,0)]
    out[b]=shade(mask(tl,tr,bl,br,inset,join),T+T//2,T+T//2)
  return out
MAP=["..............",
     ".PPPPPPPPP....",
     ".PPPPPPPPP..P.",
     "....P.....P...",
     "....P....P....",
     "....P...P...P.",
     ".PPPPP.P...P..",
     ".PP.PPP...P...",
     ".PPPPP...P....",
     ".........P.P..",
     ".............."]
H,W=len(MAP),len(MAP[0])
cell=lambda x,y: MAP[min(H-1,max(0,y))][min(W-1,max(0,x))]=='P'
def render(ps):
  im=Image.new('RGB',(W*T,H*T))
  for y in range(H+1):
    for x in range(W+1):
      b=(cell(x-1,y-1)<<3)|(cell(x,y-1)<<2)|(cell(x-1,y)<<1)|cell(x,y)
      im.paste(ps[b],(x*T-T//2,y*T-T//2))
  return im
Z=3;pad=24
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
cases=[("A  Full width, diagonals join",0,True),("B  Full width, diagonals apart",0,False),
       ("C  Pulled in 2 px, diagonals join",2,True),("D  Pulled in 2 px, diagonals apart",2,False)]
mw,mh=W*T*Z,H*T*Z
out=Image.new('RGB',(pad*3+mw*2,pad*3+(mh+40)*2+50),(236,224,196)); d=ImageDraw.Draw(out)
d.text((pad,pad-6),"Same map, same 16-piece method; only the two drawing choices change",font=small,fill=(40,30,40))
for i,(lab,inset,join) in enumerate(cases):
  x=pad+(i%2)*(mw+pad); y=pad+30+(i//2)*(mh+40+pad)
  d.text((x,y),lab,font=font,fill=(40,30,40))
  out.paste(render(pieces(inset,join)).resize((mw,mh),Image.NEAREST),(x,y+34))
out.save('looks.png'); print(out.size)
