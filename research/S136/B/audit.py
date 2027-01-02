import argparse,json,math,collections
from pathlib import Path
import numpy as np
from measure import dump,sha
from generate import CONTEXTS
def main():
 p=argparse.ArgumentParser();p.add_argument('raw');p.add_argument('measure');p.add_argument('pred');p.add_argument('aggregate');p.add_argument('out');a=p.parse_args()
 z=np.load(a.raw,allow_pickle=False);r=json.loads(Path(a.measure).read_text());pr=json.loads(Path(a.pred).read_text());agg=json.loads(Path(a.aggregate).read_text());n=0
 def ck(b):
  nonlocal n
  n+=1;assert b
 groups={k:np.flatnonzero(z['group']==k) for k in set(z['group'])}
 for g,idx in groups.items():
  ck(len(idx)==2);ck(set(z['label'][idx])=={0,1});ck(len(set(z['split'][idx]))==1);ck(len(set(z['context'][idx]))==1)
  ck(np.array_equal(z['observed'][idx[0],:192],z['observed'][idx[1],:192]) or z['stress'][idx[0]]=='ALIAS')
  ck(z['parameter'][idx[0],0]==z['parameter'][idx[0],1]);ck(z['parameter'][idx[1],0]!=z['parameter'][idx[1],1])
  if z['stress'][idx[0]]=='ALIAS':ck(np.array_equal(z['observed'][idx[0]],z['observed'][idx[1]]))
 for x in r:
  i=x['record'];ck(x['group']==z['group'][i]);ck(x['label']==z['label'][i]);ck(x['context']==z['context'][i]);ck(x['split']==z['split'][i])
  for v in x['views'].values():
   ck(len(v['fields'])==29)
   for f,q in v['fields'].items():ck(q['class']==agg['families'][f]);ck(q['value'] is None or isinstance(q['value'],(int,float,str)))
 y=z['label'];pp={k:np.asarray(v) for k,v in pr['predictions'].items()};contexts=z['context'];sp=z['split'];ca=np.where(sp=='CAL')[0]
 pool=['BASE','C2','C6','C2+C6','29','SIGN26']
 for m in ('LR','ET'):
  sel=agg['selection'][m];order=lambda ix:min(pool,key=lambda k:float(np.mean(np.square(pp[m+':'+k][ix]-y[ix]))))
  ck(sel['global']==order(ca))
  for c in CONTEXTS:ck(sel['context'][c]==order(ca[contexts[ca]==c]))
  for i,c in enumerate(contexts):
   ck(pp[m+':SELECT'][i]==pp[m+':'+sel['context'][c]][i]);ck(pp[m+':GLOBAL'][i]==pp[m+':'+sel['global']][i])
 for key,v in pp.items():
  ck(len(v)==len(y));ck(np.isfinite(v).all());ck(np.all((v>=0)&(v<=1)))
  for s in set(sp):
   idx=np.flatnonzero(sp==s);expected=agg['diagnostics'][key][s]
   ck(abs(expected['overall']['brier']-sum((v[i]-y[i])**2 for i in idx)/len(idx))<1e-14)
   ck(abs(expected['overall']['accuracy']-sum((v[i]>=.5)==y[i] for i in idx)/len(idx))<1e-14)
   confidence=abs(v-.5);threshold=sorted(confidence[ca])[len(ca)//4];accepted=[i for i in idx if confidence[i]>=threshold]
   ck(expected['coverage']==len(accepted)/len(idx));ck(expected['threshold']==threshold)
  for idx in groups.values():
   if z['stress'][idx[0]]=='ALIAS':ck(v[idx[0]]==v[idx[1]])
 # Analytical OU witness, stationary variance/increment variation opposite.
 ou=[]
 for phi in (.45,.69,.83):
  var=.09/(1-phi*phi);diff=.18/(1+phi);ck(abs(diff/var-2*(1-phi))<1e-14);ou.append(dict(phi=phi,variance=var,increment_variance=diff))
 ck(ou[1]['variance']>ou[0]['variance']);ck(ou[1]['increment_variance']<ou[0]['increment_variance'])
 # Brier sign for four contrasts, rederive bootstrap exactly
 rng=np.random.default_rng(136991)
 for m in ('LR','ET'):
  for nm in ('BASE','GLOBAL'):
   idx=np.flatnonzero(sp=='HELD');d=(pp[m+':'+nm]-y)**2-(pp[m+':SELECT']-y)**2
   b=[]
   for c in CONTEXTS:
    gg=sorted(set(z['group'][idx[contexts[idx]==c]]));values=np.array([sum(d[groups[j]])/2 for j in gg]);b.append(values[rng.integers(len(values),size=(4000,len(values)))].mean(axis=1))
   lim=np.quantile(np.array(b).mean(axis=0),[.00625,.99375]);q=agg['primary'][m+':'+nm];ck(abs(q['gain']-d[idx].mean())<1e-14);ck(np.max(abs(lim-q['ci98.75']))<1e-14);ck(q['passes']==bool(lim[0]>0))
 dump(a.out,{'assertions':n,'alias_groups':8,'OU_exact':ou,'sha256':{k:sha(v) for k,v in vars(a).items() if k!='out'}})
if __name__=='__main__':main()
