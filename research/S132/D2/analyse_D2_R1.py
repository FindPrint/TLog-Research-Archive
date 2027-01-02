from pathlib import Path
import json,sys,hashlib,re,gzip,itertools
from collections import defaultdict,Counter
import numpy as np
from scipy.io import loadmat
from scipy.special import erf
from numpy.polynomial.legendre import leggauss
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'PROTOCOL_D2.json').read_text());p0=json.loads((HERE/'PILOT_CHOICE.json').read_text())
lags=np.array(P['lags_seconds']); widths=np.array(P['half_width_um']); source=Path(sys.argv[1]); output=Path(sys.argv[2])
counts=Counter(); records=defaultdict(list); gate=defaultdict(Counter); nchecks=0
grid={}
for q in (1,2,3):
 for n in (32,48):
  s,w=leggauss(n); grid[q,n]=(np.stack(np.meshgrid(*([s]*q),indexing='ij'),-1).reshape(-1,q),np.prod(np.stack(np.meshgrid(*([w]*q),indexing='ij'),-1),axis=-1).ravel())
def box_integral(mean,cov,h,n):
 q=len(mean);sd=np.sqrt(np.diag(cov)); corr=cov/sd[:,None]/sd[None,:]; L=np.linalg.cholesky(corr)
 v,w=grid[q,n]
 # Standardized rectangular bounds; omitted tails <= 2*q*Phi(-9).
 low=np.maximum((-h-mean)/sd,-9.);high=np.minimum((h-mean)/sd,9.)
 if np.any(low>=high):return 0.
 half=(high-low)/2
 delta=v*half+(low+high)/2
 y=np.linalg.solve(L,delta.T).T
 return float(np.prod(half)*np.dot(w,np.exp(-.5*np.sum(y*y,axis=1)))/(np.prod(np.diag(L))*(2*np.pi)**(q/2)))
def disp(x,k):
 i=np.arange(0,len(x)-k,k+1);j=i+k
 assert np.all(i[1:]>j[:-1])
 return x[j]-x[i]
def ag(rows):
 allkeys=set.intersection(*(set(r) for r in rows));out={}
 for k in sorted(allkeys):
  z=[r[k] for r in rows if r[k] is not None]
  if z:out[k]=float(np.mean(z))
 return out
for a in json.loads((HERE/'SOURCE_INVENTORY.json').read_text()):
 name=a['path'];date=re.search(r'exp_(\d{8})',name)[1];fps=int(re.search(r'_(\d+)fps',name)[1])
 if date==P['pilot_excluded']:continue
 split='DEV' if date in p0['dev_dates'] else 'HELD';assert date in p0['dev_dates']+p0['held_dates']
 b=(source/name).read_bytes(); assert len(b)==a['size'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha1'];nchecks+=1
 with gzip.open(source/name,'rb') as f:j=loadmat(f,squeeze_me=True)
 x=np.column_stack([j[k] for k in 'xyz'])*1e6; counts[split+'_raw_points']+=len(x)
 nz=np.flatnonzero(np.any(x!=0,axis=1))
 if len(nz):
  end=int(nz[-1])+1;assert np.all(x[end:]==0)
  counts[split+'_trimmed']+=len(x)-end;x=x[:end]
 if len(x)<4096 or not np.isfinite(x).all() or np.any(x[:,0]==0):counts[split+'_refused']+=1;continue
 counts[split+'_tracks']+=1
 cut=int(.4*len(x));cal=x[:cut];val=x[cut:];blocks=np.array_split(val,8)
 assert sum(len(v) for v in blocks)==len(val) and not np.shares_memory(cal,val);nchecks+=1
 ks=np.rint(lags*fps).astype(int);assert np.allclose(ks/fps,lags);nchecks+=1
 dc=[disp(cal,int(k)) for k in ks]; dv=[[disp(v,int(k)) for v in blocks] for k in ks]
 for label,idx in [('Z',[2]),('XY',[0,1]),('XYZ',[0,1,2])]:
  q=len(idx); initial=dc[0][:,idx];mu=initial.mean(0);cov=np.atleast_2d(np.cov(initial,rowvar=False,ddof=1))
  allv=[np.concatenate(v)[:,idx] for v in dv]; std=[np.std(v,axis=0,ddof=1) for v in allv]
  for h in widths:
   y=[]; obs=[]; n=[]; bk=[]; qualified=[]
   model=defaultdict(list); g=gate[split,label,str(h)]
   for i,t in enumerate(lags):
    hits=[int((np.abs(v[:,idx])<=h).all(1).sum()) for v in dv[i]]; tot=[len(v) for v in dv[i]]
    k=sum(hits);tn=sum(tot); prob=k/tn
    good_count=k>=20; small=h<=.5*np.min(std[i]); resolved=h>=.04
    cnt=good_count and small; both=cnt and resolved
    g['cells']+=1;g['count']+=good_count;g['small']+=small;g['resolution_screen']+=resolved;g['small_and_count']+=cnt;g['all_three']+=both
    if i>=3:
     g['long_cells']+=1;g['long_all_three']+=both
    qualified.append(both)
    n.append(tn);obs.append(prob);bk.append([a/b for a,b in zip(hits,tot)]);y.append(float(np.std(bk[-1],ddof=1)))
    r=t/lags[0];cv=cov*r
    pred_product=float(np.prod(erf(h/(np.sqrt(2*np.diag(cv))))))
    for tag,mm in [('full',np.zeros(q)),('drift',mu*r)]:
     v16=box_integral(mm,cv,h,32);v24=box_integral(mm,cv,h,48)
     if abs(v16-v24)>1e-6: counts['quadrature_flag']+=1
     assert np.isfinite(v24) and -1e-10<=v24<=1+1e-6
     model[tag].append(v24);nchecks+=1
    model['product'].append(pred_product)
    model['empirical'].append(float((np.abs(dc[i][:,idx])<=h).all(1).mean()))
   r={'mean_block_sd':float(np.mean(y[3:])),'long_nonoverlap_pairs':float(sum(n[3:]))}
   for tag,pp in model.items():
    r[tag+'_mae']=float(np.mean(np.abs(np.array(pp)[3:]-obs[3:])))
   for i in range(7):
    r[f'p{i}']=obs[i];r[f'blocksd{i}']=y[i];r[f'pairs{i}']=n[i]
   if min(obs[3:])>0:
    sl=-np.diff(np.log(obs[3:]))/np.diff(np.log(lags[3:]))
    r['observed_long_slope']=float(np.mean(sl));r['slope_range']=float(np.ptp(sl))
    bs=np.array(bk).T[:,3:]; ok=np.all(bs>0,axis=1)
    g['long_slope_nonzero']+=1;g['block_slopes_nonzero']+=int(ok.sum());g['block_slopes_possible']+=8
    if ok.sum()>=2:r['block_slope_sd']=float(np.std(-np.log(bs[ok,-1]/bs[ok,0])/np.log(lags[-1]/lags[3]),ddof=1))
    if all(qualified[3:]):
     g['all_long_slope_support']+=1
     if np.ptp(sl)<=.25:g['plateau_screen']+=1
   g['tracks']+=1
   records[split,label,str(h),date].append(r)
summary={}
for key in sorted(gate):
 groups=[ag(rows) for k,rows in records.items() if k[:3]==key]
 summary['|'.join(key)]={'groups':len(groups),'date_mean':ag(groups),'gates':{k:int(v) for k,v in sorted(gate[key].items())}}
result={'schema':'S132_D2_RETROSPECTIVE_EXPLORATORY_R1_NUMERIC','protocol_sha256':hashlib.sha256((HERE/'PROTOCOL_D2.json').read_bytes()).hexdigest(),'counts':dict(counts),'assertions':nchecks,'summary':summary}
output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
