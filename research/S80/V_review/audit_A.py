"""Independent S80-A metrology and frozen calibration audit, with order checks."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from common_audit import sha,load,close,holm
def canonical(x,cap):
 x=np.array(x,dtype='<f8',order='C');x[x==0]=0
 # use byte list and stable sorting, independent row index handling
 b=[a.tobytes() for a in x];ix=sorted(range(len(b)),key=lambda i:(hashlib.sha256(b[i]).digest(),b[i]))[:cap]
 return x[ix]
def dig(x):return sha(np.ascontiguousarray(x,dtype='<f8').tobytes())
def make(g,n=1024,m=9):
 d=g['d_true'];f=g['family'];rng=np.random.default_rng(g['seed'])
 if f=='uniform_linear':q=np.pad(rng.uniform(-1,1,(n,d)),((0,0),(0,m-d)))
 elif f=='student_linear':
  x=rng.standard_t(4,(n,d));A=np.diag(np.linspace(.5,1.5,d))+.55;q=np.pad(x@A,((0,0),(0,m-d)))
 elif f=='sphere':
  x=rng.normal(size=(n,d+1));x=x/np.linalg.norm(x,axis=1)[:,None];q=np.pad(x,((0,0),(0,m-d-1)))
 elif f=='quadratic_graph':
  x=rng.uniform(-1,1,(n,d));v=x@rng.normal(0,.7,(d,m-d));q=np.c_[x,v**2+.3*np.sin(v)]
 elif f=='separated_mixture':
  l=rng.random(n)<.35;x=rng.normal(size=(n,d))*np.where(l,.28,1.05)[:,None];q=np.pad(np.c_[x,4*l],((0,0),(0,m-d-1)))
 elif f=='anisotropic_sine_graph':
  x=rng.uniform(-1,1,(n,d))*np.geomspace(.28,2.0,d);v=x@rng.normal(0,1,(d,m-d));q=np.column_stack((x,.6*np.sin(v)+.15*np.cos(2*v)))
 else:raise ValueError(f)
 return (q@np.linalg.qr(rng.normal(size=(m,m)))[0])*float(rng.choice([.5,1.,3.,10.]))+rng.normal(0,.3,m)
def estimates(x,std):
 # all tested geometries ordinarily finite; actual raw coordinate threshold preserved.
 eps=np.finfo(float).eps;floor=64*eps*np.ptp(x,axis=0).max()
 if std:x=(x-x.mean(axis=0))/x.std(axis=0);floor=0
 d=cKDTree(x).query(x,k=11)[0][:,1:]
 d=d[np.all(np.isfinite(d),axis=1)&(d[:,0]>floor)]
 lg=np.log(d[:,-1,None]/d[:,:-1]);mean=np.mean(lg,axis=1);pool=lg.sum(axis=1)
 gv=mean[mean>64*eps*np.maximum(1,np.max(abs(lg),axis=1))]
 pg=pool[pool>64*eps*10]
 assert len(gv)>=5 and 2*len(gv)>len(mean) and len(pg)>=max(8,np.ceil(len(x)/2))
 return np.median(1/gv),9/pg.mean()
def design(row,n,k):
 if k=='affine':return [1,row['value']]
 x={'nominal_log':np.log(n/420),'used_log':np.log(row['used']/420),'inverse_used':420/row['used']}[k]
 return [1,row['value'],x]
def stat(v):
 r=np.random.default_rng(8008101);v=np.asarray(v);means=v[r.choice(len(v),size=(20000,len(v)),replace=True)].mean(axis=1)
 pv=(1+np.count_nonzero(np.mean(r.choice([-1.,1.],size=(19999,len(v)))*v,axis=1)>=v.mean()))/20000
 return v.mean(),np.quantile(means,[.025,.975]),pv
def run(b):
 p=load(b/'PROTOCOL_A.json');dev=load(b/'dev/groups.json');held=load(b/'held/groups.json');fit=load(b/'dev/fit.json');pred=load(b/'held/predictions.json');o=load(b/'held/order.json');s=load(b/'held/summary.json')
 for split,gs in [('DEV',dev),('HELD',held)]:
  q=p['split'][split];f=[(a,d) for a in q['families'] for d in p['dimensions'] for _ in range(q['groups_per_d_per_family'])]
  assert [(g['family'],g['d_true']) for g in gs]==f
  assert [g['seed'] for g in gs]==list(range(q['seed_first'],q['seed_first']+len(gs)))
 assert not {g['seed'] for g in dev}&{g['seed'] for g in held}
 count=0;maxerr=0.
 # verify per-method calibration coefficients independently on DEV
 for m,sets in fit.items():
  for k,r in sets.items():
   X=[];y=[]
   for g in dev:
    for v in g['views']:
     e=v['original'][m]
     if e['value'] is not None:X.append(design(e,v['n'],k));y.append(g['d_true'])
   X=np.array(X);y=np.array(y)
   rank=np.linalg.matrix_rank(X);coef=np.linalg.pinv(X)@y
   assert rank==r['rank'] and len(y)==r['n_views']
   if r['coef'] is None: assert rank<X.shape[1] or coef[1]<=0
   else:close(coef,r['coef'],atol=1e-9)
   count+=len(coef)+2
 # independent geometry and actual measures; all master digests and retained supports, all available factorized raw values.
 for g in dev+held:
  x=make(g);rng=np.random.default_rng(g['seed']+100000)
  for v in g['views']:
   n=v['n'];x0=x[:n];assert dig(x0)==v['cloud_sha256']
   caps={'full':canonical(x0,n),'stride':x0[::int(np.ceil(n/420))],'canon':canonical(x0,min(n,420))}
   assert dig(caps['full'])==v['full_digest'] and dig(caps['canon'])==v['canon_digest'];count+=3
   for key,pts in caps.items():
    for metric in ('raw','std'):
     vals=estimates(pts,metric=='std')
     for a,vv in zip(['median','pool'],vals):
      e=v['original'][key+'_'+metric+'_'+a]
      assert e['used']==len(pts);close(vv,e['value'],atol=1e-10)
      maxerr=max(maxerr,abs(vv-e['value']));count+=2
     if key=='full' and metric=='raw':
      e=v['original']['native_actual'];close(vals[0],e['value']);assert e['used']==n;count+=2
     if key=='stride' and metric=='std':
      e=v['original']['hist_actual'];close(vals[1],e['value']);assert e['used']==len(pts);count+=2
   for nm,q in [('reverse',x0[::-1]),('permute',x0[rng.permutation(n)])]:
    v2=v['orders'][nm];assert dig(canonical(q,min(n,420)))==v2['canon_digest']==v['canon_digest'];assert dig(canonical(q,n))==v2['full_digest']==v['full_digest']
    for m in ('canon_std_pool','canon_std_median'):assert v2[m]==v['original'][m];count+=2
    count+=2
 truth=np.array([g['d_true'] for g in held]);families=np.array([g['family'] for g in held]);ag={};av={};raw={}
 for m,r in fit.items():
  for k in ('raw',*r):
   vals=[]
   for g in held:
    rows=[]
    for v,pv in zip(g['views'],pred[str(g['seed'])]):
     n=v['n'];assert pv['n']==n;e=v['original'][m];actual=pv['predictions'][m][k]
     expected=e['value'] if k=='raw' else None if e['value'] is None or r[k]['coef'] is None else np.asarray(r[k]['coef'])@design(e,n,k)
     if expected is None:assert actual is None
     else:close(expected,actual)
     rows.append(np.nan if actual is None else float(actual));count+=1
    vals.append(rows)
   mat=np.array(vals);mask=np.isfinite(mat);err=abs(mat-truth[:,None]);loss=np.where(mask,err,2.)
   key=m+'|'+k;raw[key]=mat;av[key]=mask;ag[key]=loss.mean(axis=1);met=s['metrics'][key]
   close(met['mean_loss_refusal2'],loss.mean());close(met['coverage'],mask.mean());close(met['size_loss'],loss.mean(axis=0));close(met['d2_loss'],loss[truth==2].mean())
   if mask.any():close(met['available_mae'],err[mask].mean())
   else:assert met['available_mae'] is None
   for f in set(families):close(met['family_losses'][f],loss[families==f].mean())
   count+=9
 baseline='native_actual|inverse_used';candidate='canon_std_pool|inverse_used'
 contrasts=[(baseline,candidate,.05),('hist_actual|inverse_used',candidate,.05),(baseline,'full_std_pool|inverse_used',.05),('canon_std_pool|nominal_log',candidate,.02)]
 gs=[stat(ag[l]-ag[r]) for l,r,_ in contrasts]
 for i,((gain,ci,pv),ph,(l,r,margin)) in enumerate(zip(gs,holm([r[2] for r in gs]),contrasts),1):
  row=s['gates']['G'+str(i)];close(gain,row['gain']);close(ci,row['ci95']);close(pv,row['p']);close(ph,row['holm']);assert bool(ci[0]>margin and ph<=.05)==row['pass'];count+=6
 strata={f:families==f for f in set(families)}|{'d2':truth==2};guard=[]
 for f,mask in strata.items():
  gain,ci,pv=stat((ag[baseline]-ag[candidate])[mask]);row=s['gates']['G5']['strata'][f];close(ci,row['ci95']);close(gain,row['gain']);close(pv,row['p']);guard.append(ci[0]>-.05);count+=3
 assert all(guard)==s['gates']['G5']['pass'];cov=[]
 for f,mask in (strata|{'all':truth>0}).items():
  for m in (baseline,candidate):
   v=av[m][mask].mean();close(v,s['gates']['G6']['coverage'][f][m]);cov.append(v>=.95);count+=1
 assert all(cov)==s['gates']['G6']['pass']
 # exact canonical support + finite equal estimates; verify per-order diagnostic counts
 orderchecks=0
 for row in o:
  assert row['canonical_digest_equal'] and row['full_digest_equal']
  for m in ('canon_std_pool','canon_std_median'):
   assert row[m]['same_status'] and row[m]['raw_delta'] in (0.,None)
  orderchecks+=1
 assert orderchecks==len(held)*len(p['sizes'])*2
 for r in s['temporal_witness']:
  n=r['n'];stride=int(np.ceil(n/420));ix=np.arange(n)[::stride]
  assert r['stride']==stride and r['used']==len(ix) and r['historical_excluded_pairs']==int(np.sum(abs(ix[:,None]-ix[None,:])<=r['theiler']))
  assert r['full_excluded_pairs']==int(np.sum(abs(np.arange(n)[:,None]-np.arange(n)[None,:])<=r['theiler'])) and r['check'] and r['mask_exact']
  close(r['historical_lb'],r['independent_historical_lb']);count+=5
 assert s['gates']['G7']['pass']
 inside=np.isfinite(raw[candidate])&(abs(raw[candidate]-4)<=.25);q=truth==4
 row=s['gates']['G8'];assert row['true_d4_inside']==inside[q].sum() and row['true_d4_views']==inside[q].size and row['outside_d4_inside']==inside[~q].sum() and row['outside_d4_views']==inside[~q].size
 assert row['pass']==bool(inside[q].mean()>=.8 and inside[~q].mean()<=.05);count+=5
 return dict(checks=count+orderchecks*6,DEV=len(dev),HELD=len(held),method_calibrations=len(ag),predictions=len(held)*len(p['sizes'])*len(ag),geometric_estimate_max_abs_delta=maxerr,canonical_order_checks=orderchecks,gates={k:v['pass'] for k,v in s['gates'].items()},qualification='Known geometric support, not physical regime; permutation contract structural only')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bank',type=Path,required=True);print(json.dumps(run(p.parse_args().bank),indent=2))
