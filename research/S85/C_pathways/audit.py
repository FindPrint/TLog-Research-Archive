#!/usr/bin/env python3
"""Independent audit from frozen artifacts; does not import run.py or TLog."""
import argparse, gzip, json, math, pathlib, collections
import numpy as np
def read(p):
 with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f:return json.load(f)
def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def c7(fields, stats):
 return max((abs((fields[k]['value']-m)/s) for k,(m,s) in stats.items() if num(fields[k]['value'])),default=None)
def pval(z,cal):
 a=[x for x in cal if num(x)]
 return (1+sum(x>=z for x in a))/(1+len(a)) if num(z) else None
def record(g,h,nt):
 o={}
 for c in ('x','y'):
  z=g['views'][h][c]; f=z['fields']; o.update({c+'/s/'+k:x for k,x in z['simple'].items()});o.update({c+'/f/'+k:x['value'] for k,x in f.items()})
  ns=nt[h+'/'+c]; a=c7(f,ns['stats']);o.update({c+'/null_score':a,c+'/null_rank':pval(a,ns['cal']),c+'/availability':sum(x['value'] is not None for x in f.values())/29})
 o.update({'cross/s/'+k:x for k,x in g['views'][h]['cross'].items()});return o
def vector(o,defs):
 X=[]
 for k,t,v in defs:
  val=o[k]
  if t=='cat':X.append(float(val==v))
  elif t=='mask':X.append(float(val is None))
  else:X.append(max(-10,min(10,(val-v[0])/v[1])) if num(val) else 0.)
 return X
def prob(X,m):
 z=[X[k] for k in m['idx']]
 z.extend(max(-10,min(10,X[a]*X[b])) for a,b in m['pairs'])
 q=max(-40,min(40,m['intercept']+math.fsum(a*b for a,b in zip(z,m['beta']))));return 1/(1+math.exp(-q))
ap=argparse.ArgumentParser();ap.add_argument('root');a=ap.parse_args();p=pathlib.Path(a.root)
fit=read(p/'dev/fit.json.gz');dev=read(p/'dev/dev.json.gz');cal=read(p/'dev/nullcal.json.gz');nd=read(p/'dev/nulldev.json.gz');g=read(p/'held/held.json.gz');nh=read(p/'held/nullheld.json.gz');pr=read(p/'held/predictions.json.gz');su=read(p/'held/summary.json')
H={'micro':64,'meso':112,'macro':176}; assert [len(x) for x in (dev,nd,cal,g,nh)]==[96,24,48,96,64];ids=[x['id'] for t in (dev,nd,cal,g,nh) for x in t];assert len(ids)==len(set(ids))
nfields=0; bad=collections.Counter(); modes=collections.Counter()
for t in (dev,nd,cal,g,nh):
 for x in t:
  for h,n in H.items():
   m=x['mode'][n-1];truth={'nonlin':int(m in 'SKBQH'),'chaos':int(m=='Q'),'critical':int(m=='K'),'mixed':int((m in 'SKBQH')!=x['response_nonlinear']),'confined_chaos':int(m=='Q')}
   assert all(x['labels'][k][h]==v for k,v in truth.items())
   assert x['views'][h]['n_acquired']==2*n
   for c in ('x','y'):
    z=x['views'][h][c];assert z['support']==[0,n] and len(z['fields'])==29
    for k,v in z['fields'].items():
     assert v['physical_qualification']!='CERTIFIED'
     nfields+=1
     if t is g and v['value'] is None:bad[k]+=1
  for a,n in H.items():
   for b,m in H.items():
    if n<m:assert x['transitions'][a+'/'+b]==int(len(set(x['mode'][n-1:m]))>1)
maxerr=0.;count=0;scorecount=0
for h,r in fit['fit'].items():
 X=[vector(record(x,h,fit['null']),r['defs']) for x in g]
 for k,m in r['models'].items():
  b,lab,k2=k.split('/',2); key=h+'/'+k; vals=[prob(v,m) for v in X]; pred=pr[key]
  maxerr=max(maxerr,max(abs(a-b) for a,b in zip(vals,pred))); count+=len(vals)
  y=[x['transitions'][h+'/'+b] if lab=='transition' else x['labels'][lab][b] for x in g]
  assert abs(math.fsum((a-b)**2 for a,b in zip(pred,y))/len(y)-su['scores'][key]['brier'])<1e-13
  assert sum((a>=.5)!=b for a,b in zip(pred,y))==su['scores'][key]['errors'];scorecount+=1
assert maxerr<1e-12
for x,r in zip(nh,su['null']):
 vv=[c7(x['views'][h][c]['fields'],fit['null'][h+'/'+c]['stats']) for h in H for c in ('x','y')]; q=pval(max(vv),fit['null']['global']);assert q==r['p'] and (q<=.05)==r['alert']
assert all(x['same'] and len(set(x['truth']))==2 and all(a[0]==a[1] for a in x['predictions'].values()) for x in su['aliases'])
r=np.random.default_rng(np.random.SeedSequence([850397,0,0])); pg=[]
for q in su['gates'][:5]:
 a,b=q['baseline'],q['candidate']; x,y,l,_=a.split('/',3)
 yy=np.array([z['transitions'][x+'/'+y] if l=='transition' else z['labels'][l][y] for z in g])
 d=(np.array(pr[a])-yy)**2-(np.array(pr[b])-yy)**2
 boot=d[r.integers(96,size=(10000,96))].sum(1)/96
 ci=np.quantile(boot,[.025,.975]); cnt=int(sum(np.sum(d*r.choice([-1,1],size=(10000,96)),axis=1)/96>=np.sum(d)/96))
 assert np.allclose(ci,q['CI'],atol=1e-14,rtol=0) and (cnt+1)/10001==q['p']
 assert abs(d.mean()-q['gain'])<1e-14
 pg.append(q['p'])
 adj=1.
 assert q['holm']==1 and not q['pass']
assert min(pg)*5>1.
print(json.dumps({'checks':'PASS','gate_bootstrap_and_permutations':5,'field_records':nfields,'held_missing':dict(bad),'independent_predictions':count,'max_probability_delta':maxerr,'scores_recomputed':scorecount,'null_ranks':len(nh),'alias_pairs':len(su['aliases'])},indent=2))
