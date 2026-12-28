#!/usr/bin/env python3
"""S78-C: independent Bayes conditioning and exhaustive policy optimization.

No import of original runner. For reproducibility, point --bank at extracted C archive.
"""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import argparse,hashlib,json,math,zipfile

Q0=F(1,10); E=F(1,20)
class Audit:
    def __init__(self):self.n=0
    def check(self,ok,what):
        self.n+=1
        if not ok:raise AssertionError(what)

def outcome(weights, q_decl, q_true, invert=False):
    # Action-pair type weights: diagonal matching cue, anti-cue, off diagonal.
    # P(Z=R | R)=1-q because Z fair. For off diagonal, no informative read.
    matches=(1-q_decl,q_decl,F(0)); actual=(1-q_true,q_true,F(0))
    correct=F(0); sq=F(0); nll=0.; confidence=[]
    for w,p,p_real in zip(weights,matches,actual):
        if w==0:continue
        c=F(1,2)+(F(1,2)-E)*p
        t=F(1,2)+(F(1,2)-E)*p_real
        correct+=w*t
        sq+=w*(t*(1-c)**2+(1-t)*c*c)
        nll+=float(w)*(-float(t)*math.log(float(c))-float(1-t)*math.log(float(1-c)))
        confidence.append(c)
    return 1-correct,sq,nll,min(confidence),max(confidence)

def weight_map(policy):
    weights=[F(0),F(0),F(0)]
    for r,pairs in enumerate(policy):
        for (a,b),pr in pairs:
            weights[0 if a==b==r else 1 if a==b else 2]+=pr/2
    return tuple(weights)

def real_map(pairs):return tuple((((a,b),F(1)),) for a,b in pairs)

def audit(bank):
    a=Audit()
    report=json.loads((bank/'summary.json').read_text())
    a.check(report['protocol_sha256']==hashlib.sha256((bank/'PROTOCOL_C.md').read_bytes()).hexdigest(),'protocol hash')
    policies={
        'fixed':real_map(((0,0),(0,0))),
        'random4':tuple(tuple((x,F(1,4)) for x in product(range(2),repeat=2)) for _ in range(2)),
        'random_diag':tuple((((0,0),F(1,2)),((1,1),F(1,2))) for _ in range(2)),
        'sensor_only':real_map(((0,0),(0,1))),
        'input_only':real_map(((0,0),(1,0))),
        'joint':real_map(((0,0),(1,1))),
    }
    def check_row(row,expected,where):
        e,b,ll,cmin,cmax=expected
        for key,value in [('error',e),('brier',b),('min_confidence',cmin),('max_confidence',cmax)]:
            a.check(F(row[key])==value,f'{where} {key}')
        for key,value in [('error_decimal',e),('brier_decimal',b),('log_loss_nats',ll)]:
            a.check(abs(row[key]-float(value))<1e-14,f'{where} {key}')
    for p,policy in policies.items():
        w=weight_map(policy)
        a.check(sum(w)==1,f'{p} total')
        for q,row in report['two_readings'][p].items():
            check_row(row,outcome(w,Q0,F(q)),p+' '+q)
    check_row(report['oracle_inverted_cue'],outcome((F(0),F(1),F(0)),1-Q0,1-Q0),'oracle')
    # For independently known cue K and target cue R, R xor K = Z xor E0 xor E1.
    # Correct estimate probability (1-Q)^2+Q^2. Without K, global bit M
    # remains symmetric regardless of two untrusted cues.
    rho=(1-Q0)**2+Q0**2
    check_row(report['three_readings']['cal_joint'],outcome((F(1),F(0),F(0)),1-rho,1-rho),'cal_joint')
    check_row(report['three_readings']['cal_fixed'],outcome((F(1,2),F(1,2),F(0)),1-rho,1-rho),'cal_fixed')
    check_row(report['three_readings']['repeat'],outcome((F(1),F(0),F(0)),F(1,2),F(1,2)),'repeat')
    for q,v in report['joint_target_conditional_contrast'].items():
        a.check(F(v)==(1-2*E)*(1-F(q)),f'conditional contrast {q}')
    # Independently derive marginal histories of joint rule. P(R=r,Y=y)=1/4
    # because target and nuisance bits fair independent, not because no effect.
    # Verify by a direct conditional factorization over h,z, independent from bank.
    for q in (Q0,F(1,2),1-Q0):
        for r,y in product(range(2),repeat=2):
            prob=F(0)
            for h,z in product(range(2),repeat=2):
                cue=1-q if z==r else q
                match=E if r==z else F(1,2)
                val=1-match if y==h else match
                prob+=F(1,4)*cue*val
            a.check(prob==F(1,4),'marginal alias')
    # Exact best attainable error under unrestricted deterministic mappings and
    # under the one-variable constraints. Randomized mixtures cannot beat min.
    maps=list(product(list(product(range(2),repeat=2)),repeat=2))
    def best(q,allowed):
        rows=[(outcome(weight_map(real_map(m)),q,q)[0],m) for m in maps if allowed(m)]
        return min(rows)[0], [m for e,m in rows if e==min(rows)[0]]
    joint,mp_joint=best(Q0,lambda m:True)
    inp,mp_input=best(Q0,lambda m:m[0][1]==m[1][1])
    sen,mp_sensor=best(Q0,lambda m:m[0][0]==m[1][0])
    a.check(joint==F(19,200) and len(mp_joint)==1,'optimal two-variable policy')
    a.check(inp==sen==F(11,40),'optimal one-variable policy')
    a.check(report['gates']=={'G1':True,'G2':True,'G3':True,'G4':True,'G5':True},'reported gates')
    return {'checks':a.n,'reported_all_scores_verified':True,'policy_optimization':{'joint':str(joint),'input_only_optimal':str(inp),'sensor_only_optimal':str(sen)},
            'counterexample_scope':'Finite artificial conditional response; all scores exact under known stipulations. One-variable heuristic reported in bank is not best one-variable rule; fixed is optimal under either one-variable constraint. Joint still wins correctly calibrated.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--bank',type=Path,required=True)
    args=parser.parse_args();print(json.dumps(audit(args.bank),indent=2,sort_keys=True))
