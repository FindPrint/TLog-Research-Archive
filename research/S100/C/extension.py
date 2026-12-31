"""Secondary single D4 scale length L20, separately frozen before any data."""
from pathlib import Path
import argparse, concurrent.futures
import run as r
r.ROOT=r.P.parent/'A/extension_D4_L20/raw'
r.MODES=['META','BASE','BASE_C1','BASE_C4','BASE_29','BASE_SIGN','BASE_PAIR_SIGN']
def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=2);p.add_argument('--replay',action='store_true');ns=p.parse_args()
    cells=[(4,20,'critical','HELD',pair) for pair in range(3)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=ns.workers) as pool:
        rows=list(pool.map(r.measure,cells))
    results,pred=r.eval_models(r.load(r.P/'DEV.json'),{'EXTENSION_D4_L20':rows})
    post='_REPLAY' if ns.replay else ''
    for name,obj in [('EXTENSION_D4_L20',rows),('EXTENSION_RESULTS',results),('EXTENSION_PRED',pred)]:
        r.write(r.P/(name+post+'.json'),obj)
if __name__=='__main__':main()
