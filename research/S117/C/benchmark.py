"""S117-C finite-catalogue inverse/acquisition benchmark.
Mathematical toy worlds only. No physical regime inference.
"""
from __future__ import annotations
import argparse, collections, hashlib, itertools, json
from functools import lru_cache
from pathlib import Path
import numpy as np

NAMES=("R_repeat","O_opposite","Q_complement","M_mixed")
WORLDS=np.array(list(itertools.product((-1,0,1),(-1,1),(-1,0,1),(-1,0,1),(-1,1))),dtype=np.int64)
OUT=WORLDS[WORLDS[:,0]==1].copy();OUT[:,0]=2
P,Q,B,H,C=WORLDS.T
OBS=np.column_stack((P+C*Q+B,P+C*Q+B,P-C*Q+B,Q+H,P+H*Q))
TARGETS={'coarse':{i:(int(w[0]),) for i,w in enumerate(WORLDS)},
         'detailed':{i:tuple(map(int,w[:2])) for i,w in enumerate(WORLDS)}}
ALL_TARGETS={k:frozenset(m.values()) for k,m in TARGETS.items()}
SCENARIOS=('exact_declared','bounded_declared','missing_declared','exact_unknown','missing_unknown',
           'biased_declared','exact_wrongcontext','unannounced_new_mechanism','unannounced_operator_transfer')
NOMINAL=SCENARIOS[:5]
LEVELS=(8,32,108)
REPS=8

def observed(w):
    p,q,b,h,c=w
    return np.array((p+c*q+b,p+c*q+b,p-c*q+b,q+h,p+h*q),dtype=np.int64)

def query_set(ids,question):
    return frozenset(TARGETS[question][int(i)] for i in ids)

@lru_cache(None)
def baseline_ids(y0,cal,cal_bound,context):
    keep=np.abs(OBS[:,0]-y0)<=1
    if cal is not None:keep &= np.abs(B-cal)<=cal_bound
    if context is not None:keep &= C==context
    return tuple(np.flatnonzero(keep).tolist())

@lru_cache(None)
def narrow(ids,a,y):
    return tuple(i for i in ids if abs(int(OBS[i,a+1])-y)<=1)

@lru_cache(None)
def active_choice(ids):
    if not ids:return None,()
    scores=[]
    for a in range(len(NAMES)):
        outputs=sorted({int(OBS[i,a+1])+e for i in ids for e in (-1,0,1)})
        possible=[narrow(ids,a,y) for y in outputs]
        assert all(possible)
        wd=max(len(query_set(s,'detailed')) for s in possible)
        wc=max(len(query_set(s,'coarse')) for s in possible)
        scores.append((wd,wc,a))
    return min(scores)[2],tuple(scores)

def true_target(w,key):
    return tuple(map(int,w[:1] if key=='coarse' else w[:2]))

def summarize_record(c,ids,w):
    c['n']+=1;c['compatible_worlds_total']+=len(ids)
    feasible=any(np.array_equal(WORLDS[i],w) for i in ids)
    c['true_latent_feasible']+=int(feasible)
    c['incompatible']+=int(not ids)
    for q in TARGETS:
        s=query_set(ids,q);truth=true_target(w,q);size=len(s)
        c[q+'_target_total']+=size;c[q+'_coverage']+=int(truth in s)
        c[q+'_singleton_correct']+=int(size==1 and truth in s)
        c[q+'_singleton_wrong']+=int(size==1 and truth not in s)
        c[q+'_ambiguous']+=int(size>1);c[q+'_empty']+=int(not s)
        assert not feasible or truth in s
    return feasible

def serialize(c):
    d=dict(sorted(c.items()))
    n=d.get('n',0)
    if n:
        for k in ('compatible_worlds_total','coarse_target_total','detailed_target_total'):
            if k in d:d[k.replace('_total','_mean')]=d[k]/n
    return d

def run(protocol,private):
    spec=json.loads(protocol.read_text());assert spec['catalogue']['worlds']==len(WORLDS)==108
    rng=np.random.default_rng(1173107)
    noise=rng.integers(-1,2,size=(len(WORLDS),REPS,6))
    # Reuse paired noise vectors across control perturbations.
    mrng=np.random.default_rng(1178903)
    perms=np.array([[mrng.permutation(len(WORLDS)) for _ in range(REPS)] for _ in WORLDS])
    results={}; paired={}
    for sc in SCENARIOS:
        measures={k:collections.Counter() for k in ('baseline',*NAMES,'active')}
        mc={str(m):collections.Counter() for m in LEVELS}
        decision_counts=collections.Counter(); nested=collections.Counter(); pairs_for_scenario=[]
        for wi,w_nom in enumerate(WORLDS):
            if sc=='unannounced_new_mechanism' and w_nom[0]!=1:continue
            w=w_nom.copy()
            if sc=='unannounced_new_mechanism':w[0]=2
            for rep in range(REPS):
                e=noise[wi,rep]
                y=observed(w)+e[:5]
                if sc=='unannounced_operator_transfer':
                    y[3]+=2;y[4]-=2
                cal=int(w[2]);bound=0;context=int(w[4])
                if sc in ('missing_declared','missing_unknown'):cal=None
                if sc=='bounded_declared':cal+=int(e[5]);bound=1
                if sc=='biased_declared':cal+=1
                if sc in ('exact_unknown','missing_unknown'):context=None
                if sc=='exact_wrongcontext':context=-context
                ids=baseline_ids(int(y[0]),cal,bound,context)
                summarize_record(measures['baseline'],ids,w)
                if ids and len(query_set(ids,'coarse'))==1 and len(query_set(ids,'detailed'))>1:nested['baseline_coarse_singleton_detailed_ambiguous']+=1
                ac,scores=active_choice(ids)
                decision_counts['none' if ac is None else NAMES[ac]]+=1
                fixed={}
                for a,name in enumerate(NAMES):
                    ids2=narrow(ids,a,int(y[a+1])) if ids else ()
                    fixed[name]=ids2
                    m=measures[name];summarize_record(m,ids2,w);m['cost_total']+=int(bool(ids))
                    assert set(ids2)<=set(ids)
                ia=() if ac is None else fixed[NAMES[ac]]
                m=measures['active'];summarize_record(m,ia,w);m['cost_total']+=int(bool(ids))
                m['detailed_strict_reduction']+=int(len(query_set(ia,'detailed'))<len(query_set(ids,'detailed')) and bool(ia))
                m['coarse_strict_reduction']+=int(len(query_set(ia,'coarse'))<len(query_set(ids,'coarse')) and bool(ia))
                if ids and len(query_set(ia,'coarse'))==1 and len(query_set(ia,'detailed'))>1:nested['active_coarse_singleton_detailed_ambiguous']+=1
                if sc in NOMINAL:
                    assert any(np.array_equal(WORLDS[j],w) for j in ids)
                    assert any(np.array_equal(WORLDS[j],w) for j in ia)
                    for f in fixed.values():assert any(np.array_equal(WORLDS[j],w) for j in f)
                    assert ac is not None
                    assert len(query_set(ia,'detailed'))<=scores[ac][0]
                # MC approximation of the same exact posterior after the same active acquisition;
                # nested uniform sampling without replacement from the *full* catalogue.
                perm=perms[wi,rep];last=set()
                for budget in LEVELS:
                    sampled=tuple(sorted(set(perm[:budget].tolist()) & set(ia)))
                    assert last<=set(sampled)<=set(ia);last=set(sampled)
                    c=mc[str(budget)];c['n']+=1
                    c['sampled_compatible_worlds_total']+=len(sampled)
                    c['false_incompatible']+=int(bool(ia) and not sampled)
                    for q in TARGETS:
                        exact=query_set(ia,q);approx=query_set(sampled,q);truth=true_target(w,q)
                        c[q+'_naive_coverage']+=int(truth in approx)
                        c[q+'_naive_false_singleton']+=int(len(approx)==1 and len(exact)>1)
                        c[q+'_naive_wrong_singleton']+=int(len(approx)==1 and truth not in approx)
                        c[q+'_naive_singleton']+=int(len(approx)==1)
                        c[q+'_missed_exact_target']+=int(approx!=exact)
                        # Conservative scheme uses all target tuples for incomplete catalogue,
                        # so no definitive exclusion is made; complete enumeration recovers exact.
                        conservative=ALL_TARGETS[q] if budget<len(WORLDS) else exact
                        c[q+'_conservative_coverage']+=int(truth in conservative)
                        c[q+'_conservative_false_singleton']+=int(len(conservative)==1 and len(exact)>1)
                        c[q+'_conservative_singleton']+=int(len(conservative)==1)
                        if budget==len(WORLDS):assert approx==exact
                pairs_for_scenario.append((wi,rep,ids,ia,ac))
        if sc in ('exact_declared','missing_declared','biased_declared','exact_unknown','missing_unknown','exact_wrongcontext','bounded_declared'):paired[sc]=pairs_for_scenario
        n=measures['baseline']['n']
        results[sc]={'n_noise_cases':n,'n_latent_worlds':n//REPS,'measurements':{k:serialize(v) for k,v in measures.items()},
            'active_choices':dict(decision_counts),'nested_questions':dict(nested),'Monte_Carlo':{k:serialize(v) for k,v in mc.items()}}
    # Paired no-tuning ablations: C9 exact/bounded/missing, C10 acquisition with missing calibration.
    checks={}
    for left,right in [('missing_declared','exact_declared'),('missing_declared','bounded_declared'),('missing_unknown','exact_unknown'),('exact_unknown','exact_declared')]:
        stats=collections.Counter();witness=None
        for u,v in zip(paired[left],paired[right]):
            assert u[:2]==v[:2] and set(v[2])<=set(u[2])
            wi,rep=u[:2];w=WORLDS[wi];s=query_set(u[2],'detailed');t=query_set(v[2],'detailed')
            stats['n']+=1;stats['strict_reduction']+=int(len(t)<len(s));stats['correct_rescue']+=int(len(s)>1 and t=={true_target(w,'detailed')})
            if len(t)<len(s) and witness is None:
                witness={'world':list(map(int,w)),'noise':list(map(int,noise[wi,rep])),'before':sorted(s),'after':sorted(t)}
        checks[f'{left}__to__{right}']={'counts':dict(stats),'first_witness':witness}
    stats=collections.Counter();witness=None
    for wi,rep,ids,ia,ac in paired['missing_unknown']:
        s=query_set(ids,'detailed');t=query_set(ia,'detailed');w=WORLDS[wi];stats['n']+=1
        stats['strict_reduction']+=int(len(t)<len(s));stats['correct_rescue']+=int(len(s)>1 and t=={true_target(w,'detailed')})
        if len(t)<len(s) and witness is None:
            witness={'world':list(map(int,w)),'noise':list(map(int,noise[wi,rep])),'before':sorted(s),'after':sorted(t),'acquisition':NAMES[ac]}
    checks['C10_without_C9_or_context']={'counts':dict(stats),'first_witness':witness}
    # Exact baseline aliases with trusted calibration/context, and same repeat distribution.
    alias=None;all_operator_overlap=None
    for i,j in itertools.combinations(range(len(WORLDS)),2):
        if TARGETS['detailed'][i]==TARGETS['detailed'][j] or B[i]!=B[j] or C[i]!=C[j]:continue
        if OBS[i,0]==OBS[j,0] and alias is None:
            alias={'world_A':WORLDS[i].tolist(),'world_B':WORLDS[j].tolist(),'same_baseline':int(OBS[i,0]),'same_cal':int(B[i]),'same_context':int(C[i]),
                   'nominal_candidate_outputs_A':OBS[i,1:].tolist(),'nominal_candidate_outputs_B':OBS[j,1:].tolist()}
        if np.all(abs(OBS[i]-OBS[j])<=2) and all_operator_overlap is None:
            # Integer support intersection of every observation (including baseline).
            ys=np.maximum(OBS[i]-1,OBS[j]-1)
            assert np.all(abs(ys-OBS[i])<=1) and np.all(abs(ys-OBS[j])<=1)
            all_operator_overlap={'world_A':WORLDS[i].tolist(),'world_B':WORLDS[j].tolist(),'common_possible_observations':ys.tolist(),'same_cal':int(B[i]),'same_context':int(C[i])}
        if alias and all_operator_overlap:break
    assert alias and all_operator_overlap
    if private:
        private.write_text(json.dumps({'noise_seed':1173107,'MC_seed':1178903,'nominal_worlds':WORLDS.tolist(),'noise_vectors':noise.tolist(),'MC_permutations':perms.tolist()},sort_keys=True,indent=2)+'\n')
    return {'protocol_sha256':hashlib.sha256(protocol.read_bytes()).hexdigest(),'worlds':len(WORLDS),'scenarios':results,
      'paired_refinements':checks,'exact_baseline_alias':alias,'bounded_all_operator_overlap':all_operator_overlap,
      'C8_status':'CONDITIONAL_EXACT_CATALOGUE_NOT_PHYSICAL','C9_status':'CALIBRATION_TRUST_AND_SUPPORT_EXTERNAL_ASSUMPTIONS',
      'C10_status':'CONDITIONAL_SINGLE_COST_POLICY_NO_UNIVERSAL_OPTIMALITY','physical_reference4':'NOT_TESTED',
      'n_total_noise_cases':sum(r['n_noise_cases'] for r in results.values()),'n_catalogue_latent_worlds':108,'n_OOC_worlds':36}
def main():
    p=argparse.ArgumentParser();p.add_argument('--protocol',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--private',type=Path)
    a=p.parse_args();result=run(a.protocol,a.private);a.out.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('Cases:',result['n_total_noise_cases'])
if __name__=='__main__':main()
