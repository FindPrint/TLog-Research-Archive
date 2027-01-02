"""S133-C discrete return boxes, rational quantized intervals, declared cost/STOP."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math
from functools import lru_cache
from pathlib import Path
import numpy as np
SEED=13297381
CORE_SHA='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
PROTO_SHA='f408971e6743c80a86ed2ca57a8b175dac1cc2a3aed354015ecc75e5fabb5401'
SCALE=10**6
STATES=list(itertools.product((1,1.5,2,2.5,3),(0,1/256),(-.5,0,.5)));N=len(STATES);OTHER=N
ACTIONS=('R0','R1','R2','L1','F1','C1','I1','G')
COST={x:300 if x=='F1' else 180 for x in ACTIONS};READ={x:16 if x=='F1' else 8 for x in ACTIONS}
CONTEXTS=('nominal','wide','outer','missing');STRESS=('hidden_gain','hidden_cadence','outside','incomplete')
POLICIES=('FIX_CAL','FIX_RED','FIX_Q','FIX_CUT','GREEDY','MC4','MC8','MC8_FORM','RANDOM','OBS_R1')
QUESTIONS=('p','form','gain','phase','joint')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def labels(s):
 p,l,g=s;form='CUTOFF' if l else 'MARGINAL' if p==2 else 'POWER';phase='CUTOFF' if l else str(int(2>p)-int(2<p))
 return str(float(p)),form,str(float(g)),phase,f'{float(p)}|{form}|{float(g)}|{phase}'
LAB=[labels(s) for s in STATES]+[('UNKNOWN',)*5]
PROJS=[np.array([[v[j]==x for v in LAB] for x in sorted({v[j] for v in LAB})],bool) for j in range(5)]
PROJ=np.concatenate(PROJS)
def nlabels(x,prio):return np.sum(np.any(x[...,None,:]&(PROJ if prio is None else PROJS[prio]),axis=-1),axis=-1)
def spec(x):
 q=0 if x=='R0' else 2 if x=='R2' else 1;T=128 if x in ('L1','F1','I1') else 16
 n=8 if x=='F1' else 4;u=np.array([.1,.3,.7,.9]) if x=='I1' else (np.arange(n)+.5)/n
 return q,T,n,u
def ratio(s,x,u=None,v=None):
 p,l,g=s
 if x=='G':return g
 q,T,n,grid=spec(x);u=grid if u is None else u;v=grid if v is None else v
 t1=T*(1+u);t2=2*T*(1+v)
 a=np.mean(t1**(q-p)*np.exp(-l*t1))*T;b=np.mean(t2**(q-p)*np.exp(-l*t2))*2*T
 return float(math.log2(b/a)+g)
@lru_cache(None)
def central(i,x):return int(round(ratio(STATES[i],x)*SCALE))
def h(cx):return .035 if cx=='wide' else .005
@lru_cache(None)
def delta(cx,x):
 if x=='G':return 8002
 q,T,n,_=spec(x);v=h(cx)/n;p=max(abs(q-1),abs(q-3))
 d=2*p*(-math.log1p(-v))/math.log(2)+(1/256)*3*T*v/math.log(2)+.008
 return int(math.ceil(d*SCALE))+2
@lru_cache(None)
def pred(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='G' and STATES[i][2]==.5):return None,None
 o=cx=='outer' and x in ('L1','F1','I1') and STATES[i][1]>0;r=200001 if o else 75001;c=central(i,x)
 return ('outer' if o else 'exact'),(c-r,c+r)
def mask(cx,x,z):
 e=delta(cx,x);lo,hi=z-e,z+e;U=[];L=[];K=[]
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
 s=STATES[i];truth=(s[0],1/512,s[2]) if cx=='outside' and s[1]>0 else s
 rng=np.random.default_rng(np.random.SeedSequence([SEED,1,sp,rep,i]));o={}
 for x in ACTIONS:
  η=float(rng.uniform(-.02,.02));noise=float(rng.uniform(-.008,.008));base=ratio(truth,x)
  if x=='G':
   u=v=[];real=base;reads=[float(truth[2])]*8 # ideal independent gain standard, bounded reading ratio noise separately
  else:
   q,T,n,grid=spec(x);j=h(cx)/n;u=grid+rng.uniform(-j,j,n);v=grid+rng.uniform(-j,j,n)
   if cx=='hidden_cadence' and x in ('L1','F1','I1'):v+=.15
   real=ratio(truth,x,u,v)
   p,l,g=truth;ts=np.r_[T*(1+u),2*T*(1+v)]
   reads=(ts**(q-p)*np.exp(-l*ts)).tolist()
  if cx=='hidden_gain' and x!='G':real+=.35
  z=int(round((real+η+noise)*SCALE))
  o[x]={'nominal':base,'actual':real,'eta':η,'noise':noise,'z':z,'delta':delta(cx,x),'u':list(u),'v':list(v),'readings':reads}
 return truth,o
def initial(cx):return np.array([i!=OTHER if cx!='incomplete' else i==OTHER or STATES[i][2]!=.5 for i in range(N+1)],bool)
def score(pre,x,ids,K,prio):
 scope=np.zeros(N+1,bool);scope[ids]=True;ends,W=pre[x];mat=W[np.array([3*i+j for i in ids for j in range(3)])]
 worst=int(max(nlabels(ends&scope,prio)));avg=float(np.mean(nlabels(mat[:,0,:]&scope,prio)));loss=float(np.mean(~np.any(mat[:,2,:]&K&scope,axis=1)))
 return [(2*int(nlabels(scope,prio))-worst-avg-2*loss)/COST[x],worst,avg,loss]
def plan(pre,ms,cx,sp,rep,truth,P):
 U=initial(cx);L=U.copy();L[OTHER]=False;K=L.copy();acq=pl=reads=0;trace=[];path=[];stop='limit'
 uniform=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((4,8))
 fixed={'FIX_CAL':('R1','L1','G'),'FIX_RED':('R1','L1','C1'),'FIX_Q':('R0','R1','R2'),'FIX_CUT':('R1','L1','I1'),'OBS_R1':('R1',)}
 for t in range(4):
  av=[x for x in ACTIONS if x not in path and acq+pl+COST[x]<=900 and reads+READ[x]<=32]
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
   if acq+pl+debit>900:stop='planning_budget';break
   av=[x for x in av if acq+pl+debit+COST[x]<=900]
   if not av:pl+=debit;trace.append({'action':'STOP','debit':debit,'scores':None,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist()});stop='no_acquisition_after_planning';break
   prio=1 if P=='MC8_FORM' else None;scores={x:score(pre,x,ids,K,prio) for x in av}
   x=min(av,key=lambda y:(-scores[y][0],COST[y],y))
   if scores[x][0]<=0:pl+=debit;trace.append({'action':'STOP','debit':debit,'scores':scores,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist()});stop='nonpositive';break
  path.append(x);acq+=COST[x];pl+=debit;reads+=READ[x];u,l,k=ms[x];U&=u;L&=l;K&=k
  trace.append({'action':x,'debit':debit,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist(),'scores':scores})
 pp=[sorted({LAB[i][j] for i in np.flatnonzero(U)}) for j in range(5)]
 ans=[v[0] if len(v)==1 and K.any() and L.any() and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in pp]
 return {'policy':P,'path':path,'trace':trace,'stop':stop,'acq':acq,'planning':pl,'total':acq+pl,'readings':reads,'labels':pp,'ans':ans,'correct':[x==y for x,y in zip(ans,labels(truth))],'false':[x is not None and x!=y for x,y in zip(ans,labels(truth))],'truth_retained':truth in STATES and bool(U[STATES.index(truth)])}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA
 pre={cx:prep(cx) for cx in CONTEXTS+STRESS};gs=[];cal=[]
 for sp,n in enumerate((8,16,32,16)):
  for rep in range(n):
   cx=CONTEXTS[rep%4] if sp<3 else STRESS[rep//4];worlds=[]
   for i in range(N):
    truth,o=obs(sp,rep,cx,i);ms={x:mask(cx,x,v['z']) for x,v in o.items()}
    pol=[] if sp<2 else [plan(pre[cx],ms,cx,sp,rep,truth,P) for P in POLICIES]
    worlds.append({'i':i,'truth':truth,'observations':o,'policies':pol})
   c=max(abs(v['z']-central(w['i'],x))/v['delta'] for w in worlds for x,v in w['observations'].items())
   gs.append({'split':sp,'rep':rep,'context':cx,'worlds':worlds,'cal_score':c})
   if sp==1:cal.append(c)
 rank=math.ceil(17*.9);width=sorted(cal)[rank-1]
 for g in gs:g['cal_covered']=g['cal_score']<=width
 dump(a.output,{'protocol_sha':PROTO_SHA,'core_sha':CORE_SHA,'calibration':{'rank':rank,'alpha':.1,'width':width,'scores':cal},'groups':gs})
if __name__=='__main__':main()
