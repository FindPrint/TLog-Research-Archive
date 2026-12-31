from run import *
from concurrent.futures import ProcessPoolExecutor
# 8 prespecified endpoints, lower parallelism; exact measurement replay
rows=load(P/'HELD.json')
indices=[0,1,14,15,30,31,62,63]
with ProcessPoolExecutor(max_workers=2) as ex:
    replay=list(ex.map(measure,[(rows[i]['part'],rows[i]['world'],rows[i]['state']) for i in indices]))
assert replay==[rows[i] for i in indices]
dump(P/'REPLAY.json',{'n':len(replay),'indices':indices,'exact':True})
