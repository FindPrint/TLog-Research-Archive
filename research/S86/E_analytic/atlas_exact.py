"""Exact analytical witnesses for dimensional maps; units of ln(2)."""
from fractions import Fraction as Q
import csv
import json
from pathlib import Path
from itertools import product

ROOT = Path(__file__).resolve().parent
DIMS = sorted(set(map(Q,range(1,11))) | {Q(7,2),Q(15,4),Q(17,4),Q(9,2)})
REFS = list(map(Q,range(1,11)))
HORIZONS = {"micro": 1, "meso": 2, "macro": 4}
def tension(d, r, e):
    """Tension divided by ln(2), n=2**e."""
    return (d-r)*e

def main():
    count=0
    rows=[]
    for d,r,(h,e) in product(DIMS,REFS,HORIZONS.items()):
        t=tension(d,r,e)
        assert (t>0)-(t<0)==(d>r)-(d<r)
        assert tension(d,r,2*e)==2*t
        assert tension(d,r,e+1)-t==d-r
        rows.append([str(d),str(r),h,e,2**e,str(t)])
        count+=3
    with (ROOT/'atlas_exact.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['D','reference','horizon','log2_scale','ratio','T_over_ln2']);w.writerows(rows)
    # Changing reference is exactly an additive shift, independent of D.
    for d1,d2,r1,r2,e in product(DIMS,DIMS,REFS,REFS,HORIZONS.values()):
        assert tension(d1,r1,e)-tension(d1,r2,e)==tension(d2,r1,e)-tension(d2,r2,e)
        assert tension(d1,r1,e)-tension(d2,r1,e)==e*(d1-d2)
        count+=2
    # Free intercept or a learned offset hides all reference choices.
    for d,r,e in product(DIMS,REFS,HORIZONS.values()):
        c=Q(7,5); b=Q(3,2)
        y=c*(d-4)*e+b*e
        assert y==c*(d-r)*e+(b+c*(r-4))*e
        count+=1
    # Path integral over log-scale: different ordered paths, same integral.
    trajectories=[
        ('constant4',[Q(4)]*4),
        ('up_down',[Q(2),Q(6),Q(6),Q(2)]),
        ('down_up',[Q(6),Q(2),Q(2),Q(6)]),
        ('ascending',[Q(1),Q(3),Q(5),Q(7)]),
    ]
    results={}
    for name,ds in trajectories:
        ts=[tension(d,Q(4),1) for d in ds]
        cumul=[sum(ts[:i+1],Q(0)) for i in range(4)]
        assert cumul[-1]==0
        results[name]={'D':list(map(str,ds)),'local_tension':list(map(str,ts)),'cumulative_tension':list(map(str,cumul))}
        count+=1
    assert len({tuple(x['cumulative_tension']) for x in results.values()})==len(results)
    count+=1
    # The map rows for n at fixed geometry cannot identify any reference
    # from a free-scale-factor observation (n=number of repeated acquisitions).
    for d in DIMS:
        for r in REFS:
            for e in HORIZONS.values():
                # Doubling acquisition replicates changes score but not geometry.
                assert tension(d,r,e+1)-tension(d,r,e)==d-r
                count+=1
    (ROOT/'results.json').write_text(json.dumps({'exact_assertions':count,'map_cells':len(rows),'dimensions':list(map(str,DIMS)),'references':list(map(str,REFS)),'horizons_log2_ratio':HORIZONS,'paths':results,'units':'ln(2)','physical_data':False},indent=2)+'\n')

if __name__=='__main__': main()
