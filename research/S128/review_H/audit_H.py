#!/usr/bin/env python3
"""Independent H source/support/summary and F3 neighborhood arithmetic, no campaign imports."""
import argparse,hashlib,json,math,zipfile,csv,io,re
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from scipy.spatial.distance import cdist
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);a=p.parse_args()
P=a.run;check=Counter()
def ck(name,b):assert b,name;check[name]+=1
def load(name):return json.loads((P/(name+'.json')).read_text())
def close(x,y):
 if x is None or y is None:return x is None and y is None
 return math.isclose(x,y,rel_tol=2e-10,abs_tol=2e-10)
def agg(rs,ambient_key):
 out={}
 for f in ('TwoNN','LevinaBickel'):
  x=[r[f] for r in rs if r[f] is not None]
  out[f]={'n':len(rs),'available':len(x),'median':float(np.median(x)) if x else None,'above4':sum(v>4 for v in x),'near6_7':sum(6.2<=v<=7.2 for v in x),ambient_key:sum(r[f] is not None and r[f]>r.get('actual_m',r.get('ambient',r.get('m'))) for r in rs)}
 return out
rows=load('rows');sources=load('sources');sp=load('spatial');inputs=load('spatial_inputs');res=load('results')
ck('primary_counts',len(rows)==3264==res['rows'] and len(sources)==192 and len(sp)==144==res['spatial_rows'] and len(inputs)==36 and len(res['battery'])==54)
keys={(r['g'],r['n'],r['cadence'],r['name']):r for r in sources};ck('unique_sources',len(keys)==192)
# Independently regenerate only the base sources; IAAFT and permutations checked
# by marginal and Fourier diagnostics from exported values, not via hidden calls.
for g in range(6):
 rng=np.random.default_rng(12808127+g);white=rng.normal(size=1024)
 ar=np.empty(1024);ar[0]=rng.normal();innov=rng.normal(size=1023)*np.sqrt(1-.9**2)
 for i in range(1,1024):ar[i]=.9*ar[i-1]+innov[i-1]
 circle=np.sin(rng.uniform(0,2*np.pi)+np.sqrt(2)/3*np.arange(1024));noisy=circle+.08*rng.normal(size=1024)
 for n in (128,512):
  for cad in (1,2):
   for name,x in [('white',white),('AR',ar),('circle',circle),('noisy_circle',noisy)]:
    ck('base_source_exact',np.array_equal(x[:n*cad:cad],keys[g,n,cad,name]['values']))
for r in sources:
 g,n,cad,name=(r[k] for k in ('g','n','cadence','name'))
 base=name.replace('_perm','').replace('_iaaft','')
 x=np.asarray(r['values']);y=np.asarray(keys[g,n,cad,base]['values'])
 ck('source_length',len(x)==len(y)==n and np.isfinite(x).all())
 ck('source_marginal',r['marginal_exact']==np.array_equal(np.sort(x),np.sort(y)))
 fa,fb=np.abs(np.fft.rfft(x)),np.abs(np.fft.rfft(y))
 err=np.sqrt(np.sum((fa-fb)**2)/np.sum(fb**2))
 ck('source_spectral_error',close(err,r['spectral_error']))
cells=defaultdict(list);identities=set()
for r in rows:
 g,n,cad,name,m,tau,backend,wtype=(r[k] for k in ('g','n','cadence','name','m','tau','backend','wtype'))
 key=(g,n,cad,name,m,tau,backend,wtype)
 ck('row_identity',key not in identities and (g,n,cad,name) in keys);identities.add(key)
 # Independent shape contract: no requested m/tau needs reduction here.
 ck('actual_embedding',r['actual_m']==m and r['actual_tau']==tau and n-(m-1)*tau>=28)
 nv=n-(m-1)*tau
 ck('same_cloud_count',r['nvectors']==nv and r['k']==min(10,max(4,nv//10)))
 stride=math.ceil(nv/420) if backend=='f3' else 1
 ck('subsample_original_slots',r['stride']==stride and r['points']==math.ceil(nv/stride))
 if backend=='f3':
  ck('theiler_in_original_slots',r['w']==(min(6,tau) if wtype=='base' else (m-1)*tau))
  if wtype=='overlap':ck('excluded_overlapping_windows',r['w']>=(m-1)*tau)
 else:ck('native_no_theiler',r['w']==0 and n==512 and cad==1 and tau==1 and wtype=='native_no_theiler')
 cells[':'.join(map(str,(name,n,cad,m,tau,backend,wtype)))].append(r)
ck('all_primary_cells',len(cells)==544 and set(cells)==set(res['summaries']))
for k,rs in cells.items():
 ck('six_independent_groups',len(rs)==6 and len({r['g'] for r in rs})==6)
 ck('summary_exact',agg(rs,'above_ambient')==res['summaries'][k])
# F3 independent distance arithmetic (different cdist implementation),
# spot checks on nondegenerate source views and spatial clouds. Stateful
# estimator guards are duplicated as explicit numerical checks, not refits.
def zscore(x):
 s=np.max(np.abs(x));t=x/s;t=t-t.mean();return t/t.std()
def embedding(x,m,tau):
 z=zscore(np.asarray(x,float));return np.column_stack([z[i*tau:len(z)-(m-1-i)*tau] for i in range(m)])
def f3_oracle(P,w,k):
 n,d=P.shape;stride=math.ceil(n/420);sub=P[::stride];Z=np.column_stack([zscore(sub[:,i]) for i in range(d)])
 D=cdist(Z,Z,'euclidean')
 slots=np.arange(len(sub))*stride;D[np.abs(slots[:,None]-slots[None,:])<=w]=np.inf
 r=np.sort(D,axis=1)
 near=r[:,:2];mask=np.isfinite(near).all(1)&(near[:,0]>0)&(near[:,1]>near[:,0]);v=np.log(near[mask,1])-np.log(near[mask,0])
 if len(v)<max(8,math.ceil(len(D)/2)) or np.median(v)*d<.05:tw=None
 else:
  x=np.sort(v);rank=(np.arange(len(x))+.5)/len(x);keep=(rank>=.1)&(rank<=.9);tw=float(np.dot(x[keep],-np.log1p(-rank[keep]))/np.dot(x[keep],x[keep]))
 nn=r[:,:k];ok=np.isfinite(nn).all(1)&(nn[:,0]>0);nn=nn[ok]
 sums=np.sum(np.log(nn[:,-1,None])-np.log(nn[:,:-1]),axis=1);sums=sums[sums>64*np.finfo(float).eps*k]
 if len(sums)<max(8,math.ceil(len(D)/2)):lb=None
 else:
  lb=float((k-1)/np.mean(sums))
  if not math.isfinite(lb) or lb<=0 or lb>4*d and np.median(sums)<(k-1)/(4*d):lb=None
 return tw,lb
spots=0
for r in rows:
 # All six white groups under two embedding counts and both temporal exclusions.
 select=(r['backend']=='f3' and r['n']==512 and r['cadence']==1 and r['tau']==1 and r['m'] in (2,8) and r['name']=='white') or (r['backend']=='f3' and r['g']==0 and r['n']==512 and r['cadence']==1 and r['tau']==4 and r['m']==8 and r['name'] in ('AR','AR_perm','AR_iaaft','noisy_circle','noisy_circle_perm','noisy_circle_iaaft'))
 if not select:continue
 x=keys[r['g'],r['n'],r['cadence'],r['name']]['values'];P0=embedding(x,r['actual_m'],r['actual_tau'])
 t,l=f3_oracle(P0,r['w'],r['k'])
 ck('independent_F3_TwoNN',close(t,r['TwoNN']));ck('independent_F3_LB',close(l,r['LevinaBickel']));spots+=1
# Known-rank clouds and actual metric contrast (column standardization changes
# distances, not number of coordinates; spatial latent rank independently computed).
si={(r['g'],r['D']):np.asarray(r['cloud']) for r in inputs};ck('spatial_unique',len(si)==36)
for (g,d),x in si.items():
 ck('spatial_declared_rank',x.shape==(512,8) and np.linalg.matrix_rank(x)==d)
sc=defaultdict(list)
for r in sp:
 x=si[r['g'],r['D']][:r['n']];ck('spatial_same_n_ambient',r['ambient']==8 and len(x)==r['n'])
 ck('spatial_same_rank',np.linalg.matrix_rank(x)==r['D'])
 ck('spatial_subsample_count',r['points']==math.ceil(len(x)/math.ceil(len(x)/420)) if r['backend']=='f3' else r['points']==len(x))
 if r['backend']=='f3' and r['g']==0:
  t,l=f3_oracle(x,0,10);ck('spatial_independent_TwoNN',close(t,r['TwoNN']));ck('spatial_independent_LB',close(l,r['LevinaBickel']));spots+=1
 sc[f"{r['D']}:{r['n']}:{r['backend']}"].append(r)
ck('spatial_cells',len(sc)==24 and set(sc)==set(res['spatial_summary']))
for k,rs in sc.items():ck('spatial_summary_exact',len(rs)==6 and agg(rs,'above_ambient')==res['spatial_summary'][k])
# Actual battery m/tau information, constructed ambient upper bound diagnostics.
for r in res['battery']:
 for f,b in r['fields'].items():
  m,t=b['m'],b['tau'];ck('battery_actual_vectors',b['vectors']==512-(m-1)*t)
  ck('battery_cap_TwoNN',m<=6 if f=='TwoNN' else m<=8)
  if r['backend']=='f3':
   ck('battery_actual_requested_cap',m<=min(r['m_requested'],6 if f=='TwoNN' else 8) and b['primitive_match'])
  q=b['bound'];ck('battery_no_physical_claim',q['physical_qualification']=='NOT_ESTABLISHED' and not q['value_clipped'] and not q['historical_status_changed'])
  if b['value'] is not None:
   ck('battery_bound_diagnostic',q['ambient_dimension']==m and q['numerical_bound_conflict']==(b['value']>m))
# Primary gates from the six matched groups.
q={(r['g'],r['m']):r for r in rows if r['name']=='white' and r['n']==512 and r['cadence']==1 and r['tau']==1 and r['backend']=='f3' and r['wtype']=='base'}
g1=sum(q[g,8]['LevinaBickel']>4 for g in range(6))>=5 and sum(q[g,2]['LevinaBickel']<4 for g in range(6))>=5
g2=all(sum(q[g,8][k]>q[g,2][k] for g in range(6))>=5 for k in ('TwoNN','LevinaBickel'))
g3=all(res['spatial_summary']['2:512:f3'][k]['median']<res['spatial_summary']['8:512:f3'][k]['median'] for k in ('TwoNN','LevinaBickel'))
ia=[r for r in sources if r['name'].endswith('_iaaft')];pm=[r for r in sources if r['name'].endswith('_perm')]
g4=all(r['marginal_exact'] for r in ia+pm) and sum(r['spectral_error']<=.1 for r in ia)>=.8*len(ia)
ck('primary_gates',res['gates']==dict(G1=g1,G2=g2,G3=g3,G4=g4))
ck('surrogate_summary',res['IAAFT']==dict(n=48,marginal_exact=sum(x['marginal_exact'] for x in ia),spectral_le_01=sum(x['spectral_error']<=.1 for x in ia),max_spectral_error=max(x['spectral_error'] for x in ia)) and res['PERM']==dict(n=48,marginal_exact=sum(x['marginal_exact'] for x in pm)))
white_values=[q[g,8]['LevinaBickel'] for g in range(6)]
# Archived S99: inspect authorized synthetic bytes, do not republish raw.
hist=load('s99_rows');hr=load('s99_results');archive_sha=hashlib.sha256(a.archive.read_bytes()).hexdigest()
ck('historical_archive_SHA',archive_sha=='a5f66765fb595170b9f2c233917981ec16767a9fbfeda39ffcf36b0ee8f8d195'==hr['archive_sha256'])
hc=defaultdict(list);hs=defaultdict(list)
for row in hist:
 hc[row['file']].append(row)
 hs[f"{row['D']}:{row['L']}:{row['type']}:{row['target']}:{row['backend']}"].append(row)
 hs[f"{row['D']}:all:{row['type']}:{row['target']}:{row['backend']}"].append(row)
with zipfile.ZipFile(a.archive) as z:
 ck('historical_archive_CRC',z.testzip() is None)
 manifest={n:h for h,n in [ln.split() for ln in z.read('MANIFEST.sha256').decode().splitlines()]}
 names=sorted(n for n in z.namelist() if n.startswith('raw/') and '_critical_' in n and n.endswith('.csv'))
 ck('historical_64_chains',len(names)==len(hc)==64 and set(names)==set(hc))
 # Verify exactly selected original raw CSV hashes, then independently reconstruct
 # archived generator controls and observed metadata.
 for i,name in enumerate(names):
  b=z.read(name);ck('historical_raw_sha',hashlib.sha256(b).hexdigest()==manifest[name])
  csvrows=list(csv.DictReader(io.StringIO(b.decode())));ck('historical_algorithmic_index',len(csvrows)==1024 and [int(x['t']) for x in csvrows]==list(range(1024)))
  x=np.asarray([float(r['M']) for r in csvrows]);rng=np.random.default_rng(12809900+i)
  xs={'M':x,'perm':rng.permutation(x),'white':rng.normal(size=1024)}
  D,L,chain=map(int,re.search(r'/D(\d+)_L(\d+)_critical_C(\d+)\.csv',name).groups())
  ck('historical_12_rows_per_chain',len(hc[name])==12 and len({(r['type'],r['target'],r['backend']) for r in hc[name]})==12)
  for r in hc[name]:
   yy=xs[r['type']]
   ck('historical_shape_and_metadata',(r['D'],r['L'],r['chain'],r['n'],r['m'],r['tau'],r['split'])==(D,L,chain,1024,r['target'],1,name.split('/')[1]))
   ck('historical_controls_exact',close(r['mean'],float(np.mean(yy))) and close(r['lag1'],float(np.corrcoef(yy[1:],yy[:-1])[0,1])) and r['marginal_exact']==bool(np.array_equal(np.sort(x),np.sort(yy))))
   nv=1024-(r['m']-1);stride=math.ceil(nv/420) if r['backend']=='f3' else 1
   ck('historical_common_support',r['points']==math.ceil(nv/stride))
   if r['type']=='M' and r['target']==8:
    for k in ('TwoNN','LevinaBickel'):
     orig=r[k];neg=r['negation_'+k];agree=(orig is None and neg is None) or (orig is not None and neg is not None and abs(orig-neg)<=1e-10*max(1,abs(orig),abs(neg)))
     ck('historical_sign_invariance',agree==r['negation_agreement_'+k] and agree)
   if r['backend']=='f3' and r['target']==8 and chain==0 and D in (2,4) and r['type'] in ('white','M'):
    # Archived M can contain ties; the implementation's floating precision
    # ties can change TwoNN eligibility. Recompute LB independently; white both.
    t,l=f3_oracle(embedding(yy,r['m'],1),1,10)
    ck('historical_independent_LB',close(l,r['LevinaBickel']))
    if r['type']=='white':ck('historical_independent_TwoNN_white',close(t,r['TwoNN']))
    spots+=1
ck('historical_rows_total',len(hist)==hr['rows']==768)
ck('historical_all_summary_keys',set(hs)==set(hr['summaries']))
for k,rs in hs.items():ck('historical_summary_exact',agg(rs,'above_m')==hr['summaries'][k])
# Auto native reports: preserve actual m/tau; not equivalent to explicit F3 m8.
ck('historical_auto_all_chains',len(hr['auto'])==64 and {r['file'] for r in hr['auto']}==set(names))
for row in hr['auto']:ck('historical_auto_embedding_support',2<=row['m']<=8 and row['tau']>=1 and 1024-(row['m']-1)*row['tau']>0)
out={'checks':dict(check),'total':sum(check.values()),'independent_F3_spot_cases':spots,'primary_rows':len(rows),'spatial_rows':len(sp),'battery_rows':len(res['battery']),'historical_rows':len(hist),'historical_archive_sha256':archive_sha,'white_m8_LB_values':white_values,'white_m8_near_6_7':sum(6.2<=v<=7.2 for v in white_values),'scope':'independent synthetic and historical arithmetic and F3 distance spot checks; no spatial physical D inference'}
print(json.dumps(out,sort_keys=True,indent=2))
