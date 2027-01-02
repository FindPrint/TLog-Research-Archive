"""Right-aligned pre/during/post F3 and independently noisy response views."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,sys,math,importlib.util,warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from generate import CUTS,LENS,PULSES
SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
CORE=None;Z=None;REG=None
def clean(v):
 if isinstance(v,np.generic):v=v.item()
 if isinstance(v,float):return v if math.isfinite(v) else None
 return v
def init(core,raw):
 global CORE,Z,REG
 p=importlib.util.spec_from_file_location('s128_core',str(core));CORE=importlib.util.module_from_spec(p);sys.modules[p.name]=CORE;p.loader.exec_module(CORE)
 REG=CORE.h8_registry()['fields'];assert len(REG)==29
 Z={k:v for k,v in np.load(raw,allow_pickle=False).items()}
def direct(x):
 names=['mean','variance','lag1','slope','q10','q50','q90','range','abs_diff','increment_sd','lag2','lag4','lag8']
 if not np.isfinite(x).all():return dict.fromkeys(names)
 dx=np.diff(x);t=np.arange(len(x));tt=t-t.mean();vv=x-x.mean()
 def lag(k):
   a=x[:-k]-x[:-k].mean();b=x[k:]-x[k:].mean();den=np.linalg.norm(a)*np.linalg.norm(b);return float(a@b/den) if den else None
 return dict(zip(names,[float(x.mean()),float(x.var()),lag(1),float(tt@vv/(tt@tt)),*np.quantile(x,[.1,.5,.9]).tolist(),float(np.ptp(x)),float(np.mean(abs(dx))),float(np.std(dx)),lag(2),lag(4),lag(8)]))
def recovery(x,res):
 o=dict(initial=None,time=None,censored=None,ratio4=None,ratio8=None,ratio12=None,integral=None,pre_noise=None)
 if not np.isfinite(x).all():return o
 o['pre_noise']=float(np.std(x[:16]));a=float(abs(x[16]));o['initial']=a
 if a<=res or a<=32*np.spacing(max(abs(x))):return o
 rr=abs(x[16:])/a;idx=next((i for i,v in enumerate(rr[1:],1) if v<=1/math.e),None)
 o['time']=idx;o['censored']=int(idx is None);o['integral']=float(rr.sum())
 for k in (4,8,12):o['ratio'+str(k)]=float(rr[k])
 return o
def unit(ids):
 cache={};out=[]
 for i in ids:
   r={k:clean(Z[k][i]) for k in ['group','split','kind','label','family','level','rep','context','resolution']};r['record']=i;r['passive']={};r['probe']={}
   res=float(Z['resolution'][i])
   def calc(x):
     x=np.ascontiguousarray(x);key=(x.tobytes(),res)
     if key not in cache:
       with warnings.catch_warnings():
        warnings.simplefilter('ignore');b=CORE.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,resolution=res or None,clock_provenance='declared synthetic index')
       assert len(b['fields'])==29 and b['physical_qualification']=='NOT_ESTABLISHED'
       cache[key]=dict(status=b['status'],fields={k:dict(value=clean(v['value']),status=v['status'],unit=v['unit'],cls=REG[k]['h8_class']) for k,v in b['fields'].items()},direct=direct(x))
     return cache[key]
   for c in CUTS:
    for n in LENS:
     if c>=n:r['passive'][f'{c}/{n}']=calc(Z['passive'][i,c-n:c])
   for j,p in enumerate(PULSES):
      x=Z['response'][i,j];r['probe'][str(p+32)]={**calc(x),'recovery':recovery(x,res)}
   out.append(r)
 return out,len(cache)
def main(core,raw,out):
 assert hashlib.sha256(core.read_bytes()).hexdigest()==SHA
 z=np.load(raw,allow_pickle=False);ids=[np.flatnonzero(z['group']==g).tolist() for g in sorted(set(z['group']))]
 rows=[];calls=0
 with ProcessPoolExecutor(max_workers=2,initializer=init,initargs=(core,raw)) as e:
   for j,(rr,n) in enumerate(e.map(unit,ids),1):
     rows.extend(rr);calls+=n
     if j%8==0: print('groups',j,'calls',calls,flush=True)
 out.mkdir(parents=True,exist_ok=True);text=json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n';(out/'measurements.json').write_text(text)
 counts=Counter();forbid=0
 for r in rows:
  for v in list(r['passive'].values())+list(r['probe'].values()):
    for f in v['fields'].values():counts[f['status']]+=1
 result=dict(rows=len(rows),groups=len(ids),requested=sum(len(r['passive'])+len(r['probe']) for r in rows),actual_calls=calls,field_status=dict(counts),core_sha256=SHA,measurement_sha256=hashlib.sha256(text.encode()).hexdigest())
 (out/'measurement_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.core,a.raw,a.out)
