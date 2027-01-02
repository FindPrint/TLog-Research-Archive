import json,collections,argparse
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args();j=json.loads(Path(a.results).read_text())
o={'gates':j['gates'],'iid':j['iid'],'coupled':{},'spatial':{},'bands':{},'aliases':{}}
for name,rows in [('nominal',j['coupled'][:12]),('stress',j['coupled'][12:])]:
 c=collections.Counter()
 for r in rows:c.update(r['counts'])
 o['coupled'][name]=dict(c)
for name,rows in [('nominal',j['spatial'][:12]),('stress',j['spatial'][12:])]:
 ss=[r for g in rows for r in g['outcomes']]
 o['spatial'][name]={'n':len(ss),'violations':sum(not r['pass'] for r in ss),'violations_true_alpha':sum(not r['with_true_alpha'] for r in ss)}
o['bands']['n']=len(j['bands']);o['bands']['hidden_violations']=sum(not r['hidden_covered'] for r in j['bands'])
for name in ('simple','mono','sharp'):
 rr=[r[name] for r in j['bands']];o['bands'][name]={'width_mean':float(np.mean([h-l for l,h in rr])),'certified':sum(l>1 or h<1 for l,h in rr)}
for name in ('small_s','gap'):
 rr=[r for r in j['aliases'] if r['kind']==name];o['aliases'][name]={'n':len(rr),'fixed_overlap':sum(r['fixed_overlap'] for r in rr),'free_overlap':sum(r['free_overlap'] for r in rr),'guaranteed':sum(r['guaranteed'] for r in rr)}
Path(a.output).write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
