"""Spot-audit actual S122-B F3 batteries and signed temporal reversal."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import collections,hashlib,importlib.util,json,sys,warnings,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
CORE=ROOT.parent/'s120/A/TLog_V3_6_1_Universel_Candidate.py'
SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==SHA
spec=importlib.util.spec_from_file_location('core_s122_review',CORE);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
reg=m.h8_registry()['fields'];assert len(reg)==29
z=np.load(ROOT/'B/private/paths.npz')
rows=json.loads((ROOT/'B/private/measurements.json').read_text())
ctr=collections.Counter()
def ck(n,x):ctr[n]+=1;assert x,n
lookup={}
for row in rows:
    k=(tuple(row['key']),row['variant']);ck('unique_view',k not in lookup);lookup[k]=row
    for v in row['views'].values():
        ck('complete_six_fluxes',len(v['fields'])==6)
        for f,b in v['fields'].items():
            ck('all_29_fields',set(b['fields'])==set(reg))
            for name,q in b['fields'].items():
                ck('field_class',q['class']==reg[name]['h8_class'])
def source(key,v):
    i,j,s,b,o=key;L=(8,12)[j];X=z['X']
    if v=='clean':return X[key]
    if v=='reversed':return X[key][::-1].copy()
    return z[v][i,j,b,o]
def clean(x):
    if isinstance(x,np.generic):x=x.item()
    return None if isinstance(x,float) and not math.isfinite(x) else x
for key,v,n in [((0,0,1,0,2),'clean',64),((1,1,1,1,0),'clean',128),((0,1,1,1,2),'noise',64),((1,0,1,0,0),'coarse',64),((1,1,1,0,2),'reflected',64),((0,0,1,0,2),'reversed',256)]:
    p=source(key,v)[:n];L=(8,12)[key[1]]
    ang=2*np.pi*p/L;table={(0,0):0,(1,0):1,(1,1):2,(0,1):3}
    ph=np.array([table[tuple(x%2)] for x in p])*np.pi/2
    flux={'cos_x':np.cos(ang[:,0]),'sin_x':np.sin(ang[:,0]),'cos_y':np.cos(ang[:,1]),'sin_y':np.sin(ang[:,1]),'plaquette_cos':np.cos(ph),'plaquette_sin':np.sin(ph)}
    for name,x in flux.items():
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            f=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='declared unit Markov simulation tick; not an experimental sensor clock')
        old=lookup[key,v]['views'][str(n)]['fields'][name]
        ck('actual_battery_status',f['status']==old['status'])
        for a,q in f['fields'].items():
            ck('actual_field',clean(q['value'])==old['fields'][a]['value'] and q['status']==old['fields'][a]['status'] and q['unit']==old['fields'][a]['unit'])
for (key,v),row in lookup.items():
    if v!='reversed':continue
    a=lookup[key,'clean']['views']['256'];b=row['views']['256']
    for f in a['power']:
        ck('power_reversal',all(x==y or (x is not None and y is not None and abs(x-y)<1e-12) for x,y in zip(a['power'][f],b['power'][f])))
    for f in a['cross_phase']:
        ck('phase_reversal',all(x==y==None or (x is not None and y is not None and abs(x+y)<1e-12) for x,y in zip(a['cross_phase'][f],b['cross_phase'][f])))
print(json.dumps({'assertions':sum(ctr.values()),'checks':dict(ctr),'measurements_sha256':hashlib.sha256((ROOT/'B/private/measurements.json').read_bytes()).hexdigest(),'scope':'all typed slots schema; representative 36 actual F3 banks; signed FFT reversal; no model refit'},sort_keys=True,indent=2))
