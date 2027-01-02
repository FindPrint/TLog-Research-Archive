#!/usr/bin/env python3
"""Actual S57-qualified F3 batteries (exact copy dedup only) and direct observables."""
import os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[env]='1'
import argparse,collections,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from generate import PULSE
CORE_SHA='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
PROTOCOL_SHA='fbb96a06a9177d54155c9aa3f6a65d501f4c5a0aed0435c9c8566117055bfd52'
VIEWS=('PASSIVE','RESPONSE');SCALES=(48,80,128);CORE=None;REG=None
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
    spec=importlib.util.spec_from_file_location('s127_monolith',core);CORE=importlib.util.module_from_spec(spec);sys.modules[spec.name]=CORE;spec.loader.exec_module(CORE)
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
    return r
def recovery(x,res):
    out={'initial_abs':None,'recovery_ticks':None,'censored':None,'ratio4':None,'ratio8':None,'ratio12':None,'integrated_abs_ratio':None}
    if not np.isfinite(x).all() or len(x)<=PULSE:return out
    init=float(abs(x[PULSE]));out['initial_abs']=init
    if init<=res or init<=32*np.spacing(np.max(abs(x))):return out
    r=abs(x[PULSE:])/init
    inds=np.where(r[1:]<=1/np.e)[0]
    out['recovery_ticks']=int(inds[0]+1) if len(inds) else None
    out['censored']=not len(inds)
    for k in (4,8,12):out['ratio'+str(k)]=float(r[k]) if len(r)>k else None
    out['integrated_abs_ratio']=float(np.sum(r))
    return out
def process_unit(ids):
    rows=[];cache={}
    for i in ids:
      out={}
      for j,view in enumerate(VIEWS):
       out[view]={}
       for n in SCALES:
        x=np.ascontiguousarray(Z['passive' if view=='PASSIVE' else 'response'][i,:n]);rr=float(Z['resolution'][i]) or None
        key=(x.tobytes(),rr)
        if key not in cache:
         with warnings.catch_warnings():
          warnings.simplefilter('ignore');b=CORE.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,resolution=rr,clock_provenance='synthetic declared dt=1; not physical sensor clock')
         assert set(b['fields'])==set(REG) and b['physical_qualification']=='NOT_ESTABLISHED'
         cache[key]={'status':b['status'],'fields':{f:{'value':clean(t['value']),'status':t['status'],'unit':t['unit'],'class':REG[f]['h8_class']} for f,t in b['fields'].items()},'direct':direct_rich(x)}
        out[view][str(n)]=cache[key]
      row={k:clean(Z[k][i]) for k in ('group','split','label','family','level','rep','context','kind','resolution')}
      row.update(record=i,views=out,recovery={str(n):recovery(Z['response'][i,:n],float(Z['resolution'][i])) for n in SCALES});rows.append(row)
    return rows,len(cache)
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);p.add_argument('summary',type=Path);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).with_name('PROTOCOL_S127_B_FR.md'))==PROTOCOL_SHA
 z=np.load(a.raw,allow_pickle=False);g=z['group'];units=[np.where(g==k)[0].tolist() for k in sorted(set(g))]
 rows=[];count=0;fields=collections.Counter();batteries=collections.Counter()
 with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),str(a.raw))) as e:
  for j,(rr,c) in enumerate(e.map(process_unit,units),1):
   rows.extend(rr);count+=c
   if j%16==0:print(j,count,flush=True)
   for r in rr:
    for view,vs in r['views'].items():
     for n,b in vs.items():
      batteries[(r['context'],view,n,b['status'])]+=1
      for f,t in b['fields'].items():fields[(r['context'],view,n,f,t['status'])]+=1
 dump(a.output,rows);requests=len(rows)*6
 dump(a.summary,{'core_sha256':CORE_SHA,'protocol_sha256':PROTOCOL_SHA,'raw_sha256':sha(a.raw),'measurement_sha256':sha(a.output),'groups':len(units),'records':len(rows),'requested_batteries':requests,'actual_f3_calls':count,'exact_dedup':requests-count,'slots':requests*29,'field_status':{'|'.join(k):v for k,v in fields.items()},'battery_status':{'|'.join(k):v for k,v in batteries.items()}})
 print('done',requests,count,flush=True)
if __name__=='__main__':main()
