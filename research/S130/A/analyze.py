"""Conditional reference predictions use only qualified G,K,W; Q independent diagnostic."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,math,itertools,json
from pathlib import Path
import numpy as np
from scipy.special import gammaincc
from run import dump,sha,STRESSES,EPS
def slope(m,extra=0):
    x,y=np.array(m['x']),np.array(m['y']);delta=m['delta']+extra
    lo=-math.inf;hi=math.inf
    for i,j in itertools.combinations(range(len(x)),2):
        dx=x[j]-x[i];dy=y[j]-y[i]
        if dx==0:
            if abs(dy)>2*delta:return None
        else:
            if dx<0:dx=-dx;dy=-dy
            lo=max(lo,(dy-2*delta)/dx);hi=min(hi,(dy+2*delta)/dx)
    if not math.isfinite(lo) or not math.isfinite(hi) or lo>hi:return None
    return [float(lo),float(hi)]
def mid(i):return sum(i)/2
def mul(a,b):
    c=[x*y for x in a for y in b];return [min(c),max(c)]
def add(a,b):return [a[0]+b[0],a[1]+b[1]]
def sub(a,b):return [a[0]-b[1],a[1]-b[0]]
def ratio(a,b):
    if b[0]<=0:return None
    return mul(a,[1/b[1],1/b[0]])
def contains(i,x):return i is not None and i[0]<=x<=i[1]
def sign(i):return None if i is None or i[0]<=0<=i[1] else 1 if i[0]>0 else -1
def disjoint(i,j):return i is None or j is None or i[1]<j[0] or j[1]<i[0]
def measurement(g,q):
    G=slope(g['G']);K=slope(g['K']);W=slope(g['W']) if g['W'] is not None else [0.,0.]
    Q=slope(g['Q'][q],EPS)
    out={'D':G,'a':K,'beta':W,'response_slope':Q}
    if G is None or K is None or W is None or min(G[0],K[0],G[0]+W[0])<=0:
        return out|{'status':'NO_SUPPORT','prediction':None,'reference':None,'R_obs':None}
    R=sub(mul([int(q)+1]*2,K),W);s=ratio(sub(R,G),K)
    obs=add(G,mul(K,Q)) if Q is not None else None
    # Tight prediction: q+1−(D+beta)/a, avoiding duplicate a in interval arithmetic.
    fitratio=ratio(add(G,W),K)
    s=sub([int(q)+1]*2,fitratio)
    if g['declared']['kmin']>0:
        return out|{'status':'FINITE_CUTOFF_REFUSE','diagnostic_slope':s,'prediction':None,'reference':None,'R_obs':obs}
    if fitratio[1]>12 or g['declared']['c_range'][0]<.8:
        return out|{'status':'NO_ASYMPTOTIC_TAIL_BOUND','prediction':None,'reference':None,'R_obs':obs}
    return out|{'status':'PASS_DECLARED_SUPPORT','prediction':s,'reference':R,'R_obs':obs}
def analyze(evidence):
    rows=evidence['groups'];ds=[]
    for g in rows:
        for q in g['Q']:
            p=measurement(g,q)
            ds.append({'id':g['id'],'q':int(q),'split':g['split'],'a_label':g['a_label'],'measurement':p,'truth':g['truth']})
    # Fit only independently measured G/K/Q slopes on disjoint DEV; q=1 primary.
    fit={}
    for q in (0,1,2):
        train=[d for d in ds if d['split']=='DEV' and d['q']==q]
        def coef(rr,conditional):
            x=[];y=[]
            for r in rr:
                d=r['measurement'];a=mid(d['a']);D=mid(d['D']);s=mid(d['response_slope'])
                x.append(1. if conditional else 1/a);y.append(s+D/a)
            x=np.asarray(x);return float(x@np.asarray(y)/(x@x))
        fit[str(q)]={'pooled_R':coef(train,False),'ratio_R_a':coef(train,True),'per_a':{a:coef([r for r in train if r['a_label']==a],False) for a in ('1.0','2.0','3.0')},'n_dev':len(train)}
    scores={}
    for d in ds:
        p=d['measurement'];t=d['truth'];q=d['q'];sp=d['split'];key=f'{sp}|q{q}'
        if p['prediction'] is not None:
            D=mid(p['D']);a=mid(p['a']);beta=mid(p['beta']);f=fit[str(q)]
            pred={'conditional':q+1-(D+beta)/a,'R2':(2-D)/a,'R4':(4-D)/a,'R6':(6-D)/a,'free_pooled':(f['pooled_R']-D)/a,'DEV_ratio':f['ratio_R_a']-D/a}
            if d['a_label'] in f['per_a']:pred['free_per_a']=(f['per_a'][d['a_label']]-D)/a
        else:pred={}
        tr=t['q_slope'][str(q)];sg=sign(p['prediction']);compatible=not disjoint(p['prediction'],p['response_slope'])
        d['predictions']=pred;d['certificate']=sg;d['consistent_with_response']=compatible;d['qualified_certificate']=sg if compatible else None
        d['coverage']={'D':contains(p['D'],t['D']),'a':contains(p['a'],t['a']),'beta':contains(p['beta'],t['beta']),
                       'response_slope':contains(p['response_slope'],tr),'pred_slope':contains(p['prediction'],tr),
                       'reference':contains(p['reference'],(q+1)*t['a']-t['beta'])}
    def summary(rr):
        n=len(rr);o={'n':n,'status':{},'coverage':{},'model':{}}
        for s in sorted({r['measurement']['status'] for r in rr}):o['status'][s]=sum(r['measurement']['status']==s for r in rr)
        for k in rr[0]['coverage']:o['coverage'][k]=sum(r['coverage'][k] for r in rr)
        for cert in ('certificate','qualified_certificate'):
            a=[r for r in rr if r[cert] is not None];o[cert]={'n':len(a),'errors':sum(r[cert]!=np.sign(r['truth']['q_slope'][str(r['q'])]) for r in a)}
        o['compatible']=sum(r['consistent_with_response'] for r in rr)
        for model in sorted({m for r in rr for m in r['predictions']}):
            a=[r for r in rr if model in r['predictions']];err=[abs(r['predictions'][model]-r['truth']['q_slope'][str(r['q'])]) for r in a];b=[r for r in a if abs(r['truth']['q_slope'][str(r['q'])])>.05];o['model'][model]={'n':len(a),'MAE':float(np.mean(err)),'sign_n':len(b),'sign_errors':sum(np.sign(r['predictions'][model])!=np.sign(r['truth']['q_slope'][str(r['q'])]) for r in b)}
        return o
    for sp in sorted({d['split'] for d in ds}):
        for q in sorted({d['q'] for d in ds if d['split']==sp}):
            rr=[d for d in ds if d['split']==sp and d['q']==q];scores[f'{sp}|q{q}']=summary(rr)
    test=[scores[f'{sp}|q1'] for sp in ('HELD','TRANSFER')]
    g1=all(all(s['coverage'][k]==s['n'] for k in ('D','a','response_slope','pred_slope','reference')) and s['certificate']['errors']==0 for s in test)
    g2=all(all(s['model']['conditional']['MAE']<s['model'][m]['MAE'] for m in ('R2','R4','R6','free_pooled')) for s in test)
    z=scores['FORCING_DECLARED|q1'];g3=all(z['coverage'][k]==z['n'] for k in ('D','a','beta','pred_slope','reference','response_slope')) and z['certificate']['errors']==0
    return {'fits':fit,'scores':scores,'decisions':ds,'gates':{'G1':g1,'G2':g2,'G3':g3,'G4':'DOCUMENTED_NOT_CONFIRMATORY'},'gamma_tail_bound':float(gammaincc(12,.8*128)),'scope':'MODEL_CONDITIONAL_NOT_PHYSICAL'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args();j=json.loads(Path(a.evidence).read_text());r=analyze(j);r['source_sha']=sha(a.evidence);Path(a.output).write_text(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda o:o.item() if isinstance(o,np.generic) else (_ for _ in ()).throw(TypeError(type(o))))+'\n');print(r['gates'])
if __name__=='__main__':main()
