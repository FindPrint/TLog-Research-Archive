"""S118-B measures F3 registry on frozen equilibrium observations.
All order-based measurements are algorithmic/descriptive only.
"""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
CORE_SHA='1041711de21ffab35a7603b667236c0b0efb534a972abd63c16c4b4d1dd7d1bf'
# same 7 batteries are reused for acquisitions where data are identical.
VIEWS={'A64':(0,0,64),'A128':(0,0,128),'A256':(0,0,256),
       'B64':(1,64,128),'B128':(1,128,256),'C64':(2,64,128),'C128':(2,128,256)}
CORE=None
REG=None
def init(corepath):
    global CORE,REG
    spec=importlib.util.spec_from_file_location('tlog_s118_b',corepath)
    CORE=importlib.util.module_from_spec(spec);sys.modules['tlog_s118_b']=CORE;spec.loader.exec_module(CORE)
    REG=CORE.h8_registry()['fields'];assert len(REG)==29

def clean(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float):return x if math.isfinite(x) else None
    if x is None or isinstance(x,(str,bool,int)):return x
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
    return str(type(x).__name__)
def measure(job):
    key,a=job;out={}
    for v,(ch,lo,hi) in VIEWS.items():
        x=a[lo:hi,ch]
        q=np.quantile(x,[.1,.5,.9])
        simple=dict(mean=float(np.mean(x)),std=float(np.std(x)),q10=float(q[0]),q50=float(q[1]),q90=float(q[2]),mean_sq=float(np.mean(x*x)))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            r=CORE.s57_qualified_battery(x,backend='f3',order='undeclared')
        assert set(r['fields'])==set(REG)
        fields={}
        for name,f in r['fields'].items():
            fields[name]={'value':clean(f['value']),'status':f['status'],'unit':f['unit'],'support':clean(f.get('support_qualification')),
                          'temporal':clean(f.get('temporal_qualification')),'class':REG[name]['h8_class']}
        out[v]={'simple':simple,'status':r['status'],'fields':fields}
    return key,out

def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('core',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--summary',type=Path,required=True);p.add_argument('--workers',type=int,default=3)
    a=p.parse_args();assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
    X=np.load(a.data,allow_pickle=False)['X'];tasks=[((i,j,k,l),X[i,j,k,l,0]) for i,j,k,l in np.ndindex(X.shape[:4])]
    result=[];c=collections.defaultdict(collections.Counter);b=collections.Counter()
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),)) as ex:
        for key,out in ex.map(measure,tasks):
            result.append({'key':list(key),'views':out})
            for view,v in out.items():
                b[(key[0],key[1],view,v['status'])]+=1
                for f,x in v['fields'].items():c[(key[0],key[1],view,f)][x['status']]+=1
            if len(result)%24==0:print('measured',len(result),flush=True)
    a.out.write_text(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    s={'core_sha256':CORE_SHA,'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),'private_measurements_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),
       'batteries':len(result)*len(VIEWS),'typed_slots':len(result)*len(VIEWS)*29,'n_feature_chains':len(result),
       'battery_status':{'|'.join(map(str,k)):v for k,v in b.items()},
       'field_status':{'|'.join(map(str,k)):dict(v) for k,v in c.items()},
       'physical_time_certified':False}
    a.summary.write_text(json.dumps(s,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
