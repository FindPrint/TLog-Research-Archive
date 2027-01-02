import pathlib,sys,json,gzip,re,hashlib
import numpy as np
from scipy.io import loadmat
from scipy.special import erf
from collections import defaultdict
here=pathlib.Path(__file__).resolve().parent
source=pathlib.Path(sys.argv[1]); output=pathlib.Path(sys.argv[2])
p=json.loads((here/'PROTOCOL_D.json').read_text())
lags=np.array(p['seconds']); h=p['return_box_halfwidth_um']
data=defaultdict(list); meta=defaultdict(int); nchecks=0
for a in json.loads((here/'SOURCE_INVENTORY.json').read_text()):
 name=a['path']; date=re.search(r'exp_(\d{8})',name)[1]; fps=int(re.search(r'_(\d+)fps',name)[1])
 if date==p['pilot_excluded']:continue
 if date in p['dev_dates']: split='DEV'
 else: assert date in p['held_dates'];split='HELD'
 b=(source/name).read_bytes(); assert len(b)==a['size'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha1']; nchecks+=1
 with gzip.open(source/name,'rb') as f: j=loadmat(f,squeeze_me=True)
 x=np.column_stack([j[s] for s in 'xyz'])*1e6
 meta[split+'_tracks']+=1
 meta[split+'_points']+=len(x)
 # Exploratory, after R0 reserve: exclude only contiguous terminal exact XYZ-zero rows.
 nz=np.flatnonzero(np.any(x!=0,axis=1))
 if len(nz):
  end=int(nz[-1])+1
  if end<len(x):
   assert np.all(x[end:]==0)
   meta[split+'_trimmed_terminal_rows']+=len(x)-end
   x=x[:end]
 if len(x)<4096 or not np.isfinite(x).all() or np.any(x[:,0]==0):
  meta[split+'_refused']+=1;continue
 cut=int(.4*len(x)); cal=x[:cut]; ev=x[cut:]
 assert not np.shares_memory(cal,ev);nchecks+=1
 ks=np.rint(lags*fps).astype(int);assert np.allclose(ks/fps,lags);nchecks+=1
 def stat(y,k,ind):
  dx=y[k:,ind]-y[:-k,ind]
  count=int((np.abs(dx)<=h).all(1).sum())
  std=dx.std(0)
  return count/len(dx),count,std,float((dx**2).sum(1).mean())
 for label,ind in [('Z',[2]),('XY',[0,1]),('XYZ',[0,1,2])]:
  ca=[stat(cal,k,ind) for k in ks]; va=[stat(ev,k,ind) for k in ks]
  if not all(np.all(s[2]>0) for s in ca+va):
   meta[split+'_refused_projection']+=1;continue
  q=len(ind); base=ca[0][0]
  if base==0 or min(v[0] for v in ca[:3])<=0:meta[split+'_refused_projection']+=1;continue
  slope=float(-np.polyfit(np.log(lags[:3]/lags[0]),np.log([v[0] for v in ca[:3]]),1)[0])
  real=np.array([v[0] for v in va[3:]])
  pred={'Gaussian':np.array([np.prod(erf(h/(np.sqrt(2)*ca[0][2]*np.sqrt(t/lags[0])))) for t in lags[3:]]),
        'q_power':base*(lags[3:]/lags[0])**(-q/2),
        'R4_power':base*(lags[3:]/lags[0])**(-2),
        'free_power':base*(lags[3:]/lags[0])**(-slope)}
  assert all(np.isfinite(v).all() and np.all(v>0) for v in pred.values()); nchecks+=1
  valid=all(v[1]>=20 for v in va[3:])
  small=valid and all(h<=.5*np.min(v[2]) for v in va[3:])
  meta[split+'_valid_log_'+label]+=valid;meta[split+'_small_box_'+label]+=small
  row={'observed_prob':real.tolist(),'fit_slope':slope,'log_valid':bool(valid),'small_box':bool(small)}
  for key,pp in pred.items():
   row[key+'_mae']=float(np.mean(np.abs(pp-real)))
   row[key+'_logmae']=float(np.mean(np.abs(np.log(pp)-np.log(real)))) if valid else None
  if valid:row['observed_slope']=float(-np.polyfit(np.log(lags[3:]),np.log(real),1)[0])
  row['msd_slope']=float(np.polyfit(np.log(lags[3:]),np.log([v[3] for v in va[3:]]),1)[0])
  data[split,label,date].append(row)
def aggregate(rows):
 keys=set.intersection(*(set(r) for r in rows))
 out={}
 for key in sorted(keys):
  good=[r[key] for r in rows if r[key] is not None]
  if good:out[key]=np.mean(good,axis=0).tolist()
 return out
summary={}
for split in ('DEV','HELD'):
 for label in ('Z','XY','XYZ'):
  groups=[aggregate(rows) for (s,l,d),rows in data.items() if (s,l)==(split,label)]
  if groups: summary[split+'_'+label]={'groups':len(groups),'group_mean':aggregate(groups)}
result={'protocol_sha256':hashlib.sha256((here/'PROTOCOL_D.json').read_bytes()).hexdigest(),'counts':dict(meta),'assertions':nchecks,'summary':summary,'notes':'R1 exploratory after R0 reserve, terminal exact XYZ zero suffix removed only; no raw or track/date-specific statistics exported; no external cohort or R calibration.'}
output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
