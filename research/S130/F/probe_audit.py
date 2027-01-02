"""Response moment trace metrology: paired vs separate probes, conditional bounds."""
import csv,json,sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
KS=(8,32,128,512)
ALPHA=.05
WORLDS=(('weak_pos',.012),('strong_pos',.12),('weak_neg',-.012),('zero',0.))
def main(path):
    checks=0;records=[]
    def check(x):
        nonlocal checks
        assert x;checks+=1
    for g in range(64):
        n=(16,32)[g%2];rng=np.random.default_rng(13060000+g)
        # Fixed ground truth known only to this simulation, never fitted to the probes.
        V,_=np.linalg.qr(rng.normal(size=(n,n)))
        s=np.geomspace(.4,2.5,n)
        M=(V*s)@V.T
        d=np.linspace(-.045,.045,n);d-=np.mean(d)
        z=rng.choice((-1.,1.),size=(max(KS),n));w=rng.choice((-1.,1.),size=z.shape)
        r0=np.einsum('ij,jk,ik->i',z,M,z)/n
        for name,delta in WORLDS:
            v=d+delta;S=(V*(s+v))@V.T;D=S-M
            check(np.all(s+v>0))
            val=float(np.mean(v));check(abs(np.trace(D)/n-val)<2e-15)
            check(np.linalg.eigvalsh(D)[0]>=min(v)-2e-14 and np.linalg.eigvalsh(D)[-1]<=max(v)+2e-14)
            r1=np.einsum('ij,jk,ik->i',z,S,z)/n
            r1sep=np.einsum('ij,jk,ik->i',w,S,w)/n
            yp=r1-r0;ys=r1sep-r0
            check(np.all(yp>=min(v)-2e-14) and np.all(yp<=max(v)+2e-14))
            check(np.all(r0>=min(s)-2e-14) and np.all(r0<=max(s)+2e-14))
            for k in KS:
                for a,scope in ((ALPHA,'pointwise'),(ALPHA/16,'family16')):
                    radp=(max(v)-min(v))*np.sqrt(np.log(2/a)/(2*k))
                    # Separate probes; bound each of two means with a/2.
                    rads=((max(s)-min(s))+(max(s+v)-min(s+v)))*np.sqrt(np.log(4/a)/(2*k))
                    B=.045 if delta<0 else -.045 if delta>0 else .045
                    # Deliberately invalid declaration in stress; no adoption.
                    for method,est,rad in [('paired',float(np.mean(yp[:k])),radp),('separate',float(np.mean(ys[:k])),rads),('hidden_unpaired',float(np.mean(ys[:k])),radp),('hidden_bias',float(np.mean(yp[:k]))+B,radp)]:
                        lo,hi=est-rad,est+rad
                        sign=1 if lo>0 else -1 if hi<0 else 0
                        truth=1 if delta>0 else -1 if delta<0 else 0
                        cover=lo<=val<=hi
                        check(lo<=hi);check((sign==0) or ((lo>0) if sign==1 else (hi<0)))
                        records.append(dict(group=g,n=n,world=name,k=k,scope=scope,method=method,truth=truth,delta=val,est=est,radius=float(rad),lo=float(lo),hi=float(hi),cover=bool(cover),sign=sign,wrong=bool(sign and sign!=truth)))
    agg=[]
    for k in KS:
        for sc in ('pointwise','family16'):
            for m in ('paired','separate','hidden_unpaired','hidden_bias'):
                a=[r for r in records if r['k']==k and r['scope']==sc and r['method']==m]
                agg.append(dict(k=k,scope=sc,method=m,n=len(a),cover=sum(r['cover'] for r in a),sign_certified=sum(r['sign']!=0 for r in a),wrong=sum(r['wrong'] for r in a),mae=float(np.mean([abs(r['delta']-r['est']) for r in a]))))
    grp=[]
    for sc in ('pointwise','family16'):
        for m in ('paired','separate','hidden_unpaired','hidden_bias'):
            by=[[r for r in records if r['group']==g and r['scope']==sc and r['method']==m] for g in range(64)]
            check(all(len(x)==16 for x in by));grp.append(dict(scope=sc,method=m,groups=64,simultaneous_cover=sum(all(r['cover'] for r in x) for x in by)))
    out=dict(checks=checks,groups=64,worlds=256,scope='synthetic linear impulse trace only; no universal reference',alpha=ALPHA,summary=agg,group_coverage=grp,rows=records)
    Path(path).write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(json.dumps({'checks':checks,'summary':[a for a in agg if a['scope']=='family16'],'group_coverage':grp},indent=2))
if __name__=='__main__':main(sys.argv[1])
