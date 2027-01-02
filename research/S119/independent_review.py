#!/usr/bin/env python3
"""Read-only cross-review of source results (excluding S119-B)."""
import itertools,json,hashlib,collections,math
from pathlib import Path
import numpy as np
from scipy.special import i0e
from scipy.optimize import nnls
R=Path('s119')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def ck_manifest(path,cwd=Path('.')):
    n=0
    for ln in Path(path).read_text().splitlines():
        h,p=ln.split(maxsplit=1);assert sha(cwd/p)==h,(path,p);n+=1
    return n
def A():
    checked=0;out={}
    for g in ('G1','G2'):
        x=load(R/f'A/{g}_results.json');d=load(R/f'A/{g}_DEV.json')
        assert x['dev_frozen_sha256']==sha(R/f'A/{g}_DEV.json')
        for key,c in d['choices'].items():
            assert c['selected']==min(c['grid'],key=lambda q:tuple(q['score']))
        assert x['held_worlds']==96
        for sc in ('nominal','hidden','off'):
            for bf,pols in x['aggregate'][sc].items():
                for pol,views in pols.items():
                    for view,r in views.items():
                        assert r['spent']<=r['worlds']*(x['full_cost'] if pol=='EXACT' else x['budgets'][bf])
                        assert r['extra_states']>=0
                        assert r['worlds']==x[sc]
                        if sc=='nominal':assert r['truth_retained']==r['worlds']
                        if pol=='EXACT':assert r['extra_states']==0
                        checked+=1
        out[g]={'checks_claimed':x['checks_total'],'nominal_worlds':x['nominal'],'off_worlds':x['off'],'hidden_worlds':x['hidden'],
                'full_cost':x['full_cost'],'nominal_fast_50_all':{k:x['aggregate']['nominal']['0.5']['FAST_ROBUST']['all'][k] for k in ['spent','sum_safe','extra_states','incomplete']},
                'min_enclosure_slack':min(-v['max_exact_minus_upper'] for v in x['enclosures'].values())}
    t=load(R/'A/timing_raw.json'); out['timing_scope']=t['scope'];out['timing_runs']=len(t['runs'])
    return {'manifest_entries':ck_manifest(R/'A/GEL.sha256')+ck_manifest(R/'A/DEV_FROZEN.sha256'),'aggregates_rechecked':checked,'results':out}
CAT=list(itertools.product((-1,0,1),(-1,0,1),(-1,1),(1,2)))
COST={'repeat':16,'cadence':28,'independent':44,'reference':36,'system_do':72,'instrument_do':60}
def center(q,h):
    a,b,c,g=CAT[h]
    return 12*{'axis':c,'target':a+b,'control':a+b+g,'flux':a+b,'repeat':a+b,'cadence':a+b*g,'independent':a,'reference':b,'system_do':2*a+b,'instrument_do':a+2*b}[q]
def C():
    cnt=0;out={}
    for version,dr in [('R0',R/'C/private'),('R1',R/'C/private/R1')]:
        x=load(dr/'HELD/rows.json');assert sha(dr/'HELD/rows.json')==sha(dr/'replay_HELD/rows.json')
        assert sha(dr/'DEV/rows.json')==sha(dr/'replay_DEV/rows.json')
        assert len(x)==5760
        c=collections.Counter()
        for r in x:
            assert r['cost']==r['query_eval_cost']+r['acquisition_cost'] and r['cost']<=r['budget']
            assert r['acquisition_cost']==24+sum(COST[t['query']] for t in r['trace'])
            prev=r['initial'][:]
            for t in r['trace']:
                assert r['intervention_available'] or not t['query'].endswith('_do')
                good=[h for h in prev if abs(center(t['query'],h)-t['value'])<=2]
                assert good==t['ids'];prev=good;cnt+=1
            assert prev==r['remaining']
            if r['scenario']=='nominal':assert r['truth'] in prev
            for i,q in enumerate(('system','instrument','context','transport')):
                labels=sorted({CAT[h][i] for h in prev});assert labels==r['questions'][q]['labels']
                truth=CAT[r['truth']][i];assert r['questions'][q]['correct_singleton']==(labels==[truth])
                assert r['questions'][q]['false_singleton']==(len(labels)==1 and labels!=[truth])
            c[r['scenario']]+=1
        out[version]={'rows':len(x),'by_scenario':dict(c),'replay_exact':True}
    return {'manifest_entries':ck_manifest(R/'C/public/GEL.sha256')+ck_manifest(R/'C/public/GEL_R1.sha256'),'trace_updates_independently_rechecked':cnt,'results':out}
def E():
    x=load(R/'E/public/results.json');rec=load(R/'E/public/generation_receipt.json')
    assert sha(R/'E/private/pairs.npz')==x['pair_sha256']==rec['pair_data_sha256']
    assert sha(R/'E/private/transport.npz')==x['transport_sha256']==rec['transport_data_sha256']
    z=np.load(R/'E/private/pairs.npz');t=np.load(R/'E/private/transport.npz')
    n=0; pair={}
    for split in ('DEV','HELD'):
        b=z[f'D5_{split}'];p=z[f'D5_projection3_{split}'];c=z[f'D5_cadence4_{split}']
        good=(b>=0).all(axis=(2,3));assert np.array_equal(good,(p>=0).all(axis=(2,3)));assert np.array_equal(good,(c>=0).all(axis=(2,3)))
        assert np.all(p[good]>=b[good]) and np.all(c[good]<=b[good])
        n+=len(b[good]);pair[split]={'pairs':int(good.sum()),'projection_strict':int((p[good]>b[good]).sum()),'cadence_strict':int((c[good]<b[good]).sum())}
    for name,v in x['conditions'].items():
        sq=np.sum(t['endpoint_'+name].astype(float)**2,axis=2)
        assert np.allclose(sq.mean(axis=1),v['MSD_independent'],atol=1e-13,rtol=0)
        for sp in ('DEV','HELD'):
            a=z[name+'_'+sp]; good=(a>=0).all(axis=(2,3)); values=a[good]
            assert np.allclose(values.mean(axis=0),v['direct_pair_counts'][sp]['mean'],rtol=1e-10,atol=1e-10)
            assert len(values)==v['direct_pair_counts'][sp]['n_pairs']
    return {'manifest_entries':ck_manifest(R/'E/public/protocol.sha256',R/'E/public'),'paired_observation_checks':pair,'conditions_recomputed':len(x['conditions']),'reference_rank':x['isotropic_reference_duel_equal_condition_weight'],'physical_claim':x['real_physical_validation']}
def F():
    x=load(R/'root/certificates.json');c=collections.Counter();sets=0;early=0
    for labels in itertools.product(range(3),repeat=5):
        for L in range(32):
            for U in range(32):
                if L&~U:continue
                completions=[{labels[i] for i in range(5) if E>>i&1} for E in range(32) if L&~E==0 and E&~U==0];sets+=len(completions)
                if completions==[set()]:k='CATALOGUE_REFUTED'
                elif all(len(v)>=2 for v in completions):k='AMBIGUITY_PROVEN'
                elif completions[0] and len(completions[0])==1 and all(v==completions[0] for v in completions):k='CONDITIONAL_SINGLE_LABEL';early+=L!=U
                elif set() in completions:k='COMPATIBILITY_UNVERIFIED'
                else:k='QUESTION_UNRESOLVED'
                c[k]+=1
    assert dict(c)==x['status_counts'] and sets==x['admissible_exact_sets_enumerated'] and early==x['conditional_singleton_before_completion']
    assert sha(R/'root/certificates.json')==sha(R/'root/certificates_replay.json')
    return {'manifest_entries':ck_manifest(R/'root/SHA256SUMS_F.txt'),'independent_bitmask_enumeration':dict(c),'admissible_exact_sets':sets,'early_unique':early}
def main():
    out={}
    for name,func in [('A',A),('C',C),('E',E),('F',F)]:
        try:out[name]={'status':'PASS','data':func()}
        except Exception as e:out[name]={'status':'INVESTIGATE','error':repr(e)}
    Path('s119/root/independent_review_partial.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
