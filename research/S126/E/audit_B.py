#!/usr/bin/env python3
"""Independent S126-B ledger: no campaign functions imported."""
import argparse,json,math
from pathlib import Path
from collections import defaultdict
ap=argparse.ArgumentParser();ap.add_argument('--B',type=Path,required=True);a=ap.parse_args()
p=a.B/'private/first';j=json.loads((a.B/'public/results.json').read_text())
ledger=json.loads((p/'ledger.json').read_text());mc=json.loads((p/'mc_ledger.json').read_text())
checks=0
def chk(x):
 global checks
 assert x
 checks+=1
def equal(a,b):return a is None and b is None if a is None or b is None else abs(a-b)<=2e-14
def probabilities(ids,w):
 norm=sum(w[i] for i in ids)
 return [w[i]/norm if i in ids and norm else (1/6 if not norm else 0) for i in range(6)]
def brier(p,y):return None if y==6 else sum((v-int(i==y))**2 for i,v in enumerate(p))
def mean(x):return math.fsum(x)/len(x) if x else None
group=defaultdict(list);mcgroup=defaultdict(list)
draws={(r['stress'],r['g']):r['counts'] for r in mc if r['action']=='none' and r['proposal']=='row' and r['n']==16}
centers=j['center']; R=j['radius']+.05
for row in ledger:
 ok=[[abs(a-b)<=R for a,b in zip(c,row['x'])] for c in centers]
 ini=[i for i,k in enumerate(ok) if k[0] and k[1]]
 hit=[i for i in ini if draws[row['stress'],row['g']][i]]
 action=row['action'];attempt=action=='fixed' or action=='simple' and len(ini)>1 or action=='mc16' and len(hit)>1
 miss=attempt and row['stress']=='missing'
 fin=[i for i in ini if ok[i][2]] if attempt and not miss else ini
 y=row['y'];w=j['weights'][row['weight']]
 chk(row['initial']==ini and row['final']==fin)
 chk(row['attempt']==attempt and row['missing']==miss)
 chk(row['out_of_catalog']==(not fin))
 chk(row['cover']==(y<6 and y in fin))
 chk(row['conditional_singleton']==(len(fin)==1 and attempt and not miss))
 chk(row['naive_wrong']==(y<6 and len(fin)==1 and y not in fin))
 chk(row['comparisons']==88+(len(ini) if attempt and not miss else 0))
 chk(row['planning']==(16 if action=='mc16' else 0))
 chk(row['null_overlap_count']==sum(k[3] for k in ok))
 pr=probabilities(fin,w);chk(all(equal(x,y) for x,y in zip(pr,row['p'])))
 chk(equal(brier(pr,y),row['brier']))
 group[":".join(row[k] for k in ('stress','action','weight'))].append(row)
for row in mc:
 w=j['weights']['duplicate0' if row['proposal']=='row' else 'uniform'];ct=row['counts'];n=row['n'];s=row['survivors']
 y=row['y'];chk(sum(ct)==n)
 hits=[i for i in s if ct[i]>0]
 ex=[w[i]/sum(w) if i in s else 0 for i in range(6)]
 em=[ct[i]/n if i in s else 0 for i in range(6)]
 chk(all(equal(x,y) for x,y in zip(ex,row['exact'])))
 chk(all(equal(x,y) for x,y in zip(em,row['empirical'])))
 chk(row['missed']==len(s)-len(hits) and row['complete']==(len(hits)==len(s)))
 chk(row['zero_hit']==(not hits))
 chk(row['naive_false_single']==(y<6 and len(hits)==1 and y not in hits))
 chk(equal(max(abs(x-y) for x,y in zip(ex,em)),row['maxerr']))
 chk(equal(brier(probabilities(s,ct),y),row['brier']))
 mcgroup[":".join(str(row[k]) for k in ('stress','action','proposal','n'))].append(row)
for k,R in group.items():
 s=j['summary'][k];sc=[x['brier'] for x in R if x['brier'] is not None];n=len(R)
 chk(s['n']==n and equal(s['brier'],mean(sc)))
 chk(equal(s['coverage'],sum(x['cover'] for x in R)/n if sc else None))
 chk(equal(s['mean_cost'],2+sum(x['attempt'] for x in R)/n))
 for a,b in [('ood','out_of_catalog'),('singleton','conditional_singleton'),('naive_wrong','naive_wrong'),('missing','missing')]:chk(s[a]==sum(x[b] for x in R))
 chk(equal(s['mean_comparisons'],mean([x['comparisons'] for x in R])))
 chk(equal(s['mean_planning'],mean([x['planning'] for x in R])))
for k,R in mcgroup.items():
 s=j['mc'][k];chk(len(R)==s['n'])
 chk(equal(s['brier'],mean([x['brier'] for x in R if x['brier'] is not None])))
 chk(s['any_miss']==sum(x['missed']>0 for x in R) and s['total_missed']==sum(x['missed'] for x in R))
 chk(s['naive_false_single']==sum(x['naive_false_single'] for x in R))
 chk(s['zero_hit']==sum(x['zero_hit'] for x in R))
 chk(equal(s['maxerr'],max(x['maxerr'] for x in R)) and equal(s['mean_maxerr'],mean([x['maxerr'] for x in R])))
print(json.dumps({'checks':checks,'ledger_rows':len(ledger),'MC_rows':len(mc),'summary_cells':len(group),'MC_cells':len(mcgroup),'scope':'independent ledger arithmetic, no generator re-fit'},sort_keys=True,indent=2))
