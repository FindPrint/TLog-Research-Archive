"""Independent aggregate review of S133-B, uses source data locally only."""
import sys, json, hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
root=Path(sys.argv[1]); pub=root/'public'; src=root/'source_local'
protocol=json.loads((pub/'protocol.json').read_text())
manifest=json.loads((pub/'source_inventory.json').read_text())
results=json.loads((pub/'results.json').read_text())
assert hashlib.sha256((pub/'protocol.json').read_bytes()).hexdigest()==results['protocol_sha256']
checks=1
stats=defaultdict(list); counts=defaultdict(int)
for cfg,entry in zip(protocol['files'],manifest):
    assert cfg['name']==entry['name'];checks+=1
    p=src/cfg['name'];assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256'];checks+=1
    v=np.loadtxt(p);f=v[:,3].astype('int64');i=v[:,4].astype('int64');x=v[:,:3]
    counts[cfg['split']+'_rows']+=len(f)
    counts[cfg['split']+'_particles_sum']+=len(set(i))
    lo=f.min();hi=f.max()+1
    cut=lo+(2*(hi-lo))//5
    edges=[cut+((hi-cut)*j)//8 for j in range(9)]
    # Independent block grouping then segment length and prefix-local exact endpoints.
    c=[defaultdict(lambda: [0,0]) for w in protocol['width_um']]
    for left,right in zip(edges[:-1],edges[1:]):
        z=np.flatnonzero((f>=left)&(f<right))
        ord=np.lexsort((f[z],i[z]));z=z[ord];ff=f[z];ii=i[z];xx=x[z]
        breaks=np.r_[0,np.flatnonzero((np.diff(ii)!=0)|(np.diff(ff)!=1))+1,len(z)]
        lengths=np.diff(breaks)
        for lag in protocol['lags_frames']:
            # If a run has L frames, floor(L/(lag+1)) disjoint endpoint pairs.
            n=int(np.sum(lengths//(lag+1)))
            if not n:continue
            chosen=np.flatnonzero(lengths>=lag+1)
            a=np.concatenate([np.arange(breaks[j],breaks[j+1]-lag,lag+1) for j in chosen])
            assert len(a)==n and np.all(ff[a+lag]-ff[a]==lag) and np.all(ii[a+lag]==ii[a]);checks+=3
            maxdisp=np.max(np.abs(xx[a+lag]-xx[a]),axis=1)
            for k,w in enumerate(protocol['width_um']):
                c[k][lag][0]+=n;c[k][lag][1]+=int(np.count_nonzero(maxdisp<=w))
    for w,tot in zip(protocol['width_um'],c):
        for lag,(n,k) in tot.items():
            stats[(cfg['split'],w,f'p_{lag}')].append(k/n)
            stats[(cfg['split'],w,f'pairs_{lag}')].append(n)
            stats[(cfg['split'],w,f'hits_{lag}')].append(k)
for key,v in counts.items():
    assert v==results['counts'][key];checks+=1
for (split,w,k),values in stats.items():
    actual=results['summary'][f'{split}|{w}']['aggregate'][k]
    assert actual['groups_available']==len(values);checks+=1
    assert abs(actual['mean']-np.mean(values))<max(1e-13,abs(actual['mean'])*1e-13);checks+=1
print(json.dumps(dict(assertions=checks,aggregate_cells=len(stats),raw_included=False,status='PASS'),indent=2))
