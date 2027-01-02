import argparse,collections,json,math,os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[env]='1'
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from generate import CONTEXTS,SCALES
from measure import dump,sha
AV={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
def sign(a,b):
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):
  return int((b-a)>32*max(math.ulp(float(a)),math.ulp(float(b))))-int((a-b)>32*max(math.ulp(float(a)),math.ulp(float(b))))
 return None
def features(rows):
 pair=collections.defaultdict(dict)
 for r in rows:pair[r['record']][r['time']]=r
 out=[]
 for i,p in sorted(pair.items()):
  a,b=p[191],p[383];f={};fam={};signs={};direct={};csd={};status=[]
  for n in SCALES:
   a0,b0=a['views'][str(n)],b['views'][str(n)]
   status.extend((a0['status'],b0['status']))
   for k,v in a0['direct'].items():
    w=b0['direct'][k]
    for role,z in [('pre',v),('post',w),('delta',w-v if v is not None and w is not None else None)]:
     key=f'{n}|{k}|{role}';direct[key]=z
     if k in ('sd','lag1','lag2','lag4','increment_sd','diffvar2','diffvar4'):csd[key]=z
   for k,q in a0['fields'].items():
    z=b0['fields'][k];cl=q['class'];fam[k]=cl
    v=q['value'] if q['status'] in AV else None;w=z['value'] if z['status'] in AV else None
    for role,y in [('pre',v),('post',w),('delta',w-v if isinstance(v,(int,float)) and isinstance(w,(int,float)) else None)]:
     f[f'{n}|{k}|{role}']=y
    f[f'{n}|{k}|pre_status']=q['status'];f[f'{n}|{k}|post_status']=z['status']
    signs[f'{n}|{k}|sign']=sign(v,w)
  out.append(dict(record=i,group=a['group'],split=a['split'],label=a['label'],context=a['context'],family=a['family'],stress=a['stress'],direct=direct,csd=csd,fields=f,signs=signs,families=fam,qualified=all(x!='REFUSED_PREFLIGHT' for x in status)))
 return out
def design(rows,names,dev):
 def one(r):return {**r['direct'],**r['fields'],**r['signs']}
 source=[one(r) for r in rows]
 keys=sorted(names);cols=[];discard=0;oods=np.zeros(len(rows),int)
 for k in keys:
  a=[s.get(k) for s in source];vals=[a[i] for i in dev if a[i] is not None]
  if not vals:discard+=1;continue
  if isinstance(vals[0],str):
   for v in sorted(set(vals)):
    z=np.asarray([x==v for x in a],float)
    if z[dev].min()!=z[dev].max():cols.append(z)
   oods+=np.asarray([x is not None and x not in set(vals) for x in a])
  else:
   d=np.asarray(vals,float);lo,hi=d.min(),d.max();m=np.median(d);scale=np.std(d)
   if scale<=32*max(math.ulp(float(lo)),math.ulp(float(hi))):discard+=1;continue
   z=np.array([float(x) if x is not None else m for x in a]);oods+=((z<lo)|(z>hi));cols.append(np.clip((z-m)/scale,-20,20))
   miss=np.array([x is None for x in a],float)
   if miss[dev].min()!=miss[dev].max():cols.append(miss)
 return np.column_stack(cols),discard,oods
def metrics(y,p):
 return {'brier':float(np.mean((p-y)**2)),'accuracy':float(np.mean((p>=.5)==y)),'n':len(y)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('measure');ap.add_argument('pred');ap.add_argument('aggregate');a=ap.parse_args()
 rows=features(json.loads(Path(a.measure).read_text())); y=np.array([r['label'] for r in rows]);g=np.array([r['group'] for r in rows]);split=np.array([r['split'] for r in rows]);ctx=np.array([r['context'] for r in rows]);stress=np.array([r['stress'] for r in rows]);dev=np.where(split=='DEV')[0];cal=np.where(split=='CAL')[0]
 r=rows[0];base=set(r['direct']);f=set(r['fields']);s=set(r['signs']);fam=r['families']
 def ff(cs,src):return {k for k in src if fam[k.split('|')[1]] in cs}
 candidates={'BASE':base,'CSD':set(r['csd']),'29':base|f,'SIGN29':base|s}
 for c in ('C2','C3','C5','C6'):candidates[c]=base|ff([c],f)
 candidates['C2+C6']=base|ff(['C2','C6'],f);candidates['SIGN26']=base|ff(['C2','C6'],s)
 for k in fam:candidates['I:'+k]=base|{j for j in f if j.split('|')[1]==k}
 pool=['BASE','C2','C6','C2+C6','29','SIGN26']
 pred={};diagnostic={};summary={};boot={}
 for name,keys in candidates.items():
  X,discard,ood=design(rows,keys,dev);diagnostic[name]={'dimensions':X.shape[1],'unresolved':discard,'ood_fields':{p:int(ood[split==p].sum()) for p in sorted(set(split))}}
  for model in ('LR','ET'):
   m=LogisticRegression(C=1,solver='liblinear',max_iter=2000,random_state=136) if model=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=3,random_state=136,n_jobs=1)
   m.fit(X[dev],y[dev]);pred[model+':'+name]=m.predict_proba(X)[:,1]
 for model in ('LR','ET'):
  choose=lambda idx:min(pool,key=lambda z:np.mean((pred[model+':'+z][idx]-y[idx])**2))
  global_choice=choose(cal)
  by_context={c:choose(cal[ctx[cal]==c]) for c in CONTEXTS}
  pred[model+':GLOBAL']=pred[model+':'+global_choice].copy()
  pred[model+':SELECT']=np.array([pred[model+':'+by_context[c]][i] for i,c in enumerate(ctx)])
  summary[model]={'global':global_choice,'context':by_context}
 for k,p in pred.items():
  sm={}
  confidence=abs(p-.5);thr=np.sort(confidence[cal])[len(cal)//4]
  for sp in ('DEV','CAL','HELD','TRANSFER'):
   idx=np.where(split==sp)[0];inc=idx[confidence[idx]>=thr];sm[sp]={'overall':metrics(y[idx],p[idx]),'threshold':float(thr),'accepted':metrics(y[inc],p[inc]) if len(inc) else None,'coverage':len(inc)/len(idx),'contexts':{c:metrics(y[ii],p[ii]) for c in CONTEXTS if len(ii:=idx[ctx[idx]==c])},'stress':{c:metrics(y[ii],p[ii]) for c in sorted(set(stress[idx])) if len(ii:=idx[stress[idx]==c])}}
   take=idx[np.argsort(-confidence[idx],kind='stable')[:3*len(idx)//4]];sm[sp]['exact75_descriptive']=metrics(y[take],p[take])
  diagnostic[k]=sm
 rng=np.random.default_rng(136991)
 for model in ('LR','ET'):
  for nm in ('BASE','GLOBAL'):
   idx=np.where(split=='HELD')[0];delta=(pred[model+':'+nm]-y)**2-(pred[model+':SELECT']-y)**2
   vals=[]
   for c in CONTEXTS:
    gg=np.unique(g[idx[ctx[idx]==c]]);v=np.array([delta[g==j].mean() for j in gg]);vals.append(v)
   samples=np.mean(np.stack([v[rng.integers(len(v),size=(4000,len(v)))].mean(axis=1) for v in vals]),axis=0)
   interval=np.quantile(samples,[.00625,.99375]);boot[model+':'+nm]={'gain':float(delta[idx].mean()),'ci98.75':interval.tolist(),'passes':bool(interval[0]>0)}
 # C7 matches null vs positive independent group; descriptive signed feature counts.
 signs={}
 for sp in ('HELD','TRANSFER'):
  for c in CONTEXTS:
   for label in (0,1):
    rr=[r for r in rows if r['split']==sp and r['context']==c and r['label']==label];counter=collections.Counter();pairs=0
    for r in rr:
     for z in r['signs'].values():counter['NA' if z is None else str(z)]+=1
     for n in SCALES:
      q=[v for k,v in r['signs'].items() if k.startswith(str(n)+'|') and v is not None]
      pairs+=sum(v==1 for v in q)*sum(v==-1 for v in q)
    signs[f'{sp}|{c}|{label}']={'directions':dict(counter),'opposed_pairs':pairs}
 dump(a.pred,{'rows':[{k:r[k] for k in ('record','group','split','label','context','stress','family','qualified')} for r in rows],'predictions':{k:p.tolist() for k,p in pred.items()}})
 dump(a.aggregate,{'selection':summary,'diagnostics':diagnostic,'primary':boot,'signs':signs,'families':fam,'fits':len(candidates)*2,'measure_sha256':sha(a.measure)})
if __name__=='__main__':main()
