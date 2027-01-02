import argparse,collections,itertools,json,math,random,hashlib
from pathlib import Path
CAT={i:(p/8,q/8) for i,(p,q) in enumerate(itertools.product((1,2,3),repeat=2))}
QUES=('orientation','speed','transition','action_effect')
SC=('uniform','nonuniform','missing_calibration','nonstationary_declared','hidden_transfer','unknown_declared','hidden_P','hidden_action')
POL=('fixed','simple','random','mc')
BUD=(1800,3600);MENU=('repeat','xlag','ylag','lag2','action')
N=256;ALPHA=.05;RAD=math.sqrt(math.log(12/ALPHA)/(2*N));COST=N+16
def label(p,q,question):
 return {'orientation':'X' if q>p else 'Y' if q<p else 'equal',
         'speed':str(p+q),'transition':str(p),'action_effect':str(-p/2)}[question]
def pred(k,p,q):
 return {'calibration':q/(p+q),'repeat':q/(p+q),'xlag':p,'ylag':q,'lag2':p*(2-p-q),'action':p/2}[k]
def bounds(k):return [max(0,k/N-RAD),min(1,k/N+RAD)]
def w_bounds(b):return [b[0]/(1-b[0]) if b[0]<1 else None,b[1]/(1-b[1]) if b[1]<1 else None]
def overlap(v,b):return b[0]<=v<=b[1]
def project(U,q):return sorted({label(*CAT[h],q) for h in U})
def worlds(seed,n):
 r=random.Random(seed);rows=[]
 for i in range(n):
  sc=SC[i%8];options=list(CAT)
  if sc=='uniform':options=[h for h in CAT if CAT[h][0]==CAT[h][1]]
  if sc=='nonuniform':options=[h for h in CAT if CAT[h][0]!=CAT[h][1]]
  h=r.choice(options);p,q=CAT[h]
  if sc in ('hidden_P','unknown_declared'):h=None;p,q=5/32,7/32
  count={}
  for k in ('calibration',)+MENU:
   v=pred(k,p,q)
   if k=='calibration' and sc=='hidden_transfer':v=pred(k,q,p)
   if k=='calibration' and sc=='nonstationary_declared':v=.5*(v+.5)
   if k=='action' and sc=='hidden_action':v=3*p/4
   if k=='calibration' and sc=='missing_calibration':count[k]=None;continue
   count[k]=sum(r.random()<v for _ in range(N))
  rows.append({'group':i,'scenario':sc,'p':p,'q':q,'true':h,'question':QUES[(i//8+i)%4],
   'count':count,'seed':r.getrandbits(64)})
 return rows
def run(w,policy,budget,intervention):
 U=list(CAT);obs=[];charges=collections.Counter();sc=w['scenario'];q=w['question'];available=[k for k in MENU if intervention or k!='action']
 if policy=='random':random.Random(w['seed']).shuffle(available)
 def total():return sum(charges.values())
 def paypacket(k):
  nonlocal U
  count=w['count'][k]
  if count is None:
   obs.append({'packet':k,'status':'MISSING_CALIBRATION','count':None,'U':U[:]});return
  charges['acquisition']+=COST;charges['qualification']+=2
  b=bounds(count)
  if k=='calibration' and sc=='nonstationary_declared':
   obs.append({'packet':k,'status':'NONSTATIONARY_NOT_TRANSPORTABLE','count':count,'bounds':b,'w_bounds':w_bounds(b),'U':U[:]});return
  charges['inference']+=3*len(U)
  U=[h for h in U if overlap(pred(k,*CAT[h]),b)]
  ob={'packet':k,'status':'QUALIFIED_DECLARED','count':count,'bounds':b,'U':U[:]}
  if k in ('calibration','repeat'):ob['w_bounds']=w_bounds(b)
  obs.append(ob)
 paypacket('calibration')
 initial=U[:];why='budget';selected=None
 while U and available:
  cost=len(U)
  if total()+cost>budget:break
  charges['inference']+=cost
  labs=project(U,q);qualified=any(t['status']=='QUALIFIED_DECLARED' for t in obs)
  if qualified and len(labs)==1 and sc!='unknown_declared':why='question';break
  if sc=='unknown_declared':why='incomplete_scope';break
  if policy=='simple':
   order={'orientation':('repeat','xlag','ylag','lag2','action'),'speed':('xlag','ylag','lag2','repeat','action'),
          'transition':('xlag','lag2','action','ylag','repeat'),'action_effect':('action','xlag','lag2','ylag','repeat')}[q]
   choices=[k for k in order if k in available]
  else:choices=available[:]
  mincost=COST+2+3*len(U)+len(U)
  selected=None
  if policy!='mc':
   for k in choices:
    if total()+1+mincost>budget:break
    charges['access']+=1;selected=k;break
  else:
   scores=[]
   for k in choices:
    if total()+1+mincost>budget:break
    charges['access']+=1
    sample=sorted(U,key=lambda h:hashlib.sha256(f'{w["seed"]}:{len(obs)}:{h}'.encode()).digest())[:4]
    m=len(sample)
    # All points of a piecewise constant candidate-set map on count integers.
    if total()+5*m+mincost>budget:continue
    pp={h:pred(k,*CAT[h]) for h in sample};charges['planning']+=5*m
    outcomes={0,N}
    for v in pp.values():
     for a in (math.ceil(N*(v-RAD)),math.floor(N*(v+RAD))):
      outcomes|={min(N,max(0,a+d)) for d in (-1,0,1)}
    charge=2*m*len(outcomes)
    if total()+charge+mincost>budget:continue
    charges['planning']+=charge
    worst=max(len({label(*CAT[h],q) for h,v in pp.items() if overlap(v,bounds(c))}) for c in outcomes)
    scores.append((worst,k))
   if scores and total()+mincost<=budget:selected=min(scores)[1]
  if selected is None:break
  paypacket(selected);available.remove(selected)
 if not U:why='no_fit'
 qual=any(t['status']=='QUALIFIED_DECLARED' for t in obs)
 labs=project(U,q)
 cert=bool(U) and qual and len(labs)==1 and w['scenario']!='unknown_declared'
 answer=labs[0] if cert else None
 assert total()<=budget
 actual=label(w['p'],w['q'],q)
 return {'group':w['group'],'scenario':sc,'question':q,'true':w['true'],'p':w['p'],'q':w['q'],'policy':policy,'budget':budget,'intervention':intervention,
 'initial':initial,'U':U,'L':U if qual else [],'answer':answer,'all_labels':{q:project(U,q) for q in QUES},'reason':why,
 'correct':answer==actual,'false':answer is not None and answer!=actual,'retained':w['true'] in U,'obs':obs,'charges':dict(charges),'cost':total()}
def write(p,j):p.write_text(json.dumps(j,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def aggregate(rows):
 d=collections.defaultdict(list)
 for r in rows:d[(r['scenario'],r['budget'],r['intervention'],r['policy'])].append(r)
 out={}
 for k,z in sorted(d.items()):
  out['|'.join(map(str,k))]={'n':len(z),'correct':sum(r['correct'] for r in z),'false':sum(r['false'] for r in z),'retained':sum(r['retained'] for r in z),'mean_cost':sum(r['cost'] for r in z)/len(z),
  'queries':dict(sorted(collections.Counter(t['packet'] for r in z for t in r['obs']).items())),'reasons':dict(sorted(collections.Counter(r['reason'] for r in z).items()))}
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--cohort',choices=('DEV','HELD'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 seed,n=(1220301,64) if a.cohort=='DEV' else (1220399,320)
 w=worlds(seed,n);rows=[run(x,p,b,i) for x,p,b,i in itertools.product(w,POL,BUD,(False,True))]
 a.output.mkdir(parents=True,exist_ok=True);write(a.output/'worlds.json',w);write(a.output/'rows.json',rows);write(a.output/'summary.json',{'seed':seed,'worlds':n,'decisions':len(rows),'summary':aggregate(rows)})
if __name__=='__main__':main()
