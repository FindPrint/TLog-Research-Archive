#!/usr/bin/env python3
"""S123-D: anchored fiducial position differences, one real movie; no raw export."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().with_name('protocol.json')
def hs(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def f(x):return float(x)
def track(a,end,pr,initial=None):
    # The file declares insequence; sorting once is deterministic and retains frame gaps.
    frame=a[:,2].astype(int); assert np.all(a[:,2]==frame)
    assert np.all(np.diff(frame)>=0)
    edges=np.searchsorted(frame,np.arange(end+2))
    seed=a[edges[0]:edges[1]]; seed=seed[seed[:,3]>pr['seed_intensity_strict_gt']]
    seed=seed[np.argsort(seed[:,0],kind='stable')]
    assert len(seed)==12
    tr=np.full((end+1,len(seed),2),np.nan);tr[0]=seed[:,:2]
    last=tr[0].copy()
    for t in range(1,end+1):
        y=a[edges[t]:edges[t+1]]; y=y[y[:,3]>pr['candidate_intensity_strict_gt'],:2]
        if not len(y):continue
        dist=np.linalg.norm(last[:,None,:]-y[None,:,:],axis=2)
        nearest=dist.argmin(axis=1); reverse=dist.argmin(axis=0)
        for j,k in enumerate(nearest):
            if dist[j,k]<pr['gating_distance_strict_lt_nm'] and reverse[k]==j:
                tr[t,j]=y[k];last[j]=y[k]
    return seed,tr

def summary(x):
    norm=np.linalg.norm(x,axis=1); mu=x.mean(axis=0)
    mse=np.mean(norm**2); b=np.dot(mu,mu); centered=np.mean(np.sum((x-mu)**2,axis=1))
    assert np.isclose(mse,b+centered,rtol=1e-12,atol=1e-12)
    return dict(rmse_nm=f(np.sqrt(mse)),mae_norm_nm=f(np.mean(norm)),median_norm_nm=f(np.median(norm)),signed_mean_nm=[f(u) for u in mu],mse_nm2=f(mse),drift_bias_sq_nm2=f(b),centered_msd_nm2=f(centered),mean_drift_fraction=f(b/mse) if mse else None)

def corr(a,b):
    x=a-a.mean(axis=0);y=b-b.mean(axis=0)
    den=np.sqrt(np.sum(x*x)*np.sum(y*y))
    return f(np.sum(x*y)/den) if den else None

def run(path):
    p=json.loads(P.read_text()); s=p['source']; assert hs(path)==s['sha256']; assert Path(path).stat().st_size==s['bytes']
    a=np.loadtxt(path); assert a.shape==(s['n_rows'],4) and np.isfinite(a).all()
    pr=p['tracking']; dev0,dev1=p['dev']; end=p['unused'][0]-1
    seed,tr=track(a,end,pr)
    d=tr[:dev1+1]
    finite=np.isfinite(d).all(2)
    devrows=[]; ids=[]
    spacing=np.linalg.norm(seed[:,None,:2]-seed[None,:,:2],axis=2)
    np.fill_diagonal(spacing,np.inf)
    for i in range(len(seed)):
        med=f(np.nanmedian(np.linalg.norm(d[1:,i]-d[:-1,i],axis=1)))
        cov=f(finite[:,i].mean());near=f(spacing[i].min())
        good=cov>=pr['dev_min_coverage'] and med<=pr['dev_max_median_adjacent_jump_nm'] and near>=pr['dev_min_initial_separation_nm']
        if good:ids.append(i)
        devrows.append(dict(seed_rank=i,coverage=cov,median_adjacent_jump_nm=med,min_seed_spacing_nm=near,qualified=bool(good)))
    out=dict(campaign='S123-D',source_sha256=hs(path),protocol_sha256=hs(P),dev_qualification=devrows,dev_qualified=len(ids),held=[],aggregates={},checks={})
    if len(ids)!=pr['expected_qualified_markers']:
        out['status']='REFUSED_DEV_MARKER_CONTRACT'; return out
    tr=tr[:,ids];d=tr[:dev1+1]
    v=[]
    for j in range(len(ids)):
        m=np.isfinite(d[:,j]).all(1); t=np.arange(dev1+1)[m].astype(float); t-=t.mean()
        v.append(t@d[m,j]/np.dot(t,t))
    shift=p['choices']['shift_frames']; lags=p['choices']['lags_frames'];checks=0
    for bi,(start,stop) in enumerate(p['held_blocks']):
        b=tr[start:stop+1]
        cov=np.isfinite(b).all(2).mean(0)
        block={'block':bi,'range':[start,stop],'coverage':[f(c) for c in cov],'cells':[],'all_marker_coverage_qualified':bool(cov.min()>=pr['held_min_coverage_all_markers_per_block'])}
        for lag in lags:
            t=np.arange(start+shift,stop-lag+1)
            def D(k,t):return tr[t+lag,k]-tr[t,k]
            for ri,(j,k,l) in enumerate(pr['roles']):
                dj=D(j,t);prev=D(j,t-1);dk=D(k,t);wrong=D(k,t-shift);dl=D(l,t)
                m=np.isfinite(np.column_stack([dj,prev,dk,wrong,dl])).all(1)
                cell=dict(triple=ri,lag=lag,lag_s=lag/s['nominal_fps'],common_pairs=int(m.sum()),possible_pairs=len(t),coverage=f(m.mean()))
                if not block['all_marker_coverage_qualified'] or m.mean()<.8:
                    cell['status']='REFUSED_HELD_SUPPORT';block['cells'].append(cell);continue
                tt=t[m];dj=dj[m];dk=dk[m];prev=prev[m];wrong=wrong[m];dl=dl[m]
                rel=dj-dk
                alt=(tr[tt+lag,j]-tr[tt+lag,k])-(tr[tt,j]-tr[tt,k])
                assert np.allclose(rel,alt,rtol=0,atol=1e-8)
                checks+=len(tt)
                arms={'raw':dj,'dev_linear':dj-lag*v[j],'redundant':(dj+prev)/2,'relative':rel,'wrongshift':dj-wrong,'validator':dj-dl}
                cell.update(status='QUALIFIED_OBJECT_NEGATIVE_CONTROL',metrics={key:summary(val) for key,val in arms.items()},target_reference_centered_corr=corr(dj,dk),target_validator_centered_corr=corr(dj,dl),reference_validator_centered_corr=corr(dk,dl),reference_agreement_rmse_nm=summary(dk-dl)['rmse_nm'])
                block['cells'].append(cell)
        out['held'].append(block)
    for lag in lags:
        B=[]
        for b in out['held']:
            cells=[c for c in b['cells'] if c['lag']==lag]
            qual=[c for c in cells if c['status']=='QUALIFIED_OBJECT_NEGATIVE_CONTROL']
            if len(qual)!=4:continue
            ar={k:f(np.mean([c['metrics'][k]['rmse_nm'] for c in qual])) for k in qual[0]['metrics']}
            B.append(dict(block=b['block'],macro_rmse_nm=ar))
        M={k:f(np.mean([b['macro_rmse_nm'][k] for b in B])) for k in B[0]['macro_rmse_nm']} if B else {}
        ag=dict(lag_s=lag/s['nominal_fps'],qualified_blocks=len(B),blocks=B,macro_rmse_nm=M)
        if B:
            ag['relative_gain_over_redundant_fraction']=1-M['relative']/M['redundant'] if M['redundant'] else None
            ag['relative_lower_than_redundant_blocks']=sum(b['macro_rmse_nm']['relative']<b['macro_rmse_nm']['redundant'] for b in B)
            ag['relative_lower_than_wrongshift_blocks']=sum(b['macro_rmse_nm']['relative']<b['macro_rmse_nm']['wrongshift'] for b in B)
        ag['primary_descriptive_gate']=bool(M and len(B)==10 and M['relative']<.7*M['redundant'] and ag['relative_lower_than_redundant_blocks']>=7) if lag in (60,240) else None
        out['aggregates'][str(lag)]=ag
    out['status']='OBJECT_REFERENCE_NEGATIVE_CONTROL_ONLY';out['checks']={'contrast_identity_endpoints':checks,'n_qualified_cells':sum(c['status']=='QUALIFIED_OBJECT_NEGATIVE_CONTROL' for b in out['held'] for c in b['cells']),'n_refused_cells':sum(c['status']!='QUALIFIED_OBJECT_NEGATIVE_CONTROL' for b in out['held'] for c in b['cells'])}
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    r=run(a.source); Path(a.output).write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
