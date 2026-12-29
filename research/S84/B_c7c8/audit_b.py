"""Independent arithmetic and decision audit of S84-B JSON, without importing run_b."""
import json, pathlib, math, hashlib
import numpy as np
from scipy.stats import binomtest
B=pathlib.Path(__file__).resolve().parent
R=json.loads((B/'results.json').read_text()); C=json.loads((B/'calibration.json').read_text())
D=json.loads((B/'held_decisions.json').read_text()); V=json.loads((B/'dev_checks.json').read_text())
contexts=('iid','ar','ma','drift','gap','irregular')
alts=('null','variance','level','slope','memory','oscillation')
modes=('U','O','F','M','R','W')
checks=0
def req(v):
 global checks
 assert v
 checks+=1
for line in (B/'PRE_HELD.sha256').read_text().splitlines():
 sha,file=line.split(None,1); req(hashlib.sha256((B/file.strip()).read_bytes()).hexdigest()==sha)
req(len(D)==len(contexts)*(160+5*64)==R['total_groups'])
req(len({(r['context'],r['alt'],r['i']) for r in D})==len(D))
for d in D:
 for m in modes:
  q=d[m]
  p=(1+sum(s>=q['score'] for s in C[d['context']][m]['max_scores']))/200
  req(q['p']==p);req(q['reject']==(p<=.05))
  f=[t for t in q['horizon_first_hits'] if t is not None]
  req(q['first_hit']==(min(f) if f else None))
  req(q['reject']==bool(f)); req(q['pre_alert']==bool(f and min(f)<144));req(q['post_detect']==bool(f and min(f)>=144))
  req(all(0<=t<224 for t in f))
for ctx in list(contexts)+['all']:
 for alt in alts:
  d=[x for x in D if x['alt']==alt and (ctx=='all' or x['context']==ctx)]
  for m in modes:
   r=R['summary'][ctx][alt][m]; n=len(d); req(n==r['n'])
   for k,key in [('reject','reject'),('post_detect','post_detect'),('pre_alert','pre_alert')]:
    req(sum(x[m][k] for x in d)==r[key])
   req(r['rate']==r['reject']/n);req(r['post_rate']==r['post_detect']/n)
   for i,h in enumerate(r['horizons']):
    o=[x[m]['horizon_first_hits'][i] for x in d]
    req(h['reject']==sum(t is not None for t in o));req(h['pre_alert']==sum(t is not None and t<144 for t in o));req(h['post_detect']==sum(t is not None and t>=144 for t in o))
for k,alt,ma,mb,metric in [('U-M','null','U','M','reject'),('F-M','null','F','M','reject'),('O-M','null','O','M','reject'),('M-R level','level','M','R','post_detect')]:
 d=[int(x[ma][metric])-int(x[mb][metric]) for x in D if x['alt']==alt];pos=d.count(1);neg=d.count(-1);r=R['contrasts'][k]
 req(r['delta']==sum(d)/len(d));req(r['positive']==pos);req(r['negative']==neg);req(r['p_mcnemar']==(binomtest(pos,pos+neg).pvalue if pos+neg else 1.))
last=0
for i,k in enumerate(sorted(R['contrasts'],key=lambda z:R['contrasts'][z]['p_mcnemar'])):
 r=R['contrasts'][k];last=max(last,min(1,r['p_mcnemar']*(len(R['contrasts'])-i)));req(last==r['p_holm'])
g=R['gates'];s=R['summary'];n=s['all']['null']['M'];v=s['all']['variance']['M'];c=R['contrasts']
req(g['G1']==(n['rate']<=.05 and n['ci95'][1]<=.075 and all(s[z]['null']['M']['ci95'][1]<=.12 for z in contexts)))
req(g['G2']==(c['U-M']['delta']>=.03 and c['U-M']['ci95'][0]>0))
req(g['G3']==(c['F-M']['delta']>=.01 and c['F-M']['ci95'][0]>0))
req(g['G4']==(v['post_rate']>=.75 and v['post_ci95'][0]>=.60 and g['G1']))
req(g['G5']==(c['M-R level']['ci95'][0]>=-.05))
req(g['G6'] and g['G7']);req(R['adopt']==all(g.values()))
req(all(x['max_error']<2e-10 for x in R['engine_held']))
req(sum(x['pairs'] for x in R['aliases'])==192)
req(sum(x['decisions_identical'] for x in R['aliases'])==1152)
print(f'{checks} independent checks (JSON, rank, first hits, counts, contrasts and gates); no physical claim.')
