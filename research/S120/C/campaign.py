import argparse,collections,itertools,json,random
from pathlib import Path
QUESTIONS=('dynamics','instrument','context','transport')
CAT=dict(enumerate(itertools.product((-1,0,1),(-1,0,1),(0,1),(1,2))))
SCENARIOS=('nominal','below_resolution','out_of_support','misaligned','nonidentifiable','bad_sensor_declared','hidden_sensor','real_dynamics')
POLICIES=('fixed','random','contextual','minimax')
BUDGETS=(240,480,960)
COST={'repeat':18,'complement':42,'standard':34,'scale2':28,'intervene':64}
INITIAL=('axis','target','control','flux')
MENU=tuple(COST)
def center(q,h):
 a,b,c,g=h
 return 12*{'axis':c,'target':a+b,'control':a*a+b*b,'flux':g*(a+b),'repeat':a+b,
            'complement':a-b,'standard':b,'scale2':g,'intervene':2*a+b}[q]
def qualified_prediction(q,h):
 return not(q=='complement' and CAT[h][3]==2 and CAT[h][2]==1)
def obs(w,q):
 a,b,c,g=CAT[w['truth']]
 reason={'below_resolution':('target','BELOW_RESOLUTION'),'out_of_support':('axis','OUT_OF_LEARNING_SUPPORT'),
   'misaligned':('control','SUPPORT_MISALIGNMENT'),'bad_sensor_declared':('target','BAD_SENSOR_DECLARED')}.get(w['scenario'])
 if reason and q==reason[0]:return {'status':reason[1],'value':None}
 z=(b,a,c,g) if w['scenario']=='hidden_sensor' and q in ('complement','standard','intervene') else (a,b,c,g)
 return {'status':'BOUND_DECLARED','value':center(q,z)+w['noise'][q]}
def project(ids,q):return sorted({CAT[h][QUESTIONS.index(q)] for h in ids})
def summaryq(L,U):
 return {q:{'labels':project(U,q),'status':'CONDITIONAL_SINGLE' if L and len(project(U,q))==1 else 'NO_FIT' if not U else 'ABSTAIN'} for q in QUESTIONS}
def apply(L,U,q,p,packet):
 if packet['value'] is None:return [],U[:]
 y=packet['value']
 good=[h for h in U if h not in p or abs(y-p[h])<=2]
 lower=[h for h in L if h in p and abs(y-p[h])<=2]
 assert set(lower)<=set(good)
 return lower,good
def worlds(seed,n):
 r=random.Random(seed)
 out=[]
 for i in range(n):
  sc=SCENARIOS[i%len(SCENARIOS)];truth=r.randrange(len(CAT));a,b,c,g=CAT[truth]
  previous=truth
  if sc=='real_dynamics':
   previous=next(k for k,h in CAT.items() if h==((-1 if a!= -1 else 1),b,c,g))
  out.append({'scenario':sc,'group':i,'truth':truth,'previous':previous,'rotation':i%6,'noise':{q:r.choice((-1,0,1)) for q in INITIAL+MENU},'random':r.randrange(2**32)})
 return out
def run(w,policy,budget,allow):
 L=U=list(CAT);L=L[:];spent=24;pay=24;compute=0;trace=[]
 # Rotate channel names only; return to canonical typed estimand before scanning.
 order=list(itertools.permutations(INITIAL[1:]))[w['rotation']]
 for q in ('axis',)+order:
  n=len(U);charge=4*n
  if spent+charge>budget: # no silent dropping: unknown coordinate leaves L empty
   L=[];trace.append({'q':q,'packet':{'status':'BUDGET_REFUSED','value':None},'L':L[:],'U':U[:],'cost':spent});continue
  p={h:center(q,CAT[h]) for h in U if qualified_prediction(q,h)}
  packet=obs(w,q);spent+=charge;compute+=charge
  L,U=apply(L,U,q,p,packet)
  trace.append({'q':q,'packet':packet,'L':L[:],'U':U[:],'cost':spent})
 initial={'L':L[:],'U':U[:]}
 available=[q for q in MENU if allow or q!='intervene']
 if w['scenario']=='nonidentifiable':available=['repeat']
 if policy=='random': random.Random(w['random']).shuffle(available)
 while U and available:
  # All output projections cost per label once per decision stage.
  stage=4*len(U)
  if spent+stage>budget:break
  spent+=stage;compute+=stage
  sq=summaryq(L,U)
  if all(z['status']=='CONDITIONAL_SINGLE' for z in sq.values()):break
  n=len(U);selected=None;p=None
  if policy!='minimax':
   if policy=='contextual':
    ambiguity=len(sq['dynamics']['labels'])>1 or len(sq['instrument']['labels'])>1
    order=['complement','standard','intervene','repeat','scale2'] if ambiguity else ['scale2','standard','complement','intervene','repeat']
    choices=[q for q in order if q in available]
   else:choices=available
   for q in choices:
    if spent+1>budget:break
    spent+=1;compute+=1
    if spent+4*n+COST[q]<=budget:selected=q;break
   if selected is None:break
   p={h:center(selected,CAT[h]) for h in U if qualified_prediction(selected,h)}
   spent+=4*n;compute+=4*n
  else:
   scores=[]
   for q in sorted(available,key=lambda q:(COST[q],q)):
    if spent+1>budget:break
    spent+=1;compute+=1
    if spent+4*n+COST[q]+4*n>budget:continue
    pred={h:center(q,CAT[h]) for h in U if qualified_prediction(q,h)}
    spent+=4*n;compute+=4*n
    outcomes={v+d for v in pred.values() for d in (-1,0,1)}
    # Unknown predictions: outcome outside catalog may keep unknowns. Add witness.
    outcomes.add(10**6)
    need=7*n*len(outcomes)
    if spent+need+4*n+COST[q]>budget:continue
    spent+=need;compute+=need
    worst=max(len(project([h for h in U if h not in pred or abs(pred[h]-y)<=2],'dynamics')) for y in outcomes)
    scores.append((worst,COST[q],q,pred))
   feasible=[z for z in scores if spent+4*n+z[1]<=budget]
   if not feasible:break
   _,_,selected,p=min(feasible,key=lambda z:z[:3])
   spent+=4*n;compute+=4*n
  packet=obs(w,selected);spent+=COST[selected];pay+=COST[selected]
  L,U=apply(L,U,selected,p,packet)
  trace.append({'q':selected,'packet':packet,'L':L[:],'U':U[:],'cost':spent})
  available.remove(selected)
 assert spent==compute+pay and spent<=budget and set(L)<=set(U)
 sq=summaryq(L,U)
 for j,q in enumerate(QUESTIONS):
  v=sq[q];v['correct']=v['status']=='CONDITIONAL_SINGLE' and v['labels']==[CAT[w['truth']][j]]
  v['false']=v['status']=='CONDITIONAL_SINGLE' and v['labels']!=[CAT[w['truth']][j]]
 return {'group':w['group'],'truth':w['truth'],'previous':w['previous'],'scenario':w['scenario'],'rotation':w['rotation'],'policy':policy,'budget':budget,'intervention':allow,
 'initial':initial,'L':L,'U':U,'true_retained':w['truth'] in U,'no_fit':not U,'questions':sq,'compute':compute,'pay':pay,'cost':spent,'trace':trace}
def aggregate(rows):
 groups=collections.defaultdict(list)
 for r in rows:groups[(r['budget'],r['intervention'],r['scenario'],r['policy'])].append(r)
 out={}
 for k,z in sorted(groups.items()):
  info={'n':len(z),'true_retained':sum(r['true_retained'] for r in z),'no_fit':sum(r['no_fit'] for r in z),
  'lower_nonempty':sum(bool(r['L']) for r in z),'mean_cost':sum(r['cost'] for r in z)/len(z),
  'total_compute':sum(r['compute'] for r in z),'total_pay':sum(r['pay'] for r in z),
  'queries':dict(sorted(collections.Counter(t['q'] for r in z for t in r['trace'] if t['q'] in MENU).items())),
  'qualification':dict(sorted(collections.Counter(t['packet']['status'] for r in z for t in r['trace']).items()))}
  for q in QUESTIONS:info[q]={'correct':sum(r['questions'][q]['correct'] for r in z),'false':sum(r['questions'][q]['false'] for r in z),'abstain':sum(r['questions'][q]['status']=='ABSTAIN' for r in z)}
  out['|'.join(map(str,k))]=info
 return out
def write(p,j):p.write_text(json.dumps(j,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def main():
 p=argparse.ArgumentParser();p.add_argument('--cohort',choices=('DEV','HELD'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 seed,n=(1200301,64) if a.cohort=='DEV' else (1200399,320)
 rows=[run(w,p,b,i) for w,p,b,i in itertools.product(worlds(seed,n),POLICIES,BUDGETS,(False,True))]
 a.output.mkdir(parents=True,exist_ok=True);write(a.output/'rows.json',rows);write(a.output/'summary.json',{'seed':seed,'worlds':n,'decisions':len(rows),'summary':aggregate(rows)})
if __name__=='__main__':main()
