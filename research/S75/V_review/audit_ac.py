"""Independent, immutable-output verifier for S75 A and C.
Reconstructs the analytic Gaussian designs (no bank import, no training).
Run `python audit_ac.py --root ../ --output audit_AC.json`.
"""
import argparse
import bisect
import csv
import hashlib
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path
import zipfile
import numpy as np

Z = 1.959963984540054
MDE_Z = Z + 0.8416212335729143
N_A = 192
N_CAL = 512
OBS = ['good','high_noise','coarse','gap','even_cadence','short']
CTX = ['none','calibrated','declared_unknown']
MECH = ['step','odd_pulse']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(path.read_bytes())


def wilson(k, n):
    if not n:
        return None
    p = k/n
    d = n + Z*Z
    center = (k + Z*Z/2)/d
    half = Z*math.sqrt(k*(n-k)/n+Z*Z/4)/d
    return [max(0, center-half), min(1, center+half)]


def close(a, b, eps=1e-12):
    if a is None or b is None:
        assert a is b, (a,b)
    else:
        assert math.isclose(a,b,rel_tol=eps,abs_tol=eps), (a,b)


def a_signal(seed, i, j, k, y):
    # reconstruct input with independent Boolean indexing and scalar designs
    full_t = np.arange(-64,64,dtype=np.int64)
    sigma = 3.0 if i==1 else .65
    t = full_t.copy()
    if i==3: t=t[np.abs(t+.5)>=12]
    if i==4: t=t[t%2==0]
    if i==5: t=t[(t>=-4)&(t<4)]
    noise = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed))).normal(0,sigma,128)[t+64]
    signal = np.array([int(q>=0 and (k==0 or q%2)) for q in t])
    offset = np.where(t>=0, float(j!=0),0.)
    x = noise + y*.75*signal
    x += offset
    if i==2:
        x = 4*np.rint(x*.25)
    return t,x,signal,offset,sigma


def a_scores(t,x,response,sigma):
    scores=[]; planned=[]
    for half in (16,32,64):
        left=(t>=-half)&(t<0); right=(t<half)&(t>=0)
        m,n=left.sum(),right.sum()
        se=sigma*math.sqrt(1/m+1/n)
        scores.append(abs(float(x[right].mean()-x[left].mean()))/se)
        planned.append(.75*abs(float(response[right].mean()-response[left].mean()))/se)
    return scores, max(planned)


def a_stats(rows, policy):
    n=len(rows)
    accepted=[r for r in rows if r[policy]!='REFUSE']
    alerts=sum(r[policy]=='REJECT' for r in accepted)
    errors=sum((r[policy]=='REJECT')!=bool(int(r['target'])) for r in accepted)
    return {'n':n,'decided':len(accepted),'coverage':len(accepted)/n if n else None,'alerts':alerts,
            'rate':alerts/n if n else None,'rate_ci95':wilson(alerts,n) or [None,None],
            'selective_risk':errors/len(accepted) if accepted else None,'errors':errors}


def cmp_stats(expected, reported):
    assert set(expected)==set(reported)
    for key,val in expected.items():
        obs=reported[key]
        if isinstance(val,list):
            for x,y in zip(val,obs):close(x,y)
        else:close(val,obs)


def audit_a(root):
    folder=root/'a'
    pre=folder/'S75_A_PREHELD.zip'
    checkpoint_hash='58e57dff8c0cef0c5cefaffb92cc63eb6a1a640cd58e67811f43f9bc497e61c2'
    if pre.exists():assert file_sha(pre)==checkpoint_hash
    freeze=json.loads((folder/'freeze.json').read_text())
    assert not freeze['held_started']
    for n,h in freeze['hashes'].items():assert file_sha(folder/n)==h
    if pre.exists():
        with zipfile.ZipFile(pre) as z:
            assert z.testzip() is None
            for n,h in freeze['hashes'].items():assert sha(z.read(n))==h
            assert z.read('freeze.json')==(folder/'freeze.json').read_bytes()
    cal=json.loads((folder/'calibration.json').read_text())
    for i,j in itertools.product(range(6),range(2)):
        expected=[]
        for rep in range(N_CAL):
            t,x,p,o,sigma=a_signal((7501007,0,i,j,rep),i,j,0,0)
            expected.append(max(a_scores(t,x-o,p,sigma)[0]))
        observed=cal[OBS[i]+'/'+CTX[j]]
        assert np.array_equal(np.sort(expected),np.asarray(observed)), (i,j)
    s=json.loads((folder/'held/summary.json').read_text())
    with (folder/'held/decisions.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    ids=defaultdict(set); strata=defaultdict(list); eligible=[]; ineligible=[]; primary=[]
    max_score_err=0.; max_snr_err=0.
    for r in rows:
        i=OBS.index(r['obs']); j=CTX.index(r['context']); k=MECH.index(r['mechanism']); y=int(r['target']); rep=int(r['rep'])
        seed=(7501007,1,i,j,k,y,rep)
        assert tuple(map(int,r['seed'].split(':')))==seed
        model=r['model']; assert model in ('raw','adjusted') and model not in ids[seed]
        ids[seed].add(model)
        t,x,p,o,sigma=a_signal(seed,i,j,k,y)
        observed=sha(t.astype('<i8').tobytes()+x.astype('<f8').tobytes())
        assert observed==r['input_sha256']
        adjusted = x-o if j==1 and model=='adjusted' else x
        scores,snr=a_scores(t,adjusted,p,sigma)
        r_scores=json.loads(r['scores'])
        assert len(scores)==len(r_scores)==3
        max_score_err=max(max_score_err,*[abs(v-u) for v,u in zip(scores,r_scores)],abs(max(scores)-float(r['score'])))
        assert scores==r_scores and max(scores)==float(r['score'])
        max_snr_err=max(max_snr_err,abs(snr-float(r['planned_snr'])))
        close(snr,float(r['planned_snr']))
        assert len(t)==int(r['n']) and sigma==float(r['sigma']) and float(r['resolution'])==(4 if i==2 else 0)
        candidate=cal[OBS[i]+'/'+('calibrated' if j==1 and model=='adjusted' else 'none')]
        rank=(513-bisect.bisect_left(candidate,max(scores)))/513
        assert rank==float(r['p'])
        q7=j==0 or (j==1 and model=='adjusted')
        reasons=[]
        if sum(t<0)<8 or sum(t>=0)<8: reasons.append('support_short')
        if min(t[t>=0])-max(t[t<0])>4: reasons.append('boundary_gap')
        if i==2: reasons.append('resolution_coarse')
        if snr==0: reasons.append('zero_sensitivity')
        elif snr<2.5: reasons.append('design_snr_below_2_5')
        q8=len(reasons)==0
        assert ';'.join(reasons)==r['c8_issues']
        assert str(q7)==r['c7_ok'] and str(q8)==r['c8_ok']
        q7_reason='compatible_no_declared_offset' if j==0 else 'compatible_calibrated_offset' if q7 else 'known_omitted_offset' if j==1 else 'offset_unidentified'
        assert q7_reason==r['c7_reason']
        untyped='REJECT' if rank<=.05 else 'NON_REJECT'
        expected=untyped if q7 and q8 else 'REFUSE'
        assert r['c7_only']==untyped and r['h7_fused']==r['h8_typed']==expected
        status='QUALIFIED_'+untyped if q7 and q8 else 'INADEQUATE_BOTH' if not q7 and not q8 else 'INADEQUATE_NULL' if not q7 else 'INADEQUATE_OBSERVATION'
        assert r['h8_status']==status
        strata[(OBS[i],CTX[j],MECH[k],y,model)].append(r)
        if not (q7 and q8):ineligible.append(r)
        if model=='adjusted':
            primary.append(r)
            if q7 and q8:eligible.append(r)
    assert len(ids)==len(primary)==s['independent_groups']==6*3*2*2*192==13824
    assert len(rows)==s['decision_rows']==27648
    assert all(models=={'raw','adjusted'} for models in ids.values())
    policies=['c7_only','h7_fused','h8_typed']
    report_stratum={}
    for st in s['strata']:
        key=(st['obs'],st['context'],st['mechanism'],st['target'],st['model'])
        rr=strata[key]; assert len(rr)==192 and len({int(r['rep']) for r in rr})==192
        assert str(st['c7_ok'])==rr[0]['c7_ok'] and str(st['c8_ok'])==rr[0]['c8_ok']
        for pol in policies:cmp_stats(a_stats(rr,pol),st[pol])
        report_stratum[key]=st
    assert set(report_stratum)==set(strata)
    for pol in policies:cmp_stats(a_stats(primary,pol),s['primary_all'][pol])
    null=[r for r in eligible if int(r['target'])==0]; alt=[r for r in eligible if int(r['target'])==1]
    cmp_stats(a_stats(null,'h8_typed'),s['primary_null_eligible'])
    cmp_stats(a_stats(alt,'h8_typed'),s['primary_alt_eligible'])
    clean0=[r for r in null if r['obs']=='good'];clean1=[r for r in alt if r['obs']=='good']
    cmp_stats(a_stats(clean0,'h8_typed'),s['clean0']);cmp_stats(a_stats(clean1,'h8_typed'),s['clean1'])
    assert len(ineligible)==s['ineligible_decisions']
    h0={k:a_stats(v,'h8_typed') for k,v in strata.items() if k[3]==0 and k[4]=='adjusted' and v[0]['c7_ok']=='True' and v[0]['c8_ok']=='True'}
    gates={'all_eligible_H0_point_rate_le_0_05_and_Wilson_upper_le_0_10':all(a['rate']<=.05 and a['rate_ci95'][1]<=.1 for a in h0.values()),'clean_alternative_power_ge_0_70':a_stats(clean1,'h8_typed')['rate']>=.70,'all_ineligible_physical_claims_refused':all(r['h8_typed']=='REFUSE' for r in ineligible),'typed_and_fused_decisions_equal':all(r['h7_fused']==r['h8_typed'] for r in rows)}
    assert gates==s['gates']
    for rep,h in enumerate(s['alias_hashes']):
        _,v0,*_=a_signal((7501007,2,rep),4,0,1,0)
        _,v1,*_=a_signal((7501007,2,rep),4,0,1,1)
        assert np.array_equal(v0,v1) and sha(v0.astype('<f8').tobytes())==h
    assert len(s['alias_hashes'])==s['alias_pairs']==64
    for name in ('summary.json','decisions.csv'):assert (folder/'held'/name).read_bytes()==(folder/'held_replay'/name).read_bytes()
    return dict(frozen_calibration_values_verified=6144,paired_decisions_verified=len(rows),independent_groups=len(ids),strata_verified=len(strata),alias_pairs_verified=64,max_score_difference=max_score_err,max_planned_snr_difference=max_snr_err,gates=gates,eligible_null_cells=[dict(obs=k[0],context=k[1],mechanism=k[2],**v) for k,v in h0.items()],eligible_null=s['primary_null_eligible'],eligible_alt=s['primary_alt_eligible'],all_primary=s['primary_all'],replay_files_byte_exact=2,checkpoint_sha256=checkpoint_hash,local_checkpoint_verified=pre.exists(),checkpoint_remote_commit='983e5d4254f489ec1afa5f93134b0b9ea3c86f0a',checkpoint_remote_readback='byte exact (parent verified before GO; audit local archive compared to recorded SHA)')


def p_two_sided(mean,sd,threshold):
    return .5*math.erfc((threshold+mean)/(math.sqrt(2)*sd))+.5*math.erfc((threshold-mean)/(math.sqrt(2)*sd))


def audit_c(root):
    folder=root/'c'
    exp_hash={'S75_C_protocol.md':'22611d19c07b0cec5c7ff8143d02b1f5cdc3dc64e729de821e4795a94d2741bc','s75_c.py':'77b1dc4c16feb6d2c1bf22d673d7909887e4def5134d6d32d2c67e2b038d7594'}
    for n,h in exp_hash.items():assert file_sha(folder/n)==h
    p=folder/'S75_C_Null_Identifiability_Public.zip'
    if p.exists():
        assert file_sha(p)=='8745d37a337cdc9bf976275e0b59be504672c42481f183b803e63fe5056271a9'
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            for l in z.read('MANIFEST.sha256').decode().splitlines():
                h,n=l.split(maxsplit=1);assert sha(z.read(n))==h
            for n,h in exp_hash.items():assert sha(z.read(n))==h
    data=json.loads((folder/'result/S75_C_results.json').read_text())
    truth={'stationary':(0.,0.),'instrument':(0.,2.),'physical':(2.,0.),'cancellation':(2.,-2.)}
    views={'redundant':(1.,1.),'near_redundant':(.95,.95),'complementary':(0.,0.),'miscalibrated':(1.,0.)}
    rows=list(csv.DictReader((folder/'result/S75_C_groups.csv').open(newline='')))
    by_key={(r['truth'],r['view'],int(r['group'])):r for r in rows}
    assert len(rows)==len(by_key)==4096
    rng=np.random.Generator(np.random.PCG64(75030017)); rebuilt={};maxdiff=0.
    for t,(theta,gain) in truth.items():
        noise=rng.normal(size=(256,2,8))
        a=theta+gain+noise[:,0,:].mean(axis=1)
        reject_a=np.abs(a)>Z/math.sqrt(8)
        for v,(actual,declared) in views.items():
            b=theta+actual*gain+noise[:,1,:].mean(axis=1)
            # Matrix A: rows [1,1],[1,c], independent channel means
            design=np.array([[1.,1.],[1.,declared]],dtype=float)
            rank=int(np.linalg.matrix_rank(design))
            se=None;mde=None;status='RANK_DEFICIENT';est=None;rej=None;prob=None
            if rank==2:
                inverse=np.linalg.inv(design)
                se=math.sqrt((inverse @ inverse.T)[0,0]/8)
                mde=MDE_Z*se
                status='QUALIFIED' if mde<=2 else 'INSUFFICIENT_RESOLUTION'
                est=(inverse@np.vstack([a,b]))[0]
                if status=='QUALIFIED':
                    rej=np.abs(est)>Z*se
                    expected=inverse@np.array([theta+gain,theta+actual*gain]);prob=p_two_sided(expected[0],se,Z*se)
            for group in range(256):
                row=by_key[(t,v,group)]
                assert float(row['theta'])==theta and float(row['gain'])==gain
                assert float(row['mean_a'])==a[group] and float(row['mean_b'])==b[group]
                assert float(row['c_actual'])==actual and float(row['c_declared'])==declared
                assert row['status']==status and int(row['reject_measurement'])==int(reject_a[group])
                if est is None:assert row['estimated_theta']==''
                else:
                    observed=float(row['estimated_theta']);maxdiff=max(maxdiff,abs(observed-est[group]));close(observed,est[group])
                if rej is None:assert row['reject_physical']==''
                else:assert bool(int(row['reject_physical']))==bool(rej[group])
            count=None if rej is None else int(rej.sum()); ci=None if rej is None else wilson(count,256)
            result=data['summary'][v+'/'+t];assert result['status']==status
            for field,value in dict(true_physical=theta,true_instrument=gain,actual_c=actual,declared_c=declared,n=256,budget=16,stderr=se,mde=mde,measurement_rejections=int(reject_a.sum()),measurement_reject_probability=p_two_sided(theta+gain,1/math.sqrt(8),Z/math.sqrt(8)),physical_rejections=count,rejection_probability=prob).items():close(result[field],value)
            if ci is not None:
                for x,y in zip(ci,result['physical_ci']):close(x,y)
            else:assert result['physical_ci'] is None
            rebuilt[v+'/'+t]={'status':status,'rank':rank,'stderr':se,'nominal_mde':mde,'measurement_rejections':int(reject_a.sum()),'physical_rejections':count,'physical_ci':ci,'theoretical_probability':prob}
    gates=dict(naive_false_attribution=rebuilt['redundant/instrument']['measurement_rejections']>128,abstention=all(rebuilt[v+'/'+t]['status']!='QUALIFIED' for v in ('redundant','near_redundant') for t in truth),complementary_fpr=all(rebuilt['complementary/'+t]['physical_ci'][1]<=.10 for t in ('instrument','stationary')),complementary_power=all(rebuilt['complementary/'+t]['physical_ci'][0]>=.8 for t in ('physical','cancellation')),miscalibration_false_attribution=rebuilt['miscalibrated/instrument']['physical_rejections']>128)
    assert gates==data['gates'] and sum(gates.values())==data['n_pass']
    assert data['independent_groups']==1024 and data['paired_views']==4096
    for p0 in ('S75_C_results.json','S75_C_groups.csv'):assert (folder/'result'/p0).read_bytes()==(folder/'replay'/p0).read_bytes()
    return dict(independent_groups=1024,paired_views_verified=4096,max_theta_abs_difference=maxdiff,replay_files_byte_exact=2,gates=gates,cells=rebuilt,pre_reserve_hashes=exp_hash,checkpoint_remote_commit='d11876aa060e6429879e53692770a5e34fd04f22',checkpoint_remote_readback='byte exact (parent verified before GO; audit source files compared to recorded SHA)')


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=dict(audit_all_passed=True,meaning='Artifact consistency and analytic reproduction; scientific gates reported independently, not forced to pass',S75_A=audit_a(a.root),S75_C=audit_c(a.root))
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('PASS: A 6144 CAL values + 27648 decision rows, C 4096 rows, 4 byte-exact replay files; negative gates preserved')
if __name__=='__main__':main()
