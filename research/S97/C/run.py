"""S97-C: partial orders, budget-constrained pair acquisition (synthetic)."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import json, hashlib, argparse
from pathlib import Path
from itertools import permutations, combinations
from fractions import Fraction
N=6; K=4
P=np.array(list(permutations(range(N))),dtype=int)
pos=np.argsort(P,axis=1)
edges=list(e for e in combinations(range(N),2) if e!=(0,N-1))
B=np.array([pos[:,a]<pos[:,b] for a,b in edges],dtype=float).T
Y=(pos[:,0]<pos[:,N-1]).astype(float)
FAMILIES={'DEV':['uniform','biased','known_noise','declared_invalid'],
 'CAL':['uniform','biased','known_noise','declared_invalid'],
 'HELD':['uniform','rank_mixture','collider','known_noise','hidden_flip','hidden_confounded','declared_invalid']}
METHODS=['TARGET_GREEDY','ORDER_GREEDY','FIXED_BRIDGE','FIXED_CHAIN','RANDOM']
SEEDS={'DEV':97111,'CAL':97222,'HELD':97333}
PER={'DEV':48,'CAL':64,'HELD':96}
def choose_family_indices(rng,fam):
    if fam=='uniform' or fam=='known_noise' or fam=='hidden_flip' or fam=='declared_invalid':
        return int(rng.integers(len(P)))
    if fam=='biased': return int(rng.choice(np.where((pos[:,1]<pos[:,2]))[0]))
    if fam=='rank_mixture':
        pool=np.where(pos[:,1]<pos[:,3])[0] if rng.random()<.65 else np.where(pos[:,1]>pos[:,3])[0]
        return int(rng.choice(pool))
    if fam=='collider':
        a=pos[:,0]<pos[:,2];b=pos[:,5]<pos[:,2]
        return int(rng.choice(np.where(a!=b)[0]))
    if fam=='hidden_confounded':
        return int(rng.choice(np.where(pos[:,1]<pos[:,3])[0]))
    raise ValueError(fam)
def build(part):
 r=np.random.default_rng(SEEDS[part]); worlds=[]
 for f in FAMILIES[part]:
  for i in range(PER[part]):
   ix=choose_family_indices(r,f);truth=B[ix].astype(int)
   declared=.12 if f=='known_noise' else 0.
   sensed=truth.copy()
   if f=='known_noise':sensed^=(r.random(len(edges))<declared).astype(int)
   if f=='hidden_flip':sensed^=1
   if f=='hidden_confounded':
    # Operator polarity depends on an omitted latent common context.
    if pos[ix,1]<pos[ix,3]:sensed^=1
   worlds.append({'id':f+':'+str(i),'family':f,'perm':ix,'target':int(Y[ix]),'obs':sensed.tolist(),'noise':declared,'qualified':f!='declared_invalid','random_order':r.permutation(len(edges)).tolist()})
 return worlds
def select(w, used, q, method, world):
 # q is uniformly initialized and normalized conditional likelihood, not a calibrated probability under model misspecification.
 avail=[i for i in range(len(edges)) if i not in used]
 if method.startswith('FIXED'):
  path=[(0,1),(1,5),(0,2),(2,5)] if method=='FIXED_BRIDGE' else [(0,1),(1,2),(2,3),(3,5)]
  return edges.index(path[len(used)])
 if method=='RANDOM':return next(i for i in world['random_order'] if i in avail)
 eta=world['noise']; l=eta+(1-2*eta)*B[:,avail]
 p=q@l
 if method=='ORDER_GREEDY':score=p*(1-p)
 else:
  y=float(q@Y);num=(q*Y)@l
  score=np.zeros(len(avail))
  valid=(p>1e-14)&(p<1-1e-14)
  score[valid]=(num[valid]-p[valid]*y)**2/(p[valid]*(1-p[valid]))
 return avail[int(np.argmax(np.round(score,14)))]
def evaluate(world,method):
 if not world['qualified']: return {'status':'REFUSED_DECLARED','p':None,'cert':False,'order':False,'queries':[]}
 q=np.full(len(P),1/len(P));used=[]; trace=[]
 for k in range(K):
  e=select(q,used,q,method,world);used.append(e);val=world['obs'][e]
  like=world['noise']+(1-2*world['noise'])*(B[:,e]==val)
  norm=float(q@like)
  if norm<=1e-15: return {'status':'REFUSED_INCONSISTENT','p':None,'cert':False,'order':False,'queries':trace}
  q=q*like/norm
  trace.append({'edge':list(edges[e]),'observed':val,'compatible':int(np.count_nonzero(q))})
 p=float(q@Y);cert=bool(world['noise']==0 and (p<1e-14 or p>1-1e-14))
 return {'status':'AVAILABLE','p':p,'cert':cert,'order':bool(np.count_nonzero(q)==1),'queries':trace}
def stats(rows,method):
 v=[r for r in rows if r[method]['p'] is not None];n=len(rows);k=len(v)
 cert=[r for r in v if r[method]['cert']]
 err=lambda r:int(r[method]['p']>=.5)!=r['target']
 return {'n':n,'available':k,'brier':float(np.mean([(r[method]['p']-r['target'])**2 for r in v])) if k else None,
 'errors':sum(err(r) for r in v),'certificates':len(cert),'wrong_certificates':sum(err(r) for r in cert),'complete_orders':sum(r[method]['order'] for r in v)}
def main():
 a=argparse.ArgumentParser();a.add_argument('--part',choices=SEEDS,required=True);a.add_argument('--out',required=True);z=a.parse_args()
 worlds=build(z.part); rows=[]
 for world in worlds:
  rows.append({**world,**{m:evaluate(world,m) for m in METHODS}})
 families={f:{m:stats([r for r in rows if r['family']==f],m) for m in METHODS} for f in FAMILIES[z.part]}
 nominal=[r for r in rows if r['family'] in ('uniform','biased','known_noise','rank_mixture','collider')]
 # Group is one world; paired independent bootstrap for margins on nominal rows, no fitting to HELD.
 comparisons={}; rng=np.random.default_rng(97001)
 for b in METHODS[1:]:
  arows=[r for r in nominal if r['TARGET_GREEDY']['p'] is not None and r[b]['p'] is not None]
  diff=np.array([(r[b]['p']-r['target'])**2-(r['TARGET_GREEDY']['p']-r['target'])**2 for r in arows])
  boots=diff[rng.integers(0,len(diff),size=(10000,len(diff)))].mean(axis=1)
  comparisons[b]={'paired_n':len(diff),'mean_gain':float(diff.mean()),'ci99':[float(x) for x in np.quantile(boots,[.005,.995])]}
 nominal_summary={m:stats(nominal,m) for m in METHODS}
 gates={f'gain_{m}':v['mean_gain']>=.02 and v['ci99'][0]>0 for m,v in comparisons.items()}
 gates.update({'nominal_zero_wrong_certificates':nominal_summary['TARGET_GREEDY']['wrong_certificates']==0,
 'hidden_max_wrong_cert_rate':all(families[f]['TARGET_GREEDY']['wrong_certificates']<=.05*PER[z.part] for f in FAMILIES[z.part] if f.startswith('hidden')),
 'declared_invalid_refused':families['declared_invalid']['TARGET_GREEDY']['available']==0,'no_direct_target':all((0,5)!=tuple(x['edge']) for r in rows for m in METHODS for x in r[m]['queries'])})
 out={'partition':z.part,'families':families,'nominal':nominal_summary,'comparisons':comparisons,'gates':gates,'rows':rows,'contract':'direct target edge forbidden; prior uniform; no causal claim'}
 Path(z.out).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
