import argparse,hashlib,importlib.util,json,math,os,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import io,signal,stats,special
from sklearn.linear_model import LogisticRegression,Ridge

P=Path(__file__).resolve().parent
PROTO=json.loads((P/'PROTOCOL_D.json').read_text())
MONO=Path(os.environ.get('TLOG_MONOLITH',P.parent/'root/TLog_V3_2_5_Universel_Candidate.py'))
PAIRS=(2,3,4)
W=tuple(PROTO['windows'])
M=None; DATA=None; STATES=None
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def load(p): return json.loads(Path(p).read_text())
def init():
 global M,DATA,STATES
 spec=importlib.util.spec_from_file_location('tl',MONO)
 M=importlib.util.module_from_spec(spec);sys.modules['tl']=M;spec.loader.exec_module(M)
 x=io.loadmat(P/'raw/data3SS.mat',simplify_cells=True);DATA=x['dataset'];STATES=x['states'].astype(int)
 assert DATA.shape==(8192,5,170) and np.array_equal(STATES,np.repeat(np.arange(1,18),10))
def scalar(x):
 return float(x) if np.isfinite(x) else None
def rich(x,f):
 # Prefix-only. Explicit physical amplitudes and robust force-response descriptors.
 n=len(x)
 if not (np.all(np.isfinite(x)) and np.all(np.isfinite(f)) and np.std(x)>0 and np.std(f)>0):
  return None
 xc=x-x.mean();fc=f-f.mean();sx=np.std(xc);sf=np.std(fc)
 z=xc/sx;u=fc/sf
 a=[float(np.mean(x)),float(np.log(sx)),float(np.log(sf)),float(np.mean(f)),float(np.max(abs(x))),float(np.median(abs(xc))),float(stats.skew(z)),float(stats.kurtosis(z)),float(np.quantile(z,.05)),float(np.quantile(z,.95)),float(np.mean(z[1:] * z[:-1]<0))]
 for lag in [1,2,4,8,16]:
  a += [float(np.mean(z[lag:]*z[:-lag])),float(np.mean(z[lag:]*u[:-lag])),float(np.mean(z[:-lag]*u[lag:]))]
 # AR6 ridge on standardized acceleration (same prefix).
 X=np.column_stack([z[6-i:n-i] for i in range(1,7)])
 y=z[6:]
 coef=np.linalg.solve(X.T@X+.1*np.eye(6),X.T@y)
 a+=coef.tolist()+[float(np.log(np.mean((y-X@coef)**2)+1e-12))]
 # Welch autos and cross spectra, 8 common frequency bands, normalized frequency, raw amplitude units.
 fr,px=signal.welch(xc,fs=1.0,nperseg=min(n,64),noverlap=min(n,64)//2)
 _,pf=signal.welch(fc,fs=1.0,nperseg=min(n,64),noverlap=min(n,64)//2)
 _,cr=signal.csd(fc,xc,fs=1.0,nperseg=min(n,64),noverlap=min(n,64)//2)
 for lo in range(0,160,20):
  j=(fr>=lo/320)&(fr<(lo+20)/320)
  X=float(np.sum(px[j]));F=float(np.sum(pf[j]));C=np.sum(cr[j])
  H=C/(F+1e-20)
  coh=(abs(C)**2)/(X*F+1e-30)
  a += [float(np.log(X+1e-20)),float(np.log(F+1e-20)),float(np.log(abs(H)+1e-20)),float(np.cos(np.angle(H))),float(np.sin(np.angle(H))),float(np.clip(coh,0,1))]
 return a
def record(i):
 row={'index':i,'state':int(STATES[i]),'target':int(STATES[i]>=10),'windows':{}}
 for n in W:
  f=DATA[:n,0,i].astype(float)
  rec={}
  for c in range(1,5):
   x=DATA[:n,c,i].astype(float)
   feat=rich(x,f)
   if feat is None: raise ValueError(f'NON_ESTIMABLE {i}/{n}/{c}')
   typed=M.f3_compute_29_typed(x)
   # Raw 29 values and exact qualifications retained; never average dimensions.
   assert len(typed['fields'])==29
   rec[str(c)]={'rich':feat,'f3':typed,'sha256':hashlib.sha256(x.astype('<f8').tobytes()).hexdigest()}
  row['windows'][str(n)]={'force_sha256':hashlib.sha256(f.astype('<f8').tobytes()).hexdigest(),'sensors':rec}
 return row
def calc(states,out,workers):
 init()
 ids=[i for i in range(170) if STATES[i] in states]
 with ProcessPoolExecutor(max_workers=workers,initializer=init) as ex: rows=list(ex.map(record,ids,chunksize=1))
 dump(out,rows)
 print('batteries',len(rows)*len(W)*4,'records',len(rows),flush=True)
def v29(s):
 a=[]
 for k,v in sorted(s['f3']['fields'].items()):
  val=v['value']
  if k=='SpectralRegime':
   a += [int(val=='powerlaw_fbm'),int(val=='nonqualified_spectrum'),int(val is None)];continue
  good=type(val) in (float,int) and np.isfinite(val)
  if k=='LevinaBickel' and v.get('qualification')!='AVAILABLE_DESCRIPTIVE': good=False
  a += [float(val) if good else np.nan,int(not good)]
 return a
def features(row,w,p,ext,alias=False):
 r=row['windows'][str(w)]['sensors']
 first=r['1'];second=r['1' if alias else str(p)]
 a=first['rich']+second['rich']
 if ext:a+=v29(first)+v29(second)
 return a
def first_features(row,w,ext):
 s=row['windows'][str(w)]['sensors']['1']
 return s['rich']+(v29(s) if ext else [])
def prefit(X):
 X=np.asarray(X,float);med=np.array([np.median(col[np.isfinite(col)]) if np.isfinite(col).any() else 0. for col in X.T])
 X=np.where(np.isfinite(X),X,med)
 mu=X.mean(0);sd=X.std(0);active=sd>np.maximum(abs(mu),1.)*1e-12
 sd=np.where(active,sd,1.)
 return (X-mu)/sd*active,{'med':med.tolist(),'mu':mu.tolist(),'sd':sd.tolist(),'active':active.astype(int).tolist()}
def transform(X,s):
 X=np.asarray(X,float);return ((np.where(np.isfinite(X),X,s['med'])-s['mu'])/s['sd'])*s['active']
def fit(X,y,kind):
 z,f=prefit(X)
 mdl=LogisticRegression(C=.1,solver='lbfgs',max_iter=5000).fit(z,y) if kind=='logit' else Ridge(alpha=10).fit(z,y)
 f.update({'coef':np.asarray(mdl.coef_).ravel().tolist(),'bias':float(np.asarray(mdl.intercept_).ravel()[0]),'kind':kind})
 return f
def predict(X,f):
 a=transform(X,f)@np.asarray(f['coef'])+f['bias']
 return special.expit(a) if f['kind']=='logit' else a
def devfit():
 rows=load(P/'DEV.json'); ys=np.array([r['target'] for r in rows]); states=np.array([r['state'] for r in rows])
 models={}
 for w in W:
  for ext in [False,True]:
   name=f'{w}_{int(ext)}';o={'pairs':{},'policy':{},'cv':{}}
   losses=[]
   for p in PAIRS:
    X=np.array([features(r,w,p,ext) for r in rows])
    pred=np.zeros(len(ys))
    for g in PROTO['dev_states']:
     tr=states!=g;te=~tr
     obj=fit(X[tr],ys[tr],'logit')
     pred[te]=predict(X[te],obj)
    loss=(ys-pred)**2;losses.append(loss);o['cv'][str(p)]={'probabilities':pred.tolist(),'loss':loss.tolist(),'group_loss':{str(g):float(loss[states==g].mean()) for g in PROTO['dev_states']},'mean_brier':float(loss.mean())}
    o['pairs'][str(p)]=fit(X,ys,'logit')
   o['best_fixed']=PAIRS[int(np.argmin([x.mean() for x in losses]))]
   o['C7_q95']=float(np.quantile(np.array(o['cv']['4']['probabilities'])[ys==0],.95,method='higher'))
   first=np.array([first_features(r,w,ext) for r in rows])
   o['policy']={str(p):fit(first,l,'ridge') for p,l in zip(PAIRS,losses)}
   models[name]=o
 dump(P/'FIT.json',{'schema':1,'source_sha':PROTO['source']['sha256'],'protocol_sha':sha(P/'PROTOCOL_D.json'),'dev_sha':sha(P/'DEV.json'),'code_sha':sha(P/'s79d.py'),'dev_rows':len(rows),'models':models})
def evaluate():
 data=load(P/'HELD.json');f=load(P/'FIT.json')
 y=np.array([r['target'] for r in data])
 groups=np.array([r['state'] for r in data])
 allres={}
 for w in W:
  for ext in [False,True]:
   name=f'{w}_{int(ext)}';mod=f['models'][name]
   preds={p:predict([features(r,w,p,ext) for r in data],mod['pairs'][str(p)]) for p in PAIRS}
   al={p:predict([features(r,w,p,ext,True) for r in data],mod['pairs'][str(p)]) for p in PAIRS}
   X=[first_features(r,w,ext) for r in data]
   util=np.stack([predict(X,mod['policy'][str(p)]) for p in PAIRS],axis=1)
   act=np.array(PAIRS)[np.argmin(util,axis=1)]
   fixed=mod['best_fixed']
   row=np.arange(len(data))
   ap=np.stack(list(preds.values()),axis=1)[row,act-2]
   aal=np.stack(list(al.values()),axis=1)[row,act-2]
   allres[name]={'each_pair_predictions':{str(k):v.tolist() for k,v in preds.items()},'alias_each_pair_predictions':{str(k):v.tolist() for k,v in al.items()},'fixed_best':fixed,'adaptive_choice':act.tolist(),'policy_expected_loss':util.tolist(),'adaptive_probability':ap.tolist(),'adaptive_alias_probability':aal.tolist(),'C7_threshold':mod['C7_q95'],'C7_healthy_count':int((y==0).sum()),'C7_false_reject':int(((y==0)&(preds[4]>mod['C7_q95'])).sum()),'C7_false_reject_by_state':{str(g):int(((groups==g)&(preds[4]>mod['C7_q95'])).sum()) for g in PROTO['held_states'] if g<10}}
 dump(P/'predictions.json',allres)
 score={}
 for n,r in allres.items():
  pa={int(k):np.array(v) for k,v in r['each_pair_predictions'].items()}
  aa={int(k):np.array(v) for k,v in r['alias_each_pair_predictions'].items()}
  plans={'fixed':pa[4], 'best_fixed':pa[r['fixed_best']], 'adaptive':np.array(r['adaptive_probability']), 'alias_fixed':aa[4], 'alias_best_fixed':aa[r['fixed_best']], 'alias_adaptive':np.array(r['adaptive_alias_probability'])}
  out={}
  for k,p in plans.items():
   l=(y-p)**2;err=(p>=.5)!=y
   out[k]={'brier':float(l.mean()),'errors':int(err.sum()),'groups':{str(g):{'brier':float(l[groups==g].mean()),'errors':int(err[groups==g].sum())} for g in PROTO['held_states']}}
  l=np.mean([(y-p)**2 for p in pa.values()],axis=0);e=np.mean([(p>=.5)!=y for p in pa.values()],axis=0)
  out['balanced_expected']={'brier':float(l.mean()),'expected_errors':float(e.sum()),'groups':{str(g):{'brier':float(l[groups==g].mean()),'expected_errors':float(e[groups==g].sum())} for g in PROTO['held_states']}}
  out['adaptive_hist']={str(p):r['adaptive_choice'].count(p) for p in PAIRS}
  score[n]=out
 rng=np.random.default_rng(790412)
 def compare(x,y):
  d=np.array([x['groups'][str(g)]['brier']-y['groups'][str(g)]['brier'] for g in PROTO['held_states']])
  b=d[rng.integers(0,len(d),size=(10000,len(d)))].mean(axis=1)
  return {'mean_gain':float(d.mean()),'state_gains':d.tolist(),'descriptive_state_bootstrap95':np.quantile(b,[.025,.975]).tolist()}
 co={}
 for w in W:
  a=score[f'{w}_0'];b=score[f'{w}_1']
  for plan in ['fixed','best_fixed','adaptive','balanced_expected']:
   co[f'{w}_plus29_{plan}']=compare(a[plan],b[plan])
  for ext,s in [(0,a),(1,b)]:co[f'{w}_adaptive_{ext}']=compare(s['best_fixed'],s['adaptive'])
 gates={}
 for plan in ['fixed','best_fixed']:
  gates['plus29_'+plan]=bool(co[f'256_plus29_{plan}']['mean_gain']>=.01 and all(co[f'{w}_plus29_{plan}']['mean_gain']>0 for w in [128,512]))
 for ext in [0,1]:gates[f'adaptive_{ext}']=bool(co[f'256_adaptive_{ext}']['mean_gain']>=.01)
 # C8 exact identity in recorded clean records vs copied counterfactual (one distinct sensor).
 ids=sum(int(r['windows'][str(w)]['sensors']['1']['sha256']==r['windows'][str(w)]['sensors'][str(c)]['sha256']) for r in data for w in W for c in PAIRS)
 out={'held_records':len(data),'held_states':PROTO['held_states'],'scores':score,'comparisons':co,'descriptive_screens':gates,'adoption':'none: one rig, seven held configurations','C7':{k:{j:r[j] for j in ['C7_threshold','C7_healthy_count','C7_false_reject','C7_false_reject_by_state']} for k,r in allres.items()},'C8':{'clean_exact_duplicate_first_second_across_all_pairs_windows':ids,'alias_constructed_duplicate':len(data)*len(W)*len(PAIRS),'physical_calibration_verified':False},'fit_sha':sha(P/'FIT.json'),'predictions_sha':sha(P/'predictions.json'),'held_sha':sha(P/'HELD.json')}
 dump(P/'summary.json',out)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['dev','held','score']);ap.add_argument('--workers',type=int,default=2);a=ap.parse_args()
 assert sha(P/'raw/data3SS.mat')==PROTO['source']['sha256'] and sha(MONO)==PROTO['monolith_sha256']
 if a.mode=='dev':calc(PROTO['dev_states'],P/'DEV.json',a.workers);devfit()
 elif a.mode=='held':
  f=load(P/'FIT.json');assert f['protocol_sha']==sha(P/'PROTOCOL_D.json') and f['code_sha']==sha(P/'s79d.py') and f['dev_sha']==sha(P/'DEV.json');assert Path(P/'PRIVATE_READBACK.txt').is_file()
  calc(PROTO['held_states'],P/'HELD.json',a.workers);evaluate()
 else:evaluate()
if __name__=='__main__':main()
