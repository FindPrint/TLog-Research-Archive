"""Descriptive difference between matched classes; not a confirmatory selector."""
import json,gzip
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
groups=[json.loads(gzip.decompress(x.read_bytes())) for x in sorted((p/'worlds'/'HELD').glob('*.json.gz'))]
def num(o):return o['value'] if o['status'].startswith('AVAILABLE') and isinstance(o['value'],(float,int)) else None
out={}
for m in sorted({g['mechanism'] for g in groups}):
    out[m]={}
    for w in ('48','96','144'):
        out[m][w]={}
        for name in sorted(groups[0]['views']['0'][w]['geometry']):
            d=[];a=[];b=[]
            for g in groups:
                if g['mechanism']!=m:continue
                x=num(g['views']['0'][w]['geometry'][name]);y=num(g['views']['1'][w]['geometry'][name])
                if x is not None and y is not None:a.append(x);b.append(y);d.append(y-x)
            out[m][w][name]={'paired':len(d),'up':sum(v>0 for v in d),'down':sum(v<0 for v in d),'equal':sum(v==0 for v in d),'median_class0':float(np.median(a)) if a else None,'median_class1':float(np.median(b)) if b else None,'median_paired_difference':float(np.median(d)) if d else None}
(p/'descriptive.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
