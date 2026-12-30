"""Post-run serialization adapter only. Frozen run.py and all predictions unchanged.

The original summary returns numpy.int64 in changes_of_sign. The standard
json encoder rejects this scalar although the metric is already computed.
No scientific calculation, training, thresholds, or predictions are altered.
"""
import argparse, hashlib, json
import numpy as np
import run
from pathlib import Path

def encode_scalar(x):
    if isinstance(x,np.generic): return x.item()
    raise TypeError(type(x).__name__)

def js(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False,default=encode_scalar)+'\n'

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['summarize','replay','held'])
    args=p.parse_args()
    run.js=js
    H=run.HERE
    if args.mode in ('replay','held'):
        # Replay uses original main including digest checks. For an independent
        # reproduction from preheld, 'held' runs original frozen generation.
        import sys
        sys.argv=[str(H/'run.py'),args.mode]
        run.main()
    else:
        seal=json.loads((H/'PREHELD_SHA256.json').read_text())
        assert all(hashlib.sha256((H/k).read_bytes()).hexdigest()==v for k,v in seal.items())
        files=['held.json','predictions.json']
        before={f:hashlib.sha256((H/f).read_bytes()).hexdigest() for f in files}
        data=json.loads((H/'held.json').read_text());pred=json.loads((H/'predictions.json').read_text());pre=json.loads((H/'preheld.json').read_text())
        summary=run.summarize(data,pred,pre['cut'])
        (H/'results.json').write_text(js(summary))
        after={f:hashlib.sha256((H/f).read_bytes()).hexdigest() for f in files}
        assert before==after
        (H/'SERIALIZATION_ADAPTER.json').write_text(js({'original_error':'TypeError: Object of type int64 is not JSON serializable','frozen_file_hashes_verified':True,'scientific_calculation_change':False,'unchanged_archive_inputs':before,'conversion':'np.generic.item() only'}))
if __name__=='__main__':main()
