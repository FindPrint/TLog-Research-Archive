"""S121-A finite-level extension only: same generator/gates, new m7/m8 seeds."""
import collections
import numpy as np
import generate as base

def graph_data_extension():
    out={}
    for m in (7,8):
        coords,edges=base.gasket(m);V=len(coords);nbr=[[] for _ in range(V)]
        for i,j in edges:nbr[i].append(j);nbr[j].append(i)
        deg=np.array([len(x) for x in nbr],np.int64);assert np.all((deg==2)|(deg==4))
        tab=np.empty((V,8),np.int64)
        for i,N in enumerate(nbr):N=sorted(N);tab[i]=N+[i]*(8-len(N))
        dist=np.full(V,-1,np.int64);dist[0]=0;q=collections.deque([0])
        while q:
            i=q.popleft()
            for j in nbr[i]:
                if dist[j]<0:dist[j]=dist[i]+1;q.append(j)
        assert np.all(dist>=0)
        out[f'gasket_m{m}']={'coords':coords,'edges':edges,'deg':deg,'dist0':dist,'tables':{'symmetric':tab}}
    return out
base.CONDITIONS={f'gasket_m{m}_k{k}':(f'gasket_m{m}',k,'corner','symmetric') for m in (7,8) for k in (1,2,3,4)}
base.graph_data=graph_data_extension
if __name__=='__main__':base.main()
