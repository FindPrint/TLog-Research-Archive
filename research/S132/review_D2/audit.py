"""Independent recalculation of all non-overlap return screens; no track outputs."""
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np,json,gzip,re,hashlib
from scipy.io import loadmat
P=Path(__file__).resolve().parent.parent.parent;D=P/'D';Q=P/'D2/public'
p=json.loads((Q/'PROTOCOL_D2.json').read_text());p0=json.loads((Q/'PILOT_CHOICE.json').read_text());r=json.loads((Q/'results_D2_R1.json').read_text());N=0
def ck(x):
 global N
 assert x
 N+=1
def near(a,b):ck(np.allclose(a,b,rtol=1e-10,atol=1e-11))
counts=defaultdict(Counter);values=defaultdict(list)
for s in json.loads((Q/'SOURCE_INVENTORY.json').read_text()):
 name=s['path'];date=re.search(r'exp_(\d{8})',name)[1];fps=int(re.search(r'_(\d+)fps',name)[1])
 if date==p['pilot_excluded']:continue
 split='DEV' if date in p0['dev_dates'] else 'HELD'
 with gzip.open(D/'source_local'/name,'rb') as f:m=loadmat(f,squeeze_me=True)
 x=np.array([m[k] for k in 'xyz']).T*1e6;nz=np.nonzero(np.any(x!=0,axis=1))[0];x=x[:nz[-1]+1];cut=int(.4*len(x));cal=x[:cut];blocks=np.array_split(x[cut:],8)
 def diff(a,k):
  j=np.arange(k,len(a),k+1);return a[j]-a[j-k]
 lags=np.array(p['lags_seconds']);ks=np.rint(lags*fps).astype(int)
 for lab,ix in [('Z',[2]),('XY',[0,1]),('XYZ',[0,1,2])]:
  # Explicit reshape by complete blocks of k+1 rows gives independent endpoint displacement construction.
  ds=[]
  for k in ks:
   ds.append(np.concatenate([a[:len(a)//(k+1)*(k+1),:][:,ix].reshape(-1,k+1,len(ix))[:,-1,:]-a[:len(a)//(k+1)*(k+1),:][:,ix].reshape(-1,k+1,len(ix))[:,0,:] for a in blocks]))
  for h in p['half_width_um']:
   z=counts[split,lab,str(h)];ps=[];qualified=[];emp=[]
   for i,(d,k) in enumerate(zip(ds,ks)):
    hits=int(np.sum(np.max(abs(d),axis=1)<=h));sd=np.std(d,axis=0,ddof=1);x0=diff(cal,k)[:,ix]
    p0_hat=float(np.mean(np.max(abs(x0),axis=1)<=h));ps.append(hits/len(d));emp.append(p0_hat)
    good=hits>=20;small=h<=.5*np.min(sd);rr=h>=.04;gate=bool(good and small and rr)
    z['cells']+=1;z['count']+=good;z['small']+=small;z['resolution_screen']+=rr;z['small_and_count']+=bool(good and small);z['all_three']+=gate
    if i>=3:z['long_cells']+=1;z['long_all_three']+=gate
    qualified.append(gate)
   z['tracks']+=1
   if min(ps[3:])>0:
    sl=-np.diff(np.log(ps[3:]))/np.diff(np.log(lags[3:]));z['long_slope_nonzero']+=1
    if all(qualified[3:]):z['all_long_slope_support']+=1;z['plateau_screen']+=bool(np.ptp(sl)<=.25)
   values[split,lab,str(h),date].append(np.r_[ps,np.mean(np.abs(np.array(ps)[3:]-np.array(emp)[3:]))])
for k,z in counts.items():
 ref=r['summary']['|'.join(k)]
 for c,v in z.items():ck(ref['gates'].get(c,0)==v)
 g=[np.mean(v,axis=0) for a,v in values.items() if a[:3]==k];v=np.mean(g,axis=0)
 for i in range(7):near(v[i],ref['date_mean'][f'p{i}'])
 near(v[-1],ref['date_mean']['empirical_mae'])
print(json.dumps({'assertions':N,'cell_count':sum(v['cells'] for v in counts.values()),'held_all_three':sum(v['all_three'] for k,v in counts.items() if k[0]=='HELD'),'held_plateau':sum(v['plateau_screen'] for k,v in counts.items() if k[0]=='HELD'),'scope':'Independent non-overlap endpoints, gate counts, aggregate return rates and empirical comparator. No per-track outputs.'},indent=2))
