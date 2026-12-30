"""S96-B: paired dimension/observation alias, frozen before held."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import sys, argparse, json, hashlib, importlib.util, math
from pathlib import Path
import numpy as np
from scipy.stats import beta
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
P=Path(__file__).resolve().parent
MON=P.parent.parent/'s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'
SHA='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(MON)==SHA
spec=importlib.util.spec_from_file_location('mon_s96b',MON)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
F=list(m.V25_BATTERY_NAMES);assert len(F)==29
CLS={'C2':F[:7], 'C3':F[7:12], 'C5':F[12:18], 'C6':F[18:]}
# Check against explicit lists, no dependence on ordering.
CLS={'C2':'Higuchi Katz Petrosian Sevcik BoxCounting DFA_Dim PermutationEntropy'.split(),
'C3':'CorrelationD2 InformationD1 TwoNN VisibilityGraph FisherInfo'.split(),
'C5':'LevinaBickel PCAIntrinsic95 LocalPCA GraphDimension MFA_Dim LZ76_Witness'.split(),
'C6':'SpectralBeta SpectralR2 SpectralDimension SpectralDimensionBruteInfo SpectralRegime Hurst HurstRS_Raw SampleEn MaxLyapunov MultifractalDeltaAlpha SingularityFmax'.split()}
assert set(sum(CLS.values(),[]))==set(F)
PART={'DEV':(4,960201), 'CAL':(3,960202), 'HELD':(8,960203)}
N=96
def dump(name,x):
    (P/name).write_text(json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'),default=lambda a:a.tolist() if isinstance(a,np.ndarray) else a.item())+'\n')
def load(n):return json.loads((P/n).read_text())
def measure(x,q):
    res=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=2.,clock_provenance='synthetic integer clock',resolution=q)
    return {k:{'value':v['value'],'status':v['status']} for k,v in res['fields'].items()}
def generate(part):
    per,seed=PART[part];rng=np.random.default_rng(seed);rows=[]
    for d in range(1,11):
      for g in range(per):
        # Infinite state space T^d, sampled trajectories rational approximation; not asserting orbit fills support.
        phase=rng.integers(0,4096,size=d)
        vel=rng.integers(36,150,size=d)
        axis=np.arange(2*N,dtype=np.int64)
        lattice=(phase[None,:]+axis[:,None]*vel[None,:])%4096
        fast=lattice.copy();fast[:,0]=(fast[:,0]+(axis%2)*2048)%4096
        assert np.array_equal(lattice[::2],fast[::2])
        # Independent observation operator on retained reserve: monotone nonlinear transfer, different gains.
        weights=rng.uniform(.1,.4,d);weights[0]=1.
        gain=rng.uniform(.65,1.5);off=rng.uniform(-.5,.5)
        def observable(z):
            x=np.cos(z*np.pi/2048) @ weights
            if part=='HELD': x=np.tanh(x*.85)+.15*x
            return gain*x+off
        noise0=rng.normal(0,.035,N); noise1=rng.normal(0,.035,N)
        q=float(rng.choice([.005,.015,.04] if part!='HELD' else [.008,.03,.06]))
        quant=lambda x: np.round(x/q)*q
        primary=quant(observable(lattice[::2])+noise0)
        repeat=quant(observable(lattice[::2])+noise1)
        complement0=quant(observable(lattice[1::2])+noise1)
        complement1=quant(observable(fast[1::2])+noise1)
        sig={'Y':primary,'R':repeat,'C0':complement0,'C1':complement1}
        b={k:measure(v,q) for k,v in sig.items()}
        # Hidden half-turn instrument phase converts the physical low mechanism to high observed and vice versa.
        for case in (0,1):
            roles={'Y':primary,'R':repeat,'C':complement1 if case else complement0,
                   'B':complement0 if case else complement1}
            fs={'Y':b['Y'],'R':b['R'],'C':b['C1' if case else 'C0'],
                'B':b['C0' if case else 'C1']}
            rows.append({'world':f'{d}-{g}','d':d,'y':case,'q':q,'signals':roles,'fields':fs})
        print(part,d,g,flush=True)
    return rows
def field(a,k):
    v=a[k]['value'];ok=a[k]['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO')
    if k=='SpectralRegime':return [int(v==z) for z in ('powerlaw_fbm','powerlaw_fgn','nonqualified_spectrum')]+[int(v is not None)]
    return [float(v) if ok and v is not None else np.nan,int(ok)]
def raw(x):
    x=np.array(x);return [np.mean(x),np.std(x),*np.quantile(x,[.1,.5,.9]),np.ptp(x),np.mean(np.diff(x)**2),np.corrcoef(x[:-1],x[1:])[0,1]]
def feature(row,view,scheme):
    x=np.asarray(row['signals']['Y']);z=np.asarray(row['signals'][view]);f=[]
    aa=row['fields']['Y'];bb=row['fields'][view]
    if scheme in ('RAW','ALL','SIGN','C1','C4'):
        if scheme in ('RAW','ALL','SIGN'):f+=raw(x)+raw(z)+[np.mean((z-x)**2),np.corrcoef(x,z)[0,1],np.corrcoef(x[1:],z[:-1])[0,1],np.corrcoef(z[1:],x[:-1])[0,1]]
        if scheme=='C1':f += [np.ptp(x),np.ptp(z),np.max(np.abs(x)),np.max(np.abs(z))]
        if scheme=='C4':f += [np.corrcoef(x[:-1],x[1:])[0,1],np.corrcoef(z[:-1],z[1:])[0,1],np.var(x),np.var(z)]
    keys=F if scheme in ('29','ALL','SIGN') else CLS.get(scheme,[])
    for k in keys:
        u,v=field(aa,k),field(bb,k);f+=u+v
        if scheme=='SIGN' and k!='SpectralRegime':f += [v[0]-u[0],np.sign(v[0]-u[0])]
    return f
MODES=('RAW','29','ALL','SIGN','C1','C2','C3','C4','C5','C6')
def train(rows):
    out={}
    for v in ('R','C'):
      for s in MODES:
        X=[feature(r,v,s) for r in rows]; y=[r['y'] for r in rows]
        for name,clf in [('LR',LogisticRegression(C=.5,max_iter=2000,random_state=9602)),
                         ('ET',ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features='sqrt',n_jobs=1,random_state=9602))]:
            out[(v,s,name)]=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),clf).fit(X,y)
    return out
def predict(rows,models):
    p={}
    for (v,s,n),model in models.items():
      p['|'.join((v,s,n))]=model.predict_proba([feature(r,v,s) for r in rows])[:,1]
      if v=='C':p['|'.join(('B',s,n))]=model.predict_proba([feature(r,'B',s) for r in rows])[:,1]
    return p
def calibrate(rows,p):
    y=np.array([r['y'] for r in rows]);out={}
    for k,v in p.items():
      if k.startswith('B|'):continue
      c=np.maximum(v,1-v);best=None
      for t in sorted(set([0.5]+list(c))):
        keep=c>=t
        if keep.mean()>=.8:
          cand=(np.mean((v[keep]>=.5)!=y[keep]),-keep.mean(),t)
          if best is None or cand<best:best=cand
      out[k]={'conf_cut':best[2],'null_max':max(v[y==0])}
    for k in p:
      if k.startswith('B|'):out[k]=out['C'+k[1:]]
    return out
def scores(rows,p,cal):
    y=np.array([r['y'] for r in rows]);d=np.array([r['d'] for r in rows]);out={}
    for k,v in p.items():
      conf=np.maximum(v,1-v);err=(v>=.5)!=y;keep=conf>=cal[k]['conf_cut'];alert=v>cal[k]['null_max'];loss=(v-y)**2
      assert len(rows)%2==0
      if k.startswith('R|'):assert np.array_equal(v[::2],v[1::2])
      fp=int(sum(alert[y==0]));nn=int(sum(y==0))
      out[k]={'brier':float(loss.mean()),'error':float(err.mean()),'coverage':float(keep.mean()),'risk':float(err[keep].mean()) if keep.any() else None,
             'C7_fp':fp,'C7_upper95':float(beta.ppf(.95,fp+1,nn-fp)) if fp<nn else 1.,'C7_tp':int(sum(alert[y==1])),
             'per_dimension':{str(i):{'brier':float(loss[d==i].mean()),'error':float(err[d==i].mean())} for i in range(1,11)}}
    return out
def evaluate(rows,p,cal):
    result=scores(rows,p,cal); y=np.array([r['y'] for r in rows]);rng=np.random.default_rng(960999)
    # Stratified paired bootstrap of worlds across all dimensions (8 per dimension HELD).
    n=len(rows)//2;ix=np.arange(n).reshape(10,-1)
    bid=np.concatenate([rng.choice(a,size=(10000,len(a)),replace=True) for a in ix],axis=1)
    duels={}; gates={}
    for method in ('LR','ET'):
      for scheme in ('RAW','29','ALL','SIGN'):
        a=p['R|'+scheme+'|'+method];b=p['C|'+scheme+'|'+method]
        delta=((a-y)**2-(b-y)**2).reshape(-1,2).mean(1)
        ci=np.quantile(delta[bid].mean(1),[.005,.995]);k=scheme+'|'+method
        duels[k]={'gain':float(delta.mean()),'CI99':ci.tolist()}
        gates['complement_'+k]=bool(delta.mean()>=.02 and ci[0]>0)
      for scheme in ('29','ALL','SIGN'):
        a=p['C|RAW|'+method];b=p['C|'+scheme+'|'+method]
        delta=((a-y)**2-(b-y)**2).reshape(-1,2).mean(1)
        ci=np.quantile(delta[bid].mean(1),[.005,.995]);k=scheme+'|'+method
        duels['vsRAW_'+k]={'gain':float(delta.mean()),'CI99':ci.tolist()}
        gates['vsRAW_'+k]=bool(delta.mean()>=.02 and ci[0]>0)
    for method in ('LR','ET'):
      k='C|ALL|'+method;r=result[k]
      gates['C7_'+method]=bool(r['C7_upper95']<=.05 and r['C7_tp']>=.6*n)
      gates['abstain_'+method]=bool(r['coverage']>=.6 and r['risk'] is not None and r['risk']<=.10)
      gates['hidden_'+method]=result['B|ALL|'+method]['error']<=.10
    return {'scores':result,'duels':duels,'gates':gates}
if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('stage',choices=['preheld','held','replay']);a=arg.parse_args()
    if a.stage=='preheld':
      for part in ('DEV','CAL'):dump(part+'.json',generate(part))
      models=train(load('DEV.json'));rows=load('CAL.json');p=predict(rows,models)
      dump('CALIBRATION.json',calibrate(rows,p))
      dump('FREEZE.json',{k:sha(P/k) for k in ('run.py','PROTOCOL_FR.md','DEV.json','CAL.json','CALIBRATION.json')})
    else:
      for f,h in load('FREEZE.json').items():assert sha(P/f)==h
      models=train(load('DEV.json'));cal=load('CALIBRATION.json')
      assert calibrate(load('CAL.json'),predict(load('CAL.json'),models))==cal
      rows=generate('HELD')
      p=predict(rows,models);r=evaluate(rows,p,cal)
      suffix='' if a.stage=='held' else '_REPLAY'
      dump('HELD'+suffix+'.json',rows);dump('PRED'+suffix+'.json',p);dump('RESULTS'+suffix+'.json',r)
