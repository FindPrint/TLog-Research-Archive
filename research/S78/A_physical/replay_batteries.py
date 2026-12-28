"""Recalculate fixed two physical traces per configuration, all three supports; no model fit."""
from s78a import BASE,DEFAULT_MONO,initmono,trace,load,dump
from read_archive import files
from concurrent.futures import ProcessPoolExecutor
import argparse,json
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument('--mono',default=str(DEFAULT_MONO));q=p.parse_args()
 rows=load(BASE/'DEV.json')+load(BASE/'HELD.json')
 expected={r['member']:r for r in rows if (r['e'],r['s'],r['r']) in [(1,1,1),(4,3,3)]}
 bags=[]
 for cfg in sorted(set(r['config'] for r in rows)):
  for n,b in files(BASE/f'raw/modified_{cfg}.7z'):
   if n in expected:bags.append((cfg,n,b))
 assert len(bags)==len(expected)==12
 with ProcessPoolExecutor(max_workers=1,initializer=initmono,initargs=(q.mono,)) as ex:
  for r in ex.map(trace,bags):assert r==expected[r['member']],r['member']
 print(json.dumps({'trace_exact':12,'batteries_exact':36,'worker_count_original':2,'worker_count_replay':1,'passed':True}))
