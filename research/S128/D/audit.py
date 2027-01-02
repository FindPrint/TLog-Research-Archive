#!/usr/bin/env python3
"""Independent calibration, set geometry and paired-family audit; no run.py import."""
import argparse,hashlib,json,math,sys
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);a=p.parse_args()
R=a.run
cal=json.loads((R/'calibration.json').read_text());ledger=json.loads((R/'ledger.json').read_text())
res=json.loads((R/'results.json').read_text());signatures=json.loads((R/'signatures.json').read_text())
checks=0
H=['H0','H1','H2','H3']; roles=['axis','target','control','flux']; scales=['micro','macro']
def chk(v):
 global checks
 assert v
 checks+=1
def frac(x):return F.from_float(x) if type(x) is float else F(x)
def close(a,b):return math.isclose(a,b,rel_tol=3e-13,abs_tol=2e-14)
def vector(row,method):
 out={}
 for i,scale in enumerate(scales):
  d={r:row[i][j] for j,r in enumerate(roles)}
  if method.startswith('CORRECTED'):d['target']-=d['axis'];d['flux']-=d['control']
  for r,x in d.items():
   if method.endswith('ALL') or r in ('target','flux'):out[f'{r}:{scale}']=x
 return out
def out_bound(x,r):
 a,b=frac(x)-frac(r),frac(x)+frac(r);l,u=float(a),float(b)
 if frac(l)>a:l=math.nextafter(l,-math.inf)
 if frac(u)<b:u=math.nextafter(u,math.inf)
 return l,u
for method,models in cal['info'].items():
 for mode,groups in models.items():
  for h,record in groups.items():
   keys=record['keys'];dev=cal['offline_groups'][h]['DEV'];cl=cal['offline_groups'][h]['CAL']
   chk(len(dev)==20 and len(cl)==39);ds=[vector(x,method) for x in dev];cs=[vector(x,method) for x in cl]
   mu=[math.fsum(x[k] for x in ds)/20 for k in keys]
   sd=[math.sqrt(math.fsum((x[k]-m)**2 for x in ds)/19) for k,m in zip(keys,mu)]
   for x,y,u,v in zip(mu,record['mu'],sd,record['sd']):chk(close(x,y) and close(u,v))
   scores=[[abs(x[k]-m)/s for k,m,s in zip(keys,mu,sd)] for x in cs]
   for x,y in zip(scores,record['scores']):chk(all(close(i,j) for i,j in zip(x,y)))
   q=[sorted(max(x) for x in scores)[35]]*len(keys) if mode=='joint' else [sorted(x[i] for x in scores)[35] for i in range(len(keys))]
   for x,y in zip(q,record['q']):chk(close(x,y))
   for i,k in enumerate(keys):
    chk(record['bounds'][k]==list(out_bound(record['mu'][i],record['q'][i]*record['sd'][i])))
chk(hashlib.sha256((R/'calibration.json').read_bytes()).hexdigest()==res['calibration_sha256'])
def model(method,mode):
 if mode=='fixed':return cal['fixed']
 return {h:x['bounds'] for h,x in cal['info'][method][mode].items()}
group=defaultdict(list);pairs={}
for r in ledger:
 method,mode=r['method'],r['calibration'];scenario=r['scenario'];vals=r['values'];truth=r['truth'];bb=model(method,mode)
 obs={}
 for k,x in vals.items():
  radius=.04 if method.startswith('CORRECTED') and k.split(':')[0] in ('target','flux') else .02
  obs[k]=out_bound(x,radius);lo,hi=map(frac,obs[k]);chk(lo<=frac(r['pre_instrument'][k])<=hi)
 # Compare exact closed interval intersections and full containment.
 possible=[];contained=[]
 if scenario=='declared_swap':possible=H[:]
 else:
  for h in H:
   overlaps=[];contains=[]
   for k,(l,u) in obs.items():
    a,b=bb[h][k]
    overlaps.append(frac(l)<=frac(b) and frac(a)<=frac(u))
    contains.append(frac(a)<=frac(l) and frac(u)<=frac(b))
   if all(overlaps):possible.append(h)
   if all(contains):contained.append(h)
 chk(r['possible']==possible and r['contained']==contained)
 chk(r['unknown']==(H if scenario=='declared_swap' else []))
 chk(r['outside']==sorted(set(H)-set(possible)))
 chk(r['robust']==(contained if mode=='fixed' else []))
 chk(r['stat_contained']==(contained if mode!='fixed' else []))
 chk(r['point_covered']==all(frac(bb[truth][k][0])<=frac(x)<=frac(bb[truth][k][1]) for k,x in vals.items()))
 legacy_possible=[h for h in H if all(max(obs[k][0],bb[h][k][0])<=min(obs[k][1],bb[h][k][1]) for k in vals)]
 chk(r['mc_unknown']==int('H3' in legacy_possible))
 key=(r['group'],method,mode)
 if scenario=='nominal':pairs[key]=r
 if scenario=='hidden_alias':
  orig=pairs[key]
  chk(int(orig['truth'][1])^3==int(truth[1]))
  for k in ('values','pre_instrument','possible','contained','robust','unknown','outside','mc_status','mc_sample_ids','mc_unknown'):chk(orig[k]==r[k])
 group[':'.join((scenario,method,mode))].append(r)
for key,rr in group.items():
 x=res['aggregate'][key]
 chk(x['n']==len(rr)==160)
 for name,fun in [('point_covered',lambda r:r['point_covered']),('truth_possible',lambda r:r['truth'] in r['possible']),
 ('truth_contained',lambda r:r['truth'] in r['contained']),('truth_robust',lambda r:r['truth'] in r['robust']),
 ('wrong_robust',lambda r:bool(r['robust']) and r['truth'] not in r['robust']),
 ('singleton_correct',lambda r:r['possible']==[r['truth']]),('singleton_wrong',lambda r:len(r['possible'])==1 and r['possible']!=[r['truth']]),
 ('ambiguous',lambda r:len(r['possible'])>1),('unknown',lambda r:bool(r['unknown'])),('out_of_catalog',lambda r:not r['possible']),
 ('unknown_membership',lambda r:r['mc_unknown']>0)]:chk(x[name]==sum(fun(r) for r in rr))
chk(len(ledger)==res['inverse_requests']==8640 and len(pairs)==1440)
paired={(r['scenario'],r['group'],r['method'],r['calibration']):r for r in ledger}
for key,r in paired.items():
 if key[-1]!='marginal':continue
 j=paired[(*key[:-1],'joint')]
 chk(set(r['possible'])<=set(j['possible']) and set(r['contained'])<=set(j['contained']))
 chk(not r['point_covered'] or j['point_covered'])
g=res['aggregate']
chk(res['gates']['G1']==(g['nominal:CORRECTED:joint']['point_covered']>=136 and g['nominal:CORRECTED:joint']['point_covered']>=g['nominal:CORRECTED:marginal']['point_covered']))
chk(res['gates']['G2']==(g['frame_shift:CORRECTED:joint']['truth_possible']>=136 and g['frame_shift:CORRECTED:joint']['truth_possible']-g['frame_shift:RAW_ALL:joint']['truth_possible']>=32))
chk(res['gates']['G3'] and res['gates']['G4'] and res['gates']['G5'])
# Independent 29 fields accounting and response classifications.
count=Counter()
for row in signatures:
 fields=row['fields'];chk(set(fields)=={'nominal_raw','transfer_raw','nominal_corrected','transfer_corrected','hidden_alias_raw'})
 chk(fields['hidden_alias_raw']==fields['nominal_raw'])
 chk(all(len(f)==29 for f in fields.values()))
 for kind,a,b in [('raw','nominal_raw','transfer_raw'),('corrected','nominal_corrected','transfer_corrected')]:
  for name in fields[a]:
   x,y=fields[a][name],fields[b][name]
   chk((x['kind'],x['unit'],x['quantity_type'])==(y['kind'],y['unit'],y['quantity_type']))
   if not x['status'].startswith('AVAILABLE') or not y['status'].startswith('AVAILABLE'):count[kind+'_unavailable']+=1
   elif x['kind']=='categorical':count[kind+('_category_equal' if x['value']==y['value'] else '_category_changed')]+=1
   else:
    u=float(x['value']);v=float(y['value']);count[kind+('_numeric_equal32ulp' if abs(u-v)<=32*max(math.ulp(u),math.ulp(v)) else '_numeric_changed')]+=1
chk(dict(count)==res['signature_responses'])
chk(res['signature_batteries']==len(signatures)*5==320 and res['field_slots']==320*29)
# For each forced singleton on the alias pair, at most one can be true.
forced_correct=forced_pairs=0
for key,r in pairs.items():
 if len(r['possible'])==1:
  forced_pairs+=1;forced_correct+=int(r['possible'][0]==r['truth'])+int(r['possible'][0]==H[int(r['truth'][1])^3])
chk(forced_correct<=forced_pairs)
print(json.dumps(dict(checks=checks,rows=len(ledger),calibration_cells=32,aggregate_cells=len(group),identical_alias_pairs=len(pairs),forced_singleton_pairs=forced_pairs,forced_correct_across_pairs=forced_correct,signature_batteries=320,scope='independent synthetic ledger and exact geometry audit'),sort_keys=True,indent=2))
