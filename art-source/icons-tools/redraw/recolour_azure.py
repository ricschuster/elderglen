import sys,glob,os,shutil
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import px, numpy as np
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..') + '/'
T=['icon-axe-t4','icon-hoe-t4','icon-pickaxe-t4','icon-can-t4','icon-good-hearthsilver-sling','icon-good-hearthsilver-rolling-pin','icon-good-hearthsilver-switch','icon-good-hearthwell-rod']
M=['icon-hearthsilver-ore','icon-hearthsilver-bar']
files=[R+'icons-tools/'+t+'.png' for t in T]+[R+'icons-minerals/'+t+'.png' for t in M]
sage=[px.INDEX_OF[('sage',s)] for s in range(5)]
az=[px.INDEX_OF[('azure',s)] for s in range(5)]
lut=np.arange(256,dtype=np.uint8)
for a,b in zip(sage,az): lut[a]=b
# roundtrip
p='art-source/build/rt5/rt.png'
px.write_indexed(px.read_indexed(files[0]),p)
print('roundtrip identical',open(p,'rb').read()==open(files[0],'rb').read())
if sys.argv[1]=='scan':
  for f in sorted(glob.glob(R+'icons-tools/*.png')):
    i=px.read_indexed(f); n=int(np.isin(i,sage).sum())
    if n and f not in files: print('other sage',os.path.basename(f),n)
  for f in files:
    i=px.read_indexed(f); print(os.path.basename(f),'sage',int(np.isin(i,sage).sum()),'azure',int(np.isin(i,az).sum()),sorted({px.RAMP_OF[v] for v in set(i.flatten().tolist()) if v}))
else:
  bd='art-source/build/rt5/before/'; os.makedirs(bd,exist_ok=True)
  for f in files:
    shutil.copy(f,bd+os.path.basename(f)); i=px.read_indexed(f); px.write_indexed(lut[i],f)
  bg=(232,200,150)
  def tile(f):
    a=px.to_rgba(px.read_indexed(f)); im=Image.fromarray(a).convert('RGBA')
    c=Image.new('RGBA',im.size,bg+(255,)); c.alpha_composite(im); return c.resize((64,64),Image.NEAREST)
  W=Image.new('RGB',(64*len(files),64*2+80),bg)
  for k,f in enumerate(files):
    W.paste(tile(bd+os.path.basename(f)),(64*k,0)); W.paste(tile(f),(64*k,64))
  for k,n in enumerate(['icon-axe-t1','icon-axe-t2','icon-axe-t3','icon-axe-t4']):
    W.paste(tile(R+'icons-tools/'+n+'.png'),(64*k,128+8))
  W.save('art-source/build/rt5/montage.png')
