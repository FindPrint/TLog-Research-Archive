from fractions import Fraction as F
from collections import defaultdict
from itertools import product
from pathlib import Path
import json, math, hashlib

HERE=Path(__file__).resolve().parent
Q=F(1,10); E=F(1,20)
B=(0,1)
def bern(p):
    return tuple((i,p if i else 1-p) for i in B)

def actions(policy,r):
    if policy=='fixed': return [(0,0,F(1))]
    if policy=='random4': return [(a,b,F(1,4)) for a,b in product(B,repeat=2)]
    if policy=='random_diag': return [(a,a,F(1,2)) for a in B]
    if policy=='sensor_only': return [(0,r,F(1))]
    if policy=='input_only': return [(r,0,F(1))]
    if policy=='joint': return [(r,r,F(1))]
    if policy=='joint_invert': return [(1-r,1-r,F(1))]
    raise ValueError(policy)
def law2(q,policy):
    rows=defaultdict(F)
    for h,z in product(B,repeat=2):
        for er,pe in bern(q):
            r=z^er
            for a,b,pa in actions(policy,r):
                for flip,py in bern(E if a==b==z else F(1,2)):
                    y=h^flip
                    rows[(r,a,b,y,h)] += F(1,4)*pe*pa*py
    assert sum(rows.values())==1
    return dict(rows)
def law3(policy):
    rows=defaultdict(F)
    for h,z,m in product(B,repeat=3):
        for n1,p1 in bern(Q):
            for n2,p2 in bern(Q):
                if policy=='repeat':
                    r1=z^m^n1
                    r2=z^m^n2
                    a=b=r1
                    c=(r1,r2)
                elif policy in ('cal_joint','cal_fixed'):
                    k=m^n1
                    r=z^m^n2
                    a=b=r^k if policy=='cal_joint' else 0
                    c=(k,r)
                else: raise ValueError(policy)
                for flip,py in bern(E if a==b==z else F(1,2)):
                    y=h^flip
                    rows[(*c,a,b,y,h)]+=F(1,8)*p1*p2*py
    assert sum(rows.values())==1
    return dict(rows)

def histories(rows):
    marg=defaultdict(F);pos=defaultdict(F)
    for k,v in rows.items():
        marg[k[:-1]]+=v
        if k[-1]==1: pos[k[:-1]]+=v
    return dict(marg),{o:pos[o]/v for o,v in marg.items()}
def score(actual,declared):
    actual_marg,_=histories(actual)
    prior,p=histories(declared)
    assert set(actual_marg)==set(prior)
    assert all(0 < x <1 for x in p.values())
    err=brier=F(0); ll=0.
    for k,v in sorted(actual.items()):
        h=k[-1]; pr=p[k[:-1]]
        pred=int(pr>F(1,2))
        err+=v*int(pred!=h)
        brier+=v*(pr-h)**2
        ll-=float(v)*math.log(float(pr if h else 1-pr))
    return {'error':str(err),'error_decimal':float(err),'brier':str(brier),'brier_decimal':float(brier),'log_loss_nats':ll,
            'histories':len(prior), 'min_confidence':str(min(max(x,1-x) for x in p.values())),
            'max_confidence':str(max(max(x,1-x) for x in p.values()))}
def run():
    policies=['fixed','random4','random_diag','sensor_only','input_only','joint']
    table={p:{str(q):score(law2(q,p),law2(Q,p)) for q in [Q,F(1,2),1-Q]} for p in policies}
    aware=score(law2(1-Q,'joint_invert'),law2(1-Q,'joint_invert'))
    table3={p:score(law3(p),law3(p)) for p in ['repeat','cal_joint','cal_fixed']}
    get=lambda p,q:F(table[p][str(q)]['error'])
    assert get('joint',Q)==F(19,200)
    assert get('fixed',Q)==F(11,40)
    assert F(table['joint'][str(Q)]['brier'])<F(table['fixed'][str(Q)]['brier'])
    assert get('joint',1-Q)==F(91,200)>get('fixed',1-Q)==F(11,40)
    assert histories(law2(Q,'joint'))[0]==histories(law2(1-Q,'joint'))[0]==histories(law2(F(1,2),'joint'))[0]
    assert F(table3['cal_joint']['error'])==F(131,1000)
    assert F(table3['repeat']['error'])==F(11,40)
    assert F(table3['cal_fixed']['error'])==F(11,40)
    # Positive target contrast given history, frozen calibration versus truth.
    contrast=lambda q: (1-2*E)*(1-q)
    result={'protocol_sha256':hashlib.sha256((HERE/'PROTOCOL_C.md').read_bytes()).hexdigest(),
            'budget_two':2,'budget_three':3,'fixed_calibration_q':str(Q),'matching_measurement_error':str(E),
            'two_readings':table,'three_readings':table3,'oracle_inverted_cue':aware,
            'joint_target_conditional_contrast':{str(q):str(contrast(q)) for q in [Q,F(1,2),1-Q]},
            'gates':{'G1':True,'G2':True,'G3':True,'G4':True,'G5':True},
            'interpretation':'Exact deliberately constructed model, not empirical performance; contrast is conditional sensitivity, not a hypothesis-test p-value.'}
    (HERE/'summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':run()
