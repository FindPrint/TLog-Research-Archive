#!/usr/bin/env python3
"""S76-D exact fractal measure reference and measurement support falsification."""
import argparse
import concurrent.futures as cf
import hashlib
import importlib.util
import json
import math
import pathlib
import sys
import numpy as np

BASE=pathlib.Path(__file__).resolve().parent
P=json.loads((BASE/'protocol.json').read_text())
M=None

def engine():
    global M
    if M is None:
        path=BASE/'monolith.py'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==P['source_sha256']
        spec=importlib.util.spec_from_file_location('tlog_s76d',path)
        M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M
        spec.loader.exec_module(M)
    return M

def rng_for(k,p,g,branch):
    return np.random.default_rng(np.random.SeedSequence([P['seed_namespace'],k,int(round(p*100)),g,branch]))

def clean(o):
    if isinstance(o,dict):return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple,np.ndarray)):return [clean(v) for v in o]
    if isinstance(o,np.generic):return clean(o.item())
    if isinstance(o,float) and not math.isfinite(o):return None
    return o

def dump(path,o):
    path.write_text(json.dumps(clean(o),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')

def analytic(k,p):
    return [k*math.log(2)/math.log(3),-k*(p*math.log(p)+(1-p)*math.log(1-p))/math.log(3),-k*math.log(p*p+(1-p)**2)/math.log(3)]

def metrics(x):
    m=engine()
    return {'TwoNN':m.two_nn_points_detail(x),'LevinaBickel':m.levina_bickel_cloud_detail(x)}

def partition(bits,n,k,p):
    out=[]
    for ell in P['partition_depths']:
        code=bits[:n,:,:ell].reshape(n,k*ell)
        _,counts=np.unique(code,axis=0,return_counts=True)
        probs=counts.astype(float)/n
        den=ell*math.log(3)
        pair=int(np.sum(counts*(counts-1)))
        collision=pair/(n*(n-1))
        vals=[math.log(len(counts))/den,-float(np.sum(probs*np.log(probs)))/den,-math.log(collision)/den if pair else None]
        out.append(dict(ell=ell,occ=len(counts),ordered_collision_pairs=pair,estimated=vals,exact=analytic(k,p),occupancy_entropy_bound=math.log(n)/den))
    return out

def group(task):
    k,p,g=task; depth=P['symbolic_depth']; den=3**depth
    weights=2*np.array([3**j for j in range(depth-1,-1,-1)],dtype=np.int64)
    symbols=(rng_for(k,p,g,1).random((1024+depth+1,k))<p).astype(np.int64)
    numerator=np.stack([np.sum(symbols[t:t+depth]*weights[:,None],axis=0,dtype=np.int64) for t in range(1024+1)])
    assert np.array_equal(numerator[1:],3*numerator[:-1]-2*symbols[:1024]*den+2*symbols[depth:depth+1024])
    direct=numerator.astype(float)/den
    bits=(rng_for(k,p,g,2).random((512,k,depth))<p).astype(np.int64)
    iid=np.sum(bits*weights,axis=-1,dtype=np.int64).astype(float)/den
    truth=analytic(k,p)
    rows=[];parts=[];batteries=[];witness=[]
    for view,(n,unit) in P['iid_views'].items():
        rows.append(dict(k=k,p=p,g=g,source='iid_direct',view=view,n=n,w=None,q=None,unit=unit,truth=truth,estimate=metrics(iid[:n]*unit)))
        if view in ('base','n_half','n_double'):
            parts.append(dict(k=k,p=p,g=g,view=view,n=n,rows=partition(bits,n,k,p)))
    for view,(n,w,unit) in P['path_views'].items():
        q=w//n;assert n*q==w
        slots=np.arange(n)*q
        mat=direct[slots]*unit
        rows.append(dict(k=k,p=p,g=g,source='ordered_path',view=view,n=n,w=w,q=q,unit=unit,truth=truth,estimate=metrics(mat)))
        if view=='base':
            x=mat[:,0]
            for m,tau in P['delay_m_tau']:
                emb,_=engine().takens_embedding(x,m,tau)
                rows.append(dict(k=k,p=p,g=g,source='scalar_delay',view=f'm{m}_tau{tau}',n=n,w=w,q=q,unit=unit,m=m,tau=tau,vectors=len(emb),truth=truth,estimate=metrics(emb)))
    # Tangent measurement by exact digit perturbation staying in same branch for q<=4.
    pert=symbols.copy();pert[15,0]=1-pert[15,0]
    num0=int(numerator[0,0]);np0=int(pert[:depth,0]@weights);delta=abs(np0-num0);assert delta==int(weights[15])
    for q in [0,1,2,4]:
        numq=int(numerator[q,0]);npq=int(pert[q:q+depth,0]@weights)
        dq=abs(npq-numq);assert dq==delta*(3**q)
        witness.append(dict(k=k,p=p,g=g,q=q,initial_difference_numerator=delta,final_difference_numerator=dq,denominator=den,measured_log_multiplier=math.log(dq/delta),true_log_multiplier=q*math.log(3),alias_identity=(q==0 or np.array_equal(direct[np.arange(256)*q],direct[:256*q:q]))))
    if g==P['battery_group'] and k in P['battery_strata_k'] and p in P['battery_p']:
        for v in P['battery_views']:
            if v=='identity':
                x=np.full(256,direct[0,0]);order='ordered_time';dt=1
            elif v=='iid_unordered':
                x=iid[:256,0];order='unordered';dt=None
            else:
                n,w,_=P['path_views'][v];q=w//n;x=direct[np.arange(n)*q,0];order='ordered_time';dt=q
            # q as stride of underlying T, so true per physical slot exponent ln(3), except identity.
            z=engine().s57_qualified_battery(x,order=order,dt=dt,clock_provenance='S76-D exact symbolic integer slots' if dt else None)
            assert len(z['fields'])==29
            batteries.append(dict(k=k,p=p,g=g,view=v,order=order,dt=dt,raw=x.tolist(),qualified=z))
    return rows,parts,witness,batteries

def cat(d,r):
    return None if d is None else -1 if d<r-P['sign_band'] else 1 if d>r+P['sign_band'] else 0

def val(row,e):return row['estimate'][e]['value']

def score(d,r,n,f):
    if d is None:return None
    return (d-r)*{'d_minus_r':1.,'tlog_n':math.log(n),'tsqrt_n':math.sqrt(n),'tlinear_n':n}[f]

def summary(rows,parts,witness,bat):
    S=P['strata']; E=['TwoNN','LevinaBickel']; G=range(P['groups_per_stratum'])
    ix={(x['k'],x['p'],x['g'],x['source'],x['view']):x for x in rows}
    assert len(ix)==len(rows)
    acc=[];st=[];rank=[];units=[];parts_agg=[];gates=[]
    for e in E:
        for k,p in S:
            truth=analytic(k,p)
            for r in P['reference_r']:
                for source,view in [('iid_direct','base'),('ordered_path','base'),('scalar_delay','m8_tau2')]:
                    vals=[val(ix[(k,p,g,source,view)],e) for g in G]
                    ok=[v for v in vals if v is not None];avail=len(ok)
                    acc.append(dict(estimator=e,k=k,p=p,reference=r,source=source,view=view,n_groups=len(vals),available=avail,category_accuracy_by_Dq=[sum(cat(v,r)==cat(d,r) for v in vals)/len(vals) for d in truth],median_abs_deviation_by_Dq=[float(np.median([abs(v-d) for v in ok])) if ok else None for d in truth],median=float(np.median(ok)) if ok else None))
                for source,base,views in [('iid_direct','base',['n_half','n_double']),('ordered_path','base',['n_half','n_double','w_half','w_double']),('scalar_delay','m8_tau2',['m4_tau2','m16_tau2','m8_tau1','m8_tau4'])]:
                    for view in views:
                        a=[val(ix[(k,p,g,source,base)],e) for g in G];b=[val(ix[(k,p,g,source,view)],e) for g in G]
                        comparable=[(x,y) for x,y in zip(a,b) if x is not None and y is not None]
                        st.append(dict(estimator=e,k=k,p=p,reference=r,source=source,view=view,groups=len(a),comparable=len(comparable),flips=sum(cat(x,r)!=cat(y,r) for x,y in comparable)))
            for source in ['iid_direct','ordered_path']:
                for view in ['unit_half','unit_double']:
                    a=[val(ix[(k,p,g,source,'base')],e) for g in G];b=[val(ix[(k,p,g,source,view)],e) for g in G]
                    u=[abs(x-y) for x,y in zip(a,b) if x is not None and y is not None]
                    units.append(dict(estimator=e,k=k,p=p,source=source,view=view,groups=len(a),comparable=len(u),availability_mismatch=sum((x is None)!=(y is None) for x,y in zip(a,b)),max_abs_difference=max(u) if u else None))
        for r in P['reference_r']:
            for f in P['functions']:
                outcomes=[]
                for k,p in S:
                    for g in G:
                        a=ix[(k,p,g,'ordered_path','q1_same_n')];b=ix[(k,p,g,'ordered_path','q4_same_n')]
                        assert a['n']==b['n']
                        va=score(val(a,e),r,a['n'],f);vb=score(val(b,e),r,b['n'],f)
                        if va is not None and vb is not None:outcomes.append(1. if vb>va else .5 if vb==va else 0.)
                rank.append(dict(estimator=e,reference=r,function=f,groups=len(S)*len(G),comparable=len(outcomes),paired_order_accuracy=float(np.mean(outcomes)) if outcomes else None))
        for r in P['reference_r']:
            match=[x['paired_order_accuracy'] for x in rank if x['estimator']==e and x['reference']==r]
            assert len(set(match))==1
        aa=[x for x in acc if x['estimator']==e and x['reference']==4 and x['p']==.5 and x['source']=='iid_direct']
        sn=[x for x in st if x['estimator']==e and x['reference']==4 and x['source']=='iid_direct']
        sd=[x for x in st if x['estimator']==e and x['reference']==4 and x['source']=='scalar_delay']
        rr=next(x for x in rank if x['estimator']==e and x['reference']==4 and x['function']=='tlog_n')
        stable=lambda xx:all(x['comparable']/x['groups']>=.9 and x['flips']/x['comparable']<=.1 for x in xx)
        gates.append(dict(estimator=e,monofractal_iid_base_ref4=all(x['available']/x['n_groups']>=.9 and x['category_accuracy_by_Dq'][0]>=.8 for x in aa),iid_n_stability_ref4=stable(sn),direct_path_rate_ordering_ref4=rr['comparable']/rr['groups']>=.9 and rr['paired_order_accuracy']>=.8,delay_stability_ref4=stable(sd)))
    # exact Dq categories and Tlog values for each factor grid; same d for all map powers.
    exact=[]
    for k,p in S:
        truth=analytic(k,p)
        for n in [128,256,512]:
            for r in P['reference_r']:
                for q in [0,1,2,4]:
                    exact.append(dict(k=k,p=p,n=n,r=r,q=q,true_lambda_per_map_step=q*math.log(3),Dq=truth,categories=[cat(d,r) for d in truth],Tlog=[score(d,r,n,'tlog_n') for d in truth]))
        for view in ['base','n_half','n_double']:
            chosen=[z for z in parts if z['k']==k and z['p']==p and z['view']==view]
            for eidx,ell in enumerate(P['partition_depths']):
                data=[z['rows'][eidx] for z in chosen]
                vals=[[d['estimated'][j] for d in data if d['estimated'][j] is not None] for j in range(3)]
                parts_agg.append(dict(k=k,p=p,view=view,ell=ell,groups=len(data),availability=[len(v) for v in vals],medians=[float(np.median(v)) if v else None for v in vals],truth=truth))
    assert all(w['alias_identity'] and abs(w['measured_log_multiplier']-w['true_log_multiplier'])<=2e-15 for w in witness)
    return dict(groups=len(S)*len(G),rows=len(rows),batteries=len(bat),battery_fields=sum(len(x['qualified']['fields']) for x in bat),tangent_witnesses=len(witness),partition_rows=sum(len(p['rows']) for p in parts),sign_accuracy=acc,stability=st,unit_invariance=units,rate_ordering=rank,partition_summary=parts_agg,analytic_exact=exact,gates=gates)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=pathlib.Path);ap.add_argument('--workers',type=int,default=2);ap.add_argument('--pilot',action='store_true');args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    if args.pilot:
        rows,parts,wit,bat=group((4,.73,99))
        assert len(rows)==19 and len(parts)==3 and len(wit)==4 and not bat
        print('pilot structure passed; no HELD')
        return
    tasks=[(k,p,g) for k,p in P['strata'] for g in range(P['groups_per_stratum'])]
    with cf.ProcessPoolExecutor(max_workers=args.workers) as ex: bundles=list(ex.map(group,tasks))
    r=[x for b in bundles for x in b[0]];p=[x for b in bundles for x in b[1]];w=[x for b in bundles for x in b[2]];b=[x for v in bundles for x in v[3]]
    for name,co in [('estimates',r),('partitions',p),('tangent_witnesses',w),('batteries',b),('summary',summary(r,p,w,b))]:dump(args.out/(name+'.json'),co)
if __name__=='__main__':main()
