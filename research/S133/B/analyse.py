import pathlib,sys,json,hashlib,gzip
from collections import Counter,defaultdict
import numpy as np
from scipy.special import erf
here=pathlib.Path(__file__).resolve().parent; src=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
P=json.loads((here/'protocol.json').read_text());inv={a['name']:a for a in json.loads((here/'source_inventory.json').read_text())}
ncheck=0;counts=Counter();gates=defaultdict(Counter);results=defaultdict(list)
lags=P['lags_frames']; widths=P['width_um'];qs=P['q_grid']
def prepare(x,t,i):
 o=np.lexsort((t,i));x=x[o];t=t[o];i=i[o]
 diff=np.diff(t);same=i[1:]==i[:-1]
 if np.any((diff==0)&same):raise ValueError('duplicate ID+frame')
 starts=np.r_[0,np.flatnonzero(~same|(diff!=1))+1]
 end=np.r_[starts[1:],len(x)]
 starts=starts.astype(np.int64);end=end.astype(np.int64)
 segstart=np.repeat(starts,end-starts)
 return x,t,i,segstart
def displ(data,k):
 x,t,i,ss=data
 # start points are every k+1th frame inside each continuous segment.
 start=np.arange(max(0,len(x)-k))
 z=start[((start-ss[:len(start)])%(k+1)==0)&(ss[start+k]==ss[start])]
 assert np.all(t[z+k]-t[z]==k) and np.all(i[z+k]==i[z])
 assert np.all((z[1:]-z[:-1]>k)|(i[z[1:]]!=i[z[:-1]])|(ss[z[1:]]!=ss[z[:-1]]))
 return x[z+k]-x[z]
def av(rows):
 keys=sorted(set.union(*(set(r) for r in rows))); res={}
 for k in keys:
  z=[r[k] for r in rows if k in r and r[k] is not None]
  if z:res[k]={'mean':float(np.mean(z)),'groups_available':len(z)}
 return res
for a in P['files']:
 split=a['split'];counts[split+'_requested']+=1
 m=inv[a['name']]
 if m['status']!='gzip CRC validated':counts[split+'_download_failed']+=1;continue
 path=src/a['name'];assert hashlib.sha256(path.read_bytes()).hexdigest()==m['sha256'];ncheck+=1
 v=np.loadtxt(path)
 if v.ndim!=2 or v.shape[1]!=5 or not np.isfinite(v).all() or not np.all(v[:,3:]==np.rint(v[:,3:])):
  counts[split+'_schema_refused']+=1;continue
 x=v[:,:3];t=v[:,3].astype(np.int64);i=v[:,4].astype(np.int64)
 counts[split+'_rows']+=len(v);counts[split+'_particles_sum']+=len(np.unique(i))
 lo=int(t.min());hi=int(t.max())+1;cut=lo+int(.4*(hi-lo))
 edges=np.linspace(cut,hi,9,dtype=int)
 if min(np.diff(edges))<2:counts[split+'_insufficient_frames']+=1;continue
 try:
  mask=t<cut;cal=prepare(x[mask],t[mask],i[mask])
  blocks=[]
  for b,e in zip(edges[:-1],edges[1:]):
   mask=(t>=b)&(t<e)
   if not mask.any():raise ValueError('empty block')
   blocks.append(prepare(x[mask],t[mask],i[mask]))
 except ValueError:counts[split+'_duplicate_or_empty']+=1;continue
 counts[split+'_qualified']+=1;counts[split+'_frames_sum']+=hi-lo
 dca=[displ(cal,k) for k in lags]
 dva=[[displ(b,k) for b in blocks] for k in lags]
 ncheck+=len(lags)*9*2
 if len(dca[0])<20:counts[split+'_prefix_short']+=1;continue
 var=dca[0].var(axis=0,ddof=1)
 if not np.all(var>0):counts[split+'_var_refused']+=1;continue
 mca=[float(np.mean((d*d).sum(1))) if len(d)>=20 else None for d in dca]
 power=float(np.polyfit(np.log(lags[2:]),np.log(mca[2:]),1)[0]) if all(w is not None and w>0 for w in mca[2:]) else None
 for width in widths:
  g=gates[split,str(width)];g['groups']+=1
  row={}; all_ok=[];test=[];pred=[];emp=[];means=[];blocks_p=[]
  for j,k in enumerate(lags):
   vl=[d for d in dva[j] if len(d)>0]
   if not vl:
    test.append(None);pred.append(None);emp.append(None);means.append(None);all_ok.append(False);g['no_pairs']+=1;blocks_p.append([None]*8);continue
   d=np.concatenate(vl); n=len(d);h=((np.abs(d)<=width).all(1));nh=int(h.sum());obs=nh/n
   std=np.std(d,axis=0,ddof=1) if n>1 else np.zeros(3)
   small=width<=.5*np.min(std);count=nh>=20;res=width>=.1;ok=small and count and res
   g['cells']+=1;g['count']+=count;g['small']+=small;g['resolution']+=res;g['small_count']+=small and count;g['all_three']+=ok
   if j>=2:g['long_cells']+=1;g['long_all_three']+=ok
   all_ok.append(ok);test.append(obs);means.append(float(np.mean((d*d).sum(1))))
   pred.append(float(np.prod(erf(width/np.sqrt(2*k*var)))))
   emp.append(float((np.abs(dca[j])<=width).all(1).mean()) if len(dca[j])>=20 else None)
   bp=[float((np.abs(a)<=width).all(1).mean()) if len(a)>0 else None for a in dva[j]]
   blocks_p.append(bp);row['pairs_'+str(k)]=n;row['hits_'+str(k)]=nh
   good=[a for a in bp if a is not None]
   if len(good)>=2:row['block_sd_'+str(k)]=float(np.std(good,ddof=1))
   assert 0<=obs<=1 and 0<=pred[-1]<=1;ncheck+=2
   row['p_'+str(k)]=obs
  if all(v is not None for v in test[2:]):
   row['gaussian_mae']=float(np.mean(np.abs(np.array(test[2:])-pred[2:])))
   if all(v is not None for v in emp[2:]):row['empirical_mae']=float(np.mean(np.abs(np.array(test[2:])-emp[2:])))
   if power is not None and emp[2] is not None:
    # Generalized Gaussian model yields return prob ~t^(-3*alpha/2) only at small boxes.
    # The anchored finite box alternative uses same short-lag Gaussian with t^alpha.
    row['prefix_alpha']=power
    pg=np.array([float(np.prod(erf(width/np.sqrt(2*var*(k**power))))) for k in lags[2:]])
    row['power_gaussian_mae']=float(np.mean(np.abs(np.array(test[2:])-pg)))
   if all(v>0 for v in test[2:]):
    row['return_slope']=float(-np.polyfit(np.log(lags[2:]),np.log(test[2:]),1)[0])
    if all(all_ok[2:]):g['profile_guard']+=1
    if all(v>0 for v in means[2:]):row['msd_alpha']=float(np.polyfit(np.log(lags[2:]),np.log(means[2:]),1)[0])
    ts=np.array(lags[2:],float)*a['dt_s']
    for q in qs:
     mass=np.diff(ts)*(ts[:-1]**q*np.array(test[2:-1])+ts[1:]**q*np.array(test[3:]))/2
     ratios=mass[1:]/mass[:-1]
     row[f'q{q}_ratio1']=float(ratios[0]);row[f'q{q}_ratio2']=float(ratios[1])
     row[f'q{q}_marginality_logloss']=float(np.mean(np.abs(np.log(ratios))))
     if all(all_ok[2:]):
      g[f'q{q}_nominal_near1']+=bool(np.max(np.abs(np.log(ratios)))<=np.log(1.25))
     ncheck+=2
  results[split,str(width)].append(row)
summary={}
for k,rows in sorted(results.items()):
 summary['|'.join(k)]={'groups':len(rows),'aggregate':av(rows),'gates':{j:int(v) for j,v in gates[k].items()}}
out.write_text(json.dumps({'status':'conditional stress no independent transport calibration','assertions':ncheck,'counts':dict(counts),'summary':summary,'protocol_sha256':hashlib.sha256((here/'protocol.json').read_bytes()).hexdigest()},sort_keys=True,indent=2,allow_nan=False)+'\n')
