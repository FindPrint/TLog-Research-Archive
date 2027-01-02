#!/usr/bin/env python3
"""Independently recompute finite calibration and every HELD view."""
import argparse,json,math,hashlib
from pathlib import Path
from fractions import Fraction as F
ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);a=ap.parse_args()
p=a.run
ca=json.loads((p/'calibration.json').read_text());sigs=json.loads((p/'signatures.json').read_text());result=json.loads((p/'results.json').read_text())
checks=0
def chk(x):
 global checks
 assert x
 checks+=1
def v(g,k):
 x=sigs[str(g)][k];return x['value'] if x['status'].startswith('AVAILABLE') else None
def f(x):return F.from_float(x) if type(x) is float else F(x)
allseeds=[g for values in ca['seed_lists'].values() for g in values]
chk(len(allseeds)==len(set(allseeds))==60)
chk(len(sigs)==84)
chk(result['batteries']==340 and result['historical_fields_slots']==9860)
chk(hashlib.sha256((p/'calibration.json').read_bytes()).hexdigest()==result['calibration_sha256'])
for group,s in sigs.items():
 chk(len(s)==128)
 for k,x in s.items():
  chk((x['value'] is not None)==x['status'].startswith('AVAILABLE'))
  if x['value'] is not None:
   chk(isinstance(x['value'],str) if x['kind']=='categorical' else type(x['value']) in (int,float))
for method,cat in ca['catalogs'].items():
 for row in cat['hypotheses']:
  family=row['id'];preds=row['predictions'];dev=ca['seed_lists'][family+':DEV'];cal=ca['seed_lists'][family+':CAL']
  sup={}
  for k in preds:
   observations=[v(g,k) for g in dev]
   if None in observations:continue
   if sigs[str(dev[0])][k]['kind']=='categorical':sup[k]=set(observations)
   else:sup[k]=(min(map(f,observations)),max(map(f,observations)))
  qinfo=ca['qualification'][method][family]
  chk(len(sup)==qinfo['support_count'] and set(preds)-set(sup)==set(qinfo['omitted_DEV']))
  scores=[]
  for g in cal:
   deviations=[F(0)];unbounded=False
   for k,t in sup.items():
    x=v(g,k)
    if x is None:unbounded=True;break
    if isinstance(t,set):
     if x not in t:unbounded=True;break
    else:
     l,u=t;xx=f(x)
     if l<=xx<=u:deviations.append(F(0))
     elif l==u:unbounded=True;break
     else:deviations.append(min(abs(xx-l),abs(xx-u))/(u-l))
   scores.append(None if unbounded else max(deviations))
  chk([str(x) if x is not None else None for x in scores]==qinfo['CAL_scores'])
  finite=sorted(x for x in scores if x is not None)
  q=finite[7] if len(finite)>=8 else None
  chk(qinfo['q']==(str(q) if q is not None else None))
  for k,pred in preds.items():
   if k not in sup or q is None:chk(pred['status']=='not_established');continue
   chk(pred['status']=='declared_bound')
   if isinstance(sup[k],set):chk(set(pred['categories'])==sup[k])
   else:
    l,u=sup[k];a,b=map(f,pred['bounds']);s=q*(u-l)
    chk(a<=l-s and b>=u+s)
    # Given outward float policy, one representable step inward cannot also enclose exact endpoint (unless exact).
    chk(a==l-s or f(math.nextafter(float(a),math.inf))>l-s)
    chk(b==u+s or f(math.nextafter(float(b),-math.inf))<u+s)
 for rec in result['records'][method]:
  group=rec['group'];chk(int(group)>=3000 and int(group) not in allseeds)
  for view,out in rec['views'].items():
   compatible=[];tested=[]
   for row in cat['hypotheses']:
    missing=False;disjoint=False
    for k,pred in row['predictions'].items():
     if view!='joint' and not k.startswith(view.replace('_',':')+':'):continue
     x=v(group,k)
     if x is None or pred['status']!='declared_bound':missing=True;continue
     if 'categories' in pred:disjoint|=x not in pred['categories']
     else:
      a,b=map(f,pred['bounds']);disjoint|=not a<=f(x)<=b
    if not disjoint:
     compatible.append(row['id'])
     if not missing:tested.append(row['id'])
   chk(sorted(compatible)==out['not_excluded']);chk(sorted(tested)==out['fully_tested'])
  z=rec['MC_joint'];U=set(rec['views']['joint']['not_excluded']);sample=rec['MC_sample_ids']
  chk(z['not_excluded']['exact_count']==len(U) and z['not_excluded']['sample_count']==sum(h in U for h in sample))
  chk(z['not_excluded']['exact_denominator']==4 and z['not_excluded']['sample_denominator']==3)
  chk(z['status']=='ABSTAIN_UNVALIDATED_OR_INCOMPLETE_DECLARATIONS' and not z['unique_class_certified'])
  for item in z['combinations']:
   ids=[h['id'] for h in cat['hypotheses'] if h['labels']['mechanism']==item['question_label'] and h['id'] in U]
   chk(item['not_excluded']['exact_count']==len(ids));chk(item['not_excluded']['sample_count']==sum(h in ids for h in sample))
ex=json.loads((p/'example_query.json').read_text());chk('truth_family' not in json.dumps(ex) and 'group' not in ex)
chk(len(ex['coordinates'])==128 and sum(c['field'] is not None for c in ex['coordinates'])==116)
chk(result['stress']['future']['future_hidden'] and result['stress']['wrong_unit_refused'])
print(json.dumps({'checks':checks,'scope':'independent rational calibration and HELD compatibility arithmetic','batteries':result['batteries'],'held_groups':24},sort_keys=True,indent=2))
