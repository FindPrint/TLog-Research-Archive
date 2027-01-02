#!/usr/bin/env python3
"""DEV-only structural qualification of author tracks; not an outcome model."""
import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[v]='1'
import argparse,gzip,hashlib,json,re
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,default=HERE.parent/'private/droplet_dev');p.add_argument('--out',type=Path,default=HERE/'droplet_qualification.json');a=p.parse_args()
 split=json.loads((HERE/'droplet_split.json').read_text()); names=sorted(n for g in split.values() for n in g['DEV'])
 assert set(x.name for x in a.raw.glob('*.gz'))==set(names)
 rows=[]
 dt={'0540':1.677,'0776':1.600,'0886':1.746,'0535':1.255,'0860':1.607,'1124':2.021}
 for n in names:
  file=a.raw/n; blob=file.read_bytes(); v=np.loadtxt(gzip.decompress(blob).splitlines()); d=3 if n.startswith('33') else 2
  assert v.ndim==2 and v.shape[1]==d+2 and np.isfinite(v).all()
  t=v[:,d]; ids=v[:,d+1]; assert np.all(t==np.rint(t)) and np.all(ids==np.rint(ids))
  R=int(n.rsplit('-',1)[-1].split('.')[0])/100; x=v[:,:d]; hull=x[ConvexHull(x).vertices]; diameter=float(pdist(hull).max())
  keys=np.column_stack([ids,t]); unique=np.unique(keys,axis=0)
  lengths=[]; maximal=[]; gap=0
  for id in np.unique(ids):
   f=np.sort(t[ids==id]); lengths.append(len(f)); dif=np.diff(f); gap+=int(np.count_nonzero(dif>1)); splits=np.split(f,np.flatnonzero(dif!=1)+1);maximal.append(max(map(len,splits)))
  rows.append({'file':n,'sha256':hashlib.sha256(blob).hexdigest(),'bytes':len(blob),'dim_observed':d,'dt_s':dt[n[12:16]] if False else dt.get(n.rsplit('-',1)[-1].split('.')[0],3.0),'R_um':R,'rows':len(v),'tracks':len(lengths),'frames':len(np.unique(t)),'diameter_um_if_declared_units':diameter,'diameter_limit_um':2*R+2.16,'geometry_pass':diameter<=2*R+2.16,'duplicate_track_frame_rows':len(v)-len(unique),'gaps_within_ids':gap,'max_contiguous_track':int(max(maximal)),'tracks_contiguous_at_least_30_frames':int(sum(k>=30 for k in maximal))})
 result={'source_scope':'DEV-only geometry and support, no target scores, HELD files not read','rows':rows,'all_geometry_pass':all(r['geometry_pass'] for r in rows),'all_integer_no_duplicates':all(not r['duplicate_track_frame_rows'] for r in rows),'held_not_downloaded':8}
 a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('Geometry',sum(r['geometry_pass'] for r in rows),'/',len(rows),'DEV support',[(r['file'],round(r['diameter_um_if_declared_units'],3),r['tracks_contiguous_at_least_30_frames']) for r in rows])
if __name__=='__main__':main()
