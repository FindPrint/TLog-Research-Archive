"""Deterministic instrument support witness, separate from fitted models."""
import argparse,itertools,importlib.util,json
from collections import Counter
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    path=Path(__file__).with_name('run.py');s=importlib.util.spec_from_file_location('s122main',path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);c=Counter()
    for gain,offset,q,jitter in itertools.product((1/1024,1,1024),(-1024,0,1024),(0.,1.),(-.75,-.25,0,.25,.75)):
        raw=offset+gain*(q+jitter*.01);val,status=m.qdecode(raw,gain,offset,.01)
        if abs(jitter)<=.25:assert val==q;c['in_support_noise']+=1
        else:assert val is None and status=='outside_declared_support';c['outside_support_noise_refusal']+=1
    for q in (0.,1.):
        assert m.qdecode(q,1,0,2)[0] is None;c['inadequate_resolution']+=1
        assert m.qdecode(float(2**60+q),1,float(2**60),.01)[0] is None;c['float_resolution_lost']+=1
    Path(a.output).write_text(json.dumps({'scope':'separate deterministic qualification; not new performance result','checks':dict(c)},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
