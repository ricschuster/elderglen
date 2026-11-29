# Diagonal joint rules (note 115). Needs look.py and tiles.py beside it.
src=open('make_diagonals_and_edges.py').read(); src=src[:src.rindex('Z=3;pad=24')]
g={}; exec(src,g)
from PIL import Image, ImageDraw, ImageFont
T=g['T'];W=g['W'];H=g['H'];block=g['block'];BASE=g['BASE'];DIAG=g['DIAG'];dirs=g['dirs']
def runlen(x,y,b,dx,dy):
  n=1;k=1
  while block(x+dx*k,y+dy*k)==b: n+=1;k+=1
  k=1
  while block(x-dx*k,y-dy*k)==b: n+=1;k+=1
  return n
def render(minrun):
  im=Image.new('RGB',(W*T,H*T))
  for y in range(H+1):
    for x in range(W+1):
      b=block(x,y); pc=BASE[b]
      if b in DIAG:
        (dx,dy),=dirs(b)
        if runlen(x,y,b,dx,dy)>=minrun: pc=DIAG[b]
      im.paste(pc,(x*T-T//2,y*T-T//2))
  return im
STRAIGHT={3,12,5,10}
def guarded(x,y,b):
  # plaza corner: straight edge pieces on both arms (horizontal and vertical neighbours)
  h=block(x-1,y) in STRAIGHT or block(x+1,y) in STRAIGHT
  v=block(x,y-1) in STRAIGHT or block(x,y+1) in STRAIGHT
  return h and v
def guarded(x,y,b):
  # outer (convex) corner with a straight edge of 2+ pieces on one arm: a plaza corner
  if bin(b).count('1')!=1: return False
  for a,c in((1,0),(-1,0),(0,1),(0,-1)):
    s=block(x+a,y+c)
    if s in STRAIGHT and block(x+2*a,y+2*c)==s: return True
  return False
def render2(minrun,guard):
  im=Image.new('RGB',(W*T,H*T))
  for y in range(H+1):
    for x in range(W+1):
      b=block(x,y); pc=BASE[b]
      if b in DIAG:
        (dx,dy),=dirs(b)
        if runlen(x,y,b,dx,dy)>=minrun and not (guard and guarded(x,y,b)): pc=DIAG[b]
      im.paste(pc,(x*T-T//2,y*T-T//2))
  return im
Z=3;pad=20
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
ims=[("1  Now: run of 2+",render2(2,False)),("2  Run of 3+",render2(3,False)),("3  Run of 3+, a corner on a straight edge of 2+ stays round",render2(3,True))]
mw,mh=W*T*Z,H*T*Z
out=Image.new('RGB',(pad*2+mw,pad+(mh+34+pad)*3),(236,224,196));d=ImageDraw.Draw(out)
for i,(l,im) in enumerate(ims):
  y=pad+i*(mh+34+pad); d.text((pad,y),l,font=f,fill=(40,30,40)); out.paste(im.resize((mw,mh),Image.NEAREST),(pad,y+30))
out.save('joints.png'); print(out.size)
