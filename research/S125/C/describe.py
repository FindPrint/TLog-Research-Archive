"""Secondary descriptive analysis; no refit or confirmatory gate."""
import argparse,json,math
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from run import FIELDS,AVAILABLE,FAMILIES
p=argparse.ArgumentParser();p.add_argument('--measures',required=True);p.add_argument('--output',required=True);a=p.parse_args()
rows=json.loads(Path(a.measures).read_text())['rows']
def number(q):
    v=q['value']
    return v if q['status'] in AVAILABLE and isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v) else None
out={}
for split in ('HELD','TRANSFER'):
    for model in sorted({r['model'] for r in rows if r['split']==split}):
        for world in sorted({r['world'] for r in rows if r['split']==split}):
            rr=[r for r in rows if (r['split'],r['model'],r['world'])==(split,model,world)]
            d={}
            for f in FIELDS:
                stats=Counter()
                for r in rr:
                    x=r['views']['0|128']['fields'][f];y=r['views']['2|128']['fields'][f]
                    xx=number(x);yy=number(y)
                    if xx is not None and yy is not None:
                        stats['paired_numeric']+=1
                        tol=32*np.spacing(max(abs(xx),abs(yy)))
                        if abs(yy-xx)<=tol:stats['unresolved_change']+=1
                        else:stats['up' if yy>xx else 'down']+=1
                        if f in ('TwoNN','LevinaBickel','CorrelationD2','InformationD1'):
                            stats['sign4_flip']+=int(np.sign(xx-4)!=np.sign(yy-4))
                    elif isinstance(x['value'],str) and isinstance(y['value'],str) and x['status'] in AVAILABLE and y['status'] in AVAILABLE:
                        stats['paired_category']+=1;stats['category_changed']+=int(x['value']!=y['value'])
                    else:stats['unpaired']+=1
                d[f]=dict(stats)
            out[f'{split}|{model}|{world}']=d
# CSD vs matched controls: model-level independent pairs, baseline drift, lag, variance.
comparison={}
for split in ('HELD','TRANSFER'):
    for model in sorted({r['model'] for r in rows if r['split']==split}):
        rr=[r for r in rows if r['split']==split and r['model']==model]
        for world in sorted(set(r['world'] for r in rr)):
            s=[r for r in rr if r['world']==world]
            d={}
            for feat in ('variance','lag1','ar1_rate','ar2_rate','spectral_peak_freq'):
                x=[(r['views']['0|128']['direct'][feat],r['views']['2|128']['direct'][feat]) for r in s]
                z=[b-a for a,b in x if a is not None and b is not None]
                d[feat]={'n':len(z),'median_change':float(np.median(z)) if z else None,'increase':sum(v>0 for v in z)}
            comparison[f'{model}|{world}']=d
Path(a.output).write_text(json.dumps({'scope':'descriptive only, no tests or adoption; no averaging across anchors','responses':out,'direct_comparison':comparison},indent=2,sort_keys=True)+'\n')
