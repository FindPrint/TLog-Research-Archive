"""S134-C heterogeneous reference vector, joint sets, STOP, synthetic intervention."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
from scipy.stats import norm
SEED=13403821
CORE_SHA='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
PROTO_SHA='3e239b9fd95c85e7bf4b3843e1bb7891c04bd9878901531b18407d07980c3bc4'
SCALE=10**6
AB=((1,0),(2,0),(3,0),(3.5,.5),(2.5,.5),(3,1))
STATES=[(a,b,m,off,g) for (a,b),m,off,g in itertools.product(AB,('LIN','NONLIN'),(0,.5),(0,.5))]
N=len(STATES);OTHER=N;ACTIONS=('D','X','A','B','Q0','Q1','Q2','G','H');COST=dict(zip(ACTIONS,(260,120,180,180,180,180,180,180,260)))
CONTEXTS=('nominal','wide','outer','missing');STRESS=('hidden_gain','hidden_reference','hidden_correlation','incomplete')
POLICIES=('FIX_AXB','FIX_Q','FIX_CAUSAL','FIX_OBS','GREEDY','MC4','MC8','MC8_REF','MC8_CAUSAL','MC8_NONCAUSAL','RANDOM')
QUESTIONS=('R0','R1','R2','Rvec','D','M','phase','joint')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
@lru_cache(None)
def vals(s):
 a,b,m,off,g=s;a,b,o,g=map(lambda x:F(str(x)),(a,b,off,g))
 R=tuple((q+1)*a-b for q in range(3));D=R[1]+a*o;X=D-a*g;Q=tuple((r-D)/a+g for r in R)
 phases=tuple(int(r>D)-int(r<D) for r in R)
 return R,D,X,Q,phases,a,b,g,m
def labels(s):
 R,D,X,Q,P,a,b,g,m=vals(s);rv=','.join(map(str,R));pv=','.join(map(str,P))
 return tuple(map(str,R))+(rv,str(D),m,pv,f'{rv}|{D}|{m}|{pv}')
LAB=[labels(s) for s in STATES]+[('UNKNOWN',)*8]
PROJS=[np.array([[v[j]==x for v in LAB] for x in sorted({v[j] for v in LAB})],bool) for j in range(8)];PROJ=np.concatenate(PROJS)
def nlabels(x,p):return np.sum(np.any(x[...,None,:]&(PROJ if p is None else PROJS[p]),axis=-1),axis=-1)
def center(s,x):
 R,D,X,Q,P,a,b,g,m=vals(s)
 return dict(D=D,X=X,A=a,B=b,Q0=Q[0],Q1=Q[1],Q2=Q[2],G=g,H=F(-1,2) if m=='NONLIN' else F(0))[x]
def central(i,x):return round(center(STATES[i],x)*SCALE)
def delta(cx,x):return 90001 if cx=='wide' and x in ('D','H') else 15001
@lru_cache(None)
def pred(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='G' and STATES[i][-1]==.5):return None,None
 o=cx=='outer' and x in ('Q0','Q1','Q2') and STATES[i][0]>=3
 r=180001 if o else 60001;c=central(i,x);return ('outer' if o else 'exact'),(c-r,c+r)
def mask(cx,x,z):
 e=delta(cx,x);lo=z-e;hi=z+e;U=[];L=[];K=[]
 for i in range(N+1):
  typ,b=pred(cx,i,x)
  if b is None:U.append(True);L.append(False);K.append(False);continue
  u=b[0]<=hi and lo<=b[1];l=u and typ=='exact';k=l and b[0]<=lo and hi<=b[1]
  U.append(u);L.append(l);K.append(k)
 return np.array((U,L,K),bool)
def prep(cx):
 out={}
 for x in ACTIONS:
  e=delta(cx,x);ends=set();zs=[];valid=[]
  for i in range(N+1):
   _,b=pred(cx,i,x)
   if b is None:zs.extend([0]*3);valid.extend([False]*3)
   else:
    ends.update([b[0]-e,b[1]+e]);mid=(b[0]+b[1])//2;off=(b[1]-b[0])//4
    zs.extend([mid-off,mid,mid+off]);valid.extend([True]*3)
  W=np.array([mask(cx,x,z) for z in zs]);W[~np.array(valid),1:]=False
  out[x]=(np.array([mask(cx,x,z)[0] for z in sorted(ends or {0})]),W)
 return out
def obs(sp,rep,cx,i):
 s=STATES[i];rng=np.random.default_rng(np.random.SeedSequence([SEED,1,sp,rep,i]));o={}
 for x in ACTIONS:
  mu=float(center(s,x))
  if cx=='hidden_gain' and x.startswith('Q'):mu+=.5
  if cx=='hidden_reference' and x=='Q1':mu+=.5
  if cx=='hidden_correlation' and x.startswith('Q'):mu+=.12
  eta=float(rng.uniform(-.04,.04));e=(delta(cx,x)-1)/SCALE;reads=mu+eta+rng.uniform(-e/2,e/2,4)
  o[x]={'mu':mu,'eta':eta,'reads':reads.tolist(),'z':round(float(np.mean(reads))*SCALE),'delta':delta(cx,x)}
 return o
def initial(cx):return np.array([i!=OTHER if cx!='incomplete' else i==OTHER or not(STATES[i][2]=='NONLIN' and STATES[i][-1]==.5) for i in range(N+1)],bool)
def score(pre,x,ids,K,p):
 scope=np.zeros(N+1,bool);scope[ids]=True;ends,W=pre[x];mat=W[np.array([3*i+j for i in ids for j in range(3)])]
 worst=int(max(nlabels(ends&scope,p)));avg=float(np.mean(nlabels(mat[:,0,:]&scope,p)));loss=float(np.mean(~np.any(mat[:,2,:]&K&scope,axis=1)))
 return [(2*int(nlabels(scope,p))-worst-avg-2*loss)/COST[x],worst,avg,loss]
def plan(pre,ms,cx,sp,rep,s,P):
 U=initial(cx);L=U.copy();L[OTHER]=False;K=L.copy();acq=pl=0;trace=[];path=[];stop='limit'
 uniform=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((4,8))
 fixed={'FIX_AXB':('X','A','B','G'),'FIX_Q':('Q0','Q1','Q2','G'),'FIX_CAUSAL':('X','A','G','H'),'FIX_OBS':('X','Q0','Q1','Q2')}
 for t in range(4):
  av=[x for x in ACTIONS if x not in path and acq+pl+COST[x]<=1100 and not (P=='MC8_NONCAUSAL' and x=='H')]
  if not av:stop='budget';break
  scores=None;debit=0
  if P in fixed:
   if t>=len(fixed[P]):stop='fixed';break
   x=fixed[P][t]
   if x not in av:stop='budget';break
  elif P=='RANDOM':x=av[int(uniform[t,0]*len(av))]
  else:
   ids=np.flatnonzero(U)
   if not len(ids):stop='empty';break
   if P.startswith('MC'):
    n=4 if P=='MC4' else 8;ids=ids[np.minimum((uniform[t,:n]*len(ids)).astype(int),len(ids)-1)]
   debit=len(av)*len(ids)
   if acq+pl+debit>1100:stop='planning_budget';break
   av=[x for x in av if acq+pl+debit+COST[x]<=1100]
   if av:
    pri=3 if P=='MC8_REF' else 5 if P in ('MC8_CAUSAL','MC8_NONCAUSAL') else None
    scores={x:score(pre,x,ids,K,pri) for x in av};x=min(av,key=lambda z:(-scores[z][0],COST[z],z))
   else:x=None
   if x is None or scores[x][0]<=0:
    pl+=debit;trace.append({'action':'STOP','debit':debit,'scores':scores,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist()});stop='nonpositive' if x is not None else 'no_acquisition_after_planning';break
  path.append(x);acq+=COST[x];pl+=debit;u,l,k=ms[x];U&=u;L&=l;K&=k
  trace.append({'action':x,'debit':debit,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist(),'scores':scores})
 pp=[sorted({LAB[i][j] for i in np.flatnonzero(U)}) for j in range(8)]
 necessary=[v[0] if len(v)==1 and v[0]!='UNKNOWN' else None for v in pp]
 ans=[v if v is not None and L.any() and K.any() and cx!='incomplete' else None for v in necessary]
 cross=set(','.join(v) for v in itertools.product(*[list(x for x in pp[j] if x!='UNKNOWN') for j in range(3)]));rv=set(x for x in pp[3] if x!='UNKNOWN')
 return {'policy':P,'path':path,'trace':trace,'stop':stop,'acq':acq,'planning':pl,'total':acq+pl,'readings':4*len(path),'labels':pp,'necessary':necessary,'ans':ans,'unsupported_R_products':len(cross-rv),'correct':[x==y for x,y in zip(ans,labels(s))],'false':[x is not None and x!=y for x,y in zip(ans,labels(s))],'truth_retained':bool(U[STATES.index(s)])}
def nulls(sp,rep,cx):
 rng=np.random.default_rng(np.random.SeedSequence([SEED,3,sp,rep]));rho=.8 if cx=='wide' else 0. if cx=='nominal' else .5
 G=rng.normal();H=rng.normal(size=(8,1));e=rng.normal(size=(8,3));shift=1.5 if sp==3 and cx!='incomplete' else 0.
 Z=math.sqrt(.4)*G+math.sqrt(.6)*(math.sqrt(rho)*H+math.sqrt(1-rho)*e)+shift
 return Z.tolist()
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA
 pre={cx:prep(cx) for cx in CONTEXTS+STRESS};gs=[];cal=[]
 for sp,n in enumerate((8,24,32,16)):
  for rep in range(n):
   cx=CONTEXTS[rep%4] if sp<3 else STRESS[rep//4];worlds=[]
   for i,s in enumerate(STATES):
    o=obs(sp,rep,cx,i);ms={x:mask(cx,x,v['z']) for x,v in o.items()}
    pol=[] if sp<2 else [plan(pre[cx],ms,cx,sp,rep,s,P) for P in POLICIES]
    worlds.append({'i':i,'truth':s,'observations':o,'policies':pol})
   z=nulls(sp,rep,cx);ma=float(np.max(np.abs(z)));gs.append({'split':sp,'rep':rep,'context':cx,'worlds':worlds,'null_z':z,'null_max':ma})
   if sp==1:cal.append(ma)
 rank=math.ceil(25*.95);w=sorted(cal)[rank-1]
 dump(a.output,{'protocol_sha':PROTO_SHA,'core_sha':CORE_SHA,'null_calibration':{'alpha':.05,'rank':rank,'width':w,'scores':cal,'bonferroni':float(norm.ppf(1-.05/48)),'pointwise':1.96},'groups':gs})
if __name__=='__main__':main()
