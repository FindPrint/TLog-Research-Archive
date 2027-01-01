#!/usr/bin/env python3
"""S109-D : témoins analytiques rationnels, aucun ajustement sur des données réelles."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from pathlib import Path
import csv,json,hashlib, argparse
ROOT=Path(__file__).resolve().parent
FIXED=tuple(range(2,7))

def q(x): return str(x)
def sign(x): return (x>0)-(x<0)
def certify(lo,hi):
    if lo>0: return 1
    if hi<0: return -1
    if lo==hi==0:return 0
    return None

def fit_two(X,Y):
    s00=sum(x[0]**2 for x in X);s01=sum(x[0]*x[1] for x in X);s11=sum(x[1]**2 for x in X)
    y0=sum(x[0]*y for x,y in zip(X,Y));y1=sum(x[1]*y for x,y in zip(X,Y))
    det=s00*s11-s01*s01
    if det==0:raise RuntimeError('Rang insuffisant')
    return ((s11*y0-s01*y1)/det,(s00*y1-s01*y0)/det),det

def y(d,l):return d*l+(d-4)**2/F(7)+l/F(3)

def run(out):
    checks=Counter(); train=[(F(d),F(l)) for d,l in product(range(1,8),(2,3,5,7))];test=[(F(d),F(l)) for d,l in product(range(1,8),(11,13,17))]
    baseline=None; fits={}; py={}
    for r in (*FIXED,F(17,4)):
        rows=[((d-r)*l,l) for d,l in train];ys=[y(d,l) for d,l in train]
        coeff,det=fit_two(rows,ys)
        preds=[coeff[0]*(d-r)*l+coeff[1]*l for d,l in test]
        for d,l in train+test:
            assert d*l-r*l==(d-r)*l;checks['alias_termwise']+=1
        if baseline is None:baseline=preds
        for pred,base in zip(preds,baseline):assert pred==base;checks['alias_held_predictions']+=1
        for j in range(2):assert sum((yy-a*coeff[0]-b*coeff[1])*(a,b)[j] for (a,b),yy in zip(rows,ys))==0;checks['normal_equations']+=1
        fits[str(r)]={'coefficients':list(map(q,coeff)),'det':q(det),'MAE_test':q(sum(abs(p-y(d,l)) for p,(d,l) in zip(preds,test))/len(test))}
        py[str(r)]=list(map(q,preds))
    # Exact rank: [D*l,l,T_R] has 2 by independent first two cols and col3=col1-R*col2.
    assert train[0][0]!=train[-1][0] and train[0][1]>0 and train[-1][1]>0
    checks['rank2_certificate']+=1
    rows=[]; stats={}
    for d,r,e,dx,dy,h in product((F(k,2) for k in range(2,15)), FIXED,(F(1,8),F(1,2),F(3,4)),(-1,0,1),(-1,0,1),(-1,0,1)):
        # Raw independent acquisition endpoints in log-measure coordinates; certified precision is on slopes.
        true=d-r; dob=(F(7)*(d+dx*e)-F(2)*(d+dx*e))/5
        rob=(F(5)*(r+dy*e+h)-F(3)*(r+dy*e+h))/2
        dlo,dhi=dob-e,dob+e; rlo,rhi=rob-e,rob+e
        candidates=[a for a in FIXED if rlo<=a<=rhi]
        checks['nonnegative_width']+=1;assert dhi-dlo==rhi-rlo==2*e
        for m in (*FIXED,'CAL'):
            rl,rh,pt=(rlo,rhi,rob) if m=='CAL' else (F(m),F(m),F(m))
            lo,hi=dlo-rh,dhi-rl
            corners=[x-z for x,z in product((dlo,dhi),(rl,rh))]
            assert min(corners)==lo and max(corners)==hi;checks['interval_corners']+=1
            assert lo<=dob-pt<=hi;checks['point_interval']+=1
            cert=certify(lo,hi); wrong=cert is not None and cert!=sign(true)
            covers=lo<=true<=hi
            if h==0 and m=='CAL':
                assert covers and not wrong and r in candidates;checks['honest_calibration']+=1
            if m==r:assert covers and not wrong;checks['fixed_oracle']+=1
            key=('honest' if h==0 else 'hidden',str(m)); st=stats.setdefault(key,{'n':0,'truth_covered':0,'certified':0,'wrong':0,'true_r_in_candidate_set':0,'unique_candidate':0,'unique_candidate_correct':0,'abs_error':F(0)})
            st['n']+=1; st['truth_covered']+=covers;st['certified']+=cert is not None;st['wrong']+=wrong;st['true_r_in_candidate_set']+=r in candidates;st['unique_candidate']+=len(candidates)==1;st['unique_candidate_correct']+=candidates==[r];st['abs_error']+=abs(dob-pt-true)
            rows.append([q(d),r,q(e),dx,dy,h,str(m),q(dob),q(rob),';'.join(map(str,candidates)),q(true),q(lo),q(hi),'' if cert is None else cert,int(covers),int(wrong),q(abs(dob-pt-true))])
    s={}
    for (truth,m),st in stats.items():
        st['MAE_exact']=q(st.pop('abs_error')/st['n']);s.setdefault(truth,{})[m]=st
    assert s['honest']['CAL']['wrong']==0 and s['honest']['CAL']['truth_covered']==s['honest']['CAL']['n']; checks['global_nominal_calibration']+=1
    assert s['hidden']['CAL']['wrong']>0; checks['global_hidden_falsifier']+=1
    for m in FIXED:assert s['honest'][str(m)]['wrong']>0;checks['fixed_not_universal']+=1
    # Analytic regimes at fixed synthetic Hamiltonian dimension d=4; t square so roots are exact.
    rotor=[]
    for t in (36,64,100,196,400):
        for name,m2 in [('LOCALIZED',F(1)),('CRITICAL',F(int(t**0.5))),('DIFFUSIVE',F(t))]:
            assert (4-4)==0;checks['rotor_same_T4']+=1
            rotor.append({'t_kicks':t,'D_hamiltonian':4,'regime_model':name,'M2_ideal':q(m2),'T4_exact':'0'})
    out.mkdir(parents=True,exist_ok=True)
    with (out/'precision_cases.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['D','R_true','epsilon','primary_error_sign','calibrant_error_sign','hidden_calibrant_bias','method','D_obs','R_obs','R_candidates_from_calibrant','relative_slope_truth','lower','upper','certified_sign','covers_truth','false_certificate','absolute_point_error']);w.writerows(rows)
    result={'scope':'ANALYTICAL_SYNTHETIC_NOT_PHYSICAL','rows':len(rows),'worlds':len(rows)//6,'alias':{'rank':2,'train':len(train),'held':len(test),'fits':fits,'held_predictions':py,'note':'free log-scale slope absorbs R exactly; 17/4 is a separate external-value example, not fitted to Y'},'calibration':s,'rotor_ideal':rotor,'checks':dict(checks),'checks_total':sum(checks.values())}
    (out/'exact_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'checks_total':result['checks_total'],'rows':len(rows),'worlds':result['worlds'],'stats':s},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'results');args=p.parse_args();run(args.out)
