"""Independent readers, algebraic return recurrence, SVD/distance and selected native/F3 calls."""
import argparse,hashlib,json,math,sys
from pathlib import Path
from fractions import Fraction
from collections import Counter
import numpy as np
from scipy.spatial.distance import pdist
import run

def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--result',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 r=json.loads(Path(a.result).read_text()); assert r['core_sha256']==run.CORE_SHA; m=run.load(a.core)
 G=r['geometry_rows']; C=Counter()
 assert len(G)==(3+4)*2*10*11 and len({(z['split'],z['d'],z['family'],z['rep'],z['view']) for z in G})==len(G); C['world_count']+=2
 # Verify all ranks and actual acquisition hashes using independent row selection and generated worlds.
 for z in G:
    d=z['d']; base=run.make_world(d,z['family'],z['split'],z['rep']); view,cap,obs=run.view(base,d,z['view'])
    arr=view.copy(); arr[arr==0]=0.; order=np.lexsort(tuple(arr[:,j] for j in range(arr.shape[1]-1,-1,-1))); arr=arr[order]
    if len(arr)>cap:arr=arr[np.sort(np.random.default_rng(run.SEED).choice(len(arr),cap,replace=False))]
    assert hashlib.sha256(np.ascontiguousarray(arr,dtype='<f8').tobytes()).hexdigest()==z['retained_sha256'];C['retained_hash']+=1
    assert obs==z['d_observed'] and len(view)==z['n_input'] and len(arr)==z['n_retained'] and len(np.unique(arr,axis=0))==z['unique_retained'];C['geometry_metadata']+=4
    assert set(z['fields'])==set(run.METHODS);C['method_names']+=1
    if z['view']=='offset_2p54':
        assert len(np.unique(arr,axis=0))==1 and all(v['value'] is None for v in z['fields'].values());C['loss_refusals']+=7
    if z['view'] in ('raw','projection','rotate','scale_2p16','translate','stride2','cap160','rotate_cap160','reverse_rows'):
        assert z['fields']['direct_rank']['value']==obs;C['rank_exact']+=1
    if z['split']=='HELD' and z['rep']==0 and z['family']=='cuboid' and z['view'] in ('raw','rotate','projection','offset_2p54','cap160','rotate_cap160'):
        f=m.s80_f3_cloud_detail(view,order='unordered',max_points=cap,seed=run.SEED,k=10,theiler=0)
        for name,nm in [('f3_twonn','TwoNN'),('f3_lb','LevinaBickel')]:
            assert z['fields'][name]['value']==f[nm]['value'] and z['fields'][name]['status']==f[nm]['status'];C['independent_core_checks']+=2
        for name,g in [('native_twonn',m.two_nn_points_detail),('native_lb',m.levina_bickel_cloud_detail),('pca95',m.s46_pca95_cloud_detail)]:
            t=g(arr);assert z['fields'][name]['value']==t['value'] and z['fields'][name]['status']==t['status'];C['independent_core_checks']+=2
 # Capped canonical selection is also invariant to row reversal in both frames;
 # compare complete qualified output and its selected multiset, not paired estimates only.
 for split,d,family,rep in [(s,d,f,rp) for s,n in [('DEV',3),('HELD',4)] for d in run.DIMS for f in run.FAMILIES for rp in range(n)]:
    base=run.make_world(d,family,split,rep)
    for cloud in (base,base@run.rotation()):
        a0=m.s80_f3_cloud_detail(cloud,order='unordered',max_points=run.BUDGET,seed=run.SEED,k=10,theiler=0)
        a1=m.s80_f3_cloud_detail(cloud[::-1],order='unordered',max_points=run.BUDGET,seed=run.SEED,k=10,theiler=0)
        assert a0==a1
        C['capped_canonical_reversal_complete']+=1
 # Calibration check via normal-equation closed form, independent of lstsq.
 for name in run.METHODS:
    pairs=[(z['fields'][name]['value'],z['d']) for z in G if z['split']=='DEV' and z['view']=='raw' and z['fields'][name]['value'] is not None]
    x=np.array([p[0] for p in pairs]);y=np.array([p[1] for p in pairs]);a0=r['calibration'][name]
    if np.ptp(x)==0: assert a0['status']=='NOT_ESTIMABLE';continue
    slope=float(np.sum((x-x.mean())*(y-y.mean()))/np.sum((x-x.mean())**2));ic=float(y.mean()-slope*x.mean())
    assert abs(slope-a0['b'])<1e-12 and abs(ic-a0['a'])<1e-12;C['calibration']+=2
 # Verify aggregate observed MAEs independent of main aggregate function.
 for mode in run.VIEWS:
    for name in run.METHODS:
        vals=[(z['fields'][name]['value'],z['d_observed']) for z in G if z['split']=='HELD' and z['view']==mode and z['fields'][name]['value'] is not None]
        exp=r['geometry_summary'][mode][name]
        assert len(vals)==exp['available'];C['availability']+=1
        if vals:
            err=math.fsum(abs(v-d) for v,d in vals)/len(vals)
            assert abs(err-exp['mae_observed'])<1e-12;C['mae']+=1
 # Exact independent coefficient recurrence p(t+1)=p(t)*(2t+1)/(2t+2).
 p1={0:Fraction(1)}
 for t in range(0,256):p1[t+1]=p1[t]*Fraction(2*t+1,2*t+2)
 for z in r['physical_rows']:
    D,q,T=z['d'],z['q'],z['T']
    s1=sum((t**q*p1[t]**D for t in range(T,2*T)),Fraction())
    s2=sum((t**q*p1[t]**D for t in range(2*T,4*T)),Fraction())
    assert hashlib.sha256(str(s1).encode()).hexdigest()==z['q_shell1_exact_sha256'];C['exact_shell_digest']+=1
    assert hashlib.sha256(str(s2).encode()).hexdigest()==z['q_shell2_exact_sha256'];C['exact_shell_digest']+=1
    assert math.log2(float(s2/s1))==z['h']; C['exact_shell_h']+=1
    assert -2*math.log2(float(p1[2*T]**D/p1[T]**D))==z['d_return_lag'];C['return_dimension']+=1
 for split in ('DEV','HELD'):
    for q in ('None','0','1','2'):
        s=[z for z in r['physical_rows'] if z['split']==split and (q=='None' or z['q']==int(q))]
        for R in range(1,11):
            loss=math.fsum(abs((R-z['d'])/2-z['h']) for z in s)/len(s)
            assert abs(loss-r['physical_summary'][split][q]['ref_mae'][str(R)])<1e-12; C['reference_fixed_mae']+=1
 out={'assertions':sum(C.values()),'checks':dict(C),'scope':'independent arithmetic/reaggregation and representative actual core calls; no third-party raw'}
 Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 print(out)
if __name__=='__main__':main()
