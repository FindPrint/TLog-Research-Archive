"""Cross-audit S132-A from source evidence and rational atlas (do not import original)."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import hashlib,json,math,itertools
from collections import defaultdict,Counter
P=Path(__file__).resolve().parent.parent.parent/'A/public'
e=json.loads((P/'evidence.json').read_text());r=json.loads((P/'results.json').read_text());N=0
def ck(x):
 global N
 assert x
 N+=1
def near(x,y):ck(math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-10))
def bounds(m):
 with localcontext() as ctx:
  ctx.prec=50
  pairs=list(zip(map(lambda z:D(str(z)),m['x']),map(lambda z:D(str(z)),m['y'])))
  eps=D(str(m['epsilon']));l=[];h=[]
  for (x,y),(x2,y2) in itertools.combinations(pairs,2):
   if x==x2:ck(abs(y2-y)<=2*eps);continue
   vals=((y2-y-2*eps)/(x2-x),(y2-y+2*eps)/(x2-x));l.append(min(vals));h.append(max(vals))
  return max(l),min(h)
ck(hashlib.sha256((P/'evidence.json').read_bytes()).hexdigest()==r['source_sha'])
atlas=e['atlas']['rows'];ck(len(atlas)==2070)
for x in atlas:
 p=x['p'];a=F(x['a']);d=F(x['D_eff']);h=F(x['h'])
 rr=(p*a-2*h)/(p-2);ck(rr==F(x['R']))
 yy=(F(p-2,2))*(rr-d);ck(yy==F(x['y']))
 ck(((yy<0)-(yy>0))==x['tension_sign'])
by={x['id']:x for x in r['rows']};ck(len(by)==len(e['groups']))
received=defaultdict(list)
for g in e['groups']:
 x=by[g['id']];ck(x['split']==g['split']);p=g['p'];h=g['declared_h']
 b={}
 for key in ('F','G','K','Y'):
  b[key]=bounds(g[key]);near(b[key][0],x['iv'][key][0]);near(b[key][1],x['iv'][key][1]);ck(b[key][0]<=b[key][1])
 # direct corners in Decimal, signs independent from midpoint model.
 y=[D(p)/2*k-(D(p)/2-1)*d for d,k in itertools.product(b['G'],b['K'])]
 near(min(y),x['canonical'][0]);near(max(y),x['canonical'][1])
 field=[g0+p*f-D(str(h)) for g0,f in itertools.product(b['G'],b['F'])]
 near(min(field),x['field'][0]);near(max(field),x['field'][1])
 yobs=sum(b['Y'])/2
 for m,pred in x['predictions'].items():
  loss=abs(D(str(pred))-yobs);near(loss,x['loss'][m]['abs_received']);received[x['split'],m].append(float(loss))
for (sp,m),loss in received.items():near(sum(loss)/len(loss),r['summary'][sp]['model'][m]['abs_received'])
print(json.dumps({'assertions':N,'atlas_rows':len(atlas),'groups':len(by),'scope':'Independent Decimal interval recalculation, exact rational reference and canonical sign, aggregate loss.'},indent=2))
