"""Post-freeze invariant: fresh feature source lists versus JSON-loaded fit order."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import run,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
F=json.loads((R/'FIT.json').read_text());ref=json.loads((R/'NULL_LIBRARY.json').read_text())
train=run.load('train');cal=run.load('cal');fresh=run.variants();maxgap=0.;prob_gap=0.;n=0;calp={}
for hi,h in enumerate(run.H):
 pt=run.pack(train,hi,ref);pc=run.pack(cal,hi,ref,pt['levels'])
 for fi,f in enumerate(run.H):
  key=f'{h}:{f}';calp[key]={}
  for name,o in F['models'][key].items():
   a,w=run.matrix(pt,fresh[name]);b,v=run.matrix(pt,o['variant']);assert np.array_equal(a,b,equal_nan=True) and np.array_equal(w,v)
   c,wc=run.matrix(pc,fresh[name]);e,ve=run.matrix(pc,o['variant']);assert np.array_equal(c,e,equal_nan=True) and np.array_equal(wc,ve)
   mu,sd,g=run.prep(a);assert np.array_equal(mu,o['mu']) and np.array_equal(sd,o['sd']) and np.array_equal(g,o['good']) and np.array_equal(w,o['w']) and pt['levels']==o['levels']
   z=run.trans(a,mu,sd,g,w);zc=run.trans(c,mu,sd,g,w);cache={};freshfit=[run.ridge(z,pt['Y'][:,fi,j],cache) for j in range(len(run.A))]
   for x,y in zip(freshfit,o['models']):
    assert x['status']==y['status'] and x['n']==y['n'];gap=max(abs(np.asarray(x['beta'])-np.asarray(y['beta'])),default=0)
    maxgap=max(maxgap,float(gap),abs(x['bias']-y['bias']),abs(x['df']-y['df']));assert gap<1e-12 and abs(x['bias']-y['bias'])<1e-12
   aa=run.pred(freshfit,zc);bb=run.pred(o['models'],run.trans(e,o['mu'],o['sd'],o['good'],o['w']))
   assert np.allclose(aa,bb,atol=1e-12,rtol=0,equal_nan=True);prob_gap=max(prob_gap,float(np.nanmax(abs(aa-bb))))
   calp[key][name]=bb[:,-1];n+=1
keys,ix=run.groups(pc['ids']);sel=np.array([k[2]<3 for k in keys])
for name in fresh:
 a=run.mx(np.nanmax(np.stack([z[name] for z in calp.values()]),axis=0),ix)[sel]
 assert np.array_equal(a,F['calmax'][name])
run.write(R/'ORDER_AUDIT.json',{'grid_models':n,'coefficients_and_preprocessing_max_delta':maxgap,'CAL_probability_max_delta':prob_gap,'CAL_max_scores_exact_models':len(fresh),'status':'PASS','note':'Fresh source lists and reloaded sorted JSON objects give identical feature columns/weights and all sealed CAL scores. No HELD changed.'})
print('order audit',n,maxgap,prob_gap,len(fresh))
