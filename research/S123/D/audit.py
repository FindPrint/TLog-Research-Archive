#!/usr/bin/env python3
"""Independent tracking implementation and arithmetic recheck; explanatory MSE identity on accepted cells only."""
import argparse, hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from collections import defaultdict

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
P=Path(__file__).resolve().with_name('protocol.json')
def run(source,result):
    p=json.loads(P.read_text());r=json.loads(Path(result).read_text());assert sha(P)==r['protocol_sha256'];assert sha(source)==p['source']['sha256']==r['source_sha256']
    rows=defaultdict(list)
    for line in Path(source).open():
        if line.startswith('#'):continue
        x,y,t,i=map(float,line.split()); assert t==int(t);rows[int(t)].append((x,y,i))
    seed=sorted([(x,y) for x,y,i in rows[0] if i>100000]);assert len(seed)==12
    z=np.full((12500,12,2),np.nan);z[0]=seed
    last=np.array(seed)
    brightness=np.full((12500,12),np.nan); lost=np.full((12500,12),-1,dtype=int)
    # Diagnostics: 0 matched, 1 nearby localization below threshold only, 2 no localization within gate, 3 nearby bright not uniquely assigned.
    for j,pt in enumerate(seed):brightness[0,j]=next(i for x,y,i in rows[0] if (x,y)==pt);lost[0,j]=0
    assignments=0
    for t in range(1,len(z)):
        full=np.asarray(rows[t],dtype=float).reshape(-1,3); bright=full[full[:,2]>50000];xy=bright[:,:2]
        if len(full):
            distall,_=cKDTree(full[:,:2]).query(last,k=1);lost[t]=np.where(distall<300,1,2)
        else:lost[t]=2
        if not len(xy):continue
        d,idx=cKDTree(xy).query(last,k=1);_,back=cKDTree(last).query(xy,k=1)
        m=(d<300)&(back[idx]==np.arange(len(seed)))
        lost[t,(d<300)&~m]=3;lost[t,m]=0
        z[t,m]=xy[idx[m]];brightness[t,m]=bright[idx[m],2];last[m]=xy[idx[m]];assignments+=int(m.sum())
    evidence=[];checks=0
    assert r['dev_qualified']==len(seed)
    for b in r['held']:
        start,stop=b['range']; cov=np.isfinite(z[start:stop+1]).all(2).mean(0)
        assert np.array_equal(cov,np.asarray(b['coverage']));checks+=len(cov)
        gate=bool(np.min(cov)>=.95)
        assert gate==b['all_marker_coverage_qualified'];checks+=1
        for c in b['cells']:
            j,k,l=p['tracking']['roles'][c['triple']];h=c['lag'];t=np.arange(start+120,stop-h+1)
            # explicit completeness on the endpoint positions, not deltas.
            M=np.ones(len(t),bool)
            for i,offs in ((j,(-1,0,h-1,h)),(k,(-120,h-120,0,h)),(l,(0,h))):
                for dt in offs:M&=np.isfinite(z[t+dt,i]).all(1)
            assert int(M.sum())==c['common_pairs'];checks+=1
            accepted=gate and M.mean()>=.8
            assert accepted==(c['status']=='QUALIFIED_OBJECT_NEGATIVE_CONTROL');checks+=1
            if not accepted:continue
            tt=t[M]
            def delta(i,offset=0):return z[tt+offset+h,i]-z[tt+offset,i]
            A,B,C,W,L=delta(j),delta(j,-1),delta(k),delta(k,-120),delta(l)
            # Fit DEV via independent polyfit with finite-only inputs, to check held baseline
            tdev=np.arange(2500);finit=np.isfinite(z[:2500,j]).all(1)
            slope=np.array([np.polyfit(tdev[finit],z[:2500,j,d][finit],1)[0] for d in (0,1)])
            arm={'raw':A,'dev_linear':A-h*slope,'redundant':(A+B)/2,'relative':A-C,'wrongshift':A-W,'validator':A-L}
            def mse(A):return float(np.einsum('ij,ij->',A,A)/len(A))
            def cross(A,B):return float(np.einsum('ij,ij->',A,B)/len(A))
            for n,u in arm.items():
                # The root metric combines axes by Euclidean norm, not average absolute components.
                got=c['metrics'][n]['rmse_nm'];want=np.sqrt(mse(u))
                assert np.isclose(got,want,rtol=1e-10,atol=1e-10),(n,got,want);checks+=1
                absnorm=np.sqrt(np.sum(u*u,axis=1))
                assert np.isclose(c['metrics'][n]['mae_norm_nm'],absnorm.mean(),rtol=1e-12);checks+=1
                assert np.allclose(c['metrics'][n]['signed_mean_nm'],u.mean(0),rtol=1e-10,atol=1e-10);checks+=2
            pred_rel=mse(A)+mse(C)-2*cross(A,C);pred_red=(mse(A)+mse(B)+2*cross(A,B))/4
            assert np.isclose(pred_rel,mse(arm['relative']),rtol=1e-12,atol=1e-10)
            assert np.isclose(pred_red,mse(arm['redundant']),rtol=1e-12,atol=1e-10);checks+=2
            evidence.append({'block':b['block'],'triple':c['triple'],'lag':h,'mse_raw_nm2':mse(A),'mse_reference_nm2':mse(C),'twice_cross_to_cancel_nm2':2*cross(A,C),'mse_relative_nm2':pred_rel,'mse_redundant_nm2':pred_red,'relative_minus_redundant_nm2':pred_rel-pred_red})
    aggregate={}
    for h in p['choices']['lags_frames']:
        a=[x for x in evidence if x['lag']==h]; f=lambda k:float(np.mean([x[k] for x in a]))
        aggregate[str(h)]={'n_cells':len(a),**{k:f(k) for k in ('mse_raw_nm2','mse_reference_nm2','twice_cross_to_cancel_nm2','mse_relative_nm2','mse_redundant_nm2','relative_minus_redundant_nm2')}}
    assert len(evidence)==r['checks']['n_qualified_cells']
    assert all(not r['aggregates'][str(h)]['primary_descriptive_gate'] for h in (60,240));checks+=3
    loss_diagnostic=[]
    for j in range(12):
        missing=np.flatnonzero(lost[:,j]!=0);byblock=[]
        for b in r['held']:
            start,stop=b['range'];x=brightness[start:stop+1,j];l=lost[start:stop+1,j];finit=x[np.isfinite(x)]
            assert len(finit)==int(np.sum(l==0));checks+=1
            byblock.append({'block':b['block'],'matched':int((l==0).sum()),'near_below_threshold_only':int((l==1).sum()),'no_localization_in_gate':int((l==2).sum()),'bright_mutual_conflict':int((l==3).sum()),'matched_intensity_median_ADC':float(np.median(finit)) if len(finit) else None,'matched_intensity_p05_ADC':float(np.quantile(finit,.05)) if len(finit) else None})
        loss_diagnostic.append({'marker_rank':j,'first_missing_frame':int(missing[0]) if len(missing) else None,'dev_intensity_median_ADC':float(np.nanmedian(brightness[:2500,j])),'held_blocks':byblock})
    return {'scope':'Independent cKDTree tracker, aggregate/endpoint check; MSE identities explanatory after main results, no selection or modified qualification, no new adoption. Exact identity does not assume independent noise. No coordinates included.','checks':checks,'matched_localizations_held_and_dev':assignments,'explanatory':aggregate,'cell_diagnostics':evidence,'marker_loss_diagnostic':loss_diagnostic}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--result',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    Path(a.out).write_text(json.dumps(run(a.source,a.result),indent=2,sort_keys=True,allow_nan=False)+'\n')
