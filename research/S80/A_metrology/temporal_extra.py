"""Pre-reserve deterministic witness only; no stochastic reserve or fit."""
import json
import numpy as np
import s80a
def run():
 mon=s80a.engine();t=np.arange(768,dtype=float);p=np.column_stack((np.cos(.08*t),np.sin(.08*t),.4*np.cos(.051*t)))
 q=p.copy();q[421:]=q[421:]*-7.0+19
 n=421;d0=mon.f3_pairwise_distances_with_theiler(p[:n],theiler=9);d1=mon.f3_pairwise_distances_with_theiler(q[:n],theiler=9)
 assert np.array_equal(d0,d1)
 gap=p.copy();gap[103,0]=np.nan
 a,status=mon.f3_input(gap[:,0]);D=mon.f3_pairwise_distances_with_theiler(gap,theiler=9)
 assert status=='GAP_OR_NONFINITE' and len(a)==len(gap) and np.isnan(a[103]);assert D.shape==(0,0)
 return {'ordered_prefix_n':n,'future_suffix_modified':True,'prefix_matrix_equal_exact':True,'gap_point_index':103,'f3_input_status':status,'input_length_preserved':len(a),'gapped_cloud_distance_shape':list(D.shape),'pass':True,'scope':'Only explicit prefix call tested; computing full trajectory then truncating derived outputs is not certified. Gaps refused; no silent compaction, no interpolation.'}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
