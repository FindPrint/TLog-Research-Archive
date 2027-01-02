"""Compact delivery summary from frozen evidence/statistics."""
import argparse,json
from pathlib import Path
from run import sha,dump
p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--descriptive',required=True);p.add_argument('--output',required=True);a=p.parse_args()
j=json.loads(Path(a.evidence).read_text());r=json.loads(Path(a.results).read_text());d=json.loads(Path(a.descriptive).read_text())
modes=('BASE_TIME','BASE_SPACE','BASE_MIX','BASE_MIX+29','BASE_MIX+SIGN','BASE_TIME+29',*sorted(set(r['CAL_selection'].values())))
m={k:{t:{s:{q:r['models'][k][t][s][q] for q in ('brier','accuracy','n','confusion')} for s in ('HELD','TRANSFER')} for t in ('LR','ET')} for k in modes}
out={'core_sha256':j['core_sha256'],'protocol_sha256':j['protocol_sha256'],'evidence_sha256':sha(a.evidence),'results_sha256':sha(a.results),'groups':len(j['groups']),'primary_worlds':sum(len(g['worlds']) for g in j['groups']),'clock_alias_groups':sum(g['clock_alias'] is not None for g in j['groups']),'semantic_batteries':j['semantic_batteries'],'actual_batteries':j['actual_batteries'],'slots':j['semantic_batteries']*29,'gates':r['gates'],'CAL_selection':r['CAL_selection'],'models':m,'clock':d['clock'],'physical_direct':d['direct']}
dump(a.output,out)
