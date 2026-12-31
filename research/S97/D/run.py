import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import collections,hashlib,importlib.util,json,sys,argparse
from pathlib import Path
import numpy as np
from fetch import P,H,tree,split
S96=Path(os.environ.get('S96_C_SOURCE',H/'../../s96/C/run.py')).resolve()
sp=importlib.util.spec_from_file_location('s96c',S96);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(part,source):
 if source=='UCI':return m.load_trials(part)
 gs=split(tree())[part];rows=[];ref=collections.Counter()
 for g in gs:
  p=P/(g+'.npz')
  if not p.is_file():ref['unavailable_or_unqualified']+=1;continue
  meta=json.loads((P/(g+'.private.json')).read_text());assert sha(p)==meta['local_npz_sha256']
  with np.load(p,allow_pickle=False) as z:
   for x,y in zip(z['X'],z['y']):rows.append((g,int(y),x[:,0],x[:,1]))
 return rows,dict(ref),len(gs)
def bat_src(x,source):
 if source=='UCI':return m.bat(x)
 r=m.m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1/256,clock_provenance='OpenNeuro ds006979 v1.0.1 documented 512Hz; polyphase 256Hz')
 f=[];sts=collections.Counter()
 for k in m.FIELDS:
  d=r['fields'][k];v=d['value'];st=d['status'];sts[k+'|'+st]+=1
  if k=='SpectralRegime':
   f.extend([int(v=='powerlaw_fbm'),int(v=='powerlaw_fgn'),int(v=='nonqualified_spectrum'),int(v is not None)])
  else:
   ok=st in ('AVAILABLE_POINT','AVAILABLE_ZERO') and v is not None and np.isfinite(float(v))
   f.extend([float(v) if ok else np.nan,int(ok)])
 return f,sts
def features(part,source):
 rows,ref,n=load(part,source);g=[];ys=[];X={k:[] for k in m.CONFIG};status=collections.Counter();ratio=[];err=0
 for group,y,x,z in rows:
  a,b,c=x[:128],x[128:],z[:128]
  ba,sa=bat_src(a,source);bb,sb=bat_src(b,source);bc,sc=bat_src(c,source);status.update(sa);status.update(sb);status.update(sc)
  t=m.ordered(a)+m.ordered(b);co=m.ordered(a)+m.ordered(c);tr=m.transverse(a,c)
  ix=np.arange(127,-1,-1);err=max(err,float(np.max(np.abs(np.array(tr)-m.transverse(a[ix],c[ix])))))
  ratio.append(float(np.mean(np.diff(a)**2)/max(1e-20,np.var(a))))
  g.append(group);ys.append(y)
  for k,v in [('TEMP_RAW',t),('COMP_RAW',co),('TRANS_RAW',tr),('TEMP_RAW29',t+ba+bb),('COMP_RAW29',co+ba+bc)]:X[k].append(v)
 assert err<1e-8
 return np.array(g),np.array(ys),{k:np.array(v) for k,v in X.items()},dict(status),ref,n,err,np.array(ratio)
def aggregate(d):return m.aggregate(d[:7])
def adapt(dev,cal,pp):
 q=float(np.median(dev[-1]));strata=cal[-1]>q;choices={}
 for model in ('LR','ET'):
  opts=[]
  for s in (False,True):
   ix=strata==s;y=cal[1][ix];keys=['TEMP_RAW29|'+model,'COMP_RAW29|'+model]
   losses=[float(np.mean((pp[k][ix]-y)**2)) if ix.any() else 0 for k in keys];opts.append(keys[int(losses[1]<losses[0])])
  choices[model]=opts
 return q,choices
def adpred(data,pp,q,choices):
 for model,(a,b) in choices.items():pp['ADAPT_RAW29|'+model]=np.where(data[-1]>q,pp[b],pp[a])
 return pp
def build():
 out={};fs={}
 for source in ('UCI','EXT'):
  dev=features('DEV',source);cal=features('CAL',source)
  if len(set(dev[0]))<2 or len(set(cal[0]))<1:
   fs[source]={'development':aggregate(dev),'calibration':aggregate(cal),'qualified':False};continue
  fits=m.fitting(dev);p=m.pred(cal,fits);q,c=adapt(dev,cal,p);p=adpred(cal,p,q,c);cuts=m.cal_tune(cal,p)
  fs[source]={'development':aggregate(dev),'calibration':aggregate(cal),'qualified':True,'thresholds':cuts,'adaptive_cut':q,'adaptive_choices':c}
  out[source]=(fits,cuts,q,c)
 return out,fs
def score(h,fits,cuts,q,c):
 p=adpred(h,m.pred(h,fits),q,c);g,y=h[:2];groups=sorted(set(g));scores={};losses={};duels={}
 for k,a in p.items():
  l=(a-y)**2;losses[k]=np.array([l[g==s].mean() for s in groups]);keep=np.maximum(a,1-a)>=cuts[k];wrong=(a>=.5)!=y
  scores[k]=dict(Brier=float(losses[k].mean()),error=int(wrong.sum()),coverage=float(keep.mean()),risk=float(wrong[keep].mean()) if keep.any() else None)
 idx=np.random.default_rng(97042).integers(0,len(groups),size=(10000,len(groups)))
 for model in ('LR','ET'):
  for old,new in [('TEMP_RAW','COMP_RAW'),('TEMP_RAW','TRANS_RAW'),('COMP_RAW','COMP_RAW29'),('TEMP_RAW29','ADAPT_RAW29'),('COMP_RAW29','ADAPT_RAW29')]:
   d=losses[old+'|'+model]-losses[new+'|'+model];ci=np.quantile(d[idx].mean(axis=1),[.005,.995]);gain=float(d.mean());duels[old+'->'+new+'|'+model]=dict(gain=gain,ci99=ci.tolist(),pass_gate=bool(len(groups)>=4 and gain>=.01 and ci[0]>0))
 return dict(scores=scores,contrasts=duels,gates_pass=sum(v['pass_gate'] for v in duels.values()),gates_total=len(duels))
def main():
 a=argparse.ArgumentParser();a.add_argument('stage',choices=['freeze','held','replay']);a.add_argument('--output',default='results.json');p=a.parse_args()
 fits,f=build();freeze=dict(protocol=sha(H/'PROTOCOL_FR.md'),fetch=sha(H/'fetch.py'),script=sha(H/'run.py'),UCI_script=sha(S96),monolith=m.SHA,source_tree='436ddfecaac6def951412f8155c84511e5b143c1',fit=f)
 fp=H/'PREHELD.json'
 if p.stage=='freeze':assert not fp.exists();m.to_json(fp,freeze);return
 assert json.loads(fp.read_text())==freeze
 h=features('HELD','EXT');out={}
 if len(set(h[0]))>=2:
  for source,args in fits.items():out[source]=score(h,*args)
 m.to_json(H/p.output,dict(freeze=freeze,held=aggregate(h),transfers=out))
if __name__=='__main__':main()
