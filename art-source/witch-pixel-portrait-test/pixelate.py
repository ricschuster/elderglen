import colorsys
from PIL import Image
src=Image.open('/home/richard/Projects/elderglen/public/art/witch-portrait.png').convert('RGBA')
box=(50,30,350,330)
crop=src.crop(box); crop.save('b0_crop.png')
N=64
small=crop.resize((N,N),Image.LANCZOS); sp=small.load()
# material map
T=None
def mat(r,g,b,a,y):
  if a<110: return T
  h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255); h*=360
  if v<0.40: return 'ink'
  if 170<=h<=260 and s>=0.12: return 'blue'
  if 38<=h<70 and s>=0.25: return 'gold'
  if (h<38 or h>340) and s>=0.30: return 'hair'
  if (h<45 or h>340) and s>=0.10 and v>0.68: return 'skin'
  return 'grey' if v>0.55 else 'ink'
M=[[mat(*sp[x,y],y) for x in range(N)] for y in range(N)]
# 3x3 majority filter, twice, keeps ink only where it has ink neighbours
for _ in range(2):
  M2=[row[:] for row in M]
  for y in range(N):
    for x in range(N):
      nb=[M[y+dy][x+dx] for dy in(-1,0,1) for dx in(-1,0,1) if 0<=x+dx<N and 0<=y+dy<N]
      best=max(set(nb),key=nb.count)
      if nb.count(M[y][x])<=2: M2[y][x]=best
  M=M2
R={'blue':[(34,48,104),(46,84,160),(70,128,206),(120,178,234)],
   'hair':[(140,58,44),(206,104,44),(240,152,62),(250,200,112)],
   'skin':[(168,106,96),(212,150,124),(238,194,162),(250,224,194)],
   'grey':[(66,70,98),(108,114,140),(156,160,178),(202,204,212)],
   'gold':[(146,104,34),(210,168,52),(242,214,96),(250,240,168)],
   'ink':[(46,34,52)]*4}
# tone by luminance quartile inside each material
import statistics
from PIL import ImageFilter
soft=small.filter(ImageFilter.GaussianBlur(0.9)); sp2=soft.load()
lum=lambda c:0.3*c[0]+0.59*c[1]+0.11*c[2]
vals={}
for y in range(N):
  for x in range(N):
    m=M[y][x]
    if m: vals.setdefault(m,[]).append(lum(sp2[x,y]))
cut={m:[sorted(v)[int(len(v)*q)] for q in(0.2,0.55,0.88)] for m,v in vals.items()}
TT=[[None]*N for _ in range(N)]
for y in range(N):
  for x in range(N):
    m=M[y][x]
    if not m: continue
    l=lum(sp2[x,y]); t=sum(l>c for c in cut[m])
    if (x>0 and y>0 and M[y-1][x-1] is None) and t<3: t+=1
    TT[y][x]=t
# tone cleanup: a lone tone takes its neighbours' most common tone in the same material
for _ in range(2):
  T2=[r[:] for r in TT]
  for y in range(N):
    for x in range(N):
      m=M[y][x]
      if not m: continue
      nb=[TT[y+dy][x+dx] for dx,dy in((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+dx<N and 0<=y+dy<N and M[y+dy][x+dx]==m]
      if nb and TT[y][x] not in nb: T2[y][x]=max(set(nb),key=nb.count)
  TT=T2
# hand pass on the face: even skin, lit top left, shade to the right and under the brim
FX=range(13,44); FY=range(30,52)
for y in FY:
  for x in FX:
    if M[y][x] in('skin','ink') and 14<=x<=41 and 31<=y<=50:
      M[y][x]='skin'
      t=2
      if y<=32 or x>=39: t=1
      elif x<=22 and y<=39: t=3
      TT[y][x]=t
out=Image.new('RGBA',(N,N)); op=out.load()
for y in range(N):
  for x in range(N):
    m=M[y][x]
    if m: op[x,y]=R[m][TT[y][x]]+(255,)
INK=(46,34,52,255); WHITE=(252,246,236,255); BLUSH=(236,150,140,255); TONGUE=(214,96,96,255); LID=(120,70,64,255)
def put(pts,c):
  for x,y in pts: op[x,y]=c
for ex in(17,32):
  put([(ex+i,y) for i in range(4) for y in range(35,40) if not ((i in(0,3)) and y in(35,39))],INK)
  put([(ex+1,36)],WHITE); put([(ex+2,39)],(70,60,96,255))
  put([(ex+i,34) for i in range(4)],LID)
put([(16,41),(17,41),(36,41),(37,41)],BLUSH)
put([(x,44) for x in range(24,30)],INK)
put([(23,45),(30,45)],INK); put([(x,45) for x in range(24,30)],WHITE)
put([(23,46),(30,46)],INK); put([(x,46) for x in range(24,30)],TONGUE)
put([(x,47) for x in range(24,30)],INK)
put([(27,40),(27,41)],R['skin'][1]+(255,))
# outer outline in the darkest tone of the thing, deeper still; not along the bottom crop edge
o=out.copy(); oo=o.load()
for y in range(N):
  for x in range(N):
    m=M[y][x]
    if not m or m=='ink': continue
    edge=any((0<=x+dx<N and 0<=y+dy<N and M[y+dy][x+dx] is None) or (x+dx<0 or x+dx>=N or y+dy<0) for dx,dy in((1,0),(-1,0),(0,1),(0,-1)))
    if edge:
      r,g,b=R[m][0]; oo[x,y]=(int(r*.7),int(g*.7),int(b*.75),255)
o.save('b1_auto.png')
open('b1_matmap.txt','w').write('\n'.join(''.join({'blue':'B','hair':'H','skin':'s','grey':'g','gold':'Y','ink':'#',None:'.'}[c] for c in row) for row in M))
S=320;pad=16
sheet=Image.new('RGBA',(pad+(S+pad)*2,S+2*pad),(236,224,196,255))
sheet.alpha_composite(crop.resize((S,S),Image.LANCZOS),(pad,pad))
sheet.alpha_composite(o.resize((S,S),Image.NEAREST),(pad*2+S,pad))
sheet.save('b_sheet.png')
