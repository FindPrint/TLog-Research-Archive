"""S106-C: exact-support observation model; no engine modification."""
from __future__ import annotations
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
PROTOCOL=P/'protocol.json'
STRATEGIES=('REPEAT','GEOMETRY_ONLY','CALIBRATION_ONLY','JOINT')
ARMS=('NOMINAL','KNOWN_SHEAR','HIDDEN_SHEAR','HIDDEN_COMPLEMENT_LOSS','HIDDEN_STANDARD_BIAS','HIDDEN_PHYSICAL_SCALE_STRETCH','COARSE_DECLARED','OFF_GRID')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sl(t,y): 
    x=t-np.mean(t);return float(x@(y-np.mean(y))/(x@x))
def err(t,e):
    x=t-np.mean(t);return float(e*np.abs(x).sum()/(x@x))
def quant(x,rng,noise,q):return q*np.round((x+rng.uniform(-noise,noise,np.shape(x)))/q)
def plain(x,q):return q*np.round(x/q)
def geometry(ranges,eps,i):
    """Return compatibility of D with declared per-axis range evidence."""
    for j,r in enumerate(ranges):
        truth=2.0 if j<i else 0.0
        if abs(r-truth)>2.0*eps+1e-12:return False
    return True
def infer(ranges,eps,t,y,z0,z1,er,cal):
    ds=[d for d in range(1,11) if geometry(ranges,eps,d)]
    sy=sl(t,y);be=err(t,er)
    if cal:
        s0,s1=sl(t,z0),sl(t,z1)
        ps=[p for p in (-1,1) if abs(s1-s0-p)<=2*be+1e-12]
        if len(ps)!=1:return dict(ds=ds,ps=ps,slope=None,radius=None,candidates=[],status='POLARITY_UNRESOLVED')
        value=(sy-s0)/ps[0];rad=2*be
    else:
        ps=[1];value=sy;rad=be
    cand=[(d,r) for d in ds for r in (2,4,6) if abs(d-r-value)<=rad+1e-12]
    return dict(ds=ds,ps=ps,slope=value,radius=rad,candidates=cand,status='UNIQUE' if len(cand)==1 else 'AMBIGUOUS' if cand else 'INCOMPATIBLE')
def cloud(d,rng,n=64):
    x=np.zeros((n,10))
    for j in range(d):x[:,j]=rng.permutation(np.linspace(-1,1,n))
    return x
def shear(x):
    y=x.copy();y[:,1:]+=0.4*x[:,[0]]**2;return y
def unshear(x):
    y=x.copy();y[:,1:]-=0.4*x[:,[0]]**2;return y
def rank(x):
    ss=np.linalg.svd(x-x.mean(0),compute_uv=False);return int(np.sum(ss>0.05*np.sqrt(len(x))))
def simulate(d,r,arm,rep,seed,t):
    rng=np.random.default_rng(seed)
    p=int(rng.choice([-1,1]));g=float(rng.uniform(-2,2));a=rng.uniform(-1,1,3)
    x=cloud(d,rng)
    ee,er,noise,q,nr,qr=.02,.02,.01,.02,.01,.02
    if arm=='COARSE_DECLARED':ee,er,noise,q,nr,qr=.6,.7,0.,1.2,0.,1.4
    xmeas=shear(x) if arm in ('KNOWN_SHEAR','HIDDEN_SHEAR') else x.copy()
    if arm=='HIDDEN_COMPLEMENT_LOSS':xmeas[:,3:]=0
    obs=quant(xmeas,rng,noise,q)
    raw_rank=rank(obs)
    if arm=='KNOWN_SHEAR':
        obs=unshear(obs);ee+=0.4*ee*(2+ee)
    robs=rank(obs)
    ranges=np.ptp(obs,axis=0);rp=ranges[:3];rg=ranges
    # Matched acquisition: reserve redundant seven coordinates and two repeated y; no new coordinates.
    red_geom=quant(xmeas[:,[0,1,2,0,1,2,0]],rng,noise,q)
    lphys=(d-r)*t*(1.5 if arm=='HIDDEN_PHYSICAL_SCALE_STRETCH' else 1.)
    y0=quant(a[0]+p*lphys+g*t,rng,nr,qr)
    yr1=quant(a[0]+p*lphys+g*t,rng,nr,qr)
    yr2=quant(a[0]+p*lphys+g*t,rng,nr,qr)
    gs=g+(2.0 if arm=='HIDDEN_STANDARD_BIAS' else 0.)
    z0=quant(a[1]+gs*t,rng,nr,qr);z1=quant(a[2]+(gs+p)*t,rng,nr,qr)
    yy=(y0+yr1+yr2)/3
    # all readings budget identical; redundant geometry does not expand observed support.
    outcomes={
       'REPEAT':infer(rp,ee,t,yy,None,None,er,False),
       'GEOMETRY_ONLY':infer(rg,ee,t,yy,None,None,er,False),
       'CALIBRATION_ONLY':infer(rp,ee,t,y0,z0,z1,er,True),
       'JOINT':infer(rg,ee,t,y0,z0,z1,er,True)
    }
    assert red_geom.shape==(64,7)
    d_naive=len([v for v in rp if v>0.5]);sy=sl(t,yy)
    raw_ref=float(d_naive-sy);near=int(min((2,4,6),key=lambda r0:(abs(r0-raw_ref),r0)))
    known_d_naive=float(d-sl(t,yy))
    return dict(arm=arm,d=d,r=r,rep=rep,seed=seed,p=p,g=g,ranges=ranges.tolist(),geom_bound=ee,response_bound=er,
        y0=y0.tolist(),yr1=yr1.tolist(),yr2=yr2.tolist(),z0=z0.tolist(),z1=z1.tolist(),raw_affine_rank=raw_rank,recovered_affine_rank=robs,
        naive_ref=near,naive_ref_continuous=raw_ref,naive_with_oracle_D=known_d_naive,outcomes=outcomes,budget=[196,456,652])
def summarise(rows):
    out={}
    for arm in ARMS:
        ar=[v for v in rows if v['arm']==arm];ss={}
        for st in STRATEGIES:
            n=len(ar);ret=unique=wrong=amb=refused=pol=0;sz=0
            for v in ar:
                o=v['outcomes'][st];cs=[tuple(k) for k in o['candidates']];truth=(v['d'],v['r'])
                ret+=truth in cs;unique+=cs==[truth];wrong+=len(cs)==1 and cs[0]!=truth
                amb+=len(cs)>1;refused+=len(cs)==0;pol+=o['status']=='POLARITY_UNRESOLVED';sz+=len(cs)
            ss[st]=dict(n=n,true_retained=ret,unique_true=unique,unique_wrong=wrong,ambiguous=amb,refused=refused,polarity_unresolved=pol,mean_candidate_pairs=sz/n)
        out[arm]=dict(strategies=ss,n=len(ar),raw_rank_wrong=sum(v['raw_affine_rank']!=v['d'] for v in ar),
            recovered_rank_wrong=sum(v['recovered_affine_rank']!=v['d'] for v in ar),
            naive_ref_correct=sum(v['naive_ref']==v['r'] for v in ar),naive_ref4=sum(v['naive_ref']==4 for v in ar),
            naive_ref4_wrong=sum(v['naive_ref']==4 and v['r']!=4 for v in ar),
            oracle_D_naive_ref4_near=sum(abs(v['naive_with_oracle_D']-4)<=.1 for v in ar))
    return out
def witnesses():
    t=np.array([.2,.6,1.4,2.3]);rng=np.random.default_rng(105)
    x=cloud(6,rng);x4=x.copy();x4[:,4:]=0
    yA=(4-2)*t;yB=(6-4)*t
    # Same primary projection and same observed response, even knowing g,p.
    alias1=bool(np.array_equal(x4[:,:3],x[:,:3]) and np.array_equal(yA,yB))
    # Same D and primary projection, distinct physical R masked by instrument g.
    # combine slopes algebraically to ensure bit-equivalent evaluation.
    yC=(6-2-2)*t;yD=(6-4+0)*t
    alias2=bool(np.array_equal(yC,yD))
    # Use exact response data and independent standards for the two aliases.
    s=[]
    for xx,dd,rr,gg in [(x4,4,2,0),(x,6,4,0),(x,6,2,-2),(x,6,4,0)]:
        yy=(dd-rr+gg)*t
        s.append(infer(np.ptp(xx,axis=0),0.,t,yy,gg*t,(gg+1)*t,0.,True)['candidates'])
    z=np.linspace(-1,1,64);xc=np.zeros((64,10));xc[:,0]=z
    return dict(primary_equal_D_R=alias1,primary_equal_R_gain=alias2,joint_candidates=s,apparent_R4_if_D6=6-sl(t,yC),
      shear_raw_rank=rank(shear(xc)),inverse_rank=rank(unshear(shear(xc))))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results.json');args=ap.parse_args()
    cfg=json.loads(PROTOCOL.read_text());t=np.array(cfg['held_scales_t'],float)
    rows=[];seq=np.random.SeedSequence(cfg['seed'])
    specs=[(arm,d,r,rep) for arm in ARMS for d in range(1,11) for r in ((3,5) if arm=='OFF_GRID' else (2,4,6)) for rep in range(cfg['replicates_per_D_R'])]
    for (arm,d,r,rep),seed in zip(specs,seq.spawn(len(specs))):
        rows.append(simulate(d,r,arm,rep,int(seed.generate_state(1,dtype=np.uint64)[0]),t))
    su=summarise(rows);w=witnesses();nom=su['NOMINAL']['strategies'];j=nom['JOINT'];kn=su['KNOWN_SHEAR']['strategies']['JOINT'];co=su['COARSE_DECLARED']['strategies']['JOINT'];off=su['OFF_GRID']['strategies']['JOINT']
    gates=dict(G1=w['primary_equal_D_R'] and w['primary_equal_R_gain'] and [tuple(x[0]) for x in w['joint_candidates']]==[(4,2),(6,4),(6,2),(6,4)],
      G2=j['true_retained']==j['n'] and j['unique_true']>=.95*j['n'] and j['unique_wrong']==0,
      G3=all(j['unique_true']/j['n']-nom[k]['unique_true']/j['n']>=.1 for k in ('CALIBRATION_ONLY','GEOMETRY_ONLY')),
      G4=kn['true_retained']>=.95*kn['n'] and kn['unique_wrong']==0 and su['KNOWN_SHEAR']['raw_rank_wrong']>0,
      G5=co['true_retained']==co['n'] and co['unique_wrong']==0 and co['ambiguous']>0,
      G6=off['unique_wrong']==0 and off['refused']>=.95*off['n'],
      G7=all(su[k]['strategies']['JOINT']['unique_wrong']==0 for k in ARMS if k.startswith('HIDDEN_')))
    result=dict(protocol_sha256=digest(PROTOCOL),source_sha256=digest(Path(__file__)),scales_t=t.tolist(),n_worlds=len(rows),n_scalar_readings_per_strategy=len(rows)*652,
        exact_witnesses=w,summary=su,gates=gates,rows=rows)
    Path(args.output).write_text(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps(dict(n_worlds=len(rows),gates=gates,summary=su,exact_witnesses=w),indent=2))
if __name__=='__main__': main()
