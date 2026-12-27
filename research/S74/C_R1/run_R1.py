"""S74-C-R1 deployment order fix only; no refit. R0 inputs/fit sealed.
Fresh reserve uses identical held generator phase=1, NEW seed namespace.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import pathlib,argparse,json,hashlib,math,itertools
import numpy as np
from scipy.stats import binomtest
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import run_R0 as r0
P=pathlib.Path(__file__).resolve().parent
FITSHA='cacc53a283b656b0db41396e251879a006d549e5dade3d6d31dadd88ae03d092'
R0_SHA='3484d6658854ac4ce2cf77b677f7ed94e3686f82ab493fefbdeedeacf46d218b'
DEV_SHA='f4bbe85a802b8dc7178a21de01c499c2e91725995bdb4a6ad481be84211ada60'
FRESH_SEED=7403991
BOOT_SEED=7403001
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def dump(p,x):p.parent.mkdir(parents=True,exist_ok=True);r0.dump(p,x)
def loadfit():
 assert sha(P/'run_R0.py')==R0_SHA and sha(P/'FIT_FROZEN.json')==FITSHA
 return json.loads((P/'FIT_FROZEN.json').read_text())
def corrected_design(ms,groups):
 # Preserve numeric S order and all group/within-group lists exactly as used in R0 fit.
 skeys=sorted((k for k in ms if k.startswith('S') and k[1:].isdigit()),key=lambda k:int(k[1:]))
 assert skeys==[f'S{i}'for i in range(len(skeys))] and len(skeys)==11
 order=skeys+sum(groups,[]);assert len(order)==len(set(order))
 out=[];weights={}
 for k in skeys:
  weights[k]=1/math.sqrt(len(skeys)*ms[k].shape[1]);out.append(ms[k]*weights[k])
 for group in groups:
  for k in group:
   weights[k]=1/math.sqrt(len(groups)*len(group)*ms[k].shape[1]);out.append(ms[k]*weights[k])
 return np.column_stack(out),weights,order
def prediction(X,v,fit,k):
 coef=np.asarray(v['ridge']['coef']);bias=np.asarray(v['ridge']['intercept']);assert X.shape[1]==coef.shape[0]
 p=X@coef+bias
 return np.asarray(fit['chain_centroids'])[p.argmax(1)] if k=='Chain' else np.clip(p,0,1)
def dev_audit(rows,fit,out):
 # Reconstitute pre-processing in original fit's in-memory insertion order from DEV
 # archive; values compared exactly to untouched serialized prep, no coefficient fitting.
 assert len(rows)==64
 ms={};canonical={};count=0
 for a in ('none','extra','red'):
  fs=[r0.f_row(r,a)for r in rows];prep=r0.prep(fs);assert prep==fit['prep'][a]
  ms[a]=r0.fieldmat(fs,prep);canonical[a]=r0.fieldmat(fs,fit['prep'][a]);count+=1
 Y=np.array([r['bits']for r in rows]);results={};schema={}
 for k,v in fit['models'].items():
  a=r0.which(k);x,w=r0.design(ms[a],v['groups']);xx,ww,order=corrected_design(canonical[a],v['groups'])
  assert np.array_equal(x,xx) and w==ww==v['weights']
  coef=np.asarray(v['ridge']['coef']);assert x.shape[1]==coef.shape[0]
  p=prediction(x,v,fit,k);pp=prediction(xx,v,fit,k);assert np.array_equal(p,pp)
  results[k]={'rows':len(p),'columns':x.shape[1],'coef_shape':list(coef.shape),'design_equal':True,'prediction_equal':True,'pred_sha256':hashlib.sha256(np.asarray(pp,dtype='<f8').tobytes()).hexdigest()}
  schema[k]=order
 dump(out/'DEV_DESIGN_AUDIT.json',dict(models=results,count=len(results),preps_equal=count,model_fit_sha256=FITSHA,refit=False))
 dump(out/'FEATURE_ORDER.json',schema)
 return schema
def evaluate(rows,fit,order=None):
 Y=np.array([r['bits']for r in rows]);ms={a:r0.fieldmat([r0.f_row(r,a)for r in rows],fit['prep'][a])for a in ('none','extra','red')};Pred={};res={}
 for k,v in fit['models'].items():
  X,w,o=corrected_design(ms[r0.which(k)],v['groups']);assert w==v['weights']
  if order is not None:assert o==order[k]
  p=prediction(X,v,fit,k);Pred[k]=p.tolist();err=(Y-p)**2
  res[k]={'brier':float(err.mean()),'axis_brier':err.mean(0).tolist(),'errors':((p>=.5)!=Y).sum(0).tolist(),'df':v['ridge']['df']}
 assert Pred['H4']==Pred['H5']==Pred['H7core']
 tests={};pvs=[];rng=np.random.default_rng(np.random.SeedSequence([BOOT_SEED,100]));boot=rng.integers(0,len(Y),(5000,len(Y)))
 for ref in ('UniformExtra','H7red','H7core','S_extra'):
  d=((Y-np.asarray(Pred[ref]))**2-(Y-np.asarray(Pred['H7extra']))**2).mean(1);ci=np.quantile(d[boot].mean(1),[.025,.975]);pos=(d>1e-12).sum();neg=(d<-1e-12).sum();p=float(binomtest(pos,pos+neg,.5,alternative='greater').pvalue)if pos+neg else 1.;tests[ref]=dict(gain=float(d.mean()),CI95=ci.tolist(),wins=int(pos),losses=int(neg),p=p);pvs.append((p,ref))
 adj=0
 for i,(p,k) in enumerate(sorted(pvs)):
  adj=max(adj,min(1,p*(4-i)));v=tests[k];v.update(holm=adj,passed=bool(v['gain']>=.01 and v['CI95'][0]>0 and adj<=.05))
 return dict(results=res,tests=tests,predictions=Pred)
def fresh_group(i,source):
 # Original code changed only in global seed namespace, mechanistic phase remains HELD=1.
 r0.SEED=FRESH_SEED
 return r0.extract(i,1,source)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['DEV_AUDIT','POSTHOC','FRESH']);ap.add_argument('--r0',type=pathlib.Path,default=P.parent/'C');ap.add_argument('--source',type=pathlib.Path);ap.add_argument('--out',type=pathlib.Path,default=P);ap.add_argument('--workers',type=int,default=2);a=ap.parse_args();out=a.out;fit=loadfit()
 if a.stage=='DEV_AUDIT':
  assert sha(a.r0/'DEV/RAW.json')==DEV_SHA
  dev_audit(json.loads((a.r0/'DEV/RAW.json').read_text()),fit,out)
 elif a.stage=='POSTHOC':
  schema=json.loads((P/'FEATURE_ORDER.json').read_text());rows=json.loads((a.r0/'HELD/RAW.json').read_text());d=evaluate(rows,fit,schema);d.update(scope='POSTHOC_EXPOSED_HELD_SOFTWARE_CORRECTION_NOT_FRESH_CONFIRMATION',original_held_SHA256=sha(a.r0/'HELD/RAW.json'),fit_sha256=FITSHA)
  dump(out/'POSTHOC_RESULTS.json',d)
 else:
  assert a.source and sha(a.source)==r0.SOURCE
  # Independent GO is the parent workflow; run only after authorization.
  assert (P/'GO_R1.txt').is_file()
  schema=json.loads((P/'FEATURE_ORDER.json').read_text());assert sha(P/'FIT_FROZEN.json')==FITSHA
  with ProcessPoolExecutor(max_workers=a.workers)as ex:rows=list(ex.map(partial(fresh_group,source=str(a.source)),range(64)))
  dump(out/'FRESH_RAW.json',rows);d=evaluate(rows,fit,schema);d.update(scope='FRESH_INDEPENDENT_RESERVE_NO_REFIT',seed_namespace=FRESH_SEED,phase=1,fit_sha256=FITSHA)
  dump(out/'FRESH_RESULTS.json',d)
if __name__=='__main__':main()
