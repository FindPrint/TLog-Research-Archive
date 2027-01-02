"""Independent raw-source provenance, padding and return-score check; aggregate-only."""
from pathlib import Path
from collections import defaultdict
import numpy as np,json,gzip,re,hashlib
from scipy.io import loadmat
from scipy.special import ndtr
P=Path(__file__).resolve().parent.parent.parent/'D'
spec=json.loads((P/'public/PROTOCOL_D.json').read_text());inv=json.loads((P/'public/SOURCE_INVENTORY.json').read_text());r0=json.loads((P/'public/results.json').read_text());r1=json.loads((P/'public/results_R1_exploratory.json').read_text());N=0
def ck(x):
 global N
 assert x
 N+=1
def near(x,y):ck(np.allclose(x,y,rtol=1e-10,atol=1e-11))
stats=defaultdict(list);trim=0;total=0;tracks=0;dev_refused=0
lags=np.array(spec['seconds']);h=spec['return_box_halfwidth_um']
for f in inv:
 name=f['path'];a=(P/'source_local'/name).read_bytes();ck(len(a)==f['size']);ck(hashlib.sha1(b'blob '+str(len(a)).encode()+b'\0'+a).hexdigest()==f['git_blob_sha1'])
 d=re.search(r'exp_(\d{8})',name)[1];fps=int(re.search(r'_(\d+)fps',name)[1])
 if d==spec['pilot_excluded']:continue
 tracks+=1
 with gzip.open(P/'source_local'/name,'rb') as fp:mat=loadmat(fp,squeeze_me=True)
 x=np.array([mat[s] for s in 'xyz']).T*1e6;total+=len(x)
 split='DEV' if d in spec['dev_dates'] else 'HELD';ck(d in spec['dev_dates']+spec['held_dates'])
 if split=='DEV' and np.any(x[:,0]==0):dev_refused+=1
 end=len(x)
 while end and not np.any(x[end-1]):end-=1
 trim+=len(x)-end;ck(end>0);ck(np.any(x[end-1]));ck(np.all(x[end:]==0))
 x=x[:end];ck(np.isfinite(x).all());ck(not np.any(x[:,0]==0))
 cut=int(.4*len(x));a,b=x[:cut],x[cut:]
 ks=np.rint(lags*fps).astype(int);near(ks/fps,lags)
 for label,cols in [('Z',[2]),('XY',[0,1]),('XYZ',[0,1,2])]:
  def measure(arr,k):
   dx=arr[k:,cols]-arr[:-k,cols];prob=(np.max(abs(dx),axis=1)<=h)
   return prob.mean(),np.std(dx,axis=0),int(np.sum(prob))
  aa=[measure(a,k) for k in ks];bb=[measure(b,k) for k in ks[3:]];obs=np.array([v[0] for v in bb]);base=aa[0][0]
  std=aa[0][1];gg=np.prod(2*ndtr(h/(std[None,:]*np.sqrt(lags[3:,None]/lags[0])))-1,axis=1)
  pp=base*(lags[3:]/lags[0])**(-2)
  small=all(v[2]>=20 and h<=.5*np.min(v[1]) for v in bb)
  stats[split,label,d].append((np.mean(abs(gg-obs)),np.mean(abs(pp-obs)),small))
ck(trim==315802);ck(total==1803957);ck(tracks==7);ck(dev_refused==4)
for split in ('DEV','HELD'):
 for lab in ('Z','XY','XYZ'):
  g=[np.mean(v,axis=0) for (s,l,d),v in stats.items() if s==split and l==lab];v=np.mean(g,axis=0);key=split+'_'+lab;ck(len(g)==3)
  near(v[:2],[r1['summary'][key]['group_mean'][k] for k in ('Gaussian_mae','R4_power_mae')]);near(v[2],r1['summary'][key]['group_mean']['small_box'])
  if split=='HELD':
   near(v[:2],[r0['summary'][key]['group_mean'][k] for k in ('Gaussian_mae','R4_power_mae')]);ck(v[2]==0)
print(json.dumps({'assertions':N,'source_assets':len(inv),'analysis_tracks':tracks,'raw_positions':total,'trimmed_terminal_only':trim,'scope':'Raw source local verification; aggregate output only, no independent physical transition evidence.'},indent=2))
