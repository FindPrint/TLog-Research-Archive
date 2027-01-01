"""Exploratory FRAP prefix support and F3 metrology, not a detector or predictor."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import argparse, csv, hashlib, json, pathlib, math, re, sys, warnings, collections, importlib.util
import numpy as np
CORE_SHA='8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be'

def write(p,o):
    p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(f):
    with f.open() as s: return list(csv.reader(s))
def rows(f):
    r=load(f);return np.array(r[1:],float)
def regular(t,dt):
    return len(t)>1 and np.isfinite(t).all() and dt>0 and np.all(np.diff(t)>0) and np.max(abs(np.diff(t)-dt))/dt<=.01
def value_clean(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float) and not math.isfinite(x):return None
    if isinstance(x,(int,float,str,bool)) or x is None:return x
    return None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source',type=pathlib.Path);ap.add_argument('core',type=pathlib.Path);ap.add_argument('--out',type=pathlib.Path,required=True);ap.add_argument('--private',type=pathlib.Path,required=True);a=ap.parse_args()
    assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
    spec=importlib.util.spec_from_file_location('tlog',a.core)
    core=importlib.util.module_from_spec(spec);sys.modules['tlog']=core;spec.loader.exec_module(core)
    field_registry=core.h8_registry()['fields'];assert len(field_registry)==29
    receipt=json.loads((a.source/'reserve_receipt.json').read_text())
    for item in receipt['members']:
        f=a.source/'members'/item['name'];assert hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256']
    groups=collections.defaultdict(collections.Counter); counts=collections.Counter()
    support_counts=collections.defaultdict(collections.Counter)
    signed=collections.defaultdict(collections.Counter)
    detail=[]; n_batteries=0
    for ex in sorted((a.source/'members').rglob('*_ExperimentData*.csv')):
        folder=ex.parent;group=folder.parent.name
        meta=dict(load(ex)[1:]);dt=float(meta['Frame time (s):'])
        start=int(meta['Bleach time-point index:'])+1
        views={}
        for channel,pattern in [('bleached','*_BleachRegionMacroData.csv'),('unbleached','*_Non-BleachRegionMacroData.csv'),('difference','*_ProcessedBleachRegionData*.csv')]:
            ar=rows(next(folder.glob(pattern)));views[channel]=ar
        n=len(views['difference'])
        groups[group]['source_cells']+=1
        groups[group]['all_channels_aligned']+=int(all(np.array_equal(v[:,0],views['difference'][:,0]) for v in views.values()))
        profile=load(next(folder.glob('*_ProfileMacroData.csv')))
        xt=np.array([float(re.search(r'\[([^ ]+) s\]',h).group(1)) for h in profile[0][1:]],float)
        p=np.asarray(profile[1:],float)
        dx=np.diff(p[:,0]); profile_ok=bool(np.isfinite(p).all() and len(dx)>0 and np.all(dx>0) and np.max(abs(dx-np.median(dx)))/np.median(dx)<=.01 and start<len(xt))
        groups[group]['spatial_regular_rows']+=int(profile_ok)
        dat={'group':group,'cell':folder.name,'n_total':n,'post_start_index':start,'nominal_dt_s':dt,'physical_length_um':float(meta['Cell length (um):']),
           'profile_rows':len(p),'profile_clock_match':bool(np.allclose(xt,views['difference'][:,0],atol=dt*.01,rtol=0)) if len(xt)==n else False,
           'spatial_qualified':profile_ok,'views':{}}
        if profile_ok:
            # Fixed first eligible spatial snapshot. No temporal inference.
            x=p[:,start+1]
            dat['spatial_snapshot']={'distance_span_um':float(p[-1,0]-p[0,0]),'min':float(np.min(x)),'max':float(np.max(x)),'abs_adjacent_difference_mean':float(np.mean(abs(np.diff(x))))}
        for ch,ar in views.items():
            out={};dat['views'][ch]=out
            for length in (32,64,128):
                key=str(length); v=ar[start:start+length,1];t=ar[start:start+length,0]
                label='QUALIFIED' if len(v)==length and np.isfinite(v).all() and regular(t,dt) else 'REFUSED_LENGTH_CLOCK_OR_VALUES'
                groups[group][f'{ch}_{length}_{label}']+=1
                counts[f'{ch}_{length}_{label}']+=1
                if label!='QUALIFIED':
                    out[key]={'status':label,'n_available':len(v)};continue
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore')
                    r=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=dt,clock_provenance='Borealis exported physical timestamps near nominal interval (1% relative tolerance); no interpolation; C8 independent timing not certified')
                n_batteries+=1
                assert set(r['fields'])==set(field_registry)
                fields={}
                for name,field in r['fields'].items():
                    f={'value':value_clean(field['value']),'status':field['status'],'support':field.get('support_qualification'),'unit':field['unit'],'class':field_registry[name]['h8_class'],'temporal':field['temporal_qualification']}
                    fields[name]=f
                    support_counts[f'{ch}:{length}:{name}'][str(f['status'])]+=1
                out[key]={'status':r['status'],'fields':fields,'C1_extent':float(np.ptp(v)),'C4_lag1_descriptive':float(np.corrcoef(v[:-1],v[1:])[0,1]) if np.std(v[:-1])>0 and np.std(v[1:])>0 else None,'C4_recovery_certified':False}
            if all('fields' in out.get(k,{}) for k in ('32','64')):
                for name in field_registry:
                    f,g=out['32']['fields'][name],out['64']['fields'][name]
                    x,y=f['value'],g['value']
                    if isinstance(x,(float,int)) and not isinstance(x,bool) and isinstance(y,(float,int)) and not isinstance(y,bool) and f['status']==g['status']:
                        # Raw signs only; do not interpret as certified physical changes.
                        sign='up' if y>x else 'down' if y<x else 'equal'
                        signed[f'{ch}:{name}'][sign]+=1
                    else:signed[f'{ch}:{name}']['refused_or_status_changed']+=1
        detail.append(dat)
    write(a.private,{'records':detail})
    nn=sum(x['source_cells'] for x in groups.values())
    out={'core_sha256':CORE_SHA,'n_cells':nn,'n_conditions':len(groups),'battery_calls':n_batteries,'typed_slots':29*n_batteries,
      'n_requested_batteries':nn*3*3,'clock_support':dict(sorted(counts.items())),'groups':{k:dict(v) for k,v in groups.items()},
      'statuses_by_field':{k:dict(v) for k,v in support_counts.items()},'signed_raw_change_32_to_64':{k:dict(v) for k,v in signed.items()},
      'registry':{k:v['h8_class'] for k,v in field_registry.items()},'C7':'REFUSED_NONSTATIONARY_POSTBLEACH_NO_MATCHED_NULL','C8':'NO_INDEPENDENT_CULTURE_TARGET_OR_OPTICAL_RESOLUTION_CERTIFICATION','predictive_evaluation':False,'reference4':'REFUSED_INCOMPATIBLE_ESTIMAND'}
    write(a.out,out)
    print('cells',nn,'batteries',n_batteries,'statuses',dict(counts))
if __name__=='__main__':main()
