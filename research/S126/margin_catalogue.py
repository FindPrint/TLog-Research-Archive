"""Posthoc sensitivity to hypothetical standardized uncertainty, not calibrated error."""
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'A/public'))
from catalogue import signature
def main():
    src=HERE.parent/'A/private/measurements.json'
    rows=json.loads(src.read_text())
    dev=[r for r in rows if r['split']=='DEV' and r['kind']=='principal']
    ss=[signature(r) for r in dev];coord=[];center=[];den=[];vec=[]
    for k in ss[0]:
        vs=[r[k]['delta'] for r in ss]
        if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in vs):continue
        u=np.array(vs);d=float(np.ptp(u))
        if not d>32*np.spacing(max(abs(u))):continue
        coord.append(k);center.append(float(np.median(u)));den.append(d);vec.append(u)
    m=np.array(vec).T;center=np.array(center);den=np.array(den);m=(m-center)/den
    labels=np.array([r['label'] for r in dev]);unique=sorted(set(labels))
    t=json.load(open(HERE/'group_catalogue.json'))['levels']['1/10']['threshold']
    summaries={};checks=0;total=0
    for sp in ['HELD','TRANSFER']:
        r0=[r for r in rows if r['split']==sp and r['kind']=='principal']
        result={}
        for rad in [0.,.01,.05,.10,.25]:
            stats=dict(n=len(r0),qualified=0,refused=0,possible_contains_true=0,robust_supported_true=0,possible_singletons=0,false_possible_singletons=0,robust_compatible_singletons=0,out_of_catalog=0,possible_total=0,robust_total=0)
            for r in r0:
                s=signature(r);vs0=[s[k]['delta'] for k in coord]
                if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in vs0):
                    stats['refused']+=1;continue
                z=(np.array(vs0)-center)/den
                d=np.max(np.abs(m-z),axis=1)
                # For each labelled prototype, all 69 dimensions use same hypothetical radius in DEV range units.
                lo=np.maximum(d-rad,0);hi=d+rad
                p=set(labels[lo<=t]);g=set(labels[hi<=t])
                assert g<=p;checks+=1
                if rad==0:assert g==p;checks+=1
                stats['qualified']+=1;stats['possible_contains_true']+=r['label'] in p;stats['robust_supported_true']+=r['label'] in g
                stats['possible_singletons']+=len(p)==1
                stats['false_possible_singletons']+=len(p)==1 and r['label'] not in p
                # only possible singleton with guaranteed containment of same prototype
                stats['robust_compatible_singletons']+=len(p)==1 and p==g
                stats['possible_total']+=len(p);stats['robust_total']+=len(g)
                stats['out_of_catalog']+=not p
            stats['mean_possible']=stats['possible_total']/stats['qualified'];stats['mean_robust']=stats['robust_total']/stats['qualified']
            result[str(rad)]=stats
        for i in range(4):
            a,b=list(result.values())[i:i+2]
            assert a['possible_total']<=b['possible_total'] and a['robust_total']>=b['robust_total'];checks+=2
        summaries[sp]=result
    return dict(scope="hypothetical standardized uncertainty using already inspected S126-A; not calibrated error, not validation",sha256=hashlib.sha256(src.read_bytes()).hexdigest(),threshold=t,coordinates=len(coord),checks=checks,results=summaries)
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
