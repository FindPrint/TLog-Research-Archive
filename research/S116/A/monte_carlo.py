"""Grouped DEV-only subset selection; all HELD scores solely exploratory."""
import duel_R1 as d
import numpy as np,json,gzip,itertools
def main():
 rows=json.loads(gzip.decompress((d.H/'measurements.json.gz').read_bytes()));dev=[r for r in rows if r['split']==0];held=[r for r in rows if r['split']==1];fam=sorted({d.REG[f]['h8_class'] for f in d.FIELDS})
 rng=np.random.default_rng(1162027);draws={}
 for K in (4,8,12,16):
  for method in ('UNIFORM','BALANCED'):
   S=set()
   while len(S)<24:
    f=tuple(sorted(rng.choice(d.FIELDS,K,replace=False).tolist())) if method=='UNIFORM' else tuple(sorted(sum((rng.choice([x for x in d.FIELDS if d.REG[x]['h8_class']==c],K//4,replace=False).tolist() for c in fam),[])))
    assert len(f)==K and len(set(f))==K;S.add(f)
   draws[f'{K}:{method}']=sorted(S)
 out={'scope':'EXPLORATORY_REUSED_HELD_DEV_ONLY_SELECTION','seed':1162027,'draws':draws,'tasks':{},'checks':0}
 taskarms=[('PHYS_FILTER',('PHYS','FILTER')),('TRANSPORT_SHAM',('TRANSPORT','SHAM'))]
 yy=np.tile([1,0],32);g=np.repeat(np.arange(32),2)
 for task,arms in taskarms:
  A=[d.features(r,512,a,d.CH,'BASE29') for r in dev for a in arms];B=[d.features(r,512,a,d.CH,'BASE29') for r in held for a in arms]
  def dat(F):
   F=set(F);sel=lambda x:{k:v for k,v in x.items() if ':DESC:' in k or k.split(':')[1] in F}
   return [sel(x) for x in A],[sel(x) for x in B]
  def fit_eval(X,Y,train,truth,model='LR'):
   x,y,_=d.transform(X,Y);m=d.LogisticRegression(C=1,max_iter=1000,random_state=116) if model=='LR' else d.ExtraTreesClassifier(n_estimators=100,min_samples_leaf=3,random_state=116,n_jobs=1)
   p=m.fit(x,train).predict_proba(y)[:,1];v=float(np.mean((p-truth)**2));assert 0<=v<=1;out['checks']+=1;return v
  def cv(A):
   v=[]
   for f in range(4):
    tr=np.where(g%4!=f)[0];te=np.where(g%4==f)[0]
    assert not set(g[tr])&set(g[te]);v.append(fit_eval([A[i] for i in tr],[A[i] for i in te],yy[tr],yy[te]))
   return float(np.mean(v))
  R={}
  for label,F in [('BASE',[]),('BASE29',d.FIELDS)]:
   x,y=dat(F);R[label]={'dev_cv':cv(x),'held_LR':fit_eval(x,y,yy,yy),'held_ET':fit_eval(x,y,yy,yy,'ET')}
  for key,sub in draws.items():
   r=[]
   for F in sub:
    x,y=dat(F);r.append(dict(fields=list(F),dev_cv=cv(x),held_LR=fit_eval(x,y,yy,yy)))
   winner=min(r,key=lambda x:(x['dev_cv'],x['fields']));x,y=dat(winner['fields']);winner=dict(winner);winner['held_ET']=fit_eval(x,y,yy,yy,'ET')
   heldscores=np.array([k['held_LR'] for k in r]);R[key]={'selected_on_DEV':winner,'held_LR_q10_q50_q90':np.quantile(heldscores,[.1,.5,.9]).tolist(),'draw_scores':r}
  out['tasks'][task]=R;print(task,flush=True)
 d.dump(d.H/'monte_carlo.json',out)
 print(out['checks'],flush=True)
if __name__=='__main__':main()
