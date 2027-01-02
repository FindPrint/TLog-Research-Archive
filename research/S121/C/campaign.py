import argparse,collections,hashlib,itertools,json,random,sys,importlib.util
from pathlib import Path
SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
CAT=dict(enumerate(itertools.product((-1,0,1),(-1,0,1),(1,2),(0,1))))
Q=('system','context','transport','effect')
SC=('nominal','unequal_resolution','unqualified_joint','hidden_swap','limited')
POL=('fixed','simple','random','mc_plan')
BUD=(4200,10500)
MENU=('repeat','energy','independent','cadence','intervention')
COST=dict(zip(MENU,(18,22,44,30,64)))
N=len(CAT)
def center(q,h):
 a,b,g,c=h
 total=16*(a+b)+4*c
 return {'axis':16*c,'target':total,'repeat':total,'energy':16*(a+b)**2,'independent':16*a,'cadence':16*g,'intervention':total+16*a*(1-c)}[q]
def lab(h,q):
 a,b,g,c=CAT[h]
 return str({'system':a,'context':c,'transport':g,'effect':a*(1-c)}[q])
def worlds(seed,n):
 r=random.Random(seed)
 return [{'group':i,'truth':r.randrange(N),'scenario':SC[i%5],'question':Q[i%4],
          'noise':{q:r.choice((-1,0,1)) for q in ('axis','target')+MENU},'seed':r.getrandbits(64)} for i in range(n)]
def observe(w,q):
 a,b,g,c=CAT[w['truth']]
 h=(b,a,g,c) if w['scenario']=='hidden_swap' and q in ('independent','intervention') else (a,b,g,c)
 y=center(q,h)+w['noise'][q]
 return [y-1,y+1]
def load(core):
 assert hashlib.sha256(core.read_bytes()).hexdigest()==SHA
 spec=importlib.util.spec_from_file_location('tlog_v361_s121',core);mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod
def req_cost(k):return 4*N*k+4*N*len(Q)+2*N+k
def run(mod,w,policy,budget,intervention,stop):
 charges=collections.Counter({'acquisition':24});coords=['axis','target'];obs={q:observe(w,q) for q in coords};exact=set();blocked=False;calls=0;trace=[]
 available=[q for q in MENU if intervention or q!='intervention']
 if w['scenario']=='limited':available=[q for q in available if q in ('repeat','energy','cadence')]
 if policy=='random':random.Random(w['seed']).shuffle(available)
 charges['fast_bounds']+=N*len(coords)
 centers={(h,q):center(q,CAT[h]) for h in CAT for q in coords}
 def total():return sum(charges.values())
 def can(k,extra=0):return total()+req_cost(k)+extra<=budget
 def run_core():
  nonlocal calls
  k=len(coords);assert can(k)
  charges['certificate_engine']+=req_cost(k);calls+=1
  ctr={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'frozen simulated SCM','scope_description':'declared independent bounded observation errors'}
  ctr.update({x:True for x in mod._S120_REQUIRED_GUARANTEES})
  ctr['joint_cartesian_feasibility_declared']=w['scenario']!='unqualified_joint'
  ctr['observation_bounds_valid_declared']=not blocked
  def pred(h,q):
   v=centers[h,q];rob=(h,q) in exact;rad=1 if rob else 3
   return {'status':'declared_bound','provenance':'simulated declared bound','bounds':[v-rad,v+rad],'fidelity':'robust_exact' if rob else 'fast_outer_envelope'}
  j={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'certificate_contract':ctr,'questions':list(Q),
  'coordinates':[{'id':q,'level':'micro' if q in ('axis','target') else 'prospective','scale':'declared','role':q if q in ('axis','target') else 'probe','field':None,'backend':'external','quantity_type':'synthetic scalar','unit':'arb','kind':'numeric','support':'frozen SCM; joint independent errors'} for q in coords],
  'observations':{q:{'status':'declared_bound','provenance':'synthetic acquisition','bounds':obs[q],'available_at_exclusive':128,'resolution_declared':not(q=='independent' and blocked),'independence_declared':False} for q in coords},
  'views':[{'id':'active','coordinates':coords[:],'extends':[]}],
  'catalog':{'id':'S121-C','provenance':'finite synthetic SCM','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':[{'id':str(h),'labels':{q:lab(h,q) for q in Q},'predictions':{q:pred(h,q) for q in coords}} for h in CAT]},
  'mc':{'draws':4,'seed':w['seed']}}
  out=mod.finite_inverse_catalog(j);v=out['views']['active'];assert out['causal_inference']=='NOT_ESTABLISHED' and not out['mc_diagnostic']['certificate_uses_mc']
  L=sorted(map(int,v['fully_tested_compatible_ids']));U=sorted(map(int,v['not_excluded_ids']))
  cert={q:{'status':v['questions'][q]['conditional_certificate']['status'],'answer':v['questions'][q]['conditional_certificate']['answer']} for q in Q}
  trace.append({'coords':coords[:],'obs':dict(obs),'exact':sorted([list(z) for z in exact]),'L':L,'U':U,'cert':cert,'blocked':blocked,'cost':total(),'mc_missed':out['mc_diagnostic']['views']['active']['missed_count']})
  return L,U,cert
 L,U,cert=run_core();first=None;why='budget'
 while True:
  if cert[w['question']]['status']=='CONDITIONAL_UNIQUE_LABEL' and first is None:first={'answer':cert[w['question']]['answer'],'cost':total(),'calls':calls}
  if cert[w['question']]['status']=='CONDITIONAL_UNIQUE_LABEL' and stop=='question':why='target_question';break
  if all(cert[q]['status']=='CONDITIONAL_UNIQUE_LABEL' for q in Q):why='all_questions';break
  if not U:why='refuted';break
  if blocked or w['scenario']=='unqualified_joint':why='contract_blocked';break
  # Obtain exact witness only if necessary. Selection independent of truth.
  if not L:
   ordered=sorted(U,key=lambda h:(hashlib.sha256(f'{w["seed"]}:{h}'.encode()).digest(),h))
   h=ordered[0];todo={(h,q) for q in coords}-exact
   k=len(coords);extra=len(U)+4*len(todo)
   if not todo or not can(k,extra):break
   charges['planning']+=len(U);charges['exact_bounds']+=4*len(todo);exact|=todo
   L,U,cert=run_core();continue
  if not available:why='access_exhausted';break
  selected=None;k=len(coords)+1
  if policy=='simple':
   order={'system':('independent','intervention','energy','cadence','repeat'),'context':('repeat','energy','independent','cadence','intervention'),'transport':('cadence','independent','energy','repeat','intervention'),'effect':('intervention','independent','cadence','energy','repeat')}[w['question']]
   options=[q for q in order if q in available]
  else:options=available[:]
  if policy!='mc_plan':
   for q in options:
    if not can(k,N+COST[q]+1):continue
    charges['access']+=1;selected=q;break
  else:
   scores=[]
   for q in options:
    if not can(k,N+COST[q]+1):continue
    charges['access']+=1
    sample=sorted(U,key=lambda h:hashlib.sha256(f'{w["seed"]}:{calls}:{h}'.encode()).digest())[:4]
    m=len(sample)
    if not can(k,N+COST[q]+m):continue
    ps={h:center(q,CAT[h]) for h in sample};charges['planning']+=m
    ys={v+d for v in ps.values() for d in (-1,0,1)}
    cost=2*m*len(ys)
    if not can(k,N+COST[q]+cost):continue
    charges['planning']+=cost
    worst=max(len({lab(h,w['question']) for h,v in ps.items() if abs(y-v)<=4}) for y in ys)
    scores.append((worst,COST[q],q))
   scores=[z for z in scores if can(k,N+z[1])]
   if scores:selected=min(scores)[2]
  if selected is None:break
  charges['acquisition']+=COST[selected];charges['fast_bounds']+=N
  coords.append(selected);obs[selected]=observe(w,selected)
  centers.update({(h,selected):center(selected,CAT[h]) for h in CAT})
  if selected=='independent' and w['scenario']=='unequal_resolution':blocked=True
  available.remove(selected);L,U,cert=run_core()
 assert total()<=budget
 truth=lab(w['truth'],w['question']);v=cert[w['question']]
 return {'group':w['group'],'truth':w['truth'],'scenario':w['scenario'],'question':w['question'],'policy':policy,'budget':budget,'intervention':intervention,'stop':stop,'reason':why,
 'cost':total(),'charges':dict(charges),'calls':calls,'answer':v['answer'],'correct':v['answer']==truth,'false':v['answer'] is not None and v['answer']!=truth,
 'first':first,'retained':w['truth'] in U,'trace':trace}
def write(p,j):p.write_text(json.dumps(j,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def aggregate(rows):
 d=collections.defaultdict(list)
 for r in rows:d[(r['scenario'],r['budget'],r['intervention'],r['stop'],r['policy'])].append(r)
 out={}
 for k,z in sorted(d.items()):
  out['|'.join(map(str,k))]={'n':len(z),'correct':sum(r['correct'] for r in z),'false':sum(r['false'] for r in z),'retained':sum(r['retained'] for r in z),'first':sum(r['first'] is not None for r in z),
   'mean_cost':sum(r['cost'] for r in z)/len(z),'calls':sum(r['calls'] for r in z),'reasons':dict(sorted(collections.Counter(r['reason'] for r in z).items())),
   'charges':{q:sum(r['charges'].get(q,0) for r in z) for q in sorted({q for r in z for q in r['charges']})}}
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--cohort',choices=('DEV','HELD'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();mod=load(a.core)
 seed,n=(1210301,25) if a.cohort=='DEV' else (1210399,100)
 rows=[run(mod,w,p,b,i,s) for w,p,b,i,s in itertools.product(worlds(seed,n),POL,BUD,(False,True),('question','all'))]
 a.output.mkdir(parents=True,exist_ok=True);write(a.output/'rows.json',rows);write(a.output/'summary.json',{'seed':seed,'worlds':n,'decisions':len(rows),'core_sha256':SHA,'summary':aggregate(rows)})
if __name__=='__main__':main()
