import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--summary',required=True);a=p.parse_args();j=json.loads(Path(a.results).read_text())
o={'gates':j['gates'],'summary':j['summary'],'structural_policy_info':j['structural']['policy_info'],'best_by_question':j['structural']['best_by_question'],'actual_physical_signs':{}}
for split in ('HELD','HIDDEN_BIAS'):
 o['actual_physical_signs'][split]={}
 for p0 in j['structural']['policies']:
  rr=[r['result'] for r in j['decisions'] if r['split']==split and r['policy']==p0 and r['result']['status'].startswith('FEASIBLE')]
  vals={}
  for name,ts in [('total',('Tret_total','Trg_total')),('return_local',('Tret1','Tret2','Tret3')),('RG_local',('Trg1','Trg2','Trg3'))]:
   q=[r['targets'][t] for r in rr for t in ts];vals[name]={'slots':len(q),'certified':sum(x['sign'] is not None for x in q),'wrong':sum(x['wrong'] for x in q)}
  o['actual_physical_signs'][split][p0]=vals
Path(a.summary).write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
