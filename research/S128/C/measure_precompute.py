"""Secondary non-deterministic timing of shared planning mask setup."""
import argparse,json,time
from pathlib import Path
from run import CONTEXTS,STRESS,precompute
p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();out={}
for cx in CONTEXTS+STRESS:
    t=time.perf_counter_ns();z=precompute(cx);out[cx]=(time.perf_counter_ns()-t)/1e6
Path(a.output).write_text(json.dumps({'scope':'secondary actual measured shared mask construction wall time, not included in primary per-policy timing','ms_by_context':out},sort_keys=True,indent=2)+'\n')
