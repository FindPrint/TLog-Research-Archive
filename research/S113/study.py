"""S113: prospective tool-group split, no future-cut predictors. Source not redistributed."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse, collections, gzip, hashlib, io, itertools, json, math, sys, warnings, zipfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.io import loadmat
from scipy.stats import binomtest
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
HERE=Path(__file__).resolve().parent
CORE=Path(os.environ.get('TLOG_V350',HERE/'../../s110/D/R1/TLog_V3_5_0_Universel_Candidate.py')).resolve()
SOURCE=Path(os.environ.get('MILL_ZIP',HERE/'../source/mill.zip')).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(CORE.read_bytes())=='8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be'
assert sha(SOURCE.read_bytes())=='de9c8685cb0e07b4f39459dc282b49192a3ad660e9577ff99b68dc9994e35d27'
sys.path.insert(0,str(CORE.parent));import TLog_V3_5_0_Universel_Candidate as core
FIELDS=tuple(core.V25_BATTERY_NAMES);REG=core.h8_registry()['fields']
assert len(FIELDS)==29 and set(FIELDS)==set(REG)
CH=('smcAC','smcDC','vib_table','vib_spindle','AE_table','AE_spindle')
N=(128,256,512)
def dump(path,obj):
 b=(json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
 Path(path).write_bytes(gzip.compress(b,mtime=0) if str(path).endswith('.gz') else b)
def read(path):return json.loads(gzip.decompress(Path(path).read_bytes()) if str(path).endswith('.gz') else Path(path).read_bytes())
def scalar(x):
 a=np.asarray(x)
 return float(a.item()) if a.size==1 and np.isfinite(float(a.item())) else None
def load():
 with zipfile.ZipFile(SOURCE) as z:
  assert z.testzip() is None
  a=loadmat(io.BytesIO(z.read('mill.mat')),squeeze_me=True)['mill']
 out={}
 for r in a:
  k=(int(r['case']),int(r['run']));assert k not in out
  out[k]={j:scalar(r[j]) for j in ('VB','time','DOC','feed','material')}
  out[k]['x']={ch:np.asarray(r[ch],float) for ch in CH}
  out[k]['valid']=all(len(v)==9000 and v.ndim==1 and np.isfinite(v).all() for v in out[k]['x'].values())
 return out
def qual(r):return r is not None and r['VB'] is not None and r['VB']>=0 and r['time'] is not None
def pairs(a):
 out=[]
 for (c,t),r in sorted(a.items()):
  q=a.get((c,t+1))
  if qual(r) and qual(q) and r['valid'] and q['time']>r['time']:
   assert all(r[k]==q[k] for k in ('DOC','feed','material'))
   out.append((c,t))
 return out
def num(x):return isinstance(x,(int,float)) and math.isfinite(x)
def corr(a,b):
 if np.ptp(a)==0 or np.ptp(b)==0:return None
 return float(np.corrcoef(a,b)[0,1])
def battery(v):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  res=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=.004,clock_provenance='Goebel & Agogino Readme p3 nominal 250Hz')
 out={}
 for k,r in res['fields'].items():
  val=r['value'];assert val is None or isinstance(val,str) or num(val)
  out[k]={'value':val,'status':r['status'],'support':r.get('support_qualification'),'unit':r['unit'],'class':REG[k]['h8_class'],'temporal':r['temporal_qualification']}
 assert len(out)==29
 return out,res['status']
def simple(v):
 return dict(mean=float(np.mean(v)),std=float(np.std(v)),rms=float(np.sqrt(np.mean(v*v))),spread=float(np.ptp(v)),q10=float(np.quantile(v,.1)),q50=float(np.median(v)),q90=float(np.quantile(v,.9)),lag1=corr(v[1:],v[:-1]),lag2=corr(v[2:],v[:-2]))
def work(task):
 key,row=task
 out={'key':key,'simple':{},'fields':{},'C8':{},'cross':{}}
 for n in N:
  vs={ch:row['x'][ch][4500-n:4500] for ch in CH}
  for ch,v in vs.items():
   name=f'{ch}:{n}';out['simple'][name]=simple(v);out['fields'][name],out['C8'][name]=battery(v)
  for ch1,ch2 in itertools.combinations(CH,2):out['cross'][f'{ch1}:{ch2}:{n}']=corr(vs[ch1],vs[ch2])
 return out
def measure(a,jobs,suffix):
 p=pairs(a);counts=collections.Counter(c for c,t in p)
 q={'source_rows':len(a),'groups':sorted({c for c,t in a}),'valid_signal_rows':sum(r['valid'] for r in a.values()),'qualified_pairs':len(p),'pairs_by_case':dict(sorted(counts.items())),'dev_groups':sum(c<=8 for c in counts),'held_groups':sum(c>8 for c in counts),'nonstandard_signal_rows':[list(k) for k,r in sorted(a.items()) if not r['valid']]}
 dump(HERE/('qualification'+suffix+'.json'),q)
 if min(q['dev_groups'],q['held_groups'])<6:raise SystemExit('NO-GO: insufficient independent cases')
 need=sorted(set(p)|{(c,t-1) for c,t in p if (c,t-1) in a and a[c,t-1]['valid']})
 print('qualified',q,'batteries',len(need)*18,flush=True)
 tasks=[(k,a[k]) for k in need]
 with ProcessPoolExecutor(max_workers=jobs) as ex:
  rows=[]
  for i,r in enumerate(ex.map(work,tasks)):
   rows.append(r)
   if i%10==0:print(i+1,len(tasks),flush=True)
 dump(HERE/('measurements'+suffix+'.json.gz'),rows)
 k=min(k for k in p if k[0]<=8);rng=np.random.default_rng(113)
 null=[]
 for ch in CH:
  v=a[k]['x'][ch][4500-256:4500];x,status=battery(rng.permutation(v))
  null.append(dict(channel=ch,fields=x,status=status))
 dump(HERE/('permutation'+suffix+'.json'),null)
def value(r):
 v=r['value']
 if r['status'] not in ('AVAILABLE_ZERO','AVAILABLE_POINT','AVAILABLE_CATEGORY'):return None
 # A named support status with refusal is never used as a numeric anchor.
 s=r.get('support')
 if isinstance(s,str) and any(w in s.upper() for w in ('REFUS','NON_ESTIMABLE','UNRESOLVED','INVALID','DEGENERATE','INSUFFICIENT')):return None
 return v
def diff(x,y):return float(x-y) if num(x) and num(y) else None
def feats(key,a,m):
 c,t=key;r=a[key];p=a.get((c,t-1));q=a[c,t+1]
 bef=m.get((c,t-1));cur=m[key]
 rate=(r['VB']-p['VB'])/(r['time']-p['time']) if qual(p) and r['time']>p['time'] else None
 ctx={k:r[k] for k in ('VB','time','DOC','feed','material')};ctx.update(run=t,prev_rate=rate)
 base=dict(ctx);full={};sign={}
 for cell,d in cur['simple'].items():
  for k,v in d.items():
   base[f'{cell}:simple:{k}']=v;base[f'{cell}:simple-delta:{k}']=diff(v,bef['simple'][cell][k]) if bef else None
 for cell,v in cur['cross'].items():
  base['cross:'+cell]=v;base['cross-delta:'+cell]=diff(v,bef['cross'][cell]) if bef else None
 for cell,d in cur['fields'].items():
  ch,n=cell.split(':');i=N.index(int(n))
  for k,v in d.items():
   z=value(v);pfx=f'{cell}:field:{k}'
   full[pfx]=z;full[pfx+':status']=v['status'];full[pfx+':support']=v.get('support')
   earlier=value(bef['fields'][cell][k]) if bef else None
   sign[pfx+':cut-delta']=diff(z,earlier)
   sign[pfx+':scale-delta']=diff(z,value(cur['fields'][f'{ch}:{N[i-1]}'][k])) if i else None
 for n in N:
  for x,y in itertools.combinations(CH,2):
   for k in FIELDS:
    a1=sign[f'{x}:{n}:field:{k}:cut-delta'];a2=sign[f'{y}:{n}:field:{k}:cut-delta']
    sign[f'{x}:{y}:{n}:field:{k}:opposition']=int(np.sign(a1)*np.sign(a2)) if num(a1) and num(a2) else None
 return {'key':key,'y':q['VB']-r['VB'],'ctx':ctx,'base':base,'full':full,'sign':sign}
def cols(rows,mode):
 if mode=='CONTEXT':return [r['ctx'] for r in rows]
 if mode=='BASE':return [r['base'] for r in rows]
 if mode=='FULL':return [r['base']|r['full'] for r in rows]
 if mode=='SIGN':return [r['base']|r['full']|r['sign'] for r in rows]
 if mode.startswith('CLASS:'):
  cl=mode.split(':')[1];return [r['base']|{k:v for k,v in r['full'].items() if REG[k.split(':field:')[1].split(':')[0]]['h8_class']==cl} for r in rows]
 if mode.startswith('FLOW:'):
  ch=mode.split(':')[1];return [r['base']|{k:v for k,v in r['full'].items() if k.startswith(ch+':')} for r in rows]
 if mode.startswith('EST:'):
  field=mode.split(':')[1];return [r['base']|{k:v for k,v in r['full'].items() if k.split(':field:')[1].split(':')[0]==field} for r in rows]
 raise ValueError(mode)
def matrix(train,test,mode):
 a,b=cols(train,mode),cols(test,mode);left=[];right=[];drop=0
 for k in sorted(set().union(*(r.keys() for r in a))):
  x=[r.get(k) for r in a];y=[r.get(k) for r in b]
  if any(isinstance(v,str) for v in x):
   cats=sorted(set(v for v in x if isinstance(v,str)))
   for z in cats: left.append([v==z for v in x]);right.append([v==z for v in y])
   # unseen and unavailable explicit
   left.append([v not in cats for v in x]);right.append([v not in cats for v in y]);continue
  keep=[(v,r['key'][0]) for v,r in zip(x,train) if num(v)]
  if len(keep)<4 or len({g for _,g in keep})<2:drop+=1;continue
  ar=np.array([v for v,_ in keep]);med=float(np.median(ar));iqr=float(np.quantile(ar,.75)-np.quantile(ar,.25))
  floor=32*math.ulp(max(float(np.max(np.abs(ar))),1e-300))
  if iqr>floor:
   f=lambda v: float(np.clip((v-med)/iqr,-8,8)) if num(v) else 0.
   left.append([f(v) for v in x]);right.append([f(v) for v in y])
  else:drop+=1
  if any(not num(v) for v in x):left.append([not num(v) for v in x]);right.append([not num(v) for v in y])
 X=np.asarray(left,dtype=float).T;Y=np.asarray(right,dtype=float).T
 assert X.shape[0]==len(a) and Y.shape[0]==len(b) and np.isfinite(X).all() and np.isfinite(Y).all()
 return X,Y,drop
def score(a,m,suffix):
 rows=[feats(k,a,m) for k in pairs(a)]
 dev=[r for r in rows if r['key'][0]<=8];held=[r for r in rows if r['key'][0]>8]
 y=np.array([r['y'] for r in dev]);z=np.array([r['y'] for r in held]);g=np.array([r['key'][0] for r in held])
 gs=np.unique(g);weights=np.array([1/sum(s['key'][0]==r['key'][0] for s in dev) for r in dev]);weights*=len(dev)/sum(weights)
 models={'Ridge':lambda:Ridge(alpha=10),'ExtraTrees':lambda:ExtraTreesRegressor(n_estimators=200,min_samples_leaf=3,max_features=.5,random_state=113,n_jobs=1)}
 losses={};preds={};detail={};counts={}
 def record(name,p):
  assert len(p)==len(z) and np.isfinite(p).all()
  loss=np.abs(p-z);losses[name]=np.array([np.mean(loss[g==j]) for j in gs])
  preds[name]=p.tolist();detail[name]={'mae':float(np.mean(losses[name])),'group_mae':losses[name].tolist(),'sample_mae':float(np.mean(loss))}
 record('PERSIST',np.zeros(len(z)))
 modes=['CONTEXT','BASE','FULL','SIGN']+[f'CLASS:{c}' for c in ('C2','C3','C5','C6')]+[f'FLOW:{ch}' for ch in CH]+[f'EST:{k}' for k in FIELDS]
 for mode in modes:
  X,Y,drop=matrix(dev,held,mode);counts[mode]={'columns':X.shape[1],'dropped_descriptive':drop}
  for name,f in models.items():
   clf=f();clf.fit(X,y,sample_weight=weights);record(name+'_'+mode,clf.predict(Y))
 rng=np.random.default_rng(113);ix=rng.integers(0,len(gs),size=(20000,len(gs)))
 comps={}
 for name in models:
  ref=losses[name+'_BASE']
  for mode in ('FULL','SIGN'):
   key=name+'_'+mode;delta=ref-losses[key];ci=np.quantile(delta[ix].mean(axis=1),[.0125,.9875])
   rel=float(delta.mean()/ref.mean());comps[key]={'relative_gain':rel,'absolute_gain':float(delta.mean()),'ci_97_5':ci.tolist(),'improved_groups':int(np.sum(delta>0)),'sign_test_two_sided':float(binomtest(int(np.sum(delta>0)),int(np.sum(delta!=0)),.5).pvalue) if np.any(delta!=0) else None,'passes':bool(rel>=.05 and ci[0]>0 and detail[key]['mae']<min(detail['PERSIST']['mae'],detail[name+'_CONTEXT']['mae']))}
 status_count=collections.Counter(v['status'] for row in m.values() for d in row['fields'].values() for v in d.values())
 direction=collections.Counter()
 for r in held:
  for k,v in r['sign'].items():
   if k.endswith(':opposition') and v is not None:direction[str(v)]+=1
 result=dict(groups_dev=sorted(set(r['key'][0] for r in dev)),groups_held=gs.tolist(),pairs_dev=len(dev),pairs_held=len(held),batteries=len(m)*18,fields=len(m)*18*29,status_counts=dict(status_count),opposition_counts=dict(direction),models=detail,columns=counts,comparisons=comps,primary_pass=all(comps[n+'_FULL']['passes'] for n in models),external_validation=False,reference4_demonstrated=False)
 dump(HERE/('results'+suffix+'.json'),result)
 dump(HERE/('private_predictions'+suffix+'.json.gz'),dict(held=[r['key'] for r in held],delta=z.tolist(),predictions=preds))
 print(json.dumps({k:result[k] for k in ['groups_dev','groups_held','pairs_dev','pairs_held','batteries','fields','status_counts','opposition_counts','comparisons','primary_pass']},indent=2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--jobs',type=int,default=8);p.add_argument('--suffix',default='');p.add_argument('--score-only',action='store_true');a=p.parse_args()
 data=load()
 if not a.score_only:measure(data,a.jobs,a.suffix)
 m={tuple(r['key']):r for r in read(HERE/('measurements'+a.suffix+'.json.gz'))}
 score(data,m,a.suffix)
