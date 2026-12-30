"""Purely descriptive post-freeze atlas; no screening, significance or causal claims."""
import json,itertools
import numpy as np
import run
rows=json.loads((run.HERE/'HELD.json').read_text())
out={}
# Each ordered source–destination pair across every pair of roles; same-estimator
# paths retained too. Count sign transitions across worlds, never average anchors.
for family in sorted(set(r['family'] for r in rows)):
 for state in run.STATES:
  subset=[r for r in rows if r['family']==family and r['state']==state]
  for horizon in ('SEQUENTIAL','NESTED'):
   ts=(('EARLY','MIDDLE'),('MIDDLE','MICRO')) if horizon=='SEQUENTIAL' else (('MICRO','MESO'),('MESO','MACRO'))
   v={role:np.array([[[run.typed_numeric(r['batteries'][role][b],k)-run.typed_numeric(r['batteries'][role][a],k) for k in run.NUM] for a,b in ts] for r in subset]) for role in run.ROLES}
   # 4x4 role directions x 28x28 fields; even self path retained.
   for ra,rb in itertools.product(run.ROLES,repeat=2):
    a,b=v[ra][:,0],v[rb][:,1]
    counts=np.zeros((28,28,10),dtype=int)
    ia,ib=np.where(np.isfinite(a),np.sign(a)+1,3.).astype(int),np.where(np.isfinite(b),np.sign(b)+1,3.).astype(int)
    for x,y in zip(ia,ib):
     code=np.where((x[:,None]==3)|(y[None,:]==3),9,x[:,None]*3+y[None,:])
     counts[np.arange(28)[:,None],np.arange(28)[None,:],code]+=1
    assert np.all(counts.sum(2)==len(subset))
    out['|'.join([family,state,ra,rb,horizon])]=counts.tolist()
run.write('ATLAS_DESCRIPTIVE.json',{'scope':'post_freeze_descriptive_unregistered; directed signed changes (first transition source then second transition destination); nested scales are not time lead; not causal or alert','dimensions':['source_estimator','destination_estimator','category'],'fields':run.NUM,'categories':['-1,-1','-1,0','-1,+1','0,-1','0,0','0,+1','+1,-1','+1,0','+1,+1','UNAVAILABLE'],'number_strata':len(out),'counts':out})
print(len(out),'strata;',28**2,'ordered field paths per stratum')
