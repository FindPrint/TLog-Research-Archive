#!/usr/bin/env python3
"""Actual S57-qualified F3 batteries (exact copy dedup only) and direct observables."""
import os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[env]='1'
import argparse,collections,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from generate import SCALES
CORE_SHA='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
PROTOCOL_SHA='33a446c0a27f32031a2c3358245ef332d16244367831f169a6e9b197b903c9f4'
CORE=None;REG=None
AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
DIRECT=('mean','sd','q10','q50','q90','range','abs_diff','signed_disp','slope','increment_mean','increment_sd','lag1','spectral_low','spectral_mid','spectral_high')
Z=None
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def clean(v):
    if isinstance(v,np.generic):v=v.item()
    if isinstance(v,float):return v if math.isfinite(v) else None
    if isinstance(v,(int,bool,str)) or v is None:return v
    if isinstance(v,dict):return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(x) for x in v]
    return str(type(v).__name__)
def init(core,raw):
    global CORE,REG,Z
    spec=importlib.util.spec_from_file_location('s134_monolith',core);CORE=importlib.util.module_from_spec(spec);sys.modules[spec.name]=CORE;spec.loader.exec_module(CORE)
    REG=CORE.h8_registry()['fields'];assert len(REG)==29
    Z={k:v for k,v in np.load(raw,allow_pickle=False).items()}
def direct(x):
    d=np.diff(x);t=np.arange(len(x));z=t-t.mean();h=x-x.mean();den=z@z
    a=x[:-1]-x[:-1].mean();b=x[1:]-x[1:].mean();ab=np.sqrt((a@a)*(b@b))
    power=abs(np.fft.rfft(h))**2;freq=np.fft.rfftfreq(len(x));ed=power[1:].sum()
    q=np.quantile(x,[.1,.5,.9])
    return dict(zip(DIRECT,(float(x.mean()),float(x.std()),*q.tolist(),float(np.ptp(x)),float(abs(d).mean()),
      float(x[-1]-x[0]),float((z@h)/den),float(d.mean()),float(d.std()),float(a@b/ab) if ab else None,
      *[float(power[m].sum()/ed) if ed else None for m in ((freq>0)&(freq<1/16),(freq>=1/16)&(freq<1/4),freq>=1/4)])))
def direct_rich(x):
    if not np.isfinite(x).all():
        return {k:None for k in direct_rich(np.arange(len(x),dtype=float))}
    r=direct(x);h=x-x.mean();power=np.square(abs(np.fft.rfft(h)))[1:];total=power.sum()
    for lag in (2,4,8,16):
        a=x[:-lag]-x[:-lag].mean();b=x[lag:]-x[lag:].mean();den=np.linalg.norm(a)*np.linalg.norm(b)
        r[f'lag{lag}']=float(a@b/den) if den else None
        r[f'diffvar{lag}']=float(np.var(x[lag:]-x[:-lag]))
    r['max_spectral_ratio']=float(power.max()/total) if total else None
    if len(power)>1 and total:r['second_spectral_ratio']=float(np.partition(power,-2)[-2]/total)
    else:r['second_spectral_ratio']=None
    a=h[:-1];b=h[1:];den=a@a
    if den:
        resid=b-(a@b/den)*a;v=np.square(a);v-=v.mean();dr=np.linalg.norm(v)*np.linalg.norm(resid)
        r['quadratic_residual_corr']=float(v@resid/dr) if dr else None
    else:r['quadratic_residual_corr']=None
    # Model-neutral observations, including direct mechanisms/diagnostics.
    r['positive_occupancy']=float(np.mean(x>0))
    r['zero_crossing_rate']=float(np.mean((x[1:]>0)!=(x[:-1]>0)))
    r['skewness']=float(np.mean(h**3)/np.std(h)**3) if np.std(h)>0 else None
    r['excess_kurtosis']=float(np.mean(h**4)/np.std(h)**4-3) if np.std(h)>0 else None
    r['lag1_square']=None
    u=h[:-1]**2;v=h[1:]**2;u-=u.mean();v-=v.mean();den=np.linalg.norm(u)*np.linalg.norm(v)
    if den:r['lag1_square']=float(u@v/den)
    u=x[:-1];v=np.diff(x);reg=np.column_stack([np.ones(len(u)),u,u**3])
    if np.linalg.matrix_rank(reg)==3:
        beta=np.linalg.lstsq(reg,v,rcond=None)[0]
        r['drift_linear']=float(beta[1]);r['drift_cubic']=float(beta[2]);r['drift_intercept']=float(beta[0])
    else:r.update(drift_linear=None,drift_cubic=None,drift_intercept=None)
    return r
def joint(x,eps):
    # Canonical received rows for unordered geometry: deterministic order and
    # exact multiset independent of chronology. Cross-lag uses original order.
    y=x[np.lexsort(x[:,::-1].T)]
    h=y-y.mean(axis=0);sv=np.linalg.svd(h,compute_uv=False)
    guard=64*np.finfo(float).eps*max(x.shape)*float(sv[0])
    bound=np.sqrt(x.size)*eps
    lower=int(np.sum(sv>bound+guard));rank=int(np.sum(sv>guard))
    cv=h.T@h/(len(h)-1)
    cov={f'cov_{i}_{j}':float(cv[i,j]) for i in range(10) for j in range(i,10)}
    corr=np.corrcoef(y,rowvar=False)
    cov.update({f'corr_{i}_{j}':float(corr[i,j]) for i in range(10) for j in range(i+1,10)})
    a=x[:-1]-x[:-1].mean(0);b=x[1:]-x[1:].mean(0)
    den=np.linalg.norm(a,axis=0)[:,None]*np.linalg.norm(b,axis=0)[None,:];r=a.T@b/den
    cross={f'crosslag_{i}_{j}':float(r[i,j]) for i in range(10) for j in range(10)}
    c=CORE.s80_f3_cloud_detail(x,order='unordered',max_points=len(x),seed=134,k=5)
    geom={'rank_numeric':rank,'rank_lower_declared':lower,'resolution_error_bound':bound,'numeric_guard':guard,
          'singular_values':sv.tolist(),'sv_ratio':(sv/sv[0]).tolist(),'R_status':{str(R):'EXCLUDED_BELOW_LOWER_BOUND' if R<lower else 'NOT_EXCLUDED' for R in range(1,11)},
          'multiset_sha256':c['selected_multiset_sha256'],'TwoNN':clean(c['TwoNN']),'LevinaBickel':clean(c['LevinaBickel']),'cloud_status':c['status']}
    return {'unordered':geom,'covariance':cov,'temporal_crosslag':cross}
def process_unit(ids):
 rows=[];cache={}
 for i in ids:
  views={};cloud={}
  for r in range(10):
   role='x'+str(r);views[role]={}
   for n in SCALES:
    x=np.ascontiguousarray(Z['observed'][i,:n,r]);rr=float(Z['quant'][i]) or None;key=(x.tobytes(),rr)
    if key not in cache:
     with warnings.catch_warnings():
      warnings.simplefilter('ignore');b=CORE.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,resolution=rr,clock_provenance='synthetic declared ordering and slot cadence')
     assert set(b['fields'])==set(REG) and b['physical_qualification']=='NOT_ESTABLISHED'
     d=direct_rich(x)
     sx=np.sort(x);base=direct_rich(sx)
     for k in ('mean','sd','q10','q50','q90','range','positive_occupancy','skewness','excess_kurtosis'):d[k]=base[k]
     fs={}
     for f,q in b['fields'].items():
      support=q.get('known_support') or {}
      emb=q.get('embedding_dimension_check')
      fs[f]={'value':clean(q['value']),'status':q['status'],'unit':q['unit'],'class':REG[f]['h8_class'],'quantity_type':REG[f]['quantity_type'],
             'm':support.get('m') if isinstance(support,dict) else None,'tau':support.get('tau') if isinstance(support,dict) else None,
             'theiler':support.get('theiler_argument') if isinstance(support,dict) else None,'embedding_check':clean(emb)}
     cache[key]={'status':b['status'],'fields':fs,'direct':d}
    views[role][str(n)]=cache[key]
  for n in SCALES:cloud[str(n)]=joint(Z['observed'][i,:n,:],float(Z['eps'][i]))
  row={k:clean(Z[k][i]) for k in ('group','split','D','high','order','context','quant','eps')}
  row.update(record=i,views=views,cloud=cloud);rows.append(row)
 return rows,len(cache)
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);p.add_argument('summary',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).with_name('PROTOCOL_S134_B_FR.md'))==PROTOCOL_SHA
 z=np.load(a.raw,allow_pickle=False);g=z['group'];units=[np.where(g==k)[0].tolist() for k in sorted(set(g))]
 rows=[];count=0;fs=collections.Counter();bs=collections.Counter()
 with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),str(a.raw))) as e:
  for j,(rr,c) in enumerate(e.map(process_unit,units),1):
   rows.extend(rr);count+=c
   if j%12==0:print('groups',j,'actual',count,flush=True)
   for r in rr:
    for role,v in r['views'].items():
     for n,b in v.items():
      bs[(r['split'],r['context'],role,n,b['status'])]+=1
      for f,q in b['fields'].items():fs[(r['split'],r['context'],role,n,f,q['status'])]+=1
 dump(a.output,rows);requests=len(rows)*30
 dump(a.summary,{'core_sha256':CORE_SHA,'protocol_sha256':PROTOCOL_SHA,'raw_sha256':sha(a.raw),'measurement_sha256':sha(a.output),'groups':len(units),'worlds':len(g),'decision_rows':len(rows),'requested_batteries':requests,'actual_f3_calls':count,'exact_dedup':requests-count,'slots':requests*29,'field_status':{'|'.join(k):v for k,v in fs.items()},'battery_status':{'|'.join(k):v for k,v in bs.items()}})
 print('done',requests,count,flush=True)
if __name__=='__main__':main()
