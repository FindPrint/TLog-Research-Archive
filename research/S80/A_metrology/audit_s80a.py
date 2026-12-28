"""Independent source reconstruction/metric/score checks; no monolith calls."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
A=Path(__file__).resolve().parent
def read(path):return json.loads((A/path).read_text())
def digest(x):return hashlib.sha256(np.asarray(x,dtype='<f8',order='C').tobytes()).hexdigest()
P=read('PROTOCOL_A.json');EPS=np.finfo(float).eps;K=10;CAP=420
F=read('dev/fit.json')
checks=0;maxdiff={}
def ok(t):
 global checks
 assert t
 checks+=1
def close(a,b,kind,tol=1e-10):
 if a is None or b is None:ok(a is b);return
 delta=abs(float(a)-float(b));maxdiff[kind]=max(maxdiff.get(kind,0.),delta)
 ok(delta<=tol)
def rebuild(g):
 r=np.random.default_rng(g['seed']);d=g['d_true'];n=1024;m=9;f=g['family']
 a=np.zeros((n,m))
 if f=='uniform_linear':a[:,:d]=r.uniform(-1,1,(n,d))
 elif f=='student_linear':
  z=r.standard_t(df=4,size=(n,d));a[:,:d]=z@(.55+np.diag(np.linspace(.5,1.5,d)))
 elif f=='sphere':
  z=r.normal(size=(n,d+1));a[:,:d+1]=z/np.sqrt(np.sum(z*z,axis=1,keepdims=True))
 elif f=='quadratic_graph':
  z=r.uniform(-1,1,(n,d));q=z@r.normal(0,.7,(d,m-d));a[:,:d]=z;a[:,d:]=q*q+.3*np.sin(q)
 elif f=='separated_mixture':
  l=r.random(n)<.35;a[:,:d]=r.normal(size=(n,d))*np.where(l,.28,1.05)[:,None];a[:,d]=4*l
 elif f=='anisotropic_sine_graph':
  z=r.uniform(-1,1,(n,d))*np.geomspace(.28,2,d);q=z@r.normal(0,1,(d,m-d));a[:,:d]=z;a[:,d:]=.6*np.sin(q)+.15*np.cos(2*q)
 else:raise ValueError(f)
 Q=np.linalg.qr(r.normal(size=(m,m)))[0]
 return np.ascontiguousarray((a@Q)*[.5,1.,3.,10.][r.integers(4)]+r.normal(0,.3,m),dtype='<f8')
def canon(x,n):
 z=np.array(x,dtype='<f8',order='C',copy=True);z[z==0.]=0.
 ordered=sorted([v.tobytes() for v in z],key=lambda b:(hashlib.sha256(b).hexdigest(),b))
 return np.frombuffer(b''.join(ordered[:n]),dtype='<f8').reshape(-1,z.shape[1])
def pair(x,std):
 if std:
  cols=[]
  for col in x.T:
   if np.max(np.abs(col))>0:
    z=col/np.max(np.abs(col));z=z-z.mean()
    if z.std()>0:cols.append(z/z.std())
  if not cols:return None,None
  X=np.column_stack(cols);floor=0
 else:X=x;floor=64*EPS*np.ptp(x,axis=0).max()
 D=cdist(X,X);np.fill_diagonal(D,np.inf)
 nn=np.sort(np.partition(D,K-1,axis=1)[:,:K],axis=1)
 nn=nn[(nn[:,0]>floor)&np.isfinite(nn).all(1)]
 lg=np.log(nn[:,-1,None]/nn[:,:-1]);il=lg.mean(1)
 good=np.isfinite(il)&(il>64*EPS*np.maximum(1,np.max(abs(lg),axis=1)))
 if len(nn)>=10 and good.sum()>=5 and good.sum()*2>len(nn):
  med=float(np.median(1./il[good]))
  if med>4*x.shape[1] and np.median(il[good])<1/(4*x.shape[1]):med=None
 else:med=None
 il2=np.sum(lg,axis=1);il2=il2[il2>64*EPS*K]
 if len(il2)>=max(8,math.ceil(len(x)/2)):
  pooled=float((K-1)/np.mean(il2))
  if pooled>4*x.shape[1] and np.median(il2)<(K-1)/(4*x.shape[1]):pooled=None
 else:pooled=None
 return med,pooled
def rawcheck(gs):
 for g in gs:
  x=rebuild(g);r=np.random.default_rng(g['seed']+100000)
  for v in g['views']:
   n=v['n'];p=x[:n];ok(digest(p)==v['cloud_sha256'])
   full=canon(p,n);cap=canon(p,min(n,CAP));stride=p[::math.ceil(n/CAP)]
   ok(digest(full)==v['full_digest']);ok(digest(cap)==v['canon_digest'])
   for support,z in [('full',full),('canon',cap),('stride',stride)]:
    for metric in ('raw','std'):
     med,pool=pair(z,metric=='std')
     for a,val in [('median',med),('pool',pool)]:
      e=v['original'][f'{support}_{metric}_{a}'];close(e['value'],val,'factorized');ok(e['used']==len(z))
     if support=='full' and metric=='raw':close(v['original']['native_actual']['value'],med,'native')
     if support=='stride' and metric=='std':close(v['original']['hist_actual']['value'],pool,'F3')
   for name,q in [('reverse',p[::-1]),('permute',p[r.permutation(n)])]:
    out=v['orders'][name];c=canon(q,min(n,CAP));ok(digest(c)==out['canon_digest']);ok(digest(c)==v['canon_digest'])
    close(out['canon_std_pool']['value'],v['original']['canon_std_pool']['value'],'canonical_order',0)
    close(out['canon_std_median']['value'],v['original']['canon_std_median']['value'],'canonical_order',0)
    z=q[::math.ceil(n/CAP)];_,po=pair(z,True);close(out['hist_actual']['value'],po,'F3_order')
    close(out['native_actual']['value'],v['original']['native_actual']['value'],'native_order')
  p=x[:768];span=np.ptp(p,axis=0).max();q=p+np.random.default_rng(g['seed']+300000).normal(0,.015*span,p.shape)
  ok(digest(q)==g['noise_768']['cloud_sha256'])
  for s,z in [('full',canon(q,len(q))),('canon',canon(q,CAP)),('stride',q[::math.ceil(len(q)/CAP)])]:
   for m in ('raw','std'):
    for a,v in zip(('median','pool'),pair(z,m=='std')):
     close(g['noise_768']['measurements'][f'{s}_{m}_{a}']['value'],v,'noisy')
def basis(e,n,kind):
 term={'nominal_log':np.log(n/420),'used_log':np.log(e['used']/420),'inverse_used':420/e['used']}
 return np.array([1,e['value']]+([] if kind=='affine' else [term[kind]]))
def checkfit(dev):
 for m,cal in F.items():
  for typ,z in cal.items():
   vv=[(basis(v['original'][m],v['n'],typ),g['d_true']) for g in dev for v in g['views'] if v['original'][m]['value'] is not None]
   X=np.array([p[0] for p in vv]);y=np.array([p[1] for p in vv]);beta=np.linalg.pinv(X)@y
   for a,b in zip(beta,z['coef']):close(a,b,'fit')
   ok(z['n_views']==len(y));ok(z['rank']==np.linalg.matrix_rank(X))
   ok(np.max(abs(X.T@(X@np.array(z['coef'])-y)))<1e-9)
def tests(held):
 archived=read('held/predictions.json');report=read('held/summary.json');d=np.array([g['d_true'] for g in held]);fam=np.array([g['family'] for g in held]);loss={};coverage={};vals={}
 for m,cal in F.items():
  for kind in ['raw']+list(cal):
   arr=[]
   for g in held:
    vv=[]
    for v,p in zip(g['views'],archived[str(g['seed'])]):
     e=v['original'][m]
     y=e['value'] if kind=='raw' else None if e['value'] is None or cal[kind]['coef'] is None else float(basis(e,v['n'],kind)@np.asarray(cal[kind]['coef']))
     close(y,p['predictions'][m][kind],'prediction')
     vv.append(np.nan if y is None else y)
    arr.append(vv)
   ar=np.array(arr);key=m+'|'+kind;vals[key]=ar;valid=np.isfinite(ar);L=np.where(valid,np.abs(ar-d[:,None]),2.);loss[key]=L.mean(1);coverage[key]=valid
   q=report['metrics'][key]
   close(L.mean(),q['mean_loss_refusal2'],'metric');close(valid.mean(),q['coverage'],'metric')
   close(np.abs(ar-d[:,None])[valid].mean() if valid.any() else None,q['available_mae'],'metric')
   close(L[d==2].mean(),q['d2_loss'],'metric')
   for f in set(fam):close(L[fam==f].mean(),q['family_losses'][f],'metric')
   for x,y in zip(L.mean(0),q['size_loss']):close(x,y,'metric')
 def stats(v):
  rng=np.random.default_rng(8008101);a=rng.choice(v,(20000,len(v)),replace=True)
  b=rng.choice((-1.,1.),(19999,len(v)))*v
  return v.mean(),np.percentile(a.mean(1),[2.5,97.5]),(np.count_nonzero(b.mean(1)>=v.mean())+1)/20000
 gs=report['gates'];ps=[]
 for key in ('G1','G2','G3','G4'):
  g=gs[key];v=loss[g['baseline']]-loss[g['candidate']];mean,ci,p=stats(v)
  close(mean,g['gain'],'gate');close(ci[0],g['ci95'][0],'gate');close(ci[1],g['ci95'][1],'gate');close(p,g['p'],'gate');ps.append((key,p))
 prev=0
 for i,(key,p) in enumerate(sorted(ps,key=lambda x:x[1])):
  prev=max(prev,min(1,p*(4-i)));g=gs[key];close(prev,g['holm'],'Holm');ok(g['pass']==(g['ci95'][0]>g['margin'] and prev<=.05))
 a='native_actual|inverse_used';b='canon_std_pool|inverse_used';strata={f:fam==f for f in set(fam)};strata['d2']=d==2;gain=loss[a]-loss[b]
 for name,mask in strata.items():
  st=gs['G5']['strata'][name];mean,ci,p=stats(gain[mask]);close(mean,st['gain'],'gate5');close(ci[0],st['ci95'][0],'gate5');close(ci[1],st['ci95'][1],'gate5')
 ok(gs['G5']['pass']==all(z['ci95'][0]>-.05 for z in gs['G5']['strata'].values()))
 for name,mask in {'all':np.ones(len(d),bool),**strata}.items():
  for m in (a,b):close(coverage[m][mask].mean(),gs['G6']['coverage'][name][m],'gate6')
 ok(gs['G6']['pass']==all(v>=.95 for o in gs['G6']['coverage'].values() for v in o.values()))
 inside=np.isfinite(vals[b])&(abs(vals[b]-4)<=.25);q=d==4
 ok(inside[q].sum()==gs['G8']['true_d4_inside']);ok(inside[~q].sum()==gs['G8']['outside_d4_inside']);ok(gs['G8']['pass']==(inside[q].mean()>=.8 and inside[~q].mean()<=.05))
 # verify order summary independently from raw order archive and structural gate
 ords=read('held/order.json');ok(len(ords)==2*9*len(held))
 for n in P['sizes']:
  for m in ('native_actual','hist_actual','canon_std_pool'):
   rows=[r[m] for r in ords if r['n']==n];s=report['order'][str(n)][m];de=[r['cal_delta'] for r in rows if r['cal_delta'] is not None]
   close(max(de) if de else None,s['max_cal_delta'],'orders');close(np.median(de) if de else None,s['median_cal_delta'],'orders');ok(sum(x>.25 for x in de)==s['cal_delta_gt025'])
 ok(all(r['canonical_digest_equal'] and r['full_digest_equal'] and r['canon_std_pool']['same_status'] and r['canon_std_pool']['raw_delta'] in (None,0.) for r in ords))
 ok(gs['G7']['pass']==(all(r['check'] for r in report['temporal_witness']) and gs['G7']['violations']==0));ok(report['pass_count']==sum(g['pass'] for g in gs.values()))
def main():
 p=argparse.ArgumentParser();p.add_argument('--dev-only',action='store_true');args=p.parse_args()
 for line in (A/'FROZEN.sha256').read_text().splitlines():
  h,n=line.split(maxsplit=1);ok(hashlib.sha256((A/n).read_bytes()).hexdigest()==h)
 dev=read('dev/groups.json');checkfit(dev)
 rawcheck(dev)
 if not args.dev_only:held=read('held/groups.json');rawcheck(held);tests(held)
 print(json.dumps({'checks':checks,'max_absolute_deviation':maxdiff,'dev_groups':len(dev),'held_groups':0 if args.dev_only else len(held),'scope':'independent cdist factorized raw and order, explicit prefit transforms, frozen predictions, paired bootstrap/Holm and gates, no monolith imported'},sort_keys=True))
if __name__=='__main__':main()
