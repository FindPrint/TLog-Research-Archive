#!/usr/bin/env python3
"""Actual S57-qualified F3 batteries (exact copy dedup only) and direct observables."""
import os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[env]='1'
import argparse,collections,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from generate import LABELS
CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
PROTOCOL_SHA='4f81fd1c767c0956c519aff2be968a4ab1889d658c5769a9156c34270cfc4e3f'
VIEWS=('RAW','REL','RES');SCALES=(48,80,128);CORE=None;REG=None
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
    spec=importlib.util.spec_from_file_location('s124_monolith',core);CORE=importlib.util.module_from_spec(spec);sys.modules[spec.name]=CORE;spec.loader.exec_module(CORE)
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
def process(g):
    rows=[];cache={};actual=0;requests=0;missing=0
    for label in range(3):
        raw=Z['raw'][g,label];views={'RAW':raw,'REL':raw-Z['fixed'][g,label] if Z['valid'][g,label,0] else None,
                                      'RES':raw-Z['mobile'][g,label] if Z['valid'][g,label,1] else None}
        out={}
        for v in VIEWS:
          out[v]={}
          for n in SCALES:
            out[v][str(n)]={}
            for axis in range(2):
              requests+=1
              if views[v] is None:
                missing+=1
                q={'status':'REFUSED_MISSING_REFERENCE','fields':{f:{'value':None,'status':'REFUSED_MISSING_REFERENCE','unit':REG[f].get('unit'),'class':REG[f]['h8_class']} for f in REG},
                          'direct':{k:None for k in DIRECT}}
              else:
                x=np.ascontiguousarray(views[v][:n,axis])
                key=(n,x.tobytes())
                if key not in cache:
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore')
                        b=CORE.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic declared dt=1; not physical sensor clock')
                    assert set(b['fields'])==set(REG) and b['physical_qualification']=='NOT_ESTABLISHED'
                    q={'status':b['status'],'fields':{f:{'value':clean(t['value']),'status':t['status'],'unit':t['unit'],'class':REG[f]['h8_class']} for f,t in b['fields'].items()},'direct':direct(x)}
                    cache[key]=q;actual+=1
                else:q=cache[key]
              out[v][str(n)][str(axis)]=q
        rows.append({'group':g,'split':'DEV' if g<32 else 'HELD','context':str(Z['context'][g]),'ratio':float(Z['ratio'][g]),'background':int(Z['background'][g]),'rep':int(Z['rep'][g]),'label':label,'mechanism':LABELS[label],
                     'views':out,'marker_valid':Z['valid'][g,label].tolist()})
    # Exact observed raw alias must yield identical fields and direct statistics across triplet.
    assert rows[0]['views']['RAW']==rows[1]['views']['RAW']==rows[2]['views']['RAW']
    return rows,(requests,actual,missing)
def main():
    p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);p.add_argument('summary',type=Path);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    assert sha(a.core)==CORE_SHA and sha(Path(__file__).with_name('PROTOCOL_S124_B_FR.md'))==PROTOCOL_SHA
    rows=[];counts=np.zeros(3,np.int64);b=collections.Counter();f=collections.Counter()
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),str(a.raw))) as ex:
        for ii,(r,c) in enumerate(ex.map(process,range(64)),1):
            rows.extend(r);counts+=c
            for z in r:
                for v,s in z['views'].items():
                    for n,t in s.items():
                        for ax,d in t.items():
                            b[(z['context'],v,n,d['status'])]+=1
                            for nn,e in d['fields'].items():f[(z['context'],v,n,nn,e['status'])]+=1
            if ii%6==0:print('groups',ii,'requests/actual/missing',counts.tolist(),flush=True)
    dump(a.output,rows)
    requests,actual,missing=map(int,counts)
    sm={'source_sha256':sha(a.raw),'core_sha256':CORE_SHA,'protocol_sha256':PROTOCOL_SHA,'measurements_sha256':sha(a.output),
        'groups':64,'worlds':192,'requested_semantic_batteries':requests,'actual_unique_f3_calls':actual,'missing_refused_batteries':missing,'deduplicated_exact':requests-actual-missing,
        'semantic_slots':requests*29,'battery_status':{'|'.join(k):v for k,v in b.items()},'field_status':{'|'.join(k):v for k,v in f.items()}}
    dump(a.summary,sm);print('summary',requests,actual,missing,flush=True)
if __name__=='__main__':main()
