import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,importlib.util,json,math,pathlib,sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
P=pathlib.Path(__file__).resolve().parent
MON=P.parents[1]/'s102/A/TLog_V3_4_4_Universel_Candidate.py'
assert hashlib.sha256(MON.read_bytes()).hexdigest()=='332ae48463ea33b8f9a7f036d41de658d777b610e2205741fb7743209c29568c'
spec=importlib.util.spec_from_file_location('tlog_s103d',MON);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
F=[k for c in ('C2','C3','C5','C6') for k,v in m.h8_registry()['fields'].items() if v['h8_class']==c];assert len(F)==29
W=(96,192,384)
def seed(label):return int.from_bytes(hashlib.sha256(label.encode()).digest()[:8],'little')
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def series(part,i,j):
 rng=np.random.default_rng(seed(f'S103-D|{part}|{i}'));t=np.arange(384.);v=rng.normal(size=(4,384));phase=rng.uniform(0,6.28);freq=rng.uniform(.018,.047);sig=rng.uniform(.15,.35)
 fam=['AR','OSC'][i%2] if part!='HELD' else ['AR_IMP','CHIRP','GARCH','LOGISTIC'][i%4]
 if fam.startswith('AR'):
  x=np.zeros(len(t))
  for k in range(1,len(t)):x[k]=(.18+.6*j)*x[k-1]+v[0,k]
  if fam=='AR_IMP':x[::31]+=v[1,::31]*3.
 elif fam in ('OSC','CHIRP'):
  x=np.sin(phase+2*np.pi*(freq*(1+.7*j)*t+(t*t*.000035*j if fam=='CHIRP' else 0)))+sig*v[0]
 elif fam=='GARCH':
  x=np.zeros(len(t));h=1.
  for k in range(1,len(t)):h=.1+(.08+.5*j)*x[k-1]**2+.25*h;x[k]=math.sqrt(h)*v[0,k]
 else:
  x=np.zeros(len(t));x[0]=.43+.02*np.sin(phase)
  for k in range(1,len(t)):x[k]=(3.53+.43*j)*x[k-1]*(1-x[k-1])
  x+=.025*v[0]
 # All three views have equal planned length, controls are nuisance dependent.
 control=.22*x+.78*v[2]+.1*np.cos(2*np.pi*.013*t+phase)
 flux=.57*x+.43*v[3]+.23*j*np.sin(2*np.pi*.11*t+phase)
 return fam,[x,control,flux]
def raw(x):
 if not np.isfinite(x).all():return [None]*8+[0]
 r=np.corrcoef(x[:-1],x[1:])[0,1] if np.ptp(x[:-1]) and np.ptp(x[1:]) else np.nan
 return [float(v) if np.isfinite(v) else None for v in (np.mean(x),np.std(x),np.quantile(x,.1),np.median(x),np.quantile(x,.9),np.ptp(x),np.mean(np.diff(x)**2),r)]+[1]
def batt(x):
 b=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='Synthetic sample index; no physical clock')
 return {k:{a:v[a] for a in ('value','status','kind','unit','quantity_type')} for k,v in b['fields'].items()}
def role(x):return [{'w':w,'stats':raw(x[:w]),'fields':batt(x[:w])} for w in W]
def world(arg):
 part,i=arg;out=[]
 for j in (0,1):
  fam,signals=series(part,i,j)
  roles=[role(x) for x in signals]
  x=signals[0].copy();x[75]=np.nan;declared=role(x)
  x=signals[0].copy()
  if part=='HELD' and (i%4)>=2:
   # Hidden clipping; common physical state unchanged.
   c=np.median(x);q=np.quantile(abs(x-c),.6);x=np.clip(x,c-q,c+q);kind='CLIP'
  else:
   # Independent instrument block disorder, not value disorder within each block.
   rng=np.random.default_rng(seed(f'S103-D|hidden|{part}|{i}'));x=x.reshape(-1,24)[rng.permutation(16)].ravel();kind='BLOCK_REORDER'
  hidden=role(x)
  for v,targ,instr in [('CLEAN',roles[0],'NONE'),('DECLARED',declared,'MISSING_DECLARED'),('HIDDEN',hidden,kind)]:
   out.append({'part':part,'world':i,'state':j,'family':fam,'variant':v,'instrument':instr,'roles':[targ,*roles[1:]],'declared_gap':v=='DECLARED'})
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('part',choices=['DEV','CAL','HELD']);ap.add_argument('--workers',type=int,default=2);a=ap.parse_args();n={'DEV':20,'CAL':20,'HELD':24}[a.part]
 with ProcessPoolExecutor(max_workers=a.workers) as ex:rows=[r for w in ex.map(world,[(a.part,i) for i in range(n)]) for r in w]
 assert len(rows)==6*n
 dump(P/f'{a.part}.json',rows)
 print(a.part,len(rows),'rows',flush=True)
if __name__=='__main__':main()
