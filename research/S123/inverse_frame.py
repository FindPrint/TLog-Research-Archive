from itertools import product
from functools import lru_cache
from collections import defaultdict
import random,hashlib,json,sys
from pathlib import Path

W=list(product((-1,0,1),(-1,0,1),(-1,0,1),(-1,1)))
Q=('A','C','I','common','joint')
PACKETS=('red','m2','orient','ref','col')
SIMPLE={'A':('m2','orient','ref','col','red'),'C':('col','ref','orient','m2','red'),'I':('ref','col','orient','m2','red'),'common':('ref','col','m2','orient','red'),'joint':('ref','col','orient','m2','red')}
def values(w):
 a,c,i,s=w
 return {'m1':s*(a+c+i),'m2':s*(-a+c+i),'red':s*(a+c+i),'orient':s,'ref':i,'col':c}
def label(w,q):
 a,c,i,s=w
 return {'A':a,'C':c,'I':i,'common':c+i,'joint':(a,c,i)}[q]
P=[values(w) for w in W]
def unique(U,q):return len({label(W[j],q) for j in U})==1
def rng(*a):return random.Random(int.from_bytes(hashlib.sha256(repr(a).encode()).digest()[:8],'big'))
def filter_obs(U,k,v,e):return tuple(j for j in U if abs(P[j][k]-v)<=e)
def observed(index,k,setting):
 val=P[index][k]; a,c,i,s=W[index]
 if setting=='bounded' and k in ('ref','col'):
  return val+rng('noise',index,k).choice([-1,0,1]),1
 if setting=='hidden_bias' and k=='ref':return i+(1 if i<=0 else -1),0
 if setting=='hidden_flip' and k=='orient':return -s,0
 return val,0
def groups(U,k):
 d=defaultdict(list)
 for j in U:d[P[j][k]].append(j)
 return [tuple(v) for _,v in sorted(d.items())]
@lru_cache(None)
def optimum(U,remaining,q,b):
 if unique(U,q):return len(U),None
 if not U or b==0 or not remaining:return 0,None
 res=[]
 for k in remaining:
  r=tuple(p for p in remaining if p!=k)
  score=sum(optimum(g,r,q,b-1)[0] for g in groups(U,k))
  res.append((score,k))
 return max(res,key=lambda item:(item[0],-PACKETS.index(item[1])))
def step(U,remaining,q,policy,b,used):
 if policy=='redundant':return next(k for k in PACKETS if k in remaining),0
 if policy=='simple':return next(k for k in SIMPLE[q] if k in remaining),0
 if policy=='random': return rng('policy',U,remaining,q,b,used).choice(remaining),0
 if policy=='optimal': return optimum(U,remaining,q,b)[1],0
 if policy=='mc':
  S=tuple(sorted(rng('mc',U,remaining,q,b,used).sample(list(U),min(8,len(U)))))
 else:S=U
 # Choose expected number of supported worlds for which a one-step singleton
 # can be certified *within planning subset*. Actual inference uses full U.
 score=lambda k:sum(len(g) for g in groups(S,k) if unique(g,q))
 return max(remaining,key=lambda k:(score(k),-PACKETS.index(k))),len(S)*len(remaining)
def decision(index,setting,q,policy,b):
 initial=P[index]['m1'];U=filter_obs(tuple(range(len(W))),'m1',initial,0)
 assert index in U
 remaining=PACKETS if setting!='absent' else ('red','m2','orient')
 used=[];plan=0
 while U and not unique(U,q) and len(used)<b and remaining:
  k,work=step(U,remaining,q,policy,b-len(used),tuple(used));plan+=work
  if k is None:break
  v,e=observed(index,k,setting);U=filter_obs(U,k,v,e)
  used.append(k);remaining=tuple(t for t in remaining if t!=k)
 output=label(W[U[0]],q) if U and unique(U,q) else None
 status=('abstain' if output is None else 'correct' if output==label(W[index],q) else 'false')
 return {'status':status,'true_retained':index in U,'cost':len(used),'plan_evaluations':plan,'available_states':len(U),'packets':used}
def run():
 counts=defaultdict(int);rows={}
 assert len(W)==54 and len(set(W))==54;counts['worlds']+=54
 for j in range(54):
  U=filter_obs(tuple(range(54)),'m1',P[j]['m1'],0)
  assert filter_obs(U,'red',P[j]['red'],0)==U;counts['redundancy']+=1
 for setting in ('nominal','bounded','hidden_bias','hidden_flip','absent'):
  for q,b in product(Q,range(5)):
   result={}
   for policy in ('redundant','simple','random','greedy','mc')+(('optimal',) if setting=='nominal' else ()):
    d=[decision(j,setting,q,policy,b) for j in range(len(W))]
    correct=sum(x['status']=='correct' for x in d);false=sum(x['status']=='false' for x in d);abstain=sum(x['status']=='abstain' for x in d)
    assert correct+false+abstain==54;counts['partition']+=1
    for x in d:
     assert x['cost']<=b;counts['cost']+=1
     if setting in ('nominal','bounded','absent'):assert x['true_retained'] and x['status']!='false';counts['truth_included']+=1
    result[policy]={'n':54,'correct':correct,'false':false,'abstain':abstain,'retained':sum(x['true_retained'] for x in d),'acquisition_cost':sum(x['cost'] for x in d)/54,'plan_evaluations':sum(x['plan_evaluations'] for x in d)/54,'rows':d}
   if setting=='nominal':
    for k in result:
     assert result['optimal']['correct']>=result[k]['correct'];counts['optimal_dominates']+=1
   rows[f'{setting}:{q}:{b}']=result
 return {'scope':'54 finite explicitly enumerated states, exact observer catalogue; plans assume point model, no physical truth outside model','counts':dict(counts),'assertions':sum(counts.values()),'rows':rows}
if __name__=='__main__':
 d=run();Path(sys.argv[1]).write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n');print(d['assertions'],len(d['rows']))
