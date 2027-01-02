"""Post-hoc metrology sensitivity: replace IQR-first by DEV-only range scaling, no changed gates."""
import argparse,json
from pathlib import Path
import numpy as np
import analyze as a
from measure import dump
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
def design_range(cols,tr,te):
    x=[];y=[]
    for k in cols:
        u=[a.X[i][k] for i in tr];v=[a.X[i][k] for i in te]
        if k[-1]=='SpectralRegime':
            cats=sorted(set(t for t in u if isinstance(t,str)))
            for c in cats:x.append([q==c for q in u]);y.append([q==c for q in v])
            x.append([isinstance(q,str) and q not in cats for q in u]);y.append([isinstance(q,str) and q not in cats for q in v])
            x.append([q is None for q in u]);y.append([q is None for q in v])
        else:
            x.append([not a.numeric(q) for q in u]);y.append([not a.numeric(q) for q in v])
            vv=np.array([q for q in u if a.numeric(q)],float)
            if not len(vv):continue
            span=np.ptp(vv);floor=32*np.spacing(np.max(abs(vv)))
            if not span>floor:continue
            c=np.median(vv)
            x.append([(q-c)/span if a.numeric(q) else 0 for q in u]);y.append([(q-c)/span if a.numeric(q) else 0 for q in v])
    return np.array(x,float).T,np.array(y,float).T
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('out',type=Path);ns=p.parse_args();a.init(str(ns.input));result={}
 for mode in ('BASE','BASE29','BASE29_SIGNED','BASE_PROBE','BASE_PROBE29'):
  cols=a.keys_for(mode,sorted(a.X[0]));x,y=design_range(cols,a.DEV,np.r_[a.CAL,a.HELD,a.TRANSFER]);m=a.model('LR');m.fit(x,a.Y[a.DEV]);pc,ph,pt=np.split(m.predict_proba(y),np.cumsum([len(a.CAL),len(a.HELD)]))
  result[mode]={'CAL':a.stat(a.Y[a.CAL],pc),'HELD':a.stat(a.Y[a.HELD],ph),'TRANSFER':a.stat(a.Y[a.TRANSFER],pt),'train_max_abs':float(np.max(abs(x))),'test_max_abs':float(np.max(abs(y))),'n_iter':int(m.n_iter_[0])}
 dump(ns.out,{'scope':'POST HOC DEV-range scaling sensitivity only; no selection or confirmatory gate changed','results':result})
if __name__=='__main__':main()
