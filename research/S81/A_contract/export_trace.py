"""Trace post-HELD, sans changer le code ni les modèles gelés."""
import gzip
import json
from pathlib import Path
import numpy as np
from s81a import records, load

def export(fitpath, outfile):
    fit=load(fitpath)
    lines=[]
    for isnull,count in [(False,128),(True,64)]:
        for row in records("held",count,isnull):
            out=dict(row)
            out["truth_null"]=isnull
            out["logits"]=[]
            for hi in range(3):
                m=fit["models"][f'{row["w"]}-{hi}']
                out["logits"].append(float(np.array(row["features"])@np.array(m["coef"])+m["intercept"]))
            lines.append(json.dumps(out,sort_keys=True,separators=(",",":")))
    Path(outfile).write_bytes(gzip.compress(("\n".join(lines)+"\n").encode(),mtime=0))

if __name__=="__main__":
    import sys
    export("fit.json",sys.argv[1] if len(sys.argv)>1 else "trace.jsonl.gz")
