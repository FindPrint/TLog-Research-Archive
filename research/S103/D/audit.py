"""Independent structural, acquisition and image audit on frozen outputs."""
import pathlib,hashlib,json,collections,math
import numpy as np
from PIL import Image
from generate import world,W,F
P=pathlib.Path(__file__).resolve().parent
def load(p):return json.loads((P/p).read_text())
hashes=load('IMAGE_HASHES.json');checks=0
def check(x):
 global checks
 assert x
 checks+=1
color={(50,180,80):0,(245,245,245):1,(255,174,20):2,(80,80,80):3,(180,60,220):4,(40,140,240):5,(15,220,210):6,(220,180,20):7,(170,110,80):8,(0,0,0):9}
counts=collections.Counter();replays=[]
for part,n in [('DEV',20),('CAL',20),('HELD',24)]:
 rows=load(part+'.json');check(len(rows)==6*n)
 for i in range(n):
  rr=[r for r in rows if r['world']==i]
  for y in (0,1):
   by={r['variant']:r for r in rr if r['state']==y};check(set(by)=={'CLEAN','DECLARED','HIDDEN'})
   a,b,c=[by[v] for v in ('CLEAN','DECLARED','HIDDEN')]
   check(a['roles'][1:]==b['roles'][1:]==c['roles'][1:])
   check(not a['declared_gap'] and b['declared_gap'] and not c['declared_gap'])
   for r in [a,b,c]:
    for role in r['roles']:
     check([q['w'] for q in role]==list(W))
     for q in role:check(set(q['fields'])==set(F))
   # Declared gap is present in every target horizon; 29 fields refused.
   for q in b['roles'][0]:
    check(q['stats'][-1]==0)
    check(all(v['status']=='REFUSED_PREFLIGHT' for v in q['fields'].values()))
 # first complete world precisely replayed each independent partition.
 v=world((part,0));check(v==[r for r in rows if r['world']==0]);replays.append(part+':0')
 for r in rows:
  imgpath='images/'+part+f"/{r['world']:02d}_{r['state']}_{r['variant']}.png"
  p=P/imgpath;check(hashlib.sha256(p.read_bytes()).hexdigest()==hashes[imgpath])
  im=np.asarray(Image.open(p));check(im.shape==(58,153,3))
  for u,k in enumerate(F):
   for j in range(9):
    tile=im[2*u:2*u+2,17*j:17*j+17]
    status=color[tuple(tile[1,0])];check(all(tuple(a)==tuple(tile[1,0]) for a in tile[1]))
    check(tuple(tile[0,8])==(105,105,105))
    neg=sum(tuple(a)==(230,70,40) for a in tile[0,:8]);pos=sum(tuple(a)==(30,190,245) for a in tile[0,9:])
    check(not (neg and pos));check(tuple(tile[0,0]) in ((0,0,0),(230,70,40)));check(tuple(tile[0,-1]) in ((0,0,0),(30,190,245)))
    if r['variant']=='DECLARED' and j<3:check(status==(9 if k=='SpectralRegime' else 3) and neg==pos==0)
    if k=='SpectralRegime':check(status>=5 and neg==pos==0)
    counts[(part,status)]+=1
check(len(hashes)==384)
out={'passed':checks,'total':checks,'world_replays':replays,'rendered_images':len(hashes),'decoded_status_counts':{f'{k[0]}:{k[1]}':v for k,v in sorted(counts.items())}}
(P/'AUDIT.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
