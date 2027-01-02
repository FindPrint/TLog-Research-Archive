"""S120-D separate transport trajectory F3 audit, no overlap targets."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
CORE_SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
CORE=None
REG=None
def init(path):
    global CORE,REG
    spec=importlib.util.spec_from_file_location('tlog_s120_D',path)
    CORE=importlib.util.module_from_spec(spec);sys.modules['tlog_s120_D']=CORE;spec.loader.exec_module(CORE)
    REG=CORE.h8_registry()['fields'];assert len(REG)==29
def clean(v):
    if isinstance(v,np.generic):v=v.item()
    if isinstance(v,float):return v if math.isfinite(v) else None
    if v is None or isinstance(v,(str,bool,int)):return v
    if isinstance(v,dict):return {str(k):clean(z) for k,z in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(z) for z in v]
    return str(type(v).__name__)
def process(job):
    name,k,x,valid=job;out={}
    for flux,v,res in [('X1',x[:,0].astype(float),1.),('radius',np.linalg.norm(x.astype(float),axis=1),None)]:
        for n in (256,512):
            if not valid:
                out[f'{flux}:{n}']={'status':'REFUSED_CLOCK_OVERFLOW','fields':{f:{'value':None,'status':'REFUSED_CLOCK_OVERFLOW','unit':r.get('unit'),'support':None,'temporal':'NOT_EVALUATED','class':r['h8_class']} for f,r in REG.items()}}
                continue
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                rr=CORE.s57_qualified_battery(v[:n],backend='f3',order='ordered_time',dt=1.,resolution=res,
                        clock_provenance='unit-time samples of simulated subordinated lattice process; no independent physical instrument clock')
            assert set(rr['fields'])==set(REG)
            out[f'{flux}:{n}']={'status':rr['status'],'fields':{f:{'value':clean(q['value']),'status':q['status'],'unit':q['unit'],
                'class':REG[f]['h8_class'],'support':clean(q.get('support_qualification')),'temporal':clean(q.get('temporal_qualification'))} for f,q in rr['fields'].items()}}
    return {'condition':name,'independent_path':k,'views':out}
def write(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser();p.add_argument('transport',type=Path);p.add_argument('core',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--summary',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
    z=np.load(a.transport,allow_pickle=False);jobs=[]
    for k in sorted(z.files):
        if not k.startswith('path_'):continue
        name=k[5:];valid=z['valid_trajectory_'+name]
        for i,x in enumerate(z[k]):jobs.append((name,i,x,bool(valid[i])))
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),)) as ex:out=list(ex.map(process,jobs))
    write(a.out,out)
    c=collections.defaultdict(collections.Counter);b=collections.Counter();val=collections.defaultdict(list);meta={}
    for r in out:
        for view,v in r['views'].items():
            b[r['condition'],view,v['status']]+=1
            for f,q in v['fields'].items():
                key=r['condition'],view,f;c[key][q['status']]+=1;meta[f]=(q['unit'],q['class'])
                if q['status']=='AVAILABLE_POINT' and isinstance(q['value'],(int,float)) and not isinstance(q['value'],bool):val[key].append(q['value'])
    s={}
    for k,d in c.items():
        v=val[k];s['|'.join(k)]={'statuses':dict(d),'n_numeric':len(v),'median_numeric':float(np.median(v)) if v else None,'range_numeric':[min(v),max(v)] if v else None}
    ix={(r['condition'],r['independent_path']):r['views'] for r in out}
    slots=0
    for k in range(4):
        for n in (256,512):
            x=ix['D4_z1.5',k][f'X1:{n}'];y=ix['D4_z1.5_projection2',k][f'X1:{n}']
            assert x==y;slots+=len(x['fields'])
    write(a.summary,{'core_sha256':CORE_SHA,'transport_sha256':hashlib.sha256(a.transport.read_bytes()).hexdigest(),'measurements_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),
      'path_views':len(out),'batteries':4*len(out),'typed_slots':116*len(out),'field_meta':meta,'field_summary':s,'battery_status':{'|'.join(k):v for k,v in b.items()},
      'matched_X1_projection_slots_equal':slots,'physical_D_from_fields_certified':False})
    print('batteries',4*len(out),'slots',116*len(out))
if __name__=='__main__':main()
