"""Requalify already-seen synthetic A, independent secondary group rank."""
import json,math,sys,hashlib
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'A/public'))
from catalogue import signature
def main():
    src=HERE.parent/'A/private/measurements.json'
    rows=json.loads(src.read_text())
    dev=[r for r in rows if r['split']=='DEV' and r['kind']=='principal']
    signatures=[signature(r) for r in dev];coords=[];den=[];center=[];vectors=[]
    for k in signatures[0]:
        vv=[s[k]['delta'] for s in signatures]
        if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in vv):continue
        u=np.array(vv);span=float(np.ptp(u))
        if not span>32*np.spacing(max(abs(u))):continue
        coords.append(k);den.append(span);center.append(float(np.median(u)));vectors.append(u)
    den=np.array(den);center=np.array(center);mat=(np.array(vectors).T-center)/den
    labs=np.asarray([r['label'] for r in dev]);labels=sorted(set(labs.tolist()))
    assert not any(set(r['group'] for r in dev)&set(r['group'] for r in rows if r['split']==s) for s in ['CAL','HELD','TRANSFER'])
    scores={}
    checks=1
    for r in rows:
        if r['split']=='DEV':continue
        sg=signature(r);v=[sg[k]['delta'] for k in coords]
        if any(not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) for x in v):scores[r['record']]=None;continue
        dist=np.max(abs(mat-(np.array(v)-center)/den),axis=1)
        scores[r['record']]=[float(min(dist[labs==z])) for z in labels]
        assert np.isfinite(dist).all();checks+=len(dist)
    def by_group(sp):
        g=defaultdict(list)
        for r in rows:
            if r['split']==sp and r['kind']=='principal':g[r['group']].append(r)
        return g
    cal=by_group('CAL')
    assert all(len(v)==2 for v in cal.values());checks+=len(cal)
    score=[]
    for g,rr in sorted(cal.items()):
        t=[math.inf if scores[r['record']] is None else scores[r['record']][labels.index(r['label'])] for r in rr]
        score.append(max(t))
    result={}
    for alpha in [Fraction(1,10),Fraction(1,5)]:
        k=math.ceil((len(score)+1)*(1-alpha));t=sorted(score)[k-1] if k<=len(score) else math.inf
        allpred={}
        stats={}
        for sp in ['HELD','TRANSFER','CAL']:
            gp=by_group(sp);n=qual=covered=single=err=group_covered=group_qualified=total_size=0
            for g,rr in gp.items():
                cc=[];qq=[]
                for r in rr:
                    n+=1;ds=scores[r['record']]
                    if ds is None:
                        qq.append(False);cc.append(False);continue
                    found=[lab for lab,d in zip(labels,ds) if d<=t]
                    # A set of zero labels is a named out-of-catalog outcome, never forced fit.
                    allpred[r['record']]=found
                    qual+=1;qq.append(True);ok=r['label'] in found;cc.append(ok)
                    covered+=ok;total_size+=len(found)
                    if len(found)==1:single+=1;err+=not ok
                    assert set(found)<=set(labels);checks+=1
                group_qualified+=all(qq);group_covered+=all(cc)
            stats[sp]=dict(groups=len(gp),rows=n,qualified=qual,refused=n-qual,covered=covered,group_qualified=group_qualified,group_covered=group_covered,singletons=single,singleton_errors=err,mean_set_size=total_size/qual if qual else None)
        alias=[r for r in rows if r['kind']=='alias']
        for g in set(r['group'] for r in alias):
            a,b=[r for r in alias if r['group']==g];assert scores[a['record']]==scores[b['record']];checks+=1
        result[str(alpha)]=dict(alpha=str(alpha),calibration_groups=len(cal),rank=k,threshold=t if math.isfinite(t) else None,threshold_infinite=not math.isfinite(t),stats=stats)
    return dict(scope="posthoc group score qualification on S126-A already used synthetic bank; no independent confirmation",measurements_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),coords=len(coords),dev_rows=len(dev),labels=labels,checks=checks,levels=result)
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2,allow_nan=False))
