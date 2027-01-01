"""Exploratory all family subsets and 29 individual fields; no HELD selection."""
import duel_R1 as d
import itertools,json,gzip
import numpy as np
def main():
 rows=json.loads(gzip.decompress((d.H/'measurements.json.gz').read_bytes()));dev=[r for r in rows if r['split']==0];held=[r for r in rows if r['split']==1];families=sorted({d.REG[k]['h8_class'] for k in d.FIELDS});assert len(families)==4
 truth=np.tile([1,0],len(held));train=np.tile([1,0],len(dev));out={'scope':'EXPLORATORY_PREVIOUSLY_SEEN_RESERVE','groups_dev':len(dev),'groups_held':len(held),'subsets':15,'individuals':29,'tasks':{},'checks':0}
 for name,arms in [('PHYS_FILTER',('PHYS','FILTER')),('TRANSPORT_SHAM',('TRANSPORT','SHAM'))]:
  allD=[d.features(r,512,a,d.CH,'BASE29') for r in dev for a in arms];allH=[d.features(r,512,a,d.CH,'BASE29') for r in held for a in arms]
  def score(fields):
   def select(x):
    return {k:v for k,v in x.items() if ':DESC:' in k or k.split(':')[1] in fields}
   X,Y,n=d.transform([select(x) for x in allD],[select(x) for x in allH]);res={}
   for k,m in [('LR',d.LogisticRegression(C=1,max_iter=1000,random_state=116)),('ET',d.ExtraTreesClassifier(n_estimators=100,min_samples_leaf=3,random_state=116,n_jobs=1))]:
    pr=m.fit(X,train).predict_proba(Y)[:,1];err=float(np.mean((pr-truth)**2));assert 0<=err<=1;out['checks']+=1;res[k]=err
   return res,n
  base,_=score([]);results=[]
  for n in range(1,5):
   for fs in itertools.combinations(families,n):
    fields=[f for f in d.FIELDS if d.REG[f]['h8_class'] in fs];v,nf=score(fields);results.append(dict(kind='FAMILY_SUBSET',members=list(fs),fields=fields,features=nf,brier=v,delta={k:base[k]-v[k] for k in v},both_improve=all(v[k]<base[k] for k in v)))
  for f in d.FIELDS:
   v,nf=score([f]);results.append(dict(kind='INDIVIDUAL',members=[f],fields=[f],features=nf,brier=v,delta={k:base[k]-v[k] for k in v},both_improve=all(v[k]<base[k] for k in v)))
  out['tasks'][name]=dict(base=base,results=results)
 d.dump(d.H/'combinations.json',out)
 print({k:{'subsets_both_improve':sum(x['both_improve'] and x['kind']=='FAMILY_SUBSET' for x in v['results']),'individuals_both_improve':sum(x['both_improve'] and x['kind']=='INDIVIDUAL' for x in v['results'])} for k,v in out['tasks'].items()},flush=True)
if __name__=='__main__':main()
