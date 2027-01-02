#!/usr/bin/env python3
"""Independent vectorized exact integer track-frame join, replay and source hashes."""
import argparse,gzip,hashlib,json,collections
from pathlib import Path
import numpy as np
from scipy.stats import chi2
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--dev',type=Path,default=HERE.parent/'private/droplet_dev');p.add_argument('--held',type=Path,default=HERE.parent/'private/droplet_held');p.add_argument('--replay',type=Path,default=HERE.parent/'private');p.add_argument('--out',type=Path,default=HERE/'replay_verification.json');a=p.parse_args()
 files={}; C=collections.Counter()
 def c(k,b): C[k]+=1;assert b,k
 for n in ('granular_qualification','droplet_qualification','droplet_R1'):
  pub=n+'_results.json' if n=='droplet_R1' else n+'.json'; replay=n+'_replay.json'
  b=(HERE/pub).read_bytes(); d=(a.replay/replay).read_bytes(); c('exact_replay',b==d);files[pub]={'sha256':sha(b),'bytes':len(b)}
 r=json.loads((HERE/'droplet_R1_results.json').read_bytes());p2=json.loads((HERE/'droplet_R1_protocol.json').read_text())
 per=[]
 for o in r['rows']:
  pth=(a.dev if o['split']=='DEV' else a.held)/o['file']; blob=pth.read_bytes();c('source_integrity',sha(blob)==o['sha256'])
  v=np.loadtxt(gzip.decompress(blob).splitlines()); ids,t=v[:,4].astype(np.int64),v[:,3].astype(np.int64)
  # independent join key: stride > frame range + 120, offset frame min, safe for all source IDs.
  stride=int(t.max()-t.min()+121);key=(ids-ids.min())*stride+t-t.min();ordr=np.argsort(key);keys=key[ordr];c('unique_integer_keys',len(keys)==len(np.unique(keys)))
  mid=(int(t.min())+int(t.max()))//2; c('same_cutoff',mid==o['cutoff_frame'])
  errors=[]
  for lag,rr in o['lags'].items():
   n=int(round(rr['actual_lag_s']/o['dt_s']));target=keys+n;j=np.searchsorted(keys,target);valid=np.flatnonzero(j<len(keys));q=valid[keys[j[valid]]==target[valid]]
   i1,i2=ordr[q],ordr[j[q]]
   c('exact_id_frame_pairs',np.all(ids[i1]==ids[i2]) and np.all(t[i2]-t[i1]==n))
   for part,ok in [('first',(t[i1]<=mid)&(t[i2]<=mid)),('second',(t[i1]>mid)&(t[i2]>mid))]:
    dx=v[i2[ok],:3]-v[i1[ok],:3];sq=np.sum(dx**2,axis=1);s=rr[part]
    c('pair_count',len(sq)==s['pairs']);c('MSD_direct',np.isclose(np.mean(sq),s['MSD_um2'],rtol=1e-13,atol=1e-13))
    for radius in (.2,.4,.8):
     rate=float(np.mean(sq<=radius*radius));c('return_direct',rate==s['return_endpoint_rate'][str(radius)])
   for radius in (.2,.4,.8):
    ep=rr['first']['return_endpoint_rate'][str(radius)];g=chi2.cdf(3*radius**2/rr['first']['MSD_um2'],3)
    c('prefix_only_gaussian',np.isclose(g,rr['predicted_return']['Gaussian'][str(radius)],rtol=1e-15,atol=1e-15));c('prefix_only_empirical',ep==rr['predicted_return']['empirical_prefix'][str(radius)])
  if o['split']=='HELD':
   per.append({m:np.mean([v['absolute_error'][m][str(s)] for v in o['lags'].values() for s in (.2,.4,.8)]) for m in ('Gaussian','empirical_prefix')})
 for m in ('Gaussian','empirical_prefix'):c('macro_droplet_equal_weight',float(np.mean([x[m] for x in per]))==r['summary']['macro_MAE'][m])
 c('held4_not_pseudoreps',len(per)==4)
 c('technical_guard_zero_impact',(a.replay/'droplet_R1_results_R0.json').read_bytes()==(HERE/'droplet_R1_results.json').read_bytes())
 result={'checks':dict(C),'assertions':sum(C.values()),'files':files,'all_exact':True,'R0_corrected_identical':True}
 a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result['assertions'],'checks')
if __name__=='__main__':main()
