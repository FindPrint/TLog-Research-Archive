"""S135-C exact observation/frame aliases, actual V367 F3 ordered series."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,importlib.util,itertools,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
SEED=13502271
CORE_SHA='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
PROTO_SHA='8fecea3fc6e3100cb933b2c0420292a795a418d707a3ef8db9079498556adc9b'
WORLDS=('BASE','SLOW','REV','DIM','FRAME');SCALES=(32,64,128)
FAMILIES={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
FIELDS=sum(FAMILIES.values(),[]);assert len(set(FIELDS))==29
M=None
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def clean(x):
 if isinstance(x,np.generic):x=x.item()
 return None if isinstance(x,float) and not math.isfinite(x) else x
def load(core):
 global M
 assert sha(core)==CORE_SHA
 spec=importlib.util.spec_from_file_location('s135_core',str(core));M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
def rotate(r,theta,eps):
 A=r*np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
 X=np.empty_like(eps);X[0]=eps[0]
 for i in range(1,len(eps)):X[i]=A@X[i-1]+math.sqrt(1-r*r)*eps[i]
 return X
def latent_z(e):
 z=np.empty_like(e);z[0]=e[0]
 for i in range(1,len(e)):z[i]=.4*z[i-1]+math.sqrt(1-.4*.4)*e[i]
 return z
def cor(a,b):
 a=a-a.mean();b=b-b.mean();den=np.linalg.norm(a)*np.linalg.norm(b);return float(a@b/den) if den else None
def acf(x,k):return cor(x[:-k],x[k:])
def ar(x,p):
 z=x-x.mean();X=np.column_stack([z[p-j-1:len(x)-j-1] for j in range(p)])
 if np.linalg.matrix_rank(X)<p:return None
 b=np.linalg.lstsq(X,z[p:],rcond=None)[0];rho=max(abs(np.roots(np.r_[1.,-b])))
 return -math.log(rho) if 0<rho<1 else None
def temporal(x):
 z=x-x.mean();s=np.abs(np.fft.rfft(z))**2;ff=np.fft.rfftfreq(len(x));tot=s[1:].sum()
 d={'mean':float(x.mean()),'variance':float(np.var(x)),'range':float(np.ptp(x)),'sd_increment':float(np.std(np.diff(x))),'ar1_rate':ar(x,1),'ar2_rate':ar(x,2)}
 for k in (1,2,4,8):d[f'acf{k}']=acf(x,k)
 d['peak']=float(ff[1+np.argmax(s[1:])]) if tot else None
 for k,(lo,hi) in enumerate(((0,.0625),(.0625,.125),(.125,.25),(.25,.51))):d[f'eng{k}']=float(s[(ff>lo)&(ff<=hi)].sum()/tot) if tot else None
 return d
def geometry(X,temporal_order=False):
 cov=np.cov(X,rowvar=False,bias=True);eig=np.linalg.eigvalsh(cov);d={}
 for i in range(3):
  d[f'mean{i}']=float(X[:,i].mean());d[f'variance{i}']=float(np.var(X[:,i]));d[f'eigen{i}']=float(eig[i])
  for j in range(i+1,3):
   d[f'cov{i}{j}']=float(cov[i,j])
   if temporal_order:
    d[f'lag{i}->{j}']=cor(X[:-1,i],X[1:,j]);d[f'lag{j}->{i}']=cor(X[:-1,j],X[1:,i])
 d['rank']=int(np.linalg.matrix_rank(X-X.mean(0)))
 return d
def process(spec):
 split,rep=spec;rng=np.random.default_rng(np.random.SeedSequence([SEED,('DEV','CAL','HELD').index(split),rep]))
 fast=float(rng.uniform(.68,.82));slow=float(rng.uniform(.92,.96));theta=float(rng.uniform(.30,.65))
 ep=rng.normal(size=(2,384,2));znoise=rng.normal(size=384);snap=rng.normal(size=(2,128,3))
 base=[rotate(fast,theta,ep[i]) for i in (0,1)];after_slow=rotate(slow,theta,ep[1]);z=latent_z(znoise)
 cache={};req=0;actual=0
 def measure(x):
  nonlocal req,actual
  x=np.ascontiguousarray(x,dtype=float);key=x.tobytes();req+=1
  if key not in cache:
   with warnings.catch_warnings():
    warnings.simplefilter('ignore');b=M.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='S135 synthetic physical step')
   assert set(b['fields'])==set(FIELDS) and b['physical_qualification']=='NOT_ESTABLISHED'
   cache[key]={'status':b['status'],'fields':{k:{'value':clean(v['value']),'status':v['status'],'unit':v['unit']} for k,v in b['fields'].items()}};actual+=1
  return cache[key]
 def encode(A,T):
  rows=[]
  for n in SCALES:
   obs=A[:n];X=A[:3*n,0];tran=T[:n]
   rows.append({'n':n,'TIME':temporal(X),'TIME29':measure(X),'MIX':geometry(obs,True),'MIX_TEMP':{k:temporal(obs[:,j]) for j,k in enumerate(('X','Y','Z'))},'MIX29':{k:measure(obs[:,j]) for j,k in enumerate(('X','Y','Z'))},'TRANS':geometry(tran)})
  return rows
 pre=np.column_stack((base[0],np.zeros(384)));t0=snap[0].copy();t0[:,2]=0.;encoded0=encode(pre,t0)
 worlds=[]
 for world in WORLDS:
  xy=after_slow.copy() if world=='SLOW' else base[1].copy()
  if world in ('REV','FRAME'):xy[:,1]*=-1
  post=np.column_stack((xy,z if world=='DIM' else np.zeros(384)))
  tt=snap[1].copy()
  if world!='DIM':tt[:,2]=0
  r=slow if world=='SLOW' else fast;t=-theta if world=='REV' else theta;orient=-1 if world=='FRAME' else 1
  pulse=[r*math.cos(t),r*math.sin(t)];reported=[pulse[0],pulse[1]*orient]
  worlds.append({'world':world,'physical':{'rho':r,'theta':t,'D':3 if world=='DIM' else 2,'return_rate':-math.log(r),'pulse':pulse,'orientation_Y':orient,'reported_pulse':reported},'pre':pre.tolist(),'post':post.tolist(),'trans_pre':t0.tolist(),'trans_post':tt.tolist(),'epochs':[encoded0,encode(post,tt)]})
 # Semantic requests include each world's shared pre battery, actual reused; explicit separate counts below.
 unique=actual;semantic=req+4*len(SCALES)*(len(WORLDS)-1)
 by={w['world']:w for w in worlds}
 for w in ('REV','DIM','FRAME'):assert np.array_equal(np.array(by[w]['post'])[:,0],np.array(by['BASE']['post'])[:,0])
 assert by['REV']['post']==by['FRAME']['post'] and by['REV']['epochs']==by['FRAME']['epochs']
 for w in ('SLOW','REV','FRAME'):assert by[w]['trans_post']==by['BASE']['trans_post']
 return {'group':f'{split}|{rep}','split':split,'rep':rep,'fast':fast,'slow':slow,'theta':theta,'worlds':worlds,'requests':semantic,'executed_requests':req,'actual_calls':unique}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA and 1<=a.workers<=2
 specs=[(s,i) for s,n in [('DEV',20),('CAL',8),('HELD',16)] for i in range(n)];gs=[]
 with ProcessPoolExecutor(a.workers,initializer=load,initargs=(a.core,)) as ex:
  for i,g in enumerate(ex.map(process,specs),1):
   gs.append(g)
   if i%4==0:print('groups',i,flush=True)
 dump(a.output,{'protocol_sha':PROTO_SHA,'core_sha':CORE_SHA,'groups':gs,'semantic_requests':sum(g['requests'] for g in gs),'actual_calls':sum(g['actual_calls'] for g in gs),'executed_requests':sum(g['executed_requests'] for g in gs)})
if __name__=='__main__':main()
