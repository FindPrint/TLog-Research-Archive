"""Independent audit: raw synthetic axes, actual representative F3 calls, reaction aggregation."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,json,hashlib,sys,importlib.util,warnings
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('--result',required=True);p.add_argument('--derived',required=True);p.add_argument('--raw',required=True);p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=json.load(open(a.result));d=json.load(open(a.derived));rr=np.load(a.raw)['raw'];rows=d['rows'];modes=('N','C1','C2','C3','C4','C5','C6','MIX','I4','I6','CAL')
    assert rr.shape==(220,192,7) and len(rows)==220
    assert hashlib.sha256(Path(a.core).read_bytes()).hexdigest()==r['core_sha256']
    s=importlib.util.spec_from_file_location('s121audit',a.core);core=importlib.util.module_from_spec(s);sys.modules[s.name]=core;s.loader.exec_module(core)
    ck=Counter();mx=0.;stats=defaultdict(Counter);med=defaultdict(list)
    for g in range(20):
        k=g*len(modes);by={n:rows[k+i] for i,n in enumerate(modes)};raw={n:rr[k+i] for i,n in enumerate(modes)}
        for n,v in raw.items():assert by[n]['mode']==n and by[n]['group']==g
        for x,y in [('N','C3'),('C4','I4'),('C6','I6')]:
            assert np.array_equal(raw[x][:,:4],raw[y][:,:4]);assert by[x]['profiles']==by[y]['profiles'];ck['exact_observation_alias']+=1
        for j in range(3):
            e=float(np.max(abs((raw['CAL'][:,j]-3)/2-raw['CAL'][:,j+4])));assert e<1e-12;mx=max(mx,e);ck['calibration_independent_check']+=1
        x=raw['C6'][:,0];assert np.allclose(x[1:],4*x[:-1]*(1-x[:-1]),atol=0,rtol=0);ck['logistic_recurrence']+=1
        assert np.array_equal(raw['I4'][:,5],raw['N'][:,5]) and np.array_equal(raw['I6'][:,4],raw['N'][:,4]);ck['sensor_latent_ref_check']+=2
        # C5 coupling is exactly the documented quadratic and context sign (subtraction tolerates rounding).
        diff=raw['C5'][:,1]-raw['N'][:,1];assert np.allclose(diff,.8*raw['C5'][:,3]*raw['C5'][:,0]**2,atol=1e-14,rtol=0);ck['context_coupling']+=1
        if g>=10:
            for n,b in by.items():
                if n=='N':continue
                for ax,vals in b['profiles'].items():
                    for key,v in vals.items():
                        w=by['N']['profiles'][ax][key]
                        tag=n+'|'+ax+'|'+key
                        if isinstance(w,(int,float)) and isinstance(v,(int,float)):
                            delta=v-w;eps=32*np.spacing(max(1.,abs(w),abs(v)))
                            status='up' if delta>eps else 'down' if delta< -eps else 'resolved_same';med[tag].append(delta)
                        elif isinstance(v,str) and isinstance(w,str):status='category_same' if v==w else 'category_change'
                        else:status='not_jointly_available'
                        stats[tag][status]+=1
        # Recompute actual F3 battery on representative raw temporal, spatial and spectral axes.
        if g in (10,11):
            for mode in ('N','C4','C6'):
                v=raw[mode];fr=np.abs(np.fft.rfft(v[:,0]-np.mean(v[:,0])))
                for axis,vec,kind in [('X',v[:,0],'time'),('Y',v[:,1],'time'),('V',v[:,2],'space'),('F',fr,'frequency')]:
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore')
                        b=core.s57_qualified_battery(vec[:48],backend='f3',order='ordered_time' if kind=='time' else 'unordered',dt=1. if kind=='time' else None,clock_provenance='independent synthetic declared audit' if kind=='time' else None)
                    for k,f in b['fields'].items():
                        val=f['value'] if f['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
                        assert val==by[mode]['profiles'][axis+'48'][k];ck['representative_direct_F3_fields']+=1
                        if kind!='time':assert f['temporal_qualification']=='NOT_QUALIFIED_UNORDERED_ROWS';ck['non_time_temporal_refusal']+=1
    for tag,c in stats.items():
        out=r['responses']['per_field_mode_axis'][tag];expected=dict(c)
        assert all(out[k]==v for k,v in expected.items())
        assert out['median_delta']==(float(np.median(med[tag])) if med[tag] else None)
        ck['reaction_aggregate_recomputed']+=1
    # Independent graph edge counting and actual spectra of graph Laplacian.
    for mode,chord in [('N',False),('C3',True)]:
        G=np.zeros((192,192))
        for j in range(192):
            for k in ((1,7) if chord else (1,)):
                G[j,(j+k)%192]=G[(j+k)%192,j]=1
        deg=G.sum(axis=1);eig=np.linalg.eigvalsh(np.diag(deg)-G);q=r['graph_witness'][mode]
        assert int(G.sum()/2)==q['edges'] and int(deg.min())==q['degree_min'] and abs(eig[1]-q['spectral_gap'])<1e-12;ck['graph_metric_recalculated']+=1
    out={'checks':dict(ck),'max_calibration_residual':mx,'raw_sha256':hashlib.sha256(Path(a.raw).read_bytes()).hexdigest(),'scope':'independent raw-derived alias and field response audit, no model refit'}
    Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
