"""Independent review of S124 A/C/D and archive scope; no imports of A."""
import hashlib,importlib.util,sys,json,math,zipfile,re
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist
S=Path(__file__).resolve().parents[2]
COUNTS=Counter()
def ck(c,key):
    assert c,key
    COUNTS[key]+=1
def load(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def a_review():
    a=load(S/'A/public/results.json');rows=a['rows']; groups=defaultdict(dict)
    for r in rows:groups[r['split'],r['d_latent'],r['family'],r['rep']][r['view']]=r
    ck(len(groups)==120,'A.groups')
    ck(all(len(g)==14 for g in groups.values()),'A.views')
    modes=['raw','rotate','standardize','noise_low','projection','cap128','units']
    methods=['native_twonn','native_lb','f3_twonn','f3_lb','pca95','direct_rank']
    summaries={}
    for mode in modes:
        summaries[mode]={}
        for m in methods:
            rr=[g[mode] for k,g in groups.items() if k[0]=='HELD'];vv=[];dv=[];obs=[];flips=0
            for k,g in groups.items():
                if k[0]!='HELD':continue
                r=g[mode];v=r['fields'][m]['value'];b=g['raw']['fields'][m]['value']
                if v is not None:
                    vv.append(abs(v-r['d_latent']))
                    if r['d_observed_intrinsic'] is not None:obs.append(abs(v-r['d_observed_intrinsic']))
                if v is not None and b is not None:
                    dv.append(abs(v-b));flips+=int(np.sign(v-4)!=np.sign(b-4))
            z=a['summary_held']['both'][mode][m]
            ck(z['available']==len(vv),'A.available')
            ck(abs(math.fsum(vv)/len(vv)-z['latent_abs_difference'])<1e-12,'A.mae')
            ck((not obs and z['observed_abs_difference'] is None) or abs(math.fsum(obs)/len(obs)-z['observed_abs_difference'])<1e-12,'A.observed_mae')
            ck(abs(sum(v<=.15 for v in dv)/len(dv)-z['naive_stability_fraction'])<1e-12,'A.stability')
            if m in methods[:4]:ck(z['sign4_flips']==flips,'A.sign')
            summaries[mode][m]={'mae':z['latent_abs_difference'],'stable':sum(v<=.15 for v in dv),'flips':flips if m in methods[:4] else None}
    # independently regenerate all worlds; test full 256-point metric, not just author's 32.
    full_rotation_counts=Counter()
    def normalized_dist(a):
        d=pdist(a);return d/np.linalg.norm(d)
    def std(a):
        a=a-a.mean(axis=0);ss=np.std(a,axis=0);return a[:,ss>0]/ss[ss>0]
    for k,g in groups.items():
        split,d,fam,i=k
        rng=np.random.default_rng(np.random.SeedSequence([12441017,d,0 if fam=='affine' else 1,0 if split=='DEV' else 1,i]))
        x=rng.uniform(-1,1,(256,d))*np.geomspace(1,1/8,d)
        base=np.zeros((256,20));base[:,:d]=x
        if fam=='graph':base[:,d:2*d]=3*x*x
        q,r=np.linalg.qr(rng.normal(size=(20,20)));q*=np.sign(np.diag(r))
        noise=rng.normal(size=base.shape)
        rot=base@q
        ck(np.linalg.matrix_rank(base-base[0])==(d if fam=='affine' else 2*d),'A.rank')
        ck(np.max(np.abs(normalized_dist(base)-normalized_dist(rot)))<1e-12,'A.full_raw_rotation')
        sd=normalized_dist(std(base));sr=normalized_dist(std(rot));delta=np.max(np.abs(sd-sr))/np.max(sd)
        sample=g['rotate']['contract']['standardized']=='COMPARABLE_PROTOCOL_ONLY'
        full=delta<=1e-8
        ck(full==sample,'A.full_std_rotation_match')
        if split=='HELD':full_rotation_counts['standardized_pass']+=full;full_rotation_counts['euclidean_pass']+=1
        # no noise scale in standardized new axes, check independently.
        indices=np.flatnonzero(~np.any(base!=0,axis=0))
        if len(indices):
            l=std(.002*noise[:,indices]);h=std(.05*noise[:,indices])
            ck(np.max(np.abs(l-h))<1e-12,'A.noisy_axis_normalization')
        ck(np.linalg.matrix_rank(base+.002*noise)==20,'A.noisy_rank')
    return {'recalculated_summaries':summaries,'full_256_point_metric_held':dict(full_rotation_counts),'limitations':['finite-sample dimensions not physical labels; latent rank only model known','32-point partial metric check not proof; full rotation verified in this generated bank only','positive-noise support in R20 mathematical, not finite-scale measured dimension']}
def c_review():
    path=S/'C/public/s124_c.py';spec=importlib.util.spec_from_file_location('c_public_review',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    r=load(S/'C/public/results.json');rows=load(S/'C/private/rows.json')
    ck(len(rows)==14400,'C.row_count')
    grouped=defaultdict(list)
    for z in rows:
        ck(len(z['used'])==len(set(z['used']))==3 and z['used'][0]=='X0','C.attempt_cost')
        ck(set(z['valid'])<=set(z['used']) and z['fails']==3-len(z['valid']),'C.acquired_only')
        if z['policy']!='retrospective_F':ck('F' not in z['used'],'C.future_free_ledger')
        grouped[z['condition'],z['target'],z['h'],z['policy']].append(z)
        grouped[z['condition'],z['target'],'all',z['policy']].append(z)
    for z in r['summaries']:
        rr=grouped[z['condition'],z['target'],z['h'],z['policy']]
        ck(len(rr)==z['n'],'C.summary_n')
        ck(abs(math.fsum((x['pred']-x['truth'])**2 for x in rr)/len(rr)-z['mse'])<1e-10,'C.MSE')
    # dynamic oracle adversarial witness: changing forbidden or not purchased values
    # cannot change causal policy choices or predictions, including MC with same rng.
    cal,priors,_=m.calibration();rng=np.random.default_rng(19999)
    cases=0
    for h in m.HS:
      for context in m.CONDITIONS:
       for k in range(3):
        v,c,miss,_,_=m.sample(rng,k,h,context,1);v=v[0];miss=miss[0];prior=priors[c[0]]
        for t in (0,1):
         for pol in m.POLICIES:
          def execute(arr,missing):
            read=[]
            def observe(j):
                read.append(j)
                if pol!='retrospective_F':ck(m.NAMES[j]!='F','C.dynamic_future_free')
                ck(j>=2,'C.no_targets_read')
                return None if missing[j] else float(arr[j])
            z=m.Case(cal[h],prior,observe).run(t,pol,np.random.default_rng(337))
            ck(len(read)==3 and len(set(read))==3,'C.dynamic_cost')
            return z,read
          z,read=execute(v,miss)
          change=v.copy();unused=set(range(len(m.NAMES)))-set(read)
          for j in unused:change[j]=float(j)*1000+42
          z2,read2=execute(change,miss)
          ck(z==z2 and read==read2,'C.unpurchased_counterfactual_invariance')
          cases+=1
    # exact risk identities from independent covariance expansion.
    rr=F(4)+F(1,2);ref=F(1)+F(1);co=F(3)+ref
    ck(rr==F(9,2) and ref==2 and co==5,'C.risk_witness')
    for z in load(S/'C/public/lag_results.json')['cases']:
        vi,vx,va,rho=map(F,(z['i'],z['x'],z['a'],z['correlation']))
        lag=vx+va+2*vi-2*vi*rho;rep=vi+vx/2
        ck(F(z['MSE_lagged'])==lag and F(z['MSE_repeating'])==rep and z['lagged_beats_repeating']==(lag<rep),'C.lag_identity')
    return {'counterfactual_runs':cases*2,'gates':r['gates'],'example_P_repeat':str(rr),'example_P_stationary':str(ref),'example_P_comobile':str(co),'example_S_comobile':str(ref),'limitations':['P=S+C and X=P+I+e; B=C+I+b subtraction targets S not P. do(I=0) known only from generator.','Causal means future-free access, not observed causal proof. F calibration covariance exists but values never acquired online.','Catalogue plans minimize linear moment risk, not unrestricted Bayes adaptive policy; interval ±1.96 sigma not guaranteed mixture coverage.','Equal attempted scalar packets but not energy, latency or optimization cost.']}
def archives():
    # Verify public B synthetic NPZ against fresh generator; no real input read.
    import io
    spec=importlib.util.spec_from_file_location('b_source_perimeter',S/'B/public/generate.py')
    bmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(bmod)
    fresh=bmod.build()
    findings=[]
    for p in sorted(S.glob('*/*.zip')):
        with zipfile.ZipFile(p) as z:
            ck(z.testzip() is None,'zip.crc')
            names=z.namelist();ck(len(names)==len(set(names)),'zip.unique')
            ck(all(not n.startswith('/') and '..' not in Path(n).parts for n in names),'zip.safe_paths')
            ck(not any(n.lower().endswith(('.mat','.hdf5','.h5')) or '/private/data/' in n or 'Ecoli_RNAP' in n for n in names),'zip.no_raw_third_party')
            if p.parent.name=='E':
                candidates=[n for n in names if Path(n).name=='TLog_V3_6_2_Universel_Candidate.py']
                ck(len(candidates)>=1,'E.zip_candidate_present')
                for n in candidates:ck(hashlib.sha256(z.read(n)).hexdigest()==sha(S/'E/public/TLog_V3_6_2_Universel_Candidate.py'),'E.zip_candidate_identity')
            if p.parent.name=='B':
                with np.load(io.BytesIO(z.read('private/raw.npz')),allow_pickle=False) as ar:
                    ck(set(ar.files)==set(fresh),'B.synthetic_keys')
                    for k in ar.files:ck(np.array_equal(ar[k],fresh[k]),'B.synthetic_regeneration')
                ck(z.read('private/raw.npz')==z.read('private/raw_replay.npz'),'B.synthetic_replay')
            manifests=[n for n in names if 'SHA256SUMS' in Path(n).name]
            checked=0
            for mf in manifests:
                for line in z.read(mf).decode().splitlines():
                    digest,relative=line.split(maxsplit=1);relative=relative.lstrip('*');candidate=str(Path(mf).parent/relative)
                    if candidate in names:
                        ck(hashlib.sha256(z.read(candidate)).hexdigest()==digest,'zip.manifest_entry');checked+=1
                    else:ck(False,f'zip.manifest_missing:{p}:{candidate}')
            findings.append({'name':str(p.relative_to(S)),'sha256':sha(p),'members':len(names),'manifest_entries':checked,'no_raw_third_party':True})
    return findings
def e_review():
    e=S/'E'; candidate=e/'public/TLog_V3_6_2_Universel_Candidate.py'
    h=sha(candidate)
    ck(h==sha(e/'private/candidate_final.py'),'E.candidate_identity')
    v=load(e/'private/verify_final.json');a=load(e/'private/audit_final.json')
    ck(v['monolith_sha256']==h==a['candidate_sha256'],'E.verification_sha')
    ck(v['sections_verified'] and v['registry_verified'] and v['theory_verified'],'E.seals')
    ck(load(e/'private/unified_final.json')['all_passed'],'E.unified_status')
    ck((e/'private/unified_final.json').read_bytes()==(e/'private/unified_replay.json').read_bytes(),'E.unified_replay')
    ck((e/'private/audit_final.json').read_bytes()==(e/'private/audit_final_replay.json').read_bytes(),'E.audit_replay')
    ex=load(e/'public/example_reference_frame.json')
    ck(str(ex.get('source','')).startswith('fixture') and 'entièrement synthétique' in (e/'public/README_S124_E_FR.md').read_text(),'E.example_synthetic_declaration')
    return {'candidate_sha256':h,'declared_example_source':ex.get('source'),'scope':'review of identity, public perimeter and author replay artifacts; not scientific adoption'}
def main():
    result={'A':a_review(),'C':c_review(),'E':e_review(),'archives':archives(),'scope':'independent targeted review; not re-running all estimators nor verifying unprovided archives','assertions':dict(COUNTS),'total_assertions':sum(COUNTS.values())}
    print(json.dumps(result,sort_keys=True,indent=2,default=lambda x:x.item()))
if __name__=='__main__':main()
