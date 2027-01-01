"""Post-primary-results diagnostic, not a newly reserved confirmation."""
import gzip,json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
HERE=Path(__file__).resolve().parent
def read(s):return json.loads(gzip.decompress((HERE/(s+'.json.gz')).read_bytes()))
dev,held=read('DEV'),read('HELD')
def contrast(row,a):
    p=row['arms'][a]['pairs']
    return abs(p['192:192:UV']['pearson'])-abs(p['0:192:UV']['pearson'])
def use(r):
    return np.array([contrast(row,a) for row in r for a in ('I','P')]).reshape(-1,1),np.tile((0,1),len(r))
x,y=use(dev);z,t=use(held)
# No selection among scales, latest macro endpoint chosen as single physical diagnostic after primary review.
m=LogisticRegression(C=1,solver='lbfgs',max_iter=1000).fit(x,y);pr=m.predict_proba(z)[:,1]
cut=float((np.median(x[::2])+np.median(x[1::2]))/2)
classify=z.ravel()>cut
out={'status':'EXPLORATORY_AFTER_PRIMARY_HELD_INSPECTION_NOT_CONFIRMATORY','formula':'abs(Pearson(U,V) macro stage192) - abs(Pearson(U,V) macro stage0)','DEV_midpoint_threshold':cut,'DEV_median_I_P':[float(np.median(x[::2])),float(np.median(x[1::2]))],'held_correct_hard':int(np.sum(classify==t)),'held_n':len(t),'held_Brier_hard':float(np.mean((classify.astype(float)-t)**2)),'held_Brier_logistic':float(np.mean((pr-t)**2)),'held_fraction_P_higher_than_matched_I_NOT_AUC':int(np.sum(z[1::2]>z[::2]))/len(held),'held_pairs_ordered':int(np.sum(z[1::2]>z[::2])),'held_values':z.flatten().tolist(),'held_probabilities':pr.tolist()}
(HERE/'direction_exploratory.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print({k:v for k,v in out.items() if not k.startswith('held_values') and not k.startswith('held_probabilities')})
