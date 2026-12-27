import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import pathlib,sys,hashlib,json,math,argparse,itertools
import numpy as np
from scipy.stats import binomtest
from concurrent.futures import ProcessPoolExecutor
from functools import partial
P=pathlib.Path(__file__).resolve().parent
SOURCE='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
N=256;SEED=7403001;LABELS=['confinement','saturation','transition','slowing','complexity','chaos']
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def mono(src):
 import importlib.util
 assert sha(pathlib.Path(src).read_bytes())==SOURCE
 spec=importlib.util.spec_from_file_location('tlog74',src);m=importlib.util.module_from_spec(spec);sys.modules['tlog74']=m;spec.loader.exec_module(m);return m
def sim(phase,i):
 rng=np.random.default_rng(np.random.SeedSequence([SEED,phase,i]));bits=np.array([(i>>k)&1 for k in range(6)]);conf,sat,trans,slow,compl,chaos=bits
 t=np.arange(N);u=t/N;sgn=rng.choice([-1.,1.]);phi0=rng.uniform(0,2*np.pi,8)
 # Individually scaled modules; labels are equations, not fitted thresholds.
 if phase==0:L=np.sin(2*np.pi*u*1.7+phi0[0]) if conf else sgn*(3*u-1.5)
 else:L=np.tanh(5*np.sin(2*np.pi*u*1.4+phi0[0])) if conf else sgn*(3*u*u-1.0)
 drive=(1.9 if phase==0 else 2.4)*np.sin(2*np.pi*u*(3.1 if phase==0 else 4.7)+phi0[1])
 S=np.tanh(drive) if sat else drive
 k=(3 if phase==0 else 5);phaseT=2*np.pi*k*u+phi0[2]+trans*2*np.pi*np.maximum(u-.5,0)*(4 if phase==0 else -2.5)
 T=np.sin(phaseT) if phase==0 else np.cos(phaseT)+.25*np.sin(2*phaseT)
 pole=([.25,.92] if phase==0 else [.50,.97])[slow];R=np.empty(N);R[0]=rng.normal()
 for z in range(1,N):R[z]=pole*R[z-1]+np.sqrt(1-pole*pole)*rng.normal()
 q=1+2*compl;freq=[7.2,13.7,23.9] if phase==0 else [6.3,15.4,20.7]
 K=sum(np.cos(2*np.pi*u*freq[j]+phi0[j+3]) for j in range(q))/np.sqrt(q)
 # exact finite-state modular realization of circle expansion; continuous oracle ln(base)
 modulus=2**53-111;mult=2 if phase==0 else 3;a=int(rng.integers(1,modulus));seq=[]
 for z in t:
  seq.append(a/modulus);a=(mult*a)%modulus
 ph=np.array(seq) if chaos else (phi0[7]/(2*np.pi)+t*(np.sqrt(2) if phase==0 else np.sqrt(5)))%1
 Ch=(2*np.sin(np.pi*ph)**2-1) if phase==0 else np.cos(2*np.pi*ph)
 coef=rng.uniform(.65,1.35,6);base=np.vstack([L,S,T,R,K,Ch]).T@coef/np.sqrt(6)
 noise=.12 if phase==0 else .20
 A=base+rng.normal(0,noise,N); idx=np.arange(1,N,2);e=rng.normal(0,noise,(2,len(idx)))
 extra=np.array([L[idx],R[idx]])+e
 red=np.array([base[idx],base[idx]])+e
 return A,extra,red,bits.tolist(),{'pole':pole,'q':int(q),'lyapunov_continuous':float(math.log(mult)) if chaos else 0,'transition_index':128 if trans else None,'confining':bool(conf),'saturation_transfer':bool(sat),'mechanism':phase,'module_weights':coef.tolist()}
def ac(x,k):
 z=x-x.mean();den=z@z;return float(z[:-k]@z[k:]/den) if den>0 else 0.
def sl(x):
 u=np.linspace(-1,1,len(x));return float(u@(x-x.mean())/(u@u))
def simple(x):return [float(x.mean()),float(x.std()),*map(float,np.quantile(x,[.1,.5,.9])),float(np.sqrt(np.mean(np.diff(x)**2))),sl(x),*[ac(x,k) for k in [1,2,4,8]]]
def extras(x):
 l,r=x
 return {'L_slope':sl(l),'L_shift':float(l[len(l)//2:].mean()-l[:len(l)//2].mean()),'R_ac1':ac(r,1),'R_diff_norm':float(np.mean(np.diff(r)**2)/np.var(r)) if np.var(r)>0 else None}
def extract(i,phase,src):
 m=mono(src);A,E,D,bits,o=sim(phase,i)
 qual=m.s57_qualified_battery(A,backend='f3',order='ordered_time',clock_provenance='synthetic observation index, no physical time')
 qtests=[]
 if i<8:
  x=A.copy();typ=['gap','gap','constant','constant','quantized','quantized','clean','clean'][i]
  if typ=='gap':x[120:124]=np.nan
  if typ=='constant':x[:]=1
  if typ=='quantized':x=np.round(x/.25)*.25
  v=m.s57_qualified_battery(x,backend='f3',order='ordered_time',clock_provenance='synthetic index only',resolution=.25 if typ=='quantized' else None)
  qtests=[dict(type=typ,values=[float(z) if np.isfinite(z) else None for z in x],qualified=v)]
 assert len(qual['fields'])==29
 return dict(i=i,phase=phase,bits=bits,oracle=o,raw_A=A.tolist(),raw_extra=E.tolist(),raw_red=D.tolist(),simple=simple(A),extra=extras(E),red=extras(D),qualified=qual,quality=qtests)
def f_row(r,add='none'):
 f={f'S{i}':v for i,v in enumerate(r['simple'])}
 for k,v in r['qualified']['fields'].items():f[k]=v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
 if add!='none':f.update(r[add])
 return f
def prep(fs):
 out={}
 for k in fs[0]:
  v=[f[k] for f in fs if f[k] is not None]
  if k=='SpectralRegime':out[k]={'cat':sorted(set(v))}
  else:
   a=np.array(v,float);med=float(np.median(a)) if len(a) else 0.;q=np.quantile(a,[.25,.75]) if len(a) else [0.,0.];d=float(q[1]-q[0]);tol=max(1e-12,float(np.max(np.abs(a)))*1e-12) if len(a) else 1e-12
   out[k]={'m':med,'s':d if d>tol else 0.}
 return out
def fieldmat(fs,p):
 out={}
 for k,z in p.items():
  v=[f[k] for f in fs]
  if 'cat' in z:out[k]=np.array([[float(x==c) for c in z['cat']]+[float(x is None),float(x is not None and x not in z['cat'])] for x in v])
  else:out[k]=np.array([[float(np.clip((x-z['m'])/z['s'],-8,8)) if x is not None and z['s'] else 0.,float(x is None)] for x in v])
 return out
def design(ms,groups):
 # simple block norm 1, added blocks total norm 1
 out=[];scales={};skeys=[k for k in ms if k.startswith('S') and k[1:].isdigit()]
 for k in skeys:scales[k]=1/math.sqrt(len(skeys)*ms[k].shape[1]);out.append(ms[k]*scales[k])
 for group in groups:
  for k in group:scales[k]=1/math.sqrt(len(groups)*len(group)*ms[k].shape[1]);out.append(ms[k]*scales[k])
 return np.column_stack(out),scales
def ridge(X,Y):
 mean=X.mean(0);ym=Y.mean(0);U,s,Vt=np.linalg.svd(X-mean,full_matrices=False);s2=s*s;rank=(s>1e-10*s[0]).sum()
 if rank<8 or rank==8:return None
 lo=0.;hi=float(s2.max())*1e4
 for _ in range(100):
  a=(lo+hi)/2;df=np.sum(s2/(s2+a))
  if df>8:lo=a
  else:hi=a
 alpha=(lo+hi)/2;B=(Vt.T*(s/(s2+alpha)))@(U.T@(Y-ym));return dict(coef=B.tolist(),intercept=(ym-mean@B).tolist(),alpha=alpha,df=float(np.sum(s2/(s2+alpha))),rank=int(rank))
def partitions(m):
 c=[list(v) for v in m.V25_BATTERY_CLASSES.values()];allk=sum(c,[]);ex=[['L_slope','L_shift'],['R_ac1','R_diff_norm']];groups={'S':[],'RAW':[allk],'H4':c,'H5':c,'H7core':c,'S_extra':ex,'S_red':ex,'UniformExtra':[allk+sum(ex,[])],'UniformRed':[allk+sum(ex,[])],'H7extra':c+ex,'H7red':c+ex,'Chain':c+ex}
 rng=np.random.default_rng(np.random.SeedSequence([SEED,99]));q=allk+sum(ex,[]);sizes=list(map(len,c+ex))
 for i in range(16):
  v=list(rng.permutation(q));groups[f'Pseudo{i:02}']=[];j=0
  for n in sizes:groups[f'Pseudo{i:02}'].append(v[j:j+n]);j+=n
 for name,block in list(zip(m.V25_BATTERY_CLASSES,c))+[(k,[k]) for k in allk]:
  groups['add_'+name]=[block];groups['remove_'+name]=[k for k in [[j for j in allk if j not in block]] if k]
 return groups
def which(name):
 if name in ('S_red','UniformRed','H7red'):return 'red'
 if name in ('S_extra','UniformExtra','H7extra','Chain') or name.startswith('Pseudo'):return 'extra'
 return 'none'
def forced(y):return np.max(np.asarray(y)*np.arange(1,7),axis=1)
def fit(rows,m):
 groups=partitions(m);Y=np.array([r['bits'] for r in rows]);codes=forced(Y);cmeans=np.array([Y[codes==j].mean(0) for j in range(7)]);assert np.isfinite(cmeans).all()
 prep_={};ms={}
 for add in ('none','extra','red'):
  fs=[f_row(r,add) for r in rows];prep_[add]=prep(fs);ms[add]=fieldmat(fs,prep_[add])
 out={}
 for k,g in groups.items():
  X,w=design(ms[which(k)],g); y=np.eye(7)[codes] if k=='Chain' else Y
  out[k]={'groups':g,'weights':w,'ridge':ridge(X,y)}
 assert out['H4']==out['H5']==out['H7core']
 return {'prep':prep_,'models':out,'chain_centroids':cmeans.tolist()}
def eval_(rows,f):
 Y=np.array([r['bits'] for r in rows]);ms={a:fieldmat([f_row(r,a) for r in rows],f['prep'][a]) for a in ('none','extra','red')};Pred={};res={}
 for k,v in f['models'].items():
  if v['ridge'] is None:res[k]={'status':'REFUSED_RANK'};continue
  X,w=design(ms[which(k)],v['groups']);assert w==v['weights'];p=X@np.array(v['ridge']['coef'])+np.array(v['ridge']['intercept']);p=np.array(f['chain_centroids'])[p.argmax(1)] if k=='Chain' else np.clip(p,0,1);Pred[k]=p.tolist();err=(Y-p)**2
  res[k]={'brier':float(err.mean()),'axis_brier':err.mean(0).tolist(),'errors':((p>=.5)!=Y).sum(0).tolist(),'df':v['ridge']['df']}
 assert Pred['H4']==Pred['H5']==Pred['H7core']
 tests={};pvs=[];rng=np.random.default_rng(np.random.SeedSequence([SEED,100]));boot=rng.integers(0,len(Y),(5000,len(Y)))
 for ref in ('UniformExtra','H7red','H7core','S_extra'):
  if ref not in Pred or 'H7extra' not in Pred:tests[ref]={'status':'NON_ESTIMABLE'};continue
  d=((Y-np.array(Pred[ref]))**2-(Y-np.array(Pred['H7extra']))**2).mean(1);ci=np.quantile(d[boot].mean(1),[.025,.975]);pos=(d>1e-12).sum();neg=(d<-1e-12).sum();p=float(binomtest(pos,pos+neg,.5,alternative='greater').pvalue) if pos+neg else 1.;tests[ref]=dict(gain=float(d.mean()),CI95=ci.tolist(),wins=int(pos),losses=int(neg),p=p);pvs.append((p,ref))
 adj=0
 for i,(p,k) in enumerate(sorted(pvs)):
  adj=max(adj,min(1,p*(4-i)));v=tests[k];v.update(holm=adj,passed=bool(v['gain']>=.01 and v['CI95'][0]>0 and adj<=.05))
 return dict(results=res,tests=tests,predictions=Pred)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['DEV','HELD']);ap.add_argument('--mono',required=True);ap.add_argument('--out',required=True);ap.add_argument('--fit');ap.add_argument('--workers',type=int,default=2);a=ap.parse_args();d=pathlib.Path(a.out);d.mkdir(parents=True,exist_ok=True);phase=int(a.stage=='HELD')
 if phase:assert a.fit
 with ProcessPoolExecutor(max_workers=a.workers) as ex:rows=list(ex.map(partial(extract,phase=phase,src=a.mono),range(64)))
 dump(d/'RAW.json',rows)
 if not phase:dump(d/'FIT.json',fit(rows,mono(a.mono)))
 else:dump(d/'RESULTS.json',eval_(rows,json.loads(pathlib.Path(a.fit).read_text())))
if __name__=='__main__':main()
