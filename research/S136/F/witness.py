from pathlib import Path
import sys,json,hashlib,importlib.util,math
from decimal import Decimal, localcontext
import numpy as np
P=Path(sys.argv[1]);assert hashlib.sha256(P.read_bytes()).hexdigest()=='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
spec=importlib.util.spec_from_file_location('tlog136f',P);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
UNIT=2**16; rows=[]; checks=0; dec_checks=0

def rad_sq(X):
    s=np.sum((X[:,None,:]-X[None,:,:])**2,axis=2);np.fill_diagonal(s,np.iinfo(np.int64).max)
    si=np.argsort(s,axis=1,kind='stable')[:,:2];v=np.take_along_axis(s,si,axis=1);return v,si

def bounds(Q,step,D):
    sq,idx=rad_sq(Q); rr=np.sqrt(sq.astype(float))/UNIT
    margin=math.sqrt(D)*step/UNIT
    pad=128*np.spacing(np.maximum(rr+margin,np.finfo(float).tiny))
    return sq,idx,rr,np.maximum(0,rr-margin-pad),rr+margin+pad

def audit_true(T,L,U,ix):
    true_sq,true_ix=rad_sq(T);rt=np.sqrt(true_sq.astype(float))/UNIT
    cover=((L<=rt)&(rt<=U)).all(axis=1)
    strict=L[:,1]>U[:,0]; true_strict=true_sq[:,1]>true_sq[:,0]
    ratio_ok=L[:,0]>0;t_valid=true_sq[:,0]>0
    a=np.full(len(L),np.nan); b=a.copy();c=a.copy()
    a[ratio_ok]=np.maximum(1,L[ratio_ok,1]/U[ratio_ok,0]);b[ratio_ok]=U[ratio_ok,1]/L[ratio_ok,0]
    c[t_valid]=rt[t_valid,1]/rt[t_valid,0];joint=ratio_ok&t_valid
    covratio=(a<=c)&(c<=b)
    return {'radii_cover':int(cover.sum()),'strict_certified':int(strict.sum()),'strict_false':int((strict&~true_strict).sum()),'id_false':int((strict&(ix[:,0]!=true_ix[:,0])).sum()),'true_exact_ties':int((~true_strict).sum()),'ratio_eligible':int(ratio_ok.sum()),'ratio_false_undefined':int((ratio_ok&~t_valid).sum()),'ratio_cover':int((covratio&joint).sum()),'ratio_joint':int(joint.sum()),'mean_ratio_width':float(np.mean((b-a)[ratio_ok])) if ratio_ok.any() else None}

seed=136700
for D in (1,2,4,8):
 for rep in range(8):
    rng=np.random.default_rng(seed);X=rng.integers(0,UNIT+1,size=(96,D),dtype=np.int64)
    # hidden independent offsets in the underlying true coordinates at each declared resolution, fixed across n prefixes
    hidden=rng.integers(-3,4,size=(96,D),dtype=np.int64)
    for n in (48,96):
      T=X[:n]
      for p in (3,6,9,12,16):
        step=2**(16-p);Q=(np.rint(T/step).astype(np.int64)*step)
        sq,ix,rr,L,U=bounds(Q,step,D);N=audit_true(T,L,U,ix);H=audit_true(T+hidden[:n]*step,L,U,ix)
        assert N['radii_cover']==n and N['strict_false']==0 and N['id_false']==0 and N['ratio_false_undefined']==0 and N['ratio_cover']==N['ratio_joint'],(seed,n,p,N);checks+=5
        # Decimal high-precision reference to represented integer first/second distances, interval endpoint inclusion.
        with localcontext() as ctx:
          ctx.prec=80; e=Decimal(D).sqrt()*Decimal(step)/Decimal(UNIT)
          for j in (0,n//2,n-1):
            for k in (0,1):
              r=Decimal(int(sq[j,k])).sqrt()/Decimal(UNIT);lo=max(Decimal(0),r-e);hi=r+e
              assert Decimal(float(L[j,k]))<=lo and Decimal(float(U[j,k]))>=hi;dec_checks+=2
        exact_ties=int((sq[:,0]==sq[:,1]).sum());native=m.two_nn_points_detail(Q.astype(float)/UNIT)
        rows.append({'world':seed,'D_ambient':D,'n':n,'precision_bits':p,'reported_exact_grid_ties':exact_ties,'nominal':N,'hidden':H,'native':{key:native[key] for key in ('value','raw_regression','status','valid_ratios','tied_positive_radii','zero_or_unresolved_first_radius')}})
        if p==3:
          repeat=m.two_nn_points_detail(Q.astype(float)/UNIT);assert repeat==native;checks+=1
      seed+=0
    seed+=1
summary={}
for n in (48,96):
 for p in (3,6,9,12,16):
  rr=[r for r in rows if r['n']==n and r['precision_bits']==p];result={'worlds':len(rr),'rows':sum(r['n'] for r in rr),'native_available':sum(r['native']['value'] is not None for r in rr),'grid_exact_ties':sum(r['reported_exact_grid_ties'] for r in rr)}
  for k in ('nominal','hidden'):
   result[k]={key:sum(r[k][key] for r in rr) for key in ('radii_cover','strict_certified','strict_false','id_false','true_exact_ties','ratio_eligible','ratio_false_undefined','ratio_cover','ratio_joint')}
  summary[f'{n}|{p}']=result
out={'checks':checks,'decimal_checks':dec_checks,'summary':summary,'rows':rows,'scope':'conditional neighbor support and ratio bounds only; no new estimator or physical dimension proof'}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n');print(json.dumps({'checks':checks,'decimal_checks':dec_checks,'summary':summary},indent=2))
