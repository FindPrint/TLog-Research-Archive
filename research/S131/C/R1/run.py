"""S131-C prospective finite acquisition, conditional SCM only."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math
from fractions import Fraction as F
from pathlib import Path
import numpy as np
SEED=13149751
CORE_SHA='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
PROTOCOL_SHA='2b453938c4e0a5bc2cd7a358822d8740c3ab8702dc98801a38c50581271c7907'
STATES=list(itertools.product((-1,0,1),(-1,0,1),(1,2)));N=len(STATES);OTHER=N
ACTIONS=('O','P','M','Q','N','A','B','G');COST=dict(zip(ACTIONS,(100,180,180,180,180,260,260,180)))
CONTEXTS=('nominal','wide','outer','missing');STRESS=('hidden_gain','hidden_dependence','outside','incomplete')
POLICIES=('FIX_SIMPLE','FIX_MAIN','FIX_PAIR','FIX_PAIR_G','OBS','RANDOM','GREEDY','MC4','MC8','MC8_PRIOR','MC8_DUP')
QUESTIONS=('odd','even','gain','null','joint')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj):Path(p).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def labels(s):
 a,b,g=s;return (str(a),str(b),str(g),str(int(a==b==0)),f'{a}|{b}|{g}')
LAB=[labels(s) for s in STATES]+[('UNKNOWN',)*5]
PROJ=np.array([[v[j]==q for v in LAB] for j in range(5) for q in sorted({v[j] for v in LAB})],bool)
def nlabels(mask):return np.sum(np.any(mask[...,None,:]&PROJ,axis=-1),axis=-1)
def center(s,x):
 a,b,g=s;return dict(O=0.,P=g*(a+b),M=g*(-a+b),Q=g*(a-b),N=g*(-a-b),A=a,B=b,G=g)[x]
def eps(cx,x):return .14 if cx=='wide' and x in ('A','B','G') else .025
def exacteps(cx,x):return F(str(eps(cx,x)))
def pred(cx,i,x):
 if i==OTHER or (cx=='missing' and x in ('A','B')):return None,None
 s=STATES[i];outer=cx=='outer' and x in ('P','M','Q','N') and s[2]==2
 r=F('.30' if outer else '.08');c=F(str(center(s,x)))
 return ('outer' if outer else 'exact'),(c-r,c+r)
def mask(cx,x,z):
 z=z if isinstance(z,F) else F(str(z));e=exacteps(cx,x)
 lo,hi=z-e,z+e;U=[];L=[];K=[]
 for i in range(N+1):
  typ,p=pred(cx,i,x)
  if p is None:U.append(True);L.append(False);K.append(False);continue
  u=p[0]<=hi and lo<=p[1];l=u and typ=='exact';k=l and p[0]<=lo and hi<=p[1]
  U.append(u);L.append(l);K.append(k)
 return np.array((U,L,K),bool)
def prep(cx):
 o={}
 for x in ACTIONS:
  e=exacteps(cx,x);ends=set();zs=[];valid=[]
  for i in range(N+1):
   _,p=pred(cx,i,x)
   if p is None:zs.extend([F(0)]*3);valid.extend([False]*3)
   else:
    ends.update([p[0]-e,p[1]+e]);mid=sum(p)/2;off=(p[1]-p[0])/4
    zs.extend([mid-off,mid,mid+off]);valid.extend([True]*3)
  W=np.array([mask(cx,x,z) for z in zs]);W[~np.array(valid),1:]=False
  o[x]=(np.array([mask(cx,x,z)[0] for z in sorted(ends or {F(0)})]),W)
 return o
def observations(sp,rep,cx,i):
 s=STATES[i];truth=(.5,s[1],s[2]) if cx=='outside' else s
 rng=np.random.default_rng(np.random.SeedSequence([SEED,1,sp,rep,i]));out={}
 for x in ACTIONS:
  rg=np.random.default_rng(np.random.SeedSequence([SEED,3,sp,rep])) if x=='O' else rng
  mu=center(truth,x)
  if x in ('P','M','Q','N'):
   if cx=='hidden_gain':mu=-mu
   if cx=='hidden_dependence':mu+=.65
  eta=0. if x=='O' else float(rg.uniform(-.08,.08))
  e=eps(cx,x);sign=rg.permutation([-1.,-1.,1.,1.]);noise=rg.uniform(-e/2,e/2,4)
  vals=sign*(mu+eta)/2+noise;z=float(sign@vals/2)
  out[x]={'mu':mu,'eta':eta,'sign':sign.tolist(),'reads':vals.tolist(),'z':z,'delta':e}
 return truth,out
def score(pre,x,ids,K):
 scope=np.zeros(N+1,bool);scope[ids]=True;ends,mat=pre[x]
 r=mat[np.array([3*i+j for i in ids for j in range(3)])]
 worst=int(max(nlabels(ends&scope)));avg=float(np.mean(nlabels(r[:,0,:]&scope)));loss=float(np.mean(~np.any(r[:,2,:]&K&scope,axis=1)))
 return [(2*int(nlabels(scope))-worst-avg-2*loss)/COST[x],worst,avg,loss]
def plan(pre,cx,sp,rep,truth,obs,P):
 U=np.array([i!=OTHER if cx!='incomplete' else i==OTHER or STATES[i][2]==1 for i in range(N+1)],bool)
 L=U.copy();L[OTHER]=False;K=L.copy()
 rng=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep]));uniform=rng.random((3,8))
 acq=planning=0;trace=[];path=[]
 fixed={'FIX_SIMPLE':('A','B','G'),'FIX_MAIN':('P','M','G'),'FIX_PAIR':('M','N'),'FIX_PAIR_G':('M','N','G'),'OBS':('O',)}
 for t in range(3):
  avail=[x for x in ACTIONS if x not in path and COST[x]+acq+planning<=800]
  if not avail:break
  scores=None;debit=0
  if P in fixed:
   if t>=len(fixed[P]):break
   x=fixed[P][t]
   if x not in avail:break
  elif P=='RANDOM':x=avail[int(uniform[t,0]*len(avail))]
  else:
   ids=np.flatnonzero(U)
   if not len(ids):break
   if P.startswith('MC'):
    cnt=4 if P=='MC4' else 8
    w=np.array([4 if P=='MC8_PRIOR' and i!=OTHER and STATES[i][:2]==(0,0) else 3 if P=='MC8_DUP' and i!=OTHER and STATES[i][2]==1 else 1 for i in ids])
    cdf=np.cumsum(w)/sum(w);cdf[-1]=1.;ids=ids[np.searchsorted(cdf,uniform[t,:cnt],side='right')]
   debit=len(avail)*len(ids)
   avail=[x for x in avail if COST[x]+acq+planning+debit<=800]
   if not avail:break
   scores={x:score(pre,x,ids,K) for x in avail}
   x=min(avail,key=lambda z:(-scores[z][0],COST[z],z))
  acq+=COST[x];planning+=debit;path.append(x)
  u,l,k=mask(cx,x,obs[x]['z']);U&=u;L&=l;K&=k
  trace.append({'action':x,'debit':debit,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist(),'scores':scores})
 p=[sorted({LAB[i][j] for i in np.flatnonzero(U)}) for j in range(5)]
 ans=[r[0] if len(r)==1 and K.any() and L.any() and cx!='incomplete' and r[0]!='UNKNOWN' else None for r in p]
 return {'policy':P,'path':path,'trace':trace,'acq':acq,'planning':planning,'total':acq+planning,'readings':4*len(path),'labels':p,'ans':ans,'correct':[x==y for x,y in zip(ans,labels(truth))],'false':[x is not None and x!=y for x,y in zip(ans,labels(truth))],'truth_retained':truth in STATES and bool(U[STATES.index(truth)])}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTOCOL_SHA
 prepall={cx:prep(cx) for cx in CONTEXTS+STRESS};groups=[];cal=[]
 for sp,n in enumerate((16,32,16)):
  for rep in range(n):
   cx=CONTEXTS[rep%4] if sp<2 else STRESS[rep//4];worlds=[]
   for i in range(N):
    truth,o=observations(sp,rep,cx,i)
    pol=[] if sp==0 else [plan(prepall[cx],cx,sp,rep,truth,o,P) for P in POLICIES]
    worlds.append({'i':i,'truth':truth,'observations':o,'policies':pol})
   c=max(abs(v['z']-center(STATES[w['i']],x))/v['delta'] for w in worlds for x,v in w['observations'].items())
   groups.append({'split':sp,'rep':rep,'context':cx,'worlds':worlds,'cal_score':c})
   if sp==0:cal.append(c)
 rank=math.ceil(17*.9);width=sorted(cal)[rank-1]
 for g in groups:g['cal_covered']=g['cal_score']<=width
 dump(a.output,{'protocol_sha':PROTOCOL_SHA,'core_sha':CORE_SHA,'calibration':{'rank':rank,'alpha':.1,'width':width,'scores':cal},'groups':groups})
if __name__=='__main__':main()
