import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import argparse, hashlib,importlib.util,sys,json,gzip,tarfile,math,collections
from pathlib import Path
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
H=Path(__file__).resolve().parent
MON=Path(os.environ.get('TLOG_MONOLITH', H/'../../s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'))
SOURCE=H/'private/train.tar.gz'
SHA='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
SRC_SHA='755746fb5137bad3ba3d6734107bd62353426e7201d401154e07233b303df31b'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(MON)==SHA and sha(SOURCE)==SRC_SHA
sp=importlib.util.spec_from_file_location('m96c',MON);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
FIELDS=list(m.V25_BATTERY_NAMES);assert len(FIELDS)==29
def to_json(p,d):p.write_text(json.dumps(d,sort_keys=True,allow_nan=False,ensure_ascii=False,separators=(',',':'))+'\n')
def metadata():
 with tarfile.open(SOURCE) as tf:
  names=[e.name for e in tf if e.isfile() and e.name.endswith('.gz')]
 groups=sorted(set(n.split('/')[1] for n in names),key=lambda x:hashlib.sha256(('S96-C-20261230:'+x).encode()).hexdigest())
 assert len(groups)==20
 return names,{'DEV':groups[:10],'CAL':groups[10:14],'HELD':groups[14:]}
def load_trials(part):
 names,groups=metadata(); res=[];refused=collections.Counter(); counts=collections.Counter()
 with tarfile.open(SOURCE) as tf:
  for name in sorted(names):
   g=name.split('/')[1]
   if g not in groups[part]:continue
   lines=gzip.decompress(tf.extractfile(name).read()).decode().splitlines()
   header=lines[3].split(',')[0].strip()
   if header not in ('# S2 match','# S2 nomatch'):continue
   y=int(header=='# S2 match')
   if counts[g,y]>=4:continue
   channels={'O1':{},'F3':{}};ok=True
   for line in lines[4:]:
    if line.startswith('#'):continue
    tok=line.split()
    if len(tok)!=4:ok=False;break
    ch=tok[1]
    if ch not in channels:continue
    j=int(tok[2]);v=float(tok[3])
    if j in channels[ch] or not np.isfinite(v):ok=False;break
    channels[ch][j]=v
   if not ok or any(set(v)!=set(range(256)) for v in channels.values()):
    refused['incomplete_or_duplicate']+=1;continue
   x,z=[np.array([channels[ch][j] for j in range(256)]) for ch in ['O1','F3']]
   counts[g,y]+=1
   res.append((g,y,x,z))
 return res,dict(refused),len(groups[part])
def raw(x):
 return [*np.quantile(x,[0,.1,.25,.5,.75,.9,1]),float(np.mean(x)),float(np.std(x))]
def ordered(x):
 f=raw(x)
 for a in np.array_split(x,4):f.extend([float(np.mean(a)),float(np.std(a)),float(a[-1]-a[0]),float(np.mean(np.diff(a)**2))])
 return f
def bat(x):
 r=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1/256,clock_provenance='UCI EEG documented sampling frequency')
 f=[];sts=collections.Counter()
 for k in FIELDS:
  d=r['fields'][k];v=d['value'];s=d['status'];sts[k+'|'+s]+=1
  if k=='SpectralRegime':
   f.extend([int(v=='powerlaw_fbm'),int(v=='powerlaw_fgn'),int(v=='nonqualified_spectrum'),int(v is not None)])
  else:
   ok=s in ('AVAILABLE_POINT','AVAILABLE_ZERO') and v is not None and np.isfinite(float(v))
   f.extend([float(v) if ok else np.nan,int(ok)])
 return f,sts
def transverse(a,b):
 # Simultaneous samples remain paired; no chronological features.
 aa=a-a.mean();bb=b-b.mean();den=np.linalg.norm(aa)*np.linalg.norm(bb)
 corr=float(np.dot(aa,bb)/den) if den else 0.
 c=np.column_stack([a,b]); sv=np.linalg.svd(c-c.mean(axis=0),compute_uv=False)
 ratio=float(sv[1]/sv[0]) if sv[0]>0 else 0.
 # check permutation invariance before scoring
 return raw(a)+raw(b)+[corr,ratio,*raw(a-b),*raw(a+b)]
CONFIG=['TEMP_RAW','COMP_RAW','TRANS_RAW','TEMP_RAW29','COMP_RAW29']
def features(part):
 rows,ref,n=load_trials(part);g=[];ys=[];X={k:[] for k in CONFIG}; statuses=collections.Counter();permutation_max=0
 for group,y,x,z in rows:
  a,b,c=x[:128],x[128:],z[:128]
  ba,sa=bat(a);bb,sb=bat(b);bc,sc=bat(c);statuses.update(sa);statuses.update(sb);statuses.update(sc)
  t=ordered(a)+ordered(b);co=ordered(a)+ordered(c);tr=transverse(a,c)
  idx=np.arange(127,-1,-1);permutation_max=max(permutation_max,float(np.max(np.abs(np.array(tr)-transverse(a[idx],c[idx])))))
  g.append(group);ys.append(y)
  for k,v in [('TEMP_RAW',t),('COMP_RAW',co),('TRANS_RAW',tr),('TEMP_RAW29',t+ba+bb),('COMP_RAW29',co+ba+bc)]:X[k].append(v)
 assert permutation_max<1e-10
 return np.array(g),np.array(ys),{k:np.array(v) for k,v in X.items()},dict(statuses),ref,n,permutation_max
def fitting(dev):
 g,y,X,*_=dev;models={}
 for k in CONFIG:
  for name in ('LR','ET'):
   c=LogisticRegression(C=.5,max_iter=2000,random_state=96031) if name=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,max_features='sqrt',random_state=96031,n_jobs=1)
   models[k+'|'+name]=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),c).fit(X[k],y)
 return models
def pred(data,models):
 return {k:v.predict_proba(data[2][k.split('|')[0]])[:,1] for k,v in models.items()}
def cal_tune(data,p):
 y=data[1];cuts={}
 for k,a in p.items():
  c=np.maximum(a,1-a);e=(a>=.5)!=y
  opts=[(float(e[c>=q].mean()),-float((c>=q).mean()),float(q)) for q in sorted(set(c.tolist()+[.5])) if (c>=q).mean()>=.8]
  cuts[k]=min(opts)[2]
 return cuts
def aggregate(d):
 g,y,X,st,ref,n,err=d
 return dict(groups_planned=n,groups_qualified=len(set(g)),trials=len(y),positive=int(y.sum()),refused=ref,field_statuses=st,batteries=3*len(y),permutation_max=err)
def main():
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','held','replay']);p.add_argument('--output',default='results.json');args=p.parse_args()
 dev=features('DEV');cal=features('CAL');fits=fitting(dev);cuts=cal_tune(cal,pred(cal,fits))
 freeze=dict(protocol=sha(H/'PROTOCOL_FR.md'),script=sha(H/'run.py'),monolith=SHA,source=SRC_SHA,dev=aggregate(dev),cal=aggregate(cal),thresholds=cuts)
 fp=H/'PREHELD.json'
 if args.stage=='freeze': assert not fp.exists();to_json(fp,freeze);return
 assert json.loads(fp.read_text())==freeze
 h=features('HELD');g,y,*_=h;pp=pred(h,fits);scores={};pairs={};groups=sorted(set(g)); losses={}
 for k,a in pp.items():
  l=(a-y)**2;losses[k]=np.array([l[g==s].mean() for s in groups]);conf=np.maximum(a,1-a);keep=conf>=cuts[k];wrong=(a>=.5)!=y
  scores[k]=dict(Brier=float(losses[k].mean()),error=int(wrong.sum()),coverage=float(keep.mean()),risk=float(wrong[keep].mean()) if keep.any() else None)
 rng=np.random.default_rng(96032); idx=rng.integers(0,len(groups),size=(10000,len(groups)))
 for model in ('LR','ET'):
  for old,new in [('TEMP_RAW','COMP_RAW'),('TEMP_RAW','TRANS_RAW'),('COMP_RAW','COMP_RAW29')]:
   d=losses[old+'|'+model]-losses[new+'|'+model];ci=np.quantile(d[idx].mean(axis=1),[.005,.995]);gain=float(d.mean());pairs[old+'->'+new+'|'+model]=dict(gain=gain,ci99=ci.tolist(),pass_gate=bool(gain>=.01 and ci[0]>0))
 r=dict(freeze=freeze,held=aggregate(h),scores=scores,contrasts=pairs,gates_pass=sum(v['pass_gate'] for v in pairs.values()),gates_total=len(pairs))
 to_json(H/args.output,r)
if __name__=='__main__':main()
