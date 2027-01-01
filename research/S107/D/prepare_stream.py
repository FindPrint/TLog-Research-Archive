"""Scheduling-only variant of study.prepare: exact output order, wait for ranges."""
import sys,time
from concurrent.futures import ProcessPoolExecutor,as_completed
import study as s
mode=sys.argv[1]; recs=s.load(s.LOC/'qualified.json')
recs=[r for r in recs if (s.split(int(r[1:r.index('_')]))=='HELD')==(mode=='held')]
remaining=set(recs);results={};deadline=time.monotonic()+900
with ProcessPoolExecutor(max_workers=2) as ex:
    jobs={}
    while remaining or jobs:
        ready=[r for r in recs if r in remaining and all((s.WAV/f'{r}_{t}.bin').exists() and (s.WAV/f'{r}_{t}.bin').stat().st_size==20736 for t in [20,60,100])]
        for r in ready:
            jobs[ex.submit(s.compute,r)]=r;remaining.remove(r)
        for j in list(jobs):
            if j.done():
                r,rows=j.result();assert r==jobs.pop(j);results[r]=rows
                if len(results)%6==0:print('features',len(results),'/',len(recs),flush=True)
        if time.monotonic()>deadline:raise TimeoutError('download/features incomplete')
        if remaining or jobs:time.sleep(.5)
rows=[r for rec in recs for r in results[rec]]
s.dump(s.LOC/f'features_{mode}.json',rows)
print('finished feature rows',len(rows),flush=True)
