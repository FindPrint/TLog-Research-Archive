"""Independent exact integer distance/order oracle for S136-F, no source imports."""
import json,hashlib,math,sys
from pathlib import Path
from decimal import Decimal,localcontext
import numpy as np
P=Path(__file__).resolve().parents[1]/'F'
R=json.loads((P/'results.json').read_text())
Q=65536
checks=0
counter=[]
def ck(b):
 global checks
 assert b
 checks+=1
def nearest(x):
 n=len(x)
 # Python arbitrary integers. Only track the lowest two, sort tuples by integer square then row ID.
 out=[]
 for i,a in enumerate(x):
  out.append(sorted((sum((int(u)-int(v))**2 for u,v in zip(a,b)),j) for j,b in enumerate(x) if i!=j)[:2])
 return out
def round_grid(q,h):
 y,r=divmod(int(q),h)
 return h*(y+int(r*2>h or (r*2==h and y%2)))
def decsqrt(s):
 return Decimal(s).sqrt()/Decimal(Q)
def evaluate(ob,tru,margin):
 counts={k:0 for k in ['radii_cover','strict_certified','strict_false','id_false','true_exact_ties','ratio_eligible','ratio_false_undefined','ratio_cover','ratio_joint']}
 widths=[]
 # 80-digit Decimal, tolerance only controls its own roundoff at algebraic equalities.
 eps=Decimal('1e-65')
 for o,t in zip(ob,tru):
  r1,r2=map(decsqrt,(o[0][0],o[1][0])); s1,s2=map(decsqrt,(t[0][0],t[1][0]))
  l1,l2=max(Decimal(0),r1-margin),max(Decimal(0),r2-margin)
  u1,u2=r1+margin,r2+margin
  strict=l2-u1>eps; tie=t[0][0]==t[1][0]
  ok=l1>eps; valid=t[0][0]>0
  counts['radii_cover']+=int(l1-eps<=s1<=u1+eps and l2-eps<=s2<=u2+eps)
  counts['strict_certified']+=int(strict)
  counts['strict_false']+=int(strict and tie)
  counts['id_false']+=int(strict and o[0][1]!=t[0][1])
  counts['true_exact_ties']+=int(tie)
  counts['ratio_eligible']+=int(ok)
  counts['ratio_false_undefined']+=int(ok and not valid)
  if ok:
   lo=max(Decimal(1),l2/u1);hi=u2/l1
   widths.append(float(hi-lo))
   if valid:
    counts['ratio_joint']+=1
    counts['ratio_cover']+=int(lo-eps<=s2/s1<=hi+eps)
 counts['mean_ratio_width']=sum(widths)/len(widths) if widths else None
 return counts
summary={}
with localcontext() as ctx:
 ctx.prec=80
 for wi in range(32):
  D=(1,2,4,8)[wi//8];seed=136700+wi; rng=np.random.default_rng(seed)
  # Frozen random sampling algorithm only; exact arithmetic otherwise.
  coordinates=rng.integers(0,Q+1,size=(96,D),dtype=np.int64).tolist()
  offsets=rng.integers(-3,4,size=(96,D),dtype=np.int64).tolist()
  for n in (48,96):
   T=coordinates[:n]; truth=nearest(T)
   for p in (3,6,9,12,16):
    h=2**(16-p)
    received=[[round_grid(v,h) for v in a] for a in T]
    obs=nearest(received)
    stress=nearest([[x+h*b for x,b in zip(a,o)] for a,o in zip(T,offsets[:n])])
    N=evaluate(obs,truth,Decimal(D).sqrt()*Decimal(h)/Decimal(Q))
    H=evaluate(obs,stress,Decimal(D).sqrt()*Decimal(h)/Decimal(Q))
    idx=wi*10+(0 if n==48 else 5)+(3,6,9,12,16).index(p);r=R['rows'][idx]
    ck((r['world'],r['D_ambient'],r['n'],r['precision_bits'])==(seed,D,n,p))
    ck(sum(t[0][0]==t[1][0] for t in obs)==r['reported_exact_grid_ties'])
    for name,exact in (('nominal',N),('hidden',H)):
     for k,v in exact.items():
      target=r[name][k]
      if k=='mean_ratio_width':
       ck((v is None and target is None) or math.isclose(v,target,rel_tol=2e-9,abs_tol=1e-10))
      elif v!=target:
       # A padded float interval may conservatively withhold certificates at exact boundaries,
       # but this would be reported rather than discarded.
       counter.append([seed,n,p,name,k,v,target])
      else:ck(True)
    ck(N['radii_cover']==n and N['strict_false']==0 and N['id_false']==0 and N['ratio_false_undefined']==0 and N['ratio_cover']==N['ratio_joint'])
    s=summary.setdefault(f'{n}|{p}', {'n':0,'grid_exact_ties':0,'native_available':0,'nominal':{},'hidden':{}})
    s['n']+=n;s['grid_exact_ties']+=r['reported_exact_grid_ties'];s['native_available']+=int(r['native']['value'] is not None)
    for name,exact in (('nominal',N),('hidden',H)):
     for k,v in exact.items():
      if k!='mean_ratio_width':s[name][k]=s[name].get(k,0)+v
for k,s in summary.items():
 sr=R['summary'][k]
 for a in ('grid_exact_ties','native_available'):ck(s[a]==sr[a])
 ck(s['n']==sr['rows'])
 for name in ('nominal','hidden'):
  for a,v in s[name].items():
   if v!=sr[name][a]:counter.append([k,name,a,v,sr[name][a]])
   else:ck(True)
for row in (P/'SHA256SUMS.txt').read_text().splitlines():
 h,n=row.split(maxsplit=1);ck(hashlib.sha256((P/n).read_bytes()).hexdigest()==h)
ck((P/'results.json').read_bytes()==(P/'replay.json').read_bytes())
out={'checks':checks,'decimal_disagreements':counter,'summary':summary,'source_sha256':hashlib.sha256((P/'results.json').read_bytes()).hexdigest(),'scope':'Independent Python integer arithmetic and Decimal distances/interval tests; native values counted by exported availability, not recomputed. No universal floating or physical inference.'}
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('checks',checks,'differences',len(counter),'examples',counter[:10])
