"""Post-result descriptive prior sensitivity; no gate changed or held selection."""
import argparse,json
from pathlib import Path
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('models',type=Path);p.add_argument('agg',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 z=np.load(a.raw,allow_pickle=False);m=json.loads(a.models.read_text());ag=json.loads(a.agg.read_text())
 prior=np.bincount(z['label'][z['split']=='DEV'],minlength=3);prior=prior/prior.sum()
 def score(p,y):
  loss=np.mean((p-np.eye(3)[y])**2,axis=1);cm=np.zeros((3,3),int);np.add.at(cm,(y,np.argmax(p,axis=1)),1)
  return {'Brier':float(loss.mean()),'macro_Brier':float(np.mean([loss[y==k].mean() for k in range(3) if np.any(y==k)])),'accuracy':float(np.mean(y==p.argmax(1))),'balanced_accuracy':float(np.mean(np.diag(cm)[cm.sum(1)>0]/cm.sum(1)[cm.sum(1)>0])),'confusion':cm.tolist()}
 out={}
 for s in ('CAL','HELD','TRANSFER'):
  y=z['label'][z['split']==s];r=np.asarray(m['physics'][s]['probabilities']);w=r*prior;w/=w.sum(axis=1)[:,None]
  out[s]={'physics_equal_prior':score(r,y),'physics_DEV_prior':score(w,y)}
  for mode in ('CSD','BASE','BASE29','BASE29_SIGNED'):
   for t in ('LR','ET'):
    p=np.array(m['models'][mode][t][s]['probabilities']);out[s][mode+'_'+t]=score(p,y)
 # Signed null profile across independently sampled marginal controls, no
 # changes in parameters. Count only comparable numeric fields.
 atlas=ag['atlas']
 ns={s:sum(v for k,v in atlas.items() if k.startswith('NULL_PAIR|') and k.endswith('|'+s)) for s in ('UP','DOWN','UNRESOLVED','UNAVAILABLE','SAME_CATEGORY','CATEGORY_CHANGED')}
 d={'scope':'exploratory after result, DEV prior only, no gates or classes changed','DEV_prior':prior.tolist(),'scores':out,'C7_null_independent_pair_sign_counts':ns}
 a.output.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
