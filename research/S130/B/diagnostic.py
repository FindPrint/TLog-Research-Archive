"""Post-result explanatory contrast (same POST innovations) and analytic OU-like AR2 covariance."""
import argparse,json,math
from pathlib import Path
from collections import Counter
import numpy as np
def finite(v):return isinstance(v,(int,float)) and math.isfinite(v)
def sg(a,b):
    if isinstance(a,str) and isinstance(b,str):return 'CATEGORY_SAME' if a==b else 'CATEGORY_CHANGED'
    if not finite(a) or not finite(b):return 'UNAVAILABLE'
    t=32*math.ulp(max(abs(a),abs(b)));return 'UP' if b-a>t else 'DOWN' if b-a< -t else 'UNRESOLVED'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    rows=json.loads((a.evidence/'measurements.json').read_text());out=[];anal=[]
    for g in rows:
        w=g['w'];theory={}
        for st in ('DOWN','SAME','UP'):
            r=g['states'][st]['r'];aa=2*r*np.cos(w);b=-r*r;ac1=aa/(1-b);ac2=aa*ac1+b
            theory[st]={'rho1':float(ac1),'rho2':float(ac2),'tau':g['states'][st]['tau'],'variance':1.}
        anal.append(dict(g=g['g'],split=g['split'],w=w,theory=theory,rho1_sign=sg(theory['DOWN']['rho1'],theory['UP']['rho1']),rho2_sign=sg(theory['DOWN']['rho2'],theory['UP']['rho2'])))
        for n in (64,128):
            x=g['states']['DOWN']['views']['COR'][str(n)];y=g['states']['UP']['views']['COR'][str(n)]
            fields={k:dict(down=x['fields'][k]['value'],up=y['fields'][k]['value'],sign=sg(x['fields'][k]['value'],y['fields'][k]['value'])) for k in x['fields']}
            # base indexes: 8-11 lag1/2/4/8; last five ar
            out.append(dict(g=g['g'],split=g['split'],n=n,fields=fields,base_rho1=sg(x['base'][8],y['base'][8]),base_rho2=sg(x['base'][9],y['base'][9]),base_ar_radius=sg(x['base'][-5],y['base'][-5])))
    sums={}
    for n in (64,128):
        ps=[p for p in out if p['split'].startswith('HELD') and p['n']==n]
        sums[str(n)]={'fields':{k:dict(Counter(p['fields'][k]['sign'] for p in ps)) for k in ps[0]['fields']},'base':{k:dict(Counter(p[k] for p in ps)) for k in ('base_rho1','base_rho2','base_ar_radius')},'opp':sum(sum(v['sign']=='UP' for v in p['fields'].values())*sum(v['sign']=='DOWN' for v in p['fields'].values()) for p in ps)}
    a.out.write_text(json.dumps(dict(note='Exploratory post-result; no new gate. Contrasting controlled generator states with shared innovative/nuisance draws, not empirical causal proof.',analytic=anal,matched=out,summary=sums),indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
