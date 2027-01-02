"""Check interval-set oracle, conservation and exact replay independently of estimator."""
import argparse, json, itertools, collections, hashlib, random
from pathlib import Path
from campaign_R1 import CAT,QUESTIONS,worlds,COST
def main():
 p=argparse.ArgumentParser();p.add_argument('--private',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 checks=collections.Counter()
 def test(x,name):
  checks[name]+=1
  assert x,name
 def pred(q,h):
  aa,bb,c,g=CAT[h]
  return 12*({'axis':c,'target':aa+bb,'control':aa+bb+g,'flux':aa+bb,'repeat':aa+bb,'cadence':aa+bb*g,'independent':aa,'reference':bb,'system_do':2*aa+bb,'instrument_do':aa+2*bb}[q])
 held=None
 for cohort,seed,n in [('DEV',1191301,48),('HELD',1191399,240)]:
  for fn in ('rows.json','summary.json'):
   test((a.private/cohort/fn).read_bytes()==(a.private/('replay_'+cohort)/fn).read_bytes(),'byte_replay')
  data=json.loads((a.private/cohort/'rows.json').read_text());ws=worlds(seed,n)
  if cohort=='HELD':held=data
  test(len(data)==24*n,'count')
  for row in data:
   w=ws[row['group']]
   ids=set(CAT)
   def apply(q,y):
    return {h for h in ids if max(pred(q,h)-1,y-1)<=min(pred(q,h)+1,y+1)}
   for q in ('axis','target','control','flux'):
    if q=='axis' and w['scenario']=='masked':continue
    y=pred(q,w['truth'])*( -1 if q=='axis' and w['scenario']=='wrong_context' else 1)+w['noise'][q]
    ids=apply(q,y)
   test(ids==set(row['initial']),'initial_exact_set')
   actualcost=24
   for t in row['trace']:
    q=t['query']
    y=pred(q,w['truth'])+w['noise'][q]
    if w['scenario']=='hidden_bias':y+=12 if q=='independent' else -12 if q=='reference' else 0
    test(y==t['value'],'observation_recomputed')
    ids=apply(q,y);test(ids==set(t['ids']),'exact_trace_set')
    actualcost+=COST[q]
    test(t['cost']<=row['budget'],'trace_budget')
    test(row['intervention_available'] or not q.endswith('_do'),'intervention_permission')
   test(ids==set(row['remaining']),'terminal_exact_set')
   test(actualcost==row['acquisition_cost'],'acquisition_cost')
   test(actualcost+row['query_eval_cost']==row['cost']<=row['budget'],'total_cost')
   for j,q in enumerate(QUESTIONS):
    labs=sorted({CAT[h][j] for h in ids});truth=CAT[w['truth']][j];f=row['questions'][q]
    test(f['labels']==labs,'labels')
    test(f['correct_singleton']==(labs==[truth]),'correct')
    test(f['false_singleton']==(len(labs)==1 and labs!=[truth]),'false')
   if w['scenario'] in ('nominal','masked'):test(w['truth'] in ids,'nominal_coverage')
 # paired cost contrast, same worlds nominal and hidden only.
 rng=random.Random(1191902)
 def ci(vals):
  draws=sorted(sum(rng.choice(vals) for _ in vals)/len(vals) for _ in range(2000))
  return {'mean':sum(vals)/len(vals),'descriptive_bootstrap95':[draws[50],draws[1949]]}
 lookup={(r['group'],r['budget'],r['intervention_available'],r['policy']):r for r in held}
 boot={}
 for sc in ('nominal','masked','hidden_bias','wrong_context'):
  for b in (240,480,960):
   for intervention in (False,True):
    vals=[lookup[(i,b,intervention,'minimax')]['cost']-lookup[(i,b,intervention,'fixed')]['cost'] for i in range(240) if i%4==('nominal','masked','wrong_context','hidden_bias').index(sc)]
    boot[f'{sc}|{b}|{intervention}']=ci(vals)
 out={'assertions':sum(checks.values()),'counts':dict(checks),'paired_cost_differences_minimax_minus_fixed':boot,'bootstrap_scope':'descriptive post-analysis paired groups, not preregistered gate'}
 a.output.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':main()
