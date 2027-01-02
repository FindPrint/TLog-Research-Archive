"""Complementary C alias and targeted independent rational set checks only."""
import json,itertools,hashlib,collections
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parents[2]/'C'/'public';C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
trips=[(F(a),F(b),q) for a,b,q in [(1,0,3),(2,0,1),(F(3,2),F(1,2),1),(F(3,2),0,2),(F(5,2),F(1,2),1),(2,F(1,2),2)]]
states=[(m,a,b,q,d) for m,(a,b,q),d in itertools.product(('RG','SPEC'),trips,(F(7,2),F(4),F(9,2)))]
def center(s,k):
 m,a,b,q,d=s;Rg=F(4) if m=='RG' else (q+1)*a-b
 S=(Rg-d) if m=='RG' else (Rg-d)/a
 return dict(D=d,A=a,B=b,Q=F(q),S=S,H=F(-1,2) if m=='RG' else F(0),O=F(0))[k]
def sig(s):return tuple(center(s,k) for k in ('D','A','B','Q','S','O'))
aliases=[]
for i,s in enumerate(states[:18]):
 for k,t in enumerate(states[18:],18):
  if sig(s)==sig(t):
   ck(center(s,'H')!=center(t,'H'),'H_separates')
   aliases.append((i,k,tuple(map(str,s[1:])),str(center(s,'S'))))
eq(len(aliases),4,'4_cross_mechanism_aliases')
# H hidden shift +.5 makes RG exactly same center as SPEC for these four pairs.
for i,k,_,_ in aliases:eq(center(states[i],'H')+F(1,2),center(states[k],'H'),'hidden_H_alias')
def bounds(cx,i,x):
 if i==36 or (cx=='missing' and x=='H' and states[i][0]=='RG'):return None
 s=states[i];exact=not (cx=='outer' and x=='S' and s[0]=='SPEC' and s[1]>=2)
 r=F(4,100) if exact else F(12,100);z=center(s,x);return z-r,z+r,exact
def sets(cx,x,z):
 e=F(8,100) if cx=='wide' and x in ('H','B') else F(15,1000)
 z=F(str(z));lo,hi=z-e,z+e;u=set();l=set();k=set()
 for i in range(37):
  b=bounds(cx,i,x)
  if b is None:u.add(i);continue
  # Exact comparison via rational integer cross-products.
  def le(a,b):return a.numerator*b.denominator<=b.numerator*a.denominator
  if le(b[0],hi) and le(lo,b[1]):
   u.add(i)
   if b[2]:
    l.add(i)
    if le(b[0],lo) and le(hi,b[1]):k.add(i)
 return u,l,k
E=json.loads((P/'evidence.json').read_text());R=json.loads((P/'summary.json').read_text());eq(R['source_sha'],sha(P/'evidence.json'),'sha')
selected=[]
for cx in ('nominal','wide','outer','missing','hidden_H','hidden_B','outside','incomplete'):
 g=next(g for g in E['groups'] if g['context']==cx and g['split']>0)
 eq(len({json.dumps(w['observations']['O'],sort_keys=True) for w in g['worlds']}),1,'O_alias')
 for w in g['worlds']:
  if w['i'] not in {i for pair in aliases for i in pair[:2]}|{6,9,15,19,26,35}:continue
  for p in w['policies']:
   U=set(range(36)) if cx!='incomplete' else {i for i,s in enumerate(states) if not(s[0]=='SPEC' and s[1]==F(5,2))}|{36}
   L=U-{36};K=L.copy()
   for st in p['trace']:
    x=st['action'];u,l,k=sets(cx,x,w['observations'][x]['z']);U&=u;L&=l;K&=k
    eq((sorted(U),sorted(L),sorted(K)),(st['U'],st['L'],st['K']),'set_trace')
    ck(K<=L<=U,'nested')
   if cx=='incomplete':ck(36 in U and all(a is None for a in p['ans']),'unknown')
   if p['policy']=='OBS':ck(all(x is None for x in p['ans']),'O_no_answer')
   ck(p['total']<=1200 and p['readings']<=16,'budget')
 eq(len(g['worlds']),36,'worlds')
 selected.append((cx,g['rep']))
out={'checks':dict(C),'total':sum(C.values()),'cross_mechanism_exact_center_aliases':aliases,'selected_groups':selected,'scope':'center alias identity, hidden intervention shift and targeted stored rational U/L/K checks, not new physics or full policy replay'}
Path(__file__).with_name('review_C.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
