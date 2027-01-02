"""S136-C question-driven acquisition, explicit counterfactual oracle (never feature)."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math
from functools import lru_cache
from pathlib import Path
import numpy as np
SEED=13615121
CORE_SHA='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
PROTO_SHA='eb5ddfa213278285ba1745a116ca0379a4c66e02766a8fe81a46c69e3274499f'
SCALE=10**6
PROFILES=((2,2,2),(2,3,4),(2,4,2),(4,3,2),(2,2,4));STATES=[(*d,m,g) for d,m,g in itertools.product(PROFILES,('LIN','NONLIN'),(-1,0,1))]
N=len(STATES);OTHER=N
ACTIONS=('SHORT','REPEAT','MID','LONG','MID_I','LONG_I','G_M','P','N');ALL=ACTIONS+('F',)
COST=dict(zip(ALL,(120,120,180,180,240,240,180,200,240,300)))
CONTEXTS=('nominal','wide','outer','missing');STRESS=('hidden_gain','hidden_intervention','outside','incomplete')
POLICIES=('FIX_RED','FIX_MATCH','FIX_IND','FIX_FRAME','FIX_CAUSAL','GREEDY','MC4','MC8','MC8_D','MC8_M','MC8_F','MC8_OBS','RANDOM','GREEDY_PRUNED','MC8_PRUNED')
QUESTIONS=('Dvec','M','phase','future','gain','joint')
@lru_cache(None)
def labels(s):
 d,e,f,m,g=s;vec=f'{d},{e},{f}';p=','.join(str(int(v>3)-int(v<3)) for v in (d,e,f));future=f+(-1 if m=='LIN' else 1)
 return vec,m,p,str(future),str(g),f'{vec}|{m}|{p}|{future}|{g}'
LAB=[labels(s) for s in STATES]+[('UNKNOWN',)*6]
PROJS=[np.array([[v[j]==x for v in LAB] for x in sorted({v[j] for v in LAB})],bool) for j in range(6)];PROJ=np.concatenate(PROJS)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def nlabels(x,p):return np.sum(np.any(x[...,None,:]&(PROJ if p is None else PROJS[p]),axis=-1),axis=-1)
def center(s,x):
 d,e,f,m,g=s;h=-1 if m=='LIN' else 1
 return {'SHORT':d+g,'REPEAT':d+g,'MID':e+g,'LONG':f+g,'MID_I':e,'LONG_I':f,'G_M':g,'P':1,'N':h,'F':f+h}[x]
def delta(cx,x):return 90001 if cx=='wide' and x in ('N','LONG_I') else 15001
@lru_cache(None)
def pred(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='G_M' and STATES[i][-1]==1):return None,None
 outer=cx=='outer' and x in ('MID','LONG') and STATES[i][-1]==1;r=180001 if outer else 60001;c=center(STATES[i],x)*SCALE
 return ('outer' if outer else 'exact'),(c-r,c+r)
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
 s=STATES[i];truth=(2,3,2,s[3],s[4]) if cx=='outside' and s[:3]==(2,3,4) else s
 rng=np.random.default_rng(np.random.SeedSequence([SEED,1,sp,rep,i]));o={}
 for x in ALL:
  mu=center(truth,x)
  if cx=='hidden_gain' and x in ('MID','LONG'):mu+=1
  if cx=='hidden_intervention' and x=='N' and s[3]=='LIN':mu+=2
  eta=float(rng.uniform(-.04,.04));intercept=float(rng.normal());e=(delta(cx,x)-1)/SCALE
  pos=np.array((0.,1.,0.,1.));reads=intercept+pos*(mu+eta)+rng.uniform(-e/2,e/2,4)
  z=round(float(((reads[1]-reads[0])+(reads[3]-reads[2]))/2)*SCALE)
  o[x]={'mu':mu,'eta':eta,'intercept':intercept,'reads':reads.tolist(),'z':z,'delta':delta(cx,x)}
 return truth,o
def initial(cx):return np.array([i!=OTHER if cx!='incomplete' else i==OTHER or STATES[i][-1]!=1 for i in range(N+1)],bool)
def score(pre,x,ids,K,p):
 scope=np.zeros(N+1,bool);scope[ids]=True;ends,W=pre[x];mat=W[np.array([3*i+j for i in ids for j in range(3)])]
 worst=int(max(nlabels(ends&scope,p)));avg=float(np.mean(nlabels(mat[:,0,:]&scope,p)));loss=float(np.mean(~np.any(mat[:,2,:]&K&scope,axis=1)))
 return [(2*int(nlabels(scope,p))-worst-avg-2*loss)/COST[x],worst,avg,loss]
def plan(pre,ms,cx,sp,rep,truth,P):
 U=initial(cx);L=U.copy();L[OTHER]=False;K=L.copy();acq=COST['SHORT'];pl=0;path=['SHORT'];stop='limit'
 u,l,k=ms['SHORT'];U&=u;L&=l;K&=k
 trace=[{'action':'SHORT','debit':0,'scores':None,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist()}]
 unif=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((4,8))
 fixed={'FIX_RED':('SHORT','REPEAT','MID','G_M'),'FIX_MATCH':('SHORT','REPEAT','MID','LONG'),'FIX_IND':('SHORT','MID_I','LONG_I','N'),'FIX_FRAME':('SHORT','MID','LONG','G_M'),'FIX_CAUSAL':('SHORT','LONG','G_M','N')}
 for t in range(1,4):
  av=[x for x in ACTIONS if x not in path and acq+pl+COST[x]<=1100 and not(P=='MC8_OBS' and x in ('P','N')) and not(P.endswith('_PRUNED') and x in ('REPEAT','P'))]
  if not av:stop='budget';break
  scores=None;debit=0
  if P in fixed:
   x=fixed[P][t]
   if x not in av:stop='budget';break
  elif P=='RANDOM':x=av[int(unif[t,0]*len(av))]
  else:
   ids=np.flatnonzero(U)
   if not len(ids):stop='empty';break
   if P.startswith('MC'):
    n=4 if P=='MC4' else 8;ids=ids[np.minimum((unif[t,:n]*len(ids)).astype(int),len(ids)-1)]
   debit=len(av)*len(ids)
   if acq+pl+debit>1100:stop='planning_budget';break
   av=[x for x in av if acq+pl+debit+COST[x]<=1100]
   if av:
    p=0 if P=='MC8_D' else 1 if P in ('MC8_M','MC8_OBS') else 3 if P=='MC8_F' else None
    scores={x:score(pre,x,ids,K,p) for x in av};x=min(av,key=lambda z:(-scores[z][0],COST[z],z))
   else:x=None
   if x is None or scores[x][0]<=0:
    pl+=debit;trace.append({'action':'STOP','debit':debit,'scores':scores,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist()});stop='nonpositive' if x is not None else 'no_acquisition_after_planning';break
  path.append(x);acq+=COST[x];pl+=debit;u,l,k=ms[x];U&=u;L&=l;K&=k
  trace.append({'action':x,'debit':debit,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist(),'scores':scores})
 pp=[sorted({LAB[i][j] for i in np.flatnonzero(U)}) for j in range(6)]
 necessary=[v[0] if len(v)==1 and v[0]!='UNKNOWN' else None for v in pp]
 ans=[v if v is not None and L.any() and K.any() and cx!='incomplete' else None for v in necessary]
 return {'policy':P,'path':path,'trace':trace,'stop':stop,'acq':acq,'planning':pl,'total':acq+pl,'readings':4*len(path),'labels':pp,'necessary':necessary,'ans':ans,'correct':[x==y for x,y in zip(ans,labels(truth))],'false':[x is not None and x!=y for x,y in zip(ans,labels(truth))],'truth_retained':truth in STATES and bool(U[STATES.index(truth)])}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA
 pre={cx:prep(cx) for cx in CONTEXTS+STRESS};gs=[];cal=[]
 for sp,n in ((1,8),(2,16)):
  for rep in range(n):
   cx=CONTEXTS[rep%4] if sp<3 else STRESS[rep//4];worlds=[]
   for i,s in enumerate(STATES):
    truth,o=obs(sp,rep,cx,i);ms={x:mask(cx,x,o[x]['z']) for x in ACTIONS}
    pol=[] if sp<2 else [plan(pre[cx],ms,cx,sp,rep,truth,P) for P in POLICIES]
    worlds.append({'i':i,'truth':truth,'observations':o,'policies':pol})
   c=max(abs(v['z']-center(STATES[w['i']],x)*SCALE)/v['delta'] for w in worlds for x,v in w['observations'].items())
   gs.append({'split':sp,'rep':rep,'context':cx,'worlds':worlds,'cal_score':c})
   if sp==1:cal.append(c)
 rank=math.ceil(9*.875);width=sorted(cal)[rank-1]
 for g in gs:g['cal_covered']=g['cal_score']<=width
 dump(a.output,{'protocol_sha':PROTO_SHA,'core_sha':CORE_SHA,'calibration':{'rank':rank,'alpha':.125,'width':width,'scores':cal},'groups':gs})
if __name__=='__main__':main()
