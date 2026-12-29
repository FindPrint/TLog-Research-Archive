"""Independent audit of saved quadratures, models and score aggregates. No simulator import."""
import sys,pathlib,json,gzip,math
import numpy as np
p=pathlib.Path(sys.argv[1]);openj=lambda q:json.load(gzip.open(q,'rt') if q.suffix=='.gz' else q.open())
dev=openj(p/'dev/groups.json.gz');held=openj(p/'held/groups.json.gz');f=openj(p/'dev/fit.json');s=openj(p/'held/summary.json')
assert len(dev)==60 and len(held)==180 and len({g['id'] for g in dev+held})==240
assert set(g['p'] for g in dev)=={4} and set(g['p'] for g in held)=={4,6,8}
assert set(g['D'] for g in dev)==set(range(1,11))
max_t=0; nf=0; rows=0
for G in (dev,held):
 for g in G:
  assert len(g['fields'])==29 and all(v['physical_qualification']!='CERTIFIED' for v in g['fields'].values());nf+=29
  assert len(g['rows'])==(28 if G is dev else 36)
  assert len({(r['L'],r['n']) for r in g['rows']})==len(g['rows'])
  L1={r['n']:math.log(r['V'])-math.log(r['K']) for r in g['rows'] if r['L']==1}
  for r in g['rows']:
   q=L1[r['n']]-math.log(r['V'])+math.log(r['K']);max_t=max(max_t,abs(q-r['Tobs']));rows+=1
  assert (0 if abs(g['curvature'])<=1e-5 else (1 if g['curvature']>0 else -1))==g['truth']
assert max_t<1e-12
def gval(m,L):
 a=m.get('alpha')
 if m['kind']=='log':return math.log(L)
 if m['kind']=='linear':return L-1
 if m['kind']=='power':return (math.exp(a*math.log(L))-1)/a
 if m['kind']=='saturation':return 1-math.exp(-a*math.log(L))
 raise ValueError(m)
def pred(m,g,r):
 D,L,p,n=g['D'],r['L'],g['p'],r['n'];k=m['kind']
 if k=='physical':
  # direct exponent from radial Jacobian and amplitude power, not critical reference
  return -((D-p*(D-2)/2)-(D-D))*math.log(L)
 if k=='flexible':return m['slopes'][str(D)]*math.log(L)
 if k=='n':return (m['c']*D+m['intercept'])*math.log(n/100)
 return m['c']*(D-m['ref'])*gval(m,L)
fitrow=[(g,r) for g in dev for r in g['rows'] if r['L']>1]
for name,m in f['models'].items():
 mserr=math.fsum((z['Tobs']-pred(m,g,z))**2 for g,z in fitrow)/len(fitrow)
 assert abs(mserr-f['DEV_MSE'][name])<1e-10
 if name.startswith('log_r') or name in ('linear','power','saturation'):
  v=[(g['D']-m['ref'])*gval(m,z['L']) for g,z in fitrow]
  c=max(0,math.fsum(a*z['Tobs'] for a,(g,z) in zip(v,fitrow))/math.fsum(a*a for a in v));assert abs(c-m['c'])<1e-12
stats={};allloss={};diff=0
for power in (4,6,8):
 G=[g for g in held if g['p']==power]
 assert len(G)==60
 for split in ('all','new'):
  losses={}
  for name,m in f['models'].items():
   a=[]
   for g in G:
    predrows=[z for z in g['rows'] if z['L']>1 and (split=='all' or z['L']>9)]
    a.append(math.fsum((z['Tobs']-pred(m,g,z))**2 for z in predrows)/len(predrows))
   M=math.fsum(a)/len(a);assert abs(M-s['summary'][f'{power}_{split}'][name]['MSE'])<1e-10
   diff=max(diff,abs(M-s['summary'][f'{power}_{split}'][name]['MSE']));losses[name]=np.array(a)
  allloss[(power,split)]=losses
# verify gate opponents and group bootstrap separately from original model code
r=np.random.default_rng(860397)
gates=[s['gates']['G1'],*s['gates']['G2']['duels'],s['gates']['G3'],s['gates']['G4']]
for q in gates:
 pwr,sp,opp=q['p'],q['subset'],q['opponent']; loss=allloss[pwr,sp];delta=loss[opp]-loss['log_r4'];ci=np.quantile(np.sum(delta[r.integers(60,size=(10000,60))],axis=1)/60,[.025,.975]);gain=float(delta.mean()/loss[opp].mean())
 assert np.allclose(ci,q['CI'],atol=2e-11,rtol=0) and abs(gain-q['gain'])<1e-11
print(json.dumps({'status':'PASS','groups':240,'quadrature_records':rows,'typed_fields':nf,'dev_scores':len(f['models']),'held_scores':6*len(f['models']),'max_Tobs_delta':max_t,'max_MSE_delta':diff,'bootstrap_duels':len(gates),'curvatures':240},indent=2))
