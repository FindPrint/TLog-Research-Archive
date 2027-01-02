"""Independent synthetic group-conformal envelope qualification; no causal inference."""
import argparse,json,math
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import numpy as np
# Known declared generator means (label, view, coordinate)
C=np.array([
[[0,0,0,0],[0,0,0,0],[0,0,0,0]],
[[.65,-.5,.2,.15],[.8,-.6,.3,.2],[1.3,-.8,.35,.3]],
[[.65,-.5,.2,.15],[.8,-.6,.3,.2],[-.95,.8,-.4,-.5]],
[[-.7,.15,.85,-.2],[-.9,.4,1.,-.25],[-1.2,.7,1.1,-.4]],
[[.15,.95,-.55,.35],[.3,1.1,-.7,.45],[.6,1.4,-1.,.65]],
[[2.6,-2.3,2.2,2.],[3,-2.5,2.5,2.3],[3.4,-2.8,2.8,2.6]]
],float)
STRESS=['nominal','regime','hidden_bias','double_margin','missing','ood']
U=np.array([[.12,.08,.10,.09],[.14,.10,.12,.10],[.18,.12,.14,.12]])
REF=np.full((3,4),.035)
def group(rng,i,condition):
    label=5 if condition=='ood' else int(rng.integers(1,5))
    common=rng.normal(0,.11,4);scale=1. if condition!='regime' else 2.7
    if condition=='regime':common=common*scale+np.array([.3,-.25,.15,.1])
    rr=[]
    for lab in [0,label]:
        z=C[lab]+common+scale*rng.normal(0,.10,(3,4))
        ref=z+rng.uniform(-REF,REF)
        x=z+rng.uniform(-U,U)
        if condition=='hidden_bias':x=x+np.array([.85,-.65,.3,.45])
        obs=np.ones((3,4),bool)
        if condition=='missing':
            obs[2,:]=False
            if lab!=0 and rng.random()<.2:obs[:]=False
        u=U*2 if condition=='double_margin' else U.copy()
        rr.append(dict(g=i,condition=condition,label=lab,z=z.tolist(),ref=ref.tolist(),ref_u=REF.tolist(),x=x.tolist(),u=u.tolist(),available=obs.tolist()))
    return rr
def threshold(scores,a):
   k=math.ceil(F(len(scores)+1)*(1-a))
   return k,sorted(scores)[k-1] if k<=len(scores) else None
def intervals(row,center,den,t,views,uoverride=None):
    av=np.array(row['available'])[:views]
    x=np.asarray(row['x'])[:views];u=np.asarray(row['u'] if uoverride is None else uoverride)[:views]
    c=center[:,:views];d=np.abs(c-x)/den[:views];rad=u/den[:views]
    lows=np.maximum(d-rad,0);highs=d+rad
    p=np.all((lows<=t)|~av,axis=(1,2)) if t is not None else np.ones(len(c),bool)
    if av.all():r=np.all(highs<=t,axis=(1,2)) if t is not None else np.ones(len(c),bool)
    else:r=np.zeros(len(c),bool)
    point=np.all((d<=t)|~av,axis=(1,2)) if t is not None else np.ones(len(c),bool)
    return np.flatnonzero(p).tolist(),np.flatnonzero(r).tolist(),np.flatnonzero(point).tolist()
def nearest(row,c,den,v,onlyfirst=False):
    av=np.asarray(row['available'])[:v].copy()
    if onlyfirst:av[:,1:]=False
    if not av.any():return []
    d=np.abs(c[:,:v]-np.asarray(row['x'])[:v])/den[:v]
    ds=np.max(np.where(av,d,-np.inf),axis=(1,2))
    return np.flatnonzero(ds==ds.min()).tolist()
def wilson(n,k):
    z=1.959963984540054;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [c-w,c+w]
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main(out):
 out.mkdir(parents=True,exist_ok=True);rng=np.random.default_rng(1270257)
 dev=[r for i in range(120) for r in group(rng,i,'nominal')]
 ref=np.asarray([r['ref'] for r in dev]);lab=np.asarray([r['label'] for r in dev])
 center=np.stack([np.median(ref[lab==m],axis=0) for m in range(5)])
 den=np.ptp(ref,axis=0);assert np.all(den>32*np.spacing(np.max(np.abs(ref),axis=0)))
 cal=[r for i in range(120,200) for r in group(rng,i,'nominal')]
 score={k:defaultdict(list) for k in ['P','R','X','LINE']}
 for r in cal:
    m=r['label'];base=np.abs(np.array(r['ref'])-center[m])/den
    val={'P':base,'R':base+np.asarray(r['ref_u'])/den,'X':(np.abs(np.asarray(r['x'])-center[m])+np.asarray(r['u']))/den}
    for k,v in val.items():score[k][r['g']].append(float(np.max(v)))
    score['LINE'][r['g']].extend(np.max(val['X'],axis=1).tolist()) # treat views and paired rows as independent: deliberately invalid group denominator
 thresholds={}
 for k,v in score.items():
    scores=[m for g in sorted(v) for m in (v[g] if k=='LINE' else [max(v[g])])]
    for a in [F(1,10),F(1,20)]:
       rank,t=threshold(scores,a);thresholds[k+':'+str(a)]=dict(n=len(scores),rank=rank,value=t,score_sorted=sorted(scores))
 held=[r for j,s in enumerate(STRESS) for i in range(200+200*j,200+200*(j+1)) for r in group(rng,i,s)]
 ledger=[];monotone=0
 for r in held:
    av=np.asarray(r['available']);z=np.asarray(r['z']);x=np.asarray(r['x']);u=np.asarray(r['u']);lab=r['label']
    physbound=bool(np.all((np.abs(x-z)<=u)|~av))
    for key,v in thresholds.items():
      t=v['value']
      for views in [2,3]:
        p,rr,point=intervals(r,center,den,t,views)
        if r['condition']=='double_margin':
           pp,gg,_=intervals(r,center,den,t,views,U.tolist())
           assert set(pp)<=set(p) and set(rr)<=set(gg);monotone+=2
        nearest0=nearest(r,center,den,views);classic=nearest(r,center,den,views,True)
        ledger.append(dict(g=r['g'],condition=r['condition'],label=lab,key=key,views=views,possible=p,robust=rr,point=point,nearest=nearest0,classic=classic,bound_contains_z=physbound,any_observed=bool(av[:views].any()),support_complete=bool(av[:views].all()),possible_true=lab in p,robust_true=lab in rr,point_true=lab in point))
 def agg(rr):
    n=len(rr);gr=defaultdict(list)
    for r in rr:gr[r['g']].append(r)
    def cov(name):
       k=sum(all(x['label'] in x[name] for x in v) for v in gr.values());return k,wilson(len(gr),k)
    pk,pi=cov('possible');rk,ri=cov('robust');mk,mi=cov('point')
    return dict(groups=len(gr),rows=n,possible_group=pk,robust_group=rk,point_group=mk,possible_wilson95=pi,robust_wilson95=ri,point_wilson95=mi,possible_true=sum(r['possible_true'] for r in rr),robust_true=sum(r['robust_true'] for r in rr),empty=sum(not r['possible'] for r in rr),possible_single=sum(len(r['possible'])==1 for r in rr),false_possible_single=sum(len(r['possible'])==1 and not r['possible_true'] for r in rr),robust_single=sum(len(r['possible'])==1 and r['possible']==r['robust'] for r in rr),false_robust_single=sum(len(r['possible'])==1 and r['possible']==r['robust'] and not r['robust_true'] for r in rr),nearest_correct=sum(r['nearest']==[r['label']] for r in rr),classic_correct=sum(r['classic']==[r['label']] for r in rr),mean_possible=float(np.mean([len(r['possible']) for r in rr])),mean_robust=float(np.mean([len(r['robust']) for r in rr])),support_incomplete=sum(not r['support_complete'] for r in rr),nothing_observed=sum(not r['any_observed'] for r in rr),physical_bound_violations=sum(not r['bound_contains_z'] for r in rr),ood_perturb_empty=sum(r['label']==5 and not r['possible'] for r in rr))
 b=defaultdict(list)
 for r in ledger:b[f"{r['condition']}:{r['key']}:{r['views']}"].append(r)
 summary={k:agg(v) for k,v in sorted(b.items())}
 x=summary['nominal:X:1/10:3'];rr=summary['nominal:R:1/10:3'];e=summary['nominal:X:1/10:2']
 gates={'G1':x['robust_group']/200>=.9,'G2':rr['possible_group']/200>=.9,'G3':monotone==200*2*8*2*2,'G4':x['mean_possible']<e['mean_possible'] and x['possible_group']>=e['possible_group']-4,'G5':'NO_PHYSICAL_CERTIFICATION_BY_CONSTRUCTION'}
 dump(out/'results.json',dict(center=center.tolist(),den=den.tolist(),thresholds=thresholds,summary=summary,gates=gates,paired_monotone_assertions=monotone,held_groups=1200,ledger_rows=len(ledger),scope='synthetic compatibility, reference and instrument limits declared'))
 dump(out/'ledger.json',ledger);dump(out/'inputs.json',dict(dev=dev,cal=cal,held=held))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);main(p.parse_args().out)
