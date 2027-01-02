"""Descriptive family/field rankings and calibrated signed profiles."""
import argparse,json,collections
from pathlib import Path
from run import dump,sha,FAMILIES,FIELDS,WORLDS
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());R=json.loads(Path(a.results).read_text());out={'evidence_sha':sha(a.evidence),'results_sha':sha(a.results),'counts':{},'models':{},'families':{},'individuals':{},'cascade':{}}
 out['counts']={'groups':len(E['groups']),'semantic_requests':E['semantic_requests'],'actual_calls':E['actual_calls'],'field_status':dict(collections.Counter(f['status'] for g in E['groups'] for w in g['worlds'] for ep in w['epochs'] for row in ep for b in [row['TIME29'],*row['MIX29'].values()] for f in b['fields'].values())),'battery_status':dict(collections.Counter(b['status'] for g in E['groups'] for w in g['worlds'] for ep in w['epochs'] for row in ep for b in [row['TIME29'],*row['MIX29'].values()]))}
 for t in ('LR','ET'):
  for key in ('models','families','individuals'):
   modes=[z for z in R['variants'] if z.startswith({'models':'BASE_','families':'FAM_','individuals':'IND_'}[key])]
   out[key][t]={z:{'CAL_Brier':R['variants'][z][t]['CAL']['brier'],'HELD_Brier':R['variants'][z][t]['HELD']['brier'],'HELD_accuracy':R['variants'][z][t]['HELD']['accuracy']} for z in modes}
 out['CAL_selected_family']=R['CAL_selected_family'];out['gates']=R['gates']
 ca=R['cascade'];out['cascade']['calibration']={k:ca[k] for k in ('eligible_slots','all_slots','cal_scores','cal_rank','threshold')}
 for world in WORLDS:
  rows=[r for r in ca['held'] if r['world']==world];d=collections.Counter();by=collections.defaultdict(collections.Counter)
  for r in rows:
   d['alerted_groups']+=bool(r['alerts']);d['alerts']+=len(r['alerts']);d['raw_oppositions']+=len(r['raw_oppositions']);d['qualified_oppositions']+=len(r['oppositions'])
   d['raw_algebraic_oppositions']+=sum(v[-1] for v in r['raw_oppositions']);d['qualified_algebraic_oppositions']+=sum(v[-1] for v in r['oppositions'])
   for f,k,j,sign in r['first']:by['first_scale'][str(j)]+=1;by['first_flux'][f]+=1
   for f,k,j,sign in r['alerts']:by['signed_field'][f+'|'+k+'|'+str(j)+'|'+str(sign)]+=1
   for f,j,A,B,sa,sb,dep in r['oppositions']:by['qualified_pairs'][f+'|'+str(j)+'|'+A+'|'+B+'|'+str(sa)+'|'+str(sb)]+=1
  out['cascade'][world]={'counts':dict(d),'details':{k:dict(v) for k,v in by.items()}}
 dump(a.output,out)
if __name__=='__main__':main()
