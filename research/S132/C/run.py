"""S132-C conditional multi-mechanism catalogue, rational interval planning."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math
from pathlib import Path
from fractions import Fraction as F
import numpy as np
SEED=13287231
CORE_SHA='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
PROTO_SHA='2d1c6609c6112df34894935924fe35a43ff67aa7d840a85b25a1c8e028b623f9'
TRIPLES=((1,0,3),(2,0,1),(1.5,.5,1),(1.5,0,2),(2.5,.5,1),(2,.5,2))
STATES=[(m,*t,d) for m,t,d in itertools.product(('RG','SPEC'),TRIPLES,(3.5,4,4.5))]
N=len(STATES);OTHER=N;ACTIONS=('D','A','B','Q','S','H','O');COST=dict(zip(ACTIONS,(180,180,180,100,180,260,100)))
CONTEXTS=('nominal','wide','outer','missing');STRESS=('hidden_H','hidden_B','outside','incomplete')
POLICIES=('FIX_DASH','FIX_DABQ','FIX_DSH','OBS','RANDOM','GREEDY','MC4','MC8','MC8_REF','MC8_MECH')
QUESTIONS=('reference','mechanism','phase','dimension','joint')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def vals(s):
 m,a,b,q,d=s;a,b,d=map(lambda v:F(str(v)),(a,b,d))
 R=F(4) if m=='RG' else (q+1)*a-b
 phase=(R>d)-(R<d);slope=R-d if m=='RG' else (R-d)/a
 return m,a,b,q,d,R,phase,slope
def labels(s):
 m,a,b,q,d,R,p,_=vals(s);return str(R),m,str(p),str(d),f'{R}|{m}|{p}|{d}'
LAB=[labels(s) for s in STATES]+[('UNKNOWN',)*5]
# vectorized counts by question, unweighted all for joint policy.
PROJS=[np.array([[v[j]==x for v in LAB] for x in sorted({v[j] for v in LAB})],bool) for j in range(5)]
PROJ=np.concatenate(PROJS)
def nlabels(x,priority):return np.sum(np.any(x[...,None,:]&(PROJ if priority is None else PROJS[priority]),axis=-1),axis=-1)
def center(s,x):
 m,a,b,q,d,R,p,S=vals(s)
 return dict(D=d,A=a,B=b,Q=F(q),S=S,H=F(-1,2) if m=='RG' else F(0),O=F(0))[x]
def eps(cx,x):return F('.08' if cx=='wide' and x in ('H','B') else '.015')
def pred(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='H' and STATES[i][0]=='RG'):return None,None
 s=STATES[i];o=cx=='outer' and x=='S' and s[0]=='SPEC' and s[1]>=2;r=F('.12' if o else '.04');c=center(s,x)
 return ('outer' if o else 'exact'),(c-r,c+r)
def mask(cx,x,z):
 z=z if isinstance(z,F) else F(str(z));e=eps(cx,x);lo,hi=z-e,z+e
 U=[];L=[];K=[]
 for i in range(N+1):
  typ,p=pred(cx,i,x)
  if p is None:U.append(True);L.append(False);K.append(False);continue
  u=p[0]<=hi and lo<=p[1];l=u and typ=='exact';k=l and p[0]<=lo and hi<=p[1]
  U.append(u);L.append(l);K.append(k)
 return np.array((U,L,K),bool)
def prep(cx):
 o={}
 for x in ACTIONS:
  e=eps(cx,x);ends=set();zs=[];valid=[]
  for i in range(N+1):
   _,p=pred(cx,i,x)
   if p is None:zs.extend([F(0)]*3);valid.extend([False]*3)
   else:
    ends.update([p[0]-e,p[1]+e]);mid=sum(p)/2;off=(p[1]-p[0])/4
    zs.extend([mid-off,mid,mid+off]);valid.extend([True]*3)
  W=np.array([mask(cx,x,z) for z in zs]);W[~np.array(valid),1:]=False
  o[x]=(np.array([mask(cx,x,z)[0] for z in sorted(ends or {F(0)})]),W)
 return o
def obs(sp,rep,cx,i):
 s=STATES[i];truth=(s[0],s[1],s[2]+.25,s[3],s[4]) if cx=='outside' and s[0]=='SPEC' else s
 rg=np.random.default_rng(np.random.SeedSequence([SEED,1,sp,rep,i]));o={}
 for x in ACTIONS:
  rng=np.random.default_rng(np.random.SeedSequence([SEED,3,sp,rep])) if x=='O' else rg
  mu=float(center(truth,x))
  if cx=='hidden_H' and x=='H' and s[0]=='RG':mu+=.5
  if cx=='hidden_B' and x=='B':mu+=.5
  η=0. if x=='O' else float(rng.uniform(-.04,.04));e=float(eps(cx,x));reads=mu+η+rng.uniform(-e/2,e/2,4)
  o[x]={'mu':mu,'eta':η,'reads':reads.tolist(),'z':float(np.mean(reads)),'delta':e}
 return truth,o
def initial(cx):return np.array([i!=OTHER if cx!='incomplete' else i==OTHER or (STATES[i][0],STATES[i][1])!=('SPEC',2.5) for i in range(N+1)],bool)
def score(pre,x,ids,K,priority):
 scope=np.zeros(N+1,bool);scope[ids]=True;ends,W=pre[x];mat=W[np.array([3*i+j for i in ids for j in range(3)])]
 worst=int(max(nlabels(ends&scope,priority)));avg=float(np.mean(nlabels(mat[:,0,:]&scope,priority)));loss=float(np.mean(~np.any(mat[:,2,:]&K&scope,axis=1)))
 return [(2*int(nlabels(scope,priority))-worst-avg-2*loss)/COST[x],worst,avg,loss]
def plan(pre,ms,cx,sp,rep,truth,P):
 U=initial(cx);L=U.copy();L[OTHER]=False;K=L.copy()
 rg=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep]));uniform=rg.random((4,8))
 acq=pl=0;trace=[];path=[]
 fixed={'FIX_DASH':('D','A','S','H'),'FIX_DABQ':('D','A','B','Q'),'FIX_DSH':('D','S','H'),'OBS':('O',)}
 for t in range(4):
  av=[x for x in ACTIONS if x not in path and acq+pl+COST[x]<=1200]
  if not av:break
  scores=None;debit=0
  if P in fixed:
   if t>=len(fixed[P]):break
   x=fixed[P][t]
   if x not in av:break
  elif P=='RANDOM':x=av[int(uniform[t,0]*len(av))]
  else:
   ids=np.flatnonzero(U)
   if not len(ids):break
   if P.startswith('MC'):
    n=4 if P=='MC4' else 8;ids=ids[np.minimum((uniform[t,:n]*len(ids)).astype(int),len(ids)-1)]
   debit=len(av)*len(ids)
   av=[x for x in av if acq+pl+debit+COST[x]<=1200]
   if not av:break
   priority=0 if P=='MC8_REF' else 1 if P=='MC8_MECH' else None
   scores={x:score(pre,x,ids,K,priority) for x in av}
   x=min(av,key=lambda z:(-scores[z][0],COST[z],z))
  path.append(x);acq+=COST[x];pl+=debit;u,l,k=ms[x];U&=u;L&=l;K&=k
  trace.append({'action':x,'debit':debit,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist(),'scores':scores})
 p=[sorted({LAB[i][j] for i in np.flatnonzero(U)}) for j in range(5)]
 ans=[v[0] if len(v)==1 and K.any() and L.any() and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in p]
 return {'policy':P,'path':path,'trace':trace,'acq':acq,'planning':pl,'total':acq+pl,'readings':4*len(path),'labels':p,'ans':ans,'correct':[x==y for x,y in zip(ans,labels(truth))],'false':[x is not None and x!=y for x,y in zip(ans,labels(truth))],'truth_retained':truth in STATES and bool(U[STATES.index(truth)])}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA
 pre={cx:prep(cx) for cx in CONTEXTS+STRESS};gs=[];cal=[]
 for sp,n in enumerate((16,32,16)):
  for rep in range(n):
   cx=CONTEXTS[rep%4] if sp<2 else STRESS[rep//4];worlds=[]
   for i in range(N):
    truth,o=obs(sp,rep,cx,i);ms={x:mask(cx,x,v['z']) for x,v in o.items()}
    pol=[] if sp==0 else [plan(pre[cx],ms,cx,sp,rep,truth,P) for P in POLICIES]
    worlds.append({'i':i,'truth':truth,'observations':o,'policies':pol})
   z=max(abs(v['z']-float(center(STATES[w['i']],x)))/v['delta'] for w in worlds for x,v in w['observations'].items())
   gs.append({'split':sp,'rep':rep,'context':cx,'worlds':worlds,'cal_score':z})
   if sp==0:cal.append(z)
 rank=math.ceil(17*.9);width=sorted(cal)[rank-1]
 for g in gs:g['cal_covered']=g['cal_score']<=width
 dump(a.output,{'core_sha':CORE_SHA,'protocol_sha':PROTO_SHA,'calibration':{'rank':rank,'alpha':.1,'scores':cal,'width':width},'groups':gs})
if __name__=='__main__':main()
