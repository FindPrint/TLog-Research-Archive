"""Recheck exact alternating-gap and Theiler examples using elementary geometry."""
import argparse, gzip, json, math, hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
R=json.load(gzip.open(HERE/'cells.json.gz','rt'))
checks=0
def ck(x):
 global checks
 checks+=1
 assert x
rows=[];theiler=[]
for r in R:
 if r['meta']['arm']!='analytic':continue
 e=r['meta']['epsilon'];n=r['n'];m=r['m'];W=r['W'];b=r['backend'];two=r['TwoNN']
 ck(r['support']['rank']==1)
 if e>=1e-4 and W==0:
   # endpoints have larger ratios; trimmed interior log(r2/r1)=log(1+e).
   if b=='native':
    nkeep=max(10,round(.9*n));v=-np.log(1-np.arange(1,nkeep+1)/(n+1))
   else:
    ranks=(np.arange(n)+.5)/n;keep=(ranks>=.1)&(ranks<=.9);v=-np.log1p(-ranks[keep])
   expected=float(np.mean(v)/np.log1p(e));actual=two['diag']['counterfactual_raw_unqualified'];rel=abs(expected-actual)/expected
   ck(rel<2e-9);rows.append(dict(m=m,backend=b,epsilon=e,expected=expected,diagnostic_raw=actual,qualified=two['value'],rel_error=rel))
 if e==0:
   # On the unquantized perfectly regular line, pairwise integer-index distances suffice;
   # global uniform scaling and identical columns cancel from all radius ratios.
   d=np.abs(np.arange(n)[:,None]-np.arange(n)[None,:]).astype(float)
   d[d<=W]=np.inf
   for lb in r['LevinaBickel']:
    k=lb['k'];q=np.sort(d,axis=1)[:,:k];logs=np.log(q[:,-1,None]/q[:,:-1]);sums=logs.sum(axis=1)
    if b=='native':expected=float(np.median((k-1)/sums))
    else:expected=float((k-1)/np.mean(sums))
    # Interior neighbors distances repeated in pairs at W+1,W+2,...
    shell=np.repeat(np.arange(W+1,W+math.ceil(k/2)+1),2)[:k]
    interior=float((k-1)/np.log(shell[-1]/shell[:-1]).sum())
    actual=lb['diag']['counterfactual_raw_unqualified'];err=abs(expected-actual)
    ck(err<1e-10)
    theiler.append(dict(m=m,backend=b,W=W,k=k,expected_exact_all_rows=expected,ideal_interior=interior,actual_raw=actual,qualified=lb['value'],abs_error=err))
# Pair same cloud row permutation; fixed equality tolerance, not output-driven.
D={(r['meta']['rep'],r['meta']['n_declared'],r['backend'],r['W'],r['meta']['order']):r for r in R if r['meta']['arm']=='order_control'}
order=[]
for b in ['native','f3']:
 for n in [144,512]:
  for W in ([0] if b=='native' else [0,2,8]):
   for method,k in [('TwoNN',0),('LevinaBickel',3),('LevinaBickel',10)]:
    changed=flips=0;diff=[]
    for rep in range(8):
     a,c=(D[(rep,n,b,W,o)] for o in ['original','permuted'])
     aa,cc=(a[method],c[method]) if method=='TwoNN' else (next(x for x in a[method] if x['k']==k),next(x for x in c[method] if x['k']==k))
     v,w=aa['value'],cc['value']
     changed+=int((v is None)!=(w is None) or (v is not None and w is not None and not np.isclose(v,w,rtol=1e-10,atol=1e-10)))
     flips+=int(aa['above_m']!=cc['above_m'])
     if v is not None and w is not None:diff.append(abs(v-w))
    if b=='native':ck(changed==0 and flips==0)
    order.append(dict(n=n,backend=b,W=W,field=method,k=k,pairs=8,change_count=changed,exceedance_flips=flips,max_abs=max(diff) if diff else None))
full=[]
for b in ['native','f3']:
 for W in ([0] if b=='native' else [0,2,8]):
  for method,k in [('TwoNN',0),('LevinaBickel',3),('LevinaBickel',10)]:
   ds=[r for r in R if r['meta']['arm']=='full_dim' and r['backend']==b and r['W']==W]
   fields=[r[method] if method=='TwoNN' else next(x for x in r[method] if x['k']==k) for r in ds]
   full.append(dict(backend=b,W=W,field=method,k=k,n_cells=len(ds),available=sum(f['value'] is not None for f in fields),over_m=sum(f['above_m'] for f in fields)))
# Verify the detailed extreme case with available dimensional conflict, no quantization.
r=R[969]; ck(r['meta']['family']=='circle' and r['meta']['quantization']==0 and r['support']['rank']==2 and r['m']==6 and r['TwoNN']['value']>100)
ck(r['TwoNN']['diag']['log_ratio']['median']*6>=.05)
result=dict(check_count=checks,analytic_twonn=rows,analytic_uniform_lb=theiler,order_permutation=order,full_dim_reference=full,
            analytic_max_rel_error=max(x['rel_error'] for x in rows),
            analytic_lb_max_abs_error=max(x['abs_error'] for x in theiler),
            extreme_circle=dict(meta=r['meta'],qualified_twonn=r['TwoNN']['value'],diag=r['TwoNN']['diag'],support=r['support'],m=r['m'],W=r['W'],backend=r['backend']),
            parent_cells_sha256=hashlib.sha256((HERE/'cells.json.gz').read_bytes()).hexdigest())
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=HERE/'analytic_results.json');args=ap.parse_args()
args.out.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
print('analytic checks',checks, 'max err',result['analytic_max_rel_error'],result['analytic_lb_max_abs_error'])
