"""Post-run diagnostic of LR numerical scaling; no change to frozen results."""
import argparse,warnings,json
from pathlib import Path
import numpy as np
import analyze as a
from measure import dump
from sklearn.exceptions import ConvergenceWarning
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);ns=p.parse_args()
 a.init(str(ns.input));out={}
 modes=['CSD','BASE','BASE29','BASE29_SIGNED','BASE_PROBE','BASE_PROBE29']+[m+'@'+str(n) for m in ('BASE','BASE29','BASE_PROBE') for n in (48,80,128)]
 for mode in modes:
  cols=a.keys_for(mode,sorted(a.X[0]));x,y,re=a.design(cols,a.DEV,np.r_[a.CAL,a.HELD,a.TRANSFER]);m=a.model('LR')
  with warnings.catch_warnings(record=True) as w:
   warnings.simplefilter('always');m.fit(x,a.Y[a.DEV])
  candidates=[]
  for k in cols:
   vals=np.array([a.X[i][k] for i in a.DEV if a.numeric(a.X[i][k])])
   if not len(vals):continue
   floor=32*np.spacing(np.max(abs(vals)));q=np.quantile(vals,[.25,.75]);scale=next((s for s in (q[1]-q[0],np.std(vals),np.ptp(vals)) if np.isfinite(s) and s>floor),None)
   if scale is None:continue
   zs=np.abs((vals-np.median(vals))/scale);candidates.append((float(zs.max()),list(k),float(scale),float(np.ptp(vals))))
  out[mode]={'n_iter':int(m.n_iter_[0]),'convergence_warning':any(issubclass(q.category,ConvergenceWarning) for q in w),'train_max_abs':float(np.max(abs(x))),'test_max_abs':float(np.max(abs(y))),'largest_numeric_features':sorted(candidates,key=lambda q:-q[0])[:5]}
 dump(ns.output,{'status':'EXPLORATORY_POST_RUN_DIAGNOSTIC','no_refit_criteria':True,'modes':out})
if __name__=='__main__':main()
