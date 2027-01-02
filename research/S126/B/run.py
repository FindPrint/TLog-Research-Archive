"""Synthetic measured signatures with conditional catalogue and MC diagnostics."""
import argparse,math,json
from pathlib import Path
from collections import Counter
import numpy as np
R=np.array([[-1,0,-1,0],[-1,0,1,0],[0,1,-1,0],[0,1,1,0],[1,-1,-1,0],[1,1,1,0]],float)
CL=[['C1','C2'],['C2','C5'],['C3','C4'],['C3','C6'],['C1','C3','C5'],['C4','C5','C6']]
ALIAS=np.array([0,0,1,1,2,3])
ROW=np.repeat(np.arange(6),[32,1,8,1,1,1]);ROW2=np.repeat(np.arange(6),[1,32,1,8,1,1])
STRESS=['nominal','prevalence','bias','ood','missing']
ACTIONS=['none','fixed','simple','mc16']
def measured(rng,label,stress):
    pos=R[label].copy() if label<6 else np.array([2.8,2.9,.0,0.])
    if stress=='bias':pos[:2]+=1
    # Three independent instrument reads, declared bound is a separate resolution.
    y=pos+rng.normal(0,.23,size=(3,4)).mean(0)+rng.normal(0,.085,4)
    return y
def weighted(mask,w):
    z=mask*w
    return z/z.sum() if z.sum()>0 else np.ones(6)/6
def wilson(n,k):
    if not n:return [None,None]
    z=1.959963984540054;p=k/n;den=1+z*z/n;mid=(p+z*z/2/n)/den;rad=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/den
    return [mid-rad,mid+rad]
def brier(p,y):return float(np.sum((p-np.eye(6)[y])**2))
def main(out):
 out.mkdir(parents=True,exist_ok=True);rng=np.random.default_rng(1262027)
 dev=np.array([[measured(rng,m,'nominal') for _ in range(40)] for m in range(6)])
 center=dev.mean(1)
 cal_labels=rng.integers(0,6,size=60);cal=np.array([measured(rng,m,'nominal') for m in cal_labels])
 radius=float(np.sort(np.max(np.abs(cal-center[cal_labels]),axis=1))[math.ceil(61*.95)-1])
 dev_prior=np.bincount(rng.integers(0,6,size=240),minlength=6)+1
 weight={'uniform':np.ones(6),'duplicate0':np.bincount(ROW,minlength=6),'duplicate1':np.bincount(ROW2,minlength=6),'DEV_prevalence':dev_prior,'alias_balance':1/np.bincount(ALIAS)[ALIAS]}
 ledger=[];mcrows=[]
 for stress in STRESS:
  for g in range(160):
    y=6 if stress=='ood' else int(rng.choice(6,p=[.6,.08,.08,.08,.08,.08] if stress=='prevalence' else None))
    x=measured(rng,y,stress)
    # Closed overlap, deterministic qualification of support.
    ok=np.abs(center-x)<=radius+.05
    initial=ok[:,:2].all(1)
    macro=ok[:,2]
    miss=stress=='missing'
    # Same MC16 sample for policy and diagnostic, budgeted independent of x.
    draws={}
    for typ,rr in [('row',ROW),('group',np.arange(6))]:
      st=rr[rng.integers(0,len(rr),size=256)]
      for n in (4,16,64,256):draws[typ,n]=np.bincount(st[:n],minlength=6)
    hits=initial & (draws['row',16]>0)
    # Selection never latent-based. The exact set is retained in all policies.
    for action in ACTIONS:
      acquire=action=='fixed' or (action=='simple' and initial.sum()>1) or (action=='mc16' and hits.sum()>1)
      final=initial & macro if acquire and not miss else initial.copy()
      no=not final.any()
      for typ,w in weight.items():
        pe=weighted(final,w);score=None if y>=6 else brier(pe,y)
        # Scope is declared complete only in the nominal finite toy, never physical.
        ledger.append(dict(stress=stress,g=g,y=y,x=x.tolist(),initial=np.flatnonzero(initial).tolist(),final=np.flatnonzero(final).tolist(),action=action,attempt=bool(acquire),missing=bool(acquire and miss),weight=typ,p=pe.tolist(),brier=score,cover=bool(y<6 and final[y]),out_of_catalog=no,conditional_singleton=bool(final.sum()==1 and acquire and not miss),naive_wrong=bool(y<6 and final.sum()==1 and not final[y]),comparisons=int(2*len(ROW)+(initial.sum() if acquire and not miss else 0)),planning=int(16 if action=='mc16' else 0),null_overlap_count=int(ok[:,3].sum())))
      # MC diagnostic after exact filter, fixed full denominator. Also heuristic normalized score separately.
      for (typ,n),ct in draws.items():
        w=weight['duplicate0' if typ=='row' else 'uniform']
        exact=final*w/w.sum()
        empirical=ct*final/n
        hit=final & (ct>0);p=weighted(final,ct)
        mcrows.append(dict(stress=stress,g=g,action=action,proposal=typ,n=n,y=y,counts=ct.tolist(),exact=exact.tolist(),empirical=empirical.tolist(),survivors=np.flatnonzero(final).tolist(),missed=int(final.sum()-hit.sum()),maxerr=float(abs(exact-empirical).max()),complete=bool(np.array_equal(hit,final)),zero_hit=bool(not hit.any()),naive_false_single=bool(y<6 and hit.sum()==1 and not hit[y]),brier=None if y>=6 else brier(p,y)))
 def cells(rows,keys,fun):
    out={}
    for r in rows:
     k=':'.join(str(r[x]) for x in keys);out.setdefault(k,[]).append(r)
    return {k:fun(v) for k,v in sorted(out.items())}
 def agg(a):
    n=len(a);scores=[x['brier'] for x in a if x['brier'] is not None];k=sum(x['cover'] for x in a)
    return dict(n=n,brier=float(np.mean(scores)) if scores else None,coverage=k/n if scores else None,coverage_wilson95=wilson(n,k) if scores else None,ood=sum(x['out_of_catalog'] for x in a),singleton=sum(x['conditional_singleton'] for x in a),naive_wrong=sum(x['naive_wrong'] for x in a),mean_cost=2+sum(x['attempt'] for x in a)/n,missing=sum(x['missing'] for x in a),mean_comparisons=float(np.mean([x['comparisons'] for x in a])),mean_planning=float(np.mean([x['planning'] for x in a])),null_all_compatible=sum(x['null_overlap_count']==6 for x in a))
 def ma(a):
    s=[x['brier'] for x in a if x['brier'] is not None]
    return dict(n=len(a),maxerr=max(x['maxerr'] for x in a),mean_maxerr=float(np.mean([x['maxerr'] for x in a])),any_miss=sum(x['missed']>0 for x in a),total_missed=sum(x['missed'] for x in a),zero_hit=sum(x['zero_hit'] for x in a),naive_false_single=sum(x['naive_false_single'] for x in a),brier=float(np.mean(s)) if s else None)
 summary=cells(ledger,['stress','action','weight'],agg);mc=cells(mcrows,['stress','action','proposal','n'],ma)
 f=summary['nominal:fixed:uniform'];a=summary['nominal:none:uniform'];s=summary['nominal:simple:uniform'];m=summary['nominal:mc16:uniform']
 gates={'G1':f['coverage']>=.93,'G2':f['brier']<=.95*a['brier'] and f['coverage']>=a['coverage']-.02,'G3':m['mean_cost']<s['mean_cost'] and m['brier']<=s['brier']+.01 and m['coverage']>=s['coverage']-.02,'G4':mc['nominal:none:group:64']['any_miss']/160<=.05}
 def dump(name,v): (out/name).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
 dump('results.json',dict(center=center.tolist(),radius=radius,dev_prior=dev_prior.tolist(),weights={k:w.tolist() for k,w in weight.items()},summary=summary,mc=mc,gates=gates,classes=CL,held_groups=800,ledger_rows=len(ledger),mc_rows=len(mcrows),offline_dev_measurements=240*3,offline_cal_measurements=60*3,scope='synthetic row-count heuristics, not posterior'))
 dump('ledger.json',ledger);dump('mc_ledger.json',mcrows)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);main(p.parse_args().out)
