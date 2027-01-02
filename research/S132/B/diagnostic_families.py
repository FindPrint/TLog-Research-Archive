"""Retrospective exhaustive six-role combinations, not new primary gates.
Construction fixed by names and support. Selection uses only CAL; all HELD scores
are exploratory because this extension is specified after primary results.
"""
import argparse,itertools,json
from pathlib import Path
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
import analyze as A
from measure import dump

def init(path):A.init(path)
def classify(keys):
 # Candidate C1/C4 direct proxies, no physical dimension or confinement claim.
 # Every subset includes declared cadence only (common known observation).
 out={}
 selected=set(keys);cols=[]
 for k in sorted(A.X[0]):
  typ,n,f=k
  if k==('direct','meta','dt'):cols.append(k);continue
  c1=f in ('mean','sd','q10','q50','q90','range','variance','positive_occupancy','zero_crossing_rate')
  c4=(f.startswith(('lag','acf_zero_mean','diffvar')) or f in ('positive_acf_log_slope','increment_sd','drift_linear','drift_cubic'))
  if typ.startswith('direct') and (('C1' in selected and c1) or ('C4' in selected and c4)):cols.append(k)
  elif typ in ('field','signed') and any(c in selected and f in fs for c,fs in A.FAMILIES.items()):cols.append(k)
 idx=np.r_[A.CAL,A.HELD,A.TRANSFER];x,z=A.design(cols,A.DEV,idx)
 for typ,m in [('LR',LogisticRegression(C=.2,max_iter=2000,random_state=132)),('ET',ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,random_state=132,n_jobs=1))]:
  m.fit(x,A.Y[A.DEV]);p=m.predict_proba(z);chunks=np.split(p,np.cumsum([len(A.CAL),len(A.HELD)]))
  out[typ]={s:A.stats(pp,ids) for s,pp,ids in zip(('CAL','HELD','TRANSFER'),chunks,(A.CAL,A.HELD,A.TRANSFER))}
 return '+'.join(keys),out
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 keys=['C1','C2','C3','C4','C5','C6'];modes=[x for n in range(1,7) for x in itertools.combinations(keys,n)]
 with ProcessPoolExecutor(max_workers=2,initializer=init,initargs=(str(a.input),)) as ex:out=dict(ex.map(classify,modes))
 best={t:min(out,key=lambda m:(out[m][t]['CAL']['Brier'],m)) for t in ('LR','ET')}
 dump(a.output,{'scope':'retrospective diagnostic specified after primary results; no HELD selection, no new gate; C1/C4 direct proxies only, C2/C3/C5/C6 raw+signed fields','fits':len(modes)*2,'modes':len(modes),'chosen_CAL':best,'all_modes':out})
if __name__=='__main__':main()
