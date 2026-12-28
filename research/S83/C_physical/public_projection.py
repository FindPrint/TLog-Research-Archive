"""Public projection excludes exact vendor endpoint VB labels (license unspecified).
Run only after source analysis; neither refits nor changes scientific outputs.
"""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).parent);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
def read(q):return json.loads(q.read_text())
def write(q,data):
    q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
def redact(z):
    """Only exact source target values are removed. Counts, models and derived values are kept."""
    if isinstance(z,list):return [redact(x) for x in z]
    if isinstance(z,dict):return {k:redact(v) for k,v in z.items() if k!='vb_mm'}
    return z
for split in ['dev','held']:
    for name in ['measurements','predictions']:
        source=read(a.root/split/(name+'.json'));projected=redact(source)
        write(a.out/split/(name+'.public.json'),projected)
        def check_no_label(v):
            if isinstance(v,dict):
                assert 'vb_mm' not in v
                for x in v.values():check_no_label(x)
            elif isinstance(v,list):
                for x in v:check_no_label(x)
        check_no_label(projected)
print('4 redacted projections; exact endpoint labels removed')
