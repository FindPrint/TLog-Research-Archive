"""Secondary, predeclared comparison to independently observed Q rather than latent target."""
import json,sys,collections,statistics
from pathlib import Path
R=json.loads(Path(sys.argv[1]).read_text());groups=collections.defaultdict(list)
for d in R['decisions']:
    groups[f"{d['split']}|q{d['q']}"].append(d)
out={}
for k,rr in sorted(groups.items()):
    a=[d for d in rr if d['measurement']['response_slope'] is not None]
    o={'groups':len(rr),'response_resolved':len(a),'response_MAE':{}}
    for m in sorted({name for d in a for name in d['predictions']}):
        errs=[abs(d['predictions'][m]-statistics.mean(d['measurement']['response_slope'])) for d in a if m in d['predictions']]
        o['response_MAE'][m]={'n':len(errs),'MAE':statistics.mean(errs)}
    out[k]=o
Path(sys.argv[2]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
