"""Independent aggregation and rational MSE checks; no import from runner."""
import argparse,json,itertools,math
from fractions import Fraction as F
from pathlib import Path
from collections import defaultdict
def main(src,out):
    R=json.loads((src/'results.json').read_text())
    ledger=json.loads((src/'ledger.json').read_text())
    inputs=json.loads((src/'calibration_inputs.json').read_text())
    indexed={(x['g'],x['h'],x['q']):x for x in inputs}
    seen=set(); bag=defaultdict(list); checks=0
    def ck(condition):
        nonlocal checks
        assert condition
        checks+=1
    for r in ledger:
        k=(r['g'],r['h'],r['q']); x=indexed[k]
        key=k+(r['policy'],);ck(key not in seen);seen.add(key)
        a='TABL'.index(r['a'])
        if r['policy'] in 'TABL' and len(r['policy'])==1:ck(r['policy']==r['a'])
        if r['policy']=='fixed':ck(a==R['fixed'][str(r['h'])+r['q']])
        if r['policy']=='local':
            means=[sum(e[i] for e in x['cal'])/36 for i in range(4)]
            ck(a==min(range(4),key=means.__getitem__))
        if r['policy']=='gate':
            d=[[e[0]-e[i] for e in x['cal']] for i in (1,2,3)]
            m=[sum(v)/36 for v in d]; j=max(range(3),key=m.__getitem__)
            sd=math.sqrt(sum((z-m[j])**2 for z in d[j])/35)
            lb=m[j]-2.394*sd/6
            ck(abs(lb-r['gate_lb'])<1e-10);ck(a==(j+1 if lb>.01 else 0))
        if r['policy']=='mc':ck(a==0 or r['mc_prob']>.975)
        ck(r['lost']==x['lost'][a]); ck(r['estimate']==(x['X'] if r['lost'] else x['estimate'][a]))
        ck(r['truth']==x['truth']);ck(r['error']==r['estimate']-r['truth'])
        l=r['estimate']-r['radius'];u=r['estimate']+r['radius']
        ck(r['radius']==R['quantiles'][f"{r['h']}{r['q']}:{r['policy']}"])
        ck(r['cover']==(l<=r['truth']<=u)); ck(r['sign']==(1 if l>0 else -1 if u<0 else 0))
        ck(r['false_sign']==bool(r['sign'] and r['sign']*r['truth']<=0))
        for h in (0,r['h']):bag[f"{r['stress']}:{r['q']}:{h}:{r['policy']}"].append(r)
    ck(len(seen)==32400);ck(len(indexed)==3600);ck(len({r['g'] for r in ledger})==600)
    for k,v in bag.items():
        d=R['results'][k]; n=len(v)
        ck(n==d['n']);ck(math.isclose(math.fsum(r['error']**2 for r in v)/n,d['mse'],rel_tol=1e-14))
        ck(sum(r['cover'] for r in v)/n==d['coverage'])
        ck(sum(r['false_sign'] for r in v)==d['false_sign'])
        ck(sum(not r['sign'] for r in v)==d['abstention'])
        ck(sum(r['lost'] for r in v)==d['lost'])
        for a in 'TABL':ck(sum(r['a']==a for r in v)==d['actions'][a])
    # Exact enumeration Rademacher independent components. All variance units square integers.
    cases=0
    for i,c,x,a,b in itertools.product(range(1,4),repeat=5):
      sums=[F(0)]*5
      for signs in itertools.product((-1,1),repeat=6):
        I,C,E1,E2,EA,EB=[w*s for w,s in zip((i,c,x,x,a,b),signs)]
        # P=S+C. Error terms only.
        vals=[I+F(E1+E2,2),E1-EA,E1-EB-C,I+C+F(E1+E2,2),E1-EB]
        sums=[s+v*v/64 for s,v in zip(sums,vals)]
      expected=[F(i*i)+F(x*x,2),F(x*x+a*a),F(x*x+b*b+c*c),F(i*i+c*c)+F(x*x,2),F(x*x+b*b)]
      ck(sums==expected);ck((sums[1]<sums[0])==(i*i>F(x*x,2)+a*a));cases+=1
    out.write_text(json.dumps({'assertions':checks,'rational_cases':cases,'held_decisions':len(ledger),'independent_groups':600,'summary_cells':len(bag)},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.src,a.out)
