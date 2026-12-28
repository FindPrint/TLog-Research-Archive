#!/usr/bin/env python3
"""S75-D independent physical vs observation geometry. See protocol.json."""
import argparse, concurrent.futures as cf, hashlib, importlib.util, json, math, os, pathlib, sys
import numpy as np
from collections import defaultdict
BASE=pathlib.Path(__file__).resolve().parent
P=json.loads((BASE/'protocol.json').read_text())
M=None

def engine():
    global M
    if M is None:
        path=BASE/'monolith.py'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==P['source_sha256']
        spec=importlib.util.spec_from_file_location('tlog_s75d',path); M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
    return M

def seed(*keys):
    return np.random.default_rng(np.random.SeedSequence([P['seed_namespace'],*keys]))

def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
    if isinstance(x,np.generic):return clean(x.item())
    if isinstance(x,float) and not math.isfinite(x):return None
    return x

def dump(path,x):
    path.write_text(json.dumps(clean(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')

def transform(raw,top,D,d,L,unit):
    """Output observed spatial embedding and scalar observation in physical units."""
    if top=='reflect':
        q=L-np.abs(np.remainder(raw,2*L)-L)
        cloud=np.pad(q,((0,0),(0,D-d)))
    elif top=='periodic':
        a=2*np.pi*np.remainder(raw,L)/L
        q=L/(2*np.pi)*np.cos(a)
        cloud=L/(2*np.pi)*np.concatenate((np.cos(a),np.sin(a)),axis=1)
    elif top=='free':
        q=raw
        cloud=np.pad(q,((0,0),(0,D-d)))
    else:raise ValueError(top)
    return cloud*unit,q[:,0]*unit

def metrics(mat):
    m=engine()
    return {'TwoNN':m.two_nn_points_detail(mat),'LevinaBickel':m.levina_bickel_cloud_detail(mat)}

def process_group(task):
    D,d,g=task; rng=seed(1,D,d,g); initial=rng.random(d); path=np.vstack((np.zeros((1,d)),np.cumsum(rng.normal(size=(1023,d))/math.sqrt(32),axis=0)))
    iid_initial=rng.random((512,d)); iid_increment=rng.normal(size=(512,d))*4
    rows=[]; batteries=[]
    for top in P['topologies']:
        for view,(n,w,L,unit) in P['observed_views_n_w_L_unit'].items():
            # path times are integer original slots, no rounding or future data
            step=w*32//n; assert step*n==w*32
            slots=np.arange(n)*step
            raw=initial*L+path[slots]
            mat,x=transform(raw,top,D,d,L,unit)
            row=dict(D=D,d=d,g=g,topology=top,view=view,source='path_direct',n=n,w=w,L=L,unit=unit,estimates=metrics(mat)); rows.append(row)
            if view in P['iid_views']:
                imat,_=transform(iid_initial[:n]*L+iid_increment[:n],top,D,d,L,unit)
                rows.append(dict(D=D,d=d,g=g,topology=top,view=view,source='iid_direct',n=n,w=None,L=L,unit=unit,estimates=metrics(imat)))
            if view=='base':
                for m,tau in P['embedding_m_tau']:
                    emb,_=engine().takens_embedding(x,m,tau)
                    rows.append(dict(D=D,d=d,g=g,topology=top,view=f'm{m}_tau{tau}',source='scalar_delay',n=n,w=w,L=L,unit=unit,m=m,tau=tau,n_vectors=len(emb),estimates=metrics(emb)))
                if g<3:
                    z=engine().s57_qualified_battery(x,order='ordered_time',dt=w/n,clock_provenance='S75-D exact integer grid')
                    assert len(z['fields'])==29
                    batteries.append(dict(D=D,d=d,g=g,topology=top,n=n,w=w,L=L,raw=x.tolist(),qualified=z))
    return rows,batteries

def physical_modes():
    out=[]; N=8192
    for d in [2,4,8]:
        for L in [.5,1.,2.]:
            for fraction in [.125,.25]:
                t=L*L*fraction
                for top in P['topologies']:
                    rng=seed(2,d,int(L*2),int(fraction*8),P['topologies'].index(top)); initial=rng.random((N,d))*L; raw=initial+rng.normal(size=(N,d))*math.sqrt(t)
                    if top=='free':
                        each=np.sum((raw-initial)**2,axis=1); expected=d*t; rate=None; kind='MSD'
                    else:
                        fac=math.pi if top=='reflect' else 2*math.pi
                        if top=='reflect': q=L-np.abs(np.remainder(raw,2*L)-L)
                        else:q=np.remainder(raw,L)
                        # One scalar eigenfunction per independent particle; divide by E[cos²]=1/2 exactly.
                        each=2*np.cos(fac*initial[:,0]/L)*np.cos(fac*q[:,0]/L); rate=fac*fac/(2*L*L);expected=math.exp(-rate*t);kind='normalized_mode_correlation'
                    avg=float(np.mean(each));se=float(np.std(each,ddof=1)/math.sqrt(N))
                    out.append(dict(d=d,D=d,L=L,t=t,N_particles=N,topology=top,statistic=kind,expected=expected,estimated=avg,SE=se,standardized_error=(avg-expected)/se,rate=rate))
    return out

def sign(x,r):
    return None if x is None else -1 if x<r-P['sign_band'] else 1 if x>r+P['sign_band'] else 0

def value(row,e):return row['estimates'][e]['value']

def auc_pair(a,b):
    return None if a is None or b is None else (1.0 if a<b else 0.5 if a==b else 0.0)

def score(d,n,L,r,f):
    if d is None:return None
    diff=d-r
    return {'d_minus_r':lambda:diff,'tlog_n':lambda:diff*math.log(n),'tsqrt_n':lambda:diff*math.sqrt(n),'tlinear_n':lambda:diff*n,'tlog_L':lambda:diff*math.log(L)}[f]()

def summarize(rows,bat,pm):
    ix={(r['D'],r['d'],r['g'],r['topology'],r['source'],r['view']):r for r in rows}; assert len(ix)==len(rows)
    estimators=['TwoNN','LevinaBickel']; exact=[]; sign_accuracy=[]; stability=[]; ranking=[]; unit=[]; delay=[]
    for e in estimators:
        for source in ['iid_direct','path_direct']:
            # 72 independent groups but 3 correlated topologies; separate topology strata.
            for top in P['topologies']:
                for r in P['reference_r']:
                    for d in [2,4,8]:
                        chosen=[x for x in rows if x['source']==source and x['topology']==top and x['view']=='base' and x['d']==d]
                        vals=[value(x,e) for x in chosen]; available=[v for v in vals if v is not None]
                        sign_accuracy.append(dict(estimator=e,source=source,topology=top,reference=r,d=d,groups=len(vals),available=len(available),correct=sum(sign(v,r)==sign(d,r) for v in vals),coverage=len(available)/len(vals),accuracy_all=sum(sign(v,r)==sign(d,r) for v in vals)/len(vals),median_abs_error=float(np.median([abs(v-d) for v in available])) if available else None))
                    for vname in (['n_half','n_double'] if source=='iid_direct' else ['n_half','n_double','w_half','w_double']):
                        bad=0; available=0; total=0; flips_by_d=defaultdict(lambda:[0,0,0])
                        for D,d in P['dimension_pairs_D_d']:
                            for g in range(P['held_groups_per_pair']):
                                k=(D,d,g,top,source); a=value(ix[k+('base',)],e); b=value(ix[k+(vname,)],e); total+=1; flips_by_d[d][0]+=1
                                if a is not None and b is not None:
                                    available+=1;flips_by_d[d][1]+=1
                                    if sign(a,r)!=sign(b,r):bad+=1;flips_by_d[d][2]+=1
                        stability.append(dict(estimator=e,source=source,topology=top,reference=r,view=vname,total_groups=total,comparable=available,flips=bad,flip_rate=bad/available if available else None,coverage=available/total,by_d=dict(flips_by_d)))
                for vname in ['unit_half','unit_double']:
                    vals=[]; availability=0; mismatches=0
                    for D,d in P['dimension_pairs_D_d']:
                        for g in range(P['held_groups_per_pair']):
                            k=(D,d,g,top,source); a=value(ix[k+('base',)],e); b=value(ix[k+(vname,)],e)
                            if a is not None and b is not None: vals.append(abs(a-b));availability+=1
                            elif (a is None)!=(b is None):mismatches+=1
                    unit.append(dict(estimator=e,source=source,topology=top,view=vname,comparable=availability,unavailability_mismatch=mismatches,max_abs_diff=max(vals) if vals else None))
            for top in ['reflect','periodic']:
                for view in (P['iid_views'] if source=='iid_direct' else P['observed_views_n_w_L_unit']):
                    for r in P['reference_r']:
                        for f in P['functions']:
                            vals=[]
                            for D,d in P['dimension_pairs_D_d']:
                                for g in range(P['held_groups_per_pair']):
                                    k=(D,d,g); a=ix[k+(top,source,view)]; b=ix[k+('free',source,view)]
                                    p=auc_pair(score(value(a,e),a['n'],a['L'],r,f),score(value(b,e),b['n'],b['L'],r,f));
                                    if p is not None:vals.append(p)
                            ranking.append(dict(estimator=e,source=source,confined_topology=top,reference=r,view=view,function=f,comparable=len(vals),groups=72,paired_ranking_accuracy=float(np.mean(vals)) if vals else None))
        for top in P['topologies']:
            for m,tau in P['embedding_m_tau']:
                chosen=[x for x in rows if x['source']=='scalar_delay' and x['topology']==top and x['m']==m and x['tau']==tau]; vals=[value(x,e) for x in chosen]; valid=[v for v in vals if v is not None]; flips=0; comparable=0
                for x,v in zip(chosen,vals):
                    a=value(ix[(x['D'],x['d'],x['g'],top,'scalar_delay','m8_tau2')],e)
                    if v is not None and a is not None:comparable+=1;flips+=sign(a,4)!=sign(v,4)
                delay.append(dict(estimator=e,topology=top,m=m,tau=tau,groups=len(vals),available=len(valid),median=float(np.median(valid)) if valid else None,r4sign_flips_from_base=flips,comparable=comparable))
    # Unconditional exact identity: d-r with n>1; and equal matched d across confined/free.
    for D,d in P['dimension_pairs_D_d']:
      for r in P['reference_r']:
        for n in [128,256,512]:
          for L in [.5,1,2]:
            q=d-r; t=score(d,n,L,r,'tlog_n'); assert math.copysign(1,t)==math.copysign(1,q) if q else t==0
            exact.append(dict(D=D,d=d,r=r,n=n,L=L,d_minus_r=q,Tlog=t,Tlog_L=score(d,n,L,r,'tlog_L'),same_exact_score_both_topologies=True))
    # Explicit arithmetic identity on matched ranking, common positive factors.
    group_rank=defaultdict(dict)
    for r in ranking: group_rank[(r['estimator'],r['source'],r['confined_topology'],r['reference'],r['view'])][r['function']]=r['paired_ranking_accuracy']
    for dct in group_rank.values(): assert dct['d_minus_r']==dct['tlog_n']==dct['tsqrt_n']==dct['tlinear_n']
    gate_by_est=[]
    for e in estimators:
        r4=[x for x in sign_accuracy if x['estimator']==e and x['source']=='iid_direct' and x['reference']==4]
        st=[x for x in stability if x['estimator']==e and x['reference']==4]
        ra=[x for x in ranking if x['estimator']==e and x['reference']==4 and x['function']=='tlog_n' and x['view']=='base']
        gate_by_est.append(dict(estimator=e,iid_ref4=all(x['accuracy_all']>=.8 and x['coverage']>=.8 for x in r4),measurement_stability=all(x['coverage']>=.9 and x['flip_rate'] is not None and x['flip_rate']<=.05 for x in st),confinement_pair=all(x['comparable']/x['groups']>=.9 and x['paired_ranking_accuracy'] is not None and x['paired_ranking_accuracy']>=.7 for x in ra)))
    return dict(groups=72,rows=len(rows),batteries=len(bat),battery_fields=sum(len(b['qualified']['fields']) for b in bat),physical_mode_rows=len(pm),sign_accuracy=sign_accuracy,measurement_stability=stability,paired_ranking=ranking,unit_invariance=unit,delay_geometry=delay,analytic_exact=exact,gates=gate_by_est,ranking_identity_checks=len(group_rank))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=pathlib.Path);ap.add_argument('--workers',type=int,default=2);ap.add_argument('--pilot',action='store_true');args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    if args.pilot:
      # Development IDs disjoint from held 0..11; no scientific summary or threshold tuning.
      rows,bat=process_group((2,2,99)); assert len(rows)==63 and not bat
      print('pilot shape and estimator contract passed');return
    tasks=[(D,d,g) for D,d in P['dimension_pairs_D_d'] for g in range(P['held_groups_per_pair'])]
    rows=[];bat=[]
    with cf.ProcessPoolExecutor(max_workers=args.workers) as pool:
        for r,b in pool.map(process_group,tasks):rows.extend(r);bat.extend(b)
    pm=physical_modes(); summary=summarize(rows,bat,pm)
    dump(args.out/'estimates.json',rows);dump(args.out/'batteries.json',bat);dump(args.out/'physical_modes.json',pm);dump(args.out/'summary.json',summary)
    print(json.dumps({k:summary[k] for k in ('groups','rows','batteries','battery_fields','physical_mode_rows','gates','ranking_identity_checks')},indent=2))
if __name__=='__main__':main()
