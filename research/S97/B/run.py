import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[name]='1'
import sys,json,pathlib,hashlib,importlib.util,argparse
import numpy as np
from scipy.stats import beta
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge,LogisticRegression
P=pathlib.Path(__file__).resolve().parent
MON=P.parent.parent/'s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'
SHA='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert sha(MON)==SHA
spec=importlib.util.spec_from_file_location('mon_s97b',MON)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
F=list(m.V25_BATTERY_NAMES);assert len(F)==29
PART={'DEV':(48,970201),'CAL':(48,970202),'HELD':(96,970203)}
OPS=('R','A','B')
METHODS=('FIX_R','FIX_A','FIX_B','RANDOM','SIMPLE','ADAPT_RAW','ADAPT29','ORACLE')
N=96
def dump(n,a): (P/n).write_text(json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda a:a.item() if isinstance(a,np.generic) else a.tolist())+'\n')
def load(n):return json.loads((P/n).read_text())
def raw(x):
 return [float(np.mean(x)),float(np.std(x)),float(np.mean(np.abs(np.diff(x)))),float(np.corrcoef(x[1:],x[:-1])[0,1]),float(np.corrcoef(x[4:],x[:-4])[0,1]),float(np.std(np.diff(x))/np.std(x)),*map(float,np.quantile(x,[.1,.5,.9]))]
def features(f):
 out=[]
 for k in F:
  v=f[k]['value']
  if k=='SpectralRegime':out.extend([float(v==z) for z in ('powerlaw_fbm','powerlaw_fgn','nonqualified_spectrum')]+[float(v is None)])
  else:out.extend([float(v) if isinstance(v,(float,int)) else np.nan,float(v is None)])
 return out
def generate(part):
 count,seed=PART[part];rng=np.random.default_rng(seed);worlds=[]
 for g in range(count):
  z=g%2
  noise=rng.normal(0,1,N); a=rng.uniform(.72,.93) if z==0 else rng.uniform(-.18,.3)
  x=noise.copy()
  for i in range(1,N):x[i]+=a*x[i-1]
  if part=='HELD':
   # previously unseen nonlinear transfer and additional low-amplitude periodic structure
   x=np.tanh(x)+.2*np.sin(np.arange(N)*rng.uniform(.09,.25))
  gain=rng.uniform(.6,1.4);x=gain*x+rng.uniform(-.4,.4)
  q=float(rng.choice([.02,.04,.06] if part!='HELD' else [.025,.05,.08]))
  quant=lambda v:np.round(v/q)*q
  x=quant(x)
  sig=rng.uniform(.18,.60)
  e={op:rng.normal(0,sig,N) for op in OPS}
  amp=rng.uniform(.35,.95)
  # A chiefly informative in regime 0; B chiefly informative in regime 1.
  strength={'R':0.,'A':amp if z==0 else rng.uniform(0,.09),'B':amp if z==1 else rng.uniform(0,.09)}
  support={op:bool(rng.uniform()>.12) for op in OPS}; support['R']=True
  signals={str(y):{op:quant(x+e[op]+(y-1)*strength[op]).tolist() for op in OPS} for y in range(3)}
  # y=1 is null, y=0/2 are opposite signed mechanisms; common noise and prefix within world.
  f=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic clock',resolution=q)['fields']
  worlds.append({'g':g,'regime':z,'q':q,'prefix':x.tolist(),'support':support,'strength':strength,'rand':int(rng.integers(3)),'fields':{k:{'value':v['value'],'status':v['status']} for k,v in f.items()},'signals':signals})
 return worlds
def xrow(w,y,op):
 x=np.array(w['prefix']);t=np.array(w['signals'][str(y)][op]);d=t-x
 return raw(x)+raw(t)+[float(d.mean()),float(d.std()),float(np.mean(np.abs(d))),float(np.quantile(d,.1)),float(np.quantile(d,.9)),w['q']]
def model():return make_pipeline(StandardScaler(),LogisticRegression(C=.8,max_iter=1000))
def train(dev):
 models={};loss=np.zeros((len(dev),3));groups=np.repeat(np.arange(len(dev)),3);Y=np.tile(np.arange(3),len(dev))
 for idx,op in enumerate(OPS):
  X=np.array([xrow(w,y,op) for w in dev for y in range(3)])
  for tr,te in GroupKFold(4).split(X,Y,groups):
   mod=model().fit(X[tr],Y[tr]);p=mod.predict_proba(X[te]);l=np.sum((p-np.eye(3)[Y[te]])**2,axis=1)/3
   for g in set(groups[te]):loss[g,idx]=np.mean(l[groups[te]==g])
  models[op]=model().fit(X,Y)
 policies={}
 for name in ('ADAPT_RAW','ADAPT29'):
  x=np.array([raw(np.array(w['prefix']))+[w['q']]+([*features(w['fields'])] if name=='ADAPT29' else []) for w in dev])
  policies[name]=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),Ridge(alpha=10)).fit(x,loss)
 return models,policies
def pick(w,method,policies):
 available=[i for i,op in enumerate(OPS) if w['support'][op]]
 if method.startswith('FIX_'):i=OPS.index(method[-1]);return OPS[i] if i in available else None
 if method=='RANDOM':return OPS[available[w['rand']%len(available)]]
 if method=='ORACLE':return max((OPS[i] for i in available),key=lambda op:w['strength'][op])
 if method=='SIMPLE':
  x=np.array(w['prefix']);i=1 if raw(x)[3]>.45 else 2
  return OPS[i] if i in available else 'R'
 x=np.array([raw(np.array(w['prefix']))+[w['q']]+(features(w['fields']) if method=='ADAPT29' else [])])
 pred=policies[method].predict(x)[0]
 return OPS[min(available,key=lambda i:pred[i])]
def predict(ws,models,policies,hidden=False):
 rows=[]
 for w in ws:
  for method in METHODS:
   op=pick(w,method,policies)
   for y in range(3):
    # hidden common sign reversal flips target observation, preserving prefix and support.
    yy=2-y if hidden else y
    p=models[op].predict_proba([xrow(w,yy,op)])[0].tolist() if op else None
    rows.append({'g':w['g'],'y':y,'regime':w['regime'],'method':method,'op':op,'p':p})
 return rows
def calibrate(rows):
 o={}
 for s in METHODS:
  rr=[r for r in rows if r['method']==s]
  # fixed maximum null score on calibration worlds. Reject null if strictly larger.
  t=max((1-r['p'][1] for r in rr if r['y']==1 and r['p'] is not None),default=1.)
  # frozen confidence threshold from candidates with >=80% coverage CAL among all rows
  scores=sorted({max(r['p']) for r in rr if r['p'] is not None}|{0.})
  candidates=[]
  for h in scores:
   a=[r for r in rr if r['p'] is not None and max(r['p'])>=h]
   if len(a)>=.8*len(rr):candidates.append((sum(np.argmax(r['p'])!=r['y'] for r in a)/len(a),-h))
  h=-min(candidates)[1] if candidates else 0.
  o[s]={'null_threshold':t,'confidence':h}
 return o
def summarize(rows,cal):
 d={}
 for s in METHODS:
  rr=[r for r in rows if r['method']==s];valid=[r for r in rr if r['p'] is not None]
  # Abstention costs uniform Brier; no silent exclusion from scoring.
  brier=lambda r:float(np.mean((np.array(r['p'] if r['p'] is not None else [1/3]*3)-np.eye(3)[r['y']])**2))
  each={g:np.mean([brier(r) for r in rr if r['g']==g]) for g in set(r['g'] for r in rr)}
  retain=[r for r in valid if max(r['p'])>=cal[s]['confidence']]
  fp=sum(1-r['p'][1]>cal[s]['null_threshold'] for r in valid if r['y']==1)
  nt=sum(r['y']==1 for r in rr);tp=sum(1-r['p'][1]>cal[s]['null_threshold'] for r in valid if r['y']!=1)
  d[s]={'brier':float(np.mean(list(each.values()))),'world_brier':each,'coverage':len(retain)/len(rr),
        'risk':sum(np.argmax(r['p'])!=r['y'] for r in retain)/len(retain) if retain else None,
        'null_fp':fp,'null_upper95':float(beta.ppf(.95,fp+1,nt-fp)) if fp<nt else 1.,
        'power':tp/(2*nt),'support_refused':len(rr)-len(valid),
        'operators':{str(op):sum(r['y']==1 and r['op']==op for r in rr) for op in (*OPS,None)}}
 return d
def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['preheld','held','replay']);a=ap.parse_args()
 if a.mode=='preheld':
  dev,cal=generate('DEV'),generate('CAL');dump('DEV.json',dev);dump('CAL.json',cal)
  models,pol=train(dev);p=predict(cal,models,pol);t=calibrate(p);dump('CALIBRATION.json',t)
  scores=summarize(p,t);fixed=min(('FIX_R','FIX_A','FIX_B'),key=lambda a:scores[a]['brier'])
  dump('FREEZE.json',{'script':sha(__file__),'protocol':sha(P/'PROTOCOL.md'),'DEV':sha(P/'DEV.json'),'CAL':sha(P/'CAL.json'),'CALIBRATION':sha(P/'CALIBRATION.json'),'strong_fixed':fixed})
 else:
  gel=load('FREEZE.json');assert gel['script']==sha(__file__) and gel['protocol']==sha(P/'PROTOCOL.md')
  for name in ('DEV','CAL','CALIBRATION'):assert gel[name]==sha(P/(name+'.json'))
  dev=load('DEV.json');models,pol=train(dev);ws=generate('HELD');cal=load('CALIBRATION.json');prs=predict(ws,models,pol);bad=predict(ws,models,pol,True)
  summary=summarize(prs,cal);hidden=summarize(bad,cal);comparisons={};rng=np.random.default_rng(970204)
  for p in ('ADAPT_RAW','ADAPT29'):
   for b in (gel['strong_fixed'],'SIMPLE','RANDOM'):
    delta=np.array([summary[b]['world_brier'][g]-summary[p]['world_brier'][g] for g in range(len(ws))])
    ci=np.quantile(delta[rng.integers(len(delta),size=(10000,len(delta)))].mean(1),[.005,.995]).tolist()
    comparisons[p+' / '+b]={'gain':float(delta.mean()),'ci99':ci,'pass':bool(delta.mean()>=.02 and ci[0]>0)}
  gates={s:q['pass'] for s,q in comparisons.items()}
  for p in ('ADAPT_RAW','ADAPT29'):
   q=summary[p];gates[p+' C7']=q['null_upper95']<=.05 and q['power']>=.6
   gates[p+' C8']=q['coverage']>=.6 and q['risk'] is not None and q['risk']<=.1
   gates[p+' hidden']=hidden[p]['risk'] is not None and hidden[p]['risk']<=.1
  report={'summary':summary,'hidden':hidden,'comparisons':comparisons,'gates':gates,'strong_fixed':gel['strong_fixed'],'worlds':len(ws),'slots':192,'monolith_sha':SHA}
  suffix='_REPLAY' if a.mode=='replay' else ''
  dump('HELD'+suffix+'.json',ws);dump('PRED'+suffix+'.json',{'nominal':prs,'hidden':bad});dump('RESULTS'+suffix+'.json',report)
if __name__=='__main__':main()
