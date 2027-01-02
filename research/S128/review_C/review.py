"""Independent recalculation of S128-C sets, status, group coverage and stored score selection."""
import argparse,json,collections,itertools,math,hashlib
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--source',default='../../C/public');p.add_argument('--output',default='review.json');a=p.parse_args()
d=Path(a.source);R=json.loads((d/'results.json').read_text());S=json.loads((d/'summary.json').read_text())
st=list(itertools.product((-1,0,1),(-1,0,1),(-1,0,1),(1,2)));OTHER=54
labels=lambda ids:{st[i][:3] if i<54 else ('UNKNOWN',) for i in ids};C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def val(s,a):
 x,y,h,g=s;return {'XM':x*g,'YM':y*g,'HM':h*g,'XA':x,'YA':y,'HA':h,'CAL':g,'STAT':x+y+h,'O':0}[a]
def lookup(cx,action,o):
 b='O' if action.startswith('O') else action;e=o['eps'];lo,hi=o['value']-e,o['value']+e
 U={OTHER};L=E=K=set()
 for i,s in enumerate(st):
  c=val(s,b);w=.2 if b=='CAL' else .3
  main=b in ('XM','YM','HM') and s[3]==2;aux=b in ('XA','YA','HA') and abs(s['XYH'.index(b[0])])==1
  exact=(b!='STAT' and not(cx=='outer' and main) and not(cx=='missing' and (main or aux)))
  overlap=(lo<=c+w and hi>=c-w)
  if b=='STAT' or overlap:E=E|{i}
  if b=='STAT' or (cx=='missing' and (main or aux)):U.add(i)
  elif cx=='outer' and main:
   if lo<=c+.75 and hi>=c-.75:U.add(i)
  elif overlap:U.add(i)
  if exact and overlap:L=L|{i}
  if exact and c-w<=lo and hi<=c+w:K=K|{i}
 return U,L,E,K
ck(hashlib.sha256((d/'results.json').read_bytes()).hexdigest()==S['source_sha256'],'source')
ck(len(R['groups'])==48,'groups')
H=[g for g in R['groups'] if g['split']=='HELD'];Cal=[g for g in R['groups'] if g['split']=='CAL'];ck(len(H)==24 and len(Cal)==12,'split')
agg=collections.defaultdict(collections.Counter);stats=collections.defaultdict(collections.Counter)
cals=[]
for g in R['groups']:
 cx=g['context'];split=g['split'];worlds=g['worlds'];ck(len(worlds)==54 and sorted(w['state_index'] for w in worlds)==list(range(54)),'complete_worlds')
 sc=[]
 for w in worlds:
  truth=tuple(w['truth']);obs=w['observations']
  sc.append(abs(obs['STAT']['value']-sum(st[w['state_index']][:3])))
  for q in obs.values():
   ck(abs(np.mean(q['contrasts'])-q['value'])<1e-12,'mean_observation')
  if split=='CAL':ck(not w['policies'],'cal_no_policy');continue
  M={action:lookup(cx,action,o) for action,o in obs.items()}
  for q in w['policies']:
   k=f"{split}|{cx}|{q['policy']}";c=agg[k];c['n']+=1
   states0={i for i,s in enumerate(st) if cx!='incomplete_declared' or s[3]==1}
   U=states0|({54} if cx=='incomplete_declared' else set());L=E=K=states0
   hist=[];ev=0
   ck(q['cost_readings']==32 and len(q['actions'])==4 and len(set(q['actions']))==4,'equal_budget')
   for step in q['records']:
    action=step['action'];scores=step['scores']
    if scores is not None:
     ck(action==min(scores,key=lambda k:(3*scores[k][3]*scores[k][0]+4*(scores[k][1]+scores[k][2]),k)),'score_choice')
     ck(len({v[3] for v in scores.values()})==1,'same_score_denominator')
     ev+=len(scores)*scores[action][3]
     if q['policy']=='EXACT_U':ck(all(v[1]==v[2]==0 for v in scores.values()),'exact_u_objective')
    hist.append(action);uu,ll,ee,kk=M[action];U=U&uu;L=L&ll;E=E&ee;K=K&kk
    ck(K<=L<=E<=U and all(sorted(v)==step[k] for k,v in [('U',U),('L',L),('E',E),('K',K)]),'quad_trace')
   ck(hist==q['actions'] and q['evaluations']==ev,'history_evaluations')
   ck(all(sorted(v)==q[k] for k,v in [('U',U),('L',L),('E',E),('K',K)]),'quad_final')
   ul=labels(U);aL=next(iter(ul)) if len(ul)==1 and L and cx!='incomplete_declared' and ('UNKNOWN',) not in ul else None
   aK=aL if K else None
   ck(q['answer_L']==(list(aL) if aL is not None else None) and q['answer_K']==(list(aK) if aK is not None else None),'label_answers')
   ck(q['correct_L']==(aL==truth[:3]) and q['correct_K']==(aK==truth[:3]) and q['false_L']==(aL is not None and aL!=truth[:3]) and q['false_K']==(aK is not None and aK!=truth[:3]),'answer_correctness')
   ck(q['truth_state_retained']==(truth in st and st.index(truth) in U) and q['truth_label_retained']==(truth[:3] in ul) and q['unknown_retained']==(54 in U),'truth_retained')
   ck(q['upper_labels']==len(ul) and q['lower_labels']==len(labels(L)) and q['contained_labels']==len(labels(K)),'label_counts')
   c.update(correct_L=q['correct_L'],false_L=q['false_L'],correct_K=q['correct_K'],false_K=q['false_K'],true_states_retained=q['truth_state_retained'],true_state_exists=q['truth_state_exists'],true_labels_retained=q['truth_label_retained'],unknown_retained=q['unknown_retained'],empty_U=not U,empty_L=not L,empty_K=not K,U_label_singleton_no_K=len(ul)==1 and not K,U_label_singleton_no_L=len(ul)==1 and not L,cost_readings=q['cost_readings'],evaluations=q['evaluations'],draws=q['draws'])
 ck(max(sc)==g['stat_score'],'group_score')
 if split=='CAL':cals.append(max(sc))
width=sorted(cals)[math.ceil(13*.8)-1];ck(width==R['calibration']['width'] and cals==R['calibration']['scores'] and R['calibration']['rank']==11,'calibration')
for g in R['groups']:
 sc=[abs(w['observations']['STAT']['value']-sum(st[w['state_index']][:3])) for w in g['worlds']]
 n=sum(x<=width for x in sc);contained=sum(x+w['observations']['STAT']['eps']<=width for x,w in zip(sc,g['worlds']))
 ck(g['stat_group_covered']==(max(sc)<=width) and g['stat_worlds_covered']==n and g['stat_worlds_contained']==contained,'stat_group_metrics')
 stats[f"{g['split']}|{g['context']}"].update(n_groups=1,groups_covered=max(sc)<=width,worlds=len(sc),worlds_covered=n,worlds_contained_statistical_box=contained)
for k,z in agg.items():
 for f,v in z.items():ck(v==S['context_results'][k][f],'summary')
for k,z in stats.items():
 for f,v in z.items():ck(v==S['statistical_coverage'][k][f],'stat_summary')
gates={}
for pol in ('JOINT_EXACT','MC8_JOINT','FIX_MAIN','FIX_AUX'):
 z=np.array([sum(int({q['policy']:q['correct_K'] for q in w['policies']}[pol])-int({q['policy']:q['correct_K'] for q in w['policies']}['EXACT_U']) for w in g['worlds'])/54 for g in H]);rng=np.random.default_rng(12863025);ci=np.quantile(z[rng.integers(24,size=(2000,24))].mean(1),[.05/8,1-.05/8]);q=S['primary_gates_K'][pol+'-EXACT_U'];ck(abs(z.mean()-q['gain'])<1e-14 and np.max(np.abs(ci-q['bounds']))<1e-14 and q['passes']==bool(ci[0]>0),'gate_bootstrap')
 gates[pol]={'gain':z.mean(),'bounds':ci.tolist(),'pass':q['passes']}
Path(a.output).write_text(json.dumps({'assertions':sum(C.values()),'checks':dict(C),'gates':gates,'calibration_width':width,'statistical_coverage':dict(stats),'summary':dict(agg)},indent=2,sort_keys=True)+'\n')
print(sum(C.values()),gates,stats)
