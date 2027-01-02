"""Typed 29-estimator exploratory audit on transport paths disjoint from collision pairs."""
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
    spec=importlib.util.spec_from_file_location('tlog_s119_E',path)
    CORE=importlib.util.module_from_spec(spec);sys.modules['tlog_s119_E']=CORE;spec.loader.exec_module(CORE)
    REG=CORE.h8_registry()['fields'];assert len(REG)==29
def clean(v):
    if isinstance(v,np.generic):v=v.item()
    if isinstance(v,float):return v if math.isfinite(v) else None
    if v is None or isinstance(v,(str,bool,int)):return v
    if isinstance(v,dict):return {str(k):clean(z) for k,z in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(z) for z in v]
    return str(type(v).__name__)
def process(job):
    name,k,x=job;out={}
    for flux,v in [('X1',x[:,0]),('radius_squared',np.sum(x.astype(np.int64)**2,axis=1))]:
        for n in (128,256,512):
            u=v[:n];assert len(u)==n
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                rr=CORE.s57_qualified_battery(u,backend='f3',order='ordered_time',dt=1.,
                     resolution=1.,clock_provenance='continuous-time physical model, sampled at integer simulated time; not experimental clock, unit lattice')
            assert set(rr['fields'])==set(REG)
            out[f'{flux}:{n}']={'status':rr['status'],'fields':{f:{'value':clean(vv['value']),'status':vv['status'],
             'unit':vv['unit'],'support':clean(vv.get('support_qualification')),'temporal':clean(vv.get('temporal_qualification')),
             'class':REG[f]['h8_class']} for f,vv in rr['fields'].items()}}
    return {'condition':name,'independent_path':k,'views':out}
def write(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser();p.add_argument('transport',type=Path);p.add_argument('core',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--summary',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
    z=np.load(a.transport,allow_pickle=False)
    jobs=[(n[len('trajectory_'):],k,x) for n in sorted(z.files) if n.startswith('trajectory_') for k,x in enumerate(z[n])]
    out=[]
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),)) as ex:
        for row in ex.map(process,jobs):out.append(row)
    write(a.out,out)
    c=collections.defaultdict(collections.Counter);b=collections.Counter();values=collections.defaultdict(list);field_units={}
    for row in out:
        n=row['condition']
        for v,rr in row['views'].items():
            b[n,v,rr['status']]+=1
            for f,vv in rr['fields'].items():
                key=n,v,f;c[key][vv['status']]+=1;field_units[f]=(vv['unit'],vv['class'])
                if vv['status']=='AVAILABLE_POINT' and isinstance(vv['value'],(int,float)) and not isinstance(vv['value'],bool):values[key].append(vv['value'])
    summary={}
    for k,stat in c.items():
        v=values[k]
        summary['|'.join(k)]={'statuses':dict(stat),'n_numeric':len(v),'median_numeric':float(np.median(v)) if v else None,'range_numeric':[min(v),max(v)] if v else None}
    # Paired observation: X1 identical between full D5 and its projected D3 view.
    ix={(r['condition'],r['independent_path']):r['views'] for r in out};checks=0;slots=0
    for k in range(8):
        for n in (128,256,512):
            x,y=ix['D5',k][f'X1:{n}'],ix['D5_projection3',k][f'X1:{n}']
            assert x==y;checks+=1
            for f in x['fields']:
                assert x['fields'][f]==y['fields'][f];slots+=1
    write(a.summary,{'core_sha256':CORE_SHA,'transport_sha256':hashlib.sha256(a.transport.read_bytes()).hexdigest(),'private_measurements_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),
                     'n_path_views_including_projection':len(out),'batteries':6*len(out),'typed_slots':174*len(out),
                     'field_units_and_classes':field_units,'battery_status':{'|'.join(k):v for k,v in b.items()},'field_summary':summary,
                     'paired_projection_X1_batteries_equal':checks,'paired_projection_X1_slots_equal':slots,'physical_dimensions_certified_by_fields':False})
    print(len(out),6*len(out),174*len(out))
if __name__=='__main__':main()
