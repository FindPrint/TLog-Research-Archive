#!/usr/bin/env python3
"""Independent S122-D exact source, endpoint events, Gaussian integral and reporting check."""
import argparse,csv,hashlib,io,json,math,zipfile,collections
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.stats import norm
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=HERE.parent/'private/membrane_supp.zip');p.add_argument('--replay',type=Path,default=HERE.parent/'private/replay.json');p.add_argument('--out',type=Path,default=HERE/'replay_verification.json');a=p.parse_args()
 C=collections.Counter()
 def ck(k,b): C[k]+=1;assert b,k
 h=lambda b:hashlib.sha256(b).hexdigest()
 result=(HERE/'results.json').read_bytes();ck('exact_replay',result==a.replay.read_bytes());r=json.loads(result)
 raw=a.source.read_bytes();ck('source_sha',h(raw)==json.loads((HERE/'protocol.json').read_text())['source_sha256'])
 lookup={}
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for n in z.namelist():
   cond='phase' if 'PhaseSep' in n else n.rsplit('_',1)[-1].split('.')[0];rows=list(csv.reader(z.read(n).decode().splitlines()));s=19
   i=1
   # Layout: 3 blank rows before block1 then fixed 12 data rows +2 blank per block.
   while s+11<len(rows):
    if not any(rows[s]):break
    b=rows[s:s+12];trim=lambda v:[x for x in v if x.strip()]
    x,y=[np.asarray(trim(b[j]),float) for j in (9,10)]
    idx=0 if cond=='phase' else 1
    lookup[(cond,i)]={'xy':np.stack((x,y),axis=1),'id':trim(b[idx])[0],'scale':float(trim(b[idx+1])[0]),'fps':float(trim(b[idx+2])[0])}
    i+=1;s+=14
 ck('50_blocks',len(lookup)==50)
 for o in r['rows']:
  d=lookup[(o['condition'],o['block'])];xy=d['xy'];n=len(xy);fps=d['fps'];scale=d['scale'];x=xy*scale
  ck('id_and_fps',d['id']==o['id'] and fps==o['fps'] and scale==o['um_per_px'])
  ck('raw_xy_hash',h(xy.astype('<f8').tobytes())==o['sha256_xy_px'])
  ck('split_and_n',o['split']==('DEV' if o['block']%2 else 'HELD') and n==o['n_frames'])
  if not o['status'].startswith('QUALIFIED'):
   ck('refusal_has_no_metrics','lags' not in o);continue
  for lag,z in o['lags'].items():
   k=z['lag_frames'];ck('integer_lag',k==int(math.floor(float(lag)*fps+.5)))
   for label,seg in [('prefix',x[:n//2]),('suffix',x[n//2:])]:
    delta=seg[k:]-seg[:-k]; mean=np.mean(delta,axis=0); centered=np.cov(delta,rowvar=False,bias=True);msd=float(np.mean(np.einsum('ij,ij->i',delta,delta)))
    a1=z[label];ck('counts',len(delta)==a1['n_pairs']);ck('MSD',np.isclose(msd,a1['MSD_um2'],rtol=1e-13,atol=1e-14));ck('mean_cov',np.allclose(mean,a1['mean_um']) and np.allclose(centered,a1['covariance_um2']))
    for radius in (.22,.44,.88):
     rad=str(radius); val={'radial':np.count_nonzero(np.linalg.norm(delta,axis=1)<=radius)/len(delta),'x+':np.count_nonzero(delta[:,0]>radius)/len(delta),'x-':np.count_nonzero(delta[:,0]<-radius)/len(delta),'y+':np.count_nonzero(delta[:,1]>radius)/len(delta),'y-':np.count_nonzero(delta[:,1]<-radius)/len(delta)}
     other=z['prediction']['empirical'][rad] if label=='prefix' else z['suffix_events'][rad]
     # Compare radial boundary with protocol squared-norm inequality, truly equal in all retained cells.
     ck('observed_events',val==other)
     if label=='prefix':
      g=z['prediction']['Gaussian_full'][rad];iso=z['prediction']['Gaussian_iso'][rad]
      ck('Gaussian_iso_radial',abs(iso['radial']-(1-math.exp(-radius**2/msd)))<1e-14)
      for j,key in enumerate(('x','y')):
       sd=math.sqrt(centered[j,j]);ck('Gaussian_signed',abs(g[key+'+']-norm.sf(radius,loc=mean[j],scale=sd))<1e-13 and abs(g[key+'-']-norm.cdf(-radius,loc=mean[j],scale=sd))<1e-13)
      if g['radial'] is not None:
       # Alternate integration variable y=radius*sin(theta), smooth physical disk boundary.
       var=centered[1,1];sy=math.sqrt(var);cond_sigma=math.sqrt(centered[0,0]-centered[0,1]**2/var)
       def integrand(th):
        y=radius*math.sin(th);bound=radius*math.cos(th);cm=mean[0]+centered[0,1]/var*(y-mean[1])
        return radius*math.cos(th)*norm.pdf(y,loc=mean[1],scale=sy)*(norm.cdf(bound,loc=cm,scale=cond_sigma)-norm.cdf(-bound,loc=cm,scale=cond_sigma))
       val2,e=quad(integrand,-math.pi/2,math.pi/2,epsabs=1e-10,epsrel=1e-8,limit=200)
       ck('Gaussian_disk_independent_y_theta',abs(g['radial']-val2)<2e-7)
 ev=r['prediction_evaluation']; ck('held_qualified_count',ev['HELD_qualified']==15); ck('dev_qualified_count',ev['DEV_qualified']==17)
 for k,s in ev['summary'].items():
  for m,val in s['MAE'].items():
   ck('macro_equal_GUV_weight',abs(val-float(np.mean([g['MAE'][m][k] for g in ev['per_GUV'] if g['MAE'][m][k] is not None])))<1e-14)
 result_out={'assertions':sum(C.values()),'checks':dict(C),'all_exact':True,'source_sha256':h(raw),'results_sha256':h(result),'results_bytes':len(result),'scope':'independent source parser, frame endpoints, alternate Gaussian integral and equal-GUV aggregation; no physical characterization or uncertainty bound'}
 a.out.write_text(json.dumps(result_out,indent=2,sort_keys=True)+'\n');print(result_out['assertions'],'checks')
if __name__=='__main__':main()
