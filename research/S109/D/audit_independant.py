#!/usr/bin/env python3
"""Independent result auditor: no import of primary code and no input raw signal data."""
import argparse,csv,json
from fractions import Fraction
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
F=Fraction
HERE=Path(__file__).resolve().parent

def check(result_dir):
    r=json.loads((result_dir/'exact_results.json').read_text())
    summary=defaultdict(Counter); keys=set();checks=Counter()
    def verdict(v):return 0 if v==0 else (1 if v>0 else -1)
    with (result_dir/'precision_cases.csv').open(newline='') as f:
        for rec in csv.DictReader(f):
            D=F(rec['D']); R=int(rec['R_true']); e=F(rec['epsilon'])
            a,b,h=map(lambda k:int(rec[k]),['primary_error_sign','calibrant_error_sign','hidden_calibrant_bias'])
            m=rec['method']; k=(D,R,e,a,b,h,m); assert k not in keys;keys.add(k);checks['unique']+=1
            x=D+a*e; y=R+b*e+h
            y_model=y if m=='CAL' else F(m)
            # Direct center/radius reconstruction and worst-case signs.
            radius=e*(2 if m=='CAL' else 1); c=x-y_model
            dlo,hi=c-radius,c+radius
            true=D-R; poss=tuple(str(q) for q in range(2,7) if abs(y-q)<=e)
            expected='' if abs(c)<=radius else str(verdict(c))
            if c==radius==0:expected='0'
            covered=(abs(c-true)<=radius)
            wrong=expected!='' and int(expected)!=verdict(true)
            obs=(F(rec['D_obs']),F(rec['R_obs']),F(rec['relative_slope_truth']),F(rec['lower']),F(rec['upper']),rec['certified_sign'],int(rec['covers_truth']),int(rec['false_certificate']),rec['R_candidates_from_calibrant'],F(rec['absolute_point_error']))
            assert obs==(x,y,true,dlo,hi,expected,int(covered),int(wrong),';'.join(poss),abs(c-true));checks['row_witnesses']+=10
            d=summary[('honest' if h==0 else 'hidden',m)]
            d.update(n=1,truth_covered=int(covered),certified=int(expected!=''),wrong=int(wrong),
              true_r_in_candidate_set=int(str(R) in poss),unique_candidate=int(len(poss)==1),unique_candidate_correct=int(poss==(str(R),)))
            d['absolute_sum']+=abs(c-true)
    assert len(keys)==13*5*3*3*3*3*6==r['rows'];checks['complete_factorial']+=1
    for (context,method),s in summary.items():
        st=r['calibration'][context][method]
        assert F(st['MAE_exact'])==s['absolute_sum']/s['n'];checks['aggregate_MAE']+=1
        for name,val in st.items():
            if name!='MAE_exact':assert val==s[name];checks['aggregate_counts']+=1
    # Algebraic invariance independent of least-squares code: transform the fitted coefficients back to basis D*l, l.
    fits=r['alias']['fits'];canonical=[]
    for ref,fit in fits.items():
        alpha,beta=map(F,fit['coefficients']);ref=F(ref)
        canonical.append((alpha,beta-alpha*ref))
    assert all(coef==canonical[0] for coef in canonical);checks['canonical_parameter_equality']+=len(canonical)
    A,B=canonical[0]
    for ref,pr in r['alias']['held_predictions'].items():
        assert len(pr)==21
        for z,(D,l) in zip(pr,product(range(1,8),(11,13,17)),strict=True):
            assert F(z)==A*D*l+B*l; checks['held_from_canonical']+=1
    # Structural design certificate, not physical signal metrics.
    s=json.loads((result_dir/'source_structure.json').read_text())
    a=s['anderson']; assert len(a['controls_K_epsilon'])==21 and len(set(map(tuple,a['controls_K_epsilon'])))==20
    assert a['T4_zero_design_contrasts']==21*(len([t for t in a['times_kicks'] if t>30])-1)==588
    assert s['boson']['shared_named_array_occurrences']==s['boson']['identical_shared_occurrences']==28
    assert s['physical_training_or_held_prediction_scores']==0;checks['structure']+=4
    return {'audit':'independent reconstruction','checks':dict(checks),'checks_total':sum(checks.values()),'all_passed':True}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,default=HERE/'results');a=p.parse_args()
    print(json.dumps(check(a.results),indent=2,sort_keys=True))
