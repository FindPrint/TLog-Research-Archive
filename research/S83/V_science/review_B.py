"""Targeted independent review of frozen B and warmup supplement outputs.
No model or trace recomputation; exact group denominators, signed mean contrasts,
permutation/CI/Holm, qualification and operational scores. Synthetic data only.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import hashlib,gzip,json,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]/'B';N=0
H=['micro','meso','macro'];ENDS=[112,176,240];FAM=['PH_level','PH_trend','PH_variance','PH_slow','PH_dynamic','INST_level','INST_trend','INST_gain','NULL']

def ck(q,l):
 global N
 if not bool(q):raise AssertionError(l)
 N+=1

def close(a,b,l,tol=1e-11):ck(np.allclose(a,b,atol=tol,rtol=tol),l)
def read(f):
 p=R/f;return json.loads(gzip.decompress(p.read_bytes())) if p.suffix=='.gz' else json.loads(p.read_text())
def ver(f):
 for row in (R/f).read_text().splitlines():
  d,n=row.split(maxsplit=1);ck(hashlib.sha256((R/n.lstrip('* ')).read_bytes()).hexdigest()==d,'manifest '+f)
def wilson(k,n):
 if not n:return None
 p=k/n;z=1.959963984540054;return (p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
def holm(p):
 order=sorted(range(len(p)),key=lambda i:p[i]);q=[0.]*len(p);old=0.
 for i,j in enumerate(order):old=min(1.,max(old,p[j]*(len(p)-i)));q[j]=old
 return q

def check_main():
 for f in ['PRE_DEV.sha256','PREHELD.sha256','SUPPLEMENT_PREDEV.sha256','SUPPLEMENT_PREHELD.sha256']:ver(f)
 p=read('held/predictions.json.gz');s=read('held/summary.json');z=read('dev/fit.json');groups=read('held/held_groups.json.gz');dev=read('dev/dev_groups.json.gz');calneg=read('dev/cal_neg_groups.json.gz');ck(len(p)==len(groups)==len(dev)==108 and len(calneg)==48,'group counts')
 ck(len({v['id'] for v in p})==108 and len(set([v['id'] for v in dev])&set([v['id'] for v in p]))==0,'group identifiers');gby={g['id']:g for g in groups};ck(set(gby)=={v['id'] for v in p},'prediction align')
 for v in p:
  g=gby[v['id']];ck(v['truth']==g['truth'] and v['family']==g['family'] and v['onset']==g['onset'],'meta align');ck(len(v['predictions'])==len(z['models'])==408,'prediction coverage');ck(all(np.isfinite(x) and 0<=x<=1 for x in v['predictions'].values()),'finite probabilities')
  for h,end in zip(H,ENDS):
   ck(v['truth'][h]==int(v['family'].startswith('PH') and v['onset'] is not None and v['onset']<end),'independent target')
   for rr in g['views'][h].values():ck(rr['exact_support']==[32,end] and rr['n']==end-32==rr['valid_slots'],'same analyzed support')
 fam=np.array([v['family'] for v in p]);on=np.array([v['onset'] is not None and v['onset']<176 for v in p]);y=np.array([v['truth']['meso'] for v in p]);allg=np.ones(108,dtype=bool);pl=(fam=='PH_level')&on;pt=(fam=='PH_trend')&on;inst=(fam=='INST_trend')&on
 for f in FAM:ck(sum(fam==f)==12,'12 per family')
 pre='meso/meso/'
 def err(k):return (np.array([v['predictions'][pre+k] for v in p])-y)**2
 contrasts=[(err('raw/simple')-err('raw/29'),allg,{}), (err('raw/29')-err('robust_residual/29'),allg,{'PH_trend':pt}), (err('robust_residual/29')-err('robust_pair/29'),pl|pt,{'PH_level':pl,'PH_trend':pt}), (err('raw/29')-err('robust_pair/29'),allg,{'PH_level':pl,'PH_trend':pt}), (err('raw/29')-err('ols_pair/29'),allg,{})]
 vals=[];pvals=[]
 for i,(g,mask,ss) in enumerate(contrasts):
  v=g[mask];n=len(v);rng=np.random.default_rng(np.random.SeedSequence([838200,i+1,0]));bs=v[rng.integers(n,size=(5000,n))].mean(axis=1);sg=rng.choice([-1.,1.],size=(9999,n));p0=(1+np.sum((sg@v)/n>=v.mean()))/10000;ci=np.quantile(bs,[.025,.975]);sub={k:float(g[mask&si].mean()) for k,si in ss.items()};old=s['gates'][i]
  ck(n==old['n'] and old['coverage']==1.,'gate denominator');close(v.mean(),old['gain'],'gain');close(p0,old['p'],'normalized signed perm means');close(ci,old['ci95'],'paired bootstrap');
  for k,q in sub.items():close(q,old['subgroups'][k],'subgroup gain')
  # Protocol demands strictly positive subgroup for G3; G2/G4 only nondegradation.
  prepass=bool(v.mean()>=.01 and ci[0]>0 and all(q>0 if i==2 else q>=0 for q in sub.values()));codepass=bool(v.mean()>=.01 and ci[0]>0 and all(q>=0 for q in sub.values()));ck(codepass==old['pass_preholm'],'frozen preliminary gate')
  vals.append(dict(n=n,gain=float(v.mean()),p=p0,ci95=ci.tolist(),subgroups=sub,prepass=prepass,code_prepass=codepass));pvals.append(p0)
 for i,(v,q) in enumerate(zip(vals,holm(pvals))):
  old=s['gates'][i];close(q,old['holm_p'],'Holm');v['p_holm']=q;v['pass']=bool(v['prepass'] and q<=.05);ck(v['pass']==old['passed'],'gate with strict protocol subgroup')
 # All model overall Briers and primary operational counts, but no field refit.
 for k,tab in s['models'].items():
  h,t,*_=k.split('/');pp=np.array([a['predictions'][k] for a in p]);yy=np.array([a['truth'][t] for a in p]);close(np.mean((pp-yy)**2),tab['all']['Brier'],'overall Brier');ck(tab['all']['n']==108,'no dropped group')
  if k in z['thresholds']:
   th=z['thresholds'][k];a=pp>th['threshold'] if th['threshold'] is not None else np.zeros(len(p),bool);n=sum(yy==0);nn=sum(yy==1);fp=sum(a&(yy==0));tp=sum(a&(yy==1));ck(tab['all']['positives']==nn and tab['all']['negatives']==n and tab['all']['FP']==fp and tab['all']['TP']==tp,'all alarm counts')
   close(wilson(fp,n),tab['all']['wilson95_FPR_upper'],'Wilson')
   scores=sorted(th['scores']);rank=math.ceil(.90*(len(scores)+1));ck(len(scores)==48 and rank==th['rank'],'threshold CAL count');close(scores[rank-1],th['threshold'],'CAL order')
 def op(k):
  pp=np.array([v['predictions'][pre+k] for v in p]);a=pp>z['thresholds'][pre+k]['threshold'];neg=y==0;pos=y==1
  return dict(inst_n=int(inst.sum()),inst_FP=int(np.sum(a&inst)),inst_fpr=float(np.mean(a[inst])),pos_n=int(pos.sum()),tp=int(np.sum(a&pos)),tpr=float(np.mean(a[pos])),neg_n=int(neg.sum()),fp=int(np.sum(a&neg)),fpr=float(np.mean(a[neg])),upper=wilson(int(np.sum(a&neg)),int(neg.sum())))
 raw=op('raw/29');rr=op('robust_residual/29');g6=s['gate6_operating'];close(raw['inst_fpr'],g6['artifact_trend_fpr_raw'],'G6 raw FPR');close(rr['inst_fpr'],g6['artifact_trend_fpr_robust'],'G6 residual FPR');close(raw['tpr'],g6['physical_tpr_raw'],'G6 raw TPR');close(rr['tpr'],g6['physical_tpr_robust'],'G6 robust TPR');close(rr['upper'],g6['robust_global_fpr_upper'],'G6 Wilson');pass6=bool(raw['inst_fpr']-rr['inst_fpr']>=.1 and rr['tpr']-raw['tpr']>=-.05 and rr['upper']<=.2);ck(pass6==g6['passed'],'G6')
 null=read('held/null_decisions.json.gz');n0=read('dev/null_dev.json.gz');nc=read('dev/null_cal.json.gz');nh=read('held/null_held.json.gz');ck(len(n0)==24 and len(nc)==48 and len(nh)==len(null)==64,'null banks')
 cal=z['nullfit']['global_cal'];ck(len(cal)==48,'null CAL ranks')
 for row in null:
  if row['score'] is not None:close((1+sum(v>=row['score'] for v in cal if v is not None))/(1+sum(v is not None for v in cal)),row['p'],'null conformal rank')
 nn=sum(v['p'] is not None for v in null);kk=sum(v['p'] is not None and v['p']<=.05 for v in null);g7=s['gate7_null'];ck(nn==g7['n'] and kk==g7['false_alerts'],'G7 count');close(wilson(kk,nn),g7['wilson95_upper'],'G7 Wilson');pass7=bool(nn/64>=.9 and wilson(kk,nn)<=.1);ck(pass7==g7['passed'],'G7')
 aliases=read('held/aliases.json.gz');ck(len(aliases)==24,'alias pairs');
 for r in aliases:
  ck(hashlib.sha256(np.asarray(r['shared_observed'],dtype='<f8').tobytes()).hexdigest()==r['observed_sha256'],'alias hash');ck(r['same_features'] and r['same_predictions'] and r['physical_truth_left']!=r['physical_truth_right'],'alias equality recorded')
 ck(s['alias']=={'pairs':24,'exact_feature_prediction':24},'alias summary')
 return dict(groups=108,models=408,predictions=108*408,gates=[r['pass'] for r in vals]+[pass6,pass7],paired=vals,operational={'raw':raw,'robust_residual':rr},null={'n':nn,'false_alerts':kk,'wilson95_upper':wilson(kk,nn)},alias_pairs=24,macro_orientations=9)

def check_warmup():
 fit=read('supplement_dev/fit.json');pred=read('supplement_held/predictions.json.gz');score=read('supplement_held/scores.json');features=read('supplement_held/held_features.json.gz');p0=read('held/predictions.json.gz');po={v['id']:v for v in p0};ck(len(pred)==len(features)==108 and len(fit['models'])==18,'supplement count')
 for g in features:
  for h,end in zip(H,ENDS):ck(g['h'][h]['support']==[0,end] and g['h'][h]['n']==end,'full prefix support')
 for p in pred:ck(p['truth']==po[p['id']]['truth'] and len(p['predictions'])==18,'same group labels, no new data')
 for k,s in score.items():
  t=k.split('/')[1];y=np.array([v['truth'][t] for v in pred]);p=np.array([v['predictions'][k] for v in pred]);close(np.mean((p-y)**2),s['Brier'],'warmup Brier');
  if k in fit['thresholds']:
   q=fit['thresholds'][k];rank=math.ceil(.90*(len(q['scores'])+1));ck(len(q['scores'])==48 and rank==q['rank'],'supplement CAL count');close(sorted(q['scores'])[rank-1],q['threshold'],'supplement rank');a=p>q['threshold'];ck(int(np.sum(a&(y==1)))==s['TP'] and int(np.sum(a&(y==0)))==s['FP'] and int(np.sum(y==1))==s['positives'] and int(np.sum(y==0))==s['negatives'],'warmup alarm counts')
 return dict(groups=108,models=18,scope='descriptive only; frozen separately before HELD; no primary gate altered',meso={k:v for k,v in score.items() if k.startswith('meso/meso/')})

if __name__=='__main__':
 s=check_main();w=check_warmup();print(json.dumps(dict(status='PASS',assertions=N,main=s,warmup=w),sort_keys=True,indent=2,allow_nan=False))
