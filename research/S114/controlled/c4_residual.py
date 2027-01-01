"""After inspecting R1: same worlds, affine residual C4 fairness check. Exploratory."""
import controlled as c
import numpy as np,math,collections
s=c.s
def get(split,i):
 g=np.random.default_rng(1140400+split*100000+i);z0=g.normal(size=1024);z1=g.normal(size=1024);base=c.ar(.45,1,z0)
 b=c.ar(.9,1,z1);arms={'PHYS':b,'PHYS_EQUALVAR':c.ar(.9,math.sqrt((1-.9**2)/(1-.45**2)),z1),'NOISE':c.ar(.45,math.sqrt((1-.45**2)/(1-.9**2)),z1),'DRIFT':c.ar(.45,1,z1)+np.linspace(-4,4,512),'SHAM':c.ar(.45,1,z1),'FILTER':c.ar(.9,1,z1)}
 assert np.array_equal(b,arms['FILTER'])
 out={}
 for n in c.N:
  a=c.sd.metrics(base[-n:],1.);d={}
  for arm,v in arms.items():
   t=c.sd.metrics(v[-n:],1.)
   d[arm]={k:s.diff(t[k],a[k]) for k in a if k.startswith('resid:')}
  assert d['PHYS']==d['FILTER'];out[n]=d
 return out
D=[get(0,i) for i in range(24)];H=[get(1,i) for i in range(32)]
records=[];checks=0
for n in c.N:
 for k in D[0][n]['PHYS']:
  a=[v[n]['PHYS'][k] for v in D if s.num(v[n]['PHYS'][k])];b=[v[n]['SHAM'][k] for v in D if s.num(v[n]['SHAM'][k])]
  direction=None;threshold=None
  if min(len(a),len(b))>=18:
   med=float(np.median(a));floor=32*math.ulp(max(abs(med),max(map(abs,a)),1e-300))
   if abs(med)>floor:direction=int(np.sign(med));threshold=max(0.,float(np.quantile(direction*np.array(b),.95)))
  hits={arm:sum(s.num(v[n][arm][k]) and direction is not None and direction*v[n][arm][k]>threshold for v in H) for arm in c.ARMS}
  assert hits['PHYS']==hits['FILTER'];checks+=1
  good=direction is not None and hits['PHYS']>=24 and hits['PHYS_EQUALVAR']>=24 and max(hits[x] for x in ('NOISE','DRIFT','SHAM'))<=3
  records.append({'scale':n,'metric':k,'direction':direction,'threshold':threshold,'hits':hits,'passes_excluding_alias':bool(good)})
res={'status':'POST_HELD_FAIRNESS_RESIDUAL_C4','checks':checks,'pass_counts_excluding_alias':sum(x['passes_excluding_alias'] for x in records),'pass_with_alias':0,'fields':records}
s.dump(c.H/'c4_residual.json',res)
print(res['pass_counts_excluding_alias'])
