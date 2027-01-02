"""S121-A independent graph-path typed F3 audit; no averaging or estimating d_s from labels."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
CORE=None
REG=None
def init(path):
    global CORE,REG
    spec=importlib.util.spec_from_file_location('tlog_s121_A',path)
    CORE=importlib.util.module_from_spec(spec);sys.modules['tlog_s121_A']=CORE;spec.loader.exec_module(CORE)
    REG=CORE.h8_registry()['fields'];assert len(REG)==29
def clean(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float):return x if math.isfinite(x) else None
    if x is None or isinstance(x,(str,bool,int)):return x
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
    return str(type(x).__name__)
def process(job):
    name,k,coord,dist=job;out={}
    for flux,x in [('first_factor_X',coord),('graph_distance',dist)]:
        for n in (256,512):
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                rr=CORE.s57_qualified_battery(x[:n],backend='f3',order='ordered_time',dt=1.,resolution=1.,
                    clock_provenance='integer ticks of declared finite graph simulation; not experimental clock; first coordinate of triangular/cycle embedding or integer graph distance')
            assert set(rr['fields'])==set(REG)
            out[f'{flux}:{n}']={'status':rr['status'],'fields':{f:{'value':clean(v['value']),'status':v['status'],'unit':v['unit'],'class':REG[f]['h8_class'],
                'support':clean(v.get('support_qualification')),'temporal':clean(v.get('temporal_qualification'))} for f,v in rr['fields'].items()}}
    return {'condition':name,'independent_path':k,'views':out}
def write(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser();p.add_argument('graphs',type=Path);p.add_argument('transport',type=Path);p.add_argument('core',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--summary',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
    g=np.load(a.graphs,allow_pickle=False);z=np.load(a.transport,allow_pickle=False);jobs=[]
    for name in sorted(z.files):
        if not name.startswith('path_'):continue
        condition=name[5:];gn=condition.split('_k',1)[0]
        coords=g[gn+'_coords'];dist0=g[gn+'_dist0']
        for k,x in enumerate(z[name]):
            coord=coords[x[:,0],0];dist=np.sum(dist0[x],axis=1)
            jobs.append((condition,k,coord,dist))
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),)) as ex:out=list(ex.map(process,jobs))
    write(a.out,out)
    c=collections.defaultdict(collections.Counter);b=collections.Counter();values=collections.defaultdict(list);meta={}
    for row in out:
        for view,v in row['views'].items():
            b[row['condition'],view,v['status']]+=1
            for f,x in v['fields'].items():
                key=row['condition'],view,f;c[key][x['status']]+=1;meta[f]=(x['unit'],x['class'])
                if x['status']=='AVAILABLE_POINT' and isinstance(x['value'],(int,float)) and not isinstance(x['value'],bool):values[key].append(x['value'])
    summary={}
    for key,status in c.items():
        q=values[key];summary['|'.join(key)]={'statuses':dict(status),'n_numeric':len(q),'median_numeric':float(np.median(q)) if q else None,'range_numeric':[min(q),max(q)] if q else None}
    ix={(r['condition'],r['independent_path']):r['views'] for r in out};slots=0
    if ('gasket_m6_k3_projection1',0) in ix:
        for k in range(4):
            for n in (256,512):
                x=ix['gasket_m6_k3',k][f'first_factor_X:{n}'];y=ix['gasket_m6_k3_projection1',k][f'first_factor_X:{n}'];assert x==y;slots+=len(x['fields'])
    write(a.summary,{'core_sha256':CORE_SHA,'graph_sha256':hashlib.sha256(a.graphs.read_bytes()).hexdigest(),'transport_sha256':hashlib.sha256(a.transport.read_bytes()).hexdigest(),'measurements_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),
      'path_views':len(out),'batteries':4*len(out),'typed_slots':116*len(out),'field_meta':meta,'field_summary':summary,'battery_status':{'|'.join(k):v for k,v in b.items()},'paired_projection_X1_slots_equal':slots,
      'physical_spectral_dimension_from_fields_certified':False})
    print('batteries',4*len(out),'slots',116*len(out))
if __name__=='__main__':main()
