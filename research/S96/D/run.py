import argparse, hashlib, itertools, json, math
from fractions import Fraction as F
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
MONOLITH=ROOT.parents[1]/'s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'
SHA='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'

def envelope(codes, offsets, e, qb, hb, rb, valid=True):
    if not valid or any(not (0<a<=b and math.isfinite(b)) for a,b in [qb,hb,rb]) or e<0:
        return None
    half=F(1,2) if isinstance(e,F) else .5
    intervals=[]
    for j in (0,1):
        lo=max(code[j]+o-half-e for code,o in zip(codes,offsets))
        hi=min(code[j]+o+half+e for code,o in zip(codes,offsets))
        if lo>hi:
            return None
        intervals.append((lo,hi))
    d=(intervals[1][0]-intervals[0][1],intervals[1][1]-intervals[0][0])
    extremes=[v*q/(2*h*r) for v,q,h,r in itertools.product(d,qb,hb,rb)]
    return min(extremes),max(extremes)

def claim(bounds):
    if bounds is None:return 'REFUSE'
    if bounds[0]>1:return 'ABOVE'
    if bounds[1]<1:return 'BELOW'
    return 'ABSTAIN'

def exact():
    count=0
    # Rational arithmetic, no ties assumed: nearest integer ties-to-even, closed outer interval.
    for q,h,r,c,s in itertools.product([F(1),F(3,4)], [F(1),F(5,4)], [F(1),F(7,8)], [F(k,8) for k in range(-4,5)], [F(k,16) for k in range(-24,25)]):
        y=[c-h*r*s,c+h*r*s]
        red=[tuple(round(v/q) for v in y)]*2
        comp=[red[0],tuple(round(v/q-F(1,2)) for v in y)]
        for codes,offs in [(red,[0,0]),(comp,[0,F(1,2)])]:
            bounds=envelope(codes,offs,F(0),(q,q),(h,h),(r,r));assert bounds[0]<=s<=bounds[1];count+=1
        br=envelope(red,[0,0],F(0),(q,q),(h,h),(r,r))
        bc=envelope(comp,[0,F(1,2)],F(0),(q,q),(h,h),(r,r))
        assert bc[1]-bc[0] <= br[1]-br[0] and bc[1]-bc[0]==(br[1]-br[0])/2;count+=1
    # Hidden gain alias for all offsets and arbitrary h.
    alias=[]
    for h in [F(1),F(2),F(5,3)]:
      for q in [F(1),F(1,3)]:
        for o in [F(0),F(1,2),F(1,4)]:
          a=tuple(round((sgn*h*F(4,5))/q-o) for sgn in [-1,1])
          b=tuple(round((sgn*h*F(6,5)*F(2,3))/q-o) for sgn in [-1,1])
          assert a==b;count+=1;alias.append([str(h),str(q),str(o),a,b])
    return {'assertions':count,'alias':alias,'true_responses':['4/5','6/5'],'hidden_gain':'2/3'}

def generate(seed,n):
    rng=np.random.default_rng(seed)
    out=[]
    for i in range(n):
        fam=i%4
        st=(i//4)%4
        h=float(rng.uniform(.5,2));r=float(rng.uniform(.7,1.5));q=float(rng.uniform(.15,.8))
        c=float(rng.uniform(-2,2));a=float(rng.uniform(-.8,2.7))
        # Independent, heterogeneous finite responses; not target-matched labels.
        delta=[h, h+.18*h**3, np.tanh(h),np.sin(h)][fam]
        y=np.array([c-a*r*delta,c+a*r*delta])
        truth=float((y[1]-y[0])/(2*h*r))
        u,e=[(0,0),(.03,0),(.15,0),(.04,.11)][st]
        qb=(q*(1-u),q*(1+u));hb=(h*(1-u),h*(1+u));rb=(r*(1-u),r*(1+u))
        noise=rng.uniform(-e,e,size=(2,2))
        for cond in ['VALID','GAIN','DRIFT','CLIP','WRONG_Q','DECLARED_INVALID']:
            v=y.copy();qbb=qb
            if cond=='GAIN':v*=1.35
            if cond=='DRIFT':v+=q*np.array([-.8,.8])
            if cond=='CLIP':v=np.clip(v,-1.8*q,1.8*q)
            if cond=='WRONG_Q':qbb=tuple(z*.75 for z in qb)
            for policy,offs in [('RED',[0.,0.]),('COMP',[0.,.5])]:
                codes=[tuple(int(k) for k in np.rint(v/q-o+noise[t])) for t,o in enumerate(offs)]
                b=envelope(codes,offs,e,qbb,hb,rb,cond!='DECLARED_INVALID')
                out.append(dict(world=i,family=fam,stratum=st,condition=cond,policy=policy,truth=truth,codes=codes,offs=offs,epsilon=e,q_bounds=qbb,h_bounds=hb,r_bounds=rb,bounds=b,claim=claim(b)))
    return out

def summarize(rows):
    out={}
    for cond in sorted({r['condition'] for r in rows}):
      out[cond]={}
      for pol in ['RED','COMP']:
        a=[r for r in rows if r['condition']==cond and r['policy']==pol]
        b=[r for r in a if r['bounds'] is not None]
        cov=sum(z['bounds'][0]-1e-12<=z['truth']<=z['bounds'][1]+1e-12 for z in b)
        decisions=[z for z in a if z['claim'] in ('ABOVE','BELOW')]
        correct=sum((z['truth']>1)==(z['claim']=='ABOVE') for z in decisions)
        out[cond][pol]=dict(n=len(a),covered=cov,refused=len(a)-len(b),errors=len(decisions)-correct,correct=correct,decisions=len(decisions),width_median=float(np.median([z['bounds'][1]-z['bounds'][0] for z in b])) if b else None)
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('--part',choices=['DEV','CAL','HELD'],required=True);p.add_argument('--out',required=True);args=p.parse_args()
    assert hashlib.sha256(MONOLITH.read_bytes()).hexdigest()==SHA
    seeds={'DEV':(96301,24),'CAL':(96302,48),'HELD':(96303,192)}
    rows=generate(*seeds[args.part]); summary=summarize(rows)
    strata={str(j):summarize([z for z in rows if z['stratum']==j])['VALID'] for j in range(4)}
    n=seeds[args.part][1];v=summary['VALID'];red=v['RED'];co=v['COMP'];ex=exact()
    gates={'G1':red['covered']==co['covered']==n,'G2':co['width_median']<=.8*red['width_median'],'G3':co['correct']-red['correct']>=.15*n and co['errors']==red['errors']==0,'G4':co['decisions']>=.6*n,'G5':all(z['refused']==n for z in summary['DECLARED_INVALID'].values()),'G6':len(ex['alias'])==18}
    result={'partition':args.part,'monolith_sha256':SHA,'monolith_note':'frozen source hash only; independent mathematical experiment, not monolith estimator validation','summary':summary,'strata':strata,'gates':gates,'exact':ex,'rows':rows}
    Path(args.out).write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
