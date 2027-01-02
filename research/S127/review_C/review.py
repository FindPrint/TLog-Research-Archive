"""Independent S127 C review: direct recomputation, no imports from authors."""
import argparse,collections,itertools,json,hashlib
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--source',default='../../C/public');p.add_argument('--output',default='review.json');a=p.parse_args()
d=Path(a.source)
R=json.loads((d/'results.json').read_text());S=json.loads((d/'summary.json').read_text())
states=list(itertools.product(range(-2,3),range(-2,3),[1,2]))
labels=lambda ids:{states[i][:2] for i in ids}
counts=collections.Counter()
def ck(v,k):
 assert v,k
 counts[k]+=1
def lookup(context,action,o):
 base=action if action not in ('O2','O3') else 'O'
 lo,hi=o['mean']-o['epsilon'],o['mean']+o['epsilon']
 L,E,U=set(),set(),set()
 for i,(x,y,g) in enumerate(states):
  center={'XM':g*x,'YM':g*y,'XA':x,'YA':y,'CAL':g,'O':0}[base]
  exceptional=(base in ('XM','YM') and g==2) or (base=='XA' and abs(x)==2) or (base=='YA' and abs(y)==2)
  outer=exceptional and context=='outer'; missing=exceptional and context=='missing'
  hit=(lo<=center+.05 and hi>=center-.05)
  width=.65 if outer and base in ('XM','YM') else .45 if outer else .05
  if hit:E.add(i)
  if missing or (lo<=center+width and hi>=center-width):U.add(i)
  if hit and not (missing or outer):L.add(i)
 return L,E,U
def verify_status(q,L,U,truth,blocked=False):
 labelset=labels(U); answer=next(iter(labelset)) if L and len(labelset)==1 and not blocked else None
 ck(q['answer']==(list(answer) if answer is not None else None),'answer')
 ck(q['correct_unique']==(answer==truth[:2]),'correct')
 ck(q['false_unique']==(answer is not None and answer!=truth[:2]),'false')
 ck(q['state_truth_retained']==(truth in states and states.index(truth) in U),'truth_state')
 ck(q['label_truth_retained']==(truth[:2] in labelset),'truth_label')
ck(hashlib.sha256((d/'results.json').read_bytes()).hexdigest()==S['source_sha256'],'source')
ck(len(R['groups'])==48,'groups')
held=[g for g in R['groups'] if g['split']=='HELD']
ck(len(held)==24 and sum(len(g['worlds']) for g in held)==1200,'held_groups')
b=collections.defaultdict(collections.Counter); inc=collections.defaultdict(collections.Counter)
for g in R['groups']:
 context=g['context'];split=g['split']
 ck(len(g['worlds'])==50 and sorted(w['state_index'] for w in g['worlds'])==list(range(50)),'coverage')
 for w in g['worlds']:
  truth=tuple(w['true_state']);ob=w['observations']
  for o in ob.values():
   ck(len(o['signed_pairs'])==8 and abs(np.mean(o['signed_pairs'])-o['mean'])<1e-12,'pairs')
  maps={action:lookup(context,action,o) for action,o in ob.items()}
  for q in w['policies']:
   k=f"{split}|{context}|{q['policy']}";c=b[k];c['n_worlds']+=1
   if context=='invalid_declared':
    ck(q['status']=='REFUSED_C8' and q['cost_pairs']==0 and not q['actions'],'refusal');continue
   ck(q['cost_pairs']==24 and len(q['actions'])==3 and len(set(q['actions']))==3,'equal_cost')
   L=E=U=set(range(50))
   for step in q['records']:
    ll,ee,uu=maps[step['action']];L=L&ll;E=E&ee;U=U&uu
    ck(sorted(L)==step['L'] and sorted(E)==step['E'] and sorted(U)==step['U'] and L<=E<=U,'triad')
   ck(q['L']==sorted(L) and q['E']==sorted(E) and q['U']==sorted(U),'final_sets')
   verify_status(q,L,U,truth)
   c.update(qualified=1,correct_unique=q['correct_unique'],false_unique=q['false_unique'],state_truth_retained=q['state_truth_retained'],label_truth_retained=q['label_truth_retained'],no_witness=not L,empty_upper=not U,upper_single_label_without_witness=len(labels(U))==1 and not L)
  if w['incomplete']:
   L=U={i for i,s in enumerate(states) if s[2]==1}
   for act in ('XM','YM','O'):
    ll,ee,uu=maps[act]; L=L&ll;U=U&uu
   I=w['incomplete'];verify_status(I['ignored_declaration'],L,U,truth);verify_status(I['declared_incomplete'],L,U,truth,True)
   ck(I['explicit_OTHER']['U']==sorted(U)+['OTHER'] and I['explicit_OTHER']['answer'] is None,'other')
   inc[f'{split}|{context}'].update(n=1,ignored_false_unique=I['ignored_declaration']['false_unique'],empty=not U,blocked=I['declared_incomplete']['blocked'],unknown_retained=I['explicit_OTHER']['unknown_retained'])
for k,c in b.items():
 for j,v in c.items():ck(S['contexts'][k][j]==v,'summary')
for k,c in inc.items():
 for j,v in c.items():ck(S['incomplete'][k][j]==v,'incomplete')
gates={}
for pol in ('MC8','FIX_MAIN','FIX_AUX'):
 z=np.array([sum(int({p['policy']:p['correct_unique'] for p in w['policies']}[pol])-int({p['policy']:p['correct_unique'] for p in w['policies']}['EXACT']) for w in g['worlds'])/50 for g in held])
 rng=np.random.default_rng(12763020)
 ci=np.quantile(z[rng.integers(24,size=(2000,24))].mean(1),[.05/6,1-.05/6])
 gate=S['gates'][pol+'-EXACT']
 ck(abs(z.mean()-gate['gain'])<1e-14 and np.max(np.abs(ci-gate['bounds']))<1e-14 and gate['passes']==bool(ci[0]>0),'gate')
 gates[pol]={'gain':z.mean(),'bounds':ci.tolist()}
secondary={}
for name in ['stress_witness','stress_weight']:
 x=json.loads((d/(name+'.json')).read_text()); rows=x['rows']; secondary[name]=x['summary']
 for k,summary in x['summary'].items():
  if name=='stress_witness':
   split,ctx=k.split('|'); r=[r for r in rows if r['split']==split and r['context']==ctx]
   for field in ('correct_unique','false_unique','label_truth_retained'):
    ck(sum(y[field] for y in r)==summary[field],'secondary_witness')
   ck(sum(not y['L'] for y in r)==summary['no_witness'],'secondary_witness')
  else:
   r=[r for r in rows if r['context']==k]
   for pol in ('DUPLICATED','EXPLICIT_PRIOR','UNIFORM'):
    for f,v in [('unique_correct','correct_unique'),('false_unique','false_unique')]:
     ck(sum(y['policies'][pol][v] for y in r)==summary[pol][f],'secondary_weight')
out={'assertions':sum(counts.values()),'counts':dict(counts),'held_groups':24,'held_worlds':1200,'gates':gates,'summary_counts':dict(b),'incomplete':dict(inc),'secondary':secondary,'scope':'synthetic only; L is intersection witness not robust containment; group bootstrap conditional; no planning objective universally preferred'}
Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(out['assertions'])
